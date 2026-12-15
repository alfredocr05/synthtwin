"""Lane FIXD1: no question about a column is answered by the tool on its own (the owner's rulings of 2026-12-14, final).

RULING 1, in the owner's words: "No question about a COLUMN may be answered by the tool on its own. People must read
the column and choose." It carries the no-Enter rule (release 40k) to the questions file and to runs with nobody at the
keyboard: a questions file handed back with a question about a column unanswered, and a run with no keyboard and no
complete answers file, apply no guessed reading. A first run with nobody at the keyboard writes the questions file
alone and stops, saying plainly that its questions need a person; a run handed an answers file that leaves a question
about a column unanswered is refused, writes nothing, and lists each such question with its numbered answers and how
to answer it. Unattended running keeps working for everything that is not a question about a column: once every one
is answered in the file, the description, the private model and the twin are made with nobody at the keyboard. "not
sure" is a written answer of the file wherever a question keeps something hidden while it is open, and every answer
typed at the keyboard -- each list's [1], the number columns' [1], "not sure" -- is written into the file, so a file a
keyboard run wrote runs unattended later. The rules that answered without asking: ruling Q1 (the patient taken by its
name with nobody at the keyboard) and decision 5 (a money column's values that read as dates kept as written) are
gone; Ctrl+D in a round after the files stops the run there. Decision 3 stays, a stated rule the typed [1] confirms.

RULING 2: once the patient is named, an ID-number question left open ("not sure") no longer makes the other columns be
counted in its numbers as if they were people -- the dates and diagnosis codes of CMS SynPUF's claims were made up
for it -- while its own values stay hidden, never written.

Every table is invented here, small, with the owner's two floors lowered by this file alone (as
tests/test_askfix_round.py lowers them). The rule is on in every case (`questions_need_a_person=True`, the shipped
default; the suite's conftest turns it off for the cases of other files, which hand back partly answered files).
Each rule is red on its mutant, named in its case's docstring.
"""

from __future__ import annotations

import contextlib
import csv
import dataclasses
import json
import pathlib
import random
import re
import typing

import pytest

import keyboard
import health_zoo
import test_askfix_round as lane
import test_fixa1_count_names_and_enter_ids as fixa1
import test_q_flow_one_round as flow
from synthtwin import asking, cli, contract, parsing, results, taxonomy


@pytest.fixture(autouse=True)
def _small_floors(monkeypatch: pytest.MonkeyPatch) -> None:
    """The table floor at 1,000 rows and 100 people, for this file's small tables only."""
    monkeypatch.setattr(parsing, "TABLE_ROW_FLOOR", 1000)
    monkeypatch.setattr(parsing, "TABLE_PEOPLE_FLOOR", 100)


def _unattended(argv: "list[str]", ask: object = None) -> "tuple[results.Result, str]":
    """One command run with the owner's rule on (`questions_need_a_person=True`, the shipped default) and nobody at
    the keyboard unless ``ask`` hands lines in: its result and every line it showed."""
    screen: "list[tuple[str, str]]" = []
    result = cli.run(argv, screen=screen, ask=ask, questions_need_a_person=True)  # type: ignore[arg-type]
    return result, "".join(text for _stream, text in screen)


def _words(text: str) -> str:
    return " ".join(text.split())


def _folder(table: pathlib.Path) -> pathlib.Path:
    return table.parent / f"{table.stem}-synthtwin"


def _questions_path(table: pathlib.Path) -> pathlib.Path:
    return _folder(table) / f"{table.stem}-questions.json"


def _column_entries(document: "dict[str, object]") -> "list[dict[str, object]]":
    """Every entry of a questions file that asks about a column: the asked ones, the checklist's, the subject
    question, the measurements asked on their own."""
    found: "list[dict[str, object]]" = []
    for section, entry in contract.answer_entries(document):
        if section in ("asked", "checklist"):
            found += [entry]  # type: ignore[list-item]
    chained = document[asking.BETWEEN_COLUMNS] if asking.BETWEEN_COLUMNS in document else None
    if isinstance(chained, dict) and asking.ROWS_PER_PERSON in chained:
        found += [chained[asking.ROWS_PER_PERSON]]
    measured = document[asking.MEASUREMENTS_ASKED] if asking.MEASUREMENTS_ASKED in document else None
    if isinstance(measured, dict):
        found += list(measured[asking.MEASUREMENTS_ENTRIES])
    return found


def _offered(entry: "dict[str, object]") -> "list[str]":
    choices = entry["answers_you_can_give"]
    assert isinstance(choices, list)
    return [f"{choice['answer']}" for choice in choices]


def _blank(entry: "dict[str, object]") -> bool:
    written = entry["your_answer"] if "your_answer" in entry else ""
    return not isinstance(written, str) or not written.strip()


def _careful(entry: "dict[str, object]") -> str:
    """The answer a careful person writes who keeps synthtwin's reading: "not sure" where the question keeps
    something hidden while it is open, else the reading it stands on, else its first answer."""
    offered = _offered(entry)
    if asking.ANSWER_NOT_SURE in offered:
        return asking.ANSWER_NOT_SURE
    now = f"{entry['read_as_now']}" if "read_as_now" in entry else ""
    if now in offered:
        return now
    return offered[0]


def _answer_every_open(
    path: pathlib.Path, choose: "typing.Callable[[dict[str, object]], str]" = _careful, leave: "tuple[str, ...]" = ()
) -> int:
    """Write an answer beside every question about a column left blank in the questions file at ``path`` (but the
    columns named in ``leave``); the count written."""
    document = json.loads(path.read_text(encoding="utf-8"))
    written = 0
    for entry in _column_entries(document):
        name = f"{entry['column']}" if "column" in entry else ""
        if _blank(entry) and name not in leave:
            entry["your_answer"] = choose(entry)
            written += 1
    path.write_text(json.dumps(document, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    return written


def _open_column_questions(path: pathlib.Path) -> "list[str]":
    """The column each question about a column the file at ``path`` holds unanswered names, in order."""
    document = json.loads(path.read_text(encoding="utf-8"))
    return [f"{entry['column']}" if "column" in entry else "" for entry in _column_entries(document) if _blank(entry)]


@contextlib.contextmanager
def _on_a_computer() -> "typing.Iterator[None]":
    """The inside record written as on a person's computer (the suite's temporary folders write none: the private
    folder given no temporary root, as tests/test_askfix_round.py gives it)."""
    from synthtwin import inside

    shipped = inside.default_places

    def places() -> inside.Places:
        return dataclasses.replace(shipped(), temporary=())

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(inside, "default_places", places)
        yield


def _every_file_under(folder: pathlib.Path) -> "dict[str, bytes]":
    return {f"{one.relative_to(folder)}": one.read_bytes() for one in sorted(folder.rglob("*")) if one.is_file()}


# -- THE CLASS, CLOSED BY A GENERATED SWEEP OVER EVERY KIND OF QUESTION ABOUT A COLUMN ---------------------------------


def _every_reason() -> "list[str]":
    """Every reason a question of the questions file can be put for, read off `asking` itself (each `BECAUSE_...`
    constant), so a kind of question added later is swept or this fails."""
    found: "list[str]" = []
    for name in sorted(dir(asking)):
        value = getattr(asking, name)
        if name.startswith("BECAUSE_") and isinstance(value, str) and value not in found:
            found += [value]
    assert len(found) >= 40, found
    return found


def _record(section: str, reason: str, read_as_now: str, offers: "tuple[str, ...]", column: str = "c") -> results.Asked:
    return results.Asked(
        section, 1, "" if section == results.SECTION_ABOUT_FILE else column, "role", reason, "a shape",
        read_as_now, tuple(results.Offer(word, f"{word} means", "publishes") for word in offers), False, column,
    )


_READINGS = (
    asking.ANSWER_IDENTIFIER, asking.SAFE_HARBOR_TOP_CODED, asking.ANSWER_MEASUREMENT, asking.ANSWER_CODE,
    asking.ANSWER_KEEP, "",
)


def test_the_sweep_reads_every_reason_and_every_section_of_the_file() -> None:
    """Every section of the questions file is either a section of questions about a column or one this lane names as
    none (`results.SECTIONS`), and every reason `asking` defines is swept below."""
    assert set(results.SECTIONS) == {
        results.SECTION_ABOUT_FILE, results.SECTION_ASKED, results.SECTION_CHECKLIST, results.SECTION_HELD
    }
    assert set(cli._COLUMN_SECTIONS) == {results.SECTION_ASKED, results.SECTION_CHECKLIST}
    assert asking.BECAUSE_REPEATS_AND_MANY in _every_reason()


@pytest.mark.parametrize("reason", _every_reason())
@pytest.mark.parametrize("section", [results.SECTION_ASKED, results.SECTION_CHECKLIST])
@pytest.mark.parametrize("reading", _READINGS)
def test_every_kind_of_question_about_a_column_left_unanswered_is_open(section: str, reason: str, reading: str) -> None:
    """GENERATED over every reason and both sections of questions about a column, under every reading a question
    stands on: unanswered, it is open (the run with nobody at the keyboard refuses); answered with any word it
    offers, or with "not sure" where the file offers it, it is not; and the file offers "not sure" exactly where the
    question keeps something hidden while it is open -- a column held as ID numbers, the age cap, any Safe Harbor
    question, the subject question.

    MUTANTS: `cli._column_questions_open` returning [] (no question open: the guessed readings applied); "not sure"
    offered nowhere (`asking.not_sure_offered` false: a held column's question cannot be answered unattended)."""
    offers = (asking.ANSWER_MEASUREMENT, asking.ANSWER_CODE, asking.ANSWER_IDENTIFIER)
    record = _record(section, reason, reading, offers)
    assert cli._column_questions_open([record], (), ()) == [record]
    # ...answered by THIS question's identity (`asking.offered_key`) since Codex's review of landing 40l, item 1: an
    # answer of another question of the same column answers none.
    key = asking.offered_key(record.subject, offers)
    other = asking.offered_key(record.subject, (asking.ANSWER_SAFE_HARBOR_NO, asking.ANSWER_SAFE_HARBOR_YES))
    for word in offers:
        assert cli._column_questions_open([record], (), (), answered={(key, word)}) == [], word
        assert cli._column_questions_open([record], (), (), answered={(other, word)}) == [record], word
    holds = (
        reading in (asking.ANSWER_IDENTIFIER, asking.SAFE_HARBOR_TOP_CODED)
        or reason in asking.SAFE_HARBOR_REASONS + asking.SH2_SAFE_HARBOR_REASONS
    )
    assert asking.not_sure_offered(section, reading, reason) == holds, (section, reading, reason)
    entry = asking.questions_document_of("t.csv", (record,))
    listed = entry["asked"] if section == results.SECTION_ASKED else entry["checklist"]["columns"]  # type: ignore[index]
    assert (asking.ANSWER_NOT_SURE in _offered(listed[0])) == holds
    if holds:
        assert cli._column_questions_open([record], (record.subject,), ()) == []
    else:
        assert cli._column_questions_open([record], (record.subject,), ()) == [record]


@pytest.mark.parametrize("reason", _every_reason())
def test_a_question_about_the_file_is_no_question_about_a_column(reason: str) -> None:
    """A question about the file itself -- the character between the columns, the row the names are in, the rows
    under the names, the order of the day and the month -- is no question about a column: left blank it keeps its
    reading with nobody at the keyboard (kept by this lane, and said so), and a held entry asks nothing.

    MUTANT: `cli._COLUMN_SECTIONS` holding the file's own section -- every unattended run of a file whose delimiter
    reads two ways is refused."""
    about = _record(results.SECTION_ABOUT_FILE, reason, "", ("names", "first-record"))
    held = results.Asked(results.SECTION_HELD, 1, "c", "", reason, "saw", "", (), False, "c")
    assert cli._column_questions_open([about, held], (), ()) == []


def test_the_subject_question_takes_not_sure_and_is_open_while_blank() -> None:
    """The subject question (who is each row about?) is a question about a column: its "not sure" is a written answer
    (the twin keeps no person's rows together, as left blank), read back as no column; blank, it is open.

    MUTANT: `asking.rows_per_person_answer` reading "not sure" as a column's name -- the run refuses it as a column
    the table does not hold."""
    entry = asking.rows_per_person_entry("")
    assert asking.ANSWER_NOT_SURE in _offered(entry)
    document = {asking.BETWEEN_COLUMNS: {asking.ROWS_PER_PERSON: dict(entry, your_answer="Not Sure")}}
    assert asking.rows_per_person_answer(document) == (asking.ANSWER_NOT_SURE, "")
    assert cli._subject_open(asking.rows_per_person_entry("")) is True
    assert cli._subject_open(asking.rows_per_person_entry(asking.ANSWER_NOT_SURE)) is False
    assert cli._subject_open(asking.rows_per_person_entry(asking.ANSWER_ONE_ROW_EACH)) is False


def test_not_sure_is_read_back_from_the_file_as_the_open_reading() -> None:
    """"not sure" written beside a held column's question is read back as that column left open on purpose
    (`Answers.left_open`), the cautious reading kept (`identities_held`, as a blank kept it); and a typed declaration
    is never replaced by it (it decides nothing).

    MUTANT: `asking.answers_in` dropping "not sure" -- `left_open` empty, and the run refuses the file again."""
    record = _record(results.SECTION_ASKED, asking.BECAUSE_FIXED_WIDTH, asking.ANSWER_IDENTIFIER,
                     (asking.ANSWER_MEASUREMENT, asking.ANSWER_CODE, asking.ANSWER_IDENTIFIER), column="enc")
    document = asking.questions_document_of("t.csv", (record,))
    document["asked"][0]["your_answer"] = "not sure"  # type: ignore[index]
    read = asking.answers_in(document, "t-questions.json")
    assert read.left_open == ("enc",)
    assert read.identities_held == ("enc",) and read.identifiers == () and read.codes == ()
    assert asking.typed_answered_over(document, (("enc", asking.ANSWER_IDENTIFIER),)) == ()
    rendered = asking.questions_document_of("t.csv", (record,), not_sure=("enc",))
    assert rendered["asked"][0]["your_answer"] == asking.ANSWER_NOT_SURE  # type: ignore[index]


def test_not_sure_beside_no_and_yes_still_tells_the_question_about_dates_apart() -> None:
    """The question about values that read as dates offers `no`, `yes` and now `not sure`: its `no` stays its own
    (`safe_harbor_dates_no`), never the age or ZIP question's -- measured on this lane's first build, a money
    column's `no` there was read as its age question's and its values that read as dates were left blank.

    MUTANT: `asking._marked` comparing the offers with `not sure` among them -- the `no` read as `safe_harbor_no`."""
    record = results.Asked(
        results.SECTION_ASKED, 1, "cost", "count", asking.BECAUSE_SAFE_HARBOR_DATED_VALUES,
        f"some values, {asking.SAFE_HARBOR_DATES_SEEN}", "",
        (results.Offer(asking.ANSWER_SAFE_HARBOR_NO, "no", "p"), results.Offer(asking.ANSWER_SAFE_HARBOR_YES, "yes", "p")),
        False, "cost",
    )
    document = asking.questions_document_of("t.csv", (record,))
    assert _offered(document["asked"][0]) == ["no", "yes", "not sure"]  # type: ignore[index]
    document["asked"][0]["your_answer"] = "no"  # type: ignore[index]
    read = asking.answers_in(document, "t-questions.json")
    assert read.safe_harbor_dates_no == ("cost",) and read.safe_harbor_no == ()


def test_an_answer_given_stays_beside_the_same_question_put_again() -> None:
    """A question put again in the file a run writes shows the answer the person gave it, so a file answered whole
    stays answered whole: the answer the file handed back gave the same question -- the same column, the same answers
    offered (`echoed`) -- whatever its family (`keep` to a question of a column's kind declares nothing, and stands
    nowhere else); and an answer the file keeps under `answered_before` for a question of the same family (`kept`), as
    the ages counted in years beside the age question put again. A question offering other answers about the same
    column shows neither, and a kept answer of another family -- the age question's `no` -- stays off the question
    about values that read as dates, which offers `no` too.

    MUTANTS: `echoed` dropped (the `keep` handed back left blank); `kept` dropped (the kept `years` left blank)."""
    kinds = (asking.ANSWER_KEEP, asking.ANSWER_CODE, asking.ANSWER_IDENTIFIER)
    clock = _record(results.SECTION_ASKED, asking.BECAUSE_FIXED_WIDTH, asking.ANSWER_KEEP, kinds, column="clock")
    numbers = _record(results.SECTION_CHECKLIST, asking.BECAUSE_FIXED_WIDTH, asking.ANSWER_MEASUREMENT,
                      (asking.ANSWER_MEASUREMENT, asking.ANSWER_CODE, asking.ANSWER_IDENTIFIER), column="clock")
    echoed = ((*asking.offered_key("clock", list(kinds)), asking.ANSWER_KEEP),)
    document = asking.questions_document_of("t.csv", (clock, numbers), echoed=echoed)
    assert document["asked"][0]["your_answer"] == asking.ANSWER_KEEP  # type: ignore[index]
    assert document["checklist"]["columns"][0]["your_answer"] == ""  # type: ignore[index]
    ages = ("no", "yes", "years", "months", "weeks", "days")
    age = _record(results.SECTION_ASKED, asking.BECAUSE_SAFE_HARBOR_AGES, asking.SAFE_HARBOR_TOP_CODED, ages, "age")
    kept = [{"column": "age", "your_answer": "years", "answers_you_can_give": [{"answer": word} for word in ages]}]
    document = asking.questions_document_of("t.csv", (age,), answered=kept)
    assert document["asked"][0]["your_answer"] == "years"  # type: ignore[index]
    dated = results.Asked(
        results.SECTION_ASKED, 1, "age", "count", asking.BECAUSE_SAFE_HARBOR_DATED_VALUES,
        f"some values, {asking.SAFE_HARBOR_DATES_SEEN}", "",
        (results.Offer(asking.ANSWER_SAFE_HARBOR_NO, "no", "p"), results.Offer(asking.ANSWER_SAFE_HARBOR_YES, "yes", "p")),
        False, "age",
    )
    kept_no = [{"column": "age", "your_answer": "no", "answers_you_can_give": [{"answer": word} for word in ages]}]
    document = asking.questions_document_of("t.csv", (dated,), answered=kept_no)
    assert document["asked"][0]["your_answer"] == ""  # type: ignore[index]


def test_the_installed_command_has_the_rule_on() -> None:
    """A fresh interpreter -- the installed command, which no conftest reaches -- has the owner's rule on for `main`
    and `run` alike: the internal keyword's shipped default is True, and no option, environment variable or file sets
    it (the suite turns it off in-process, as it turns the table floor's off).

    MUTANT: the keyword's default False in `main` -- every typed command answers questions about a column again."""
    import os
    import subprocess
    import sys

    program = (
        "from synthtwin import cli; "
        "print(cli.main.__kwdefaults__['questions_need_a_person'], cli.run.__kwdefaults__['questions_need_a_person'])"
    )
    environment = dict(os.environ)
    environment["PYTHONPATH"] = os.pathsep.join(sys.path)
    done = subprocess.run([sys.executable, "-c", program], capture_output=True, text=True, env=environment,
                          timeout=300, check=False)
    assert done.returncode == 0, done.stderr[-2000:]
    assert done.stdout.split() == ["True", "True"], done.stdout
    assert "questions-need-a-person" not in pathlib.Path(cli.__file__).read_text(encoding="utf-8"), "an option sets it"


def test_the_file_says_how_to_answer_and_never_that_a_blank_keeps_a_reading() -> None:
    """The questions file's own instructions: every question about a column needs an answer, "not sure" is one where
    offered, and a blank answers nothing (release 40k said "Columns you leave blank keep the reading named in
    'read_as_now'")."""
    said = _words(asking.HOW_TO_ANSWER)
    assert "Columns you leave blank keep the reading" not in said
    assert "not sure" in said and "needs an answer" in said


# -- END TO END, NOBODY AT THE KEYBOARD -------------------------------------------------------------------------------


def test_a_first_run_with_nobody_at_the_keyboard_writes_the_questions_file_alone(
    tmp_path: pathlib.Path, installation_folder: pathlib.Path
) -> None:
    """`synthtwin twin` on the encounters extract, nobody at the keyboard: refused (exit 1); the twin's folder holds
    the questions file and nothing else -- no description, summary, twin or report --, no private model and no entry in
    the computer's record of summaries is written, and the screen says plainly that the questions need a person, names
    each one with its numbered answers in words, and says how to answer at a keyboard or in the file. No real patient
    number reaches the screen or the file.

    MUTANTS: the gate taken out (`cli._column_questions_open` returning []) -- every file written, the questions left
    open under their cautious readings (release 40k); the description's screen shown on refusal
    (`cli._gate_screen_given_back` showing what it held) -- the notices of cautious readings no run applied."""
    table, patients = lane._encounters(tmp_path / "first")
    before = _every_file_under(installation_folder)
    with _on_a_computer():
        result, said = _unattended(["twin", f"{table}"])
    assert result.verdict == results.REFUSED, said[-3000:]
    assert results.exit_code(result) == 1
    assert sorted(one.name for one in _folder(table).iterdir()) == ["encounters-questions.json"]
    assert [one.kind for one in result.files] == [results.FILE_QUESTIONS]
    assert _every_file_under(installation_folder) == before
    words = _words(said)
    assert "QUESTIONS ABOUT YOUR COLUMNS NEED A PERSON" in said
    assert "synthtwin answers no question about a column for you" in words
    # ...and no notice of a cautious reading, none being applied (`cli._gate_screen_held`).
    assert "COLUMNS HIDDEN UNTIL YOU ANSWER" not in said and "THESE COLUMNS MIGHT NAME" not in said
    for name in ("encounter_id", "patient_nbr", "admission_kind_id", "time_in_hospital"):
        assert f"'{name}'" in said, name
    assert re.search(r"'encounter_id' [^\n]*1 = ", said), said[-3000:]
    assert "not sure" in words and "--answers" in words and "at a keyboard" in words
    written = _questions_path(table).read_text(encoding="utf-8")
    numbers = {token for token in (said + written).replace(",", " ").replace('"', " ").split() if token.isdigit()}
    assert not numbers & patients
    assert _open_column_questions(_questions_path(table))


def test_a_profile_with_nobody_at_the_keyboard_writes_the_questions_file_alone(tmp_path: pathlib.Path) -> None:
    """`synthtwin profile` alike: the questions file beside the table, no description and no summary."""
    table, _patients = lane._encounters(tmp_path / "profile")
    result, said = _unattended(["profile", f"{table}"])
    assert result.verdict == results.REFUSED, said[-3000:]
    assert (table.parent / "encounters-questions.json").is_file()
    assert not (table.parent / "encounters-profile.json").exists()
    assert not (table.parent / "encounters-profile.txt").exists()


def test_an_answers_file_with_a_question_left_blank_is_refused_and_writes_nothing(tmp_path: pathlib.Path) -> None:
    """The questions file of a first run handed back with every question about a column answered but one: refused,
    exit 1, nothing written -- the handed-back file byte for byte as it was, no description -- and the screen lists
    that one question with its numbered answers and says how to answer it.

    MUTANT: a blank line read as its cautious reading again (`cli._column_questions_open` blind to the handed-back
    file) -- the description written."""
    table, _patients = lane._encounters(tmp_path / "blank")
    _unattended(["twin", f"{table}"])
    path = _questions_path(table)
    _answer_every_open(path, leave=("encounter_id",))
    handed = path.read_bytes()
    result, said = _unattended(["twin", f"{table}", "--replace", "--answers", f"{path}"])
    assert result.verdict == results.REFUSED, said[-3000:]
    assert path.read_bytes() == handed
    assert sorted(one.name for one in _folder(table).iterdir()) == ["encounters-questions.json"]
    words = _words(said)
    assert "NOT ANSWERED" in said and "nothing was written" in words
    assert "'encounter_id'" in said and re.search(r"'encounter_id' [^\n]*1 = ", said)
    assert "'patient_nbr'" not in said.split("NOT ANSWERED")[1].split("To answer")[0]
    assert "your_answer" in words


def test_every_question_answered_in_the_file_runs_to_the_twin_with_nobody_at_the_keyboard(
    tmp_path: pathlib.Path,
) -> None:
    """The batch use: the first run writes the questions file; the person writes an answer beside every question
    about a column (here as a careful person does: "not sure" where offered, else the reading); the next runs, nobody
    at the keyboard, make the description, the twin, its report and the quality report. Where the answers raise new
    questions, a run writes the questions file again, every answer given kept in it, and nothing else; the questions
    are answered in a few rounds of the file, never at a keyboard. Questions about the file itself need no answer.

    MUTANT: "not sure" refused by the file (not offered) -- the run never gets past the first answers."""
    table, patients = lane._encounters(tmp_path / "batch")
    result, said = _unattended(["twin", f"{table}"])
    rounds = 0
    while result.verdict == results.REFUSED and rounds < 4:
        rounds += 1
        assert _answer_every_open(_questions_path(table)) > 0, said[-3000:]
        result, said = _unattended(["twin", f"{table}", "--replace", "--answers", f"{_questions_path(table)}"])
    assert result.verdict in (results.NO_MISS, results.MISSED), said[-3000:]
    names = sorted(one.name for one in _folder(table).iterdir())
    for ending in ("-profile.json", "-profile.txt", "-questions.json", "-twin.csv", "-twin-report.txt"):
        assert f"encounters{ending}" in names, names
    assert _open_column_questions(_questions_path(table)) == []
    twin = flow._column(_folder(table) / "encounters-twin.csv", "patient_nbr")
    assert not set(twin) & patients
    # ...and once every answer stands in the file, the next run asks and refuses nothing.
    again, said = _unattended(["twin", f"{table}", "--replace"])
    assert again.verdict in (results.NO_MISS, results.MISSED), said[-3000:]


def test_answers_that_raise_new_questions_write_the_questions_file_again_and_nothing_else(tmp_path: pathlib.Path) -> None:
    """The person question of the encounters extract answered `identifier` in the file (the patient), every other
    question answered: the patient named raises questions the first run could not put (the code columns named as
    keys are then read as codes); the run writes the questions file again -- every answer given kept under
    'answered_before', the new questions open -- and nothing else, and says which questions are new.

    MUTANT: such a run writing nothing (the new questions could then be answered at a keyboard alone)."""
    table, _patients = lane._encounters(tmp_path / "new")
    _unattended(["twin", f"{table}"])
    path = _questions_path(table)

    def patient_first(entry: "dict[str, object]") -> str:
        if entry["column"] == "patient_nbr":
            return asking.ANSWER_IDENTIFIER
        return _careful(entry)

    _answer_every_open(path, patient_first)
    result, said = _unattended(["twin", f"{table}", "--replace", "--answers", f"{path}"])
    if result.verdict != results.REFUSED:
        pytest.skip("the answers raised no new question on this table")
    assert sorted(one.name for one in _folder(table).iterdir()) == ["encounters-questions.json"]
    document = json.loads(path.read_text(encoding="utf-8"))
    kept = {f"{entry['column']}": f"{entry['your_answer']}" for entry in document["answered_before"]}
    assert kept.get("patient_nbr") == asking.ANSWER_IDENTIFIER, kept
    assert _open_column_questions(path)
    assert "YOUR ANSWERS RAISED" in said


def test_a_plain_text_answers_file_answers_not_sure_too(tmp_path: pathlib.Path) -> None:
    """Lines `column = answer` in a text file answer the questions of the file beside the table, "not sure" among
    them; a column the text leaves out is still unanswered, and the run is refused naming it."""
    table, _patients = lane._encounters(tmp_path / "text")
    _unattended(["twin", f"{table}"])
    document = json.loads(_questions_path(table).read_text(encoding="utf-8"))
    lines = [
        f"{entry['column']} = {_careful(entry)}"
        for entry in _column_entries(document)
        if _blank(entry) and entry["column"] != "time_in_hospital" and "column" in entry
    ]
    assert any(line.endswith("= not sure") for line in lines), lines
    text = tmp_path / "answers.txt"
    text.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    result, said = _unattended(["twin", f"{table}", "--replace", "--answers", f"{text}"])
    assert result.verdict == results.REFUSED, said[-3000:]
    assert "'time_in_hospital'" in said
    assert not (_folder(table) / "encounters-profile.json").exists()


@pytest.mark.parametrize("name", [one.name for one in health_zoo.TABLES])
def test_every_zoo_export_answered_in_the_file_runs_unattended_and_stays_answered(tmp_path: pathlib.Path, name: str) -> None:
    """GENERATED over the health zoo's every export (`health_zoo.TABLES`, read from the suite, so an export added later
    is swept): nobody at the keyboard, the first run writes the questions file alone where the export raises a question
    about a column; the person answers every one in the file as a careful person does (`_careful`: "not sure" where
    offered, else the reading it stands on), rounds of the file until the twin is made, never a keyboard; and the
    questions file then holds every question about a column answered, so the next run -- another seed, a batch job --
    goes to the end with nothing refused. Closes the class over every question kind the zoo raises, whatever its
    family (an answer that declares nothing stays beside its question: `asking.offered_key`).

    MUTANT: the answers handed back not written again beside a question put again (`echoed` dropped) -- a later run
    refused for a question the person answered."""
    one = next(table for table in health_zoo.TABLES if table.name == name)
    header, body = one.build(3000, 1)
    table = tmp_path / f"{name}{one.suffix}"
    table.write_bytes(one.write(header, body))
    result, said = _unattended(["twin", f"{table}"])
    rounds = 0
    while result.verdict == results.REFUSED and _questions_path(table).is_file() and rounds < 5:
        rounds += 1
        if not _answer_every_open(_questions_path(table)):
            break
        result, said = _unattended(["twin", f"{table}", "--replace"])
    if result.verdict == results.REFUSED and "NEED A PERSON" not in said and "NOT ANSWERED" not in said:
        pytest.skip(f"{name}: refused for another reason at 3,000 rows ({said[-300:]!r})")
    assert result.verdict in (results.NO_MISS, results.MISSED), said[-3000:]
    assert _open_column_questions(_questions_path(table)) == []
    again, said_again = _unattended(["twin", f"{table}", "--replace", "--seed", "2"])
    assert again.verdict in (results.NO_MISS, results.MISSED), said_again[-3000:]


def test_a_text_line_changes_an_answer_given_in_place(tmp_path: pathlib.Path) -> None:
    """An answer already in the questions file -- `not sure` beside the encounter number -- is changed by a line of a
    plain-text answers file, as a kept answer is (it was blank, and a blank was open, until this lane): the line
    `encounter_id = identifier` is taken, the column declared an ID number.

    MUTANT: answers given in place left out of the text route's questions (`contract._answers_written_as_lines`) --
    "names no question", refused."""
    table, _patients = lane._encounters(tmp_path / "change")
    _unattended(["twin", f"{table}"])
    path = _questions_path(table)
    _answer_every_open(path)
    document = json.loads(path.read_text(encoding="utf-8"))
    assert {f"{entry['column']}": f"{entry['your_answer']}" for entry in document["asked"]}["encounter_id"] == "not sure"
    text = tmp_path / "answers.txt"
    text.write_text("encounter_id = identifier\n", encoding="utf-8", newline="\n")
    result, said = _unattended(["twin", f"{table}", "--replace", "--answers", f"{text}"])
    assert "Line 1 of your answers file" not in said and "no open question" not in _words(said), said[-2000:]
    if result.verdict == results.REFUSED:
        assert "NEED A PERSON" in said or "RAISED" in said, said[-2000:]
    else:
        kept = json.loads(path.read_text(encoding="utf-8"))["answered_before"]
        assert {f"{entry['column']}": f"{entry['your_answer']}" for entry in kept}.get("encounter_id") == "identifier"


# -- AT THE KEYBOARD: EVERY TYPED ANSWER IS WRITTEN INTO THE FILE -----------------------------------------------------


def _at_the_keyboard(table: pathlib.Path, plan: "dict[str, str]") -> "tuple[results.Result, str, flow._Planned]":
    """`synthtwin twin` at the planned keyboard (`flow._Planned`), the owner's rule on."""
    typed = flow._Planned(plan, _folder(table))
    screen: "list[tuple[str, str]]" = []
    result = cli.run(["twin", f"{table}"], screen=screen, ask=typed, questions_need_a_person=True)
    return result, "".join(text for _stream, text in screen), typed


def test_a_keyboard_run_writes_every_answer_into_the_file_so_it_runs_unattended_later(tmp_path: pathlib.Path) -> None:
    """Every prompt answered as a careful person does at the keyboard -- the lists' [1], the number columns' [1],
    "not sure" where a column may be an ID number --: the questions file written holds no question about a column
    left blank, each [1] of a list written as its reading and each "not sure" as "not sure"; handed back with nobody at
    the keyboard (`synthtwin twin --replace`), the twin is made again with nothing asked, from the same description.

    MUTANT: the lists' [1] written as nothing (release 40k) -- the unattended run is refused for questions the person
    answered."""
    table, _patients = lane._encounters(tmp_path / "keys")
    result, said, typed = _at_the_keyboard(table, {})
    assert result.verdict in (results.NO_MISS, results.MISSED), said[-3000:]
    assert _open_column_questions(_questions_path(table)) == []
    described = (_folder(table) / "encounters-profile.json").read_bytes()
    again, said_again = _unattended(["twin", f"{table}", "--replace"])
    assert again.verdict in (results.NO_MISS, results.MISSED), said_again[-3000:]
    assert (_folder(table) / "encounters-profile.json").read_bytes() == described


@pytest.mark.parametrize("name", ["patients", "perioperative", "labs", "claims", "surveys", "us_vitals"])
def test_every_list_answered_at_the_keyboard_is_written_into_the_file(tmp_path: pathlib.Path, name: str) -> None:
    """GENERATED over health zoo exports whose round puts the lists -- COLUMNS THAT MAY NAME A PERSON, A PLACE OR A
    DATE, AGES OVER 89, NUMBERS THAT MAY BE DATES OF PEOPLE, COLUMNS WITH RARE VALUES, the number columns -- every prompt
    answered as a careful person does (each list's [1], "not sure" where a column may be an ID number): the questions
    file written holds no question about a column blank, each list's [1] written as `not sure`; handed back with nobody
    at the keyboard it makes the same description, nothing asked.

    MUTANT: the lists' [1] written as nothing (`cli._the_rest_not_sure` returning the named alone) -- the unattended run
    refused for questions the person answered."""
    one = next(table for table in health_zoo.TABLES if table.name == name)
    header, body = one.build(3000, 1)
    table = tmp_path / f"{name}{one.suffix}"
    table.write_bytes(one.write(header, body))
    result, said, typed = _at_the_keyboard(table, {})
    if result.verdict == results.REFUSED and not _questions_path(table).is_file():
        pytest.skip(f"{name}: refused at 3,000 rows ({said[-300:]!r})")
    assert result.verdict in (results.NO_MISS, results.MISSED), said[-3000:]
    assert _open_column_questions(_questions_path(table)) == [], typed.heads
    described = (_folder(table) / f"{name}-profile.json").read_bytes()
    again, said_again = _unattended(["twin", f"{table}", "--replace"])
    assert again.verdict in (results.NO_MISS, results.MISSED), said_again[-3000:]
    assert (_folder(table) / f"{name}-profile.json").read_bytes() == described


def test_the_twins_two_lines_answer_at_a_keyboard_or_with_nobody_there(tmp_path: pathlib.Path) -> None:
    """A first run with nobody at the keyboard ends with two lines: the first, typed at a keyboard, puts each question
    the questions file holds unanswered on the screen and makes the twin (its folder's own file handed in with
    `--answers`); the second, once the file is answered, makes it with nobody there (`--replace` alone).

    MUTANT: the twin's end teaching the command with `--replace` alone for the keyboard too -- at a keyboard that line
    hands the folder's file back with nobody asked, and is refused again."""
    table, _patients = lane._encounters(tmp_path / "lines")
    result, said = _unattended(["twin", f"{table}"])
    assert result.verdict == results.REFUSED
    end = said[said.rindex("Only the questions file was written"):]
    first = re.search(r"run:\n  (synthtwin twin .+)\n", end)
    second = re.search(r"with nobody there:\n  (synthtwin twin .+)", end)
    assert first is not None and second is not None, end
    assert "--answers" in first.group(1) and "--replace" in first.group(1), first.group(1)
    assert "--answers" not in second.group(1) and "--replace" in second.group(1), second.group(1)
    typed = flow._Planned({}, _folder(table))
    screen: "list[tuple[str, str]]" = []
    words = first.group(1).split()[1:]
    at_the_keyboard = cli.run(words, screen=screen, ask=typed, questions_need_a_person=True)
    shown = "".join(text for _stream, text in screen)
    assert at_the_keyboard.verdict in (results.NO_MISS, results.MISSED), shown[-3000:]
    assert typed.heads, shown[-2000:]
    assert _open_column_questions(_questions_path(table)) == []


def test_the_number_columns_one_is_written_as_each_columns_own_reading(tmp_path: pathlib.Path) -> None:
    """[1] at NUMBER COLUMNS: MEASUREMENTS OR CODES? is written as each listed column's own reading (`measurement`), so
    the file holds that question answered, as the screen did.

    MUTANT: `cli._put_the_checklist_prompt` returning only the columns typed -- `time_in_hospital` blank in the file."""
    table, _patients = lane._encounters(tmp_path / "list")
    result, said, typed = _at_the_keyboard(table, {})
    assert result.verdict in (results.NO_MISS, results.MISSED), said[-3000:]
    document = json.loads(_questions_path(table).read_text(encoding="utf-8"))
    kept = {f"{entry['column']}": f"{entry['your_answer']}" for entry in document["answered_before"]}
    assert kept.get("time_in_hospital") == asking.ANSWER_MEASUREMENT, kept


class _EndsAfterTheFiles(list):  # type: ignore[type-arg]
    """A keyboard typing what Enter did at every prompt before the files are written, then ending input at the first
    question after them ("... MORE QUESTION(S)")."""

    def __init__(self, screen: "list[tuple[str, str]]") -> None:
        super().__init__([""] * 60)
        self.screen = screen

    def __getitem__(self, place):  # type: ignore[no-untyped-def]
        if not isinstance(place, int):
            return super().__getitem__(place)
        if "MORE QUESTION(S)" in "".join(text for _stream, text in self.screen):
            return None
        return keyboard.as_enter_did()


def test_ctrl_d_in_a_round_after_the_files_stops_the_run_with_the_questions_unanswered(tmp_path: pathlib.Path) -> None:
    """`synthtwin profile` at the keyboard, its rounds after the files: the end of input at a question after the files
    stops the run there, refused -- the files written before stand, nothing more is made, no next command to build the
    twin is taught -- and the questions left are listed with how to answer them (release 40k went on, every question
    left keeping its cautious reading).

    MUTANT: `cli._profile_rounds` going on after the end of input -- verdict no-miss."""
    table, _patients = lane._encounters(tmp_path / "rounds")
    screen: "list[tuple[str, str]]" = []
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(cli, "_PROFILE_ONE_ROUND", False)
        result = cli.run(
            ["profile", f"{table}"], screen=screen, ask=_EndsAfterTheFiles(screen), questions_need_a_person=True
        )
    said = "".join(text for _stream, text in screen)
    assert (table.parent / "encounters-questions.json").is_file(), said[-3000:]
    assert result.verdict == results.REFUSED, said[-3000:]
    words = _words(said)
    assert "the files written above stand" in words
    assert "synthtwin generate" not in words.split("You ended the questions here")[-1]


# -- THE RULES THAT ANSWERED WITHOUT ASKING ---------------------------------------------------------------------------


def test_nobody_at_the_keyboard_takes_no_patient_by_its_name(tmp_path: pathlib.Path) -> None:
    """Ruling Q1 is gone: a column whose name says the patient, with the floor's people and no other column's person
    question open, is NOT taken as the patient with nobody at the keyboard (release 40k took it); its question is put
    in the questions file, open, and the run writes nothing else.

    MUTANT: `cli._the_patient_unasked` put back -- "SO THE PATIENT WAS TAKEN BY ITS NAME", the files written."""
    draw = random.Random(53)
    folder = tmp_path / "q1"
    folder.mkdir()
    table = folder / "encounters.csv"
    patients = lane._keys(2400, 1.4, 29)
    with open(table, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["patient_nbr", "origin_group", "time_in_hospital"])
        for place in range(2400):
            writer.writerow([patients[place], draw.choice(("Caucasian", "AfricanAmerican", "Hispanic", "Other")),
                             f"{draw.randint(1, 14)}"])
    result, said = _unattended(["twin", f"{table}"])
    assert result.verdict == results.REFUSED, said[-3000:]
    assert "TAKEN BY ITS NAME" not in said
    assert not hasattr(cli, "_the_patient_unasked")
    document = json.loads(_questions_path(table).read_text(encoding="utf-8"))
    assert "patient_nbr" in [entry["column"] for entry in document["asked"]]
    assert sorted(one.name for one in _folder(table).iterdir()) == ["encounters-questions.json"]


def test_a_money_column_whose_values_read_as_dates_is_asked_not_decided(tmp_path: pathlib.Path) -> None:
    """Decision 5 is gone: the cohort's `cost`, whose five-figure values read as day counts, is put on the list
    NUMBERS THAT MAY BE DATES OF PEOPLE at the keyboard and its name typed there keeps its values -- no rule keeps them
    unasked (release 40k kept them, said on the last screen alone).

    MUTANT: `cli._decided_in_the_round` answering a money column `no` again -- the list never shows."""
    table = flow._cohort(tmp_path / "money")
    result, said, typed = _at_the_keyboard(table, {"NUMBERS THAT MAY BE DATES OF PEOPLE": "cost"})
    assert result.verdict in (results.NO_MISS, results.MISSED), said[-3000:]
    assert [one for one in typed.heads if "NUMBERS THAT MAY BE DATES OF PEOPLE" in one], typed.heads
    assert "because its name says money" not in _words(said)
    real = flow._numbers(table, "cost")
    twin = flow._numbers(_folder(table) / "cohort-twin.csv", "cost")
    assert abs(sum(twin) / len(twin) - sum(real) / len(real)) < 0.05 * (sum(real) / len(real))


def test_decision_3_is_stated_beside_its_columns_and_confirmed_by_the_typed_one(tmp_path: pathlib.Path) -> None:
    """Decision 3 stays, a stated rule the person confirms: the cohort's `ward` (12 values, its name saying no key or
    person) is listed as read as categories on the number columns' screen, whose [1] says it keeps them so, and the
    [1] typed is written into the questions file (`keep` beside the column), so the file runs unattended later."""
    table = flow._cohort(tmp_path / "ward")
    result, said, typed = _at_the_keyboard(table, {"NUMBER COLUMNS": "1"})
    assert result.verdict in (results.NO_MISS, results.MISSED), said[-3000:]
    screen = _words(flow._section(said, [one for one in typed.heads if "NUMBER COLUMNS" in one][0]))
    assert "read as categories" in screen and "ward" in screen
    assert "each column read as categories" in screen
    assert _open_column_questions(_questions_path(table)) == []


def test_a_declared_repeating_key_is_not_taken_as_the_person_by_its_name(tmp_path: pathlib.Path) -> None:
    """Lane GRa's optional rule read a repeating key typed `--identifier` whose name says the person as the person,
    putting no question; under the owner's rule the question who each row is about stands in the questions file, and
    with nobody at the keyboard the run writes that file alone -- answered there, the key's name typed, it runs on.

    MUTANT: the by-name reading kept under the rule (`cli._persons_settled`) -- no subject question, the twin made."""
    table = lane._questionnaires(tmp_path / "key")
    result, said = _unattended(["twin", f"{table}", "--identifier", "patient_key"])
    assert result.verdict == results.REFUSED, said[-3000:]
    assert f"'{asking.ROWS_PER_PERSON}'" in said
    document = json.loads(_questions_path(table).read_text(encoding="utf-8"))
    subject = document[asking.BETWEEN_COLUMNS][asking.ROWS_PER_PERSON]
    assert _blank(subject)

    def the_key(entry: "dict[str, object]") -> str:
        return "patient_key" if "column" not in entry else _careful(entry)

    _answer_every_open(_questions_path(table), the_key)
    again, said = _unattended(["twin", f"{table}", "--identifier", "patient_key", "--replace"])
    if again.verdict == results.REFUSED:
        _answer_every_open(_questions_path(table))
        again, said = _unattended(["twin", f"{table}", "--identifier", "patient_key", "--replace"])
    assert again.verdict in (results.NO_MISS, results.MISSED), said[-3000:]
    described = json.loads((_folder(table) / "visits-profile.json").read_text(encoding="utf-8"))
    assert described["settings"]["person_columns"] == ["patient_key"]


# -- RULING 2: AN OPEN ID-NUMBER QUESTION BESIDE A NAMED PATIENT COUNTS NOBODY ----------------------------------------


_DIAGNOSES = [f"{chr(65 + code % 20)}{10 + code % 89:02d}.{code % 10}" for code in range(40)]


def _claims_of(folder: pathlib.Path, shape: str, rows: int = 2400) -> "tuple[pathlib.Path, dict[str, set[str]], str]":
    """Claims of three shapes, each a beneficiary on about two rows, ID-number columns beside it, and one column whose
    value few of an ID column's numbers hold though many patients do (the ``shape``'s witness, returned with the
    real values of the ID columns):

    - `inpatient`: CMS SynPUF's inpatient claims, small (lane FIX-A1's builder): a claim number a row, an attending
      physician's number (120 physicians), the diagnosis `Z99.8` written by the first physician alone;
    - `carrier`: two provider numbers (attending and operating), a claim date and a procedure code `P900` the first
      operating provider alone writes;
    - `pharmacy`: a prescription number a row, a prescriber's number (90 prescribers) and a drug code `D7777` the first
      prescriber alone writes, with the days of supply."""
    if shape == "inpatient":
        table, real = fixa1._claims(folder)
        return table, real, "dx1"
    draw = random.Random(7 if shape == "carrier" else 11)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{shape}.csv"
    people = [f"B{80000 + draw.randrange(1500) * 13:07d}" for _row in range(rows)]
    real: "dict[str, set[str]]" = {}
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        if shape == "carrier":
            attending = [f"{draw.randrange(10**9, 10**10)}" for _one in range(110)]
            operating = [f"{draw.randrange(10**9, 10**10)}" for _one in range(80)]
            real = {"clm_id": set(), "at_npi": set(), "op_npi": set()}
            writer.writerow(["bene_key", "clm_id", "at_npi", "op_npi", "clm_dt", "proc", "pmt_amt"])
            for place in range(rows):
                which = draw.randrange(len(operating))
                row = [
                    people[place], f"{770001234567 + place * 41}", attending[draw.randrange(len(attending))],
                    operating[which], f"2009-{1 + draw.randrange(12):02d}-{1 + draw.randrange(28):02d}",
                    "P900" if which == 0 else draw.choice(_DIAGNOSES), f"{round(draw.lognormvariate(6.0, 0.5), 2)}",
                ]
                writer.writerow(row)
                real["clm_id"].add(row[1])
                real["at_npi"].add(row[2])
                real["op_npi"].add(row[3])
            return path, real, "proc"
        prescribers = [f"{draw.randrange(10**9, 10**10)}" for _one in range(90)]
        real = {"rx_id": set(), "presc_npi": set()}
        writer.writerow(["bene_key", "rx_id", "presc_npi", "drug", "days_supply"])
        for place in range(rows):
            which = draw.randrange(len(prescribers))
            row = [
                people[place], f"{9100000000 + place * 7}", prescribers[which],
                "D7777" if which == 0 else draw.choice(_DIAGNOSES), f"{draw.choice((30, 60, 90))}",
            ]
            writer.writerow(row)
            real["rx_id"].add(row[1])
            real["presc_npi"].add(row[2])
        return path, real, "drug"


def _ids_not_sure(ids: "tuple[str, ...]") -> "typing.Callable[[dict[str, object]], str]":
    """The answers of a person who names no ID column's role: "not sure" for each ID-number column (kept hidden, its
    question open on purpose), the careful answer elsewhere."""

    def choose(entry: "dict[str, object]") -> str:
        name = f"{entry['column']}" if "column" in entry else ""
        if name in ids and asking.ANSWER_NOT_SURE in _offered(entry):
            return asking.ANSWER_NOT_SURE
        return _careful(entry)

    return choose


def _described_unattended(
    table: pathlib.Path, typed: "list[str]", choose: "typing.Callable[[dict[str, object]], str]"
) -> "tuple[results.Result, str]":
    """The batch use to its end: the first run, then the questions file answered with ``choose`` and handed back until
    the twin is made (at most four rounds); ``typed`` the options typed on every line."""
    result, said = _unattended(["twin", f"{table}", *typed])
    rounds = 0
    while result.verdict == results.REFUSED and rounds < 4:
        rounds += 1
        assert _answer_every_open(_questions_path(table), choose) > 0, said[-3000:]
        result, said = _unattended(["twin", f"{table}", *typed, "--replace", "--answers", f"{_questions_path(table)}"])
    return result, said


@pytest.mark.parametrize("shape", ["inpatient", "carrier", "pharmacy"])
def test_an_open_id_number_question_beside_the_named_patient_makes_no_column_counted_in_its_numbers(
    tmp_path: pathlib.Path, shape: str
) -> None:
    """Claims of three shapes, the beneficiary typed as the patient (`--person bene_key`), every ID-number column
    answered "not sure" in the questions file: the witness column -- a diagnosis, a procedure or a drug code many
    patients hold that one physician, provider or prescriber alone writes -- is described as codes, its witness value
    named in the description and written in the twin (release 40k counted it in the physicians' numbers too and made
    the whole column up); and, HIPAA first, every ID-number column stays hidden: no real value of one in the
    description, the summary, the questions file or the twin.

    MUTANT: ruling 2 taken out (`cli._counts_nobody_beside_the_patient` false) -- the witness column made up whole."""
    table, real, witness = _claims_of(tmp_path / shape, shape)
    ids = tuple(sorted(real))
    result, said = _described_unattended(table, ["--person", "bene_key"], _ids_not_sure(ids))
    assert result.verdict in (results.NO_MISS, results.MISSED), said[-3000:]
    folder = _folder(table)
    document = json.loads((folder / f"{table.stem}-profile.json").read_text(encoding="utf-8"))
    roles = {f"{block['name']}": f"{block['role']}" for block in document["columns"]}
    for name in ids:
        assert roles[name] == taxonomy.ROLE_IDENTIFIER, (name, roles)
    assert roles[witness] != taxonomy.ROLE_IDENTIFIER, roles
    witness_value = {"dx1": "Z99.8", "proc": "P900", "drug": "D7777"}[witness]
    blocks = {f"{block['name']}": block for block in document["columns"]}
    assert witness_value in json.dumps(blocks[witness]), witness
    assert witness_value in flow._column(folder / f"{table.stem}-twin.csv", witness)
    written = said
    for ending in ("-profile.json", "-profile.txt", "-questions.json", "-twin.csv", "-twin-report.txt"):
        written += (folder / f"{table.stem}{ending}").read_text(encoding="utf-8")
    tokens = set(re.split(r"[\s,\"':;()\[\]{}]+", written))
    for name in ids:
        assert not tokens & real[name], name
    twin = folder / f"{table.stem}-twin.csv"
    for name in ids:
        assert not set(flow._column(twin, name)) & real[name], name


def test_an_open_id_number_question_with_no_patient_named_still_counts_its_numbers(tmp_path: pathlib.Path) -> None:
    """Ruling 2 reaches only a table whose patient is named: the same inpatient claims with no column named the
    patient ("not sure" at who each row is about, and at every ID-number column) still count the open physician's
    number as possible people -- HIPAA first, the witness diagnosis one physician alone writes is never named in the
    description (counted with the rare ones), as release 40k did; named in the description beside a named patient."""
    table, real, witness = _claims_of(tmp_path / "unnamed", "inpatient")
    ids = tuple(sorted(real)) + ("bene_key",)
    result, said = _described_unattended(table, [], _ids_not_sure(ids))
    assert result.verdict in (results.NO_MISS, results.MISSED), said[-3000:]
    document = json.loads((_folder(table) / "claims-profile.json").read_text(encoding="utf-8"))
    blocks = {f"{block['name']}": block for block in document["columns"]}
    assert "Z99.8" not in json.dumps(blocks[witness]), witness
    twin = _folder(table) / "claims-twin.csv"
    for name in real:
        assert not set(flow._column(twin, name)) & real[name], name
