"""Lane TT's gate, its held table: what a twin with nobody at the keyboard, and one whose person presses Enter at every question, publish (plan P4-D460).

The second file of the gate (`tests/test_terminal_twin.py` holds the
journey on Step 0's table, the measures, the help pages and the cases on
the library's small-table path): the orchestrator's LANE TT RULINGS 2
(7)(b) and LANE I4m RULINGS 21 (9) judge a gate file by its CPU seconds,
at most 180 a file. Here, on the held table at the table floor of 20,000
rows (`test_terminal_twin.held_table`: a column for each kind of question
the prompt puts, beside a ZIP code, a birth date and a top-coded weight),
through the shipped command: E, a twin with nobody at the keyboard;
E_enter, the same with Enter pressed at every question. HIPAA FIRST:
Enter never releases more than nobody does (the orchestrator's LANE TT
RULINGS 2 (1)). Measured by `tools/measurements/kpi_terminal.py` under
`kpi_run.py --slow` alone, as `K-S8-03`'s keys (`test_terminal_twin.
apart_measures`): the twin's files and screen against the three commands
run apart, and E_enter's folder again with `--replace` and nobody asked,
which must ask nothing and write the same six files (LANE TT RULINGS 2
(2); the gate's own case of it is Step 0's table, in the journey).
"""

from __future__ import annotations

import json
import pathlib
import re
import typing

import pytest

import test_terminal_twin as twin
from synthtwin import cli, results
from test_terminal_twin import (
    _DATE,
    _FIVE,
    _FOLIO,
    _PATIENT,
    _RECORD,
    _STAMP,
    _ZIP,
    _text,
)


@pytest.fixture(scope="module")
def held_ran(tmp_path_factory: pytest.TempPathFactory) -> "dict[str, typing.Any]":
    return twin.held(tmp_path_factory.mktemp("held"))


@pytest.fixture(scope="module")
def entered_ran(held_ran: "dict[str, typing.Any]") -> "dict[str, typing.Any]":
    return twin.entered(held_ran["held_home"].parent)


@pytest.fixture(scope="module")
def named_ran(held_ran: "dict[str, typing.Any]", tmp_path_factory: pytest.TempPathFactory) -> "dict[str, typing.Any]":
    """E_named (lane ASKFIX): a twin of the held table with nobody at the keyboard and `patient` declared the person
    (`--identifier patient`, the answer Enter gives its question), under the same name in a folder of its own; nobody's
    run leaves that question open here, as the record numbers' and the other questions offering `identifier` stand
    beside it (ruling Q1 takes no patient there: `cli._the_patient_unasked`)."""
    home = tmp_path_factory.mktemp("named").resolve()
    (home / "h.csv").write_text(held_ran["E_real"], encoding="utf-8", newline="\n")
    target = home / "h-synthtwin"
    described = twin._run(["twin", "h.csv", "--identifier", "patient"], home)
    return {
        "E_named": described,
        "E_named_description": (target / "h-profile.json").read_text(encoding="utf-8"),
        "E_named_twin": (target / "h-twin.csv").read_text(encoding="utf-8"),
    }


# -- nobody at the keyboard --------------------------------------------------


def test_no_record_number_zip_or_birth_date_reaches_the_screen_or_the_saved_answers(
    held_ran: "dict[str, typing.Any]",
) -> None:
    """HIPAA FIRST, at 20,000 rows, nobody at the keyboard: the held columns show nothing real.

    The record numbers (held while their question is open), the ZIP
    codes (held while the Safe Harbor question is open) and the birth
    dates (held whole) of the held table appear nowhere on the twin's
    screen and nowhere in its questions file, where the answers stay;
    and no published fact or twin cell of the weight, which that
    question top-codes, passes 90.
    """
    twin, screen = held_ran["E"]
    real = held_ran["E_real"].splitlines()[1:]
    records = {line.split(",")[0] for line in real}
    zips = {line.split(",")[1] for line in real}
    born = {line.split(",")[2] for line in real}
    assert [one.kind for one in twin.files].count(results.FILE_QUESTIONS) == 1
    for text in (_text(screen), held_ran["E_questions"]):
        assert not records & set(_RECORD.findall(text))
        assert not zips & set(_FIVE.findall(text))
        assert not born & set(_DATE.findall(text))
    weights = [line.split(",")[3] for line in held_ran["E_twin"].splitlines()[1:]]
    assert all(float(one) <= 90 for one in weights if one)


# -- Enter at every question: never more than nobody (LANE TT RULINGS 2 (1)) --


def _real_of(held_ran: "dict[str, typing.Any]", place: int) -> "set[str]":
    """The held table's real values of the column at ``place``, as written."""
    return {line.split(",")[place] for line in held_ran["E_real"].splitlines()[1:]}


def _twin_column(text: str, place: int) -> "list[str]":
    """One column of a twin's text, its cells as written."""
    return [line.split(",")[place] for line in text.splitlines()[1:]]


def _enter_texts(entered_ran: "dict[str, typing.Any]") -> "list[str]":
    """What a person who pressed Enter at every question saw and was given: the screen and the description."""
    _result, screen = entered_ran["E_enter"]
    return [_text(screen), entered_ran["E_enter_description"]]


def _roles_of(description: str) -> "dict[str, str]":
    """Each column of a description by its role."""
    return {f"{one['name']}": f"{one['role']}" for one in json.loads(description)["columns"]}


def test_enter_at_every_question_writes_what_nobody_s_run_writes(
    held_ran: "dict[str, typing.Any]", entered_ran: "dict[str, typing.Any]", named_ran: "dict[str, typing.Any]"
) -> None:
    """The description of a twin whose person typed, at every question, the answer Enter gave reads every column as
    nobody's does once the patient its name says is declared, and holds every column nobody's holds.

    Lane TT's repair (the orchestrator's LANE TT RULINGS 2 (1)): the key a
    person presses when unsure never releases more than a run with nobody
    at the keyboard does -- for every kind of question the prompt puts
    here: record numbers of two kinds, ZIP codes and counts of seconds
    under the date-counting question, the unit question and the 12-hour
    question. Measured on lane TT's head c4925cd8, Enter released the
    record number, `folio` and `patient` (19,998 of 20,000 real record
    numbers in a twin of the skeptic's table). Red on the mutant Enter =
    keep.

    RESTATED BY LANDING 40k (the owner's rulings of 2026-12-14): Enter
    answers nothing now, and what it gave is typed (`keyboard.Typed`) --
    the person question's patient by its name, the list of ID numbers' [1],
    which takes each record number as an ID number once the patient is
    named (lanes FIX-A1 and FIX-C1), and each question's own reading -- so
    the description records those answers as given and is no longer
    nobody's byte for byte. What stands is the rule: every column is read
    as nobody's run reads it with `--identifier patient` (E_named), every
    column that run holds is held, and no real value of a held column is
    shown or written (the cases below).
    """
    pressed, _screen = entered_ran["E_enter"]
    assert [step.command for step in pressed.steps] == [results.PROFILE, results.GENERATE, results.VALIDATE]
    assert dict(pressed.steps[0].tally)["questions-put"] >= 6
    typed = _roles_of(entered_ran["E_enter_description"])
    named = _roles_of(named_ran["E_named_description"])
    assert typed == named, {name: (typed.get(name), named.get(name)) for name in set(typed) | set(named)
                            if typed.get(name) != named.get(name)}
    held = {name for name, role in named.items() if role == "identifier"}
    assert held and held <= {name for name, role in typed.items() if role == "identifier"}
    assert json.loads(entered_ran["E_enter_description"])["settings"]["person_columns"] == ["patient"]
    assert json.loads(held_ran["E_description"])["settings"]["person_columns"] == []


def test_enter_keeps_the_record_numbers_held(entered_ran: "dict[str, typing.Any]", held_ran: "dict[str, typing.Any]") -> None:
    """Record numbers of two kinds (one a row; eight figures, fixed width): 0 real in the twin, the description and the screen."""
    records, folio = _real_of(held_ran, 0), _real_of(held_ran, 5)
    for text in _enter_texts(entered_ran):
        assert not records & set(_RECORD.findall(text))
        assert not folio & set(_FOLIO.findall(text))
    assert not records & set(_twin_column(entered_ran["E_enter_twin"], 0))
    assert not folio & set(_twin_column(entered_ran["E_enter_twin"], 5))


def test_enter_keeps_the_person_question_s_column_held(
    entered_ran: "dict[str, typing.Any]", held_ran: "dict[str, typing.Any]"
) -> None:
    """The person question's column (`PT` and five figures, about twelve rows each): 0 real in the twin, the description and the screen."""
    patients = _real_of(held_ran, 6)
    figures = {one[2:] for one in patients}
    for text in _enter_texts(entered_ran):
        assert not patients & set(_PATIENT.findall(text))
        assert not figures & set(_ZIP.findall(text))
    assert not patients & set(_twin_column(entered_ran["E_enter_twin"], 6))


def test_enter_keeps_the_zip_codes_held(entered_ran: "dict[str, typing.Any]", held_ran: "dict[str, typing.Any]") -> None:
    """ZIP codes, put the date-counting question at the prompt: 0 real in the twin, the description and the screen.

    No answer the prompt can take releases them (only the Safe Harbor
    question's `no`, which is put in the questions file, or
    `--identifier`, which holds them); red on the mutant that skips the
    Safe Harbor holds once a person answered at the keyboard.
    """
    zips = _real_of(held_ran, 1)
    for text in _enter_texts(entered_ran):
        assert not zips & set(_ZIP.findall(text))
    assert not zips & set(_twin_column(entered_ran["E_enter_twin"], 1))


def test_enter_keeps_the_dates_held(entered_ran: "dict[str, typing.Any]", held_ran: "dict[str, typing.Any]") -> None:
    """Dates: counts of seconds put the date-counting question, and full birth dates: 0 real in the twin, the description and the screen."""
    born, stamps = _real_of(held_ran, 2), _real_of(held_ran, 7)
    for text in _enter_texts(entered_ran):
        assert not born & set(_DATE.findall(text))
        assert not stamps & set(_STAMP.findall(text))
    assert not born & set(_twin_column(entered_ran["E_enter_twin"], 2))
    assert not stamps & set(_twin_column(entered_ran["E_enter_twin"], 7))


def test_enter_keeps_the_top_code(entered_ran: "dict[str, typing.Any]") -> None:
    """Ages: the weight, which runs to 104 and which the Safe Harbor question top-codes, writes no twin cell above 90."""
    weights = _twin_column(entered_ran["E_enter_twin"], 3)
    assert weights and all(float(one) <= 90 for one in weights if one)


def test_enter_keeps_the_reading_of_codes_against_measurements(
    entered_ran: "dict[str, typing.Any]", held_ran: "dict[str, typing.Any]", named_ran: "dict[str, typing.Any]"
) -> None:
    """The unit question and the 12-hour question, which hold nothing: the answer Enter gave keeps the reading nobody's run keeps, column by column.

    The weight's block names the people its top value is counted in, the
    patient Enter named among them first (lane ASKFIX): it is nobody's
    with `patient` declared (E_named). RESTATED BY LANDING 40k (the
    owner's rulings of 2026-12-14): the answer is typed now, each question
    answered with the reading it stands on, so a column so answered is
    described as a declared reading (its block names no detection
    evidence) where nobody's left the question open: each column's role is
    nobody's, and the weight's top code is the named run's.
    """
    pressed = {one["name"]: one for one in json.loads(entered_ran["E_enter_description"])["columns"]}
    nobody = {one["name"]: one for one in json.loads(held_ran["E_description"])["columns"]}
    named = {one["name"]: one for one in json.loads(named_ran["E_named_description"])["columns"]}
    for name in ("stature", "clock", "ward"):
        assert pressed[name]["role"] == nobody[name]["role"], name
    assert pressed["item_w"]["role"] == named["item_w"]["role"]
    assert pressed["item_w"].get("top_coded") == named["item_w"].get("top_coded")
    result, _screen = entered_ran["E_enter"]
    put = {one.column for one in result.steps[0].questions if one.put}
    # ...stature's unit question, answered with the reading it stands on, is written into the questions file and read
    # back by the description that writes the files (lane FIXD1, the owner's ruling of 2026-12-14), so that description
    # puts it no more; the 12-hour question is put again with its answer beside it.
    assert {"clock"} <= put


def test_the_safe_harbor_questions_are_put_before_any_file_and_enter_answers_none(
    entered_ran: "dict[str, typing.Any]",
) -> None:
    """The Safe Harbor questions are put at the keyboard before any file is written, in the one round's lists, and Enter answers none of them.

    Lane EZ-a (plan P4-D479; the walkthrough's item 4) put them after the
    files; lane Q-FLOW's step 2 puts every question in one round before
    anything is written, the Safe Harbor ones in lists by kind. Each Safe
    Harbor question the file asks (the birth date and the weight's
    top-code among them) is put; Enter leaves every one open, so the
    holds above stand; every question shown is counted as put.
    """
    from synthtwin import asking

    result, screen = entered_ran["E_enter"]
    records = result.steps[0].questions
    harbor = [
        one
        for one in records
        if one.reason in asking.SAFE_HARBOR_REASONS + asking.SH2_SAFE_HARBOR_REASONS
    ]
    assert {one.column for one in harbor} >= {"born", "item_w"}
    assert [one for one in harbor if not one.put] == []
    text = _text(screen)
    lists = re.findall(r"\nQUESTION [0-9]+ OF [0-9]+: (?:AGES OVER 89|COLUMNS THAT MAY NAME A PERSON[^\n]*)", text)
    assert lists, text[:3000]
    assert text.index(lists[0]) < text.index("These three files will be written")
    assert "MORE QUESTION(S)\n" not in text
    shown = re.findall(
        r"\n  (?:Column [0-9]+ of [0-9]+|Question [0-9]+ \([0-9]+ of [0-9]+ in this round\)|\([0-9]+ of [0-9]+ in this round\)): ", text
    )
    assert dict(result.steps[0].tally)["questions-put"] >= len(shown) + len(harbor)


def test_nobody_at_the_keyboard_is_taught_the_command_that_asks(held_ran: "dict[str, typing.Any]") -> None:
    """E: the questions left open are named, and the next command puts them on screen (`answer-questions`)."""
    twin, _screen = held_ran["E"]
    folder = pathlib.Path(twin.files[0].path).parent
    assert twin.next_command is not None
    assert twin.next_command.purpose == results.PURPOSE_ANSWER_QUESTIONS
    assert twin.next_command.words == (
        "synthtwin",
        "twin",
        "h.csv",
        "--out-dir",
        f"{folder}",
        "--answers",
        f"{folder / 'h-questions.json'}",
        "--replace",
    )
    # ...and that command parses, as the person would type it.
    assert cli._parse_arguments(list(twin.next_command.words[1:]), None).command == "twin"


def test_enter_is_taught_the_command_nobody_s_run_is_taught(
    held_ran: "dict[str, typing.Any]", entered_ran: "dict[str, typing.Any]"
) -> None:
    """E_enter: a person who pressed Enter at every question is taught E's answers command, in E's words -- until lane
    FIXD1, whose written answers leave such a run nothing open to teach (below).

    Lane TT's repair 2 (the orchestrator's LANE TT RULINGS 3 (1), from the
    verify of repair 1, its finding 1): Enter leaves each question open,
    and on cd7b7851 such a run taught nothing (the verify's own table of
    20,000 rows: the next command none, 6 questions open), while the same
    table with nobody at the keyboard taught `answer-questions`. Here the
    next command is E's, word for word, and so is the line that teaches
    it, but for its opening: the questions are still open, rather than
    unanswered for want of anybody -- fewer than E's: the person question
    answered by the patient's name (lane ASKFIX) and, since the owner's
    rulings of 2026-12-14 (landing 40k), the ID numbers' list and each
    question answered with the reading it stands on, typed. Red on the
    mutant that teaches it only where nobody was at the keyboard.
    """
    twin, screen = held_ran["E"]
    pressed, pressed_screen = entered_ran["E_enter"]
    shown = _text(screen)
    pressed_shown = _text(pressed_screen)
    nobody = re.search(r"\nNobody was at the keyboard to answer ([0-9]+) question\(s\), ", shown)
    assert nobody is not None and twin.next_command is not None
    assert twin.next_command.purpose == results.PURPOSE_ANSWER_QUESTIONS
    assert "run this at a terminal\n  " in shown[nobody.end():]
    # SINCE LANE FIXD1 (the owner's ruling of 2026-12-14) every answer typed at the keyboard -- each list's [1], each
    # question's reading, "not sure" -- is written into the questions file, so the keyboard's run leaves no question
    # open and is taught no answers command: its end says the next run on the folder asks nothing.
    assert pressed.next_command is None, pressed.next_command
    assert re.search(r"\n([0-9]+) question\(s\) are still open, ", pressed_shown) is None
    assert "\nNobody was at the keyboard to answer" not in pressed_shown
    assert "the next run of synthtwin twin on this table and folder asks nothing" in " ".join(pressed_shown.split())


def test_the_answers_line_counts_only_the_questions_the_screen_puts(
    held_ran: "dict[str, typing.Any]", entered_ran: "dict[str, typing.Any]"
) -> None:
    """Codex's item 9, skeptic 1's item 5 (LANE TT RULINGS 2 (5)): the answers line counts the questions the prompt puts.

    On c4925cd8 the line said 6 questions would be answered on screen
    where the command put 3. Since lane EZ-a (plan P4-D479) every open
    question is put at the keyboard -- the Safe Harbor questions and those
    about the file after the files are written -- so the line counts every
    one, and every one was put when somebody pressed Enter at every
    question (E_enter).
    """
    twin, screen = held_ran["E"]
    pressed, _pressed_screen = entered_ran["E_enter"]
    asked = [
        one
        for one in twin.steps[0].questions
        if one.section in (results.SECTION_ABOUT_FILE, results.SECTION_ASKED)
    ]
    shown = _text(screen)
    assert f"Nobody was at the keyboard to answer {len(asked)} question(s)" in shown
    assert f"{len(asked)} of them can be answered on screen" in shown
    assert "are answered in" not in shown
    put = {
        (one.section, one.subject, one.reason)
        for one in pressed.steps[0].questions
        if one.section in (results.SECTION_ABOUT_FILE, results.SECTION_ASKED) and one.put
    }
    assert put == {
        (one.section, one.subject, one.reason)
        for one in pressed.steps[0].questions
        if one.section in (results.SECTION_ABOUT_FILE, results.SECTION_ASKED)
    }
