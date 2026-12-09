#!/usr/bin/env bash
set -euo pipefail

DIST_BASE=${1:?usage: build.sh <dist-base>}
CC=${CC:-aarch64-linux-gnu-gcc}
OBJDUMP=${OBJDUMP:-aarch64-linux-gnu-objdump}
HERE=$(cd "$(dirname "$0")" && pwd)
OUT="$DIST_BASE/files/lib/wine/aarch64-unix/liblse_emu.so"
TMP_OUT="${OUT}.tmp.$"

cleanup() { rm -f "$TMP_OUT"; }
trap cleanup EXIT HUP INT TERM
mkdir -p "$(dirname "$OUT")"
rm -f "$TMP_OUT"
"$CC" -shared -fPIC -O2 -march=armv8-a -mno-outline-atomics -pthread \
  -Wall -Wextra -Wno-unused-parameter \
  -Wl,-z,now,-z,max-page-size=65536 \
  -o "$TMP_OUT" "$HERE/lse_emu.c" -ldl
python3 "$HERE/check_armv8_a.py" --objdump "$OBJDUMP" "$TMP_OUT"
install -D -m 644 "$HERE/COPYING" "$DIST_BASE/files/LICENSE.LSE-Emu"
install -D -m 644 "$HERE/NOTICE" "$DIST_BASE/files/NOTICE.LSE-Emu"
mv -f "$TMP_OUT" "$OUT"
trap - EXIT HUP INT TERM
