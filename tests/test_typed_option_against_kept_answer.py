"""A typed option that says otherwise than an answer the questions file holds is refused, never applied (landing 40l, plan P4-D606).

The owner's approval of 2026-12-15, on lane FIXD1's finding: after a run at
the keyboard answered `identifier` for the patient number, the first command
run again as the up-arrow repeats it -- `synthtwin twin visits.csv
--decimal-comma patient_no --replace` -- took the typed comma as the newer
statement (plan P4-D408), dropped the kept `identifier`, read the patient
numbers as counts, named no patient and wrote real patient numbers into the
description and the questions file (measured on the merged head before this
rule: 5 in the files, 4 on the screen). A typed option is not always the
newer statement, so the two are now set against each other
(`asking.typed_against_answered`) and a run where they disagree is refused
with nothing written; its words name the column, the file's answer and the
option, and give the two ways on. Inside one command a later round hands on
no typed declaration an answer of the file replaced (lane EZ-a), so the
keyboard's own rounds run as before.

Every table is invented at run time: seven-figure patient numbers, twenty
rows each, a pulse and an age. Counts and keys only.
"""

from __future__ import annotations

import json
import pathlib
import random

import pytest

import keyboard_answers_measures as measures
from synthtwin import asking, cli, contract, results

_IDS = [f"{4000000 + place * 37}" for place in range(100)]


def _visits(folder: pathlib.Path) -> pathlib.Path:
    """The invented table: a patient number of seven figures on twenty rows each, a pulse of 60 to 79, an age."""
    draw = random.Random(9)
    folder.mkdir(parents=True, exist_ok=True)
    table = folder / "visits.csv"
    with open(table, "w", encoding="utf-8", newline="") as handle:
        handle.write("patient_no,pulse,age\n")
        for row in range(2000):
            handle.write(f"{_IDS[row % 100]},{draw.randint(60, 79)},{20 + row % 90}\n")
    return table


def _run(argv: "list[str]") -> "tuple[results.Result, str]":
    """One command with nobody at the keyboard; its result and its screen."""
    screen: "list[tuple[str, str]]" = []
    result = cli.run(argv, screen=screen, ask=None, small_tables_refused=False)
    return result, "".join(text for _stream, text in screen)


def _answered_in_file(questions: pathlib.Path, answers: "dict[str, str]") -> None:
    """Each answer written beside 'your_answer' of the open question about its column, as a person editing the file does."""
    document = json.loads(questions.read_text(encoding="utf-8"))
    for _section, entry in contract.open_questions(document):
        if entry["column"] in answers:
            offered = [choice["answer"] for choice in entry["answers_you_can_give"]]
            assert answers[entry["column"]] in offered, (entry["column"], offered)
            entry["your_answer"] = answers[entry["column"]]
    questions.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8", newline="\n")


def _files(folder: pathlib.Path) -> "dict[str, bytes]":
    return {path.name: path.read_bytes() for path in sorted(folder.iterdir()) if path.is_file()}


def _real_ids_in(text: str) -> "list[str]":
    return [one for one in _IDS if one in text]


def _kept_round(tmp_path: pathlib.Path) -> "tuple[pathlib.Path, pathlib.Path]":
    """Round 1 with nobody at the keyboard, the file answered (patient_no `identifier`, pulse `measurement`, age `not sure`), round 2 with it: the table and the questions file whose `answered_before` keeps the answers."""
    table = _visits(tmp_path / "kept")
    first, shown = _run(["profile", f"{table}"])
    assert first.verdict == results.NO_MISS, shown[-1500:]
    questions = table.parent / "visits-questions.json"
    _answered_in_file(questions, {"patient_no": "identifier", "pulse": "measurement", "age": "not sure"})
    second, shown = _run(["profile", f"{table}", "--answers", f"{questions}"])
    assert second.verdict == results.NO_MISS, shown[-1500:]
    kept = json.loads(questions.read_text(encoding="utf-8"))[asking.ANSWERED_BEFORE]
    said = {(entry["column"], entry["your_answer"] or entry["read_as_now"]) for entry in kept}
    assert {("patient_no", "identifier"), ("pulse", "measurement")} <= said, said
    return table, questions


def test_the_first_command_run_again_over_a_keyboard_identifier_is_refused(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Lane FIXD1's measured case, end to end through `synthtwin twin`: refused, the folder byte for byte, no real patient number anywhere.

    `--decimal-comma patient_no` typed, `identifier` answered at the first
    prompt; then the same command run again with `--replace` and nobody at
    the keyboard. Before this rule that run published real patient numbers;
    now it is refused, its words name the column, the file's answer and the
    option, every file of the folder stands as it was, and the command run
    without the option goes on and keeps the patient number held.
    """
    table = _visits(tmp_path / "twin")
    screen: "list[tuple[str, str]]" = []
    typist = measures.Typist(screen, {"patient_no": ("identifier",)}, "")
    folder = table.parent / f"visits{cli._TWIN_FOLDER_MARK}"
    typist.questions = folder / "visits-questions.json"
    real_question = cli._the_question

    def watched(question: object, place: int, total: int, held: bool = False, *said: str) -> str:
        typist.question = question
        return real_question(question, place, total, held, *said)  # type: ignore[arg-type]

    monkeypatch.setattr(cli, "_asked", typist)
    monkeypatch.setattr(cli, "_the_question", watched)
    first = cli.run(["twin", f"{table}", "--decimal-comma", "patient_no"], screen=screen, ask=[], small_tables_refused=False)
    assert first.verdict in (results.NO_MISS, results.MISSED)
    settings = json.loads((folder / "visits-profile.json").read_text(encoding="utf-8"))["settings"]
    assert "patient_no" in settings["forced_identifiers"]
    before = _files(folder)
    again, shown = _run(["twin", f"{table}", "--decimal-comma", "patient_no", "--replace"])
    assert again.verdict == results.UNUSABLE, shown[-1500:]
    said = " ".join(shown.split())
    assert "disagree ('patient_no': the file says 'identifier', the command line types --decimal-comma patient_no)" in said
    assert "Nothing was written" in said and "run the command again without --decimal-comma patient_no" in said
    assert _files(folder) == before
    written = "".join(text.decode("utf-8", "replace") for text in _files(folder).values())
    assert _real_ids_in(written) == [] and _real_ids_in(shown) == []
    # ...and without the option the run goes on, the patient number held.
    third, shown = _run(["twin", f"{table}", "--replace"])
    assert third.verdict in (results.NO_MISS, results.MISSED), shown[-1500:]
    settings = json.loads((folder / "visits-profile.json").read_text(encoding="utf-8"))["settings"]
    assert "patient_no" in settings["forced_identifiers"] and "patient_no" not in settings["forced_decimal_commas"]
    written = "".join(text.decode("utf-8", "replace") for name, text in _files(folder).items() if name.endswith((".json", ".txt")))
    assert _real_ids_in(written) == [] and _real_ids_in(shown) == []


@pytest.mark.parametrize(
    ("typed", "column", "kept"),
    [
        (["--decimal-comma", "patient_no"], "patient_no", "identifier"),
        (["--measurement", "patient_no"], "patient_no", "identifier"),
        (["--code", "patient_no"], "patient_no", "identifier"),
        (["--date-count", "patient_no", "excel-1900"], "patient_no", "identifier"),
        (["--identifier", "pulse"], "pulse", "measurement"),
        (["--code", "pulse"], "pulse", "measurement"),
        (["--date-count", "pulse", "days-since-1970"], "pulse", "measurement"),
    ],
)
def test_every_kind_of_typed_option_against_a_kept_answer_is_refused(
    tmp_path: pathlib.Path, typed: "list[str]", column: str, kept: str
) -> None:
    """Several kinds of option, each set against the answer `answered_before` keeps about its column: refused, nothing written.

    The options a kept `identifier` cannot stand beside or whose family it
    answers (a comma before the decimals, a measurement, codes, a date
    count), and those a kept `measurement` answers (record numbers, codes, a
    date count). The description, its summary and the questions file stand
    byte for byte; no real patient number is written or shown.
    """
    table, questions = _kept_round(tmp_path)
    before = _files(table.parent)
    result, shown = _run(["profile", f"{table}", "--answers", f"{questions}", *typed])
    assert result.verdict == results.UNUSABLE, shown[-1500:]
    said = " ".join(shown.split())
    assert f"'{column}': the file says '{kept}', the command line types {' '.join(typed)}" in said, said[-800:]
    assert "Nothing was written" in said
    assert _files(table.parent) == before
    assert _real_ids_in(shown) == []


def test_an_option_that_agrees_or_answers_another_question_runs(tmp_path: pathlib.Path) -> None:
    """The kept answer typed again, and an option about another question of a column, are no disagreement: the run goes on.

    `--identifier patient_no` beside a kept `identifier`; `--decimal-comma
    pulse` beside a kept `measurement` (how the numbers are written, not
    what the column holds). Both describe the table; the patient number
    stays held.
    """
    table, questions = _kept_round(tmp_path)
    for typed in (["--identifier", "patient_no"], ["--decimal-comma", "pulse"]):
        result, shown = _run(["profile", f"{table}", "--answers", f"{questions}", *typed])
        assert result.verdict == results.NO_MISS, (typed, shown[-1500:])
        settings = json.loads((table.parent / "visits-profile.json").read_text(encoding="utf-8"))["settings"]
        assert "patient_no" in settings["forced_identifiers"]
        written = (table.parent / "visits-profile.json").read_text(encoding="utf-8")
        assert _real_ids_in(written) == []


@pytest.mark.parametrize(
    ("answered", "typed"),
    [
        ("identifier", ["--decimal-comma", "patient_no"]),
        ("identifier", ["--measurement", "patient_no"]),
        ("not sure", ["--measurement", "patient_no"]),
        ("not sure", ["--code", "patient_no"]),
    ],
)
def test_an_answer_written_in_place_is_set_against_the_command_line_too(
    tmp_path: pathlib.Path, answered: str, typed: "list[str]"
) -> None:
    """An answer written beside the question itself, `not sure` among them, is an answer the command line may not take back.

    `not sure` is the person's written choice to keep the patient number
    hidden while its question stays open (lane FIXD1); a measurement or codes
    typed beside it would publish its values. Refused, the round-1 files
    byte for byte, no real patient number shown.
    """
    table = _visits(tmp_path / "in-place")
    first, shown = _run(["profile", f"{table}"])
    assert first.verdict == results.NO_MISS, shown[-1500:]
    questions = table.parent / "visits-questions.json"
    _answered_in_file(questions, {"patient_no": answered})
    before = _files(table.parent)
    result, shown = _run(["profile", f"{table}", "--answers", f"{questions}", *typed])
    assert result.verdict == results.UNUSABLE, shown[-1500:]
    said = " ".join(shown.split())
    assert f"'patient_no': the file says '{answered}', the command line types {' '.join(typed)}" in said
    assert _files(table.parent) == before
    assert _real_ids_in(shown) == []


def test_inside_one_command_the_keyboard_answer_takes_the_typed_option_off(tmp_path: pathlib.Path) -> None:
    """The rule stops a command line set against the file it hands back, never the keyboard's own rounds of one command.

    `--decimal-comma patient_no` typed and `identifier` answered at the first
    prompt: the later round hands the file on without the comma (lane EZ-a),
    so the run is not refused, describes the table and keeps the patient
    number held, as before this rule.
    """
    table = _visits(tmp_path / "one-command")
    result, shown, typist = measures.typed_run(
        ["profile", f"{table}", "--decimal-comma", "patient_no"], {"patient_no": ("identifier",)},
        person="", refused=False,
    )
    assert result.verdict == results.NO_MISS, shown[-1500:]
    assert "disagree (" not in shown
    settings = json.loads((table.parent / "visits-profile.json").read_text(encoding="utf-8"))["settings"]
    assert settings["forced_identifiers"] == ["patient_no"]
    assert "patient_no" not in settings["forced_decimal_commas"] + settings["forced_measurements"]
    assert _real_ids_in(shown + (table.parent / "visits-profile.json").read_text(encoding="utf-8")) == []


def _entry(column: str, offered: "tuple[str, ...]", answer: str, read: str = "") -> "dict[str, object]":
    return {
        "column": column,
        "answers_you_can_give": [{"answer": word, "means": word} for word in offered],
        "your_answer": answer,
        "read_as_now": read,
    }


def test_the_reader_of_what_disagrees() -> None:
    """`asking.typed_against_answered` on hand-made files: kept and in place, each family, the same answer, another family."""
    kind = ("keep", "code", "identifier", "measurement")
    document = {
        asking.ANSWERED_BEFORE: [
            _entry("patient_no", kind, "", "identifier"),
            _entry("pulse", kind, "measurement", "measurement"),
            _entry("visit_day", ("measurement",) + ("excel-1900", "days-since-1970", "code", "identifier"), "excel-1900"),
        ],
        "asked": [_entry("ward", ("measurement", "code", "identifier", "not sure"), "not sure")],
    }
    found = asking.typed_against_answered(
        document,
        (
            ("patient_no", "decimal_comma"),
            ("patient_no", "identifier"),
            ("pulse", "decimal_comma"),
            ("pulse", "code"),
            ("visit_day", "measurement"),
            ("ward", "identifier"),
            ("other", "code"),
        ),
    )
    assert found == (
        ("patient_no", "decimal_comma", "identifier"),
        ("pulse", "code", "measurement"),
        ("visit_day", "measurement", "excel-1900"),
        ("ward", "identifier", "not sure"),
    )
    assert asking.typed_against_answered(document, ()) == ()
    assert asking.typed_against_answered("not a file", (("pulse", "code"),)) == ()
