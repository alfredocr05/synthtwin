"""The tools for a shared Linux research computer (lane ENV): the bundle built for another computer, the journey that
goes on where it stopped, and the batch job script sized by the start-of-run estimate.

- tools/bundle/build_offline_bundle.py reads the lock's conditions for the TARGET computer and Python (never for
  the one it runs on), so a bundle built on a Mac for Linux holds what a Linux computer's pip would take;
- tools/bundle/rehearse_offline_install.py's offline settings leave pip nowhere to go;
- scripts/linux/run-journey.sh runs the four steps, marks each finished, skips the finished ones when run again,
  stops at a step that fails and starts again there, and runs everything again with --again;
- scripts/linux/job_script.py asks for the memory and hours synthtwin's own start-of-run estimate gives;
- neither starts a description until its line says who each row is about (lane POLISH-1): the column after
  `-- --person`, or --no-person; the journey never asks, and a twin of a table whose patients stand on several rows
  built without the person column keeps no patient's rows together (measured on the visits table: every patient's
  arm and age one value on the real table, on 1 and 0 per cent of the twin's patients).
"""

import os
import pathlib
import re
import shutil
import stat
import subprocess
import sys

import pytest

from synthtwin import asking, sizing

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools" / "bundle"))
sys.path.insert(0, str(REPO / "scripts" / "linux"))

import build_offline_bundle as builder  # noqa: E402
import job_script  # noqa: E402
import rehearse_offline_install as rehearsal  # noqa: E402

LOCK = (REPO / "requirements-install.lock").read_text(encoding="utf-8")


def _pins(lines):
    return {line.split()[0]: set(re.findall(r"--hash=sha256:([0-9a-f]{64})", line)) for line in lines}


# -- the lock read for the target ------------------------------------------------------------------------------


@pytest.mark.parametrize("version, numpy, scipy", [((3, 11), "2.4.6", "1.17.1"), ((3, 12), "2.5.4", "1.18.1"),
                                                   ((3, 14), "2.5.4", "1.18.1")])
def test_the_lock_is_read_for_the_target_python_on_linux(version, numpy, scipy):
    lines = builder.requirements_for(LOCK, version, builder.target_computer("linux_x86_64"))
    names = [line.split("==")[0] for line in lines]
    assert f"numpy=={numpy}" in " ".join(lines) and f"scipy=={scipy}" in " ".join(lines)
    assert "tzdata" not in names, "Windows' time zones are not Linux's"
    assert len(names) == len(set(names)), "one version of each library for one Python"
    for line in lines:
        assert line.count("--hash=sha256:") >= 1


def test_windows_takes_its_time_zones_and_every_hash_is_the_lock_s_own():
    windows = builder.requirements_for(LOCK, (3, 11), builder.target_computer("win_amd64"))
    linux = builder.requirements_for(LOCK, (3, 11), builder.target_computer("linux_x86_64"))
    assert any(line.startswith("tzdata==") for line in windows)
    pinned = set(re.findall(r"--hash=sha256:([0-9a-f]{64})", LOCK))
    for line in windows + linux:
        assert set(re.findall(r"--hash=sha256:([0-9a-f]{64})", line)) <= pinned
    # ...each requirement with all of the lock's hashes for it, not a share of them
    whole = _pins(linux)
    assert len(whole["pandas==3.0.6"]) > 10


def test_the_platforms_pip_is_told_most_wanted_first():
    tags = builder.pip_platforms("linux_x86_64", (2, 28))
    assert tags[0] == "manylinux_2_28_x86_64" and tags[-1] == "manylinux2014_x86_64"
    assert "manylinux_2_17_x86_64" in tags and "manylinux_2_29_x86_64" not in tags
    assert builder.pip_platforms("macos_arm64")[0] == "macosx_12_0_arm64"
    with pytest.raises(ValueError):
        builder.pip_platforms("linux_aarch64")


@pytest.mark.parametrize("names, needed", [
    (["numpy-2.4.6-cp311-cp311-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl"], (2, 27)),
    (["pyarrow-26.0.0-cp311-cp311-manylinux_2_28_x86_64.whl",
      "numpy-2.4.6-cp311-cp311-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl"], (2, 28)),
    (["pyreadstat-1.3.6-cp311-cp311-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl"], (2, 17)),
    (["six-1.17.0-py2.py3-none-any.whl"], None),
])
def test_the_oldest_linux_a_bundle_serves(names, needed):
    """Each wheel needs the oldest of its own tags; the bundle needs the newest of those."""
    assert builder.glibc_needed(names) == needed


def test_the_offline_settings_leave_pip_nowhere_to_go(monkeypatch):
    monkeypatch.setenv("PIP_INDEX_URL", "https://example.invalid/simple")
    monkeypatch.setenv("PIP_FIND_LINKS", "https://example.invalid/links")
    environment = rehearsal.offline_environment()
    assert not [key for key in environment if key.upper().startswith("PIP_") and key != "PIP_CONFIG_FILE"]
    assert environment["PIP_CONFIG_FILE"] == os.devnull
    for name in ("HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy", "ALL_PROXY"):
        assert environment[name] == rehearsal.CLOSED


def test_the_rehearsal_asks_the_check_to_refuse_what_the_bundle_does_not_serve():
    asked = rehearsal.refusals_expected("linux_x86_64", (2, 28))
    whats = [what for what, _version, _computer in asked]
    assert whats[0] == "glibc 2.27" and asked[0][2]["glibc"] == (2, 27)
    assert {"a Linux whose system library is musl", "an Arm processor", "Windows", "Python 3.10",
            "Python 3.15"} <= set(whats)


# -- the job script ----------------------------------------------------------------------------------------------


@pytest.mark.parametrize("rows, columns", [(20_000, 50), (500_000, 50), (2_000_000, 50), (200_000, 300),
                                           (10_000_000, 50)])
def test_the_job_asks_for_what_the_estimate_gives(rows, columns):
    gigabytes, hours, estimated, expected, most = job_script.request_of(rows, columns, None)
    needs = [one for one in sizing.needs_of(rows, columns) if one.step.name in job_script.JOURNEY]
    assert most == max(max(one.most_bytes, one.peak_bytes) for one in needs) >= expected
    assert gigabytes * sizing.GIBIBYTE * sizing.BUDGET_SHARE_NUMERATOR // sizing.BUDGET_SHARE_DENOMINATOR >= most
    assert gigabytes >= job_script.LEAST_GIGABYTES
    assert (gigabytes - 1) < job_script.LEAST_GIGABYTES or (
        (gigabytes - 1) * sizing.GIBIBYTE * sizing.BUDGET_SHARE_NUMERATOR // sizing.BUDGET_SHARE_DENOMINATOR < most)
    assert abs(estimated * 3600.0 - sum(one.seconds for one in needs)) < 1e-6
    assert hours >= estimated * job_script.SLOWER and hours >= job_script.LEAST_HOURS
    assert hours - 1 < max(estimated * job_script.SLOWER, job_script.LEAST_HOURS)


def test_the_job_script_holds_each_scheduler_s_lines_with_the_same_request():
    text = job_script.job_text("/data/visits.csv", "", 7, 2_000_000, 50, None, False)
    gigabytes, hours, _estimated, _expected, _most = job_script.request_of(2_000_000, 50, None)
    assert text.startswith("#!/bin/bash\n")
    assert f"#$ -l h_rt={hours}:00:00" in text and f"#$ -l mem_free={gigabytes}G" in text
    assert f"#SBATCH --time={hours}:00:00" in text and f"#SBATCH --mem={gigabytes}G" in text
    assert "#SBATCH --cpus-per-task=1" in text
    assert f"#PBS -l walltime={hours}:00:00" in text and f"mem={gigabytes}gb" in text
    assert 'FOLDER="$(dirname /data/visits.csv)"/visits-synthtwin\nmkdir -p "$FOLDER"\n' in text
    assert 'scripts/run-journey.sh" /data/visits.csv "$FOLDER" 7\n' in text
    given = job_script.job_text("/data/my visits.csv", "/out dir", 0, 20_000, 50, None, False,
                                ["--person", "patient id", "--identifier", "record_no"])
    assert "FOLDER='/out dir'\n" in given
    assert "run-journey.sh\" '/data/my visits.csv' \"$FOLDER\" 0 -- --person 'patient id' --identifier record_no\n" in given
    assert "# export XDG_DATA_HOME=" in text
    nobody = job_script.job_text("/data/visits.csv", "", 7, 2_000_000, 50, None, False, None, True)
    assert 'scripts/run-journey.sh" --no-person /data/visits.csv "$FOLDER" 7\n' in nobody


def test_the_job_script_reads_a_table_s_first_lines(tmp_path, capsys):
    table = tmp_path / "visits.csv"
    table.write_text("person,age,group\n" + "".join(f"{row % 977},{20 + row % 70},{'ABC'[row % 3]}\n"
                                                    for row in range(30_000)), encoding="utf-8", newline="\n")
    assert job_script.main([str(table), "--", "--person", "person"]) == 0
    said = capsys.readouterr().out
    assert "about 30,0" in said and "rows and 3 columns (read from its first lines)" in said
    assert job_script.main(["--rows", "2000000", "--columns", "50", "--no-person"]) == 0
    assert "2,000,000 rows and 50 columns (as given)" in capsys.readouterr().out


@pytest.mark.parametrize("given, written", [
    ([], False), (["--", "--identifier", "record_no"], False), (["--", "--person", "patient_no"], True),
    (["--", "--person=patient_no"], True), (["--no-person"], True),
    (["--no-person", "--", "--person", "patient_no"], False), (["--", "--personal"], False),
])
def test_the_job_script_is_written_only_once_its_line_says_who_each_row_is_about(given, written, capsys):
    """No job waits in a queue for hours to stop at its first line: the person column or --no-person, or nothing."""
    flags = [word for word in given if word == "--no-person"]
    rest = [word for word in given if word != "--no-person"]
    code = job_script.main(flags + ["--rows", "2000000", "--columns", "50"] + rest)
    out, err = capsys.readouterr()
    assert (code == 0) is written
    if written:
        assert out.startswith("#!/bin/bash\n") and not err
        assert ('run-journey.sh" --no-person ' in out) is bool(flags)
    else:
        assert out == "" and err.startswith("No job script was written")


# -- the journey that goes on where it stopped -------------------------------------------------------------------

STUB = """#!/bin/sh
# a stand-in synthtwin: records each call; exits as FAILS names ("STEP:CODE ..."), else 0
printf '%s\\n' "$*" >> "{calls}"
step=$1
for rule in $(cat "{fails}" 2>/dev/null); do
    case "$rule" in
        "$step":*) exit "${{rule#*:}}" ;;
    esac
done
if [ "$step" = profile ]; then
    for word in "$@"; do last=$word; done
    : > "$(dirname "$0")/profiled"
fi
exit 0
"""


def _bundle(tmp_path: pathlib.Path) -> "tuple[pathlib.Path, pathlib.Path, pathlib.Path]":
    bundle = tmp_path / "bundle"
    (bundle / "scripts").mkdir(parents=True)
    (bundle / ".venv" / "bin").mkdir(parents=True)
    shutil.copyfile(REPO / "scripts" / "linux" / "run-journey.sh", bundle / "scripts" / "run-journey.sh")
    calls, fails = tmp_path / "calls.txt", tmp_path / "fails.txt"
    stub = bundle / ".venv" / "bin" / "synthtwin"
    stub.write_text(STUB.format(calls=calls, fails=fails), encoding="utf-8", newline="\n")
    stub.chmod(stub.stat().st_mode | stat.S_IXUSR)
    table = tmp_path / "data" / "visits.csv"
    table.parent.mkdir()
    table.write_text("a,b\n1,2\n", encoding="utf-8", newline="\n")
    return bundle, table, calls


def _journey(bundle, *arguments, shell=""):
    done = subprocess.run([shell or shutil.which("sh") or "/bin/sh", str(bundle / "scripts" / "run-journey.sh"),
                           *map(str, arguments)], capture_output=True, text=True, check=False)
    return done.returncode, done.stdout + done.stderr


def _commands(calls: pathlib.Path) -> "list[str]":
    return [line.split()[0] for line in calls.read_text(encoding="utf-8").splitlines()] if calls.exists() else []


pytestmark_posix = pytest.mark.skipif(os.name == "nt", reason="run-journey.sh is the Linux and macOS script")


@pytestmark_posix
def test_the_journey_runs_four_steps_and_skips_them_when_run_again(tmp_path):
    bundle, table, calls = _bundle(tmp_path)
    code, said = _journey(bundle, "--no-person", table)
    assert code == 0, said
    assert _commands(calls) == ["profile", "generate", "validate", "check"]
    folder = table.parent / "visits-synthtwin"
    marks = folder / ".journey"
    assert sorted(path.name for path in marks.glob("*.done")) == ["build.done", "check.done", "describe.done",
                                                                     "measure.done"]
    lines = calls.read_text(encoding="utf-8").splitlines()
    assert lines[1] == f"generate {folder}/visits-profile.json --seed 0 --out-dir {folder} --replace"
    assert lines[3] == f"check {table} --out-dir {folder} --twin {folder}/visits-twin.csv"
    code, said = _journey(bundle, table)
    assert code == 0 and _commands(calls) == ["profile", "generate", "validate", "check"], "nothing ran twice"
    assert said.count("finished before, skipped") == 4


@pytestmark_posix
def test_a_step_cut_short_stops_the_journey_and_the_next_run_starts_there(tmp_path):
    bundle, table, calls = _bundle(tmp_path)
    (tmp_path / "fails.txt").write_text("generate:137\n", encoding="utf-8", newline="\n")
    code, said = _journey(bundle, table, "--", "--person", "a")
    assert code == 1 and "the step 'build' ended with exit code 137" in said
    assert _commands(calls) == ["profile", "generate"]
    (tmp_path / "fails.txt").write_text("", encoding="utf-8", newline="\n")
    code, said = _journey(bundle, table)
    assert code == 0, said
    assert _commands(calls) == ["profile", "generate", "generate", "validate", "check"], "describe was not run again"


@pytestmark_posix
def test_a_missed_measure_and_a_failed_check_finish_and_are_said(tmp_path):
    bundle, table, calls = _bundle(tmp_path)
    (tmp_path / "fails.txt").write_text("validate:3 check:3\n", encoding="utf-8", newline="\n")
    code, said = _journey(bundle, "--no-person", table)
    assert code == 3 and "must not leave this computer" in said
    code, said = _journey(bundle, table)
    assert code == 3 and _commands(calls) == ["profile", "generate", "validate", "check"], "kept codes, nothing rerun"


@pytestmark_posix
def test_again_runs_everything_with_the_answers_and_a_given_folder_and_seed(tmp_path):
    bundle, table, calls = _bundle(tmp_path)
    folder = tmp_path / "out"
    folder.mkdir()
    assert _journey(bundle, "--no-person", table, folder, 5)[0] == 0
    (folder / "visits-questions.json").write_text("{}", encoding="utf-8", newline="\n")
    assert _journey(bundle, "--again", "--no-person", table, folder, 5)[0] == 0
    lines = calls.read_text(encoding="utf-8").splitlines()
    assert [line.split()[0] for line in lines] == ["profile", "generate", "validate", "check"] * 2
    assert "--answers" not in lines[0]
    assert lines[4] == f"profile {table} --out-dir {folder} --replace --answers {folder}/visits-questions.json"
    assert "--seed 5" in lines[5]
    code, said = _journey(bundle, "--no-person", table, tmp_path / "missing")
    assert code == 1 and "does not exist" in said
    code, said = _journey(bundle, "--no-person", table, folder, "x")
    assert code == 1 and "whole number" in said


@pytestmark_posix
def test_the_describe_step_takes_the_options_after_the_double_dash(tmp_path):
    bundle, table, calls = _bundle(tmp_path)
    code, said = _journey(bundle, table, "--", "--person", "patient id", "--identifier", "record_no")
    assert code == 0, said
    lines = calls.read_text(encoding="utf-8").splitlines()
    folder = table.parent / "visits-synthtwin"
    assert lines[0] == f"profile {table} --out-dir {folder} --replace --person patient id --identifier record_no"
    assert "--person" not in lines[1] and "--seed 0" in lines[1]
    code, said = _journey(bundle, table, folder, 3, "extra")
    assert code == 1 and "after --" in said


# -- who each row is about, said before any work (lane POLISH-1) -------------------------------------------------


def _shells() -> "list[str]":
    """The shells the journey is run by here: sh, and dash (a Linux computer's sh) where this computer has it."""
    found = [shutil.which("sh") or "/bin/sh"]
    dash = shutil.which("dash")
    if dash:
        found += [dash]
    return found


@pytestmark_posix
@pytest.mark.parametrize("shell", _shells())
def test_the_journey_does_not_start_until_its_line_says_who_each_row_is_about(tmp_path, shell):
    """Nothing runs and nothing is written; the screen gives the line to type, with the person column it can see."""
    bundle, table, calls = _bundle(tmp_path)
    table.write_text("patient_no,visit,sbp\nP1,1,120\nP1,2,118\n", encoding="utf-8", newline="\n")
    folder = table.parent / "visits-synthtwin"
    code, said = _journey(bundle, table, shell=shell)
    assert code == 1 and _commands(calls) == [] and not folder.exists(), said
    assert said.startswith("The journey did not start: nothing was run and nothing was written.")
    assert f"run-journey.sh {table} -- --person patient_no\n" in said
    assert "names a column whose name says a person:\n  patient_no\n" in said
    assert f"run-journey.sh --no-person {table}\n" in said
    assert "a mixed model, a GEE or a count of" in said
    # ...and what was typed is kept in the line it gives
    out = tmp_path / "out"
    out.mkdir()
    code, said = _journey(bundle, "--again", table, out, 4, "--", "--identifier", "visit", shell=shell)
    assert code == 1 and _commands(calls) == []
    assert f"run-journey.sh --again {table} {out} 4 -- --person patient_no --identifier visit\n" in said
    assert f"run-journey.sh --again --no-person {table} {out} 4 -- --identifier visit\n" in said
    assert sorted(path.name for path in out.iterdir()) == [], "nothing written into a given folder either"


@pytestmark_posix
@pytest.mark.parametrize("given", [["--", "--person", "patient_no"], ["--", "--person=patient_no"],
                                   ["--", "--identifier", "visit", "--person", "patient_no"]])
def test_a_person_column_named_after_the_double_dash_starts_the_journey(tmp_path, given):
    bundle, table, calls = _bundle(tmp_path)
    code, said = _journey(bundle, table, *given)
    assert code == 0, said
    assert _commands(calls) == ["profile", "generate", "validate", "check"]
    assert " ".join(given[1:]) in calls.read_text(encoding="utf-8").splitlines()[0]


@pytestmark_posix
def test_no_person_starts_it_and_both_together_are_refused(tmp_path):
    bundle, table, calls = _bundle(tmp_path)
    code, said = _journey(bundle, "--no-person", table, "--", "--person", "a")
    assert code == 1 and "Give one of the two" in said and _commands(calls) == []
    code, said = _journey(bundle, "--no-person", table)
    assert code == 0, said
    assert "--person" not in calls.read_text(encoding="utf-8").splitlines()[0]


@pytestmark_posix
def test_a_journey_past_its_describe_step_goes_on_without_it_and_again_asks_it_once_more(tmp_path):
    """A run cut after the describe step goes on unchanged; --again describes the table anew, so it needs it again."""
    bundle, table, calls = _bundle(tmp_path)
    (tmp_path / "fails.txt").write_text("generate:137\n", encoding="utf-8", newline="\n")
    assert _journey(bundle, table, "--", "--person", "a")[0] == 1
    (tmp_path / "fails.txt").write_text("", encoding="utf-8", newline="\n")
    code, said = _journey(bundle, table)
    assert code == 0, said
    assert _commands(calls) == ["profile", "generate", "generate", "validate", "check"]
    code, said = _journey(bundle, "--again", table)
    assert code == 1 and "did not start" in said
    assert len(_commands(calls)) == 5


# A generated sweep of the ways a person column is spelled, and of names that are not one: the journey names a
# column exactly where synthtwin's own rule reads its name as the person's (asking.names_a_person).
_SPELLINGS = sorted({
    joined
    for first in ("patient", "Patient", "PATIENT", "subject", "Subject", "person", "participant", "member", "pat",
                  "ptid", "usubjid", "client", "resident", "enrollee", "beneficiary", "individual", "visit", "case",
                  "encounter", "chart", "provider", "age")
    for second in ("", "id", "ID", "Id", "no", "No", "num", "number", "Number", "key", "code", "1", "count", "age",
                   "date", "name")
    for mark in ("_", " ", "-", ".", "")
    for joined in ([f"{first}{mark}{second}"] if second else [first])
})


@pytestmark_posix
@pytest.mark.parametrize("delimiter", [",", ";", "\t", "|"])
def test_the_journey_names_the_columns_synthtwin_reads_as_a_person_s(tmp_path, delimiter):
    bundle, table, calls = _bundle(tmp_path)
    names = [name for name in _SPELLINGS if delimiter not in name]
    quoted = [f'"{name}"' if " " in name and delimiter == "," else name for name in names]
    table.write_text("\ufeff" + delimiter.join(quoted) + "\r\n" + delimiter.join("1" for _ in names) + "\r\n",
                     encoding="utf-8", newline="")
    code, said = _journey(bundle, table)
    assert code == 1
    listed = said.split("names a column whose name says a person:\n", 1)[1].split("\n\n", 1)[0].splitlines()
    expected = [name for name in names if asking.names_a_person(name)]
    assert [line[2:] for line in listed] == expected
    assert len(expected) > 100 and len(names) - len(expected) > 100, "the sweep holds both kinds"


def test_the_journey_s_person_words_are_synthtwin_s_own():
    text = (REPO / "scripts" / "linux" / "run-journey.sh").read_text(encoding="utf-8")

    def listed(name: str) -> "set[str]":
        found = re.search(name + r'="([^"]*)"', text)
        assert found is not None
        return set(found.group(1).replace("\\\n", " ").split())

    assert listed("person_words") == set(asking.PERSON_WORDS)
    assert listed("person_key_words") == set(asking.PERSON_KEY_WORDS)


@pytestmark_posix
def test_a_workbook_s_first_row_is_not_read_and_the_stop_is_the_same(tmp_path):
    bundle, table, calls = _bundle(tmp_path)
    book = table.with_suffix(".xlsx")
    book.write_bytes(b"PK\x03\x04 not read")
    code, said = _journey(bundle, book)
    assert code == 1 and "did not start" in said and "names a column" not in said
    assert f"run-journey.sh {book} -- --person patient_no\n" in said
