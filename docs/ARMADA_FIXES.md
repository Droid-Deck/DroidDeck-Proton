Armada fixes on armada-fixes
============================

This note is for [randomblue24/DroidDeck-Proton](https://github.com/randomblue24/DroidDeck-Proton).
It describes what changes if `armada-fixes` is merged into that fork's `main`.

`main` on the fork is `470fced3`. The Armada work and the upstream merge are on
`armada-fixes`; the merge commit is `0bf19269`. The branch keeps
DroidDeck-Proton's own Wine, FEX, DXVK, and vkd3d-proton patches, and adds the
Armada fixes DroidDeck-Proton did not already have.

The fork's `main` is also two commits behind
[Droid-Deck/DroidDeck-Proton](https://github.com/Droid-Deck/DroidDeck-Proton)
`main`. Those two commits are already on `armada-fixes`, so merging the branch
into the fork's `main` brings them in as well:

- `0ccc59ab` runs private Wine timers in the process that owns them
  ([Droid-Deck/DroidDeck-Proton#103](https://github.com/Droid-Deck/DroidDeck-Proton/pull/103)).
- `5d354cb0` flushes registry files before they replace the old ones
  ([Droid-Deck/DroidDeck-Proton#106](https://github.com/Droid-Deck/DroidDeck-Proton/pull/106)).

Where the fixes live
--------------------

The Armada changes are in `patches/armada/`. `patches/armada/apply.sh` applies
them at the end of `banner-proton/apply-deferred-game-patches.sh`, after
DroidDeck-Proton's deferred patches. Armada's patch numbers are kept. A patch
that does not match exactly fails the build instead of landing in a nearby
function.

The source is [Armada Proton](https://github.com/armada-os/armada-proton)
`v11.0-20261203-7`, from `armada-os/armada` `packages/armada-proton` at
`86a2db0d`.

Wine
----

Fourteen Wine patches:

- ARM64EC exception record passed to the exception hook, for Diablo II:
  Resurrected.
- Guard pages skipped when copying hybrid pointers.
- Hotpatchable `GetDeviceState`, for REFramework, and hotpatchable winevulkan
  loader functions.
- Room above an ARM64EC thread's first stack pointer, and Valve's higher 64-bit
  stack reverted, for Immortals Fenyx Rising.
- The ARM64EC call checker follows x64 jumps into EC code, for Cyberpunk 2077
  with OptiScaler.
- Native exports of hybrid modules redirected in x64 processes, for Star Wars
  Jedi: Fallen Order. `PROTON_NO_EXPORT_REDIRECT=1` turns this off.
- No writes above `rsp` in ARM64EC system calls, for Beyond Good & Evil 20th
  Anniversary.
- x64 debug registers passed to FEX, for Mafia III: Definitive Edition and
  XCOM: Enemy Unknown.
- The real Windows version reported to 64-bit redistributables on ARM64, for
  Halo MCC and Age of Empires DE.
- The audio period read from the device, for Ori and the Will of the Wisps.
- Decoded audio block alignment and byte rate taken from the output format in
  mfreadwrite. This patch is rebased onto GE's video rework.

FEX
---

Fifteen FEX patches, rebased onto FEX-2612.1 and DroidDeck-Proton's
`patches/fex` series:

- A divide error on `DIV` and `IDIV` with a zero divisor, for Enigma Protector
  and Breath of Fire IV.
- Wine's processor count kept, for Divinity: Original Sin EE.
- Code pages write-protected before decoding, and a jump to the same block
  left unlinked, for Java games and Slay the Spire.
- Per-thread execute and data breakpoints, for Mafia III: Definitive Edition
  and XCOM: Enemy Unknown.
- Segment overrides kept for `LODS`.

`apply.sh` commits the FEX patches, so FEX's code-cache key changes and code
cached by an older build is dropped.

Graphics
--------

- DXVK buffers shader-cache reads and rebuilds the cache after a read failure.
- vkd3d-proton can report feature level 12_2 on Turnip.
  `PROTON_AUTO_FEATURE_LEVEL=0` turns this off.
- vkd3d-proton uses fair scheduling for UE5 Nanite culling, for an Adreno 830
  GPU hang.

Game fixes
----------

Armada's per-game fixes are protonfixes entries:

- Mafia: Definitive Edition sets `FEX_STRICTINPROCESSSPLITLOCKS=1`. The game
  froze on a black screen at start when a split atomic tore.
- Batman: Arkham City GOTY, Stellar Blade, God of War Ragnarök, Until Dawn, and
  Marvel's Spider-Man 2 use full x87 precision.
- Ratchet & Clank: Rift Apart reports shader model 6.0.
- Slay the Spire 2 uses Vulkan, disables `tabtip.exe`, and turns off .NET's
  second mapping of code.
- The AMD Dual-Core Optimizer installer is disabled in the `proton` script,
  because it hangs in `msiexec` and the Steam install script never finishes.
  The override is set before that script runs. Steam's `iscriptevaluator.exe`
  skips protonfixes, so a protonfixes entry would not reach the installer.

Proton script
-------------

A builtin DLL left empty by a crash is copied again. Those copies are synced
to disk before the prefix is marked current. If a replacement copy fails, the
prefix is left unmarked so the next launch tries again.

Code Vein
---------

This branch adds no new Code Vein patch. DroidDeck-Proton already carries the
ntdll emulator-page fixes Armada uses for Code Vein, Hogwarts Legacy, and
Persona 5 Strikers.

Left out
--------

These Armada changes were already in DroidDeck-Proton, or do not fit this
build:

- Already present: Wine 0001, 0003, 0004, 0007, 0008, 0009, and 0027; FEX 0002,
  0003, 0011 through 0015, and 0023.
- Not taken: FEX 0001; winegstreamer and winedmo patches 0012 through 0014 and
  0016 through 0019; Wine 0023; DXVK-Sarek; Armada's bundled FFmpeg and
  GStreamer; FEX launcher profiles; Armada's own game-fix engine. Game fixes
  here go through protonfixes.
- Feature-level fixes for Hades II, Final Fantasy Tactics, and The Witcher 3
  are already covered by `patches/vkd3d-proton/0004`.

Build
-----

A local build runs `banner-proton/prep.sh`, then
`banner-proton/apply-deferred-game-patches.sh`, then configure. The deferred
script is what applies `patches/armada`.

The last successful Actions build of the Armada patches was commit `5588a071`,
before `armada-fixes` took the two upstream commits. A merge into `main`
should be rebuilt before that build is installed. The artifact to install is
`DroidDeck-Proton-11-19.9-aarch64` from that rebuild, not the repository
source zip.
