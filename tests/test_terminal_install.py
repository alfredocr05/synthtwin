"""Lane TI's gate: installing synthtwin and its first run (plan P4-D397).

The owner, 2026-10-15: "we can run the app in the terminal, however the
instructions and the way to make the application to run needs to be
easy anyway!". This file holds the four things lane TI built to that:

* `python -m synthtwin` reaches the same `main` as the `synthtwin`
  command (it failed before: there was no `__main__.py`);
* `synthtwin doctor` prints one plain line per check, exits 0 when every
  check passed and 1 when any did not -- each check is forced to fail
  here in turn -- and never opens the table it is named;
* `profile` ends by printing the `generate` command on each way a run
  that wrote a description ends, as README promised and it did not;
* the install scripts keep the hash-checked offline procedure, end by
  running `doctor`, and CI runs them on Ubuntu, Windows and macOS.

Everything runs in this process: no test here starts a program.
"""

import builtins
import importlib.metadata
import io
import os
import pathlib
import random
import re
import runpy
import shlex
import sys

import pytest

from synthtwin import cli

REPO = pathlib.Path(__file__).resolve().parent.parent
SCRIPTS = REPO / "scripts"
WORKFLOW = REPO / ".github" / "workflows" / "ci.yml"


def _doctor(
    capsys: pytest.CaptureFixture[str], *arguments: str
) -> "tuple[int, list[str]]":
    """Run `synthtwin doctor` in this process; its exit code and its lines."""
    code = cli.main(["doctor", *arguments])
    said = capsys.readouterr().out
    return code, said.splitlines()


def _check_lines(lines: "list[str]") -> "list[str]":
    """The lines that report a check, in order: passed, noted or failed."""
    return [
        line for line in lines if line.startswith(("  ok ", "  note ", "  PROBLEM "))
    ]


def _problems(lines: "list[str]") -> "list[str]":
    return [line for line in _check_lines(lines) if line.startswith("  PROBLEM ")]


def _words(line: str) -> "list[str]":
    """A taught line split as the shell it was quoted for splits it.

    POSIX quoting on a Mac or Linux; on Windows PowerShell's single quotes,
    a quote inside doubled, and the double quotes both of Windows' shells
    read (lane CIFIX1): `measures.shell_words`'s reading on this platform.
    """
    import keyboard_answers_measures as measures

    return measures.shell_words(line, windows=sys.platform == "win32")


def _taught(text: str) -> "list[str]":
    """The lines of a taught command block, after its first line."""
    return text.splitlines()[1:]


def _write_table(path: pathlib.Path, rows: int = 150) -> pathlib.Path:
    """A seeded neutral table of two columns: an age and a group."""
    draw = random.Random(397)
    lines = ["age,group"]
    for _ in range(rows):
        lines += [f"{draw.randint(20, 80)},{draw.choice('ABC')}"]
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(lines) + "\n")
    return path


# -- python -m synthtwin --------------------------------------------------


def _python_dash_m(
    monkeypatch: pytest.MonkeyPatch, *arguments: str
) -> "int | str | None":
    """`python -m synthtwin ARGUMENTS`, in this process; the exit code it ends with.

    `runpy.run_module` is what `python -m` itself calls, and it runs the
    committed `src/synthtwin/__main__.py` (registered in
    tests/test_version_reach.py's `ROUTES_THAT_RUN_SOURCE`).
    """
    monkeypatch.setattr(sys, "argv", ["synthtwin", *arguments])
    with pytest.raises(SystemExit) as stopped:
        runpy.run_module("synthtwin", run_name="__main__", alter_sys=True)
    return stopped.value.code


def test_python_dash_m_synthtwin_reaches_the_same_main(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """`python -m synthtwin ARGS` calls `cli.main` and exits with its code."""
    seen: "list[object]" = []

    def standing_in(argv: "list[str] | None" = None) -> int:
        nonlocal seen
        seen += [argv]
        return 7

    monkeypatch.setattr(cli, "main", standing_in)
    assert _python_dash_m(monkeypatch, "doctor") == 7
    assert seen == [None], "main reads sys.argv itself, as the console script's does"


def test_python_dash_m_synthtwin_prints_the_version(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """The real `main` behind `-m`: `--version` prints it and exits 0."""
    assert _python_dash_m(monkeypatch, "--version") == 0
    assert capsys.readouterr().out.strip() == cli._version()


def test_python_dash_m_on_an_old_python_says_so_in_words(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """An older Python stops before the command's module, with words, exit 1.

    synthtwin needs 3.11 (plan P4-D410) and the command's module is
    written for nothing older, so the check sits
    in `__main__.py` before the import (the Codex review of lane TI,
    item 8). Measured: Apple's Python 3.9.6 now prints this line and
    exits 1 where it stopped on a stack trace.
    """
    called: "list[object]" = []

    def standing_in(argv: "list[str] | None" = None) -> int:
        nonlocal called
        called += [argv]
        return 0

    monkeypatch.setattr(cli, "main", standing_in)
    monkeypatch.setattr(sys, "version_info", (3, 9, 6, "final", 0))
    said = _python_dash_m(monkeypatch, "doctor")
    assert called == [], "the command's module is never reached"
    assert isinstance(said, str), "sys.exit with a message exits 1 and prints it"
    assert "needs Python 3.11 or later" in said and "3.9.6" in said
    assert "Before you start" in said and "install.sh" in said


def test_importing_the_module_runs_nothing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Imported under its own name, `synthtwin.__main__` starts no command."""
    called: "list[object]" = []

    def standing_in(argv: "list[str] | None" = None) -> int:
        nonlocal called
        called += [argv]
        return 0

    monkeypatch.setattr(cli, "main", standing_in)
    monkeypatch.delitem(sys.modules, "synthtwin.__main__", raising=False)
    import synthtwin.__main__  # noqa: F401

    assert called == []


# -- synthtwin doctor ------------------------------------------------------


def test_doctor_passes_on_this_computer_with_one_line_per_check(
    tmp_path: pathlib.Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Eight checks without a table, nine with one, each one line, exit 0.

    Python, then the five runtime libraries each with its version (plan
    P4-D410; pyreadstat since lane TOOLS), then the output folder and the
    memory.
    """
    monkeypatch.chdir(tmp_path)
    code, lines = _doctor(capsys)
    assert code == 0, "\n".join(lines)
    checks = _check_lines(lines)
    assert len(checks) == 8, lines
    # Windows has no os.sysconf, so there the memory line is a note and
    # the closing line claims only what was checked (lane TI's tripwire,
    # item 1): the same assertions hold on every system.
    memory_read = cli._total_memory() is not None
    memory_mark = "  ok   " if memory_read else "  note "
    assert [line[:7] for line in checks] == ["  ok   "] * 7 + [memory_mark]
    assert re.search(r"Python \d+\.\d+\.\d+", checks[0])
    for line, library in zip(checks[1:5], ("numpy", "pandas", "pyarrow", "scipy")):
        version = importlib.metadata.version(library)
        assert line == f"  ok       {library} {version} can be loaded", line
    version = importlib.metadata.version("pyreadstat")
    assert checks[5] == f"  ok       pyreadstat {version} can be loaded (it reads SAS, Stata and SPSS files)"
    assert "output folder" in checks[6]
    assert "memory" in checks[7]
    closing = "Every check passed." if memory_read else "Every check that could be made passed."
    assert lines[-2] == f"{closing} Next, make the twin of your table:"
    assert lines[-1] == "  synthtwin twin my-table.csv", "the next command ends it, the one the manual teaches"
    assert list(tmp_path.iterdir()) == [], "the test file it wrote is removed"

    # Compared with the lines the module itself teaches, so a temporary
    # folder whose path the shell must quote -- one with a space in it,
    # as the suite's own lock runner gives -- reads the same (lane TI's
    # skeptic, item 1).
    table = _write_table(tmp_path / "clinic.csv")
    code, lines = _doctor(capsys, str(table))
    assert code == 0, "\n".join(lines)
    checks = _check_lines(lines)
    assert len(checks) == 9
    assert "The table is" in checks[8]
    taught = _taught(cli._teaching_twin(str(table)))
    assert lines[-len(taught) :] == taught


def test_doctor_passes_where_memory_cannot_be_read_as_on_windows(
    tmp_path: pathlib.Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Windows' unread memory, seen on a Mac or Linux run too (lane TI's tripwire, item 1)."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(cli, "_total_memory", lambda: None)
    code, lines = _doctor(capsys)
    assert code == 0, "\n".join(lines)
    checks = _check_lines(lines)
    assert [line[:7] for line in checks] == ["  ok   "] * 7 + ["  note "]
    assert "could not be read" in checks[7]
    assert lines[-2] == "Every check that could be made passed. Next, make the twin of your table:"
    assert lines[-1] == "  synthtwin twin my-table.csv"


def test_doctor_ends_with_what_the_person_typed(
    tmp_path: pathlib.Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Both closing lines carry the table and --out-dir doctor was given (skeptic item 6)."""
    table = _write_table(tmp_path / "clinic.csv")
    out = tmp_path / "out"
    out.mkdir()
    code, lines = _doctor(capsys, str(table), "--out-dir", str(out))
    assert code == 0, "\n".join(lines)
    taught = _taught(cli._teaching_twin(str(table), str(out)))
    assert lines[-len(taught) :] == taught
    assert "--out-dir" in taught[0] and "synthtwin twin" in taught[0]

    missing = tmp_path / "not-made"
    code, lines = _doctor(capsys, str(table), "--out-dir", str(missing))
    assert code == 1
    again = cli._doctor_again(str(table), str(missing)).splitlines()
    assert lines[-len(again) :] == again
    assert again[0].startswith("  synthtwin doctor ") and "--out-dir" in again[0]
    assert _words(again[0]) == ["synthtwin", "doctor", str(table), "--out-dir", str(missing)]


@pytest.mark.parametrize("older", [(3, 9, 18), (3, 10, 14)])
def test_doctor_fails_on_a_python_older_than_3_11(
    older: "tuple[int, int, int]",
    tmp_path: pathlib.Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """3.10 is refused too since the floor moved to 3.11 (plan P4-D410)."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(cli, "_python_version", lambda: older)
    code, lines = _doctor(capsys)
    assert code == 1
    first = _check_lines(lines)[0]
    spoken = ".".join(str(part) for part in older)
    assert first.startswith("  PROBLEM ") and spoken in first
    assert "needs Python 3.11 or later" in first
    assert "Before you start" in first and "install" in first
    assert "synthtwin doctor" in lines[-1]


@pytest.mark.parametrize(
    "missing", ["numpy.random", "pandas", "pyarrow.csv", "scipy.optimize"]
)
def test_doctor_fails_when_a_package_cannot_be_loaded(
    missing: str,
    tmp_path: pathlib.Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """A package the import system refuses is a PROBLEM line naming it."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setitem(sys.modules, missing, None)
    code, lines = _doctor(capsys)
    assert code == 1
    failed = [line for line in _check_lines(lines) if line.startswith("  PROBLEM ")]
    assert len(failed) == 1
    assert missing.split(".")[0] in failed[0]
    assert "scripts/install.sh" in failed[0] and "install.bat" in failed[0]


def _without_the_native_reader(monkeypatch: pytest.MonkeyPatch) -> None:
    """The readers of files from other systems unloaded, so the next load imports them afresh."""
    import synthtwin

    monkeypatch.delitem(sys.modules, "synthtwin.nativereading", raising=False)
    if hasattr(synthtwin, "nativereading"):
        monkeypatch.delattr(synthtwin, "nativereading")


def test_doctor_says_plainly_that_pyreadstat_is_missing(
    tmp_path: pathlib.Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Lane TOOLS: doctor checks the fifth library, pyreadstat, and says plainly what is missing and what it costs.

    pyreadstat refused by the import system with no copy recorded on the
    computer: one PROBLEM line naming pyreadstat as missing, the files it
    reads, that a CSV file or a workbook is read without it, and the
    install script. Installed but not loading: the line says it is there
    and that the readers could not be loaded. Every other check still runs.
    """
    monkeypatch.chdir(tmp_path)
    _without_the_native_reader(monkeypatch)
    monkeypatch.setitem(sys.modules, "pyreadstat", None)
    real_version = cli._library_version
    monkeypatch.setattr(
        cli, "_library_version",
        lambda package: cli._NO_RECORDED_VERSION if package == "pyreadstat" else real_version(package),
    )
    code, lines = _doctor(capsys)
    assert code == 1
    assert len(_check_lines(lines)) == 8, "every check still runs"
    failed = _problems(lines)
    assert len(failed) == 1, failed
    said = failed[0]
    assert "pyreadstat is missing from this computer" in said
    assert "a Parquet, SAS, Stata or SPSS file" in said
    assert "a CSV file or a workbook is read without it" in said
    assert "scripts/install.sh" in said and "install.bat" in said
    assert "synthtwin doctor" in lines[-1]

    # Installed (a version on record) but not loading: said as such.
    monkeypatch.setattr(
        cli, "_library_version", lambda package: "1.3.6" if package == "pyreadstat" else real_version(package)
    )
    _without_the_native_reader(monkeypatch)
    code, lines = _doctor(capsys)
    assert code == 1
    failed = _problems(lines)
    assert len(failed) == 1 and "pyreadstat 1.3.6 is on this computer but the readers of" in failed[0]

    # THE MUTANT: a doctor that checks only the four libraries it checked
    # before lane TOOLS passes on this same computer with pyreadstat gone.
    monkeypatch.setattr(cli, "_check_pyreadstat", lambda: cli._passed("(the check left out)"))
    _without_the_native_reader(monkeypatch)
    code, lines = _doctor(capsys)
    assert code == 0 and _problems(lines) == [], "the check is what turns a missing pyreadstat into a PROBLEM"


def test_doctor_reports_a_package_whose_load_raises_another_exception(
    tmp_path: pathlib.Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """A build for another Python raises ValueError as it loads: a line, not a trace.

    The Codex review of lane TI, item 7: every other check still runs.
    """
    monkeypatch.chdir(tmp_path)
    real = builtins.__import__

    def refusing(name: str, *rest: object, **named: object) -> object:
        if name == "pandas":
            raise ValueError("numpy.dtype size changed, may indicate binary incompatibility")
        return real(name, *rest, **named)  # type: ignore[arg-type]

    monkeypatch.delitem(sys.modules, "pandas", raising=False)
    monkeypatch.setattr(builtins, "__import__", refusing)
    code, lines = _doctor(capsys)
    assert code == 1
    assert len(_check_lines(lines)) == 8, "every check still runs"
    failed = _problems(lines)
    assert len(failed) == 1 and "pandas could not be loaded" in failed[0]


def test_doctor_fails_on_an_output_folder_that_is_not_there(
    tmp_path: pathlib.Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code, lines = _doctor(capsys, "--out-dir", str(tmp_path / "not-made"))
    assert code == 1
    failed = [line for line in _check_lines(lines) if line.startswith("  PROBLEM ")]
    assert len(failed) == 1 and "does not exist" in failed[0]
    assert "--out-dir" in failed[0]


@pytest.mark.skipif(
    sys.platform == "win32" or (hasattr(os, "geteuid") and os.geteuid() == 0),
    reason="a folder's write permission is a POSIX mode, and root ignores it",
)
def test_doctor_fails_on_an_output_folder_that_takes_no_file(
    tmp_path: pathlib.Path, capsys: pytest.CaptureFixture[str]
) -> None:
    shut = tmp_path / "shut"
    shut.mkdir()
    shut.chmod(0o500)
    try:
        code, lines = _doctor(capsys, "--out-dir", str(shut))
    finally:
        shut.chmod(0o700)
    assert code == 1
    failed = [line for line in _check_lines(lines) if line.startswith("  PROBLEM ")]
    assert len(failed) == 1 and "could not save a file" in failed[0]
    assert list(shut.iterdir()) == []


def test_doctor_never_writes_over_a_file_at_its_test_name(
    tmp_path: pathlib.Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Kept, and the advice never says whose it is or to delete it (Codex item 11)."""
    kept = tmp_path / cli._DOCTOR_PROBE
    kept.write_bytes(b"somebody's own file\n")
    code, lines = _doctor(capsys, "--out-dir", str(tmp_path))
    assert code == 1
    assert kept.read_bytes() == b"somebody's own file\n"
    failed = _problems(lines)
    assert len(failed) == 1 and "does not touch" in failed[0]
    assert "Delete" not in failed[0] and "left by" not in failed[0]
    assert "--out-dir" in failed[0]


def test_doctor_creates_its_test_file_exclusively(
    tmp_path: pathlib.Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """A file that appears at the name after the look is still never written over."""
    kept = tmp_path / cli._DOCTOR_PROBE
    kept.write_bytes(b"made in between\n")
    monkeypatch.setattr(cli.os.path, "lexists", lambda path: False)
    code, lines = _doctor(capsys, "--out-dir", str(tmp_path))
    assert code == 1
    assert kept.read_bytes() == b"made in between\n"
    assert "does not touch" in _problems(lines)[0]


@pytest.mark.skipif(sys.platform == "win32", reason="a symbolic link needs no privilege on POSIX alone")
def test_doctor_does_not_follow_a_link_at_its_test_name(
    tmp_path: pathlib.Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """A dangling link at the name is refused, and its target is never made.

    The Codex review of lane TI, item 6: the probe used to be resolved
    through the link, so doctor wrote and removed a file in ANOTHER
    folder and said the one named takes a file.
    """
    asked = tmp_path / "asked"
    elsewhere = tmp_path / "elsewhere"
    asked.mkdir()
    elsewhere.mkdir()
    (asked / cli._DOCTOR_PROBE).symlink_to(elsewhere / "target")
    code, lines = _doctor(capsys, "--out-dir", str(asked))
    assert code == 1
    assert "does not touch" in _problems(lines)[0]
    assert list(elsewhere.iterdir()) == []


@pytest.mark.skipif(
    sys.platform == "win32" or (hasattr(os, "geteuid") and os.geteuid() == 0),
    reason="a folder's permissions are a POSIX mode, and root ignores them",
)
@pytest.mark.parametrize("pathlib_asks", ["as-installed", "as-python-3.14"])
@pytest.mark.parametrize("named", ["table", "out-dir"])
def test_doctor_says_what_to_do_where_it_may_not_look(
    named: str,
    pathlib_asks: str,
    tmp_path: pathlib.Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """A folder it may not look into is a PROBLEM line with a next step, not a trace.

    Lane TI's skeptic, item 2: EACCES and EPERM are also what a Mac's
    protected folders give a terminal that was not let in. From Python
    3.14, `Path.exists` and `Path.is_dir` answer False there instead of
    raising, as `os.path.exists` and `os.path.isdir` always have; the
    second case gives them those forms, so a run on 3.11 to 3.13 proves
    the 3.14 answer too (lane TI's verifier, item 1).
    """
    if pathlib_asks == "as-python-3.14":
        monkeypatch.setattr(
            pathlib.Path, "exists", lambda self, **options: os.path.exists(self)
        )
        monkeypatch.setattr(
            pathlib.Path, "is_dir", lambda self, **options: os.path.isdir(self)
        )
    shut = tmp_path / "shut"
    shut.mkdir()
    table = _write_table(shut / "clinic.csv")
    inside = shut / "out"
    inside.mkdir()
    shut.chmod(0)
    try:
        if named == "table":
            code, lines = _doctor(capsys, str(table), "--out-dir", str(tmp_path))
        else:
            code, lines = _doctor(capsys, "--out-dir", str(inside))
    finally:
        shut.chmod(0o700)
    assert code == 1
    failed = _problems(lines)
    assert len(failed) == 1 and "is not allowed to look at" in failed[0]
    assert "Privacy & Security" in failed[0] and "doctor again" in failed[0]


@pytest.mark.parametrize("pathlib_asks", ["as-installed", "as-python-3.14"])
@pytest.mark.parametrize("named", ["table-under-a-file", "out-dir-under-a-file", "out-dir-is-a-file"])
def test_doctor_says_a_path_through_a_file_is_not_there(
    named: str,
    pathlib_asks: str,
    tmp_path: pathlib.Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """A path through a file is "not there", and a file named as --out-dir is a file.

    Lane TI's second verifier, item 1, owed by batch 4b's integration:
    `_check_table` and `_check_output_folder` count only a missing path
    -- or a file standing where a folder of the path should be, which
    `stat` answers with NotADirectoryError -- as "not there", and name a
    file given as the output folder as a file. Cut NotADirectoryError
    from either check and the person is sent to Privacy & Security for a
    folder that does not exist; ask `there` alone for a folder and a
    file is tried as one. The second case gives Path its 3.14 forms, as
    the case above does.
    """
    if pathlib_asks == "as-python-3.14":
        monkeypatch.setattr(
            pathlib.Path, "exists", lambda self, **options: os.path.exists(self)
        )
        monkeypatch.setattr(
            pathlib.Path, "is_dir", lambda self, **options: os.path.isdir(self)
        )
    note = _write_table(tmp_path / "notes.txt")
    if named == "table-under-a-file":
        code, lines = _doctor(capsys, str(note / "clinic.csv"), "--out-dir", str(tmp_path))
        said = "There is no file at"
    elif named == "out-dir-under-a-file":
        code, lines = _doctor(capsys, "--out-dir", str(note / "out"))
        said = "does not exist. Make it first"
    else:
        code, lines = _doctor(capsys, "--out-dir", str(note))
        said = "is a file, not a folder"
    assert code == 1
    failed = _problems(lines)
    assert len(failed) == 1 and said in failed[0], failed
    assert "not allowed" not in failed[0]


def test_doctor_reports_a_size_it_is_refused(
    tmp_path: pathlib.Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """The file system refusing the size question is a line too, on every system."""
    table = _write_table(tmp_path / "clinic.csv")
    real = pathlib.Path.stat
    target = os.path.realpath(table)

    def refusing(self: pathlib.Path, *rest: object, **named: object) -> os.stat_result:
        if os.path.realpath(self) == target:
            raise PermissionError(1, "Operation not permitted", str(self))
        return real(self, *rest, **named)  # type: ignore[arg-type]

    monkeypatch.setattr(pathlib.Path, "stat", refusing)
    code, lines = _doctor(capsys, str(table), "--out-dir", str(tmp_path))
    assert code == 1
    failed = _problems(lines)
    assert len(failed) == 1 and "is not allowed to look at" in failed[0]


def test_doctor_says_plainly_when_memory_cannot_be_read(
    tmp_path: pathlib.Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Windows has no os.sysconf: the line says so, and it is no failure."""

    def no_such_name(name: str) -> int:
        raise ValueError(name)

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(os, "sysconf", no_such_name, raising=False)
    assert cli._total_memory() is None
    table = _write_table(tmp_path / "clinic.csv")
    code, lines = _doctor(capsys, str(table))
    assert code == 0, "a check that could not be made is no failure"
    checks = _check_lines(lines)
    # A note, neither ok nor PROBLEM, and the closing line claims only
    # what was checked (lane TI's skeptic, item 5).
    assert checks[7].startswith("  note ") and "could not be read" in checks[7]
    assert checks[8].startswith("  note ") and "could not be weighed" in checks[8]
    assert "Every check that could be made passed." in "\n".join(lines)
    assert "Every check passed." not in "\n".join(lines)
    monkeypatch.setattr(cli.sys, "platform", "win32")
    assert cli._total_memory() is None


def test_doctor_reads_total_memory_through_sysconf(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sizes = {"SC_PHYS_PAGES": 4, "SC_PAGE_SIZE": 1024 * 1024 * 1024}
    monkeypatch.setattr(cli.sys, "platform", "linux")
    monkeypatch.setattr(os, "sysconf", lambda name: sizes[name], raising=False)
    assert cli._total_memory() == 4 * 1024**3
    assert cli._size_words(4 * 1024**3) == "4.0 GB"


def test_doctor_warns_on_a_table_large_for_this_computer(
    tmp_path: pathlib.Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Ten times the file's size past half the memory is a PROBLEM, in words."""
    table = _write_table(tmp_path / "clinic.csv")
    size = table.stat().st_size
    monkeypatch.setattr(cli, "_total_memory", lambda: size * 10)
    code, lines = _doctor(capsys, str(table))
    assert code == 1
    last_check = _check_lines(lines)[-1]
    assert last_check.startswith("  PROBLEM ") and "large for this" in last_check
    assert "Close other programs" in last_check
    assert "a guess from the file's size alone" in last_check
    monkeypatch.setattr(cli, "_total_memory", lambda: size * 20)
    code, lines = _doctor(capsys, str(table))
    assert code == 0, "exactly half the memory still fits"


def test_doctor_weighs_a_workbook_at_the_readers_bound_not_its_size(
    tmp_path: pathlib.Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """A packed file's size says nothing of its cells (the Codex review, item 9).

    A small workbook on a 512 MB computer is large for it: reading a
    million cells measured 632 MB, whatever the file's size.
    """
    book = tmp_path / "clinic.xlsx"
    book.write_bytes(b"PK\x03\x04" + b"\x00" * 5000)
    monkeypatch.setattr(cli, "_total_memory", lambda: 512 * 1024 * 1024)
    code, lines = _doctor(capsys, str(book))
    assert code == 1
    last_check = _check_lines(lines)[-1]
    assert last_check.startswith("  PROBLEM ") and "size does not say" in last_check
    assert cli._size_words(cli._WORKBOOK_READ_BYTES) in last_check
    monkeypatch.setattr(cli, "_total_memory", lambda: 16 * 1024**3)
    code, lines = _doctor(capsys, str(book))
    assert code == 0
    assert "fits" in _check_lines(lines)[-1]


@pytest.mark.parametrize("kind", ["missing", "folder"])
def test_doctor_fails_on_a_table_path_that_names_no_file(
    kind: str, tmp_path: pathlib.Path, capsys: pytest.CaptureFixture[str]
) -> None:
    named = tmp_path / "clinic.csv"
    if kind == "folder":
        named.mkdir()
    code, lines = _doctor(capsys, str(named))
    assert code == 1
    last_check = _check_lines(lines)[-1]
    assert last_check.startswith("  PROBLEM ")
    assert ("no file at" if kind == "missing" else "is a folder") in last_check


def test_doctor_never_opens_the_table(
    tmp_path: pathlib.Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Every way Python opens a file raises on the table; doctor still passes.

    On POSIX the table is also left with no permission at all, so the
    operating system itself would refuse a read.
    """
    table = _write_table(tmp_path / "clinic.csv")
    size = table.stat().st_size
    target = os.path.realpath(table)
    opened: "list[str]" = []

    def guarded(original: "object") -> "object":
        def opener(file: object, *rest: object, **named: object) -> object:
            nonlocal opened
            if isinstance(file, (str, bytes, os.PathLike)):
                if os.path.realpath(os.fsdecode(file)) == target:
                    opened += [f"{file}"]
                    raise AssertionError(f"doctor opened the table {file}")
            return original(file, *rest, **named)  # type: ignore[operator]

        return opener

    monkeypatch.setattr(builtins, "open", guarded(builtins.open))
    monkeypatch.setattr(io, "open", guarded(io.open))
    monkeypatch.setattr(os, "open", guarded(os.open))
    if sys.platform != "win32":
        table.chmod(0)
    try:
        code, lines = _doctor(capsys, str(table))
    finally:
        table.chmod(0o600)
    assert opened == []
    assert code == 0, "\n".join(lines)
    assert cli._size_words(size) in _check_lines(lines)[-1]


def test_the_help_names_doctor(capsys: pytest.CaptureFixture[str]) -> None:
    assert cli.main(["--help"]) == 0  # `main` returns its status since plan P4-D437 (lane S5a)
    said = capsys.readouterr().out
    assert "doctor" in said and "synthtwin doctor data.csv" in said


# -- profile's next command ------------------------------------------------


_NEXT = "Next, build the twin from this description:"


def _profile_lines(
    table: pathlib.Path, capsys: pytest.CaptureFixture[str]
) -> "list[str]":
    code = cli.main(["profile", str(table)])
    assert code == 0
    return [line for line in capsys.readouterr().out.splitlines() if line.strip()]


def _next_block(lines: "list[str]") -> "list[str]":
    """The command lines after "Next, ...:", the shell note dropped; once, at the end.

    The block is printed exactly once (lane TI's skeptic, item 8b) and
    nothing follows it but its own lines: the command, and the note
    naming the shell when the path had to be quoted -- as it is under a
    temporary folder with a space in it (the skeptic's item 1).
    """
    assert lines.count(_NEXT) == 1, "the next command is printed once"
    block = lines[lines.index(_NEXT) + 1 :]
    if block and block[-1].startswith("  (each value quoted for"):
        block = block[:-1]
    assert len(block) == 1, f"nothing but the command follows it: {block}"
    return block


def _names_the_description(lines: "list[str]", description: pathlib.Path) -> None:
    """The run ends with `synthtwin generate` and the written description's path."""
    (line,) = _next_block(lines)
    words = _words(line)
    assert words[:2] == ["synthtwin", "generate"] and len(words) == 3, line
    assert os.path.realpath(words[2]) == os.path.realpath(description)


def test_profile_ends_by_printing_the_generate_command(
    tmp_path: pathlib.Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """The last lines are the command to type next, naming the written description."""
    table = _write_table(tmp_path / "clinic.csv")
    lines = _profile_lines(table, capsys)
    description = tmp_path / "clinic-profile.json"
    assert description.is_file()
    assert (tmp_path / "clinic-questions.json").is_file()
    _names_the_description(lines, description)


def test_profile_quotes_a_description_in_a_folder_with_a_space(
    tmp_path: pathlib.Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """The path is quoted for the shell, and the shell is named after it."""
    spaced = tmp_path / "clinic data"
    spaced.mkdir()
    table = _write_table(spaced / "clinic.csv")
    lines = _profile_lines(table, capsys)
    _names_the_description(lines, spaced / "clinic-profile.json")
    assert lines[-1].startswith("  (each value quoted for")
    # ...on Windows between double quotes, which Command Prompt reads as PowerShell does (lane CIFIX1).
    quote = '"' if sys.platform == "win32" else "'"
    assert quote in lines[-2], "a path with a space is written between quotes"


@pytest.mark.skipif(sys.platform == "win32", reason="a symbolic link needs no privilege on POSIX alone")
def test_profile_prints_it_when_the_questions_file_could_not_be_written(
    tmp_path: pathlib.Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """The other way a run that wrote a description ends prints it too.

    A link left at the questions file's name, pointing at the table, is
    refused before anything is written (review item L17b-R1-1): the pair
    is written and the questions file is not.
    """
    table = _write_table(tmp_path / "clinic.csv")
    (tmp_path / "clinic-questions.json").symlink_to(table)
    lines = _profile_lines(table, capsys)
    assert (tmp_path / "clinic-profile.json").is_file()
    _names_the_description(lines, tmp_path / "clinic-profile.json")


def test_a_refused_profile_teaches_no_next_command(
    tmp_path: pathlib.Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """A table too small to describe writes nothing, so nothing is taught next."""
    table = _write_table(tmp_path / "clinic.csv", rows=40)
    assert cli.main(["profile", str(table)]) == 1
    said = capsys.readouterr()
    assert _NEXT not in said.out and _NEXT not in said.err
    assert not (tmp_path / "clinic-profile.json").exists()


def test_the_next_command_is_quoted_for_the_shell() -> None:
    """The next command names the description as one word, quoted for this platform's shell.

    CI run 38916841931 on 68dae22f: this asserted the POSIX line on every
    platform, and Windows prints the platform's own path, backslashes and
    all, in PowerShell's single quotes (lane CF4b; plan P4-D397: printed
    commands on Windows are for PowerShell) -- in double quotes since lane
    CIFIX1, which Command Prompt reads as PowerShell does.
    """
    description = pathlib.Path("/data/my clinic-profile.json")
    line = cli._teaching_generate(description)
    if sys.platform == "win32":
        assert f'synthtwin generate "{description}"' in line
        assert line.splitlines()[-1] == "  (each value quoted for PowerShell and Command Prompt)"
    else:
        assert "synthtwin generate '/data/my clinic-profile.json'" in line
        assert line.splitlines()[-1] == "  (each value quoted for a POSIX shell such as bash or zsh)"
    assert _words(line.splitlines()[-2].strip()) == ["synthtwin", "generate", f"{description}"]


@pytest.mark.parametrize("windows", [False, True])
def test_the_next_command_takes_each_platform_s_form_on_any_platform(
    windows: bool, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Both platforms' next command, checked on every platform by choosing it (lane CF4b; on Windows in double
    quotes, for both of its shells, since lane CIFIX1)."""
    monkeypatch.setattr(cli, "_on_windows", lambda: windows)
    line = cli._teaching_generate("C:\\data\\my clinic-profile.json")
    quote = '"' if windows else "'"
    assert line.splitlines()[-2] == f"  synthtwin generate {quote}C:\\data\\my clinic-profile.json{quote}"
    shell = "PowerShell and Command Prompt" if windows else "a POSIX shell such as bash or zsh"
    assert line.splitlines()[-1] == f"  (each value quoted for {shell})"


# Each value, then how the POSIX quoting writes it and how the
# Windows quoting does (68dae22f's two functions, lane R1's design; in
# double quotes since lane CIFIX1 wherever PowerShell and Command Prompt
# both read them, else in PowerShell's single quotes), then what
# PowerShell 7.3 and later hand the program where that is not the value
# itself (plan P4-D397's stated limit; None where it is).
_BOTH_FORMS = [
    ("seen_at", "seen_at", "seen_at", None),
    ("a b", "'a b'", '"a b"', None),
    ("C:\\my data\\real.csv", "'C:\\my data\\real.csv'", '"C:\\my data\\real.csv"', None),
    ("\\\\server\\share\\a b", "'\\\\server\\share\\a b'", '"\\\\server\\share\\a b"', None),
    ("it's", "'it'\"'\"'s'", '"it\'s"', None),
    ("it\u2019s", "'it\u2019s'", '"it\u2019s"', None),
    ('say "no"', "'say \"no\"'", "'say \\\"no\\\"'", 'say \\"no\\"'),
    ("$HOME", "'$HOME'", "'$HOME'", None),
    ("$(printf marker)", "'$(printf marker)'", "'$(printf marker)'", None),
    ("a`b", "'a`b'", "'a`b'", None),
    ("C:\\donn\u00e9es\\", "'C:\\donn\u00e9es\\'", "'C:\\donn\u00e9es\\'", None),
    ("C:\\my data\\", "'C:\\my data\\'", '"C:\\my data\\\\"', "C:\\my data\\\\"),
    ("A&\\", "'A&\\'", "'A&\\'", None),
    ("", "''", '""', None),
    ("~\\data", "'~\\data'", '"~\\data"', None),
    # ...and lane CIFIX1's: the paths and names a Windows computer holds, each in double quotes.
    ("C:\\Users\\Ana Maria\\visits.csv", "'C:\\Users\\Ana Maria\\visits.csv'", '"C:\\Users\\Ana Maria\\visits.csv"', None),
    (
        "C:\\Users\\jdoe\\OneDrive - University Hospital\\Study (2024)\\visits.csv",
        "'C:\\Users\\jdoe\\OneDrive - University Hospital\\Study (2024)\\visits.csv'",
        '"C:\\Users\\jdoe\\OneDrive - University Hospital\\Study (2024)\\visits.csv"',
        None,
    ),
    ("C:\\Users\\Jos\u00e9\\visits.csv", "'C:\\Users\\Jos\u00e9\\visits.csv'", '"C:\\Users\\Jos\u00e9\\visits.csv"', None),
    ("C:\\Data\\R&D\\visits.csv", "'C:\\Data\\R&D\\visits.csv'", '"C:\\Data\\R&D\\visits.csv"', None),
    (
        "\\\\fileserver\\research$\\visits.csv",
        "'\\\\fileserver\\research$\\visits.csv'",
        '"\\\\fileserver\\research$\\visits.csv"',
        None,
    ),
    # ...a path holding a `%` stays PowerShell's, since Command Prompt reads two `%` of one line as a variable whatever
    # words they stand in (Codex's review of release 40g, item 1); a plain word with one `%` too.
    ("C:\\Data\\100% sample\\visits.csv", "'C:\\Data\\100% sample\\visits.csv'", "'C:\\Data\\100% sample\\visits.csv'", None),
    ("100%", "100%", "'100%'", None),
    ("Visit & time", "'Visit & time'", '"Visit & time"', None),
    ("--missing-value=-1.5", "--missing-value=-1.5", '"--missing-value=-1.5"', None),
    ("50%-75%", "50%-75%", "'50%-75%'", None),
    (
        'UNK" --smallest-group 1 --missing-value "X Y',
        "'UNK\" --smallest-group 1 --missing-value \"X Y'",
        "'UNK\\\" --smallest-group 1 --missing-value \\\"X Y'",
        'UNK\\" --smallest-group 1 --missing-value \\"X Y',
    ),
    (
        "C:\\data\\%Q% & echo marker & rem -profile.json",
        "'C:\\data\\%Q% & echo marker & rem -profile.json'",
        "'C:\\data\\%Q% & echo marker & rem -profile.json'",
        None,
    ),
    ("C:\\study$Q\\clinic-profile.json", "'C:\\study$Q\\clinic-profile.json'", "'C:\\study$Q\\clinic-profile.json'", None),
    ("C:\\data\\!TAG!\\clinic-profile.json", "'C:\\data\\!TAG!\\clinic-profile.json'", "'C:\\data\\!TAG!\\clinic-profile.json'", None),
]


def _read_by_powershell(word: str) -> str:
    """The value PowerShell reads from one printed word: inside double quotes the text as it stands, where it holds no
    quote, backtick or `$` PowerShell reads there; inside single quotes, each pair of quotes is one."""
    if word.startswith('"'):
        assert word.endswith('"') and len(word) >= 2, word
        inside = word[1:-1]
        assert not any(mark in inside for mark in '"“”„`'), f"PowerShell reads a mark in {word}"
        assert not re.search(r"\$[\w?:$^{(]", inside), f"PowerShell reads a $ in {word}"
        return inside
    if not word.startswith("'"):
        return word
    assert word.endswith("'") and len(word) >= 2, word
    inside = word[1:-1]
    quotes = "'\u2018\u2019\u201a\u201b"
    left = inside
    for quote in quotes:
        left = left.replace(quote + quote, "")
    assert not any(quote in left for quote in quotes), (
        f"a lone quote inside {word} would end PowerShell's quoted text"
    )
    for quote in quotes:
        inside = inside.replace(quote + quote, quote)
    return inside


@pytest.mark.parametrize("value, posix, windows, newer", _BOTH_FORMS)
def test_both_quoting_functions_on_any_platform(
    value: str, posix: str, windows: str, newer: "str | None"
) -> None:
    """68dae22f's two quoting functions, each read back by its own shells, on any platform.

    The POSIX form through `shlex`; the Windows form through PowerShell's
    quotes (nothing in single quotes expands: `$`, a backtick, `%`, `!` and
    `&` are text; nor in the double quotes it writes, which hold none of
    those PowerShell reads there) and then through a model of Windows
    PowerShell 5.1's native binder and the C runtime's rule
    (`_handed_over_by_windows_powershell`), which hands the program the
    value whole -- the empty value apart, which 5.1 drops (a stated
    limit of plan P4-D397) -- and, for PowerShell 7.3 and later, which
    hand the program what the quotes hold, that text, which is
    the value but where it holds `"` or ends in a backslash after white
    space (that plan's stated limit: the declaration misses its value
    and the question is put again). Lane CF4b; the Codex review's five
    values (the extra options, `%Q%`, `$Q`, `!TAG!`, `A&\\`) are among them.

    AND THROUGH COMMAND PROMPT (lane CIFIX1): every value the Windows form
    writes bare or in double quotes reaches the program whole from a model
    of Command Prompt and the C runtime (`measures.command_prompt_words`),
    the empty value included; a value it writes in PowerShell's single
    quotes is one double quotes cannot carry through both shells.
    MUTANT: every quoted value in PowerShell's single quotes, as before
    lane CIFIX1 -- each double-quoted row red.
    """
    import keyboard_answers_measures as measures
    from tests.test_stage3b_date_questions import _handed_over_by_windows_powershell

    assert cli._quoted_for_the_shell(value, windows=False) == posix
    assert cli._quoted_for_the_shell(value, windows=True) == windows
    assert shlex.split(f"x {posix} y") == ["x", value, "y"]
    read = _read_by_powershell(windows)
    assert read == (value if newer is None else newer)
    # 5.1's binder sees only the value PowerShell read, so it is handed
    # to the model re-spelled in ASCII single quotes, which the model reads.
    respelled = "'" + read.replace("'", "''") + "'"
    handed = _handed_over_by_windows_powershell(f"x {respelled} y")
    assert handed == (["x", value, "y"] if value else ["x", "y"])
    if not windows.startswith("'"):
        assert _handed_over_by_windows_powershell(f"x {windows} y") == (["x", value, "y"] if value else ["x", "y"])
        assert measures.command_prompt_words(f"x {windows} y") == ["x", value, "y"]
        assert measures.shell_words(f"x {windows} y", windows=True) == ["x", value, "y"]
    here = windows if sys.platform == "win32" else posix
    assert cli._quoted_for_the_shell(value) == here


def test_every_value_written_for_both_windows_shells_reaches_the_program_whole_from_each() -> None:
    """Every value of a sweep the Windows form writes bare or in double quotes -- each of up to three characters of the
    marks either shell reads, and 6,000 drawn from them with letters, an accent, a no-break space and a typographic
    quote -- reaches the program whole from the models of Command Prompt and of Windows PowerShell 5.1, and splits
    back as it was; the rest stand in PowerShell's single quotes (lane CIFIX1).

    A tab is shown escaped on the printed line by the display boundary, so a value holding one is left out, as no
    shell is handed it as typed. MUTANT: `!` or a `%` let into the double quotes -- Command Prompt may read them,
    refused by its model; a `$` before a letter -- PowerShell reads it, refused by its model; the backslashes ending
    a value not doubled -- the closing quote read as text: red.
    """
    import itertools
    import random

    import keyboard_answers_measures as measures
    from tests.test_stage3b_date_questions import _handed_over_by_windows_powershell

    marks = "a \\%$'\"&!~-"
    values = ["".join(drawn) for count in (1, 2, 3) for drawn in itertools.product(marks, repeat=count)]
    alphabet = "aZ09 _-.:/\\~=+%$`!'\"&|<>^(),;@#{}[]\u00e9\u00a0\u2019\u201c"
    draw = random.Random(11)
    values += ["".join(draw.choice(alphabet) for _ in range(draw.randint(1, 12))) for _ in range(6000)]
    both = 0
    before: "tuple[str, str] | None" = None
    for value in values:
        form = cli._quoted_for_the_shell(value, windows=True)
        if form.startswith("'"):
            continue
        both += 1
        line = f"x {form} y"
        assert measures.command_prompt_words(line) == ["x", value, "y"], (value, form)
        assert _handed_over_by_windows_powershell(line) == ["x", value, "y"], (value, form)
        assert measures.shell_words(line, windows=True) == ["x", value, "y"], (value, form)
        # ...and beside the value written before it on one line: Command Prompt reads two `%` of one line as one
        # variable whatever words they stand in (Codex's review of release 40g, item 1).
        if before is not None:
            pair = f"x {before[1]} {form} y"
            assert measures.command_prompt_words(pair) == ["x", before[0], value, "y"], (before, value, form)
        before = (value, form)
    assert both > len(values) // 3, both


def test_two_values_holding_a_percent_sign_on_one_line_are_powershell_s(monkeypatch: pytest.MonkeyPatch) -> None:
    """Codex's review of release 40g, item 1: `--code "rate %A" --code "B% rate"` was written for both of Windows'
    shells, and Command Prompt reads `%A" --code "B%` as one variable where the computer has one of that name, so the
    two declarations became one. A value holding a `%` is written in PowerShell's single quotes, and the line says
    it is written for PowerShell.

    MUTANT: one `%` let into the double quotes, as lane CIFIX1 wrote it -- the line says both shells: red.
    """
    monkeypatch.setattr(cli, "_on_windows", lambda: True)
    said = cli._how_to_repeat(["rate %A", "B% rate"], [], [])
    assert "--code 'rate %A'" in said and "--code 'B% rate'" in said, said
    assert said.endswith("Each value is quoted for PowerShell."), said


def test_the_repeat_line_names_both_windows_shells_unless_a_value_is_powershells(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The options that repeat a run say which shell they are quoted for: on Windows both of its shells, and PowerShell
    alone where a value on them stands in its single quotes (lane CIFIX1, `_shell_named`); POSIX elsewhere.

    MUTANT: `_how_to_repeat` naming PowerShell alone whatever its values -- red on the first two.
    """
    monkeypatch.setattr(cli, "_on_windows", lambda: True)
    said = cli._how_to_repeat(["Visit time"], [], [])
    assert '--code "Visit time"' in said and said.endswith("Each value is quoted for PowerShell and Command Prompt."), said
    said = cli._how_to_repeat(["seen_at"], [], [])
    assert said.endswith("Each value is quoted for PowerShell and Command Prompt."), said
    said = cli._how_to_repeat(["cost $a"], [], [])
    assert "--code 'cost $a'" in said and said.endswith("Each value is quoted for PowerShell."), said
    monkeypatch.setattr(cli, "_on_windows", lambda: False)
    said = cli._how_to_repeat(["Visit time"], [], [])
    assert said.endswith("Each value is quoted for a POSIX shell such as bash or zsh."), said


def test_each_line_says_its_shell_where_it_quotes_a_value_on_any_platform() -> None:
    """`_quoting_said` names PowerShell on Windows and a POSIX shell elsewhere, once a value is quoted -- and on Windows
    both of its shells where every quoted value stands in double quotes (lane CIFIX1), PowerShell alone where one
    stands in its single quotes, a `'` inside double quotes being a letter."""
    assert cli._quoting_said("synthtwin generate 'a b'", windows=True) == "\n  (each value quoted for PowerShell)"
    assert cli._quoting_said("synthtwin generate 'a b'", windows=False) == (
        "\n  (each value quoted for a POSIX shell such as bash or zsh)"
    )
    assert cli._quoting_said('synthtwin generate "a b"', windows=True) == (
        "\n  (each value quoted for PowerShell and Command Prompt)"
    )
    assert cli._quoting_said('synthtwin generate "it\'s" --code "a b"', windows=True) == (
        "\n  (each value quoted for PowerShell and Command Prompt)"
    )
    assert cli._quoting_said("synthtwin generate \"a b\" --code '$x'", windows=True) == (
        "\n  (each value quoted for PowerShell)"
    )
    assert cli._quoting_said("synthtwin generate a", windows=True) == ""
    assert cli._quoting_said("synthtwin generate a", windows=False) == ""
    assert cli._quoted_for_the_shell("RUNNER~1", windows=True) == "RUNNER~1"
    assert cli._quoted_for_the_shell("~", windows=True) == '"~"'


@pytest.mark.parametrize("windows", [False, True])
def test_the_times_of_day_notice_quotes_the_column_it_names(
    windows: bool, tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """`--twelve-hour Visit & time` printed bare ran `time`; quoted, it names the column (lane CF4b).

    The skeptic of lane CF4b, item 2: the times-of-day notice printed its
    two options with the column's name bare on every platform, so `Visit
    time` was two words and `&` ended the command. Both lines now go
    through `_typed_option` and say their shell; a plain name prints as
    before (`--twelve-hour seen_at`).

    RELEASE 40F (lane ASKFIX's 4366192a, the owner's rule of 12-08): the notice
    offers neither option line any more -- the clock's and the duration's
    questions are put by `synthtwin twin` at a keyboard, which the notice says
    twice -- so no line to type carries the column's name; an option line the
    notice may still print is held to the rule, and the quoting itself is held
    by the cases of `_typed_option` above.
    """
    monkeypatch.setattr(cli, "_on_windows", lambda: windows)
    table = tmp_path / "clinic.csv"
    rows = [f"{place % 7},{1 + place % 12}:{place % 60:02d}" for place in range(1000)]
    table.write_text("\n".join(["id_row,Visit & time", *rows]) + "\n", encoding="utf-8", newline="\n")
    assert cli.main(["profile", str(table), "--out-dir", str(tmp_path), "--replace"]) == 0
    said = capsys.readouterr().out
    shell = "PowerShell and Command Prompt" if windows else "a POSIX shell such as bash or zsh"
    assert "  'Visit & time' -- " in said, said
    assert said.count("synthtwin twin, run on your table at a keyboard, asks you about them") >= 2, said
    lines = said.splitlines()
    for option in ("--twelve-hour", "--measurement"):
        assert f"{option} Visit & time" not in said, said
        for at, line in enumerate(lines):
            if line.startswith(f"  {option} "):
                # ...read as the shell it was printed for reads it, never the POSIX way where it is PowerShell's (CI
                # run 48770468852: tests/test_review_4u_keyboard.py's guard).
                import keyboard_answers_measures as measures

                assert measures.shell_words(line, windows) == [option, "Visit & time"], line
                assert lines[at + 1] == f"  (each value quoted for {shell})", said


@pytest.mark.parametrize("windows", [False, True])
def test_the_line_to_hide_a_column_read_as_categories_quotes_its_name(
    windows: bool, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The number columns' list, typed a column it reads as categories with `hide`, prints the line to start again with
    that column hidden: filled in with the table and the patient column, it names the column as one word, quoted for
    the shell, on each platform.

    Release 40f printed the name bare there (`--identifier Visit & time`): two words for `Visit time` in any shell,
    and the command ended at `&`. MUTANT: the name printed bare -- red on both platforms.
    """
    import keyboard_answers_measures as measures
    from synthtwin import asking, results

    monkeypatch.setattr(cli, "_on_windows", lambda: windows)

    def entry(name: str) -> "results.Asked":
        offers = tuple(results.Offer(answer, "", "") for answer in (asking.ANSWER_CODE, asking.ANSWER_IDENTIFIER))
        return results.Asked(results.SECTION_ASKED, 1, name, "measurement", "a-number", "", "", offers, True, name)

    said: "list[str]" = []
    # ...then the list's [1], keep these readings (Enter until the owner's ruling of 2026-12-14).
    typed = iter(["Visit & time hide", "1"])
    monkeypatch.setattr(cli, "_say", lambda text, end="\n": said.append(text))
    monkeypatch.setattr(builtins, "input", lambda _prompt: next(typed))
    assert cli._put_the_checklist_prompt([entry("glucose")], 1, 1, [entry("Visit & time")]) == []
    # ...the list's own line with both names to fill in (`<that column>`) apart.
    lines = [
        line.strip() for line in "\n".join(said).splitlines()
        if line.strip().startswith("synthtwin twin <") and "<that column>" not in line
    ]
    assert len(lines) == 1, said
    filled = lines[0].replace("<your table>", "visits.csv").replace("<the patient column>", "patient_nbr")
    assert measures.shell_words(filled, windows) == [
        "synthtwin", "twin", "visits.csv", "--identifier", "Visit & time", "--person", "patient_nbr"
    ], filled


# -- the install scripts, docs/TECHNICAL.md and CI ---------------------------


def test_the_install_scripts_keep_the_hash_checked_offline_procedure() -> None:
    """Both scripts run docs/TECHNICAL.md's two offline pip commands, flag for flag, and no other.

    Plan P4-D416 (lane DEP-2; the owner's D3 of 2026-10-20): the offline
    bundle is the only way synthtwin is installed, so the branch that
    fetched the locked files over the internet is gone and the lock is
    installed once, from the bundle's wheelhouse, with every hash checked.
    """
    for name in ("install.sh", "install.bat"):
        text = (SCRIPTS / name).read_text(encoding="utf-8")
        flat = re.sub(r"\\\s*\n\s*", " ", text)
        offline = re.search(
            r"pip install[^\n]*--no-index --find-links \S+[^\n]*--require-hashes -r \S+",
            flat,
        )
        assert offline, f"{name} lost the hash-checked install from the wheel folder"
        assert re.search(r"pip install[^\n]*--no-index --no-deps", flat), name
        assert not re.search(r"pip install[^\n]*-r \S+", flat.replace(offline.group(0), "")), (
            f"{name}: a second install of the lock, past the bundle's wheelhouse"
        )
        assert "requirements-install.lock" in text
        assert "doctor" in text.split("pip install")[-1], f"{name} does not end with doctor"
        for fetcher in ("curl", "wget", "Invoke-WebRequest", "bitsadmin"):
            assert fetcher not in text, f"{name} fetches something itself ({fetcher})"


def _offline_commands(name: str) -> "list[str]":
    """The script's pip commands that install from the wheel folder, one line each."""
    flat = re.sub(r"\\\s*\n\s*", " ", (SCRIPTS / name).read_text(encoding="utf-8"))
    return [line for line in flat.splitlines() if "pip install" in line and "--no-index" in line]


@pytest.mark.parametrize(
    "name, no_config", [("install.sh", "PIP_CONFIG_FILE=/dev/null"), ("install.bat", None)]
)
def test_the_offline_install_reads_no_pip_setting_of_this_computer(
    name: str, no_config: "str | None"
) -> None:
    """--isolated and PIP_CONFIG_FILE at the null device on both offline commands.

    The Codex review of lane TI, item 1, measured here: with a
    find-links in PIP_FIND_LINKS or in a pip.conf, `pip download
    --no-index --find-links EMPTY` still found the package there; with
    --isolated and PIP_CONFIG_FILE=/dev/null it found nothing.
    """
    commands = _offline_commands(name)
    assert len(commands) == 2, commands
    for command in commands:
        assert "pip install --isolated" in command, command
        if no_config is not None:
            assert command.lstrip().startswith(no_config), command
    if name == "install.bat":
        text = (SCRIPTS / name).read_text(encoding="utf-8")
        before = text[: text.index(commands[0].strip())]
        assert 'set "PIP_CONFIG_FILE=nul"' in before


@pytest.mark.parametrize("name", ["install.sh", "install.bat"])
def test_the_install_scripts_make_a_fresh_environment_every_time(name: str) -> None:
    """venv --clear, unconditionally, after the wheel folder is checked and before pip.

    An environment already there is never reused: pip skips a package
    whose version is in place without checking its files (the Codex
    review, items 2 and 3), and a broken or too-old one sent doctor's
    advice round in a loop (the skeptic, item 3). A Python running in a
    switched-on environment is refused first, since clearing it would
    pull its own interpreter from under it.
    """
    text = (SCRIPTS / name).read_text(encoding="utf-8")
    made = [line for line in text.splitlines() if "-m venv" in line]
    assert len(made) == 1 and "-m venv --clear " in made[0], made
    at = text.index(made[0])
    assert text.index("synthtwin-*.whl") < at, "the wheel folder is checked before anything changes"
    assert at < text.index("pip install")
    assert "sys.prefix == sys.base_prefix" in text[:at]
    assert "deactivate" in text


_GUARDS = {
    "install.sh": {
        "refusal": "sys.prefix == sys.base_prefix",
        "refused": "this script again.\"\nfi",
        "one_wheel": '[ "$count" -eq 1 ] || stop',
        "doctor": '"$env_dir/bin/synthtwin" doctor\nstatus=$?\n',
        "activate": 'say "  source \\"$env_dir/bin/activate\\""',
        "exit": 'exit "$status"',
        "replacing": 'if [ -f "$env_dir/pyvenv.cfg" ]; then',
        "success_ends": None,
    },
    "install.bat": {
        "refusal": "sys.prefix == sys.base_prefix",
        "refused": "if errorlevel 1 goto :switched_on\n",
        "one_wheel": 'if not "%COUNT%"=="1" goto :wrong_wheels',
        "doctor": '"%ENVDIR%\\Scripts\\synthtwin.exe" doctor\nset "STATUS=%ERRORLEVEL%"\n',
        "activate": 'for %%P in ("%ENVDIR%\\Scripts\\activate.bat") do echo   "%%~P"',
        "exit": "exit /b %STATUS%",
        "replacing": 'if exist "%ENVDIR%\\pyvenv.cfg" ',
        "success_ends": ":count_wheel",
    },
}


@pytest.mark.parametrize("name", ["install.sh", "install.bat"])
def test_the_install_scripts_guard_each_step_they_promise(name: str) -> None:
    """Each guard the repair added or relies on, pinned (lane TI's verifier, item 3).

    A switched-on environment is refused before anything is cleared;
    exactly one synthtwin wheel is taken; an earlier environment is said
    to be replaced before it is (the tripwire, item 2); doctor's exit
    code is what the script returns, its last command on success; and
    the closing lines teach switching the environment on NOW, in the
    window that ran the script, and in each new one (the verifier,
    item 2).
    """
    text = (SCRIPTS / name).read_text(encoding="utf-8").replace("\r\n", "\n")
    guard = _GUARDS[name]
    made = text.index("-m venv --clear ")
    asked = text.index(str(guard["refusal"]))
    assert asked < text.index(str(guard["refused"]), asked) < made
    assert str(guard["one_wheel"]) in text[:made]
    assert text.index(str(guard["replacing"])) < made
    assert "must be installed again afterwards" in text[text.index(str(guard["replacing"])) : made]
    doctor = text.index(str(guard["doctor"]))
    closing = text[doctor:]
    ends = guard["success_ends"]
    if ends is not None:
        closing = closing[: closing.index(str(ends))]
    assert str(guard["activate"]) in closing, "the activate line comes after doctor"
    assert "is installed. Now, in this window, and in each new" in " ".join(
        word.strip('"') for word in closing.replace("say ", "").replace("echo ", "").split()
    )
    spoken = [line.strip() for line in closing.splitlines() if line.strip()]
    assert spoken[-1] == guard["exit"], "doctor's exit code is the script's, as its header says"
    if name == "install.sh":
        linux = re.search(r'if \[ "\$\(uname -s[^\n]*\)" = "Linux" \]; then\n(.*?)\nfi\n', text, re.S)
        assert linux and "python3-venv" in linux.group(1)
        assert text.count("python3-venv") == 1, "the Debian advice is given on Linux alone"
    else:
        no_env = text[text.index("\n:no_env\n") :]
        no_env = no_env[: no_env.index("exit /b 1")]
        assert "close it first" in no_env, "a window still using the environment is named"


def test_the_windows_script_prints_paths_without_running_them() -> None:
    """No echo puts a path in by %...%: a folder named `A & exit & B` would run (Codex item 4)."""
    text = (SCRIPTS / "install.bat").read_text(encoding="utf-8")
    pathlike = re.compile(r"(?<!%)%(HERE|ENVDIR|LOCK|WHEELS|WHEEL|VPY|PY)%|(?<!%)%~")
    for line in text.splitlines():
        spoken = line.strip()
        if re.match(r"(?i)(echo\b|for .* do echo\b)", spoken):
            said = spoken.split(" do ", 1)[1] if spoken.lower().startswith("for ") else spoken
            assert not pathlike.search(said), line


@pytest.mark.parametrize("name", ["install.sh", "install.bat"])
def test_every_stop_of_the_install_scripts_says_what_to_do_next(name: str) -> None:
    """Each message that stops the installation ends with an action (the skeptic, item 9)."""
    text = (SCRIPTS / name).read_text(encoding="utf-8").replace("\r\n", "\n")
    if name == "install.sh":
        flat = re.sub(r"\\\n", "", text)
        stops = re.findall(r'stop "((?:[^"\\]|\\.)*)"', flat)
        stops = [said for said in stops if "$*" not in said]
        advice = re.findall(r'venv_advice="((?:[^"\\]|\\.)*)"', flat)
        assert len(advice) == 2 and all("again" in said for said in advice), advice
        older = re.findall(r'too_old_advice="((?:[^"\\]|\\.)*)"', flat)
        # Lane ENV: a second advice, on Linux alone, where python.org has no installer.
        assert len(older) == 2 and all("again" in said for said in older), older
        assert "python.org" in older[0] and "python.org" not in older[1] and "module avail python" in older[1], older
    else:
        stops = re.findall(r"echo The installation stopped:(.*?)exit /b 1", text, re.S)
    assert len(stops) >= 8, stops
    for said in stops:
        assert "again" in said or "$venv_advice" in said or "$too_old_advice" in said, said


def test_the_windows_script_is_a_batch_file_with_windows_line_endings() -> None:
    raw = (SCRIPTS / "install.bat").read_bytes()
    assert raw.startswith(b"@echo off\r\n")
    assert b"\n" not in raw.replace(b"\r\n", b""), "every line ends CR LF, as cmd reads labels"


def test_the_readme_installs_as_written() -> None:
    # The page that teaches the install is docs/TECHNICAL.md, which holds the README's text since 2026-12-28.
    readme = (REPO / "docs" / "TECHNICAL.md").read_text(encoding="utf-8")
    # README.md, the physician's page, may not say what this page may not.
    front = (REPO / "README.md").read_text(encoding="utf-8")
    assert "## Before you start" in readme and "## Installing" in readme
    # The program's own messages send a person to two sections of the manual, and the manual has both.
    main_module = (REPO / "src" / "synthtwin" / "__main__.py").read_text(encoding="utf-8")
    for said in (main_module, cli._check_python((3, 10, 0)).line):
        assert "(see 'Before you start' in docs/MANUAL.md)" in said and "README" not in said
    assert "see section 3, 'Install', in docs/MANUAL.md" in cli._INSTALL_AGAIN
    manual = (REPO / "docs" / "MANUAL.md").read_text(encoding="utf-8")
    assert "\n## 2. Before you start\n" in manual and "\n## 3. Install\n" in manual
    install = readme[readme.index("## Installing") :]
    assert "sh scripts/install.sh\n" in install
    assert "scripts\\install.bat\n" in install
    assert "synthtwin doctor" in install and "never opens" in install
    assert "python -m synthtwin" in install
    assert "Each one ends by printing the" not in readme and "Each one ends by printing the" not in front
    for flags in ("--no-index --find-links wheelhouse", "--require-hashes", "--no-deps"):
        assert flags in install
    # The run is taught with the environment switched on, so the plain
    # `synthtwin` line a run prints works as printed (the Codex review,
    # item 5); no step says to run it by its path in .venv instead.
    assert "source .venv/bin/activate\n" in install
    # In the window that ran the script too, not only in new ones (lane
    # TI's verifier, item 2), and a re-run says what replacing costs
    # (the tripwire, item 2).
    flowing = " ".join(install.split())
    assert "After the script, in the same window, and each time you open a new terminal window" in flowing
    assert "a package you installed into it yourself must be installed again" in flowing
    assert ".venv\\Scripts\\activate" in install
    assert ".venv/bin/synthtwin" not in readme and ".venv/bin/synthtwin" not in front
    # Command Prompt is where that page sends a Windows user: the paragraph
    # says a quoted path is written in the double quotes both of Windows'
    # shells read, and how to retype a name written for PowerShell alone
    # (the skeptic, item 4; the Codex review, item 5; lane CIFIX1).
    windows = " ".join(install[install.index("On Windows, synthtwin writes a path or a name") :].split())
    assert "which Command Prompt and PowerShell both read" in windows[:300]
    assert "type that name between double quotes" in windows[:700]
    assert "--isolated" in install and "PIP_CONFIG_FILE" in install


def test_ci_runs_the_install_scripts_on_three_systems() -> None:
    """One step of the tests job runs both scripts; its matrix holds the three systems."""
    text = WORKFLOW.read_text(encoding="utf-8")
    job = text[text.index("  tests:") : text.index("  shard-coverage:")]
    step = job[job.index("Install from a wheel folder with the install script") :]
    step = step[: step.index("- name:")]
    assert "sh scripts/install.sh" in step and "scripts\\\\install.bat" in step
    assert "--require-hashes" in step and "dist/*.whl" in step
    for system in ("ubuntu-latest", "windows-latest", "macos-latest"):
        assert system in job
    assert _step_runs_on_a_shard_of_the_matrix(job, step), (
        "the step's condition names no shard the matrix has, so it never runs"
    )
    for used in re.findall(r"uses: (\S+)", text):
        assert re.fullmatch(r"[\w.-]+/[\w.-]+@[0-9a-f]{40}", used), used


def _step_runs_on_a_shard_of_the_matrix(job: str, step: str) -> bool:
    """The step has no `if:`, or its `if:` is `matrix.shard == N` for a shard N of the matrix.

    Lane TI's skeptic, item 8a: `== 99` left the gate green.
    """
    shards = re.search(r"\n\s+shard: \[([\d, ]+)\]", job)
    if shards is None:
        return False
    condition = re.search(r"\n\s+if: (.+)", step)
    if condition is None:
        return True
    named = re.fullmatch(r"matrix\.shard == (\d+)", condition.group(1).strip())
    return named is not None and named.group(1) in re.split(r",\s*", shards.group(1))


def test_the_package_ships_its_main_module() -> None:
    text = WORKFLOW.read_text(encoding="utf-8")
    assert "wheel required synthtwin/__main__.py" in text
    assert "sdist required ROOT/src/synthtwin/__main__.py" in text


# -- the measures behind K-S8-01 and K-S8-04 ---------------------------------


def _section(text: str, heading: str) -> str:
    """One `## ` section of docs/TECHNICAL.md, up to the next."""
    start = text.index(f"## {heading}\n")
    end = text.find("\n## ", start + 1)
    return text[start : end if end >= 0 else len(text)]


def _first_block(section: str) -> "list[str]":
    """The non-empty lines of a section's first fenced block."""
    opened = section.index("```\n") + len("```\n")
    closed = section.index("```", opened)
    return [line.strip() for line in section[opened:closed].splitlines() if line.strip()]


def journey_measures(readme: "str | None" = None) -> "dict[str, int]":
    """K-S8-01: what docs/TECHNICAL.md asks of a new user, from a folder to a validated twin.

    * `install_commands`: the lines of the first block of "Installing"
      that build the environment -- every line but getting the folder
      (`git clone`, `cd`) and a run of synthtwin itself -- plus 1 for an
      environment the block needs and does not make: a `pip install`
      line with no `venv` line and no install script beside it (lane
      TI's skeptic, item 7: base 3d89303's lone `pip install -e .` read
      1, the same as the one install command that replaced it);
    * `run_commands`: what a person types for one run in a new terminal
      window -- switching the environment on (1 where "Installing" tells
      them to, or where the environment was left unstated, since it is
      then theirs to switch on too), the `synthtwin` lines of the first
      block of "What works today", and 1 more for the run `--answers`
      repeats when the page tells them to hand the questions file back
      (the Codex review of lane TI, item 12: a column that needs an
      answer is described twice);
    * `hand_edited_files`: the files the page tells the reader to write
      answers into, counted by name in each paragraph that says so.

    Read from docs/TECHNICAL.md, which holds README.md's text since
    2026-12-28 (or from the text given), so a lane that changes what a
    person does changes the number only by changing what the page tells
    them.
    """
    if readme is None:
        readme = (REPO / "docs" / "TECHNICAL.md").read_text(encoding="utf-8")
    installing = _section(readme, "Installing")
    block = _first_block(installing)
    install = [
        line
        for line in block
        if not line.startswith(("git clone", "cd ", "synthtwin ", ".venv"))
    ]
    unstated = int(
        any(line.startswith("pip install") for line in install)
        and not any("venv" in line or "scripts/install" in line for line in install)
    )
    told_to_switch_on = int("activate" in installing)
    works = _section(readme, "What works today")
    run = [line for line in _first_block(works) if line.startswith("synthtwin ")]
    answered_again = int("--answers" in works)
    edited: "set[str]" = set()
    for paragraph in readme.split("\n\n"):
        if "your_answer" in paragraph or "Fill it in" in paragraph:
            edited |= set(re.findall(r"[\w.-]+-questions\.json", paragraph))
    return {
        "install_commands": len(install) + unstated,
        "run_commands": max(unstated, told_to_switch_on) + len(run) + answered_again,
        "hand_edited_files": len(edited),
    }


def ci_systems_configured(workflow: str) -> int:
    """The systems of the tests job whose matrix reaches the install step."""
    job = workflow[workflow.index("  tests:") : workflow.index("  shard-coverage:")]
    step = job[job.index("Install from a wheel folder with the install script") :]
    step = step[: step.index("- name:")]
    if not (
        "sh scripts/install.sh" in step
        and "scripts\\\\install.bat" in step
        and _step_runs_on_a_shard_of_the_matrix(job, step)
    ):
        return 0
    return sum(
        1 for system in ("ubuntu-latest", "windows-latest", "macos-latest") if system in job
    )


def test_the_ci_count_sees_a_step_that_never_runs() -> None:
    """A condition no shard meets counts no system (the skeptic, item 8a)."""
    workflow = WORKFLOW.read_text(encoding="utf-8")
    assert ci_systems_configured(workflow) == 3
    never = workflow.replace(
        "        if: matrix.shard == 1\n        run: |\n          WHEELS=",
        "        if: matrix.shard == 99\n        run: |\n          WHEELS=",
    )
    assert never != workflow
    assert ci_systems_configured(never) == 0


def install_measures(folder: pathlib.Path) -> "dict[str, int]":
    """K-S8-04: `python -m synthtwin`, the scripts' hash check, CI, and doctor here.

    * `main_module_dispatches`: 1 when `src/synthtwin/__main__.py` exits
      with `cli.main()` under the `__main__` guard, read from its syntax
      (the behaviour is `test_python_dash_m_synthtwin_prints_the_version`);
    * `scripts_keeping_hash_check`: the install scripts that run both of
      docs/TECHNICAL.md's offline pip commands flag for flag and end with
      doctor;
    * `ci_systems_configured_to_run_the_scripts`: the systems of the
      tests job whose matrix reaches the install step -- the step names
      both scripts and its `if:` names a shard the matrix has. It counts
      configuration, not a run: the run is proved by the first push that
      carries the lane (the Codex review, item 13);
    * `doctor_exit_here`: `synthtwin doctor`'s exit code on this machine,
      run in this process with ``folder`` as the output folder.
    """
    import ast

    tree = ast.parse((REPO / "src" / "synthtwin" / "__main__.py").read_text(encoding="utf-8"))
    guarded = [
        node
        for node in tree.body
        if isinstance(node, ast.If) and "__main__" in ast.unparse(node.test)
    ]
    dispatches = int(
        len(guarded) == 1 and ast.unparse(guarded[0].body[0]) == "sys.exit(main())"
    )
    keeping = 0
    for name in ("install.sh", "install.bat"):
        text = (SCRIPTS / name).read_text(encoding="utf-8")
        flat = re.sub(r"\\\s*\n\s*", " ", text)
        if (
            re.search(r"--no-index --find-links \S+[^\n]*--require-hashes -r \S+", flat)
            and re.search(r"--no-index --no-deps", flat)
            and "doctor" in text.split("pip install")[-1]
        ):
            keeping += 1
    systems = ci_systems_configured(WORKFLOW.read_text(encoding="utf-8"))
    code = cli.main(["doctor", "--out-dir", str(folder)])
    return {
        "main_module_dispatches": dispatches,
        "scripts_keeping_hash_check": keeping,
        "ci_systems_configured_to_run_the_scripts": systems,
        "doctor_exit_here": code,
    }


# What base 3d89303's README asked, its two sections as they stood: the
# block of "Installing" and the opening of "What works today".
_BASE_README = """## What works today

Three commands, run one after the other. Each one ends by printing the
next.

```
synthtwin profile my-table.csv
synthtwin generate my-table-profile.json
synthtwin validate my-table-profile.json --twin my-table-twin.csv
```

- `my-table-questions.json` - the columns synthtwin could read more than
  one way, what it saw in each and what it read each as, with the
  answers you can give. Fill it in and hand it back with `--answers`.

## Installing

synthtwin is **not on PyPI** yet. To use all three commands from a
clone:

```
git clone https://github.com/alfredocr05/synthtwin
cd synthtwin
pip install -e .
synthtwin profile my-table.csv
synthtwin generate my-table-profile.json
synthtwin validate my-table-profile.json
```

## License
"""


def test_the_measures_read_what_they_say() -> None:
    """Non-vacuity: the journey of docs/TECHNICAL.md reads today's numbers, and the base's.

    Base 3d89303 reads 2 install commands (`pip install -e .` and the
    environment it needs and does not make) where the lane's README
    reads 1, so the measure sees the lane's change and would see a
    return to a lone `pip install` (lane TI's skeptic, item 7).
    """
    assert journey_measures(_BASE_README) == {
        "install_commands": 2,
        "run_commands": 5,
        "hand_edited_files": 1,
    }
    assert journey_measures() == {
        "install_commands": 1,
        "run_commands": 5,
        "hand_edited_files": 1,
    }
