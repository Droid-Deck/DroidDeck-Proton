# DroidDeck-Proton

A GE-Proton based Proton build for **ARM64 (aarch64) Linux**, made for
[DroidDeck](https://github.com/Droid-Deck/DroidDeck): Valve's Steam client in an Arch Linux ARM rootfs,
running Windows games through ARM64 Proton with FEX.

> [!Important]
> DroidDeck-Proton is an unofficial build. It is **not** GE-Proton, Proton-CachyOS or Valve's Proton and is
> not affiliated with GloriousEggroll, CachyOS or Valve. Please report problems here, not to those projects.

## Install

1. Download `DroidDeck-Proton-<version>-aarch64.tar.gz` from [Releases](../../releases).
2. Extract it into Steam's `compatibilitytools.d` folder.
3. Restart Steam and pick **DroidDeck-Proton &lt;version&gt;** as the game's compatibility tool.

## What's inside

DroidDeck-Proton is GE-Proton (DXVK, vkd3d-proton, FEX, protonfixes, media stack and the `proton`
script, unchanged) with Wine built in eight tiers. Each tier is a tag on the Wine branch, so any one of
them can be bisected or turned off on its own.

| Tier | Contents | Tag |
|---|---|---|
| 1 | Valve Proton Wine, `bleeding-edge` | `bp-11.19-tier1` |
| 2 | Everything GE-Proton11-19 applies to Wine | `bp-11.19-tier2` |
| 3 | CachyOS game fixes GE doesn't already carry | `bp-11.19-tier3` |
| 4 | CachyOS futex spin lock series (new in 11-19.1) | `bp-11.19-tier4` |
| 5 | Our portable fixes from the Bannerlator layers | `bp-11.19-tier5` |
| 6 | DroidDeck esync, built in | `bp-11.19-tier6` |
| 7 | SD card fixes (games on `noexec` storage, drive-root copies) | `bp-11.19-tier7` |
| 8 | .NET mod loaders on ARM64 (upstream Wine fix, since 11-11.2) | `bp-11.19-tier8` |

Up to 11-14.x the tiers were numbered 1–7: the futex spin lock is a new tier 4, so our fixes, esync, the SD card
fixes and the .NET fix moved up by one. Up to 11-10.1 tier 7 was the DirectShow FMV row order fix. GE-Proton11-11
carries the same fix (`ge-video-rework/0096`), so it is part of tier 2 now.

Wine source: [`The412Banner/proton-wine`](https://github.com/The412Banner/proton-wine), branch
`banner-proton/11.19` (the `wine` submodule). Versions and pins: `banner-proton/VERSION` and `banner-proton/PINS`.

_Formerly Banner-Proton; releases up to 11-7.2 used the old name._

<details>
<summary><b>Pins (11-19.1)</b></summary>

| Component | Commit |
|---|---|
| GE-Proton (`proton-ge-custom` tag `GE-Proton11-19`) | `ba902ccae8f8a56cce149154490078c8f0b780be` |
| DXVK (`v3.2.1`, plus `patches/dxvk` = `tools/dxvk/patches` of Droid-Deck/DroidDeck at `DXVK_PATCHES_REF`) | `83247ae03db742faee609d31619a86dcdbfe0a3e` |
| VKD3D-Proton (`v3.2`, plus `patches/vkd3d-proton` = `tools/vkd3d-proton/patches` of Droid-Deck/DroidDeck at `VKD3D_PATCHES_REF`) | `16ff748bd71a8662ac993fdf66f79370357608c4` |
| Valve Wine `bleeding-edge` (same as GE, 2026-12-11) | `7f082c6bc0fefc57c20b6081f65046a22ee8441e` |
| FEX (`FEX-2612.1`, plus `patches/fex` = `tools/fex/patches` of Droid-Deck/DroidDeck at `FEX_PATCHES_REF`) | `89de358992ff7d14a789010f320d067866d9697d` |
| CachyOS Wine `cachyos_11.0_20261203/main` (release `cachyos-11.0-20261203-slr`; 4 tier 3 picks, tier 4) | `2f5e30a7f25bdfebfff2f224f9aec2787f1b559e` |
| CachyOS Wine `cachyos_11.0_20261014/main` (release `cachyos-11.0-20261015-slr`; 20 tier 3 picks) | `cd14106e4fc0f96006005b07985e49cc1517e9c0` |
| CachyOS Wine `cachyos_11.0_20261014/dev` (unreleased; two HID commits in tier 3) | `c3808057d6` |
| DroidDeck-Proton Wine `banner-proton/11.19` (+ the winex11 offscreen-check cache) | `d234818bb65b8dd15b5225025cc4f38839543b07` |

vkd3d (`3d463080`), d7vk (`74eb356e`), dxvk-nvapi (v0.9.3-28), dxvk-igdext, lsteamclient, wineopenxr, protonfixes
(`d16426b3`), sbc and piper-phonemize are GE-Proton11-19's pins.

11-19.1 moves to GE-Proton11-19 (GE-Proton11-15 to 11-19; GE marked 11-15 and 11-18 as bugged: a DXVK shader
miscompile our DXVK v3.2.1 does not have, and an 11-18 build that missed some of GE's patches) and carries every fix
of 11-14.8. Kept as on 11-14.8: FEX-2612.1 with `patches/fex`, DXVK v3.2.1 and VKD3D-Proton v3.2 with the shared
patch series (GE's newer FEX, DXVK and VKD3D-Proton pins and its two new VKD3D-Proton patches are not taken), d8vk
and D7VK opt-in (`PROTON_DXVK_D3D8=1`, `PROTON_USE_D7VK=1`; GE's new KnownDLLs step for D7VK comes with them), and
tier 3's Wuthering Waves hack. Tiers 3 and 5–8 are cherry-picked onto `banner-proton/11.19` unchanged (`git
range-diff` identical). New: four CachyOS picks in tier 3, the futex spin lock as tier 4, and a wine.inf fix in tier
5 (Valve `2f1d5923` wrote the arm64 and x86 VC runtime keys under `Runtimes\x64`). Changes to our own patches:
`ntdll-wine-files-not-readonly.patch` is gone, because GE-Proton11-19 has the same MapleStory fix
(`ntdll-dont-report-wine-install-files-as-read-only`, GE `51b454ec`); `winedmo-flush-parser-on-drain.patch` is rebased
onto GE's own parser flush on drain (`ge-video-rework/0143`, Alexandre Derumier) and replaces it, since ours also keeps
packets the decoder refuses for later; `ntdll-skip-listing-case-folding-dir-for-missing-file.patch` now probes for a Wine
reparse point (`<name>?`) before it skips the folder listing, which GE's single-pass reparse lookup needs;
`dirt-telemetry-sendto-closed-socket.patch` follows Valve's new `WS2_sendto()` argument; the offscreen-check cache reuses
only the `needs_offscreen_rendering()` answer within its interval, so GE's new "a present takes the client window" still
happens. The server protocol is 941 (`server-bump-protocol-version-for-11-19.patch`): Valve changed the `recv_socket`
reply without a bump, which would have left 11-19 and 11-14.x both at 940. Valve's new Linux thread priority mapping
(`3c750645`) is unchanged; it can give threads that lower their priority a positive nice value. For an A/B speed test
the Wine branch `banner-proton/11.19-nolock` is the same Wine without tier 4.

In 11-14.8 (PR #38): vkd3d-proton reports D3D12 feature level 12_0 on GPUs without Tiled Resources Tier 2
(`patches/vkd3d-proton/0004`). Turnip exposes sparse 2D images only on Adreno 7xx gen3 and newer, so the Adreno 740,
650 and older stopped at 11_1 and games that ask for a 12_0 adapter (Hades II, Kingdom Come: Deliverance II) refused
to start. The reported tiled-resources tier is unchanged.

11-14.1 moves to GE-Proton11-14 (GE-Proton11-13 and its hotfix) and carries every fix of 11-12.8 and the ones
merged after it (below). Tiers 3–7 and the offscreen-check cache are cherry-picked onto `banner-proton/11.14`
unchanged (`git range-diff` identical), the deferred Wine patches apply at build time as before, and the FEX
patches are rebased onto FEX-2611-68. Changes to our own patches: `ntdll-arm64ec-get-context-null.patch` is re-placed
on Valve's new ARM64EC `NtGetContextThread` (XState support); `patches/fex/0001` drops its fetch-fault address half,
which FEX does itself now (partial instruction fault decoding, FEX `b65c96b7` and `511f5835`); `patches/fex/0005` and
`0013` are re-placed on the new FEX code; the NuGet onnxruntime workaround for piper (#37) is gone because
GE-Proton11-14 builds piper-phonemize itself. Not taken from GE-Proton11-14 for now: d8vk and D7VK as the default for
D3D8 and 32-bit ddraw games; `PROTON_DXVK_D3D8=1` and `PROTON_USE_D7VK=1` turn them on, as in 11-12.

`patches/wine-hotfixes/pending/ntdll-share-large-image-pages.patch`: every private PE section was read into anonymous
memory in every process, so several processes loading the same large DLL each kept their own copy, which can only be
swapped, until the system ran out of memory and killed the program. Images of 8 MiB or more are now copied once into a
page-aligned cache file in the prefix (`.image-cache`) and mapped copy-on-write from it, so clean pages are shared
between processes, can be dropped instead of swapped, and survive between sessions. The cache is skipped when it cannot
be mapped executable. When adding execute permission fails on written file pages, only those pages move to anonymous
memory.

`patches/wine-hotfixes/pending/ntdll-allow-reserved-file-views-past-end-of-file.patch`: Windows lets a MEM_RESERVE view
of a data file section reach past the end of the file, leaving the extra pages reserved, and committing them grows the
file. Wine refused the view, so every LMDB database opened for writing failed with "Access denied" and programs that keep
caches in LMDB rebuilt them on every start. The file part is now mapped and the rest reserved until it is committed.

The four `patches/wine-hotfixes/pending/ntdll-*` system call write patches (system call writes into emulator
protected pages, reporting them to the emulator, cross-process emulator work in a syscall callback and notifying the
emulator of current-process writes): FEX write-protects pages it translated code from, so a system call output buffer,
a ReadFile into such a page or a self write through NtWriteVirtualMemory faulted where Windows succeeds. The page is now
made writable for the write and the emulator drops the code translated from it. They pair with FEX patches 0051 to 0056.

11-14.4 is 11-14.2 plus an x86_64 build and the Wine fixes it needs (PR #51, PR #52). 11-14.3 was only ever a
prerelease of the ARM64 archive. Each release now carries
`DroidDeck-Proton-<version>-x86_64.tar.gz` next to the ARM64 archive, built from the same commit, for programs whose
anti-cheat only runs in an x86-64 Wine. Five patches in `patches/wine-hotfixes/pending/` make that Wine work on hosts
with a 39-bit user address space: `ntdll-fixed-allocations-above-host-address-limit.patch` lets a fixed allocation above
the host limit succeed when the host can map it; `ntdll-treat-syscalls-from-host-code-as-native.patch` and
`ntdll-keep-libc-in-native-syscall-dispatch-range.patch` keep Linux syscalls from host libraries below
`0x700000000000` out of the NT syscall dispatcher; `ntdll-retry-blocking-signals-dropped-by-a-tracer.patch` retries a
`rt_sigprocmask` call once when a tracer dropped it, so one dropped call no longer leaves the thread restoring an
uninitialised signal mask; and
`ntdll-map-pe-header-from-file-under-emulation.patch` maps the header of a sectioned image from its file off aarch64
hosts, as upstream Wine does. The ARM64 build takes the same patch set; the syscall dispatch and header patches only
change x86-64 code.

11-14.2 is 11-14.1 plus two Wine fixes. `patches/wine-hotfixes/pending/services-windows-pipe-timeout.patch`: services.exe
gives a service 30 seconds to reach `StartServiceCtrlDispatcher`, as Windows does, instead of 10, and reads
`ServicesPipeTimeout` stored as a DWORD, so launcher services that start slowly under emulation are no longer killed and
restarted in a loop (PR #48). `patches/wine-hotfixes/pending/winebus-preserve-signal-handlers-when-initializing-sdl.patch`:
SDL no longer replaces winedevice.exe's default SIGTERM action, so the process tree ends when the session closes it
(backport of the upstream Wine fix, PR #47).

11-12.1 moves to GE-Proton11-12 and carries every fix of 11-11.11 below: tiers 3–7 and the offscreen-check cache are
cherry-picked onto `banner-proton/11.12` unchanged except the esync tier (ported, see tier 5), and the deferred
Wine and FEX patches apply at build time as before. The 32-bit lost wake fix (11-11.5) is rebased onto GE's newer
stale-alert fix. The three GE master fixes 11-11.1 took early are GE's own now. New in 11-12.1 besides GE-Proton11-12:
two CachyOS HID fixes (tier 3) and K11MCH1's FEX load fixes (`patches/fex/0013` and the rpmalloc patch, PR #9: translated
code kept on empty reads, one 128 MB code buffer, fewer waits on Wine's memory lock).

Also new in 11-14.1 (merged after 11-12.8): one fix for Death Stranding Director's Cut crashing when a graphics setting is applied.
`patches/wine-hotfixes/pending/mmdevapi-skip-death-stranding-code-hooks-on-arm64ec.patch`: the game's
controller-effects hooks patch its settings code to call register-preserving x86-64 thunks, which ARM64EC builds replace
with plain C functions, so the game resumed with clobbered registers. The hooks are now skipped on ARM64EC; BB's
controller-speaker routing stays off there.

Also new in 11-14.1: one fix for Call of Duty: Black Ops III crashing about 20 seconds after start.
`patches/wine-hotfixes/pending/ntdll-arm64ec-fill-hybrid-pointers-in-image-copies.patch`: the game's Arxan protection maps
gdi32.dll a second time and calls into that copy, whose ARM64EC dispatch pointers only the loader fills in, so the
game jumped to address 0. A second mapping of a loaded hybrid DLL now takes those pointers from the loaded instance.

Also new in 11-14.1: one FEX fix for relocated 32-bit DLLs whose code reports as read-only.
`patches/fex/0014`: with DEP off, a DLL that misses its preferred base is fixed up by switching its sections to
read-write and back. FEX kept those pages marked as DEP-promoted after execute access returned, so its next trap
reprotected them as `PAGE_READONLY` and hooking libraries refused to patch them. The mark is now dropped once the
range is executable again.

Also new in 11-14.1: two ntdll fixes. `patches/wine-hotfixes/pending/ntdll-arm64ec-get-context-null.patch`:
the ARM64EC `NtGetContextThread` returns `STATUS_ACCESS_VIOLATION` for a NULL context, as Windows does, instead of
faulting in ntdll (Crash Bandicoot N. Sane Trilogy stopped at its title screen, PR #24).
`patches/wine-hotfixes/pending/ntdll-futex-entry-pool.patch`: `RtlWaitOnAddress()` takes its queue entry from a static
pool instead of the waiter's stack, so a thread killed during a wait no longer leaves a freed entry that hangs every
later wait on that queue (Forza Horizon 6 loading screen, PR #30).

11-12.8 is 11-12.7 plus two winedmo fixes for H.264 videos decoded to the end.
`patches/wine-hotfixes/pending/winedmo-flush-parser-on-drain.patch`: draining a decoder also sends the access unit
FFmpeg's H.264 parser still holds, so a video's last frame is no longer lost. Burnout Paradise Remastered waited for
the last frame of its first intro video forever and now plays both intros (PR #13).
`patches/wine-hotfixes/pending/winedmo-accept-input-after-drain.patch`: once a drain has returned every frame, the
decoder takes new input again without waiting for a flush, so a client that drains and keeps feeding the same decoder no
longer gets `MF_E_NOTACCEPTING` forever (PR #14).

11-12.7 is 11-12.6 plus one fix for slow starts from removable storage.
`patches/wine-hotfixes/pending/ntdll-skip-listing-case-folding-dir-for-missing-file.patch`: when a file is missing from
a folder whose filesystem already matches names without regard to case, ntdll reports it missing straight away instead
of reading the whole folder to look for a differently cased name (PR #26).

11-12.6 is 11-12.5 plus two fixes for slow starts, most visible when the program is installed on removable storage.
`patches/wine-hotfixes/pending/ntdll-skip-xattr-queries-on-unsupported-filesystems.patch`: once a filesystem reports
that it has no extended attributes, ntdll stops asking it for the DOS attribute on every file.
`patches/wine-hotfixes/pending/ntdll-server-reuse-closed-private-events.patch`: closing an unnamed, unshared event keeps
its handle and sync fd for the next `NtCreateEvent`, so a create and close pair no longer costs two server requests
(server protocol 940) (PR #19).

11-12.5 is 11-12.4 plus two ntdll fixes for programs that create, wait on and close events in a tight loop across
threads. `patches/wine-hotfixes/pending/ntdll-server-return-event-sync-fd-on-create.patch`: `create_event` returns the
in-process sync fd with the handle, so the first wait or signal needs no second server request (server protocol 939).
`patches/wine-hotfixes/pending/ntdll-close-sync-handle-outside-fd-cache-mutex.patch`: `NtClose` no longer holds
`fd_cache_mutex` across the server request for events, mutexes and semaphores, so other threads keep running (PR #17).

11-12.4 is 11-12.3 plus two Wine fixes. `patches/wine-hotfixes/pending/ntdll-arm64ec-process-breakpoint-rip.patch`:
ntdll's ARM64EC process breakpoint handler steps over its `brk` at the AMD64-layout context's `Rip`, so games that debug
a copy of themselves (Metal Gear Solid V: Ground Zeroes) no longer raise the same breakpoint forever at startup (PR #16).
`patches/wine-hotfixes/pending/server-directory-users-ace.patch`: directories the owner can read get a read and execute
ACE for Users, so Steam's DRM helper (`steamservice.exe /runfunc`) finds one and old Steam DRM games stop failing with
error 55 (PR #12).

11-12.3 is 11-12.2 plus winex11 text-field reporting (`patches/wine-hotfixes/pending/winex11-report-ime-context-focus.patch`):
winex11 implements `EnableIMEContext`, so when the focused window gains or loses an input context (a game's chat or search
box), it writes `agent/wine-ime.json` for DroidDeck, which opens its chat input for that box.

11-12.2 is 11-12.1 plus the ARM64X import thunk fix (`patches/wine-hotfixes/pending/winebuild-arm64x-import-thunk-hotpatch.patch`):
winebuild writes Microsoft's hotpatchable thunk shape into ARM64X DLLs and keeps the last thunk of a section inside it
after strip, and ntdll's ARM64EC call check follows that shape, so x86-64 hooks on system DLL exports land and ARM64EC
callers still skip the emulator.

History on GE-Proton11-11: 11-11.2 is 11-11.1 plus
tier 7. 11-11.3 is 11-11.2 plus the WoW ARM64EC game patch. 11-11.4 is 11-11.3 plus Android shared-storage file ownership.
11-11.5 is 11-11.4 plus the 32-bit lost wake fix (Battle.net freezes). 11-11.6 is 11-11.5 plus the winex11
offscreen-check cache for DroidDeck's Performance mode: off unless `WINE_OFFSCREEN_CHECK_MS` is set (DroidDeck sets
100 only with Performance mode on), so the present path does not ask wineserver for the window's relatives twice a frame.
11-11.7 is 11-11.6 plus Wine's own DLLs no longer reported read-only (MapleStory copies ws2_32.dll and crashed).
11-11.8 is 11-11.7 plus Android's shared storage treated as case-insensitive, so creating files in a large folder there
no longer lists the whole folder each time (Battle.net installs into a Games folder slowed to about 100 KB/s).
11-11.9 is 11-11.8 plus Dmage22's FEX-D2 fixes for Blizzard's protected loaders in the bundled FEX (`patches/fex`,
applied on top of the FEX pin at every build). StarCraft Remastered's 32-bit client no longer faults in `ClientSdk.dll`
when it starts.
11-11.10 is 11-11.9 plus a ws2_32 game patch for DiRT 3 and DiRT Showdown: with their motion telemetry on, a `sendto()`
on the socket they closed at the end of a race (or when leaving Joyride) reports 0 bytes sent instead of failing with
error 10038, which stopped the game.
11-11.11 is 11-11.10 plus 32-bit executables loaded at their preferred base again. Only 64-bit `.exe` files are
relocated to the top of the address space now, so older 32-bit games and their loaders find themselves at the address
they were built for, as on Valve's Proton. A loader that starts a 32-bit game suspended can read and patch it at
0x400000 again.

</details>

<details>
<summary><b>Tier 2 – GE-Proton</b></summary>

All of GE-Proton's Wine patching at `GE-Proton11-19` (`ba902cca`), applied by GE's own `protonprep`
Wine section on tier 1, one commit per section: configure revert, EM-11 wine-wayland + wineopenxr + EM fixups,
wine-staging (with GE's exclusions and rebased sets), game patches, hotfixes, pending upstream patches
and GE's custom patches (FSR, Reflex, OptiScaler, video rework, DS5 haptics, Bluetooth LE, …). Everything
applied cleanly. The `Verify wine tier 2` workflow re-runs GE's section on tier 1 and checks the result
matches tier 2 plus its follow-ups.

New in GE-Proton11-15 to GE-Proton11-19:
- Valve Wine bleeding-edge 2026-12-11: ARM64EC looks up function tables in a cached table of loaded modules, the
  ARM64EC `SystemFirmwareTableInformation` call checks its buffer first, the FEX SVE predicate setup after signals is
  reverted, Linux thread priorities follow Windows priorities (nice values), socket ECN/TOS options, VC runtime 14.51,
  the Steam library's drive root is no longer a reparse point on the game's device
- ntdll and wineserver: a client reconnects when an exiting wineserver resets the connection, process views in an rb
  tree (faster map/unmap with many views), DLLs without a relocation table relocated (Atelier Yumia), the EA app's
  admin-token session fix, Wine's own files not read-only (MapleStory), one directory pass for reparse points, a coarse
  monotonic clock for Black Ops III when the clock source is not TSC (always on ARM; `WINE_COARSE_MONOTONIC_CLOCK=0`
  turns it off)
- controllers: DualSense and DualShock 4 Bluetooth fixes, the joystick of a keyboard ignored
  (`PROTON_ENABLE_KEYBOARD_GAMEPADS=1` keeps it), XInput no longer blocks on a stale read, opt-in
  `PROTON_XINPUT_ASYNC_POLL=1`, DirectInput force-feedback offsets (wheels), input lost on focus loss
- video: MS-MPEG4 and Indeo 3/5 decoders, YVU9, Unity/H.264/seek fixes, VRChat HLS and RTMP streams (FFmpeg crypto,
  rtmp and rtmps protocols), the H.264 parser flushed on drain (Burnout Paradise; our fix replaces it, see the pins)
- windowing: about 45 Wine-Wayland patches, X11 fullscreen GL window fixes (pillarboxing, scaled child windows),
  the Steam overlay inside OpenGL frames on Wayland, message-only windows kept out of activation (The Finals)
- other: file dialog fixes, RFC 3161 timestamps in wintrust, cookies with only max-age kept (FFXIV launcher),
  `PROTON_PRELOAD_DLLS`, the 2 GB limit of `GlobalMemoryStatus` with forced large-address-aware

Earlier, in GE-Proton11-13 and its hotfix GE-Proton11-14:
- Valve Wine bleeding-edge 2026-11-21: ARM64EC and WoW64 x86 AVX state (XState) support, the reply pipe closed
  before the first server request (WineHQ 60663), an fsync alert fd fix, `NtUserPrintWindow` without WM_PRINT,
  time zone updates, Vulkan 1.4.363
- threads: a killed thread is no longer queued for freeing twice, and a stale fd no longer turns a new thread's
  request into `STATUS_INVALID_CID`
- controllers: Bluetooth DualSense and DualShock 4 shown to games as USB, Sony pads kept on SDL with hidraw off,
  FlatOut 2 XInput loader-lock hang, Le Mans Ultimate wheels
- video: about 25 playback fixes (HEVC decoder, Windows Media Player for WPF, EVR, qasf, RGB565/555 output)
- audio: opt-in `winepipewire.drv` (`PROTON_USE_PIPEWIRE=1`, from CachyOS), a built-in MIDI synth with the
  GeneralUser GS soundfont
- windowing: Wayland cross-process swapchain fixes, xdg-decoration v1, `PROTON_NO_XIM` works again, fewer server
  requests from `GetCursorPos` (`em-fixups/0076`), the native HDR colorspace is opt-in (`WINE_WAYLAND_HDR_NATIVE=1`)
- games: Witcher 3 stutter, Battlefield 4 PunkBuster stall, Stronghold Crusader HD, RuneScape black screen (11-14),
  Inno Setup (GOG) installers with full x87 precision on aarch64

Earlier, in GE-Proton11-12:
- Valve Wine bleeding-edge 2026-10-31 and later: XInput rescans controllers only when a device could have
  changed (replaces the Far Cry 4 and Witcher 3 hacks), thread pool worker timeout 60 s, Voice Capture DSP
  (`mfwmaaec`) audio capture, HID input reports cut to their declared length
- controllers: DualSense haptics and adaptive triggers together over USB in Final Fantasy VII Rebirth and the
  Horizon games (GE #860), Armored Core VI through the Steam Input fallback, `PROTON_STEAM_INPUT_XBOX_PROMPTS`
  (GE #841), Where Winds Meet touchpad (GE #829)
- windowing: Hyprland fullscreen regression (GE #871), Fcitx5 IME freeze on Wine-Wayland (GE #798), a present/focus
  deadlock (GE #908), animated cursors (GE #919), X11 pointer-grab hang (GE #920, Syrupdesu), Cinnamon title bars
  (GE #767), DayZ device creation on Wayland with an OpenXR runtime installed (GE #852)
- video: MSFS 2024 intro speed (GE #389), AAC intros stopping (GE #882), The Godfather FMV flicker (GE #909, AITUS95),
  arcade and Konami movie fixes (aderumier), khdays-port cutscene deadlock (GE #899), VRChat RTSP streams (l12436)
- ntsync: a mutex a process closed while one of its threads still waited on it is abandoned when that thread dies
  (Jason Eggleston, WineHQ 60524)
- the three GE master fixes 11-11.1 took early are part of it: the Space Marine 2 stale-alert fix (now with its
  test, GE `960acd0a`), winewayland OpenVR/OpenXR device extensions (GE #852), lsteamclient's Sony fallback

Earlier, in GE-Proton11-11 (hotfix): games no longer freeze when a video is skipped while MPEG-1 audio plays
(GE #865), MPEG-1 video through AMStream no longer upside down (GE #863), no heap corruption from
scaled video frames (GE #864, aderumier), vkd3d-proton no longer trips Easy Anti-Cheat in Star Citizen
and Hunt: Showdown (GE #858), Star Citizen AMD AGS override removed, protonfixes update (Star Citizen
.NET 4.8, mod loaders, Windows version re-applied after winetricks).

Earlier, in GE-Proton11-10: Valve Wine bleeding-edge 2026-10-16 (upstream syscall emulation for EAC/EOS
launchers, x86_64 only), ACE anti-cheat driver fixes (ntoskrnl, lsass SamSs stub; Arknights: Endfield),
Star Citizen's bundled AMD AGS, faster shared SRW lock releases, llvm-libc fixes, the PlayStation
controller XInput fallback no longer rescanning HID devices on every poll, Bluetooth DS4/DualSense
rumble through the fallback, KWin per-monitor HDR state and owned-popup destruction fixes
(`em-fixups/0071`, `0072`), MonoGame song replay fix (`ge-video-rework/0093`, `0094`).

GE's non-Wine changes arrive through the merge of `GE-Proton11-19`: vkd3d 2.2-110, DXVK-NVAPI 0.9.3-28, D7VK
`74eb356e` with two D7VK patches, protonfixes `d16426b3`, FEX's `share/fex-emu` copied into the build, the
Wayland Steam overlay bridge for OpenGL games, and Ubisoft Connect `uplay://` fixes. Not taken: GE's FEX `8d41b19f`,
DXVK `167f9de1` and VKD3D-Proton `91320c71` and its patches 0005 and 0006 (we keep FEX-2612.1, DXVK v3.2.1 and
VKD3D-Proton v3.2 with the shared series). Earlier, with GE-Proton11-14: DXVK v3.1.1-235, VKD3D-Proton v3.1-83,
OpenXR SDK 1.1.63, Xalia 0.5.1, the sbc and piper-phonemize components; with GE-Proton11-12: the D7VK
DirectDraw/D3D7 rework.

</details>

<details>
<summary><b>Tier 3 – CachyOS</b></summary>

Cherry-picked (`-x`) from CachyOS Wine: 20 from CachyOS `cd14106e` (release `cachyos-11.0-20261015-slr`),
carried unchanged since 11-11.11, two from CachyOS's unreleased `cachyos_11.0_20261014/dev` (`c3808057d6`), and
four new in 11-19.1 from `2f5e30a7` (release `cachyos-11.0-20261203-slr`):

- ntdll: `WINE_DISABLE_SFN` option (Yakuza 5 cutscenes) – Pedro Nishiyama
- win32u: opaque webviews for Wuthering Waves – NelloKudo
- pdh: no access violation in PdhCloseQuery on a bad handle; powrprof: stub PowerReadACValueIndex – Ziia Shi
- ntdll: SystemPowerInformation semi-stub, RtlAreLongPathsEnabled – Etaash Mathamsetty
- mountmgr.sys: StorageDeviceTrimProperty stub – Jactry Zeng
- d3d8: valid box in vertex/index buffer Lock – Stefan Dösinger
- ddraw: enumerate the ramp device; pass the active device to material_activate – Elizabeth Figura, Rémi Bernon
- wined3d: pixel-format fixes – Elizabeth Figura, Zhiyi Zhang, Patrick Zacharias
- xaudio2_7: Darksiders Warmastered crash workaround – NelloKudo
- mfplat: R8_UINT in MFCreateDXGISurfaceBuffer – Nikolay Sivov
- setupapi: initialize the Service value size when checking for winehid devices – M0n7y5 (new in 20261014)
- crypt32: keep the order of authenticated attributes when verifying signatures, with tests (WineHQ MR
  11824: FL Studio, Genshin Impact / Zenless Zone Zero CN editions) – Michael Nelson (new in 20261015)
- winebus.sys: an error for IOCTL_HID_GET_STRING when a device has no serial number; hidclass.sys: multi-TLC
  child devices named after the FDO instance id, not the serial number – Ivo Ivanov (from the dev branch, new in 11-12)
- win32u fshack FSR1: barriers on the FSR image with the right final layout (black screen), RCAS loads clamped to the
  image – pythonlover02 (new in 11-19.1; only with `WINE_FULLSCREEN_FSR`)
- ntdll: `get_unix_full_path()` ignores files without a name (WineHQ bug 60781); wine.inf: `.reg` files open with
  `regedit.exe` without a system32 path (bug 60772) – Alexandre Julliard (upstream, new in 11-19.1)

CachyOS reverted the Wuthering Waves webview hack in 20261203 (`18bec8a5`) and moved the game to a Proton-side fix; the
hack stays here for now. Not picked in 11-19.1: CachyOS's wineserver rbtree commits (upstream `3217449b`, `6a4b4322`),
because tier 2 has the same change (GE `em-fixups/0078`); its audio rewrite (PipeWire/mmdevapi hotplug, spatial audio),
Etaash's Wine-Wayland series, the x86_64-only Unity syscall stack fix and NVIDIA/AMD-only options.

**Not picked:** the dev branch's setupapi "fail `SetupDiGetDeviceInterfaceAlias` instead of aborting" (GE carries the
same author's full implementation, `proton-ds5-haptic/0102`, Fabian Wosar); its winepipewire/mmdevapi hotplug and USB
instance-id series and coreaudio (CachyOS's audio stack); anything GE or Valve Wine already carries (CachyOS 20261014's crypt32 certificate-chain
and schannel fixes, the ACE anti-cheat fixes); win32u "don't decorate maximized windows" (same line as GE's
frameless-window change), and CachyOS 20261015's revert of it; CachyOS 20261015's winewayland owned-popup
reparenting (written against CachyOS's wine-wayland, conflicts with GE's EM-11 tree); x86_64-only code (EAC/EOS syscall
forwarding); changes that conflict with GE's winedmo video rework; branding/policy defaults (fsync on,
Windows 11, version string, font smoothing); larger features left for later (winepipewire, futex
tuning, FSR4/MLFG, kernel-object series, LTO/clang). The futex tuning is tier 4 since 11-19.1.

</details>

<details>
<summary><b>Tier 4 – CachyOS futex spin lock (new in 11-19.1)</b></summary>

Cherry-picked (`-x`) from CachyOS `2f5e30a7`. This is the lock under every SRW lock, critical section, condition
variable and `WaitOnAddress` of ARM64EC processes:

- adaptive spin (64 spins, then `NtYieldExecution`), 1024 futex queues instead of 256, a mixed hash to pick the queue
  (in CachyOS since 20261015), acquire/release barriers instead of full ones and `isb` instead of `yield` as the
  spin pause on ARM (2026-12-11) – Marc-Aurel Zent (CodeWeavers)
- the upstream WineHQ header commits it needs: `BitScanForward64`/`BitScanReverse64`, `__popcnt`, Interlocked
  intrinsic defines – Alexandre Julliard

Not upstream WineHQ, Valve or GE. It has its own tier so it can be measured: the Wine branch
`banner-proton/11.19-nolock` is `banner-proton/11.19` without tier 4 (tiers 5–8 cherry-picked onto tier 3, tags
`bp-11.19-nolock-tier5..8`).

</details>

<details>
<summary><b>Tier 5 – Our fixes (Bannerlator layer v14)</b></summary>

- `WINE_FORCE_SSBS` switch on top of Wine MR 12262 (`=0` restores the old behaviour)
- `WINEVMEMMAXSIZE` (MB): cap a single NtAllocateVirtualMemory (inert when unset)
- ntdll: bounds-check `RtlIsEcCode` (Denuvo unwinding loop, Need for Speed Heat)
- mf/topology_loader: restore the upstream type when optional insertion fails – NelloKudo
- sharedgpures.sys: earlier shared-resource protocol (D3D9→D3D11 video on DXVK < 3.0)
- rsaenh: hold the public key during CPVerifySignature
- gdiplus: clamp degenerate spans instead of asserting (EA app installer)
- xinput: survive a transient WAIT_FAILED in the update thread
- win32u: MAX_FONT_HANDLES 5000 → 32768
- GE game fix `dai_xinput` (Dragon Age: Inquisition controller, SteamGameId 1222690 only)
- wine.inf: the arm64 and x86 VC runtime keys under their own names again (Valve `2f1d5923` wrote `Runtimes\x64`
  three times; installers that check `Runtimes\x86` ran the VC++ redistributable again) – new in 11-19.1

**Not carried:** winegstreamer and media fixes that GE's winedmo rework replaces or already covers,
fixes Valve Wine already has, and everything Android/bionic-specific.

</details>

<details>
<summary><b>Tier 6 – DroidDeck esync</b></summary>

`droiddeck-esync/patches/valve-11/0001-droiddeck-esync.patch` from
[Droid-Deck/DroidDeck-Components](https://github.com/Droid-Deck/DroidDeck-Components) `780ab619de`
(maxjivi05). On `banner-proton/11.12` it is ported to GE-Proton11-12's in-process mutex change (Jason Eggleston,
GE `6161ec53`): the client cache entry keeps both GE's serial and esync's shared-memory index, and the server destroys
an esync object before GE's ntsync orphan check. Adds eventfd/shared-memory sync to wineserver and ntdll (Elizabeth
Figura's esync design), so no separate esync pack is needed. Sync order stays ntsync → fsync → esync
(`WINEESYNC`) → server; the log says `droiddeck-esync: up and running.` when esync is used. No wineserver
request or ntdll.so export changes (CI checks both).

</details>

<details>
<summary><b>Tier 7 – SD card fixes (Arihany)</b></summary>

From our Wine 11 port (`proton-wine` `proton_11.0`, `497c384f`), offsets only:

- **ntdll – PE images in anonymous memory** (`virtual.c`; originally GameNative's). Private image
  mappings are read into anonymous memory instead of `mmap`ed, so games on a `noexec` mount (an Android
  SD card) start instead of failing with "noexec filesystem?".
- **shell32 – drive-root copies** (`shlfileop.c`). A bare root like `D:\` keeps its backslash, so
  `SHFileOperation` copies between drive roots no longer crash.

Not taken: the `LC_ALL=C.UTF-8` default (bionic-only; DroidDeck uses glibc).

</details>

<details>
<summary><b>Game patch – WoW Forever ARM64EC</b></summary>

Deferred build-time patch for **`WowB-ARM64.exe`** (ARM64EC) on aarch64 — not committed in the `wine` submodule:

[`patches/game-patches/wow-forever-arm64ec-ntdll.patch`](patches/game-patches/wow-forever-arm64ec-ntdll.patch)

Applied after **`banner-proton/prep.sh`** by **`banner-proton/apply-deferred-game-patches.sh`**
([`.github/workflows/_group.yml`](.github/workflows/_group.yml)). Omitted from **`patches/protonprep-valve-staging.sh`**
until the same change is tagged on **`The412Banner/proton-wine`**.

| Area | What it fixes |
|---|---|
| `signal_arm64.c` | Zero `CONTEXT` before `save_context` (stale debug regs → intermittent **Game Initialization Failed: I**) |
| `asm.h` | TEB → KSDT syscall stubs; ARM64EC fallback to `__wine_syscall_dispatcher` when TEB slots are empty |
| `syscall.c` / `thread.c` | Publish dispatcher in KSDT; `ntdll_arm64ec_sync_syscall_dispatch()` on EC thread start / after `ChpeV2` |
| `env.c` | NLS section map fallback when section maps fail |
| `virtual.c` | Map-time init of `__wine_syscall_dispatcher` for manually mapped ntdll SEC_IMAGE views |

</details>

<details>
<summary><b>Game patch – DiRT 3 / DiRT Showdown telemetry (error 10038)</b></summary>

Deferred build-time patch, applied by **`banner-proton/apply-deferred-game-patches.sh`** like the WoW one:

[`patches/game-patches/dirt-telemetry-sendto-closed-socket.patch`](patches/game-patches/dirt-telemetry-sendto-closed-socket.patch)

DiRT 3 (`dirt3_game.exe`) and DiRT Showdown (`showdown.exe`, `showdown_avx.exe`) keep sending motion telemetry on the
UDP socket they closed at the end of a race and when leaving Joyride. `sendto()` fails with `WSAENOTSOCK` and the game
stops with *"sendto failed with error 10038"*; Windows does the same. For these three executables only, `sendto()` in
`dlls/ws2_32/socket.c` reports 0 bytes sent for that failure (the executable name is checked once per process). Every
other game and every other `sendto()` result are unchanged. Same behaviour as
[DiRTTelemetryErrorFix](https://github.com/RoccoC/DiRTTelemetryErrorFix) by RoccoC, based on Carsten Gottschling's fix.
Since 11-19.1 the patch follows Valve's new `WS2_sendto()` control-data argument.

</details>

<details>
<summary><b>Tier 8 – .NET mod loaders on ARM64</b></summary>

Upstream Wine `c5a96a0b6c` (Brendan Shanks, CodeWeavers; in Wine 11.4), cherry-picked by maxjivi05
(proton-wine PR #1):

- **kernelbase – `GetNativeSystemInfo()` in x64 processes** (`memory.c`). An x64 process under ARM64EC
  now gets `PROCESSOR_ARCHITECTURE_AMD64`, as on Windows, instead of ARM64. .NET 6 reported ARM64 from
  it, so MonoMod (Harmony, SMAPI, MelonLoader 0.7.x) wrote an ARM64 jump into x64 CoreCLR code and the
  runtime died with `c000001d` (FEX-Emu/FEX#6014, Droid-Deck/DroidDeck#611). Diagnosis by utkarshdalal
  (GameNative/proton-wine#94), report by whatsupbros.

</details>

<details>
<summary><b>Armada Proton fixes</b></summary>

Fixes from [Armada Proton](https://github.com/armada-os/armada-proton) `v11.0-20261203-7` (source:
`armada-os/armada` `packages/armada-proton` at `86a2db0d`) that DroidDeck-Proton did not carry, in `patches/armada/`,
applied by `patches/armada/apply.sh` at the end of `banner-proton/apply-deferred-game-patches.sh`. File names keep
Armada's numbers. What merging this branch into the fork's `main` changes is in
[docs/ARMADA_FIXES.md](docs/ARMADA_FIXES.md).

- `wine/`: 14 Wine patches. ARM64EC: the exception record passed to the exception hook (Diablo II: Resurrected),
  guard pages skipped when copying hybrid pointers, hotpatchable `GetDeviceState` (REFramework) and winevulkan loader
  functions, room above an ARM64EC thread's first stack pointer and Valve's higher 64-bit stack reverted (Immortals
  Fenyx Rising), x64 jumps to EC code followed by the call checker (Cyberpunk 2077 with OptiScaler), native exports
  of hybrid modules redirected in x64 processes (Star Wars Jedi: Fallen Order; `PROTON_NO_EXPORT_REDIRECT=1` turns
  it off), no writes above rsp in system calls (Beyond Good & Evil 20th Anniversary), x64 debug registers passed to
  FEX (Mafia III: Definitive Edition, XCOM: Enemy Unknown); the real Windows version for 64-bit redistributables on
  ARM64 (Halo MCC, Age of Empires DE), the audio period from the device (Ori and the Will of the Wisps), mfreadwrite
  block alignment, rebased onto GE's video rework.
- `FEX/`: 15 FEX patches, rebased onto FEX-2612.1 and `patches/fex`: divide error on a zero divisor (Enigma
  Protector, Breath of Fire IV), Wine's processor count kept (Divinity: Original Sin EE), code pages write-protected
  before decoding and jumps to the same block left (Java games, Slay the Spire), per-thread execute and data
  breakpoints (Mafia III: Definitive Edition, XCOM), segment overrides for LODS. `apply.sh` commits them, so FEX's
  code cache key changes and code cached by an older build is dropped.
- `dxvk/`, `vkd3d-proton/`: shader cache read fixes; up to feature level 12_2 on Turnip with caps as supported
  (`PROTON_AUTO_FEATURE_LEVEL=0` turns it off) and fair scheduling for UE5 Nanite culling (Adreno 830 GPU hang).
- `protonfixes/`: Armada's per-game fixes: Mafia: Definitive Edition (`FEX_STRICTINPROCESSSPLITLOCKS=1`, froze at
  start), full x87 precision for Batman: Arkham City GOTY and the PlayStation PC SDK games (Stellar Blade, God of War
  Ragnarök, Until Dawn, Spider-Man 2), Ratchet & Clank: Rift Apart (shader model 6_0), and Slay the Spire 2.
  The AMD Dual-Core Optimizer installer is disabled in the `proton` script, so Steam install scripts see it too.
- `proton`: builtin DLLs that a crash left empty are copied again, and copies are synced before the prefix is marked
  current (Armada `proton/0010`).

Already in DroidDeck-Proton: Wine 0001, 0003, 0004, 0007 (Code Vein, Hogwarts Legacy, Persona 5 Strikers), 0008,
0009, 0027; FEX 0002, 0003, 0011–0015, 0023. Not taken: FEX 0001 (Armada's replacement for `patches/fex`'s stale
NoExec retry); winegstreamer and winedmo patches 0012–0014 and 0016–0019 (GE's video rework has no winegstreamer
and decodes more formats than 0012 allows); Wine 0023 (WoW: Forever, DroidDeck has its own); DXVK-Sarek, Armada's
bundled FFmpeg/GStreamer, FEX launcher profiles and the game fix engine (protonfixes does that here). Feature level
fixes for Hades II, Final Fantasy Tactics and The Witcher 3 are covered by `patches/vkd3d-proton/0004`.

</details>

<details>
<summary><b>Building</b></summary>

Builds run on GitHub Actions (`ubuntu-24.04-arm`, Valve's `steamrt4` arm64 Proton SDK), like GE's
aarch64 builds.

- **`Build DroidDeck-Proton (aarch64)`** – GE's `configure.sh --target-arch=arm64`, split into parallel
  groups (graphics, FEX, misc, media → Wine, then assemble). Output is stripped (Wine-Mono debug files
  removed) and packed as `DroidDeck-Proton-<version>-aarch64.tar.gz` + `.sha512sum` in GE's layout.
  Inputs: **publish** (release from main; a published version stays on its commit), **prerelease** (not marked latest), **compare_with** (diff
  against an earlier release).
- **`Build DroidDeck-Proton (x86_64)`** – the same sources for x86-64, packed as
  `DroidDeck-Proton-<version>-x86_64.tar.gz` + `.sha512sum`. Input **publish** (from main) adds both files to
  the release of that version, which must already exist and be built from the same commit.
- **Caches** – each group's output is keyed by its sources and skipped when cached; per-group ccache;
  SDK image cache.
- **CI guards** – Wine protocol and ntdll exports unchanged; tier 4, 5, 7 and 8 fixes and the winedmo row order fix present in
  source, tier 7 in the binaries (trace strings); deferred patch markers after `apply-deferred-game-patches.sh`; no leftover
  "Banner-Proton" names.

Local builds: follow [docs/README.GE-Proton.md](docs/README.GE-Proton.md), using `banner-proton/prep.sh`
instead of `patches/protonprep-valve-staging.sh`, then run `banner-proton/apply-deferred-game-patches.sh`
before
`../configure.sh --target-arch=arm64 --build-name=DroidDeck-Proton-<version> --display-name="DroidDeck-Proton <version>"`.
That script applies the deferred patches and the Armada series.

</details>

## Credits

[Valve](https://github.com/ValveSoftware/Proton) (Proton, Wine, Steam Linux Runtime) ·
[GloriousEggroll](https://github.com/GloriousEggroll/proton-ge-custom) and GE-Proton contributors ·
[Wine](https://gitlab.winehq.org/wine/wine) and [wine-staging](https://gitlab.winehq.org/wine/wine-staging) developers ·
[CachyOS](https://github.com/CachyOS/proton-cachyos) · NelloKudo · Etaash Mathamsetty · Marc-Aurel Zent (futex spin lock) ·
pythonlover02 (FSR1 fixes) ·
Elizabeth Figura (esync, fsync, ntsync) · maxjivi05 / DroidDeck (droiddeck-esync) ·
Arihany and GameNative (SD card fixes) · Brendan Shanks, utkarshdalal, whatsupbros
(.NET fix) · arusiasotto (WoW ARM64EC fix) · Fabien Romano (winebus SDL signal fix) · Dmage22 ([FEX-D2](https://github.com/Dmage22/FEX-D2), Blizzard loader fixes) · oldschoola
([linux_maplestory](https://github.com/oldschoola/linux_maplestory), MapleStory research) · TimmyTurner51
([fh6-wine-fex](https://github.com/TimmyTurner51/fh6-wine-fex), ARM64X import thunk research) · GameNative proton-wine and Armada (system call writes into emulator protected pages) · davidluogj ([GameNative proton-wine](https://github.com/GameNative/proton-wine/pull/42), emulator stack release) · Jason A. Donenfeld (oversized MEM_RESERVE view research) · FEX-Emu, DXVK, vkd3d-proton, dxvk-nvapi, d7vk and every
patch author named in the commit history.

## License

Proton and its components keep their own licenses: see [LICENSE](LICENSE), [LICENSE.proton](LICENSE.proton)
and `dist.LICENSE` in the tarball. Wine is LGPL-2.1-or-later. DroidDeck-Proton's own scripts and patches
follow the licenses of the files they change.
