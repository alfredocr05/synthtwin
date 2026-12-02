"""THE COMPUTER'S READER (plan P4-D466, lane ARR-a; LANE I4m RULINGS 26 (5) and LANE ARR RULINGS 1 (3)).

Before any hour of work the shipped command tells the person, in plain
words, what a run needs and whether this computer is enough (the
start-of-run check, `cli._weighed_before_starting`, and the doctor).
This module reads the facts that check rests on, and no other module
reads them: the offline audit admits `os.cpu_count` and `os.sysconf`
here alone, `os.sysconf` with its two memory names only
(tools/offline_scan/scan_imports.py).

- `installed_memory()`: the computer's installed memory in bytes, from
  `os.sysconf`'s SC_PHYS_PAGES and SC_PAGE_SIZE (macOS and Linux), or
  None where it cannot be read. On Windows `os.sysconf` does not exist
  and the standard library has no other way to ask without starting a
  program or calling native code, which this package never does
  (charter principle 3): the check says so in plain words and asks the
  person. Total memory, not free memory: no portable call reports what
  is free. (It was `cli._total_memory`, plan P4-D397; the doctor still
  calls the reader through that name.)
- `processor_count()`: the logical processors `os.cpu_count()` reports,
  or None where it cannot say. It counts the computer's processors, not
  the share a container or a scheduler grants this process (that is
  `processor_limit()`).

THE SHARE A SHARED COMPUTER GRANTS THIS PROCESS (lane ENV). On a shared
Linux research computer -- an interactive notebook service, a batch job
scheduler, a container -- a run is held to a share of the computer that
the computer's own figures do not show: a session of 6 GB on a computer
of 384 GB is stopped by the system the moment it passes 6 GB, however
much the computer has. So on Linux this module also reads that share,
from the small text files the Linux kernel keeps for every process, and
the start-of-run check and the doctor use the SMALLER of the share and
the computer's own figure, and say which one they used:

- `memory_limit()`: the least memory limit the process's control groups
  set, in bytes, or None where none is set or none can be read. Version
  2 (one tree): `memory.max` (past it the system stops the process) and
  `memory.high` (past it the system slows it to a crawl) of the
  process's own group and of every group above it as far as the tree is
  visible. Version 1 (a tree a controller): the memory controller's
  `memory.limit_in_bytes` of the group and of every group above it, and
  the `hierarchical_memory_limit` its `memory.stat` reports. "max", the
  version-1 figure that means no limit, and a damaged figure are no
  limit. The group is the one `/proc/self/cgroup` names, found under the
  mount `/proc/self/mountinfo` names for its tree (a container that
  sees its own group as "/" reads the files at the mount itself).
- `processor_limit()`: the least of the processors the process may run
  on (`Cpus_allowed_list` of `/proc/self/status`: the processors a
  scheduler or a container pinned it to), the processor quota of its
  control groups rounded up (version 2 `cpu.max`; version 1
  `cpu.cfs_quota_us` over `cpu.cfs_period_us`, of the group and of every
  group above it), or None where neither is read. A batch job scheduler
  that grants a job processors without pinning it or setting a quota is
  not seen: its grant is told only by a variable of the environment, and
  the product reads none but its data folder's
  (tests/test_floor_is_a_minimum.py). synthtwin runs a step on one
  processor today; the count is said, never used to split work.
- `usable_memory()` and `usable_processors()`: the smaller of the
  computer's own figure and the limit, or the computer's figure where no
  limit is read; None where the computer's own figure cannot be read
  (Windows' memory), since a limit alone says nothing of what the
  computer holds.

Off Linux none of these files exists and the limits are None, so on
macOS and Windows every figure is the one the computer reports, as
before. Every reading is a fixed function of the files named above; a file that is missing, unreadable or damaged reads as no
limit, never as an error, and nothing here raises (a TypeError marks
an internal mismatch alone). The files read are
the kernel's own text files under `/proc` and `/sys` (and wherever
`/proc/self/mountinfo` says the control groups are mounted), never a
path a person typed. Nothing read here reaches a description, a twin
or a report's figures: it decides whether a run starts and what the
person is told.

No file written, no process, no network, no callable and no code loaded.
"""

import os
import pathlib
import sys

# Where the kernel's files are read from: the system's root. The gate
# files point it at a made-up tree to rehearse a container or a job.
ROOT = "/"

# A figure at or past this is no limit: version 1 writes about 2**63 for "none".
NO_LIMIT_FROM = 1 << 60

_DIGITS = "0123456789"


def installed_memory() -> "int | None":
    """This computer's installed memory in bytes, or None where it cannot be read (Windows above all)."""
    if sys.platform == "win32":
        return None
    try:
        pages = os.sysconf("SC_PHYS_PAGES")
        page_size = os.sysconf("SC_PAGE_SIZE")
    except (ValueError, OSError, AttributeError):
        return None
    if pages <= 0 or page_size <= 0:
        return None
    return pages * page_size


def processor_count() -> "int | None":
    """The number of logical processors this computer has, or None where it cannot say."""
    count = os.cpu_count()
    if count is None or count < 1:
        return None
    return count


def on_linux() -> bool:
    """Whether this is Linux, the one system whose kernel keeps the files the limits are read from (the gate files rehearse it elsewhere)."""
    return sys.platform == "linux"


def memory_limit() -> "int | None":
    """The least memory limit this process's control groups set, in bytes; None off Linux, where none is set, or where none can be read.

    Never raises: a missing, unreadable or damaged file is no limit.
    """
    if not on_linux():
        return None
    least: "int | None" = None
    for place in _groups("2", "memory"):
        least = _least(least, _figure(_read(place, "memory.max")))
        least = _least(least, _figure(_read(place, "memory.high")))
    first = True
    for place in _groups("1", "memory"):
        least = _least(least, _figure(_read(place, "memory.limit_in_bytes")))
        if first:
            least = _least(least, _stat_limit(_read(place, "memory.stat")))
            first = False
    return least


def processor_limit() -> "int | None":
    """The fewest processors this process may use, by its pinning and its control groups' quota; None off Linux or where neither is read.

    Never raises: a missing, unreadable or damaged file is no limit.
    """
    if not on_linux():
        return None
    least = _pinned(_read("/", "proc/self/status"))
    for place in _groups("2", "cpu"):
        least = _least(least, _quota_of_max(_read(place, "cpu.max")))
    for place in _groups("1", "cpu"):
        least = _least(least, _quota(_figure(_read(place, "cpu.cfs_quota_us")), _figure(_read(place, "cpu.cfs_period_us"))))
    return least


def usable_memory() -> "int | None":
    """The memory a run of this process may use: the smaller of `installed_memory()` and `memory_limit()`, or None where the installed memory cannot be read."""
    installed = installed_memory()
    if installed is None:
        return None
    limit = memory_limit()
    if limit is None or limit >= installed:
        return installed
    return limit


def usable_processors() -> "int | None":
    """The processors this process may use: the smaller of `processor_count()` and `processor_limit()`, or None where the count cannot be read."""
    count = processor_count()
    if count is None:
        return None
    limit = processor_limit()
    if limit is None or limit >= count:
        return count
    return limit


# -- reading the kernel's files ----------------------------------------------------------------------------
#
# Every text below is checked to be text where it enters a function, so
# the offline audit can read each method call as a call on text; nothing
# a person typed reaches any of them.


def _read(folder: object, name: object) -> str:
    """The text of the kernel's file ``name`` in ``folder`` (read under `ROOT`), '' where it cannot be read."""
    if not isinstance(folder, str):
        raise TypeError("internal check: a kernel file's place was not text")
    if not isinstance(name, str):
        raise TypeError("internal check: a kernel file's name was not text")
    place = pathlib.Path(ROOT, folder.lstrip("/"), name)
    try:
        return place.read_text(encoding="utf-8", errors="replace")
    except (OSError, ValueError):
        return ""


def _cut(text: object, at: object) -> "list[str]":
    """``text`` cut at every ``at``."""
    if not isinstance(text, str):
        raise TypeError("internal check: a kernel file's text was not text")
    if not isinstance(at, str):
        raise TypeError("internal check: a separator was not text")
    return text.split(at)


def _words(text: object) -> "list[str]":
    """``text`` cut at its blanks."""
    if not isinstance(text, str):
        raise TypeError("internal check: a kernel file's text was not text")
    return text.split()


def _trimmed(text: object) -> str:
    if not isinstance(text, str):
        raise TypeError("internal check: a kernel file's text was not text")
    return text.strip()


def _least(least: "int | None", found: "int | None") -> "int | None":
    if found is None:
        return least
    if least is None or found < least:
        return found
    return least


def _whole(text: object) -> "int | None":
    """A whole number written in figures alone (at most 30 of them), or None."""
    if not isinstance(text, str):
        raise TypeError("internal check: a kernel file's text was not text")
    if not text or len(text) > 30:
        return None
    for character in text:
        if character not in _DIGITS:
            return None
    return int(text)


def _figure(text: object) -> "int | None":
    """A limit written in a control group's file: a whole number of one or more under `NO_LIMIT_FROM`, else None ("max" and damage included)."""
    value = _whole(_trimmed(text))
    if value is None or value < 1 or value >= NO_LIMIT_FROM:
        return None
    return value


def _quota(quota: "int | None", period: "int | None") -> "int | None":
    """A processor quota over its period, rounded up to whole processors; None where either is missing."""
    if quota is None or period is None:
        return None
    return max(1, -(-quota // period))


def _quota_of_max(text: object) -> "int | None":
    """Version 2's `cpu.max`: "QUOTA PERIOD", or "max PERIOD" for none."""
    parts = _words(text)
    if len(parts) != 2:
        return None
    return _quota(_figure(parts[0]), _figure(parts[1]))


def _stat_limit(text: object) -> "int | None":
    """Version 1's `hierarchical_memory_limit` line of `memory.stat`, or None."""
    for line in _cut(text, "\n"):
        parts = _words(line)
        if len(parts) == 2 and parts[0] == "hierarchical_memory_limit":
            return _figure(parts[1])
    return None


def _pinned(text: object) -> "int | None":
    """How many processors the `Cpus_allowed_list` line of `/proc/self/status` names ("0-3,8,10-11" is seven), or None."""
    for line in _cut(text, "\n"):
        parts = _cut(line, ":")
        if len(parts) == 2 and _trimmed(parts[0]) == "Cpus_allowed_list":
            return _listed(_trimmed(parts[1]))
    return None


def _listed(text: object) -> "int | None":
    """The count of a processor list "0-3,8,10-11"; None where it is damaged or empty."""
    total = 0
    for piece in _cut(text, ","):
        ends = _cut(piece, "-")
        if len(ends) == 1 and _whole(ends[0]) is not None:
            total += 1
            continue
        first = _whole(ends[0]) if len(ends) == 2 else None
        last = _whole(ends[1]) if len(ends) == 2 else None
        if first is None or last is None or last < first:
            return None
        total += last - first + 1
    return total if total > 0 else None


def _unescaped(text: object) -> str:
    """A path as `/proc/self/mountinfo` writes it, its escaped space, tab, newline and backslash read back."""
    if not isinstance(text, str):
        raise TypeError("internal check: a kernel file's text was not text")
    spaced = text.replace("\\040", " ")
    tabbed = spaced.replace("\\011", "\t")
    broken = tabbed.replace("\\012", "\n")
    return broken.replace("\\134", "\\")


def _group_of(line: object, version: str, controller: str) -> str:
    """The group a line of `/proc/self/cgroup` names for ``version`` (and, in version 1, ``controller``), '' where it names none."""
    if not isinstance(line, str):
        raise TypeError("internal check: a kernel file's text was not text")
    parts = line.split(":", 2)
    if len(parts) != 3 or parts[2][:1] != "/":
        return ""
    if version == "2" and parts[0] == "0" and parts[1] == "":
        return parts[2]
    if version == "1" and controller in _cut(parts[1], ","):
        return parts[2]
    return ""


def _mount_of(line: object, version: str, controller: str) -> "tuple[str, str] | None":
    """(the mount point, the part of the tree it shows) where a line of `/proc/self/mountinfo` mounts ``version``'s tree (of ``controller`` in version 1), else None."""
    if not isinstance(line, str):
        raise TypeError("internal check: a kernel file's text was not text")
    halves = line.split(" - ", 1)
    if len(halves) != 2:
        return None
    mount = _words(halves[0])
    system = _words(halves[1])
    if len(mount) < 5 or not system:
        return None
    if version == "2" and system[0] != "cgroup2":
        return None
    if version == "1" and (system[0] != "cgroup" or len(system) < 3 or controller not in _cut(system[2], ",")):
        return None
    return _unescaped(mount[4]), _unescaped(mount[3])


def _groups(version: str, controller: str) -> "list[str]":
    """The folders of this process's control group of ``version`` ("1" or "2") holding ``controller``'s files: its own first, then each group above it within the mount.

    Read from `/proc/self/cgroup` (which group) and `/proc/self/mountinfo`
    (where its tree is mounted, and which part of the tree the mount
    shows). [] where the process is in no such group or a file is missing.
    """
    group = ""
    for line in _cut(_read("/", "proc/self/cgroup"), "\n"):
        found = _group_of(line, version, controller)
        if found:
            group = found
    if not group:
        return []
    # ...the mount whose part of the tree holds the group, the deepest such part where several do (release 40's
    # outside review, item 13: an unrelated mount listed first had been read as the group's); the first mount only
    # where none holds it (a container seeing its own group as the root).
    first: "tuple[str, str] | None" = None
    best: "tuple[str, str] | None" = None
    depth = -1
    for line in _cut(_read("/", "proc/self/mountinfo"), "\n"):
        mounted = _mount_of(line, version, controller)
        if mounted is None:
            continue
        if first is None:
            first = mounted
        base = _base_of(mounted[1])
        if (not base or group == base or group[: len(base) + 1] == base + "/") and len(base) > depth:
            best, depth = mounted, len(base)
    chosen = best if best is not None else first
    return _upward(chosen[0], chosen[1], group) if chosen is not None else []


def _base_of(shown: object) -> str:
    """A mount's part of the tree without its closing slash ('' for the whole tree)."""
    if not isinstance(shown, str):
        raise TypeError("internal check: a mount's part of the tree was not text")
    return shown.rstrip("/")


def _upward(point: object, shown: object, group: object) -> "list[str]":
    """The group's folder under the mount ``point`` (which shows the part ``shown`` of the tree), then each folder above it up to the mount."""
    if not isinstance(point, str):
        raise TypeError("internal check: a mount point was not text")
    if not isinstance(shown, str):
        raise TypeError("internal check: a mount's part of the tree was not text")
    if not isinstance(group, str):
        raise TypeError("internal check: a control group was not text")
    base = shown.rstrip("/")
    if not base:
        inside = group
    elif group == base or group[: len(base) + 1] == base + "/":
        inside = group[len(base):]
    else:
        inside = "/"
    steps = [piece for piece in _cut(inside, "/") if piece and piece != "." and piece != ".."]
    top = point.rstrip("/")
    folders: "list[str]" = []
    for depth in range(len(steps), -1, -1):
        folder = top
        for piece in steps[:depth]:
            folder = folder + "/" + piece
        folders += [folder or "/"]
    return folders
