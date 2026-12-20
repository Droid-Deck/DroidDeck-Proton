/*
 * Run on a Linux host with SDL 2.0.14+ and no attached pads, in an empty temporary directory.
 * Build against the patched Wine sources and their configured Linux build tree.
 * cc -O2 -ffunction-sections -fdata-sections -Wl,--gc-sections -D__WINESRC__ -DWINE_UNIX_LIB \
 *    -I"$src/dlls/winebus.sys" -I"$build/dlls/winebus.sys" -I"$build/include" -I"$src/include" \
 *    -o check test-winebus-idle.c $(pkg-config --cflags --libs sdl2) -ldl -pthread
 */
#include "config.h"
#undef NDEBUG
#include <assert.h>
#include <poll.h>
#include <sys/inotify.h>
#include <sys/stat.h>
#include <string.h>
#include <unistd.h>
#include <SDL.h>

static int polls, waits;

static int local_watch(int fd, const char *path, uint32_t mask)
{
    assert(!strcmp(path, "/dev/input") || !strcmp(path, "/dev"));
    return inotify_add_watch(fd, path + 1, mask);
}

static int count_polls(struct pollfd *fds, nfds_t count, int timeout)
{
    assert(count == 1 && timeout == 10);
    ++polls;
    return poll(fds, count, timeout);
}

#define poll count_polls
#define inotify_add_watch local_watch
#include "bus_sdl.c"
#undef inotify_add_watch
#undef poll

int __cdecl __wine_dbg_output(const char *str) { return fputs(str, stderr); }
int __cdecl __wine_dbg_header(enum __wine_debug_class cls, struct __wine_debug_channel *channel,
                              const char *function) { return 0; }

static int count_waits(SDL_Event *ev, int ms)
{
    assert(ms == 10);
    ++waits;
    return SDL_WaitEventTimeout(ev, ms);
}

static int count_error(void) { return -1; }

int main(void)
{
    SDL_Event ev;
    SDL_Joystick *pad;
    struct list item;
    int i, index, fd;

    assert(!mkdir("dev", 0700));
    setenv("SDL_JOYSTICK_DISABLE_UDEV", "1", 1);
    assert(!SDL_Init(SDL_INIT_GAMECONTROLLER | SDL_INIT_HAPTIC));
    assert(!SDL_NumJoysticks());
    assert((sdl_handle = dlopen(SONAME_LIBSDL2, RTLD_NOW)));
    quit_event = SDL_RegisterEvents(1);
    assert(quit_event != (Uint32)-1);
    pSDL_WaitEventTimeout = count_waits;
    pSDL_PushEvent = SDL_PushEvent;
    SDL_PumpEvents();
    SDL_FlushEvents(SDL_FIRSTEVENT, SDL_LASTEVENT);

    init_hotplug_wait();
    assert(hotplug_fd == -1 && !wait_for_sdl_event(&ev) && waits == 1);
    assert(!mkdir("dev/input", 0700));
    setenv("SDL_JOYSTICK_DISABLE_UDEV", "0", 1);
    init_hotplug_wait();
    assert(hotplug_fd == -1 && !wait_for_sdl_event(&ev) && waits == 2);
    setenv("SDL_JOYSTICK_DISABLE_UDEV", "1", 1);
    init_hotplug_wait();
    assert(hotplug_fd >= 0 && !wait_for_sdl_event(&ev) && polls == 1 && waits == 2);

    pSDL_NumJoysticks = count_error;
    assert(!wait_for_sdl_event(&ev) && waits == 3);
    pSDL_NumJoysticks = SDL_NumJoysticks;
    list_add_tail(&device_list, &item);
    assert(!wait_for_sdl_event(&ev) && waits == 4);
    list_remove(&item);
    index = SDL_JoystickAttachVirtual(SDL_JOYSTICK_TYPE_GAMECONTROLLER, 4, 12, 1);
    assert(index >= 0 && (pad = SDL_JoystickOpen(index)));
    assert(!SDL_JoystickSetVirtualButton(pad, 1, 1));
    for (i = 0; i < 40; ++i)
        if (wait_for_sdl_event(&ev) && ev.type == SDL_JOYBUTTONDOWN && ev.jbutton.button == 1) break;
    assert(i < 40 && waits == 5 + i && polls == 1);
    SDL_JoystickClose(pad);
    assert(!SDL_JoystickDetachVirtual(index));
    SDL_PumpEvents();
    SDL_FlushEvents(SDL_FIRSTEVENT, SDL_LASTEVENT);
    assert(!SDL_NumJoysticks());

    ev.type = SDL_USEREVENT + 3;
    assert(SDL_PushEvent(&ev) == 1);
    assert(wait_for_sdl_event(&ev) && ev.type == SDL_USEREVENT + 3 && polls == 1);
    assert(!rename("dev/input", "dev/old"));
    assert(!wait_for_sdl_event(&ev) && hotplug_fd == -1);
    waits = 0;
    assert(!wait_for_sdl_event(&ev) && waits == 1);
    assert(!rename("dev/old", "dev/input"));
    init_hotplug_wait();
    assert((fd = hotplug_fd) >= 0);
    assert(!sdl_bus_stop(NULL));
    assert(!wait_for_hotplug());
    assert(wait_for_sdl_event(&ev) && ev.type == quit_event);
    close(fd);
    dlclose(sdl_handle);
    SDL_Quit();
    assert(!rmdir("dev/input") && !rmdir("dev"));
    return 0;
}
