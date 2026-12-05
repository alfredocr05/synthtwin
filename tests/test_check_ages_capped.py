"""A failed C2 says when the age top code may be why, and never sends the person to another seed then (lane C2W).

A column of numbers from 0 to 125, some past 89, whose name names no
measurement, is read as a possible age until its Safe Harbor question is
answered: the description and its twin write every value from 90 up as
90. MEASURED on the scale harness's invented tables of 20,000 rows (lane
C2W): 100 columns so read failed C2 at 40.00 per 10,000 against 21.33
allowed, the same table answered `no` passed at 2.00, a fresh draw that
never met the table failed as soon as it was written with the same top
code, and the twin of another seed failed alike (45.50). So many values on
one figure draw the twin's rows toward the middle of the real rows, and
`synthtwin check` told the person to make another twin with another seed --
which writes the same 90s. Where C2 fails and the description in the twin's
folder writes columns so while the questions file leaves their question
open (`twin_checks.ages_capped_open`), the command now says so and what to
answer. Words only: no check, verdict or top code changes.

The tables are invented here from their seeds, 1,200 rows (below the floor,
read with the command's internal switch off); the description and the
questions file beside the twin are written in synthtwin's own shape and
hold no value of either table. Each guard names the mutant that turns it
red.
"""

from __future__ import annotations

import csv
import json
import pathlib
import random

import pytest

from synthtwin import cli, results, twin_checks

COLUMNS = [f"v{k:02d}" for k in range(24)]
HEADER = ["pid"] + COLUMNS
SEED_ADVICE = "Make another twin with another seed"
TOP_CODE_SAID = "Another seed will not help here."
_AGE_OFFERS = ("no", "yes", "years", "months", "weeks", "days")


def _labs(seed: int, prefix: str, capped: bool) -> "list[list[str]]":
    """300 people of four rows, 24 neutral columns of one-decimal numbers from 20 to 125 (a third of them 90 or more)."""
    draw = random.Random(f"c2w-labs-{seed}")
    rows: "list[list[str]]" = []
    for person in range(300):
        for _row in range(4):
            cells = [f"{prefix}{100000 + 7 * person}"]
            for _column in COLUMNS:
                value = min(125.0, max(20.0, draw.gauss(84.0, 16.0)))
                cells += ["90.0" if capped and value >= 90.0 else f"{value:.1f}"]
            rows += [cells]
    return rows


def _write(path: pathlib.Path, rows: "list[list[str]]") -> pathlib.Path:
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(HEADER)
        writer.writerows(rows)
    return path


def _beside(folder: pathlib.Path, capped: "list[str]", answers: "dict[str, str]", table: str = "labs.csv") -> None:
    """The description and the questions file `synthtwin twin` leaves beside the twin, in synthtwin's own shape.

    The description writes `top_coded` for each column of ``capped``; the
    questions file asks the Safe Harbor question of each, read top-coded,
    with the answer ``answers`` gives (open where none).
    """
    blocks = [{"name": name, **({"top_coded": 90} if name in capped else {})} for name in HEADER]
    (folder / "labs-profile.json").write_text(json.dumps({"columns": blocks}), encoding="utf-8", newline="\n")
    asked = [{"column": name, "read_as_now": "top-coded", "your_answer": answers.get(name, ""),
              "answers_you_can_give": [{"answer": offered} for offered in _AGE_OFFERS]} for name in capped]
    document = {"table": table, "about_your_file": [], "asked": asked, "checklist": {"columns": []}}
    (folder / "labs-questions.json").write_text(json.dumps(document, indent=2), encoding="utf-8", newline="\n")


def _tables(tmp_path: pathlib.Path, twin: "list[list[str]]") -> "tuple[pathlib.Path, pathlib.Path]":
    table = _write(tmp_path / "labs.csv", _labs(1, "P", False))
    folder = tmp_path / "labs-synthtwin"
    folder.mkdir()
    _write(folder / "labs-twin.csv", twin)
    return table, folder


def _check(capsys: pytest.CaptureFixture[str], table: pathlib.Path) -> "tuple[int, str]":
    code = cli.main(["check", f"{table}", "--person", "pid"], small_tables_refused=False)
    return code, capsys.readouterr().out


@pytest.fixture(scope="module")
def capped_twin() -> "list[list[str]]":
    """A fresh draw of the same invented grammar under another seed, no row of the real table, its values from 90 up written 90."""
    return _labs(2, "Q", True)


def test_a_c2_failure_on_open_age_questions_says_why_and_what_to_answer(tmp_path: pathlib.Path, capsys, capped_twin) -> None:
    """C2 fails on a twin that copies nobody; the words name the top code, the columns, the file and the two commands.

    Red on: the top-code words never chosen (`if capped:` read as `if
    False:` in `cli._run_check`), so the seed advice comes back.
    """
    table, folder = _tables(tmp_path, capped_twin)
    _beside(folder, COLUMNS, {})
    code, out = _check(capsys, table)
    assert code == 3
    assert "FAIL  C2: " in out, "premise: the top-coded twin fails C2"
    assert TOP_CODE_SAID in out
    assert SEED_ADVICE not in out and "--seed" not in out
    assert "24 column(s) (v00, v01, v02, v03, v04 and 19 more)" in out
    assert "every value from 90 up as 90" in out and "the Safe Harbor rule of HIPAA" in out
    assert "write no beside 'your_answer'" in out and "labs-questions.json" in out
    taught = [line.strip() for line in out.splitlines() if line.strip().startswith("synthtwin ")]
    assert taught[-2].startswith("synthtwin twin ") and " --answers " in taught[-2] and taught[-2].endswith(" --replace")
    assert taught[-1].startswith("synthtwin check ")
    assert (folder / "labs-twin.csv").is_file(), "the twin is never moved"


def test_columns_answered_no_or_as_ages_keep_the_seed_advice(tmp_path: pathlib.Path, capsys, capped_twin) -> None:
    """Answered `no`, or with a unit of age (they ARE ages), no question is open: the top code is not named as the cause.

    Red on: `ages_capped_open` counting answered columns (its `name not in
    said` dropped).
    """
    table, folder = _tables(tmp_path, capped_twin)
    for answer in ("no", "years"):
        _beside(folder, COLUMNS, {name: answer for name in COLUMNS})
        code, out = _check(capsys, table)
        assert code == 3 and "FAIL  C2: " in out
        assert TOP_CODE_SAID not in out, answer
        assert SEED_ADVICE in out, answer


def test_another_check_failing_alone_keeps_the_seed_advice(tmp_path: pathlib.Path, capsys) -> None:
    """C2 passes (a fresh draw not top-coded) but C4 fails (the real people's keys written): the seed advice, whatever is open.

    Red on: the top-code words chosen whatever check failed (`"C2" in
    failed` dropped from `cli._run_check`).
    """
    twin = _labs(2, "P", False)
    table, folder = _tables(tmp_path, twin)
    _beside(folder, COLUMNS, {})
    code, out = _check(capsys, table)
    assert code == 3
    assert "PASS  C2: " in out and "FAIL  C4: " in out
    assert TOP_CODE_SAID not in out
    assert SEED_ADVICE in out


def test_ages_capped_open_names_only_open_top_coded_columns_of_this_table(tmp_path: pathlib.Path) -> None:
    """Top-coded and open: named; answered, or open but not top-coded, or another table's file: not named.

    v00 is open and top-coded, and declared a measurement in a round before
    (as runbook 005 declares `--measurement n01`): a reading is no answer to
    whether it holds ages, so it is named. v01 is open here but was answered
    `years` in a round before (`answered_before`): not named. v02 is answered
    `no` here; v03 is open but the description does not top-code it.
    Red on: the description's `top_coded` not read (v03 named); a kept
    answer not read (`name not in said` dropped: v01 named).
    """
    folder = tmp_path
    _beside(folder, ["v00", "v01", "v02"], {"v02": "no"})
    document = json.loads((folder / "labs-questions.json").read_text(encoding="utf-8"))
    document["asked"] += [{"column": "v03", "read_as_now": "top-coded", "your_answer": "",
                           "answers_you_can_give": [{"answer": offered} for offered in _AGE_OFFERS]}]
    document["answered_before"] = [
        {"column": "v00", "your_answer": "measurement",
         "answers_you_can_give": [{"answer": offered} for offered in ("keep", "code", "identifier", "measurement")]},
        {"column": "v01", "your_answer": "years", "answers_you_can_give": [{"answer": offered} for offered in _AGE_OFFERS]},
    ]
    (folder / "labs-questions.json").write_text(json.dumps(document), encoding="utf-8", newline="\n")
    questions, description = f"{folder / 'labs-questions.json'}", f"{folder / 'labs-profile.json'}"
    assert twin_checks.ages_capped_open(questions, description, "labs.csv") == ("v00",)
    assert twin_checks.ages_capped_open(questions, description, "other.csv") == ()
    assert twin_checks.ages_capped_open(f"{folder / 'none.json'}", description, "labs.csv") == ()
    assert twin_checks.ages_capped_open(questions, f"{folder / 'none.json'}", "labs.csv") == ()


def test_the_next_command_recorded_is_the_answered_twin(tmp_path: pathlib.Path, capsys, capped_twin, monkeypatch) -> None:
    """The run's next command is `synthtwin twin TABLE --answers QUESTIONS --replace`, to answer questions, never a seed.

    Red on: `_next(results.PURPOSE_TWIN, ...)` recorded for this case too.
    """
    recorded: "list[results.NextCommand]" = []
    real_next = cli._next

    def watched(purpose: str, *words: str) -> "results.NextCommand":
        command = real_next(purpose, *words)
        recorded.append(command)
        return command

    monkeypatch.setattr(cli, "_next", watched)
    table, folder = _tables(tmp_path, capped_twin)
    _beside(folder, COLUMNS, {})
    code, _ = _check(capsys, table)
    assert code == 3
    assert recorded and recorded[-1].purpose == results.PURPOSE_ANSWER_QUESTIONS
    assert "--answers" in recorded[-1].words and "--seed" not in recorded[-1].words
