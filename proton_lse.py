"""Select the LSE emulator for ARM64 hosts that do not report LSE atomics."""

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


def _is_loader_token(path):
    # glibc's LD_PRELOAD list is delimited by spaces and colons. Tabs are
    # ordinary filename characters and must not be treated as separators.
    return bool(path) and not any(char in path for char in " :")


def configure_lse_preload(env, library_path, machine=None, cpuinfo=None):
    """Prepend the emulator for ARMv8.0 and preserve caller preload settings.

    The alias is deliberately retained after Proton exits: detached Wine
    processes may inherit LD_PRELOAD and start further Wine processes later.
    """
    if env.get("LSE_EMU") == "0" or not cpu_lacks_lse(machine, cpuinfo):
        return False
    if not os.path.isfile(library_path):
        return False

    link_path = None
    # Do not trust TMPDIR: it may contain a space or colon, which makes a
    # preload entry ambiguous to the dynamic loader. /tmp is the conventional
    # Linux runtime directory and is itself a delimiter-free absolute path.
    try:
        link_dir = tempfile.mkdtemp(prefix="droiddeck-lse-", dir="/tmp")
        candidate = os.path.join(link_dir, "liblse_emu.so")
        os.symlink(os.path.abspath(library_path), candidate)
        link_path = candidate
    except OSError:
        if "candidate" in locals():
            try:
                os.unlink(candidate)
            except OSError:
                pass
        if "link_dir" in locals():
            try:
                os.rmdir(link_dir)
            except OSError:
                pass

    # If creating the alias failed, only use the packaged path directly when
    # it is guaranteed to be one LD_PRELOAD token.
    if link_path is None:
        if not _is_loader_token(library_path):
            return False
        link_path = os.path.abspath(library_path)

    existing = env.get("LD_PRELOAD", "")
    # glibc treats only ASCII spaces and colons as separators here; preserving
    # tabs is important for valid filenames containing a tab.
    entries = re.split(r"[ :]+", existing.strip(" :")) if existing.strip(" :") else []
    entries = [entry for entry in entries if entry not in (library_path, link_path)]
    env["LD_PRELOAD"] = link_path + ((":" + ":".join(entries)) if entries else "")
    env.setdefault("LSE_EMU", "1")
    env.setdefault("LSE_EMU_PATCH", "0")
    return True
