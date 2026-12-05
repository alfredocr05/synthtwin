"""The memory and processors a shared computer grants a run, and what the check says of them (lane ENV).

On a shared Linux research computer -- an interactive notebook service, a
batch job scheduler, a container -- a run is held to a share of the
computer that the computer's own figures do not show: a session of 8 GB on
a computer of 384 GB is stopped by the system as soon as it passes 8 GB.
`synthtwin.computer` reads that share from the Linux kernel's own files
(control groups of version 2 and version 1, the processors the process is
pinned to, the processor quota of its control groups), and the start-of-run check
and the doctor use the smaller of the share and the computer's figure and
say which they used. Every case here rehearses a computer in a made-up tree
of those files (`computer.ROOT`), so it runs alike on every system CI runs
on; a GENERATED SWEEP holds every place a limit can stand to the figure it
must give.
"""

import itertools
import pathlib

import pytest

import fixtures
from synthtwin import cli, computer, errors, results, sizing
from synthtwin.cli import main

GIB = 1024 ** 3
JOURNEY = cli._JOURNEY_STEPS
V1_NONE = "9223372036854771712"  # what version 1 writes for "no limit"


@pytest.fixture
def linux(tmp_path, monkeypatch):
    """A made-up Linux computer: its kernel's files under ``tmp_path``, 384 GB and 96 processors."""
    monkeypatch.setattr(computer, "ROOT", str(tmp_path))
    monkeypatch.setattr(computer, "on_linux", lambda: True)
    monkeypatch.setattr(computer, "installed_memory", lambda: 384 * GIB)
    monkeypatch.setattr(computer.os, "cpu_count", lambda: 96)
    return tmp_path


def _write(root: pathlib.Path, place: str, text: str) -> None:
    target = root / place.lstrip("/")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8", newline="\n")


def _v2(root: pathlib.Path, group: str, point: str = "/sys/fs/cgroup", shown: str = "/") -> pathlib.Path:
    """A version-2 computer: the process in ``group``, the tree mounted at ``point`` showing its part ``shown``."""
    _write(root, "proc/self/cgroup", f"0::{group}\n")
    _write(
        root, "proc/self/mountinfo",
        "22 1 0:21 / /proc rw,nosuid shared:12 - proc proc rw\n"
        f"30 22 0:26 {shown} {point} rw,nosuid,nodev,noexec shared:4 - cgroup2 cgroup2 rw,nsdelegate\n",
    )
    return root / point.lstrip("/")


def _v1(root: pathlib.Path, group: str, shown: str = "/") -> pathlib.Path:
    """A version-1 computer: the process in ``group`` of the memory and processor trees."""
    _write(root, "proc/self/cgroup", f"12:pids:{group}\n4:memory:{group}\n3:cpu,cpuacct:{group}\n")
    _write(
        root, "proc/self/mountinfo",
        f"31 25 0:27 {shown} /sys/fs/cgroup/memory rw,nosuid - cgroup cgroup rw,memory\n"
        f"32 25 0:28 {shown} /sys/fs/cgroup/cpu,cpuacct rw,nosuid - cgroup cgroup rw,cpu,cpuacct\n",
    )
    return root / "sys/fs/cgroup"


# -- the memory limit, version 2: a generated sweep of where it stands --------------------------------------

GROUP = "/user.slice/job.scope/session"


@pytest.mark.parametrize("depth", range(4))
@pytest.mark.parametrize("name", ["memory.max", "memory.high"])
def test_a_version_2_limit_is_read_at_every_depth_of_the_tree(linux, depth, name):
    """The process's own group (depth 0) and each group above it, up to the mount (depth 3): the limit is found."""
    mount = _v2(linux, GROUP)
    steps = GROUP.strip("/").split("/")
    folder = mount.joinpath(*steps[: len(steps) - depth]) if depth < len(steps) else mount
    for level in range(len(steps) + 1):
        place = mount.joinpath(*steps[:level])
        _write(place, "memory.max", "max\n")
    _write(folder, name, f"{8 * GIB}\n")
    assert computer.memory_limit() == 8 * GIB
    assert computer.usable_memory() == 8 * GIB


def test_the_least_of_several_version_2_limits_is_the_limit(linux):
    mount = _v2(linux, GROUP)
    _write(mount / "user.slice", "memory.max", f"{64 * GIB}\n")
    _write(mount / "user.slice/job.scope", "memory.max", f"{16 * GIB}\n")
    _write(mount / "user.slice/job.scope/session", "memory.max", "max\n")
    _write(mount / "user.slice/job.scope/session", "memory.high", f"{12 * GIB}\n")
    assert computer.memory_limit() == 12 * GIB


def test_max_everywhere_is_no_limit_and_the_installed_memory_stands(linux):
    mount = _v2(linux, GROUP)
    for place in (mount, mount / "user.slice", mount / "user.slice/job.scope", mount / "user.slice/job.scope/session"):
        _write(place, "memory.max", "max\n")
        _write(place, "memory.high", "max\n")
    assert computer.memory_limit() is None
    assert computer.usable_memory() == 384 * GIB


def test_a_container_that_sees_its_own_group_as_the_root_reads_the_mount(linux):
    """Inside a container's own namespace the group reads "/" and its limit is the mount's own file."""
    mount = _v2(linux, "/")
    _write(mount, "memory.max", f"{8 * GIB}\n")
    assert computer.memory_limit() == 8 * GIB


def test_a_mount_that_shows_part_of_the_tree_is_read_where_it_shows_it(linux):
    """A container without its own namespace: the mount shows /docker/abc, the process is in /docker/abc."""
    mount = _v2(linux, "/docker/abc", shown="/docker/abc")
    _write(mount, "memory.max", f"{6 * GIB}\n")
    assert computer.memory_limit() == 6 * GIB
    # ...and a group below the part shown is read under it.
    mount = _v2(linux, "/docker/abc/inner", shown="/docker/abc")
    _write(mount / "inner", "memory.max", f"{3 * GIB}\n")
    assert computer.memory_limit() == 3 * GIB


def test_a_limit_above_the_installed_memory_leaves_the_installed_memory(linux):
    mount = _v2(linux, "/")
    _write(mount, "memory.max", f"{600 * GIB}\n")
    assert computer.memory_limit() == 600 * GIB
    assert computer.usable_memory() == 384 * GIB


@pytest.mark.parametrize("text", ["", "max", "garbage\n", "-1\n", "0\n", "1.5e9\n", "8 GB\n", V1_NONE + "\n",
                                  "9" * 40 + "\n"])
def test_a_damaged_or_unlimited_figure_is_no_limit(linux, text):
    mount = _v2(linux, "/")
    _write(mount, "memory.max", text)
    assert computer.memory_limit() is None


def test_missing_files_and_other_systems_read_no_limit(linux, monkeypatch):
    assert computer.memory_limit() is None and computer.processor_limit() is None
    _write(linux, "proc/self/cgroup", "0::/a\n")
    assert computer.memory_limit() is None  # no mountinfo
    mount = _v2(linux, "/a")
    _write(mount / "a", "memory.max", f"{GIB}\n")
    assert computer.memory_limit() == GIB
    monkeypatch.setattr(computer, "on_linux", lambda: False)
    assert computer.memory_limit() is None and computer.processor_limit() is None


def test_only_linux_reads_the_kernel_s_files(monkeypatch):
    for system, linux_or_not in (("linux", True), ("darwin", False), ("win32", False)):
        monkeypatch.setattr(computer.sys, "platform", system)
        assert computer.on_linux() is linux_or_not


def test_a_mount_point_written_with_a_space_is_read_back(linux):
    _write(linux, "proc/self/cgroup", "0::/\n")
    _write(linux, "proc/self/mountinfo", "30 22 0:26 / /sys/fs/c\\040group rw - cgroup2 cgroup2 rw\n")
    _write(linux / "sys/fs/c group", "memory.max", f"{2 * GIB}\n")
    assert computer.memory_limit() == 2 * GIB


# -- the memory limit, version 1 and a hybrid computer ------------------------------------------------------


def test_a_version_1_limit_and_its_parents(linux):
    trees = _v1(linux, "/slurm/job_7")
    _write(trees / "memory/slurm/job_7", "memory.limit_in_bytes", V1_NONE + "\n")
    _write(trees / "memory/slurm", "memory.limit_in_bytes", f"{24 * GIB}\n")
    _write(trees / "memory", "memory.limit_in_bytes", V1_NONE + "\n")
    assert computer.memory_limit() == 24 * GIB


def test_a_version_1_hierarchical_limit_is_read_from_its_statistics(linux):
    """A limit set above the part of the tree the mount shows is only told by memory.stat's hierarchical figure."""
    trees = _v1(linux, "/")
    _write(trees / "memory", "memory.limit_in_bytes", V1_NONE + "\n")
    _write(trees / "memory", "memory.stat", f"cache 0\nrss 12\nhierarchical_memory_limit {10 * GIB}\n")
    assert computer.memory_limit() == 10 * GIB


def test_version_1_with_no_limit_anywhere_is_no_limit(linux):
    trees = _v1(linux, "/a")
    _write(trees / "memory/a", "memory.limit_in_bytes", V1_NONE + "\n")
    _write(trees / "memory/a", "memory.stat", f"hierarchical_memory_limit {V1_NONE}\n")
    assert computer.memory_limit() is None


def test_a_hybrid_computer_reads_both_trees(linux):
    _write(linux, "proc/self/cgroup", "4:memory:/a\n0::/b\n")
    _write(
        linux, "proc/self/mountinfo",
        "31 25 0:27 / /sys/fs/cgroup/memory rw - cgroup cgroup rw,memory\n"
        "33 25 0:29 / /sys/fs/cgroup/unified rw - cgroup2 cgroup2 rw\n",
    )
    _write(linux / "sys/fs/cgroup/memory/a", "memory.limit_in_bytes", f"{20 * GIB}\n")
    _write(linux / "sys/fs/cgroup/unified/b", "memory.max", f"{9 * GIB}\n")
    assert computer.memory_limit() == 9 * GIB


# -- the processors -------------------------------------------------------------------------------------------


@pytest.mark.parametrize("listed, count", [("0-3", 4), ("0,2,4", 3), ("0-3,8-11", 8), ("5", 1), ("0-95", 96),
                                           ("3-1", None), ("a-b", None), ("", None), ("0-", None)])
def test_the_processors_a_process_is_pinned_to(linux, listed, count):
    _write(linux, "proc/self/status", f"Name:\tpython3\nCpus_allowed:\tff\nCpus_allowed_list:\t{listed}\nVmRSS:\t1 kB\n")
    assert computer.processor_limit() == count


@pytest.mark.parametrize("text, count", [("200000 100000", 2), ("150000 100000", 2), ("50000 100000", 1),
                                         ("max 100000", None), ("800000 100000", 8), ("bad", None)])
def test_a_version_2_processor_quota_rounded_up(linux, text, count):
    mount = _v2(linux, "/")
    _write(mount, "cpu.max", text + "\n")
    assert computer.processor_limit() == count


def test_a_version_1_processor_quota_and_its_none(linux):
    trees = _v1(linux, "/j")
    _write(trees / "cpu,cpuacct/j", "cpu.cfs_quota_us", "400000\n")
    _write(trees / "cpu,cpuacct/j", "cpu.cfs_period_us", "100000\n")
    assert computer.processor_limit() == 4
    _write(trees / "cpu,cpuacct/j", "cpu.cfs_quota_us", "-1\n")
    assert computer.processor_limit() is None


@pytest.mark.parametrize("name", ["NSLOTS", "SLURM_CPUS_PER_TASK", "NCPUS", "OMP_NUM_THREADS"])
def test_a_scheduler_s_variable_is_not_read(linux, monkeypatch, name):
    """The product reads no environment but its data folder's (tests/test_floor_is_a_minimum.py): a scheduler's grant
    is seen through the pinning and the quota alone, never through its variable."""
    monkeypatch.setenv(name, "4")
    assert computer.processor_limit() is None
    assert computer.usable_processors() == 96


def test_the_fewest_processors_of_every_reading_and_the_computer(linux, monkeypatch):
    _write(linux, "proc/self/status", "Cpus_allowed_list:\t0-5\n")
    mount = _v2(linux, "/")
    _write(mount, "cpu.max", "800000 100000\n")
    assert computer.processor_limit() == 6
    assert computer.usable_processors() == 6
    _write(linux, "proc/self/status", "Cpus_allowed_list:\t0-399\n")
    assert computer.processor_limit() == 8
    monkeypatch.setattr(computer.os, "cpu_count", lambda: 4)
    assert computer.usable_processors() == 4


def test_the_usable_figures_where_the_computer_s_own_cannot_be_read(linux, monkeypatch):
    """Windows' memory: a limit alone says nothing of what the computer holds, so nothing is decided."""
    mount = _v2(linux, "/")
    _write(mount, "memory.max", f"{8 * GIB}\n")
    monkeypatch.setattr(computer, "installed_memory", lambda: None)
    assert computer.usable_memory() is None
    monkeypatch.setattr(computer.os, "cpu_count", lambda: None)
    assert computer.usable_processors() is None


# -- what the check and the doctor do with it -----------------------------------------------------------------


def _limited(root: pathlib.Path, limit: int) -> None:
    _write(_v2(root, "/"), "memory.max", f"{limit}\n")


def _ordinary(columns: int) -> sizing.Cells:
    return sizing.Cells(4.2, 1, 1 / columns, 7.0, tuple([(5.0, 4.0)] * (columns - 1) + [(float("inf"), 7.0)]))


def _needs(rows: int, columns: int, cells=None) -> "tuple[sizing.Need, ...]":
    return tuple(one for one in sizing.needs_of(rows, columns, cells) if one.step.name in JOURNEY)


def _weighed(monkeypatch, rows, columns, cells=None, terminal=False):
    monkeypatch.setattr(cli, "_progress_at_a_terminal", lambda stream=1: terminal)
    session = cli._Session(screen=[], ask=None)
    cli._OPEN.sessions.append(session)
    try:
        started = cli._weighed_before_starting("visits.csv", rows, columns, True, JOURNEY, cells)
    finally:
        cli._OPEN.sessions.remove(session)
    return started, session


def _out(session) -> str:
    return "".join(text for stream, text in session.screen if stream == cli._OUT)


def test_the_check_weighs_the_limit_and_says_which_memory_it_used(linux):
    _limited(linux, 8 * GIB)
    assert cli._total_memory() == 8 * GIB
    assert cli._memory_bound(8 * GIB) == 384 * GIB
    assert cli._memory_bound(384 * GIB) is None
    assert cli._memory_bound(None) is None


def test_a_run_the_computer_holds_and_the_limit_does_not_is_refused_with_the_limit_s_words(linux, monkeypatch):
    """384 GB in the computer, 8 GB granted: 3,000,000 x 50 is refused, before any work, in the limit's words."""
    rows, columns = 3_000_000, 50
    cells = _ordinary(columns)
    needs = _needs(rows, columns, cells)
    assert sizing.first_over(needs, 384 * GIB) is None
    over = sizing.first_over(needs, 8 * GIB)
    assert over is not None
    started, session = _weighed(monkeypatch, rows, columns, cells)
    assert started is True, "without a limit the computer holds it"
    _limited(linux, 8 * GIB)
    started, session = _weighed(monkeypatch, rows, columns, cells)
    assert started is False and session.step == results.STEP_MEMORY
    said = " ".join(session.refusal_words)
    assert "It does not fit: this run may use 8.0 GB of memory, a limit the system it runs under sets" in said
    assert errors.LIMIT_SETTERS in said and "the computer itself has 384.0 GB" in said
    assert "at most 6.0 GB of the 8.0 GB" in said
    least = sizing.least_installed(over.peak_bytes)
    assert f"Please ask for a session or a job with at least {sizing.gigabytes_up(least)} of memory" in said
    assert "sold with" not in said and "this computer has" not in said
    fewer = sizing.columns_that_fit(rows, columns, cells, 8 * GIB, JOURNEY)
    assert fewer is not None and f"about {fewer:,} of its 50 columns fit in 8.0 GB" in said
    assert "A low-memory mode" in said and "no setting today makes this run fit in 8.0 GB" in said


def test_under_a_limit_the_usual_programs_are_not_counted(linux, monkeypatch):
    """8 GB installed: close the other programs. 8 GB granted on a big computer: no such caution, and it fits."""
    rows = 2_000_000
    cells = _ordinary(50)
    peak = max(one.peak_bytes for one in _needs(rows, 50, cells))
    assert sizing.room_of(peak, 8 * GIB) == sizing.ROOM_CLOSE_OTHERS
    assert sizing.room_of(peak, 8 * GIB, limited=True) == sizing.ROOM_FITS
    monkeypatch.setattr(computer, "installed_memory", lambda: 8 * GIB)
    started, session = _weighed(monkeypatch, rows, 50, cells)
    assert started is True and [one.key for one in session.warnings] == [results.CAUTION_CLOSE_OTHER_PROGRAMS]
    monkeypatch.setattr(computer, "installed_memory", lambda: 384 * GIB)
    _limited(linux, 8 * GIB)
    started, session = _weighed(monkeypatch, rows, 50, cells, terminal=True)
    assert started is True and not session.warnings
    said = _out(session)
    assert "This run may use 8.0 GB of memory, a limit the system it runs under sets" in said
    assert "the computer itself has 384.0 GB: the run fits." in said
    assert "room left for other programs" not in said


def test_a_run_that_may_not_fit_the_limit_says_the_limit(linux, monkeypatch):
    columns = 300
    cells = sizing.Cells(37.0, 1, 1.0, 37.0)
    _limited(linux, 16 * GIB)
    for rows in range(20_000, 2_000_000, 20_000):
        needs = _needs(rows, columns, cells)
        if sizing.first_over(needs, 16 * GIB) is None and sizing.first_maybe_over(needs, 16 * GIB) is not None:
            break
    else:
        raise AssertionError("no size may-not-fit 16 GB")
    started, session = _weighed(monkeypatch, rows, columns, cells)
    assert started is True and [one.key for one in session.warnings] == [results.CAUTION_MAY_NOT_FIT]
    said = session.warnings[0].words
    assert "step take of what this run may use: 16.0 GB of memory, a limit the system it runs under sets" in said
    assert "please ask for a session or a job with at least" in said and "on this computer" not in said


@pytest.mark.parametrize("limit_gib", [2, 4, 8, 16, 32, 64])
def test_the_refusal_is_drawn_at_the_limit_on_every_size(linux, monkeypatch, limit_gib):
    """A GENERATED SWEEP (6 limits x 4 widths x 8 row counts): a run is refused exactly where the limit's budget is passed,
    whatever the computer's own 384 GB would hold, and the words name the limit whenever they name a memory."""
    _limited(linux, limit_gib * GIB)
    for columns, rows in itertools.product((20, 50, 100, 300), (20_000, 100_000, 250_000, 500_000, 1_000_000,
                                                               2_000_000, 4_000_000, 10_000_000)):
        cells = _ordinary(columns)
        needs = _needs(rows, columns, cells)
        started, session = _weighed(monkeypatch, rows, columns, cells)
        assert started is (sizing.first_over(needs, limit_gib * GIB) is None), (columns, rows)
        for words in session.refusal_words + [one.words for one in session.warnings]:
            assert "this computer has" not in words and "the computer itself has 384.0 GB" in words, (columns, rows)
            assert "close the other programs" not in words


def test_the_doctor_names_the_limit_and_the_processors(linux, monkeypatch):
    check = cli._check_memory(cli._total_memory())
    assert check.passed and check.line.endswith("This computer has 384.0 GB of memory")
    _limited(linux, 8 * GIB)
    check = cli._check_memory(cli._total_memory())
    assert "This session or job may use 8.0 GB of memory, a limit the system it runs under sets" in check.line
    assert "the computer itself has 384.0 GB" in check.line and "processors" not in check.line
    _write(linux, "proc/self/status", "Cpus_allowed_list:\t0-1\n")
    check = cli._check_memory(cli._total_memory())
    assert "it may use 2 of the computer's 96 processors (synthtwin runs each step on one)" in check.line
    _write(linux / "sys/fs/cgroup", "memory.max", "max\n")
    check = cli._check_memory(cli._total_memory())
    assert "This computer has 384.0 GB of memory; this session or job may use 2 of its 96 processors" in check.line
    weighed = cli._weighed(10 * GIB, False, 8 * GIB)
    assert "this computer's 8.0 GB" in weighed.line
    _limited(linux, 8 * GIB)
    weighed = cli._weighed(10 * GIB, False, 8 * GIB)
    assert "the 8.0 GB this session or job may use" in weighed.line and "Ask for a session or a job" in weighed.line


def _profiled(tmp_path, name):
    table = fixtures.write(tmp_path / name, "clinic.csv", fixtures.every_role_table())
    assert main(["profile", str(table)]) == 0
    return {place.name: place.read_bytes() for place in sorted((tmp_path / name).iterdir())}


def test_a_limit_moves_no_byte_the_command_writes(tmp_path, monkeypatch, capsys):
    """Through the shipped command: the same description, summary and questions with a limit read as without one."""
    kernel = tmp_path / "kernel"
    monkeypatch.setattr(computer, "ROOT", str(kernel))
    (tmp_path / "plain").mkdir()
    (tmp_path / "limited").mkdir()
    plain = _profiled(tmp_path, "plain")
    monkeypatch.setattr(computer, "on_linux", lambda: True)
    monkeypatch.setattr(computer, "installed_memory", lambda: 384 * GIB)
    _limited(kernel, 4 * GIB)
    assert cli._total_memory() == 4 * GIB
    limited = _profiled(tmp_path, "limited")
    capsys.readouterr()
    assert sorted(plain) == sorted(limited)
    for name in plain:
        if name.endswith(".csv"):
            continue
        assert plain[name] == limited[name], name


# -- the notebook service's container (lane ENV-2) ----------------------------------------------------------------
#
# A notebook service with a terminal runs each person's session in a container (or a service unit) whose memory is
# the figure chosen at login, from a menu (8 GB when left blank, up to 512 GB), on a computer much larger than any
# session. The shapes below are the kernel's files as a session sees them on the hosts such services run on: a
# container of a version-1 host (Ubuntu 20.04 and its kin mount version 1 by default) seeing its own group by its
# full name, a container of a cluster scheduler on version 1, a container of a version-2 host in a namespace of its
# own (its group reads "/"), and a service unit on a version-2 host with no container. Each is swept over the menu.

ID = "4f1b9c0e" * 8
NOTEBOOK_MENU_GIB = (8, 16, 32, 64, 128, 256, 512)
NOTEBOOK_HOST_GIB = 1024
V1_CONTROLLERS = ("pids", "memory", "cpu,cpuacct", "cpuset", "blkio", "devices", "freezer", "net_cls,net_prio",
                  "perf_event", "hugetlb", "rdma")


def _container_v1(root: pathlib.Path, group: str) -> pathlib.Path:
    """A container on a version-1 host: every controller's line names ``group``, each tree mounted showing it."""
    lines = [f"{number}:{name}:{group}" for number, name in enumerate(V1_CONTROLLERS, 2)]
    lines += [f"1:name=systemd:{group}", "0::/system.slice/containerd.service"]
    _write(root, "proc/self/cgroup", "\n".join(reversed(lines)) + "\n")
    mounts = ["600 599 0:61 / /proc rw,nosuid,nodev,noexec,relatime - proc proc rw",
              "602 600 0:63 / /sys/fs/cgroup rw,nosuid,nodev,noexec,relatime - tmpfs tmpfs rw,mode=755"]
    for number, name in enumerate(V1_CONTROLLERS, 40):
        mounts += [f"6{number} 602 0:{number} {group} /sys/fs/cgroup/{name} ro,nosuid,nodev,noexec,relatime "
                   f"master:{number} - cgroup cgroup rw,{name}"]
    _write(root, "proc/self/mountinfo", "\n".join(mounts) + "\n")
    return root / "sys/fs/cgroup"


def _notebook(root: pathlib.Path, shape: str, gib: int) -> None:
    """A notebook session of ``gib`` GB in one of the four shapes, every group above it unlimited."""
    limit = f"{gib * GIB}\n"
    if shape == "v1-container":
        trees = _container_v1(root, f"/docker/{ID}")
        _write(trees / "memory", "memory.limit_in_bytes", limit)
        _write(trees / "memory", "memory.stat", f"cache 4096\nrss 81920\nhierarchical_memory_limit {gib * GIB}\n")
        _write(trees / "cpu,cpuacct", "cpu.cfs_quota_us", "200000\n")
        _write(trees / "cpu,cpuacct", "cpu.cfs_period_us", "100000\n")
    elif shape == "v1-cluster-container":
        group = f"/kubepods/burstable/pod{ID[:8]}-{ID[8:12]}/{ID}"
        trees = _container_v1(root, group)
        _write(trees / "memory", "memory.limit_in_bytes", limit)
        _write(trees / "memory", "memory.stat", f"hierarchical_memory_limit {gib * GIB}\n")
    elif shape == "v2-container":
        mount = _v2(root, "/")
        _write(mount, "memory.max", limit)
        _write(mount, "memory.high", "max\n")
        _write(mount, "cpu.max", "200000 100000\n")
    elif shape == "v2-service":
        group = "/system.slice/notebook-someone.service"
        mount = _v2(root, group)
        _write(mount, "memory.max", "max\n")
        _write(mount / "system.slice", "memory.max", "max\n")
        _write(mount / group.lstrip("/"), "memory.max", limit)
        _write(mount / group.lstrip("/"), "memory.high", "max\n")
    else:
        raise AssertionError(shape)


NOTEBOOK_SHAPES = ("v1-container", "v1-cluster-container", "v2-container", "v2-service")


@pytest.fixture
def host(linux, monkeypatch):
    """The notebook service's computer: 1,024 GB and 128 processors, larger than any session it hands out."""
    monkeypatch.setattr(computer, "installed_memory", lambda: NOTEBOOK_HOST_GIB * GIB)
    monkeypatch.setattr(computer.os, "cpu_count", lambda: 128)
    return linux


@pytest.mark.parametrize("gib", NOTEBOOK_MENU_GIB)
@pytest.mark.parametrize("shape", NOTEBOOK_SHAPES)
def test_a_notebook_session_s_memory_is_the_figure_chosen_at_login(host, shape, gib):
    """A GENERATED SWEEP (4 shapes x the menu, 8 to 512 GB): the session's memory is read in every shape, and the
    doctor says it is the session's, beside the computer's own 1,024 GB."""
    _notebook(host, shape, gib)
    assert computer.memory_limit() == gib * GIB, shape
    assert computer.usable_memory() == gib * GIB
    line = cli._check_memory(cli._total_memory()).line
    assert f"This session or job may use {gib}.0 GB of memory, a limit the system it runs under sets" in line
    assert "the computer itself has 1.0 TB" in line
    if shape in ("v1-container", "v2-container"):
        assert "it may use 2 of the computer's 128 processors (synthtwin runs each step on one)" in line


@pytest.mark.parametrize("shape", NOTEBOOK_SHAPES)
def test_the_default_session_of_8_gb_weighs_the_runs_the_page_names(host, monkeypatch, shape):
    """The session left at the menu's 8 GB: 2,000,000 x 50 starts, 5,000,000 x 50 is refused before any work in the
    session's words and asks for a larger session -- the computer's 1,024 GB would hold both."""
    _notebook(host, shape, 8)
    cells = _ordinary(50)
    started, session = _weighed(monkeypatch, 2_000_000, 50, cells)
    assert started is True, shape
    started, session = _weighed(monkeypatch, 5_000_000, 50, cells)
    assert started is False and session.step == results.STEP_MEMORY, shape
    said = " ".join(session.refusal_words)
    assert "It does not fit: this run may use 8.0 GB of memory, a limit the system it runs under sets" in said
    assert "Please ask for a session or a job with at least" in said and "sold with" not in said
    _notebook(host, shape, 32)
    started, session = _weighed(monkeypatch, 5_000_000, 50, cells)
    assert started is True, "chosen at 32 GB, the same run starts"


def test_a_session_whose_limit_stands_above_what_it_sees_reads_the_computer(host):
    """A container whose own group is unlimited and whose limit sits on a group above its namespace: no file it can
    read says the limit, so the computer's figure stands and the doctor names no session limit. The page tells the
    person to choose the memory at login for this reason; it is the one shape no reading can see."""
    mount = _v2(host, "/")
    _write(mount, "memory.max", "max\n")
    assert computer.memory_limit() is None
    assert computer.usable_memory() == NOTEBOOK_HOST_GIB * GIB
    line = cli._check_memory(cli._total_memory()).line
    assert "This session or job may use" not in line and "This computer has" in line
