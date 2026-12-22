#!/usr/bin/env python3
"""Run a Linux host check against a patched Wine source tree and its configured x86-64 build."""

import argparse
import os
from pathlib import Path
import shlex
import struct
import subprocess
import tempfile


NLS = r'''
#include "env.c"

void load_case_tables(const char *name)
{
    static unsigned short table[65536];
    FILE *f = fopen(name, "rb");
    if (!f) abort();
    size_t count = fread(table, 2, 65536, f);
    if (count <= table[1] + 2) abort();
    fclose(f);
    uctable = table + 2;
    lctable = table + table[1] + 2;
}
'''

DRIVER = r'''
#include "file.c"
#undef NDEBUG
#include <assert.h>

extern void load_case_tables(const char *);
const char *config_dir = ".";
BOOL process_exiting;
int __cdecl __wine_dbg_header(enum __wine_debug_class c, struct __wine_debug_channel *ch, const char *s) { return -1; }
int __cdecl __wine_dbg_output(const char *s) { return 0; }

static int replace, probes;
extern int __real_fstatat(int, const char *, struct stat *, int);

int __wrap_fstatat(int fd, const char *path, struct stat *st, int flags)
{
    if (fd >= 0 && !strcmp(path, "c"))
    {
        ++probes;
        if (replace)
        {
            replace = 0;
            assert(!rename("a/b", "a/prior"));
            assert(!mkdir("a/b", 0700));
        }
    }
    return __real_fstatat(fd, path, st, flags);
}

static void check(const char *input, NTSTATUS expected, const char *resolved)
{
    UNICODE_STRING name = {0, 4096, malloc(4096)};
    OBJECT_ATTRIBUTES attr = {sizeof(attr), 0, &name};
    char *path = malloc(4096);
    strcpy(path, ".");
    name.Length = sizeof(WCHAR) * ntdll_umbstowcs(input, strlen(input), name.Buffer, 2048);
    assert(lookup_unix_name(AT_FDCWD, &attr, &name, 0, &path, 4096, 1, FILE_OPEN, FALSE, FALSE, 0) == expected);
    if (resolved) assert(!strcmp(path, resolved));
    free(name.Buffer);
    free(path);
}

int main(int argc, char **argv)
{
    load_case_tables(argv[1]);
    check("a\\b\\c\\missing", STATUS_OBJECT_NAME_NOT_FOUND, NULL);
    check("a\\b\\c\\actual\\good", STATUS_SUCCESS, "./a/b/c/Actual/Good");
    assert(probes);
    check("a\\b\\c\\link\\Good", STATUS_SUCCESS, "./a/b/c/Actual/Good");
    check("a\\b\\c\\missing\\Good", STATUS_OBJECT_PATH_NOT_FOUND, NULL);
    replace = 1;
    check("a\\b\\c\\actual\\good", STATUS_OBJECT_PATH_NOT_FOUND, NULL);
    assert(!replace);
    return 0;
}
'''


def run(src, build, work):
    unix = src / "dlls/ntdll/unix"
    includes = (unix, build / "dlls/ntdll", unix.parent, build / "include", src / "include")
    (work / "case.c").write_text(NLS)
    (work / "lookup.c").write_text(DRIVER)
    subprocess.run([
        *shlex.split(os.environ.get("CC", "cc")), "-m64", "-O1", "-fvisibility=hidden",
        "-ffunction-sections", "-fdata-sections", "-fno-strict-aliasing",
        "-D__WINESRC__", "-D_NTSYSTEM_", "-DWINE_UNIX_LIB", "-D_ACRTIMP=",
        "-DWINBASEAPI=", "-DWINE_NO_TRACE_MSGS", "-DWINE_NO_DEBUG_MSGS",
        *(f"-I{p}" for p in includes), "-Wl,--gc-sections", "-Wl,--wrap=fstatat",
        "case.c", "lookup.c", "-o", "lookup",
    ], cwd=work, check=True)
    target = work / "a/b/c/Actual"
    target.mkdir(parents=True)
    (target / "Good").touch()
    link = target.parent / "link?"
    link.touch()
    name = "Actual".encode("utf-16le")
    data = struct.pack("<4HI", 0, len(name), len(name) + 2, len(name), 1) + (name + b"\0\0") * 2
    os.setxattr(link, "user.WINEREPARSE", struct.pack("<IHH", 0xA000000C, len(data), 0) + data)
    subprocess.run(["./lookup", src / "nls/l_intl.nls"], cwd=work, check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wine", type=Path)
    parser.add_argument("build", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        run(args.wine.resolve(), args.build.resolve(), Path(temp))
