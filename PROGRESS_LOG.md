# DroidDeck-Proton progress log

Newest first. Device = AYANEO Pocket FIT-class Android handheld running DroidDeck (glibc Arch ARM rootfs + Valve's Steam client).

## 2026-12-15

### 11-19 rebase: GE-Proton11-19, Valve 7f082c6b, CachyOS 20261203 (rebase/11-19, CI pending, NOT device-tested)
- **Why:** user asked to build DroidDeck-Proton on GE-Proton11-19 (2026-12-14 14:01 EST, tag object `37128110` → `ba902cca`), keeping all our own and the team's work, plus the new CachyOS items worth taking. Read-only research first (GE 11-14 → 11-19 delta, our work checked against it, CachyOS 20261015 → 20261203 delta), then the user's "build them".
- **User's choices (fixed for this build):** keep FEX-2612.1 + `patches/fex`, DXVK v3.2.1 and VKD3D-Proton v3.2 with the shared series (GE's newer FEX `8d41b19f`, DXVK `167f9de1`, VKD3D-Proton `91320c71` not taken); keep d8vk/D7VK opt-in; keep tier 3's Wuthering Waves hack; take CachyOS's futex spin lock series in its own tier for an A/B fps test; no change to Valve's new thread-priority mapping for now (note it for the fps test). Build only: no PR, no merge, no release.
- **Backup:** `refs/backup/20261215/main-before-11-19` = main `e247a737` (11-14.8), pushed and checked before anything else.
- **Branch:** `rebase/11-19` off main `e247a737`. `405dded2` merges GE-Proton11-19 `ba902cca`: README ours; Makefile.in both (GE's `.fex-aarch64-post-build` share copy next to our unixlib version files; FEX-2612.1 installs `share/fex-emu/AppConfig` for mingw, so the copy works); protonprep keeps our dxvk/vkd3d-proton `apply_all_in_dir` and takes GE's nested dxbc-spirv reset; FEX/dxvk/vkd3d-proton pins ours; d7vk `74eb356e`, dxvk-nvapi `4fc25a58`, vkd3d `3d463080`, protonfixes `d16426b3` and the proton script's D7VK KnownDLLs step taken (D7VK stays opt-in). `7935714b` leaves out GE's new `patches/vkd3d-proton/0005` and `0006` (the dir must equal the shared series).
- **Wine:** `banner-proton/11.19` `d234818b` on The412Banner/proton-wine, tags `bp-11.19-tier1..8`:
  - Tier 1: Valve bleeding-edge `7f082c6b` (+158 on `a47c73f5`).
  - Tier 2: GE-Proton11-19's wine section run unmodified, one commit per section, 0 failed patches; protocol 938.
  - Tier 3: the 22 picks of 11.14 (range-diff identical) + 4 from cachyos-11.0-20261203-slr: FSR1 barrier fix + RCAS clamp (pythonlover02), `get_unix_full_path` nameless files, wine.inf regedit (upstream `673e09be`, `8b5e0701`). Not taken: CachyOS's wineserver rbtree pair (upstream `3217449b`/`6a4b4322`) — tier 2 already has the same change as GE `em-fixups/0078` (`a23917f6`); the cherry-pick conflicts.
  - Tier 4: the futex spin lock series (8: Marc-Aurel Zent ×5, Alexandre Julliard header prerequisites ×3), clean.
  - Tier 5: our 10 portable fixes (identical) + `e40c8d49` wine.inf: arm64/x86 VC runtime keys under their own names again (Valve `2f1d5923` copy error). `WINE_PROTOCOL_BASE` = `e40c8d49` (no protocol change after it; `make_requests` gives the committed headers).
  - Tiers 6–8: esync, SD noexec + drive root, GetNativeSystemInfo (identical).
  - Offscreen-check cache: hand-merged onto GE's `client_surface_update_offscreen(..., present)`; within the interval only the `needs_offscreen_rendering()` answer is reused, so GE's "a present takes the client window" still runs. Default still off (`WINE_OFFSCREEN_CHECK_MS`).
  - A/B: `banner-proton/11.19-nolock` `78493691` = tier 3 + the same tiers 5–8 + offscreen pair (tags `bp-11.19-nolock-tier5..8`); its diff to `banner-proton/11.19` has the same patch-id as tier 4.
- **Deferred patches (build time):** 30 apply on both Wine heads with patch(1) as the build runs it, 0 failed, protocol 941, `make_requests` unchanged after the series. Dropped `ntdll-wine-files-not-readonly` (GE has the same fix, `ntdll-dont-report-wine-install-files-as-read-only`, GE `51b454ec`). Rebased: `dirt-telemetry-sendto-closed-socket` (Valve's new `WS2_sendto()` control argument), `winedmo-flush-parser-on-drain` (onto GE `ge-video-rework/0143`, not identical: ours keeps EAGAIN-refused packets; its drain hunk replaces GE's block), `ntdll-skip-listing-case-folding-dir-for-missing-file` (probes `<name>?` before skipping the listing, needed by GE's single-pass reparse lookup). New: `server-bump-protocol-version-for-11-19.patch` (940 → 941; Valve changed the `recv_socket` reply without a bump). `ntdll-futex-entry-pool` applies with fuzz 2 on the spin-lock tree (context line `futex_queues[1024]`; placement checked), clean on nolock.
- **CI:** tier checks renamed (SD noexec = tier 7, GetNativeSystemInfo = tier 8) and new checks for tier 4 (spin lock) and tier 5 (wine.inf keys); deferred checks: GE's read-only fix, DiRT sendto, the reparse probe, protocol 941. All checks pass on a local run against the trees.
- **VERSION:** 11-19.1 (test build name, as for 11-14.1); README updated.
- **Work location:** Pocket FIT proot `/root/scratch/ge1119-build/` (`ddp` worktree, `wine`, `wine-nolock`, `def*` trial trees, job logs `j*.sh.log`, tmux session `ge1119` on the Termux side).
- **Next:** push Wine branches + tags, push `rebase/11-19` and `rebase/11-19-nolock`, dispatch Verify wine tier 2, Build aarch64 and Build x86_64 (publish=false), check headSha and read the logs. Device test is not part of this job.
- **Test first on a device (from the research):** an SVE device (Red Magic 12 Pro) FEX game + AIO (Valve reverted the FEX SVE predicate setup), the thread-priority change (AIO per-API, DiRT), Black Ops III (coarse clock now on), NFS Heat / Denuvo / CEF launchers (new ARM64EC unwind table), EA app, MapleStory (GE's read-only fix replaces ours), Burnout Paradise intro (winedmo drain), DiRT Showdown telemetry, a controller game, an SD-card game (reparse/case folding), the x86_64 anti-cheat build; spin lock A/B with the nolock build.

## 2026-11-24

### 11-14.1 RELEASED (Latest, user's go)
- **Merge:** backup refs `refs/backup/20261124/main-before-11-14` (`6694bcfe`) and `refs/backup/20261124/ge-master-before-11-14` (`f85547f0`) pushed and checked first; `main` fast-forwarded `6694bcfe` → `dcba8b73` (= `rebase/11-14`; tree equal to the tested `59009d6f` except PROGRESS_LOG.md), `ge-master` → GE-Proton11-14 `777d72b4`.
- **CI on main:** Verify wine tier 2 45486515190 green; build 45486565583 green (headSha `dcba8b73`), Release job published `DroidDeck-Proton-11-14.1` 2026-11-24 16:59 EST: not draft, not prerelease, `/releases/latest` = 11-14.1, tag → `dcba8b734f891b9e6c94d68ff917008f52f8a7c1` (= built commit), 3 assets (tar.gz 658,094,068 B, .sha512sum, build-info.json). Against 11-12.8: 9690 → 9728 entries, ntdll exports 291 = 291. `ntdll.so` `ffbe16a7…` and `wineserver` `0a8c9aef…` equal the device-tested branch build.
- **Notes:** rewritten by hand in the 11-11.3–11-12.1 layout (summary, New in 11-14.1, collapsed New in 11-12.8 … 11-11.3 with 11-12.1 and older copied from the 11-12.1 notes, What's inside, Install, Tested, Credits, generated pins and hashes). No @mentions.
- **In app:** DroidDeck installs the newest non-prerelease DroidDeck-Proton by itself when idle on its home screen and moves games over (device-proven on the Elite with the branch build). The Elite keeps its hand-installed copy (same version name, same ntdll/wineserver).
- **Open:** first-launch freeze in DiRT Showdown not explained; device tests left (Battle.net, Burnout Paradise, Death Stranding, Black Ops III, Crash Bandicoot, D3D8, FMV, SD-card games); 11-14.x ideas: d8vk/D7VK defaults, CachyOS PipeWire fixes, `--strip-all` + `.tar.xz` (download 658 → ~430 MB measured with xz), de-duplicated files (~100 MB).

### User's go: merge to main and release 11-14.1 as Latest (2026-11-24 ~16:0x EST)
- **User (verbatim):** "merge it to main and rebuild as a new release for users to get in app". DroidDeck 0.7.1 installs only non-prerelease releases, so this is a Latest release.
- **Proof level at the go:** CI-green (build 45456261344, Verify tier 2 45456255095); device-tested on the Pocket FIT Elite: the app's upgrade path (11-12.8 replaced by 11-14.1, picks moved), DiRT Showdown runs with `droiddeck-esync: up and running.`, no crash; the first launch after the switch froze (cause not found, log capped), the second ran. Not tested: Battle.net, Burnout Paradise, an SD-card game other than DiRT, Death Stranding, Crash Bandicoot, D3D8 games, FMV games.
- **Plan:** backup refs `refs/backup/20261124/main-before-11-14` (`6694bcfe`) and `refs/backup/20261124/ge-master-before-11-14` (`f85547f0`); `main` fast-forwarded to `rebase/11-14`, `ge-master` to GE-Proton11-14 `777d72b4`; tree must equal the tested `59009d6f` except PROGRESS_LOG.md; then build on main with publish=true, prerelease=false, compare_with DroidDeck-Proton-11-12.8; notes rewritten in the 11-12.1 layout.

### Elite device test 1: DiRT Showdown on 11-14.1 (user, 2026-11-24 15:46–15:50 EST)
- **Upgrade path worked:** DroidDeck 0.7.1 moved the game to 11-14.1 and removed the `DroidDeck-Proton 11-12.8` folder on its own (only 11-14.1 left in compatibilitytools.d; backup kept). Session `files/logs/2026-11-24-01-steam`.
- **Both launches on 11-14.1:** `Proton: 1795546643 DroidDeck-Proton-11-14.1`, `droiddeck-esync: up and running.` (tier 5 works), DXVK (per-game component v2.4.1-gplasync) created its swap chain. Few err lines (host name, tabtip, hid container id, openxr extensions; 64-bit wineopenxr.dll fails to load dxgi.dll c000007b in run 1). Android crash buffer empty; no Wine unhandled exception / page fault / stack overflow in the captured logs. Session stopped from the notification 15:50:20, Steam exit 0, session status 0. The two proton tracebacks end in KeyboardInterrupt = the game being closed (as on 11-03).
- **User:** "first game launch froze on start but second ran fine". Run 1 (15:46:59): game in front 15:47:43–15:48:58 at 0–10 fps on screen, then closed; run 2 (15:49:18) ran.
- **Freeze not diagnosed:** game debug logs are on (+seh): run 1's Proton log hit DroidDeck's 20 MiB cap after 14 s of Wine time (146k seh trace lines), so the freeze is not in it. Candidates (not proven): first start after the switch = Proton's prefix switch (`Replaced 1300 builtin library links`, run 1 only) + empty FEX code cache (FEX-2611-68 bumps the disk cache version). Run 2 log: 1444 exceptions in 24 s (the DirectInput thread pattern seen on 11-12.1, 11-03).
- **Next:** relaunch a few times; if it freezes again, repeat with game debug logs off so the log covers the freeze. Then the rest of the test list.

### 11-14.1 CI green, installed on the Pocket FIT Elite as an upgrade test (rebase/11-14 59009d6f, NOT game-tested)
- **CI:** Verify wine tier 2 run 45456255095 green ("GE-Proton 777d72b4 wine section on bp-11.14-tier1 reproduces bp-11.14-tier2 exactly"). Build run 45456261344 green, headSha 59009d6f, all groups built fresh (53 min), Release skipped (branch). Verify tarball: every marker ok, FEX-2611-68-g490bb02 + patches/fex, igdext test ok, ntdll exports 291 = 291. Every group job applied the 22 deferred wine patches, 14 FEX patches and rpmalloc 0001, 0 failed (skip-xattr fuzz 2 as before); the 8 libtool "could not determine the host path" notices are in older green builds too. Against 11-12.8: 9690 → 9728 entries (sbc, HDR colorspace layer, soundfont, winepipewire, winemidisynth, capabilityaccessmanagerclient, OpenXR loader 1.1.63, libsoup 3.6.6; xalia SDL3.dll a real file again).
- **Sizes:** 11-12.8 release tar.gz 626,345,087 B, installed ~2.07 GB; 11-14.1 tar.gz 658,087,466 B, unpacked 2,132,512,615 B in 9728 entries; GE-Proton11-14 aarch64 682,442,196 B.
- **Artifact** `DroidDeck-Proton-11-14.1-aarch64` (id 14955172123, zip sha256 `07b7be37…c7769` = GitHub digest) → staged `/sdcard/Download/DroidDeck-Proton/DroidDeck-Proton-11-14.1-59009d6f-aarch64.tar.gz`, sha512 `8f92d43f…f6fc` OK in the container and on the Android side.
- **Elite (user: "Upgrade test + backup"):** DroidDeck 0.7.1 moves per-game picks and settings to the newest `DroidDeck-Proton*` folder and deletes older ones when idle on its home screen (`ProtonExtras.kt:172-200` at 0.7.1), so this is the same path a release takes. 2026-11-24 15:12–15:13 EST: 11-12.8 copied to `Steam/compatibilitytools.d-backup-20261124/` (9714 entries); 11-14.1 extracted into a hidden temp dir, chown u0_a192, labelled `app_data_file:s0:c192,c256,c512,c768` (chcon -R missed the 1931 symlinks; relabelled with `chcon -h`, now all 9728 like 11-12.8), then renamed to `compatibilitytools.d/DroidDeck-Proton 11-14.1`. ntdll.so `ffbe16a7…` and wineserver `0a8c9aef…` equal the tarball's; version `1795546643 DroidDeck-Proton-11-14.1`. No DroidDeck session was running.
- **Undo:** delete `compatibilitytools.d/DroidDeck-Proton 11-14.1`, move `compatibilitytools.d-backup-20261124/DroidDeck-Proton 11-12.8` back (or let DroidDeck reinstall Latest 11-12.8).
- **Resume point:** next is opening DroidDeck on its home screen (tidy moves games to 11-14.1 and removes the 11-12.8 folder), then check the per-game picks and that 11-12.8 is gone, then the device tests: DiRT Showdown (esync, telemetry), Burnout Paradise (winedmo drain), Battle.net (32-bit wake), an SD-card game, Death Stranding, Crash Bandicoot, a D3D8 game (old wined3d path), a controller game; logcat FATAL check after each. While both builds exist, close a game fully before switching its tool (same protocol number 940 for both).

### 11-14 rebase: GE-Proton11-14, Valve a47c73f5, FEX-2611-68 (rebase/11-14, CI pending, NOT device-tested)
- **Why:** user asked to move to GE-Proton11-14 (GE-Proton11-13 2026-11-22 22:10 EST, hotfix 11-14 2026-11-23 05:19 EST) plus what is new and applicable from CachyOS, keeping every fix of ours. Recon first (GE delta, CachyOS delta, inventory of our 105 items against GE-11-14), then the user's go: "leave the wuthering wave, dont forget droiddeck has a desktop linux also. build it, use old patch for now and we can look into the newer paths later as an 11-14.x update since this will be 11-14.1 right?"
- **User's choices:** keep tier 3's Wuthering Waves webview hack (CachyOS reverted it in `cf5d080b`); keep the old D3D8/ddraw path (GE's d8vk/D7VK defaults, `40a3494c` and `66d3668f`, not taken; `PROTON_DXVK_D3D8=1` / `PROTON_USE_D7VK=1` as in 11-12); name 11-14.1; newer paths and CachyOS's new items (its PipeWire fixes matter for DroidDeck's desktop Linux) later as 11-14.x. Build only, no release.
- **CachyOS:** nothing released since `cachyos-11.0-20261015-slr`; `cachyos_11.0_20261014/dev` was deleted 11-08 and replaced by the rolling `cachyos_11.0_release/dev` (`f1dac9df`, 11-23) on a newer Valve base. Its 20 new wine commits are audio stack (spatial audio, winepipewire/mmdevapi), x86_64-only signal code or EM winewayland; none taken in 11-14.1. All 21 tier 3 picks plus the two HID picks are still needed (none in GE-11-14 or its Valve pin).
- **Branch:** `rebase/11-14` off main `6694bcfe`. `2504b741` merges GE-Proton11-14 `777d72b4`: README ours; `proton` takes GE's lower-case driverstore path and old-file removal (Valve `40ba6f3e`) with our `find_igdext_dll()`, and keeps the 11-12 d8vk/D7VK opt-in; Makefile.in and protonprep merge cleanly. `6b8150b1` drops the NuGet onnxruntime for piper (#37): GE builds piper-phonemize itself from proton-archive.steamos.cloud, so piper no longer runs the sub-build #37 fixed; protonprep equals GE-14's again.
- **Wine:** `banner-proton/11.14` `23ea0b02` on The412Banner/proton-wine, tags `bp-11.14-tier1..7`; `banner-proton/11.12` untouched.
  - Tier 1: Valve bleeding-edge `a47c73f5` (GE's pin, +82 commits on `fda79a58`: ARM64EC/WoW64 XState/AVX, reply pipe `56e5a959`, fsync alert fd `707bb01f`).
  - Tier 2: GE-Proton11-14's wine section run unmodified, one commit per section (same apply functions as verify-tier2.sh), 0 failed patches. First attempt had the wine tree as a symlink, so GE's `../patches` paths missed (179 "failures"); discarded locally, rerun with the tree next to patches/ like verify-tier2.sh.
  - Tiers 3–7 and the offscreen-check cache: the 40 commits of 11.12 cherry-picked in order, no conflicts, `git range-diff` all identical. The esync tier applies next to Valve's reply-pipe change (different spots of `server_init_process`); esync takes the alert fd branch, not the fsync one Valve fixed.
  - Protocol: SERVER_PROTOCOL_VERSION 938 after tier 2 (as on 11.12) and no change after tier 4, so `WINE_PROTOCOL_BASE` = tier 4 `f7b2a8e0`. Note: Valve's `d59f8494`/`dcb471eb` change `context_t` without a protocol bump, so 11-14.1 (940 with our deferred patches) and 11-12.8 (940) report the same number with different context layouts; only matters if one version's wineserver and the other's ntdll meet (a wineserver left running across a tool switch).
- **Deferred patches:** all 22 apply in order on `23ea0b02` with `patch -Np1 --forward` as the build runs it; `ntdll-arm64ec-get-context-null` re-placed on Valve's CONTEXT_XSTATE `NtGetContextThread` (`25bf9b3b`, still reads ContextFlags first); skip-xattr hunk 3 still fuzz 2 (as on 11.12); `process-breakpoint-rip`'s `0xf8` is the AMD64 CONTEXT Rip offset, unchanged by Valve. `tools/make_requests` after the series gives the committed headers (940).
- **FEX:** GE's pin `490bb02f` (FEX-2611-68). All 14 patches regenerated on it (authors kept), apply without offset or fuzz, tree == commit series: 0001 keeps the non-image view tracking, its fetch-fault address half dropped (FEX `b65c96b7`/`511f5835` do it now); 0005 re-placed (FEX still leaves the code unset); 0013's two counters moved (CompileCode → EmitJITCode `46099087`, NotifyMemoryAlloc `ba800514`); 0006 hunk 2 fuzz 2 checked (same spot). rpmalloc pin `ed227446` unchanged.
- **CI:** media group builds sbc and piper-phonemize, graphics the HDR colorspace layer; media key + piper-phonemize sbc, wine key + soundfonts; test-igdext.py lower-case path; PINS for GE-14 / Valve a47c73f5 / FEX 490bb02f / tier 4 protocol base; VERSION 11-14.1.
- **Commits:** `2504b741` merge, `6b8150b1` piper, `3c94777d` FEX patches, `b3680b01` wine/PINS/CI, then README.
- **Work location:** Pocket FIT proot (Elite had 3.9 GB free): `/root/src/DroidDeck-Proton-wt-ddp1114`, `/root/src/ddp1114/wine` (+ `wine-deferred`, FEX `/root/src/ddp1114-fex`).
- **Next:** push wine branch + tags, push `rebase/11-14`, dispatch Verify wine tier 2 and Build (publish=false); then the device test plan (user's yes before install): DiRT Showdown (esync, telemetry), Burnout Paradise (winedmo drain, GE `0115` + ours both in), Battle.net (32-bit wake), a game from the SD card, Death Stranding, Crash Bandicoot, a D3D8 game (old path), controller game; logcat FATAL check.

## 2026-11-06

### 11-12.2 released on the org (Latest, user's go)
- `banner-proton/VERSION` 11-12.2, README note; the fix branch fast-forwarded onto `main` (61b60d0f), run 42222584477 green including Verify tarball and Release, compared with 11-12.1.
- **Auto update (Retroid Pocket Duo):** the app's hourly release check saw 11-12.2 on open and installed it in place of 11-12.1 without any input. Subnautica boots on it (54 FPS at the warning screen).

### ARM64X import thunks get the x86_64 hotpatch prologue (branch `fix/arm64x-import-thunk-hotpatch`, released in 11-12.2)
- **Why:** in 11-12.1 an x64 process sees 2993 exports across 34 DLLs (kernel32 800, user32 209, advapi32 200, shlwapi 218, imagehlp 72, evr 9, gdi32 58, ...) that start with a bare `jmp [iat]`, the shape of an inline hook. On x86_64 winebuild emits these `-import` exports as `lea rsp,[rsp+0]; jmp [iat]` (Wine bug 48938); on ARM64EC the linker builds the x64 thunk itself without it. Anti-tamper that checks export prologues refuses to start (Forza Horizon 6; research by TimmyTurner51, fh6-wine-fex).
- **Fix:** `patches/wine-hotfixes/pending/winebuild-arm64x-import-thunk-hotpatch.patch`, applied by `banner-proton/apply-deferred-game-patches.sh`: `winebuild --builtin` reads the x64 view through the ARM64X dynamic relocations (export directory, IAT, and the delay-import descriptors that the x64 view relocates with delta fixups) and rewrites only 16-byte-aligned AMD64 slots that hold exactly `jmp [import slot]` plus uniform padding. The jump target is kept.
- **Section edge:** the last thunk in `.text` of kernel32 (`lstrlenW`), kernelbase (`ResolveDelayLoadedAPI`) and dbghelp (`ImageRvaToSection`) ends exactly at the section's VirtualSize, so `llvm-strip` in `strip-dist.py` dropped the moved jump and left half a prologue. The patch grows VirtualSize to the end of the rewritten thunk when the raw data and section alignment already cover it. Reproduced with `llvm-strip --strip-unneeded` on the host before the fix, clean after.
- **Host check (11-12.1 release DLLs, patched winebuild run on copies):** 34 aarch64-windows files change, 2993 thunks rewritten, every jump keeps its target, nothing changed outside the slots except VirtualSize in the three edge DLLs, output identical after `llvm-strip`, 0 bare thunks left; all 785 x86_64-windows files unchanged; idempotent.
- **Device (Retroid Pocket Duo, patched DLLs swapped into 11-12.1, originals restored after):** x64 probe scanning 8 system DLLs: hook-shaped exports 800/209/200/58/218/72/9 before, 0 after; forwarded calls (kernel32 -> kernelbase, imagehlp -> dbghelp and evr -> mfplat delay loads) correct in 3 of 3 runs. Little Nightmares, Subnautica and Moonlighter reach their menus. The CI build (whole tool swapped in) gives the same probe result, kernel32 800 thunks, `lstrlenW` correct, and the same three games reach their menus.
- **ARM64EC callers:** `arm64x_check_call` in ntdll followed only a bare `jmp [iat]` to native code. It now steps over the hotpatch prologue too, so ARM64EC code calling these thunks still skips the emulator (the same need Wine bug 60463 notes). Duo, x64 probe with ucrtbase `qsort` (ARM64EC) calling `kernel32!lstrcmpA` through its thunk, 20000 strings per round: release about 95 ms, hotpatch without the ntdll change about 170 ms, CI build with both about 95 ms.
- **CI build (run 42196617049) on the Duo, whole tool swapped in, release restored after:** 2993 thunks hotpatched, 2924 import slots keep their targets, probe 0 hook-shaped exports and all forwarded and delay-load calls correct. Little Nightmares, Subnautica and Moonlighter reach their menus.
- **Not taken:** the fh6-wine-fex FEX patches (performance under `FEX_SMCCHECKS=full` only; they make `ReprotectRWXIntervals` a no-op in every SMC mode and change what `full` checks for all programs).

## 2026-11-03

### 11-12 rebase: GE-Proton11-12, Valve fda79a58, two CachyOS dev commits, PR #9 (rebase/11-12, CI pending, NOT device-tested)
- **Why:** user asked to move to GE-Proton11-12 (released 2026-11-03) and add what GE and CachyOS have that we lack, without losing any of our fixes. User's choices: take the CachyOS dev picks, include K11MCH1's PR #9, work on a new branch off main.
- **Branch:** `rebase/11-12` off main `e0de7fb0` (11-11.11). `ef7f0313` merges GE-Proton11-12 `f85547f0`: protonprep and the Space Marine 2 patch become GE's (the three GE master commits 11-11.1 took early are in 11-12), README stays ours, `proton` and `Makefile.in` merge cleanly. `ge-master` on the org is not moved yet (still `c0c2ee35`).
- **Wine:** `banner-proton/11.12` `303894db` on The412Banner/proton-wine, tags `bp-11.12-tier1..7`; `banner-proton/11.11` untouched.
  - Tier 1: Valve bleeding-edge `fda79a58` (GE's pin, +21 commits on `c53678ab`).
  - Tier 2: GE-Proton11-12's wine section run unmodified, one commit per section, 0 failed patches.
  - Tier 3: the 20 CachyOS commits of 11.11 unchanged + winebus.sys `b3795230` and hidclass.sys `447acb9a` from the unreleased `cachyos_11.0_20261014/dev`. setupapi `598410aa` not taken: GE has Fabian Wosar's full `SetupDiGetDeviceInterfaceAlias` (`proton-ds5-haptic/0102`) and the stub fix conflicts with it.
  - Tiers 4, 6, 7 and the offscreen-check cache: `git range-diff` against 11.11 says identical.
  - Tier 5 (droiddeck-esync) conflicted with GE's `server-keep-in-process-mutex-closed-while-in-use` (Jason Eggleston, GE `6161ec53`, adds keep/release_kept_inproc_sync requests and an ntsync orphan-mutex list). Ported by keeping both (serial + shm_idx in the cache entry; release closes the fd if any, frees the esync index, then releases a kept object; `esync_destroy()` before GE's ntsync orphan check). `gcc -fsyntax-only` of the server and ntdll unix files clean. The Components esync pack for GE-Proton11-12 fails the same way (Components run 41613296661); not touched here.
  - Protocol: no change after tier 4, so `WINE_PROTOCOL_BASE` = tier 4 `a7caaeb2`; `tools/make_requests` gives the committed headers.
- **Deferred patches:** `ntdll-i386-recover-lost-wake-on-address` (Max, 11-11.5) hunk 3 failed on GE's newer stale-alert fix (`960acd0a`); rebased: the i386 build takes that alert with the same 100 ms bounded wait inside GE's `!queued && STATUS_TIMEOUT` check and reports the wake. clang i686/aarch64-windows syntax check clean. All seven apply in order on `303894db`.
- **FEX:** GE's pin moves to `02e24ca5` (FEX-2610-116). 0001-0012 apply (two with offsets); PR #9 (K11MCH1) merged as `028c2a8c`: 0013 applies after them, rpmalloc 0001 applies on the unchanged rpmalloc pin `ed227446`.
- **Commits:** `ef7f0313` merge, `0e86e5c0` wine/PINS/README/i386 patch, `028c2a8c` PR #9. VERSION stays 11-11.11 (bump at the release cut).
- **CI run 1** (headSha `1520c23a`): Verify wine tier 2 41667549700 **green** (a fresh GE-Proton11-12 run on tier 1 reproduces `bp-11.12-tier2` exactly). Build 41667555200 **failed** in all four groups at "Prepare sources": GE's own `patches/protonfixes/0003` (Kingdoms of Amalur) is already in the protonfixes pin GE bumped to (`28a02c25`), `patch` skips the files and exits 1, and prep.sh treats that as fatal (GE's CI ignores it). The "Wine protocol unchanged" job (protocol + tier 6/7 + deferred patch source markers) passed.
- **Fix:** prep.sh skips a patch that reverses cleanly ("already in the tree, skipped") and still fails on anything else. Checked locally on protonfixes `28a02c25` and the rest of the prep section.
- **CI run 2** 41669299861 (headSha `7c3a3659`, still named 11-11.11): prep passed; FEX (with PR #9) and media groups green, the rest still building when the user chose the name.
- **User decision (2026-11-03):** "make it 11-12.1 and rebuild": VERSION 11-12.1 now, so the test build sits next to 11-11.11 in Steam (instead of keeping 11-11.11 until the release cut). Run 3 is queued behind run 2 (same concurrency group) and reuses its group caches (VERSION is not in the cache keys).
- **Components:** the GE-Proton11-12 esync pack (same port, series `ge-11`, branch `fix/esync-ge-11-12` `cf6e67ce`) built in Components run 41671479709: control reproduces GE's ntdll.so and wineserver, smoke test passed (esstress: stock 1 failure, pack 0); Test run 41671485778 green. Not published (branch).
- **CI run 2** finished green (all groups, assemble, Verify tarball): every marker present (esync "up and running", tier 4/6 strings, winedmo rows, FEX-2610-116-g02e24ca with patches/fex, igdext). Against 11-11.11: 9677 → 9690 entries; only in old: protonfixes `2479810.py` (protonfixes removed its Gray Zone Warfare EAC fix, #664); only in new: `mfwmaaec.dll` (Valve), 32-bit `wineopenxr` (GE), new protonfixes gamefixes (292030, 1041720, Ultima Online).
- **CI run 3** 41675222109 (headSha `058df6ba`, 11-12.1): green; every group restored from run 2's caches, assemble and Verify tarball green. Artifact `DroidDeck-Proton-11-12.1-aarch64` 626,402,267 B (zip).
- **Install (user's go: "hand install the layer for testing"):** new folder `compatibilitytools.d/DroidDeck-Proton 11-12.1` next to the 11-11.11 test build (nothing overwritten); staged in `/sdcard/Download/DroidDeck-Proton/` with sha512 checked on host and device; owner and SELinux labels as the existing tool. DroidDeck adds its wrapper at the next session start. Undo: delete that one folder.
- **INSTALLED 2026-11-03 ~17:20 UTC (not game-tested yet):** staged `/sdcard/Download/DroidDeck-Proton/DroidDeck-Proton-11-12.1-058df6ba-aarch64.tar.gz` (+ .sha512sum), sha512 `5cecabac…` matches the artifact on host and device. Extracted as `compatibilitytools.d/DroidDeck-Proton 11-12.1`: 9690 entries (= tarball), all owned by 10195, all labelled `app_data_file:s0:c195,c256,c512,c768`, ntdll.so `7bbbc054…` and wineserver `d464caaa…` equal the tarball's, version `1793724530 DroidDeck-Proton-11-12.1`. The 11-11.11 test build and the 11-11.11 release (in `compatibilitytools.d-backup`) are untouched. DroidDeck was running; the new tool shows after the next Steam session start. The esync port runs only with the esync sync choice (fsync is the default).
- **Device test 1 (user, 2026-11-03 17:17 UTC): DiRT Showdown** (added game 2660302055, SD card), session `files/logs/2026-11-03-03-steam`, game debug logs on (`+seh,+unwind,+loaddll`).
  - Ran on `1793724530 DroidDeck-Proton-11-12.1` (droiddeck-esync launches.log); wineserver `droiddeck-esync: up and running.` (the ported tier 5). Prefix upgraded from GE-Proton11-11 to "11.0-100" (GE's new prefix version naming).
  - In game ~33 s (focus 17:17:40 to 17:18:13), then the user closed the session ("the app asked for a clean exit"; Proton's KeyboardInterrupt traceback is that shutdown). No crash: Android crash buffer has only an xsud entry from 16:40 UTC (before the test, root helper), no tombstones, app.log clean, DXVK log 0 errors (Turnip), no ws2_32 10038.
  - **Found:** the game's "DirectInput EnumDevices" thread (01c0:02f8) faults 2 s after it starts: `wow64win.dll+0x1eba0` writes at 0x0e090000, the top of that thread's 32-bit stack (esp 0x0e08fe94), then ~1,600 access violations at address 0 and 255 in `wow64.dll+0x1cc88`, until EXCEPTION_STACK_OVERFLOW in 32-bit ntdll (+0x3df51). The thread dies; the game keeps running. The 3 "nested exception on signal stack" lines are winedevice.exe at shutdown (also in the 11-11.6 log of 10-26).
  - User: the controller worked in DiRT Showdown on 11-12.1, so the game found it despite that thread dying.
  - Not known yet whether this is new in 11-12.1: the only older Showdown log (10-26, 11-11.6, benchmark mode) has no stack overflow, but a benchmark may not enumerate input the same way. Next: the same launch on 11-11.11 with the same debug logs, compare thread "DirectInput EnumDevices".
- **Device test 2 (user, 2026-11-03 18:07 UTC): DOOM (2016)** (GOG `DOOMx64.exe`, app 3566086475), session `files/logs/2026-11-03-05-steam`, Setup "Game debug logs" on (`gameDebugLogsEnabled` true).
  - Ran on `DroidDeck-Proton-11-12.1`, `droiddeck-esync: up and running.`; the DOOM swapchain image-count fix applied. Window up 50 s after launch, Bethesda intro at 40.7 fps (user's screenshot: CPU 84 % 87 °C, GPU 6 %, VRAM 2.4 GiB), still loading (bcrypt hashing) when the session was stopped from the Android notification 15 s later (`SessionService: stop requested from the notification`).
  - Log clean: no access violations, no stack overflow (the DiRT DirectInput fault does not show here); err: 63 "ole apartment not initialised", the two winedevice "nested exception" lines at shutdown, routine others. No crash buffer entry, no tombstone.
  - Not a gameplay test yet: never reached the menu or a level. Session 04 (18:01 UTC) was DiRT Showdown again, 34 s, also stopped by the user.
- **User's go (2026-11-03): "merge to main and rebuild it as a latest release".** Proof level at that point: CI-green; device-tested on the Pocket FIT for DiRT Showdown (runs, esync, controller works) and DOOM (2016) (starts, esync, intro; not played into a level); not tested: Battle.net, SD-card games other than DiRT, MapleStory, Space Marine 2, NINJA GAIDEN FMVs.
- **Merge plan:** backup refs `refs/backup/20261103/main-before-11-12` (`e0de7fb0`) and `refs/backup/20261103/ge-master-before-11-12` (`c0c2ee35`) on the org; `main` fast-forwarded to `rebase/11-12`, `ge-master` fast-forwarded to GE-Proton11-12 `f85547f0`. The tree differs from the tested build `058df6ba` only in README.md and PROGRESS_LOG.md. Then build on main with publish=true, prerelease=false (Latest), compare_with DroidDeck-Proton-11-11.11. PR #9 (K11MCH1) is merged by this (its commit `5490072a` is in the branch).
- **Merged + RELEASED 2026-11-03:** org `main` `e0de7fb0` → `96977534` (fast-forward, tree == `rebase/11-12`), `ge-master` → `f85547f0`, backup refs pushed first; GitHub marked PR #9 merged (18:41 UTC). Verify wine tier 2 41696258281 green; build 41696322926 green (all groups, assemble, Verify tarball, Release). Release `DroidDeck-Proton-11-12.1` published 20:31 UTC as **Latest** (not draft, not prerelease; `/releases/latest` = 11-12.1), tag → `96977534`, 3 assets (tar.gz 626,408,495 B, .sha512sum, build-info.json). `ntdll.so` `7bbbc054…` and `wineserver` `d464caaa…` are the same as in the device-tested build. Against 11-11.11: 9677 → 9690 entries, 7212 identical, ntdll exports 291 = 291.
- **Release notes** rewritten by hand in the 11-11.3–11-11.10 layout (summary, New in 11-12.1, collapsed New in 11-11.11 (written from PR #10, never had notes) and 11-11.10–11-11.3 (from the 11-11.10 notes), What's inside, Install, Tested, Credits, the generated pins and hashes). No @mentions.
- **DroidDeck:** the app installs the newest non-prerelease DroidDeck-Proton by itself when idle on the home screen and replaces older ones (per-game picks and user settings moved). The Pocket FIT keeps its hand-installed 11-12.1 (same version number, same binaries).
- **Open:** device tests not done yet (Battle.net, MapleStory, WoW, Space Marine 2, FMV games, DOOM into a level); DiRT DirectInput thread fault not compared with 11-11.11; Components GE-Proton11-12 esync pack (`fix/esync-ge-11-12`) parked by the user; `rebase/11-12` branch kept.
- **Resume:** pick `DroidDeck-Proton 11-12.1` per game in Steam and run the test list; check logcat for FATAL and the game's log for `droiddeck-esync: up and running` (esync choice).
- **Device test plan (user's yes before install):** DiRT 3 or Showdown (telemetry), Battle.net (rebased 32-bit wake fix), a game from the SD card, NINJA GAIDEN (FMV), DOOM (2016), one controller game; logcat FATAL check; esync in the session log.
- **Resume:** branch and wine tags are pushed; next is the CI run, then the device test.

## 2026-10-25

### 11-11.6: winex11 offscreen-check cache for DroidDeck's Performance mode (main, Latest, device-tested)
- **Why:** DroidDeck's close-the-gap work (DroidDeck PR #1563, Performance mode, merged 10-25). Each present made `client_surface_update_offscreen()` call `needs_offscreen_rendering()` twice, and each call asks wineserver for the window's relatives; at high frame rates the game spent much of `vkQueuePresentKHR` waiting on wineserver.
- **Fix:** proton-wine `ff9db6f6` + `bab12909`: the check is reused for `WINE_OFFSCREEN_CHECK_MS` milliseconds; unset or 0 keeps the per-call check. DroidDeck sets 100 with Performance mode on and 0 otherwise; older app versions never set it.
- **Wine:** `banner-proton/11.11` fast-forwarded `40653419` → `bab12909` (backup `refs/backup/20261025/banner-proton-11.11-before-offscreen-cache`).
- **Repo:** VERSION 11-11.6, wine submodule → `bab12909`, README pins/notes. Built first on The412Banner/DroidDeck-Proton `release/11-11.6` (run 40231819046, not published), then the org branch (run 40236905066, compare with 11-11.5: only `winex11.so` changed size, +80 B; ntdll exports unchanged, 291).
- **Device test (AYANEO Pocket FIT, hand-installed `DroidDeck-Proton 11-11.6`, DroidDeck Preview with Performance mode, 11-11.5 and 11-11.6 alternated, cooled):** D3D11 2725/2630 → 3495/3313 fps (+27 %), D3D9 2451/2089 → 3209/3237 (+42 %); Performance mode off D3D11 ~1083 (unchanged); DiRT Showdown 93.0 vs 89.7 (one run each, normal spread, GPU-bound); no FATAL. Session log `droiddeck-esync: DroidDeck-Proton 11-11.6` confirmed the build in use.
- **Release:** user's go → org `main` fast-forwarded `0b077896` → `89226ed6` (backup `refs/backup/20261025/main-before-11-11.6`), build run 40238848757 green → `DroidDeck-Proton-11-11.6` is Latest, tag → `89226ed6`, 3 assets. Release notes in the 11-11.2 style; 11-11.3, 11-11.4 and 11-11.5 notes rewritten the same way (PRs #3, #4, #5).

## 2026-10-24

### 11-11.2: tier 7, .NET mod loaders on ARM64 (main, CI-green prerelease, NOT device-tested)
- **Why:** Discord #bug-reports thread 1559868756098940978 (whatsupbros): Drova + MelonLoader 0.6.6/0.7.3 dies with .NET `c000001d` on 11-7.5 and the 10-23 preview; FEX-Emu/FEX#6014, Droid-Deck/DroidDeck#611 (SMAPI). Cause found by utkarshdalal (GameNative/proton-wine#94, merged 10-22): `GetNativeSystemInfo()` returns ARM64 in an x64 ARM64EC process, .NET 6 reports Arm64, MonoMod writes an ARM64 jump over x64 CoreCLR code.
- **Fix:** upstream Wine `c5a96a0b6c` (Brendan Shanks; in Wine 11.4), proton-wine PR #1 by maxjivi05 (change lines identical to upstream, checked). User's go to merge and build 11-11.2.
- **Wine:** `banner-proton/11.11` fast-forwarded `219dddec` → `40653419` (PR #1 now merged), tag `bp-11.11-tier7` (annotated; tiers 1–6 are lightweight). Backup `refs/backup/20261024/banner-proton-11.11-before-native-sysinfo` on proton-wine.
- **Repo:** VERSION 11-11.2, PINS tier tags 1..7, wine submodule → `40653419`, CI source marker for the tier 7 hunk in `dlls/kernelbase/memory.c`, README tiers/pins/credits.
- **PR author's proof (not ours):** REDMAGIC tablet, 11-11.1 with only `kernelbase.dll` swapped: `GetNativeSystemInfo` 12 → 9 (AMD64), back to 12 with the shipped DLL.
- **CI:** `Verify wine tier 2` run 40120875090 green. Build run 40120885224 on `5aaa70dd` green (fex/media/graphics/misc/wine2/wine3 skipped = cached/normal); new source check finds the tier 7 hunk in `dlls/kernelbase/memory.c`; tarball markers all ok, FEX `FEX-2610-30-g741e146`, ntdll exports 291 = 291. Compared with 11-11.1: 9677 = 9677 entries, no size changes, 2383 files differ only in content (sampled diffs are the 6-byte PE header/timestamp kind; `kernelbase.dll` for aarch64/i386/x86_64 among them), 2 ICU DLLs mode 0644 → 0444.
- **Release:** prerelease `DroidDeck-Proton-11-11.2` (tag → `5aaa70dd`), 3 assets, tarball 625,550,481 B.
- **Install path for users:** DroidDeck's in-app installer (`ProtonExtras.kt`) only reads `Droid-Deck/DroidDeck-Proton` and skips prereleases, so testers can't get this build from the app; an org release would be offered to everyone.
- **Staged for the device test:** tarball in `/sdcard/Download/DroidDeck-Proton/`, sha512 `8cc370a5…376b` matches on host and device. Test program `/sdcard/Download/sysinfo-probe/sysinfo-probe.exe` (x64, prints `GetNativeSystemInfo` / `GetSystemInfo` / `IsWow64Process2` and writes `sysinfo-probe.txt`): expected 12 (ARM64) on 11-11.1, 9 (AMD64) on 11-11.2.
- **Installed on the device** by hand as `compatibilitytools.d/DroidDeck-Proton 11-11.2` (user's go: probe + one regression game, no .NET game): 9677 entries, all owned by the app (uid 10195), SELinux labels the same as 11-11.1 (toybox `chcon --reference` did nothing, labels set explicitly), `ntdll.so`/`wineserver`/`shell32.dll` sha256 match build-info.
- **Device test, probe (2026-10-24, same non-Steam shortcut and prefix):** 11-11.1 → `GetNativeSystemInfo` 12 (ARM64), NOT FIXED; 11-11.2 → 9 (AMD64), FIXED. `GetSystemInfo` 9 and `IsWow64Process2` 0x0/0xaa64 on both. Session log confirms protonfixes ran on `DroidDeck-Proton-11-11.1` then `DroidDeck-Proton-11-11.2`. No crashes in logcat, no new tombstones. No .NET/MelonLoader game tested (user's choice).
- **Device test, regression:** DiRT Showdown on 11-11.2 starts (process chain through `DroidDeck-Proton 11-11.2/droiddeck-proton-wrap`, its `ntdll.so` loaded, splash/loading screen at ~200 fps, ~1.07 GB RSS); no crashes in logcat, no new tombstones. Only the loading screen was captured.
- **Org:** user's go (2026-10-24) to release 11-11.2 on Droid-Deck/DroidDeck-Proton as Latest. Org `main` fast-forwarded to this repo (only PROGRESS_LOG differs from the tested `5aaa70dd`), `ge-master` already level (`c0c2ee35`); backup `refs/backup/20261024/main-before-11-11.2-org` on the org. Build with publish=true, prerelease=false, compare_with `DroidDeck-Proton-11-11.1`. Run ID and result below.
- **Org release:** org verify run 40128139906 and build run 40128144077 (on `79d4ffc4`) green → `DroidDeck-Proton-11-11.2` is Latest on the org, tag → `79d4ffc4`, 3 assets, tarball 625,534,036 B, build-info wine `40653419` with tiers 1–7. Compared with org 11-11.1: 9677 = 9677 entries, no size or mode changes, 2383 files with different content (kernelbase.dll for all three arches among them), ntdll exports 291 = 291. `ntdll.so` and `wineserver` identical to the personal build; `shell32.dll` differs (PE build timestamp, as with earlier personal/org pairs). Release notes in the 11-11.1 layout ("New in 11-11.2", 11-11.1 changes folded).
- **Discord:** reply posted in the #bug-reports .NET thread (BannerBot embed card, reply to whatsupbros), saying the org build was running and 11-11.2 would be in the app shortly.
- **Open:** personal 11-11.2 prerelease kept until the user says; MelonLoader game test by whatsupbros.
- **Earlier plan:** device test (a .NET 6 / MelonLoader 0.7.3 game + a regression game). Org only after device-proven and the user's go.

## 2026-10-23 (2)

### 11-11.1: GE-Proton11-11, CachyOS 20261015, three GE master fixes
- **Why:** user asked for upstream fixes after 11-10.1 went to the org. GE-Proton11-11 (hotfix: video deadlock/upside-down/heap fixes, vkd3d-proton EAC fix) and CachyOS 20261015 (crypt32 MR 11824). Valve Wine, DXVK, vkd3d-proton and FEX pins unchanged.
- **Base:** `ge-master` `8f204747` → GE-Proton11-11 `c0c2ee35`, merged into main (no conflicts). Backups `refs/backup/20261023/main-before-11-11.1` (`48bcff61`), `ge-master-before-11-11.1` (`8f204747`).
- **GE master picks** (user's choice, handheld-relevant): `98efe1cd` Space Marine 2 (ntdll `RtlWaitOnAddress`), `e15b1e15` winewayland OpenVR/OpenXR extensions (DroidDeck VR runs on X11 today, so this only matters with `PROTON_ENABLE_WAYLAND`; the conflict in protonprep was other GE patches' lines, only this patch's lines kept), `bbef7006` lsteamclient 0017 Sony fallback (applies without 0016 AC6, checked on a scratch copy). Not taken: the x86_64-only WoW64 exit fix (`signal_x86_64.c`), Hyprland, RuneScape/HDR, purple launcher, cmd choice, GNOME tray, Star Citizen DLSS.
- **Wine:** `banner-proton/11.11` `219dddec`, tags `bp-11.11-tier1..6`:
  - Tier 1: Valve `c53678ab` (same as 11.10).
  - Tier 2: this repo's protonprep wine section, unmodified, one commit per section (2-1..2-7 + drop configure), 0 failed patches. Diff to `bp-11.10-tier2`: ntdll/sync.c, winedmo (GE 0095–0097), winewayland vulkan.c, wine.inf (AGS revert) only.
  - Tier 3: 18 carried from 11.10 + CachyOS `45f4a562`/`393bdcf6` crypt32 (MR 11824). Left out: the win32u decoration revert (never carried) and winewayland popup reparenting `d9849606` (conflicts with GE's EM-11 window.c: no `window_rect` etc.).
  - Tiers 4–6 cherry-picked from 11.10, clean.
  - **Tier 7 dropped:** GE-Proton11-11's `ge-video-rework/0096` is the same winedmo row order fix (GE #863); cherry-pick conflicted in quartz_transform.c. CI source/binary markers switched to GE's version (`Switching output to %s rows.`).
- **Built / CI:** `Verify wine tier 2` run 39947730838 green (fresh GE run == tier 2). Build run 39947785994 on `0184fc1c` green (wine2/wine3 skipped as for 11-10.1); winedmo row order markers found in source and in the aarch64, i386 and x86_64 `winedmo.dll`. Published as prerelease `DroidDeck-Proton-11-11.1` (tag → `0184fc1c`), tarball 625,575,904 B, sha512 `e8c2bf24…34ad`.
- **Device:** installed by hand next to 11-10.1 as `compatibilitytools.d/DroidDeck-Proton 11-11.1`: sha512 checked on host and device, 9677/9677 entries, all owned by the app (uid 10195), SELinux labels the same as 11-10.1. DroidDeck's `steam-compatibility` adds the wrapper at the next session start. Not game-tested yet.
- **Org 11-10.1:** org run 39945045568 green; org release `DroidDeck-Proton-11-10.1` is Latest, tag → `48bcff61`, 3 assets, wine `7e20ceeb`. The personal 11-10.1 prerelease was deleted (user's go); its tag stays.
- **Device test (user, 2026-10-23):** DiRT Showdown runs; NINJA GAIDEN SIGMA runs with its FMV cutscenes upright at 60 fps (intro and subtitled cutscene). Both confirmed launched through `DroidDeck-Proton 11-11.1` (process list); no crashes in logcat, no new tombstones. Not tested: a PlayStation controller, Space Marine 2.
- **Org:** user's go to release 11-11.1 on Droid-Deck/DroidDeck-Proton as Latest. Org `main`/`ge-master` brought level with this repo (fast-forwards, backups `refs/backup/20261023/*-before-11-11.1-org` on the org), build with publish=true, prerelease=false, compare_with `DroidDeck-Proton-11-10.1`.
- **Org release:** org run 39955941334 green (verify run 39955909737 green) → `DroidDeck-Proton-11-11.1` is Latest on the org, tag → `56265e2e`, 3 assets, wine `219dddec`. Compared with the personal build the user tested: same 9677 files and sizes (only the random name of one cached `.msi` in the default prefix differs), `ntdll.so` and `wineserver` identical, `shell32.dll` differs in 4 bytes (PE build timestamp), as between the 11-10.1 personal and org builds.
- **Release notes:** org 11-10.1 and 11-11.1 bodies rewritten in the 11-9.1 layout (what's inside, new in this version with upstream issue/PR numbers, tested, credits, pins and hashes). The Sony fallback fix (lsteamclient 0017) is GloriousEggroll's, a follow-up to GE PR #807 (Nickdom1's Armored Core VI actions, not taken).

## 2026-10-23

### 11-10.1: device-proven, org brought level, org release
- **Device:** the user ran games on 11-10.1 on the Pocket FIT (installed 2026-10-21 by hand into `compatibilitytools.d/DroidDeck-Proton 11-10.1`). User's go to promote it.
- **Org repo** Droid-Deck/DroidDeck-Proton: `main` `bc343c25` → `7b9723af` and `ge-master` `01bfbf67` → `8f204747`, both fast-forwards (the org had no commits of its own). Backups `refs/backup/20261023/main-before-11-10.1` and `ge-master-before-11-10.1` on the org.
- **Org build:** dispatched with publish=true, prerelease=false (Latest, user's choice), compare_with `DroidDeck-Proton-11-9.1`. Run ID and result in the next entry.
- **Next:** check the org release (tag = built commit, 3 assets, sha512), then delete the superseded personal 11-10.1 prerelease only on the user's say.

## 2026-10-19

### 11-10.1: rebased on GE-Proton11-10 and CachyOS 20261014
- **Base:** `ge-master` fast-forwarded `01bfbf67` → GE-Proton11-10 `8f204747` and merged into main. DXVK now follows GE's pin `2cb40186` (v3.1.1-134, 58 commits past our old `2c94c5f2`). FEX `741e146f` (FEX-2610-30), D7VK and vkd3d-proton are GE's new pins.
- **Wine:** new branch `banner-proton/11.10` (`7e20ceeb`), tags `bp-11.10-tier1..7`:
  - Tier 1: Valve bleeding-edge `c53678ab` (2026-10-16), 22 commits past `981e2f0b`. CachyOS 20261014 is built on the same commit.
  - Tier 2: GE-Proton11-10's wine section run unmodified, one commit per section, 0 failed patches. The `Verify wine tier 2` workflow reproduced it exactly (run 39278598888).
  - Tier 3: the 17 CachyOS commits carried from 11.9 (all still in `cachyos-11.0-20261014-slr`, wine `6a7adb2a`) plus `setupapi: Initialize the Service value size when checking for winehid devices` (new). Left out: win32u "don't let the drivers decorate maximized windows" (same line as GE's frameless-window change); crypt32 CERT_CHAIN_ENGINE_CONFIG and schannel fixes (already in GE); ACE fixes (in GE-Proton11-10).
  - Tiers 4–7 cherry-picked from `banner-proton/11.9` with no conflicts; each tier is the same change as on 11.9. New tier 4 = `5130c288` (`WINE_PROTOCOL_BASE`); the protocol does not change in tiers 5–7.
  - Valve's new syscall emulation (Syscall User Dispatch) is x86_64-only code and is not built for aarch64.
- **Build:** run 39278603403 on branch `rebase/11-10` (`496a921f`), green in 61 min (DXVK/FEX/D7VK/vkd3d-proton rebuilt), publish=false.
- **Verify:** all markers present; ntdll exports 291 = 291; FEX `FEX-2610-30-g741e146`; igdext copy OK; no `.dbg`/`.pdb`.
- **Compared with 11-9.1:** 9675 vs 9673 entries, the two new ones are `lsass.exe` (GE's SamSs stub for ACE). Sizes differ in DXVK, D7VK, vkd3d-proton, xinput, ntoskrnl, winewayland, ntdll, wine.inf, the prefix registry and `proton`.
- **Artifact:** `DroidDeck-Proton-11-10.1-aarch64.tar.gz` 625,560,774 B.
- **Status:** CI-green; published as a prerelease for device testing. The org repo gets it after it is device-proven.

## 2026-10-15

### Org build + source mirror
- **11-9.1 released** on The412Banner/DroidDeck-Proton (Latest, 2026-10-14) from the staged run 38617926549 artifacts; installed on the device, 11-7.5/11-7.6 removed.
- **Org repo** Droid-Deck/DroidDeck-Proton: main and ge-master brought level with this repo (the org-only README commit `1fbcff87` had the same tree as `0a50d239`). GE's `release.yml` disabled there too.
- **x.org outage:** org run 38706856896 failed in `misc`: `wget` of `xrandr-1.5.4.tar.xz` from www.x.org timed out (xorg.freedesktop.org down). Nothing wrong with the build itself.
- **Fix: source mirror.** The files the build fetches from outside GitHub (xrandr from x.org, wine-gecko from dl.winehq.org) are now hosted as assets of the org prerelease `build-sources`. `banner-proton/mirrored-sources.txt` lists them with sha256; a new `_group.yml` step puts verified copies in `contrib/` before make, so Makefile.in's wget rules are skipped. A missing or mismatched file falls back to the original URL. xrandr 1.5.4 checked against the sha512 published by Arch and Fedora.
- `_group.yml` is part of every group's cache key, so the next build rebuilds all groups once (ccache stays warm).

## 2026-10-14

### 11-9.1: rebased on GE-Proton11-9 (artifacts only, no release)
- **Base:** `ge-master` fast-forwarded `8d7a8cd2` → GE-Proton11-9 `01bfbf67` and merged into main. GE-Proton11-9 pins the same Valve Wine (`981e2f0b`), DXVK, vkd3d-proton, vkd3d, FEX (`FEX-2610`), lsteamclient, wineopenxr and protonfixes as `8d7a8cd2`: the component updates GE lists for 11-8 were already in our build. The real change is GE's patch set.
- **Wine:** new branch `banner-proton/11.9` (`e72ecf5d`), tags `bp-11.9-tier1..7`:
  - Tier 2: GE-Proton11-9's wine section run unmodified on Valve `981e2f0b`, no failed patches, one commit per section.
  - Tier 2.1 (`em-fixups/0067`) is now part of tier 2: the same patch file, applied by GE's em-fixups loop. No `tier2.1` tag on 11.9.
  - Tiers 3–7 cherry-picked from `banner-proton/11.7` with no conflicts; each tier's change is line-for-line the same as on 11.7.
  - The wineserver protocol is unchanged (new tier 4 `b1b17f2e` has the same headers as 11.7's).
  - The whole branch differs from `banner-proton/11.7` only in the 22 files GE changed.
- **Checked:** CachyOS has no release newer than `cachyos-11.0-20261005-slr`, so tier 3 stays at 17 commits. FEX stays at `14c92681` (the `FEX-2610` tag, GE's pin). DXVK stays at `2c94c5f2`; GE's two new DXVK patches apply to it with offsets only.
- **11-7.6** (FEX version name, no `xalia.pdb`) was never released. Its fixes carry over into 11-9.1.
- **Pins:** GE-Proton11-9 `01bfbf67b35418fdd705f2be09e0bfb43eece24b`. Valve Wine bleeding-edge `981e2f0b9007` (unchanged). FEX `FEX-2610-0-g14c9268`. DXVK `2c94c5f2` (v3.1.1-76, one past GE's `71ec7b5b`). vkd3d-proton `22307558` and vkd3d `fed0c341` (GE's pins, unchanged).
- **Per tier:**

  | Tier | Status |
  |---|---|
  | 1 | Same commit as 11.7 |
  | 2 | Fresh GE-Proton11-9 run, 0 failed patches. The `Verify wine tier 2` workflow reproduced it exactly (run 38617913701). |
  | 2.1 | Dropped: already upstream. GE's `em-fixups/0067` is the identical file, applied inside tier 2, and all 11 of its added lines are present. |
  | 3 | 18 commits (group start + 17 CachyOS), applied clean |
  | 4 | 11 commits, applied clean |
  | 5 | esync, applied clean |
  | 6 | 2 commits, applied clean |
  | 7 | 1 commit, applied clean |

  Every tier from 3 to 7 is line-for-line the same change as on 11.7. Nothing needed adjusting.
- **Wine branch:** proton-wine `banner-proton/11.9` tip `e72ecf5d`, tags `bp-11.9-tier1..7`.
- **Build:** run 38617926549 on `ff0f9052`, green in 28m41s with publish=false (no release, no tag). The wine group took 7 min with a warm ccache.
- **Verify:** all markers present (SSBS, VMEM, SFN, esync/fsync/ntsync, tier 6 and 7 traces). ntdll exports 291 = 291 and the protocol is unchanged. No `.dbg`/`.pdb` files are left in mono or Xalia.
- **Binaries:** `ntdll.so` is byte-identical to 11-7.5 (`844bed4e`).
- **Compared with 11-7.5:** 9673 vs 9674 entries; the one missing is `xalia.pdb`. Sizes differ only in `mountmgr.so`, `winewayland.so`, `winex11.so`, DXVK `d3d11`/`d3d9`/`dxgi` and `proton`.
- **Artifact:** `DroidDeck-Proton-11-9.1-aarch64`: tar.gz 625,414,776 B (artifact zip 625,415,309 B). GE-Proton11-9-aarch64.tar.gz is 647,938,895 B.
- **Status:** CI-green only. Not staged to the device yet (the user will download it later) and not device-proven.
- **CI note:** pushing `ge-master` started GE's own `release.yml` (failed with no jobs, no release). That workflow is now disabled in this repo's Actions settings.

## 2026-10-11

### In DroidDeck: third Proton source (DroidDeck #588, merged `78fcb60`)
- **Install from the app:** DroidDeck-Proton is listed in Setup › Proton versions and the Components Proton list, next to GE and CachyOS, with update checks for all three.
- **Device-proven:** Get → download → sha512 check → install of 11-7.5 in under a minute; it shows as "DroidDeck-Proton 11-7.5 (Compatible)"; DOOMBLADE ran on it with esync and FEX unixlibs.
- **Signed DroidDeck main APK** staged as `DroidDeck-main-78fcb60f.apk`.

### Found during testing
- **FEX has no version name** in our builds (DroidDeck shows "FEX (build without a version name)"; GE shows `FEX-2609-41-g82510eb`). Likely the FEX submodule is checked out without tags. Fix in the next build.
- **Tier 6 SD-card fix in use:** Half-Life 2 from the SD library loaded every DLL from the noexec card. Its slow launch (6–9 min to the menu) is Android FUSE + PRoot file lookups, and GE-Proton11-7 is just as slow, so the layer is not the cause.

### 11-7.5: only release, Latest
- **Release:** `DroidDeck-Proton-11-7.5` (main `0d09ab73`, wine `banner-proton/11.7` @ `847635ca`, run 38160269780) promoted from prerelease to full release and Latest. Notes rewritten in the short layout.
- **Cleanup:** releases and tags 11-7.3 and 11-7.4 deleted; 11-7.5 is the only release.
- **Tier 7** (`bp-11.7-tier7`): winedmo's DirectShow transform follows the downstream allocator's row order, so amstream FMVs are no longer upside down.
- **Device-proven:** Toy Story 2's intro FMVs (Activision logo, opening cutscenes) play upright at 30 fps.
- **Device state:** only `DroidDeck-Proton 11-7.5` is installed in `compatibilitytools.d`, next to GE-Proton11-7 and proton-cachyos 11.0-20261005. Toy Story 2 and DOOMBLADE need re-pointing to 11-7.5.

### 11-7.4
- **GE:** GE master bumped to `8d7a8cd2`:
  - Guild Wars Reforged wine-wayland alt+tab fix, added as tier-2 follow-up `bp-11.7-tier2.1` (`30839253`)
  - FNA fix for Meridian: New World (Wine-Mono)
  - protonfixes Project Torque fix
- **DXVK:** master `2c94c5f2` (v3.1.1-76), one commit past GE's pin.
- **Size:** Wine-Mono `.dbg`/`.pdb` files removed (40.5 MB unpacked); tarball 640.1 → 625.7 MB.
- **igdext:** the `igdext64.dll` copy error is fixed. There is no aarch64 igdext build, so `find_igdext_dll()` falls back to the x86_64 one. CI test: `banner-proton/test-igdext.py`.
- **Build:** run 38158179659, 28 min.

### 11-7.3: renamed to DroidDeck-Proton, tier 6
- **Rename:** repo renamed `The412Banner/Banner-Proton` → `The412Banner/DroidDeck-Proton`. Tool folder `DroidDeck-Proton <ver>` (DroidDeck shows it as "DroidDeck-Proton <ver> (Compatible)"), internal name `DroidDeck-Proton-<ver>`, asset `DroidDeck-Proton-<ver>-aarch64.tar.gz`, tag `DroidDeck-Proton-<ver>`. CI fails if "Banner-Proton" appears in assets, folder, version, vdf files or FFmpeg.
- **Tier 6** (`bp-11.7-tier6`), Arihany's fixes:
  - noexec/force_anon in `virtual.c` (games on an SD card start)
  - shlfileop drive-root copy fix
  - Source and binary guards in CI.
- **Device-proven:** DOOMBLADE boots on 11-7.3 with esync and FEX unixlibs. The SD-card fix is not device-tested yet.

### 11-7.2: esync built in
- **Tier 5** (`bp-11.7-tier5`): DroidDeck's `droiddeck-esync` patch (valve-11 series, by maxjivi05) built into Wine. DroidDeck detects "has esync built in" and needs no separate pack.
- **Version file:** written as `<ts> <name>`. 11-7.1's bare timestamp crashed protonfixes on launch.
- **Device-proven:** DOOMBLADE logs `droiddeck-esync: up and running`, never falls back to fsync, holds 91 eventfds, and shows 453 FEXMem regions (the FEX unixlib is in use).

### CI restructure (parallel groups)
- **Layout:** groups graphics / media / misc / fex run in parallel → wine → assemble → verify → release. Each group has its own ccache and a content-keyed output cache. Restored stamps are passed with `make -o`, so cached parts are never rebuilt.
- **Timings:** 79 min single-job before → 57 min cold → 25 min with only the compiler cache warm → **7–9 min fully cached**. Caches use about 2.3 GB of the 10 GB limit.
- **Rule:** all work and builds happen on `main` only, because Actions caches are branch-scoped.

## 2026-10-10 / 11: first build (Banner-Proton 11-7.1)
- **Base:** GE-Proton master after 11-7 + Valve bleeding-edge Wine `981e2f0b` (tiers 1–2).
- **Tier 3:** 17 CachyOS game fixes.
- **Tier 4:** our Bannerlator fixes (WINE_FORCE_SSBS, WINEVMEMMAXSIZE, RtlIsEcCode, sharedgpures.sys, gdiplus, xinput, rsaenh, MAX_FONT_HANDLES, dai_xinput).
- **Size:** debug stripping (`-ggdb` dropped + `strip-dist.py`); tarball 640 MB vs GE's 646 MB.

## Open items
- **SD-card fix (tier 6):** device test owed. Run a game from DroidDeck's SD-card "Second library" with `WINEDEBUG=+virtual` and look for `force_anon: reading` and no "noexec filesystem?".
- **Parked:**
  - `.tar.xz` packing (about 640 → 370 MB download)
  - CachyOS extras: low-latency DXVK/VKD3D, DXVK-Sarek with Armada's probe tweak, small script options; GStreamer only if needed
  - Feature ideas: ARM game-fix DB, FEX profiles, pre-installed runtimes, Adreno defaults
- **Tracking:** CI should follow new GE releases and rebase tiers 2.1–7 on each one.
