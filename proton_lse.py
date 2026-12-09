"""Select the LSE emulator for ARM64 hosts that do not report LSE atomics."""

import atexit
import os
import platform
import re
import tempfile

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

    # glibc tokenizes LD_PRELOAD on both spaces and colons; quoting does not
    # protect a packaged Proton path such as "DroidDeck-Proton 11". Create a
    # private, space-free symlink for this launcher and remove it at exit.
    link_dir = tempfile.mkdtemp(prefix="droiddeck-lse-")
    link_path = os.path.join(link_dir, "liblse_emu.so")
    try:
        os.symlink(os.path.abspath(library_path), link_path)
    except OSError:
        try:
            os.rmdir(link_dir)
        except OSError:
            pass
        return False

    def cleanup_link(directory=link_dir, link=link_path):
        try:
            os.unlink(link)
        except OSError:
            pass
        try:
            os.rmdir(directory)
        except OSError:
            pass

    atexit.register(cleanup_link)

    existing = env.get("LD_PRELOAD", "")
    entries = re.split(r"[\s:]+", existing.strip()) if existing.strip() else []
    entries = [entry for entry in entries if entry != library_path and entry != link_path]
    env["LD_PRELOAD"] = link_path + ((":" + ":".join(entries)) if entries else "")
    env.setdefault("LSE_EMU", "1")
    env.setdefault("LSE_EMU_PATCH", "0")
    return True
