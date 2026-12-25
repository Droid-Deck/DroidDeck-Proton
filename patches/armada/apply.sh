#!/usr/bin/env bash
# Fixes from Armada Proton (armada-os/armada, packages/armada-proton) that DroidDeck-Proton does not carry.
# Run by banner-proton/apply-deferred-game-patches.sh after every other patch.
# Each directory is named after the source tree it patches; patches apply in file name order.
set -euo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd)
dir=$root/patches/armada

apply_dir() {
  local sub=$1 tree=$2 p
  for p in "$dir/$sub"/*.patch; do
    echo "Armada patch: $sub/$(basename "$p")"
    patch -d "$tree" -Np1 --fuzz=0 --forward --no-backup-if-mismatch < "$p"
  done
}

[ -f "$root/wine/configure.ac" ] && apply_dir wine "$root/wine"
[ -f "$root/dxvk/meson.build" ] && apply_dir dxvk "$root/dxvk"
[ -f "$root/vkd3d-proton/meson.build" ] && apply_dir vkd3d-proton "$root/vkd3d-proton"
[ -d "$root/protonfixes/gamefixes-steam" ] && apply_dir protonfixes "$root/protonfixes"

if [ -f "$root/FEX/CMakeLists.txt" ]; then
  apply_dir FEX "$root/FEX"
  # FEX keys its code caches on its commit (patches/armada/FEX/0009), so patched code must change the commit:
  # code cached by an older build would otherwise keep the bugs these patches fix.
  git -C "$root/FEX" add -A -- . ':!External'
  GIT_AUTHOR_DATE='@0 +0000' GIT_COMMITTER_DATE='@0 +0000' \
    git -C "$root/FEX" -c user.name=DroidDeck-Proton -c user.email=noreply@droiddeck commit -q -m "DroidDeck-Proton patches"
  echo "FEX: $(git -C "$root/FEX" describe --tags --long --abbrev=7 2>/dev/null || git -C "$root/FEX" rev-parse --short=7 HEAD)"
fi
