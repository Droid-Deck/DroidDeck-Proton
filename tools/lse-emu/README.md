# ARM64 LSE emulation for Proton

This directory builds a glibc-host AArch64 preload library for Proton's arm64 Wine processes. It is compiled for the ARMv8-A baseline, checked for LSE instructions, and packaged at `files/lib/wine/aarch64-unix/liblse_emu.so`. Proton prepends it to the session's `LD_PRELOAD` only when `/proc/cpuinfo` has at least one ARM64 `Features:` line without the exact `atomics` flag. The same session environment is passed to Wine, wineserver, and their child processes. Existing `LD_PRELOAD`, `WINE_LD_PRELOAD`, and explicit `LSE_EMU` settings are preserved; patch mode defaults off.

The implementation retains the source file's `GPL-3.0-or-later` identifier and SildurFX copyright. The underlying emulator was copied from [SildurFX/LSE-Emu](https://github.com/SildurFX/LSE-Emu), upstream commit `8bc9548ac6fd24a8d506b266b17ba8d0e71a9b01`. DroidDeck's copy also carried two earlier fixes, credited in its history to LunaDL: preserve NZCV across min/max stubs and store back on `CASP` mismatch. The ARMv8.0 branch changes to patch failure handling and its test seam were authored in commits associated by GitHub with `certier`; the full code is not represented as wholly original work. See [COPYING](COPYING) for the GPL text and [NOTICE](NOTICE) for concise distribution attribution. The build script emits these as `files/LICENSE.LSE-Emu` and `files/NOTICE.LSE-Emu` alongside the library.

Build/package validation from the repository root:

```sh
CC=aarch64-linux-gnu-gcc OBJDUMP=aarch64-linux-gnu-objdump \
  tools/lse-emu/build.sh /tmp/lse-dist
```

The output is `/tmp/lse-dist/files/lib/wine/aarch64-unix/liblse_emu.so`; the matching license and notice files are placed in `/tmp/lse-dist/files/`. Run the focused unit and QEMU tests with:

```sh
python3 -m unittest discover -s tools/lse-emu/tests -p 'test_*.py' -v
```

The QEMU suite exercises ARMv8.0 emulation and an LSE-capable CPU. It does not replace testing with the target Proton artifact on a physical ARMv8.0 device. Signal-handler coexistence with every Wine/FEX workload and real-device process coverage remain runtime validation items.
