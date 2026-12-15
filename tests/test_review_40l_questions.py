"""The outside review of landing 40l, items 1 to 4: the questions a person must answer, and the options typed against them.

Each case is red on the merged head `a416f0d8`'s code and green with its fix; each fix is red on its own mutant.

1. AN ANSWER TO ONE QUESTION CLOSED ANOTHER OF THE SAME COLUMN (lane FIXD1's gate, `cli._column_questions_open`):
   the gate matched an answer by its column and its word, so the `no` a column's age question kept under
   `answered_before` answered the question about its values that read as dates, put on the next round and blank in
   the file the run wrote -- the run went on and wrote the description with that question unanswered. Now a question
   is answered only where the file the run writes shows an answer beside THAT question (`cli._answered_shown`, by
   `asking.offered_key`).
2. A TYPED DATE COUNT TOOK BACK A WRITTEN `not sure` (P4-D606, `asking.typed_against_answered`): a question offering
   measurements, date counts, codes and ID numbers, answered `not sure` -- the numbers held --, and
   `--date-count patient_no seconds-since-1970` typed beside the file: the question's `not sure` decides no family,
   so the typed count passed as no disagreement and the column was read as dates. Any other answer the same question
   offers, typed, now disagrees with the answer it holds.
3. `--person` TOOK BACK THE SUBJECT QUESTION'S ANSWER: the file answered "who is each row about?" `one row each` and
   the command line typed `--person pid`; the reader compared no typed person with that answer. It does now.
4. A BLANK BESIDE A KEY BLOCK'S OWN QUESTION WROTE THE QUESTIONS FILE AGAIN (`cli._blank_in` read `asked`, the
   checklist and the subject question alone): a long table's measurement asked on its own, left blank in the file
   handed back, was taken for a question the answers raised. Now such a file is refused and nothing is written
   (`cli._measured_blank_in`).

Every table is invented at run time. Counts and keys only.
"""

from __future__ import annotations

import csv
import io
import json
import pathlib
import random

import pytest

import test_key_block_questions as key_blocks
from synthtwin import asking, cli, contract, parsing, results


def _run(argv: "list[str]", rule: bool = True) -> "tuple[results.Result, str]":
    """One command with nobody at the keyboard, the owner's rule on unless ``rule`` is False; its result and screen."""
    screen: "list[tuple[str, str]]" = []
    result = cli.run(argv, screen=screen, ask=None, small_tables_refused=True, questions_need_a_person=rule)
    return result, "".join(text for _stream, text in screen)


def _files(folder: pathlib.Path) -> "dict[str, bytes]":
    return {path.name: path.read_bytes() for path in sorted(folder.iterdir()) if path.is_file()}


def _offers(entry: "dict[str, object]") -> "list[str]":
    choices = entry["answers_you_can_give"]
    assert isinstance(choices, list)
    return [f"{choice['answer']}" for choice in choices]


def _answer_blanks(questions: pathlib.Path, plan: "dict[str, str]", subject: str = "") -> int:
    """Write beside every blank question about a column the answer ``plan`` gives its column (else `measurement`, else
    the question's first answer), and ``subject`` at the subject question where it is put; the count written."""
    document = json.loads(questions.read_text(encoding="utf-8"))
    written = 0
    for section, entry in contract.answer_entries(document):
        if section not in ("asked", "checklist") or f"{entry.get('your_answer') or ''}".strip():
            continue
        offered = _offers(entry)
        wanted = plan.get(f"{entry['column']}", "")
        entry["your_answer"] = wanted if wanted in offered else (
            asking.ANSWER_MEASUREMENT if asking.ANSWER_MEASUREMENT in offered else offered[0])
        written += 1
    chained = document.get(asking.BETWEEN_COLUMNS)
    put = chained.get(asking.ROWS_PER_PERSON) if isinstance(chained, dict) else None
    if subject and isinstance(put, dict) and not f"{put.get('your_answer') or ''}".strip():
        put["your_answer"] = subject
        written += 1
    questions.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8", newline="\n")
    return written


# -- item 1: an answer is the answer of the question it was given to ------------------------------------------------


def _ages_beside_day_counts(folder: pathlib.Path) -> pathlib.Path:
    """20,000 rows: ages from 18 to 99 (some past 89), one row in two hundred a day count of a date (40,000 to 46,000,
    which read as dates beside the ages), and a pulse."""
    draw = random.Random(5)
    folder.mkdir(parents=True, exist_ok=True)
    table = folder / "visits.csv"
    with open(table, "w", encoding="utf-8", newline="") as handle:
        handle.write("age,pulse\n")
        for row in range(20000):
            value = f"{draw.randint(18, 99)}" if row % 200 else f"{draw.randint(40000, 46000)}"
            handle.write(f"{value},{draw.randint(50, 110)}\n")
    return table


def test_an_answer_kept_for_another_question_of_the_column_answers_none(tmp_path: pathlib.Path) -> None:
    """Nobody at the keyboard: the age question answered `no` in the file, the question about the column's values
    that read as dates put on the next round is open, and the run writes the questions file alone with that question
    listed -- no description; answered `no` too, the run goes to the end.

    RED on `a416f0d8`: the kept `no` matched the new question by its column and its word, and the description was
    written with the question blank. MUTANT: the gate reading the handed-back file's answers by column and word."""
    table = _ages_beside_day_counts(tmp_path / "ages")
    questions = table.parent / "visits-questions.json"
    first, said = _run(["profile", f"{table}"])
    assert first.verdict == results.REFUSED, said[-1500:]
    plan = {"age": asking.ANSWER_KEEP, "pulse": asking.ANSWER_MEASUREMENT}
    for _round in range(2):
        _answer_blanks(questions, {**plan, "age": asking.ANSWER_SAFE_HARBOR_NO if _round else asking.ANSWER_KEEP},
                       asking.ANSWER_ONE_ROW_EACH)
        again, said = _run(["profile", f"{table}", "--answers", f"{questions}"])
        assert again.verdict == results.REFUSED, said[-1500:]
    document = json.loads(questions.read_text(encoding="utf-8"))
    dated = [entry for section, entry in contract.answer_entries(document)
             if section == "asked" and asking.SAFE_HARBOR_DATES_SEEN in f"{entry['what_synthtwin_saw']}"]
    assert len(dated) == 1 and not f"{dated[0]['your_answer']}".strip()
    kept = [entry for entry in document[asking.ANSWERED_BEFORE] if entry["column"] == "age"]
    assert asking.ANSWER_SAFE_HARBOR_NO in [entry["your_answer"] for entry in kept]
    assert "MORE QUESTION(S) ABOUT YOUR COLUMNS" in said and "'age'" in said
    assert not (table.parent / "visits-profile.json").exists()
    # ...answered in its turn, the run goes to the end with nobody at the keyboard.
    assert _answer_blanks(questions, {"age": asking.ANSWER_SAFE_HARBOR_NO}) == 1
    last, said = _run(["profile", f"{table}", "--answers", f"{questions}"])
    assert last.verdict == results.NO_MISS, said[-1500:]
    assert (table.parent / "visits-profile.json").is_file()


def test_the_gate_reads_each_answer_by_the_question_it_answers() -> None:
    """The file a run writes shows the kept `no` of a column's age question beside no other question of the column:
    `cli._answered_shown` reads it so, and the question about values that read as dates stays open."""
    ages = asking._safe_harbor_question("age", "continuous", asking.BECAUSE_SAFE_HARBOR_AGES)
    dated = asking._safe_harbor_question("age", "continuous", asking.BECAUSE_SAFE_HARBOR_DATED_VALUES)
    record = results.Asked(
        results.SECTION_ASKED, 1, "age", "continuous", dated.reason, dated.shape, dated.taken,
        tuple(results.Offer(choice.answer, "", "") for choice in dated.choices), False, "age",
    )
    kept_no = [{
        "column": "age", "what_synthtwin_saw": ages.shape, "read_as_now": asking.ANSWER_SAFE_HARBOR_NO,
        "answers_you_can_give": [{"answer": choice.answer, "means": ""} for choice in ages.choices],
        "your_answer": asking.ANSWER_SAFE_HARBOR_NO,
    }]
    written = asking.questions_document_of("t.csv", (record,), answered=kept_no)
    assert cli._column_questions_open([record], (), (), cli._answered_shown(written)) == [record]
    written["asked"][0]["your_answer"] = asking.ANSWER_SAFE_HARBOR_NO  # type: ignore[index]
    assert cli._column_questions_open([record], (), (), cli._answered_shown(written)) == []


# -- item 2: a typed answer the same question offers disagrees with its `not sure` ------------------------------------


def _ten_figure_numbers(folder: pathlib.Path) -> pathlib.Path:
    """20,000 rows: a patient number of ten figures (1,000 of them, twenty rows each, which read as seconds counted
    from 1960 or 1970 too) and a pulse."""
    draw = random.Random(3)
    folder.mkdir(parents=True, exist_ok=True)
    table = folder / "stamps.csv"
    with open(table, "w", encoding="utf-8", newline="") as handle:
        handle.write("patient_no,pulse\n")
        for row in range(20000):
            handle.write(f"{1600000000 + 37 * (row % 1000)},{draw.randint(50, 110)}\n")
    return table


def test_a_typed_date_count_against_not_sure_is_refused(tmp_path: pathlib.Path) -> None:
    """`not sure` written at the question that offers measurements, date counts, codes and ID numbers, then
    `--date-count patient_no seconds-since-1970` typed beside the file: refused, nothing written, the patient number
    still held as ID numbers.

    RED on `a416f0d8`: no disagreement found, the column described as dates. MUTANT: an answer the question offers
    not read as a disagreement (`offered_here` False)."""
    table = _ten_figure_numbers(tmp_path / "numbers")
    first, said = _run(["profile", f"{table}"], rule=False)
    assert first.verdict == results.NO_MISS, said[-1500:]
    questions = table.parent / "stamps-questions.json"
    document = json.loads(questions.read_text(encoding="utf-8"))
    asked = [entry for section, entry in contract.answer_entries(document)
             if section == "asked" and entry["column"] == "patient_no"]
    assert len(asked) == 1 and "seconds-since-1970" in _offers(asked[0])
    asked[0]["your_answer"] = asking.ANSWER_NOT_SURE
    questions.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8", newline="\n")
    second, said = _run(["profile", f"{table}", "--answers", f"{questions}"], rule=False)
    assert second.verdict == results.NO_MISS, said[-1500:]
    before = _files(table.parent)
    typed, said = _run(["profile", f"{table}", "--answers", f"{questions}",
                        "--date-count", "patient_no", "seconds-since-1970"], rule=False)
    assert typed.verdict == results.UNUSABLE, said[-1500:]
    words = " ".join(said.split())
    assert "'patient_no': the file says 'not sure', the command line types --date-count patient_no seconds-since-1970" in words
    assert _files(table.parent) == before
    blocks = json.loads((table.parent / "stamps-profile.json").read_text(encoding="utf-8"))["columns"]
    assert [block["role"] for block in blocks if block["name"] == "patient_no"] == ["identifier"]


def test_the_reader_sets_every_offered_answer_against_not_sure() -> None:
    """`asking.typed_against_answered` on a hand-made file: each answer the question offers but its own, typed,
    disagrees with `not sure` -- a date count among them --; an answer it does not offer, of no family it decides,
    does not."""
    offered = ("measurement", "seconds-since-1960", "seconds-since-1970", "code", "identifier", "not sure")
    document = {"asked": [{
        "column": "patient_no", "read_as_now": "identifier", "your_answer": "not sure",
        "answers_you_can_give": [{"answer": word, "means": word} for word in offered],
    }]}
    for word in offered[:5]:
        assert asking.typed_against_answered(document, (("patient_no", word),)) == (("patient_no", word, "not sure"),)
    assert asking.typed_against_answered(document, (("patient_no", "not sure"),)) == ()
    assert asking.typed_against_answered(document, (("patient_no", asking.ANSWER_TWELVE_HOUR),)) == ()


# -- item 3: `--person` against the subject question's answer --------------------------------------------------------


def _repeating_keys(folder: pathlib.Path) -> pathlib.Path:
    """20,000 rows: a key `pid` of 1,000 values, twenty rows each, a pulse and a ward."""
    draw = random.Random(3)
    folder.mkdir(parents=True, exist_ok=True)
    table = folder / "visits.csv"
    with open(table, "w", encoding="utf-8", newline="") as handle:
        handle.write("pid,pulse,ward\n")
        for row in range(20000):
            handle.write(f"P{100000 + row % 1000},{draw.randint(50, 110)},{draw.choice(['north', 'south'])}\n")
    return table


@pytest.mark.parametrize("subject", [asking.ANSWER_ONE_ROW_EACH, asking.ANSWER_NOT_SURE, "pid"])
def test_person_typed_against_the_subject_answer(tmp_path: pathlib.Path, subject: str) -> None:
    """The subject question (who is each row about?) answered in the file, then `--person pid` typed beside it:
    refused with nothing written where the answer names no column or another (`one row each`, `not sure`); run where
    it names `pid` itself.

    RED on `a416f0d8` for `one row each` and `not sure`: the typed person was taken over the answer. MUTANT: the
    typed persons not read (`typed_against_answered` given none)."""
    table = _repeating_keys(tmp_path / "keys")
    first, said = _run(["profile", f"{table}", "--identifier", "pid"])
    assert first.verdict == results.REFUSED, said[-1500:]
    questions = table.parent / "visits-questions.json"
    assert _answer_blanks(questions, {"pulse": asking.ANSWER_MEASUREMENT}, subject) >= 1
    handed = table.parent / "handed.json"
    handed.write_bytes(questions.read_bytes())
    before = _files(table.parent)
    typed, said = _run(["profile", f"{table}", "--identifier", "pid", "--person", "pid", "--answers", f"{handed}"])
    words = " ".join(said.split())
    if subject == "pid":
        assert typed.verdict == results.NO_MISS, said[-1500:]
        assert "disagree (" not in words
        return
    assert typed.verdict == results.UNUSABLE, said[-1500:]
    assert f"'pid': the file says '{subject}', the command line types --person pid" in words
    assert _files(table.parent) == before


def test_the_reader_sets_a_typed_person_against_the_files_readings() -> None:
    """`asking.typed_against_answered` on hand-made files: a typed person beside the subject question's other answers
    and beside the person question's kept reading that the column is a record number; nothing where none is kept."""
    def chained(answer: str, records: "list[str]") -> "dict[str, object]":
        return {asking.BETWEEN_COLUMNS: {
            asking.ROWS_PER_PERSON: {"your_answer": answer},
            asking.COLUMNS_SAID: {"person": [], asking.ANSWER_RECORD: records},
        }}

    assert asking.typed_against_answered(chained(asking.ANSWER_ONE_ROW_EACH, []), (), ("pid",)) == (
        ("pid", asking.TYPED_PERSON, asking.ANSWER_ONE_ROW_EACH),)
    assert asking.typed_against_answered(chained("visit", []), (), ("pid",)) == (("pid", asking.TYPED_PERSON, "visit"),)
    assert asking.typed_against_answered(chained("pid", []), (), ("pid",)) == ()
    assert asking.typed_against_answered(chained("", ["pid"]), (), ("pid",)) == (
        ("pid", asking.TYPED_PERSON, asking.ANSWER_RECORD),)
    assert asking.typed_against_answered(chained("", []), (), ("pid",)) == ()
    assert asking.typed_against_answered({}, (), ("pid",)) == ()


# -- item 4: a blank beside a key block's own question writes nothing ------------------------------------------------


def test_a_blank_measurement_question_handed_back_writes_nothing(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A long table whose key blocks are each put their own question (lane IN-4c), the patient typed: the questions
    file handed back with one block's question blank -- every other answered -- is refused under ... ARE NOT
    ANSWERED, the file handed in byte for byte, no description written.

    RED on `a416f0d8`: the blank read as a question the answers raised, and the questions file written again. Below
    the table floor for speed (1,000 rows and 100 people here, as lane FIXD1's own file lowers them). MUTANT: the
    measurements left blank unread (`cli._measured_blank_in` reading none)."""
    monkeypatch.setattr(parsing, "TABLE_ROW_FLOOR", 1000)
    monkeypatch.setattr(parsing, "TABLE_PEOPLE_FLOOR", 100)
    header, rows = key_blocks.long_table(people=300)
    folder = tmp_path / "long"
    folder.mkdir()
    table = folder / "long.csv"
    text = io.StringIO()
    writer = csv.writer(text, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    table.write_text(text.getvalue(), encoding="utf-8", newline="\n")
    first, said = _run(["profile", f"{table}", "--person", "person_id"])
    assert first.verdict == results.REFUSED, said[-1500:]
    questions = folder / "long-questions.json"
    document = json.loads(questions.read_text(encoding="utf-8"))
    measured = document[asking.MEASUREMENTS_ASKED][asking.MEASUREMENTS_ENTRIES]
    assert sorted(entry["measurement"] for entry in measured) == ["press", "salt"]
    for section, entry in contract.answer_entries(document):
        if section == "asked" and entry["column"] == key_blocks.VALUE:
            entry["your_answer"] = asking.ANSWER_KEYED
    for entry in measured:
        if entry["measurement"] == "press":
            entry["your_answer"] = asking.ANSWER_MEASUREMENT
    questions.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8", newline="\n")
    before = _files(folder)
    again, said = _run(["profile", f"{table}", "--person", "person_id", "--answers", f"{questions}"])
    assert again.verdict == results.REFUSED, said[-1500:]
    assert "ARE NOT ANSWERED" in said and "MORE QUESTION(S)" not in said
    assert "'salt'" in said
    assert _files(folder) == before
