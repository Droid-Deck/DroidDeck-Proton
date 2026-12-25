#!/bin/bash
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
cd "$root/wine"
apply() {
  local p=$1
  echo "deferred game patch: $(basename "$p")"
  patch -Np1 --forward < "$p"
}
apply "$root/patches/game-patches/wow-forever-arm64ec-ntdll.patch"
apply "$root/patches/wine-hotfixes/pending/server-android-shared-storage-owner.patch"
apply "$root/patches/wine-hotfixes/pending/server-directory-users-ace.patch"
apply "$root/patches/wine-hotfixes/pending/ntdll-i386-recover-lost-wake-on-address.patch"
apply "$root/patches/wine-hotfixes/pending/ntdll-wine-files-not-readonly.patch"
apply "$root/patches/wine-hotfixes/pending/ntdll-android-storage-case-insensitive.patch"
apply "$root/patches/game-patches/dirt-telemetry-sendto-closed-socket.patch"
apply "$root/patches/wine-hotfixes/pending/ntdll-wow64-exe-preferred-base.patch"
apply "$root/patches/wine-hotfixes/pending/winebuild-arm64x-import-thunk-hotpatch.patch"
apply "$root/patches/wine-hotfixes/pending/winex11-report-ime-context-focus.patch"
apply "$root/patches/wine-hotfixes/pending/ntdll-arm64ec-process-breakpoint-rip.patch"
apply "$root/patches/wine-hotfixes/pending/ntdll-server-return-event-sync-fd-on-create.patch"
apply "$root/patches/wine-hotfixes/pending/ntdll-close-sync-handle-outside-fd-cache-mutex.patch"
apply "$root/patches/wine-hotfixes/pending/ntdll-server-reuse-closed-private-events.patch"
apply "$root/patches/wine-hotfixes/pending/ntdll-skip-xattr-queries-on-unsupported-filesystems.patch"
apply "$root/patches/wine-hotfixes/pending/ntdll-skip-listing-case-folding-dir-for-missing-file.patch"
apply "$root/patches/wine-hotfixes/pending/winedmo-flush-parser-on-drain.patch"
apply "$root/patches/wine-hotfixes/pending/winedmo-accept-input-after-drain.patch"
apply "$root/patches/wine-hotfixes/pending/mmdevapi-skip-death-stranding-code-hooks-on-arm64ec.patch"
apply "$root/patches/wine-hotfixes/pending/ntdll-arm64ec-get-context-null.patch"
apply "$root/patches/wine-hotfixes/pending/ntdll-futex-entry-pool.patch"
apply "$root/patches/wine-hotfixes/pending/ntdll-arm64ec-fill-hybrid-pointers-in-image-copies.patch"
# Test build B: do not report XSAVE, AVX and AVX2 in KUSER_SHARED_DATA on ARM64, as 11-12.8 did.
sed -i -E '/features\[PF_(XSAVE_ENABLED|AVX_INSTRUCTIONS_AVAILABLE|AVX2_INSTRUCTIONS_AVAILABLE)\] += TRUE;/d' dlls/ntdll/unix/system.c
[ "$(grep -cE 'features\[PF_(XSAVE_ENABLED|AVX_INSTRUCTIONS_AVAILABLE|AVX2_INSTRUCTIONS_AVAILABLE)\] += TRUE;' dlls/ntdll/unix/system.c)" = 0 ]
if [ -f "$root/FEX/CMakeLists.txt" ]; then
  cd "$root/FEX"
  for p in "$root"/patches/fex/*.patch; do
    echo "FEX patch: $(basename "$p")"
    patch -Np1 --forward < "$p"
  done
  # FEX's rpmalloc is a submodule of its own, out of reach of the series above.
  for p in "$root"/patches/fex/rpmalloc/*.patch; do
    echo "FEX rpmalloc patch: $(basename "$p")"
    patch -d External/rpmalloc -Np1 --forward < "$p"
  done
fi
