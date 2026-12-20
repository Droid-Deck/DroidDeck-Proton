#!/usr/bin/env python3
"""Exercise Wine's private data mappings on a Linux host with a configured x86-64 Wine build."""

import argparse
import os
from pathlib import Path
import shlex
import subprocess
import tempfile


DRIVER = r'''
#include "virtual.c"
#undef NDEBUG
#include <assert.h>
#include <sys/wait.h>

int __cdecl __wine_dbg_header(enum __wine_debug_class c, struct __wine_debug_channel *ch, const char *s) { return -1; }
int __cdecl __wine_dbg_output(const char *s) { return 0; }

const char *build_dir;
const char **dll_paths;
static int backing, fail_map, mappings;

void *__real_mmap(void *, size_t, int, int, int, off_t);

void *__wrap_mmap(void *addr, size_t len, int prot, int flags, int fd, off_t off)
{
    if (fd == backing)
    {
        assert((flags & (MAP_FIXED | MAP_PRIVATE | MAP_SHARED)) == (MAP_FIXED | MAP_PRIVATE));
        assert(prot == (PROT_READ | PROT_WRITE));
        if (fail_map)
        {
            errno = fail_map;
            return MAP_FAILED;
        }
        mappings++;
    }
    return __real_mmap(addr, len, prot, flags, fd, off);
}

static void check_location(void)
{
    const char *paths[] = {NULL, NULL};
    struct stat st;

    assert(!fstat(backing, &st));
    assert(!builtin_data_file(&st));
    dll_paths = paths;
    assert(!builtin_data_file(&st));
    paths[0] = "missing";
    assert(!builtin_data_file(&st));
    paths[0] = ".";
    build_dir = ".";
    assert(!builtin_data_file(&st));
    build_dir = NULL;
    assert(builtin_data_file(&st));
    st.st_dev ^= 1;
    assert(!builtin_data_file(&st));
    st.st_dev ^= 1;
    st.st_size = IMAGE_CACHE_MIN_SIZE;
    assert(!builtin_data_file(&st));
    st.st_size--;
    assert(builtin_data_file(&st));
    dll_paths = NULL;
}

static void exercise(size_t size)
{
    const DWORD data = IMAGE_SCN_MEM_READ | IMAGE_SCN_CNT_INITIALIZED_DATA;
    const DWORD excluded[] = {IMAGE_SCN_CNT_CODE, IMAGE_SCN_MEM_EXECUTE, IMAGE_SCN_MEM_SHARED, IMAGE_SCN_MEM_WRITE};
    struct file_view view = {0};
    IMAGE_SECTION_HEADER s = {0};
    unsigned char c, *a, *b;
    unsigned int i;
    int status;
    pid_t child;

    s.VirtualAddress = s.PointerToRawData = s.SizeOfRawData = size;
    view.size = 3 * size;
    view.base = mmap(NULL, view.size, PROT_NONE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    assert(view.base != MAP_FAILED);
    assert(ftruncate(backing, 2 * size) == 0);
    assert(pwrite(backing, "Z", 1, size) == 1);
    assert(pwrite(backing, "Y", 1, 2 * size - 1) == 1);
    assert(!map_builtin_data(&view, backing, &s, size, size, size - 1));
    for (i = 0; i < ARRAY_SIZE(excluded); i++)
    {
        s.Characteristics = data | excluded[i];
        assert(!map_builtin_data(&view, backing, &s, size, size, size - 1));
    }
    s.Characteristics = data;
    assert(!map_builtin_data(&view, backing, &s, size, size - 512, size - 1));
    assert(!map_builtin_data(&view, backing, &s, size, size, 2 * size - 1));
    s.PointerToRawData++;
    assert(!map_builtin_data(&view, backing, &s, size, size, size - 1));
    s.PointerToRawData--;
    s.SizeOfRawData--;
    assert(!map_builtin_data(&view, backing, &s, size, size, size - 1));
    s.SizeOfRawData++;
    assert(!mappings);

    assert(map_builtin_data(&view, backing, &s, size, size, size - 1));
    a = (unsigned char *)view.base + size;
    assert(a[0] == 'Z' && a[size - 1] == 'Y');
    child = fork();
    assert(child >= 0);
    if (!child)
    {
        assert(map_builtin_data(&view, backing, &s, size, size, size - 1));
        assert(a[0] == 'Z' && a[size - 1] == 'Y');
        a[0] = 'C';
        _exit(a[0] != 'C');
    }
    assert(waitpid(child, &status, 0) == child && WIFEXITED(status) && !WEXITSTATUS(status));
    assert(a[0] == 'Z');
    s.VirtualAddress = 2 * size;
    assert(map_builtin_data(&view, backing, &s, size, size, size - 1));
    b = a + size;
    assert(mappings == 2 && b[0] == 'Z' && b[size - 1] == 'Y');
    a[0] = 'A';
    b[size - 1] = 'B';
    assert(a[size - 1] == 'Y' && b[0] == 'Z');
    assert(pread(backing, &c, 1, size) == 1 && c == 'Z');
    assert(pread(backing, &c, 1, 2 * size - 1) == 1 && c == 'Y');
    assert(munmap(view.base, view.size) == 0);

    view.base = mmap(NULL, view.size, PROT_NONE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    assert(view.base != MAP_FAILED);
    fail_map = ENODEV;
    assert(map_builtin_data(&view, backing, &s, size, size, size - 1));
    b = (unsigned char *)view.base + 2 * size;
    assert(mappings == 2 && b[0] == 'Z' && b[size - 1] == 'Y');
    fail_map = 0;
    mappings = 0;
    assert(munmap(view.base, view.size) == 0);
}

int main(void)
{
    backing = open("data", O_RDWR | O_CREAT | O_EXCL, 0600);
    assert(backing >= 0);
    check_location();
    exercise(4096);
    exercise(16384);
    exercise(65536);
    close(backing);
    return 0;
}
'''


def run(src, build, work):
    unix = src / "dlls/ntdll/unix"
    includes = (unix, build / "dlls/ntdll", unix.parent, build / "include", src / "include")
    (work / "data.c").write_text(DRIVER)
    subprocess.run([
        *shlex.split(os.environ.get("CC", "cc")), "-m64", "-O1", "-fvisibility=hidden",
        "-ffunction-sections", "-fdata-sections", "-fno-strict-aliasing",
        "-D__WINESRC__", "-D_NTSYSTEM_", "-DWINE_UNIX_LIB", "-D_ACRTIMP=",
        *(f"-I{p}" for p in includes), "-Wl,--gc-sections", "-Wl,--wrap=mmap",
        "data.c", "-o", "test",
    ], cwd=work, check=True)
    subprocess.run(["./test"], cwd=work, check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wine", type=Path)
    parser.add_argument("build", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        run(args.wine.resolve(), args.build.resolve(), Path(temp))
