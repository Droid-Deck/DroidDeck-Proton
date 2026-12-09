"""Select the LSE emulator for ARM64 hosts that do not report LSE atomics."""

import os
import platform
import re

_FEATURES_RE = re.compile(r"^\s*Features\s*:\s*(.*)$", re.IGNORECASE)
_ARM64_MACHINES = {"aarch64", "arm64"}


def cpu_lacks_lse(machine=None, cpuinfo=None):
    """Return true when an ARM64 CPU feature line lacks the exact atomics flag.

    If /proc/cpuinfo cannot be read, or has no usable Features lines, fail closed
    and leave Proton's launch environment unchanged.
    """
    machine = (machine or platform.machine()).lower()
    if machine not in _ARM64_MACHINES:
        return False

    if cpuinfo is None:
        try:
            with open("/proc/cpuinfo", encoding="ascii", errors="replace") as source:
                cpuinfo = source.read()
        except OSError:
            return False

    feature_sets = []
    for line in cpuinfo.splitlines():
        match = _FEATURES_RE.match(line)
        if match:
            feature_sets.append(set(match.group(1).split()))

    return bool(feature_sets) and any("atomics" not in features for features in feature_sets)


def configure_lse_preload(env, library_path, machine=None, cpuinfo=None):
    """Prepend the emulator for ARMv8.0 and preserve caller preload settings.

    The function only changes the supplied session environment. It does not
    modify the current Python process or Wine's separate WINE_LD_PRELOAD value.
    """
    if env.get("LSE_EMU") == "0" or not cpu_lacks_lse(machine, cpuinfo):
        return False
    if not os.path.isfile(library_path):
        return False

    existing = env.get("LD_PRELOAD", "")
    entries = existing.split(":") if existing else []
    entries = [entry for entry in entries if entry != library_path]
    env["LD_PRELOAD"] = library_path + ((":" + ":".join(entries)) if entries else "")
    env.setdefault("LSE_EMU", "1")
    env.setdefault("LSE_EMU_PATCH", "0")
    return True
