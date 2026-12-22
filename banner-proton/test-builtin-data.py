#!/usr/bin/env python3
"""Exercise Wine's shared builtin data and code pages on a Linux host with a configured 64-bit Wine build."""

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

void DECLSPEC_NORETURN abort_process(int status) { abort(); }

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
    if (size < sysconf(_SC_PAGESIZE))
    {
        s.Characteristics = data;
        assert(!map_builtin_data(&view, backing, &s, size, size, size - 1));
        return;
    }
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
#ifdef __aarch64__
    host_page_size = sysconf(_SC_PAGESIZE);
    host_page_mask = host_page_size - 1;
#endif
    check_location();
    exercise(4096);
    exercise(16384);
    exercise(65536);
    close(backing);
    return 0;
}
'''


CODE_DRIVER = r'''
#include "virtual.c"
#undef NDEBUG
#include <assert.h>
#include <stdarg.h>
#include <sys/wait.h>

int __cdecl __wine_dbg_header(enum __wine_debug_class c, struct __wine_debug_channel *ch, const char *s) { return -1; }
int __cdecl __wine_dbg_output(const char *s) { return 0; }
unsigned char __cdecl __wine_dbg_get_channel_flags(struct __wine_debug_channel *ch) { return 0; }
const char *__cdecl __wine_dbg_strdup(const char *s) { return s; }
#define ABORTED 42
void DECLSPEC_NORETURN abort_process(int status) { _exit(ABORTED); }

const char *build_dir, *config_dir;
const char **dll_paths;
SECTION_IMAGE_INFORMATION main_image_info;
USHORT native_machine = IMAGE_FILE_MACHINE_ARM64;
WOW_PEB *wow_peb;
#ifdef __aarch64__
void __wine_syscall_dispatcher(void) {}
void __wine_unix_call_dispatcher(void) {}
PEB *peb;
ULONG_PTR redirect_arm64ec_rva(void *base, ULONG_PTR rva, const IMAGE_ARM64EC_METADATA *metadata) { return rva; }
WCHAR WINAPI RtlUpcaseUnicodeChar(WCHAR c) { return c; }
#endif

#define TEXT_PAGES 6
#define DELTA 0x7650000
static const ULONGLONG preferred = 0x180000000;
static SIZE_T align, text, thunk, data, idata, reloc_rva;
static int image, fail_exec_map, fail_mremap, lose_mapping, good_moves, denied;
static int fail_refill, fail_refill_protect;
static void *lost;
static BOOL counts_written;  /* qemu-user reports no written pages, every file page counts as written then */

/* ---- the host ---- */

struct area { char *start, *end; char perms[5]; unsigned long inode, anon; };

static struct area area_of(const void *addr)
{
    struct area a = {0}, found = {0};
    char line[4096];
    FILE *f = fopen("/proc/self/smaps", "r");

    assert(f);
    while (fgets(line, sizeof(line), f))
    {
        unsigned long start, end, inode, kb;
        char perms[5];

        if (sscanf(line, "%lx-%lx %4s %*x %*x:%*x %lu", &start, &end, perms, &inode) == 4)
        {
            if (found.end) break;
            a.start = (char *)start;
            a.end = (char *)end;
            a.inode = inode;
            strcpy(a.perms, perms);
            if ((char *)addr >= a.start && (char *)addr < a.end) found = a;
        }
        else if (found.end && sscanf(line, "Anonymous: %lu", &kb) == 1) found.anon = kb;
    }
    fclose(f);
    return found;
}

static BOOL is_file(const void *addr) { return area_of(addr).inode != 0; }

/* The execmod rule of SELinux: a private file mapping with written pages cannot gain exec. */
static BOOL execmod_denied(char *addr, size_t len, int prot)
{
    char *end = addr + len;

    while ((prot & PROT_EXEC) && addr < end)
    {
        struct area a = area_of(addr);
        if (!a.end) break;
        if (a.inode && a.perms[2] != 'x' && (a.anon || !counts_written)) return TRUE;
        addr = a.end;
    }
    return FALSE;
}

long __real_syscall(long nr, ...);
void *__real_mmap(void *, size_t, int, int, int, off_t);
void *__real_mremap(void *, size_t, size_t, int, ...);

long __wrap_syscall(long nr, ...)
{
    long a[6];
    va_list args;
    int i;

    va_start(args, nr);
    for (i = 0; i < 6; i++) a[i] = va_arg(args, long);
    va_end(args);
    if (nr == __NR_mprotect)
    {
        if (fail_refill_protect && (void *)a[0] == lost)
        {
            errno = ENOMEM;
            return -1;
        }
        struct area v = area_of((void *)a[0]);
        assert(!v.inode || v.perms[2] != 'x' || !(a[2] & PROT_WRITE));
        if (execmod_denied((char *)a[0], a[1], a[2]))
        {
            denied++;
            errno = EACCES;
            return -1;
        }
    }
    return __real_syscall(nr, a[0], a[1], a[2], a[3], a[4], a[5]);
}

void *__wrap_mmap(void *addr, size_t len, int prot, int flags, int fd, off_t off)
{
    if (fd == image && (prot & PROT_EXEC))
    {
        assert(!(prot & PROT_WRITE) && (flags & MAP_PRIVATE));
        if (fail_exec_map)
        {
            errno = fail_exec_map;
            return MAP_FAILED;
        }
    }
    if (fail_refill && lost && addr == lost)
    {
        errno = ENOMEM;
        return MAP_FAILED;
    }
    return __real_mmap(addr, len, prot, flags, fd, off);
}

void *__wrap_mremap(void *addr, size_t old, size_t new, int flags, ...)
{
    va_list args;
    void *to;

    va_start(args, flags);
    to = va_arg(args, void *);
    va_end(args);
    if (fail_mremap && good_moves) good_moves--;
    else if (fail_mremap)
    {
        /* the kernel may fail after it has removed the destination */
        if (lose_mapping) assert(!munmap(to, new));
        lost = to;
        errno = ENOMEM;
        return MAP_FAILED;
    }
    return __real_mremap(addr, old, new, flags, to);
}

/* ---- the image ---- */

static void put_function(char *p, unsigned int ret)
{
#ifdef __aarch64__
    UINT code[2] = {0x52800000 | ret << 5, 0xd65f03c0};
    memcpy(p, code, sizeof(code));
    __builtin___clear_cache(p, p + sizeof(code));
#else
    *p++ = 0xb8;
    memcpy(p, &ret, sizeof(ret));
    p[4] = 0xc3;
#endif
}

static unsigned int call(const char *p)
{
    unsigned int (*func)(void) = (void *)p;
    return func();
}

static void add_section(IMAGE_SECTION_HEADER *s, const char *name, SIZE_T rva, SIZE_T size, DWORD flags)
{
    memcpy(s->Name, name, strlen(name));
    s->VirtualAddress = s->PointerToRawData = rva;
    s->SizeOfRawData = size;
    s->Misc.VirtualSize = size - 64;
    s->Characteristics = flags;
}

/* Relocated pointers: one inside page 1, one from page 3 into page 4, one in the data section. */
static SIZE_T target(int i)
{
    return i == 0 ? text + 0x1008 : i == 1 ? text + 0x3ffc : idata + 0x20;
}

static void create_image(SIZE_T alignment)
{
    const DWORD code = IMAGE_SCN_CNT_CODE | IMAGE_SCN_MEM_EXECUTE | IMAGE_SCN_MEM_READ;
    const DWORD init = IMAGE_SCN_CNT_INITIALIZED_DATA | IMAGE_SCN_MEM_READ;
    SIZE_T text_size = ROUND_SIZE(0, TEXT_PAGES * 0x1000, alignment - 1), size;
    IMAGE_BASE_RELOCATION *rel;
    IMAGE_SECTION_HEADER *sec;
    IMAGE_NT_HEADERS64 *nt;
    IMAGE_DOS_HEADER *dos;
    char *file;
    int i;

    align = text = alignment;
    thunk = text + text_size;
    data = thunk + alignment;
    idata = data + alignment;
    reloc_rva = idata + alignment;
    size = reloc_rva + alignment;
    assert((file = calloc(1, size)));
    dos = (IMAGE_DOS_HEADER *)file;
    dos->e_magic = IMAGE_DOS_SIGNATURE;
    dos->e_lfanew = sizeof(*dos);
    nt = (IMAGE_NT_HEADERS64 *)(dos + 1);
    nt->Signature = IMAGE_NT_SIGNATURE;
    nt->FileHeader.Machine = IMAGE_FILE_MACHINE_ARM64;
    nt->FileHeader.NumberOfSections = 5;
    nt->FileHeader.SizeOfOptionalHeader = sizeof(nt->OptionalHeader);
    nt->OptionalHeader.Magic = IMAGE_NT_OPTIONAL_HDR64_MAGIC;
    nt->OptionalHeader.ImageBase = preferred;
    nt->OptionalHeader.SectionAlignment = nt->OptionalHeader.FileAlignment = alignment;
    nt->OptionalHeader.SizeOfImage = size;
    nt->OptionalHeader.SizeOfHeaders = 0x400;
    nt->OptionalHeader.NumberOfRvaAndSizes = IMAGE_NUMBEROF_DIRECTORY_ENTRIES;
    sec = IMAGE_FIRST_SECTION(nt);
    add_section(sec, ".text", text, text_size, code);
    add_section(sec + 1, ".hexpthk", thunk, alignment, code);
    add_section(sec + 2, ".rdata", data, alignment, init);
    add_section(sec + 3, ".data", idata, alignment, init | IMAGE_SCN_MEM_WRITE);
    add_section(sec + 4, ".reloc", reloc_rva, alignment, init);
    for (i = 0; i < TEXT_PAGES; i++) put_function(file + text + i * 0x1000 + 0x100, 100 + i);
    put_function(file + thunk + 0x100, 200);
    strcpy(file + data, "read only");
    for (i = 0; i < 3; i++)
    {
        ULONGLONG value = preferred + 0x1000 * i;
        memcpy(file + target(i), &value, sizeof(value));
    }
    rel = (IMAGE_BASE_RELOCATION *)(file + reloc_rva);
    nt->OptionalHeader.DataDirectory[IMAGE_DIRECTORY_ENTRY_BASERELOC].VirtualAddress = reloc_rva;
    for (i = 0; i < 4; i++)
    {
        /* the third block has nothing but padding and must not cost its page */
        SIZE_T rva = i == 2 ? text + 0x5000 : target(i == 3 ? 2 : i);
        USHORT *entry = (USHORT *)(rel + 1);

        rel->VirtualAddress = rva & ~0xfff;
        rel->SizeOfBlock = sizeof(*rel) + 2 * sizeof(USHORT);
        if (i != 2) entry[0] = IMAGE_REL_BASED_DIR64 << 12 | (rva & 0xfff);
        rel = (IMAGE_BASE_RELOCATION *)(entry + 2);
    }
    nt->OptionalHeader.DataDirectory[IMAGE_DIRECTORY_ENTRY_BASERELOC].Size =
        (char *)rel - (file + reloc_rva);
    assert(ftruncate(image, 0) == 0);
    assert(pwrite(image, file, size, 0) == size);
    free(file);
}

static struct file_view *load(SIZE_T delta, USHORT machine, BOOL builtin)
{
    static WCHAR nameW[] = {'t','e','s','t','.','d','l','l'};
    UNICODE_STRING name = {sizeof(nameW), sizeof(nameW), nameW};
    SIZE_T size = reloc_rva + align;
    struct pe_image_info info = {0};
    struct file_view *view;
    int i;

    info.base = preferred;
    info.map_addr = delta ? preferred + delta : 0;
    info.map_size = size;
    info.alignment = align;
    info.machine = IMAGE_FILE_MACHINE_ARM64;
    info.wine_builtin = info.is_hybrid = 1;
    info.header_size = info.header_map_size = 0x400;
    assert(!map_view(&view, NULL, size, 0, SEC_IMAGE | SEC_FILE | VPROT_COMMITTED | VPROT_READ |
                     VPROT_EXEC | VPROT_WRITECOPY, 0, 0, granularity_mask));
    assert(!map_image_into_view(view, &name, image, &info, machine, -1, FALSE, TRUE, builtin));

    /* whatever the mapping, the program sees the same image */
    for (i = 0; i < TEXT_PAGES; i++) assert(call((char *)view->base + text + i * 0x1000 + 0x100) == 100 + i);
    assert(call((char *)view->base + thunk + 0x100) == 200);
    assert(!strcmp((char *)view->base + data, "read only"));
    for (i = 0; i < 3; i++)
    {
        ULONGLONG value;
        memcpy(&value, (char *)view->base + target(i), sizeof(value));
        assert(value == preferred + delta + 0x1000 * i);
    }
    for (i = text; i < data; i += 0x1000) assert(!strcmp(area_of((char *)view->base + i).perms, "r-xp"));
    /* below the host page size, the data shares its page with writable sections */
    if (align >= sysconf(_SC_PAGESIZE)) assert(!strcmp(area_of((char *)view->base + data).perms, "r--p"));
    assert(!denied);
    return view;
}

static BOOL sub_host_page(void) { return align < sysconf(_SC_PAGESIZE); }

static char *page(struct file_view *view, int i) { return (char *)view->base + text + i * 0x1000; }

static BOOL code_in_file(struct file_view *view)
{
    BOOL first = is_file(page(view, 0));
    SIZE_T i;

    for (i = text; i < data; i += 0x1000) assert(is_file((char *)view->base + i) == first);
    assert(first == (view->shared_code_size != 0));
    return first;
}

/* ---- the cases, each in its own process ---- */

static void test_clean(void)
{
    struct file_view *view = load(0, 0, TRUE), *other = load(0, IMAGE_FILE_MACHINE_ARM64, TRUE);
    char *base = view->base;

    assert(code_in_file(view) && code_in_file(other));
    assert(!area_of(page(view, 0)).anon);
    delete_view(view);
    assert(!is_file(base + text) && !is_file(base + data));
    assert(call(page(other, 2) + 0x100) == 102);
}

static void test_relocated(void)
{
    struct file_view *view = load(DELTA, 0, TRUE);
    int i;

    for (i = 0; i < TEXT_PAGES; i++)
    {
        /* relocations copy whole host pages */
        SIZE_T mask = ~(SIZE_T)(sysconf(_SC_PAGESIZE) - 1), host_page = (text + i * 0x1000) & mask;
        BOOL written = host_page == (target(0) & mask) || host_page == (target(1) & mask) ||
                       host_page == ((target(1) + 7) & mask);
        assert(is_file(page(view, i)) == !written);
    }
    assert(is_file((char *)view->base + thunk));
    for (i = 0; i < TEXT_PAGES; i++) assert(!is_file(page(view, i)) || !area_of(page(view, i)).anon);
    assert(!set_protection(view, page(view, 3), 0x1000, PAGE_READWRITE));
    assert(!code_in_file(view));
    assert(!set_protection(view, page(view, 3), 0x1000, PAGE_EXECUTE_READ));
    for (i = 0; i < TEXT_PAGES; i++) assert(call(page(view, i) + 0x100) == 100 + i);
}

static void test_protect(void)
{
    static const ULONG first[] = {PAGE_READWRITE, PAGE_EXECUTE_READWRITE, PAGE_READONLY, PAGE_NOACCESS,
                                  PAGE_WRITECOPY, PAGE_EXECUTE_WRITECOPY, PAGE_EXECUTE_READ | PAGE_GUARD};
    static const ULONG second[] = {PAGE_READWRITE, PAGE_EXECUTE_READWRITE};
    unsigned char before[8], after[8];
    int i, j;

    assert(pread(image, before, 8, text + 0x2100) == 8);
    for (i = 0; i < ARRAY_SIZE(first); i++)
    {
        for (j = 0; j < ARRAY_SIZE(second); j++)
        {
            struct file_view *view = load(0, 0, TRUE);

            assert(!set_protection(view, page(view, 2), 0x1000, PAGE_EXECUTE_READ));
            assert(code_in_file(view));
            assert(!set_protection(view, page(view, 2), 0x1000, first[i]));
            assert(!code_in_file(view));
            assert(!set_protection(view, page(view, 2), 0x1000, second[j]));
            put_function(page(view, 2) + 0x100, 300);
            assert(!set_protection(view, page(view, 2), 0x1000, PAGE_EXECUTE_READWRITE));
            assert(call(page(view, 2) + 0x100) == 300);
            put_function(page(view, 2) + 0x100, 301);
            assert(!set_protection(view, page(view, 2), 0x1000, PAGE_EXECUTE_READ));
            assert(call(page(view, 2) + 0x100) == 301);
            assert(call(page(view, 1) + 0x100) == 101 && call(page(view, 3) + 0x100) == 103);
            assert(!strcmp(area_of(page(view, 2)).perms, "r-xp"));
            delete_view(view);
        }
    }
    assert(pread(image, after, 8, text + 0x2100) == 8 && !memcmp(before, after, 8));
    assert(!denied);
}

/* wineserver writes into a program through /proc/pid/mem, which ignores the page protection */
static void test_server_write(void)
{
    struct file_view *view = load(0, 0, TRUE);
    char code[16];
    int fd = open("/proc/self/mem", O_RDWR);

    put_function(code, 400);
    assert(fd != -1 && pwrite(fd, code, 6, (off_t)(UINT_PTR)page(view, 2) + 0x100) == 6);
    close(fd);
    assert(!memcmp(page(view, 2) + 0x100, code, 6));
    assert(is_file(page(view, 2)) && (area_of(page(view, 2)).anon || !counts_written));
    assert(!set_protection(view, page(view, 2), 0x1000, PAGE_READONLY));
    assert(!set_protection(view, page(view, 2), 0x1000, PAGE_EXECUTE_READ));
    assert(call(page(view, 2) + 0x100) == 400);
    assert(!denied);
}

static struct { const char *code; int stop; unsigned long calls; } runner;

static void *run_code(void *arg)
{
    const char *code;

    while (!__atomic_load_n(&runner.stop, __ATOMIC_ACQUIRE))
    {
        if (!(code = __atomic_load_n(&runner.code, __ATOMIC_ACQUIRE))) continue;
        assert(call(code) == 100);
        __atomic_add_fetch(&runner.calls, 1, __ATOMIC_RELEASE);
    }
    return NULL;
}

/* another thread keeps running the code while it moves */
static void test_running(void)
{
    pthread_t thread;
    int i;

    assert(!pthread_create(&thread, NULL, run_code, NULL));
    for (i = 0; i < (counts_written ? 200 : 10); i++)
    {
        struct file_view *view = load(0, 0, TRUE);
        unsigned long calls = __atomic_load_n(&runner.calls, __ATOMIC_ACQUIRE);

        __atomic_store_n(&runner.code, page(view, 0) + 0x100, __ATOMIC_RELEASE);
        while (__atomic_load_n(&runner.calls, __ATOMIC_ACQUIRE) < calls + 100) sched_yield();
        assert(!set_protection(view, page(view, 2), 0x1000, PAGE_READWRITE));
        assert(!code_in_file(view));
        calls = __atomic_load_n(&runner.calls, __ATOMIC_ACQUIRE);
        while (__atomic_load_n(&runner.calls, __ATOMIC_ACQUIRE) < calls + 100) sched_yield();
        /* views stay mapped, the thread may still be in this one */
    }
    __atomic_store_n(&runner.stop, 1, __ATOMIC_RELEASE);
    assert(!pthread_join(thread, NULL));
}

static void test_noexec_storage(void)
{
    static const int errors[] = {EACCES, EPERM, ENODEV};
    int i;

    for (i = 0; i < ARRAY_SIZE(errors); i++)
    {
        struct file_view *view;

        fail_exec_map = errors[i];
        view = load(DELTA, 0, TRUE);
        assert(!code_in_file(view));
        assert(is_file((char *)view->base + data));
        assert(!have_shared_code);
    }
}

static void test_no_memory(void)
{
    static const ULONG refused[] = {PAGE_READWRITE, PAGE_NOACCESS};
    struct file_view *view;
    BYTE vprot;
    int i;

    fail_mremap = 1;
    assert(!code_in_file(load(DELTA, 0, TRUE)));
    fail_mremap = 0;
    view = load(0, 0, TRUE);
    fail_mremap = 1;
    vprot = get_page_vprot(page(view, 2));
    for (i = 0; i < ARRAY_SIZE(refused); i++)
    {
        assert(set_protection(view, page(view, 2), 0x1000, refused[i]) == STATUS_ACCESS_DENIED);
        /* what Wine reports is still what the host applies */
        assert(get_page_vprot(page(view, 2)) == vprot);
        assert(!strcmp(area_of(page(view, 2)).perms, "r-xp"));
        assert(is_file(page(view, 2)) && call(page(view, 2) + 0x100) == 102);
    }
    fail_mremap = 0;
    assert(!set_protection(view, page(view, 2), 0x1000, PAGE_READWRITE));
    assert(!code_in_file(view) && area_of(page(view, 2)).perms[1] == 'w');
}

/* a move that fails after removing its destination must not leave a hole */
static void test_lost_mapping(void)
{
    struct file_view *view;
    int i, moves;

    lose_mapping = 1;
    /* fail at the first section, at the second, then at a relocated page */
    for (moves = 0; moves <= 2; moves++)
    {
        fail_mremap = 1;
        good_moves = moves;
        view = load(DELTA, 0, TRUE);
        assert(!good_moves);
        /* a lost relocated page is restored by hand and the rest stays shared */
        assert((view->shared_code_size != 0) == (moves > 0));
    }
    fail_mremap = 0;
    view = load(0, 0, TRUE);
    fail_mremap = 1;
    assert(!set_protection(view, page(view, 2), 0x1000, PAGE_READWRITE));
    assert(!code_in_file(view));
    assert(!set_protection(view, page(view, 2), 0x1000, PAGE_EXECUTE_READ));
    for (i = 0; i < TEXT_PAGES; i++) assert(call(page(view, i) + 0x100) == 100 + i);
    assert(call((char *)view->base + thunk + 0x100) == 200);
}

/* a destination that cannot be put back ends the process */
static void test_no_recovery(void)
{
    int i, status;
    pid_t child;

    for (i = 0; i < 3; i++)
    {
        assert((child = fork()) >= 0);
        if (!child)
        {
            struct file_view *view = load(0, 0, TRUE);

            lose_mapping = fail_mremap = 1;
            if (i == 1) fail_refill_protect = 1;
            else fail_refill = 1;
            if (i == 2) load(0, 0, TRUE);
            else set_protection(view, page(view, 2), 0x1000, PAGE_READWRITE);
            _exit(0);
        }
        assert(waitpid(child, &status, 0) == child);
        assert(WIFEXITED(status) && WEXITSTATUS(status) == ABORTED);
    }
}

/* an image aligned below the host page size keeps anonymous code */
static void test_sub_host_page(void)
{
    struct file_view *view = load(DELTA, 0, TRUE);
    int i;

    assert(!code_in_file(view));
    assert(!set_protection(view, page(view, 2), 0x1000, PAGE_READWRITE));
    assert(!set_protection(view, page(view, 2), 0x1000, PAGE_EXECUTE_READ));
    for (i = 0; i < TEXT_PAGES; i++) assert(call(page(view, i) + 0x100) == 100 + i);
}

static void check_anonymous(void)
{
    struct file_view *view = load(DELTA, 0, TRUE);

    assert(!code_in_file(view));
    assert(is_file((char *)view->base + data));
    assert(!have_shared_code);
}

static void test_amd64_program(void)
{
    main_image_info.Machine = IMAGE_FILE_MACHINE_AMD64;
    check_anonymous();
}

static void test_i386_program(void)
{
    main_image_info.Machine = IMAGE_FILE_MACHINE_I386;
    check_anonymous();
}

static void test_unknown_program(void)
{
    main_image_info.Machine = 0;
    check_anonymous();
}

static void test_disabled(void)
{
    setenv("WINE_DISABLE_SHARED_CODE", "1", 1);
    check_anonymous();
}

static void test_not_disabled(void)
{
    setenv("WINE_DISABLE_SHARED_CODE", "0", 1);
    assert(code_in_file(load(0, 0, TRUE)));
}

static void test_native_dll(void)
{
    struct file_view *view = load(DELTA, 0, FALSE);

    assert(!code_in_file(view));
    assert(!is_file((char *)view->base + data));
}

/* the host rule these tests rely on: without the copy, written file code cannot run again */
static void test_execmod_rule(void)
{
    char *p = __real_mmap(NULL, 0x1000, PROT_READ | PROT_WRITE, MAP_PRIVATE, image, 0);

    assert(p != MAP_FAILED);
    if (counts_written) assert(!host_mprotect(p, 0x1000, PROT_READ | PROT_EXEC));
    assert(!mprotect(p, 0x1000, PROT_READ | PROT_WRITE));
    p[0x100]++;
    assert(host_mprotect(p, 0x1000, PROT_READ | PROT_EXEC) == -1 && errno == EACCES && denied == 1);
}

#define T(name) {#name, test_##name}
static const struct { const char *name; void (*func)(void); } tests[] =
{
    T(execmod_rule), T(clean), T(relocated), T(protect), T(server_write), T(running), T(noexec_storage),
    T(no_memory), T(lost_mapping), T(no_recovery), T(amd64_program), T(i386_program), T(unknown_program), T(disabled), T(not_disabled),
    T(native_dll),
};

static BOOL host_counts_written(void)
{
    char *p = __real_mmap(NULL, 0x1000, PROT_READ | PROT_WRITE, MAP_PRIVATE, image, 0);
    BOOL ret;

    assert(p != MAP_FAILED);
    p[0]++;
    ret = area_of(p).anon != 0;
    munmap(p, 0x1000);
    return ret;
}

int main(void)
{
    static const SIZE_T alignments[] = {0x1000, 0x10000};
    const char *paths[] = {".", NULL};
    int i, j, status;
    pid_t child;

    image = open("image", O_RDWR | O_CREAT | O_EXCL, 0600);
    assert(image >= 0);
    dll_paths = paths;
    main_image_info.Machine = IMAGE_FILE_MACHINE_ARM64;
    virtual_init();
    for (i = 0; i < ARRAY_SIZE(alignments); i++)
    {
        create_image(alignments[i]);
        counts_written = host_counts_written();
        for (j = 0; j < ARRAY_SIZE(tests); j++)
        {
            /* the mapping cases need sections aligned to host pages */
            if (sub_host_page() && tests[j].func != test_execmod_rule) continue;
            assert((child = fork()) >= 0);
            if (!child)
            {
                tests[j].func();
                _exit(0);
            }
            assert(waitpid(child, &status, 0) == child);
            printf("%s code %s, %#lx alignment\n", status ? "FAILED" : "ok", tests[j].name, (long)align);
            fflush(stdout);
            if (status) return 1;
        }
        if (sub_host_page())
        {
            assert((child = fork()) >= 0);
            if (!child)
            {
                test_sub_host_page();
                _exit(0);
            }
            assert(waitpid(child, &status, 0) == child);
            printf("%s code sub_host_page, %#lx alignment\n", status ? "FAILED" : "ok", (long)align);
            if (status) return 1;
        }
    }
    return 0;
}
'''


def build_and_run(src, build, work, name, driver, *flags):
    unix = src / "dlls/ntdll/unix"
    includes = (unix, build / "dlls/ntdll", unix.parent, build / "include", src / "include")
    (work / f"{name}.c").write_text(driver)
    subprocess.run([
        *shlex.split(os.environ.get("CC", "cc")), "-O1", "-fvisibility=hidden",
        "-ffunction-sections", "-fdata-sections", "-fno-strict-aliasing",
        "-D__WINESRC__", "-D_NTSYSTEM_", "-DWINE_UNIX_LIB", "-D_ACRTIMP=",
        *(f"-I{p}" for p in includes), "-Wl,--gc-sections", *flags,
        f"{name}.c", "-o", name,
    ], cwd=work, check=True)
    subprocess.run([f"./{name}"], cwd=work, check=True)


def run(src, build, work):
    build_and_run(src, build, work, "data_test", DRIVER, "-Wl,--wrap=mmap")
    build_and_run(src, build, work, "code_test", CODE_DRIVER, "-Wl,--wrap=mmap,--wrap=mremap,--wrap=syscall",
                  "-pthread", "-ldl")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wine", type=Path)
    parser.add_argument("build", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        run(args.wine.resolve(), args.build.resolve(), Path(temp))
