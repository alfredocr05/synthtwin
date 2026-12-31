"""How the file is read is asked first and alone at the keyboard, and every question about a column after it (plan P4-D746).

THE FAULT, in version 0.1.0 as in the first joined 0.1.1: a report saved
with a title line, or a comment line, above its column names had no way to
a twin at the keyboard. The one round asked about `column_1`, asked who
each row is about, and put among them the question which row the column
names are in; answered "the first row holds them", the table has other
names than those just answered about, and the run refused the two answers
together (`errors.answers_change_the_reading_and_name_columns`): nothing
written, and the same end every time, for `twin` and for `profile`.

Now the questions about how the file is read -- which row holds the names,
the character between the columns, the rows under the names -- are put
before a column is named. An answer that changes the reading reads the
table again, and the columns are asked about by the names the table has;
one that leaves the reading as it was reads nothing twice. The last screen
offers that question by its number. A table that raises none of them is
asked what it was asked before, by the same screens.

On a sheet of a workbook both answers were taken of the title's own row,
in 0.1.0 too: its text became the name of a column, or a record. They are
taken of the row under it now, as on a text file. A record with one cell
filled has a title's shape: it stays a record where its text says so.

Four cautions are said once a run while the table is opened: the private
folder on a network drive, the table or the output folder on one, the other
sheets of a workbook, a workbook of another kind than .xlsx. At the
keyboard nobody read them, in 0.1.0 too, and the result held none: the
description made before the questions was dropped with them. They stand on
the screen before the first question now, each once, and in the result. So
does what the start-of-run check says of this computer's memory and of the
hours a long run takes, dropped there in the same way.

Every table is made here by seeded neutral code. Each guarded behaviour is
red on the mistake its docstring names; what was red on the program before
the repair says so.
"""

from __future__ import annotations

import json
import pathlib
import random
import shutil
import zipfile

import excel_kinds
import fixtures
import pytest
import workbooks

import keyboard
import keyboard_answers_measures as measures
from synthtwin import asking, cli, errors, reading, results, sizing, taxonomy

ROWS = 400
FIRST = "HOW YOUR FILE IS READ"
LAST = "BEFORE ANYTHING IS WRITTEN"
# A report of words alone, whose row of names nothing in the file tells from a record, and measurements.
REPORT = ("report_no", "site", "arm")
WEIGHTS = ("record_no", "site", "weight")
TITLE = "Reports of the study by site and arm"


@pytest.fixture(autouse=True)
def _the_one_round_as_typed(monkeypatch: pytest.MonkeyPatch) -> None:
    """The round a typed command puts, for `profile` too (the suite's conftest turns it off there)."""
    monkeypatch.setattr(cli, "_PROFILE_ONE_ROUND", True)


def _rows(report: bool = False) -> "list[str]":
    """Records whose first column holds a number of six figures, once each: a column the round always asks about.

    With ``report``, a letter stands before it and every other column holds
    words, so no column of numbers tells the row of names from a record.
    """
    draw = random.Random(746)
    numbers = draw.sample(range(100000, 999999), ROWS)
    sites = ("north", "south", "east")
    if report:
        return [f"R{one},{draw.choice(sites)},{draw.choice(('usual care', 'new care'))}" for one in numbers]
    return [f"{one},{draw.choice(sites)},{draw.gauss(74, 13):.1f}" for one in numbers]


def _table(folder: pathlib.Path, kind: str) -> pathlib.Path:
    """One table for each question about how the file is read, each with a column question beside it."""
    names = ",".join(WEIGHTS)
    if kind == "title":
        lines = [TITLE, "", ",".join(REPORT)] + _rows(True)
    elif kind == "comment":
        lines = ["# exported for the study", ",".join(REPORT)] + _rows(True)
    elif kind == "units":
        lines = [names, ",,kg"] + _rows()
    elif kind == "survey":
        lines = [
            names, '"Record number","Which site, main?","Weight in kg"',
            '"{""ImportId"":""_recordId""}","{""ImportId"":""QID1""}","{""ImportId"":""QID2""}"',
        ] + _rows()
    elif kind in ("plain", "sheet"):
        lines = [names] + _rows()
    else:
        assert kind == "two ways"
        draw = random.Random(747)
        numbers = draw.sample(range(100000, 999999), ROWS)
        lines = ["record_no,measure|low|high"] + [f"{one},{100 + at % 4}|90|110" for at, one in enumerate(numbers)]
    folder.mkdir(parents=True, exist_ok=True)
    if kind == "sheet":
        return _sheet(folder / "sheet.xlsx", [TITLE, ",".join(REPORT)] + _rows(True))
    return fixtures.write(folder, f"{kind.replace(' ', '_')}.csv", "\n".join(lines) + "\n")


def _sheet(target: pathlib.Path, lines: "list[str]", frozen: int = 0, autofilter: str = "") -> pathlib.Path:
    """The lines of a report as a workbook of one sheet of text cells, a title or a comment one cell of its own row; ``frozen`` rows held at its top, ``autofilter`` the cells of its filter."""
    strings: "list[str]" = []
    body: "list[tuple[int, list[str]]]" = []
    for at, line in enumerate(lines, start=1):
        row: "list[str]" = []
        for place, cell in enumerate(one for one in line.split(",") if one):
            row += [workbooks.cell(f"{'ABC'[place]}{at}", f"{len(strings)}", "s")]
            strings += [cell]
        body += [(at, row)]
    target.write_bytes(workbooks.package([
        ("[Content_Types].xml", workbooks._content_types(1, True, False, False)),
        ("_rels/.rels", workbooks._root_rels()),
        ("xl/workbook.xml", workbooks._workbook([("Data", "")])),
        ("xl/_rels/workbook.xml.rels", workbooks._workbook_rels(1, True)),
        ("xl/styles.xml", workbooks._styles()),
        ("xl/sharedStrings.xml", workbooks._shared_strings(strings)),
        ("xl/worksheets/sheet1.xml", workbooks.sheet(body, dimension=f"A1:C{len(body)}", frozen=frozen, autofilter=autofilter)),
    ]))
    return target


class Person(list):  # type: ignore[type-arg]
    """Somebody at the keyboard: ``about_file`` the words answered to the questions about the file, one after another; ``at_last`` what is typed at the last screen; every other prompt answered as synthtwin's reading stands (`keyboard.as_enter_did`).

    ``seen`` is one entry a prompt, in order: its heading, the answers it
    offered and whether any file of the run stood on disk.
    """

    def __init__(self, folder: pathlib.Path, about_file: "list[str | None]", at_last: "list[str | None] | None" = None) -> None:
        super().__init__([""] * 80)
        self.folder = folder
        self.about_file = list(about_file)
        self.at_last = list(at_last) if at_last is not None else [cli._GO_ON]
        self.seen: "list[tuple[str, tuple[str, ...], bool]]" = []

    def __getitem__(self, place):  # type: ignore[no-untyped-def]
        session = cli._current()
        assert session is not None
        offered = {answer: key for key, answer in session.offered_now}
        written = [one for one in self.folder.rglob("*") if one.is_file() and "-profile" in one.name]
        self.seen += [(session.heading_now, tuple(offered), bool(written))]
        if about_the_file(self.seen[len(self.seen) - 1]):
            word = self.about_file.pop(0)
            return offered[word] if word in offered else word
        if session.heading_now == LAST:
            return self.at_last.pop(0)
        return keyboard.as_enter_did()


def about_the_file(prompt: "tuple[str, tuple[str, ...], bool]") -> bool:
    """Whether a prompt asks how the file is read, by the answers it offers."""
    words = (asking.ANSWER_FIRST_ROW_NAMES, asking.ANSWER_DATA, *asking.ANSWER_DELIMITERS)
    return any(answer in words for answer in prompt[1])


def _typed(
    command: str, table: pathlib.Path, about_file: "list[str | None]", at_last: "list[str | None] | None" = None,
    *options: str,
) -> "tuple[results.Result, str, Person]":
    person = Person(table.parent, about_file, at_last)
    screen: "list[tuple[str, str]]" = []
    result = cli.run([command, f"{table}", *options], screen=screen, ask=person)
    return result, "".join(text for _stream, text in screen), person


def _described(table: pathlib.Path) -> "dict[str, object]":
    found = sorted(table.parent.rglob(f"{table.stem}-profile.json"))
    assert len(found) == 1, found
    document = json.loads(found[0].read_text(encoding="utf-8"))
    assert isinstance(document, dict)
    return document


def _names(document: "dict[str, object]") -> "tuple[str, ...]":
    columns = document["columns"]
    assert isinstance(columns, list)
    return tuple(one["name"] for one in columns)


def _written(table: pathlib.Path) -> str:
    """Every text of the files the run wrote beside the table, a workbook's own files unpacked."""
    texts: "list[str]" = []
    for one in sorted(table.parent.rglob("*")):
        if one == table or not one.is_file():
            continue
        if one.suffix == ".xlsx":
            with zipfile.ZipFile(one) as packed:
                texts += [packed.read(name).decode("utf-8") for name in packed.namelist()]
            continue
        texts += [one.read_text(encoding="utf-8")]
    return "\n".join(texts)


def _questions(table: pathlib.Path) -> "dict[str, object]":
    found = sorted(table.parent.rglob(f"{table.stem}-questions.json"))
    assert len(found) == 1, found
    document = json.loads(found[0].read_text(encoding="utf-8"))
    assert isinstance(document, dict)
    return document


# -- the fault: a line above the column names ------------------------------------------------------------------------


@pytest.mark.parametrize("command", ["twin", "profile"])
@pytest.mark.parametrize("kind", ["title", "comment"])
def test_a_line_above_the_names_gets_its_twin_at_the_keyboard(tmp_path: pathlib.Path, command: str, kind: str) -> None:
    """The first row answered as the names: the run ends with its files, and every column is asked about and described by its own name.

    RED before the repair: `column_1` asked about first, then the first row,
    and the run refused the two answers together, nothing written.
    MUTANT: `_the_file_questions_put` answering True at once -- the same end.
    """
    table = _table(tmp_path, kind)
    result, said, person = _typed(command, table, [asking.ANSWER_FIRST_ROW_NAMES])
    assert result.verdict in (results.NO_MISS, results.MISSED), said[-2500:]
    asked = [about_the_file(one) for one in person.seen]
    assert asked[0] and not any(asked[1:]), person.seen
    assert not any(files for _heading, _offered, files in person.seen), "a file stood on disk while a question was open"
    assert "column_1" not in said[said.index("QUESTION 1: "):].split("this summary")[0].replace(
        "columns are named column_1, column_2 and so on", ""
    ).replace("columns are named\n           column_1, column_2 and so on", ""), "a column asked about by a made-up name"
    assert _names(_described(table)) == REPORT
    assert TITLE not in _written(table)
    if command == "twin":
        twins = sorted(table.parent.rglob(f"{table.stem}-twin.csv"))
        assert len(twins) == 1
        assert ",".join(REPORT) in twins[0].read_text(encoding="utf-8")


@pytest.mark.parametrize(("answer", "names", "rows"), [
    (asking.ANSWER_FIRST_ROW_NAMES, REPORT, ROWS),
    (asking.ANSWER_FIRST_ROW_DATA, ("column_1", "column_2", "column_3"), ROWS + 1),
])
def test_a_titled_sheet_gets_its_twin_at_the_keyboard(
    tmp_path: pathlib.Path, answer: str, names: "tuple[str, ...]", rows: int
) -> None:
    """The same report saved as a workbook, its title in the row above the names: its columns by their own names, or all its rows as records, and the title's words in no file under either answer."""
    table = _table(tmp_path, "sheet")
    result, said, person = _typed("twin", table, [answer])
    assert result.verdict in (results.NO_MISS, results.MISSED), said[-2500:]
    asked = [about_the_file(one) for one in person.seen]
    assert asked[0] and not any(asked[1:]), person.seen
    document = _described(table)
    assert _names(document) == names and document["n_rows"] == rows
    assert document["source"]["workbook"]["rows_above_header"] == 1  # type: ignore[index]
    assert len(sorted(table.parent.rglob(f"{table.stem}-twin.xlsx"))) == 1
    assert TITLE not in _written(table)


@pytest.mark.parametrize("above", [
    (TITLE,), (TITLE, ""), (TITLE, "Written on the last day"), ("# exported for the study",),
])
def test_what_is_said_of_a_sheet_s_first_row_is_said_of_the_row_under_its_title(
    tmp_path: pathlib.Path, above: "tuple[str, ...]"
) -> None:
    """`--first-row names` and `--first-row data` typed, as the two answers give them: the table begins at the row under the title or the comment, and the rows above it are counted.

    RED before the repair, and in version 0.1.0: the title's text the name
    of the first column over a row of names kept as a record, or itself a
    record. MUTANTS in `reading._read_workbook_table`: `names_on_top`
    handed over as it was; `from_header` asked of a checked file alone.
    """
    table = _sheet(tmp_path / "sheet.xlsx", [*above, ",".join(REPORT), *_rows(True)])
    standing = reading.read_table(f"{table}")
    assert standing.first_row_seen == reading.UNDER_FURNITURE, "premise: the sheet raises the question"
    named = reading.read_table(f"{table}", reading.FIRST_ROW_NAMES)
    assert tuple(named.column_names) == REPORT and named.n_rows == ROWS
    record = reading.read_table(f"{table}", reading.FIRST_ROW_DATA)
    assert record.columns == standing.columns and record.n_rows == standing.n_rows == ROWS + 1
    for read in (standing, named, record):
        assert read.sheet is not None and read.sheet.rows_above == len(above)


@pytest.mark.parametrize(("above", "outside", "nothing"), [
    (("not obtained",), 0, ("not obtained",)),
    (("#N/A",), 0, ()),
    (("see chart",) * 5, 0, ()),
    (("\u30ab\u30eb\u30c6 \u53c2\u7167",) * 2, 0, ()),
    ((TITLE,), 1, ()),
    ((TITLE, "asked by phone"), 1, ()),
    (("- - -", TITLE, "- - -", "\u2014 \u2014", "\u2014 \u2014", "# by site", "# by site"), 7, ()),
])
def test_a_first_record_with_one_cell_filled_is_kept_and_a_title_is_not(
    tmp_path: pathlib.Path, above: "tuple[str, ...]", outside: int, nothing: "tuple[str, ...]"
) -> None:
    """A sheet without names, said to hold records from its first row: a row of one cell above the full records is a record where its text is a word for no value (``nothing``, those declared) or stands again in its column, and a title, a comment or a drawn line else.

    `validate` finds the same rows by the description's count of the rows
    above. RED before the repair: every such row was taken for a title,
    however many stood there, and neither answer kept them; version 0.1.0
    kept them. MUTANTS: `reading._with_its_first_records` handing back the
    sheet it was given, or asking the built-in words alone;
    `workbook.texts_alone_above` taking a text that stands once for a
    value; `workbook._comment_or_drawn_line` finding no comment, no drawn
    line, or a drawn line in words of a script without capitals.
    """
    records = _rows(True)
    records[40] = "asked by phone"
    table = _sheet(tmp_path / "sheet.xlsx", [*above, *records])
    declared = [word for one in nothing for word in ("--missing-value", one)]
    typed = cli.run(["profile", f"{table}", "--first-row", "data", *declared], screen=[])
    assert typed.verdict == results.NO_MISS, typed.refusal
    document = _described(table)
    assert document["n_rows"] == ROWS + len(above) - outside
    assert document["source"]["workbook"]["rows_above_header"] == outside  # type: ignore[index]
    checked = cli.run(["validate", f"{tmp_path / 'sheet-profile.json'}", "--twin", f"{table}"], screen=[])
    assert checked.verdict == results.NO_MISS, checked.refusal
    assert TITLE not in _written(table)
    settings = taxonomy.Settings(declared_missing_values=nothing)
    standing = reading.read_table(f"{table}", missing_under=settings)
    said = reading.read_table(f"{table}", reading.FIRST_ROW_DATA, missing_under=settings)
    assert standing.columns == said.columns and standing.n_rows == document["n_rows"], "the answer `first-record` changes no row"
    counted = reading.read_table(
        f"{table}", reading.FIRST_ROW_DATA, reading.REFUSALS_NAME_POSITIONS, published_header=len(above) + 1,
    )
    assert counted.n_rows == ROWS, "a description that counts those rows above the table is checked by its own count"


@pytest.mark.parametrize(("frozen", "autofilter"), [(0, ""), (1, ""), (2, ""), (3, ""), (0, "A2:C40")])
@pytest.mark.parametrize("above", [("not obtained",), ("see chart",) * 2])
def test_frozen_rows_and_a_filter_cost_a_sheet_of_records_none(
    tmp_path: pathlib.Path, above: "tuple[str, ...]", frozen: int, autofilter: str
) -> None:
    """A sheet without names whose first record holds one cell, said to hold records from its first row: every record is kept however many rows are frozen and wherever the filter begins.

    RED before: two frozen rows, or a filter over the second, marked the
    first full record as a header, and the record above it was left out.
    MUTANT: `workbook._settled_header_row` asking the sheet's mark first.
    """
    table = _sheet(tmp_path / "sheet.xlsx", [*above, *_rows(True)], frozen, autofilter)
    settings = taxonomy.Settings(declared_missing_values=("not obtained",))
    said = reading.read_table(f"{table}", reading.FIRST_ROW_DATA, missing_under=settings)
    assert said.n_rows == ROWS + len(above)
    declared = ["--missing-value", "not obtained"]
    typed = cli.run(["profile", f"{table}", "--first-row", "data", *declared], screen=[])
    assert typed.verdict == results.NO_MISS, typed.refusal
    assert _described(table)["n_rows"] == ROWS + len(above)
    checked = cli.run(["validate", f"{tmp_path / 'sheet-profile.json'}", "--twin", f"{table}"], screen=[])
    assert checked.verdict == results.NO_MISS, checked.refusal


def test_a_sheet_whose_first_row_names_one_column_keeps_that_name(tmp_path: pathlib.Path) -> None:
    """`report number` alone in the first row, over records of three words: said to hold the names, that row holds them, the others left blank as every reader names them (plan P4-D174), and no value of the first record names a column.

    MUTANT: the row under it taken as the names whatever it reads as.
    """
    table = _sheet(tmp_path / "sheet.xlsx", ["report number", *_rows(True)])
    named = reading.read_table(f"{table}", reading.FIRST_ROW_NAMES)
    assert named.column_names == ["report number", "Unnamed: 1", "Unnamed: 2"]
    assert named.n_rows == ROWS


@pytest.mark.parametrize("kind", ["title", "comment"])
def test_the_keyboard_writes_what_two_runs_with_the_file_write(tmp_path: pathlib.Path, kind: str) -> None:
    """The description of the keyboard's one run is, byte for byte, the one the questions file gives in two: the first row answered alone, then the columns under their own names.

    MUTANT: `_read_as_answered` handing back what it was given -- the second
    reading takes the first row as a record again, and the names stay made up.
    """
    typed = _table(tmp_path / "typed", kind)
    result, said, _person = _typed("profile", typed, [asking.ANSWER_FIRST_ROW_NAMES])
    assert result.verdict == results.NO_MISS, said[-2500:]
    by_file = _table(tmp_path / "file", kind)
    questions = by_file.parent / f"{by_file.stem}-questions.json"
    assert cli.run(["profile", f"{by_file}"], screen=[]).verdict == results.NO_MISS
    document = json.loads(questions.read_text(encoding="utf-8"))
    document["about_your_file"][0]["your_answer"] = asking.ANSWER_FIRST_ROW_NAMES
    questions.write_text(json.dumps(document), encoding="utf-8", newline="\n")
    assert cli.run(["profile", f"{by_file}", "--answers", f"{questions}"], screen=[]).verdict == results.NO_MISS
    # ...and the columns, answered as the keyboard answered them, in the file that run wrote.
    kept = {
        entry["column"]: entry["your_answer"]
        for entry in _questions(typed)["answered_before"]  # type: ignore[attr-defined]
    }
    document = json.loads(questions.read_text(encoding="utf-8"))
    assert [entry["column"] for entry in document["asked"]] == ["report_no"]
    document["asked"][0]["your_answer"] = kept["report_no"]
    document["between_columns"]["rows_per_person"]["your_answer"] = (
        _questions(typed)["between_columns"]["rows_per_person"]["your_answer"]  # type: ignore[index]
    )
    questions.write_text(json.dumps(document), encoding="utf-8", newline="\n")
    assert cli.run(["profile", f"{by_file}", "--answers", f"{questions}"], screen=[]).verdict == results.NO_MISS
    assert typed.read_bytes() == by_file.read_bytes()
    assert (typed.parent / f"{typed.stem}-profile.json").read_bytes() == (
        by_file.parent / f"{by_file.stem}-profile.json"
    ).read_bytes()
    assert _questions(typed) == _questions(by_file)


def _to_repeat(said: str) -> "list[str]":
    """The words the screen says to add to the command, as this computer's shell reads them."""
    return measures.shell_words(said[said.rindex("TO REPEAT THIS RUN WITHOUT THE QUESTIONS, add:"):].split("\n")[1])


@pytest.mark.parametrize(("kind", "answer", "first"), [
    ("title", asking.ANSWER_FIRST_ROW_NAMES, ("--first-row", "names")),
    ("comment", asking.ANSWER_FIRST_ROW_NAMES, ("--first-row", "names")),
    ("sheet", asking.ANSWER_FIRST_ROW_NAMES, ("--first-row", "names")),
    ("title", asking.ANSWER_FIRST_ROW_DATA, ("--first-row", "data")),
    ("two ways", "vertical-bar", ("--delimiter", "|")),
    ("units", asking.ANSWER_UNITS_ROW, ()),
    ("units", asking.ANSWER_DATA, ()),
])
def test_the_line_that_repeats_the_run_says_how_the_file_is_read(
    tmp_path: pathlib.Path, kind: str, answer: str, first: "tuple[str, ...]"
) -> None:
    """`profile` ends with the words that repeat the run without the questions: typed after the command, with nobody at the keyboard, they give the same description byte for byte. The columns they name are those of the table read as it was answered, so that answer is among them, and first; what the rows under the names are is kept by the questions file the line names.

    RED before it was among them: `--identifier report_no` alone was refused,
    the table read again without its names. Found by K-HZ-31, which types the
    line of every table.
    MUTANTS: `_how_the_file_was_answered` handing back nothing; without the
    character between the columns; the rows under the names not said.
    """
    table = _table(tmp_path, kind)
    result, said, _person = _typed("profile", table, [answer])
    assert result.verdict == results.NO_MISS, said[-2500:]
    described = table.parent / f"{table.stem}-profile.json"
    written = described.read_bytes()
    words = _to_repeat(said)
    if first:
        assert tuple(words[:2]) == first
    else:
        assert words[len(words) - 2:] == ["--answers", f"{table.parent / (table.stem + '-questions.json')}"]
    screen: "list[tuple[str, str]]" = []
    again = cli.run(["profile", f"{table}", *words, "--replace"], screen=screen)
    assert again.verdict == results.NO_MISS, "".join(text for _stream, text in screen)[-2500:]
    assert described.read_bytes() == written


def test_the_line_stands_where_the_file_s_question_is_the_only_one_answered(tmp_path: pathlib.Path) -> None:
    """A title over two columns of words, and nothing said of them: the line holds what was said of the first row, alone.

    MUTANT: the line put only where a column was answered -- the command
    typed again would ask that question again, and nothing said why.
    """
    table = fixtures.write(tmp_path, "words.csv", "\n".join([TITLE, "site,arm"] + [one.split(",", 1)[1] for one in _rows(True)]) + "\n")
    result, said, person = _typed("profile", table, [asking.ANSWER_FIRST_ROW_NAMES])
    assert result.verdict == results.NO_MISS, said[-2500:]
    assert not [one for one in person.seen[1:] if "ID NUMBERS" in one[0]], "premise: no column is asked about"
    assert _to_repeat(said) == ["--first-row", "names"]


# -- an answer that leaves the reading as it was ---------------------------------------------------------------------


def _readings(monkeypatch: pytest.MonkeyPatch) -> "list[str]":
    """Each reading of a table from here on, by the first row it was asked for."""
    seen: "list[str]" = []
    shipped = reading.read_table

    def watched(path: str, first_row: str = "auto", *given: object, **named: object) -> object:
        seen.append(first_row)
        return shipped(path, first_row, *given, **named)  # type: ignore[arg-type]

    monkeypatch.setattr(reading, "read_table", watched)
    return seen


def test_the_reading_kept_is_read_once_before_the_columns_are_asked(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The first row answered as a record, which is how the table was read: nothing is read again for it, and the question is not put again.

    Counted beside a table without the question, which reads as often: once
    before its questions, once for the last screen, once for the files.
    MUTANT: `_the_file_questions_put` beginning again after any answer --
    one reading more.
    """
    seen = _readings(monkeypatch)
    plain = _table(tmp_path / "plain", "plain")
    assert _typed("profile", plain, [])[0].verdict == results.NO_MISS
    without = len(seen)
    table = _table(tmp_path / "title", "title")
    result, said, person = _typed("profile", table, [asking.ANSWER_FIRST_ROW_DATA])
    assert result.verdict == results.NO_MISS, said[-2500:]
    assert len(seen) - without == without
    assert seen[without] == "auto" and set(seen[without + 1 :]) == {"data"}
    assert sum(about_the_file(one) for one in person.seen) == 1
    assert _names(_described(table)) == ("column_1", "column_2", "column_3")
    kept = _questions(table)
    assert kept["about_your_file"] == []
    assert (asking.FIRST_ROW_SUBJECT, asking.ANSWER_FIRST_ROW_DATA) in [
        (one["column"], one["your_answer"]) for one in kept["answered_before"]  # type: ignore[attr-defined]
    ]


def test_an_answer_that_changes_the_reading_costs_one_reading_more(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The table is read once more, by the answer, before a column is asked about: never twice more."""
    seen = _readings(monkeypatch)
    assert _typed("profile", _table(tmp_path / "plain", "plain"), [])[0].verdict == results.NO_MISS
    without = len(seen)
    assert _typed("profile", _table(tmp_path / "title", "title"), [asking.ANSWER_FIRST_ROW_NAMES])[0].verdict == results.NO_MISS
    assert len(seen) - without == without + 1
    assert seen[without] == "auto" and set(seen[without + 1 :]) == {"names"}


# -- the last screen -------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("command", ["twin", "profile"])
def test_the_answer_is_changed_by_its_number_at_the_last_screen(tmp_path: pathlib.Path, command: str) -> None:
    """[1] at the last screen puts the question about the file again; another answer asks every question about the columns again, under the names the table then has.

    MUTANT: `_file_prompt_again` answering True whatever is typed -- the
    description keeps the names given up.
    """
    table = _table(tmp_path, "title")
    result, said, person = _typed(
        command, table, [asking.ANSWER_FIRST_ROW_DATA, asking.ANSWER_FIRST_ROW_NAMES], ["1", cli._GO_ON]
    )
    assert result.verdict in (results.NO_MISS, results.MISSED), said[-2500:]
    heads = [heading for heading, _offered, _files in person.seen]
    assert heads.count(LAST) == 2
    assert sum(about_the_file(one) for one in person.seen) == 2
    between = heads[: heads.index(LAST)]
    after = heads[heads.index(LAST) + 2 : -1]
    assert between[1:] == after, "the columns were not asked again"
    assert "another answer there synthtwin reads your table again" in " ".join(said.split())
    assert "by your answer: the first row of the file holds the column names" in " ".join(said.split())
    assert _names(_described(table)) == REPORT
    written = _questions(table)
    assert "column_1" not in json.dumps(written["answered_before"])


def test_the_same_answer_at_the_last_screen_changes_nothing(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The question about the file put again and answered as before: the last screen comes back, and nothing is read or asked again."""
    seen = _readings(monkeypatch)
    names = asking.ANSWER_FIRST_ROW_NAMES
    first = _typed("profile", _table(tmp_path / "one", "title"), [names])
    once = len(seen)
    second = _typed("profile", _table(tmp_path / "two", "title"), [names, names], ["1", cli._GO_ON])
    assert first[0].verdict == second[0].verdict == results.NO_MISS
    assert len(seen) - once == once
    assert len(second[2].seen) == len(first[2].seen) + 2
    kept = [sorted(where.rglob("*-profile.json"))[0].read_bytes() for where in (tmp_path / "one", tmp_path / "two")]
    assert kept[0] == kept[1]


# -- the others of that family ---------------------------------------------------------------------------------------


@pytest.mark.parametrize(("kind", "answer", "rows"), [
    ("units", asking.ANSWER_UNITS_ROW, ROWS),
    ("survey", asking.ANSWER_METADATA_ROWS, ROWS),
    ("units", asking.ANSWER_DATA, ROWS + 1),
    ("survey", asking.ANSWER_DATA, ROWS + 2),
])
def test_the_rows_under_the_names_are_asked_before_the_columns(
    tmp_path: pathlib.Path, kind: str, answer: str, rows: int
) -> None:
    """A units row and a survey's two rows under the names: asked first, and the columns read with or without them after it -- taken out, the weights are asked about and read as the weights of a table that never had such a row.

    MUTANT: `_with_the_file_answers` leaving the rows under the names out --
    the answer is given and the table is read as before.
    """
    table = _table(tmp_path, kind)
    result, said, person = _typed("profile", table, [answer])
    assert result.verdict == results.NO_MISS, said[-2500:]
    assert [about_the_file(one) for one in person.seen].index(True) == 0
    assert sum(about_the_file(one) for one in person.seen) == 1
    document = _described(table)
    assert _names(document) == WEIGHTS
    assert document["n_rows"] == rows
    if rows == ROWS:
        plain = _table(tmp_path / "plain", "plain")
        # ...the same records under another name, which this computer's record of earlier descriptions asks about.
        beside, said, without = _typed("profile", plain, [], None, "--name", kind, "--replace-description")
        assert beside.verdict == results.NO_MISS, said[-2500:]
        assert [one[0] for one in person.seen[1:]] == [
            one[0].replace("QUESTION 2 OF 2", "QUESTION 3 OF 3").replace("QUESTION 1 OF 2", "QUESTION 2 OF 3")
            for one in without.seen
        ]
        assert document["columns"] == _described(plain)["columns"]


def test_the_character_between_the_columns_is_asked_before_the_columns(tmp_path: pathlib.Path) -> None:
    """A file that reads equally well under two characters: the other one answered, the columns are those it gives, and both are asked about by their names there.

    MUTANT: `_read_as_answered` leaving the character out.
    """
    table = _table(tmp_path, "two ways")
    _result, _said, person = _typed("profile", table, [None])
    offered = [word for word in person.seen[0][1] if word in asking.ANSWER_DELIMITERS]
    assert len(offered) == 2, "premise: the table reads two ways"
    described = {}
    for word in offered:
        other = _table(tmp_path / word, "two ways")
        result, said, typed = _typed("profile", other, [word])
        assert result.verdict == results.NO_MISS, said[-2500:]
        assert sum(about_the_file(one) for one in typed.seen) == 1
        described[word] = _names(_described(other))
        alone = _table(tmp_path / f"{word}-option", "two ways")
        assert cli.run(
            ["profile", f"{alone}", "--delimiter", asking.ANSWER_DELIMITERS[word]], screen=[]
        ).verdict == results.NO_MISS
        assert described[word] == _names(_described(alone))
    assert described[offered[0]] != described[offered[1]]


# -- the cautions said while the table is opened ---------------------------------------------------------------------

# In the order said: where the private folder and the table lie; what the workbook holds beside the table; its kind.
CAUTIONS = (
    results.CAUTION_RECORD_ON_A_NETWORK_DRIVE,
    results.CAUTION_DATA_ON_A_NETWORK_DRIVE,
    results.CAUTION_SHEETS_NOT_DESCRIBED,
    results.CAUTION_FILE_KIND,
)
THEIR_FUNCTIONS = ("_record_place_said", "_data_place_said", "_sheets_said", "_kind_said")


def _cautioned(folder: pathlib.Path, monkeypatch: pytest.MonkeyPatch, kind: str) -> pathlib.Path:
    """A table all four are said of: the second sheet of an Excel 97-2003 workbook, notes on the first, its folder and the private folder on network drives.

    The drives are pretended, alike on every computer: how one is found has
    its own tests (`tests/test_record_on_a_network_drive.py`).
    """
    lines = ([TITLE, ",".join(REPORT)] if kind == "title" else [",".join(WEIGHTS)]) + _rows(kind == "title")
    rows = [[float(one) if one.replace(".", "").isdigit() else one for one in line.split(",")] for line in lines]
    table = folder / "book.xls"
    table.write_bytes(excel_kinds.write_xls([
        excel_kinds.Sheet("Notes", [["Extract notes"], ["One row a report."]]),
        excel_kinds.Sheet("Data", rows),
    ]))
    monkeypatch.setattr(
        cli, "_record_on_a_network_drive", lambda: ("/work/private", "it lies on a network drive", False)
    )
    monkeypatch.setattr(
        cli, "_data_on_a_network_drive", lambda *_given: [("table", "N:\\work\\book.xls", "\\\\server\\share")]
    )
    return table


def _cleared(table: pathlib.Path) -> None:
    """Everything the run before wrote beside the table taken away."""
    for one in sorted(table.parent.iterdir()):
        if one.is_dir():
            shutil.rmtree(one)
        elif one != table:
            one.unlink()


def _of_the_opening(result: results.Result) -> "list[results.Caution]":
    """The four as the result holds them, in its order."""
    return [one for one in result.warnings if one.key in CAUTIONS]


def _answers_for(kind: str) -> "list[str | None]":
    return [asking.ANSWER_FIRST_ROW_NAMES] if kind == "title" else []


@pytest.mark.parametrize("command", ["twin", "profile"])
@pytest.mark.parametrize("kind", ["plain", "title"])
def test_the_cautions_of_the_opening_are_read_before_the_first_question(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, command: str, kind: str
) -> None:
    """Each of the four stands on the screen once, before anything is asked, and in the result with the words it has with nobody at the keyboard; so on the sheet with a title too, whose first answer begins the run again.

    RED before the repair, and on version 0.1.0: none of them on the screen
    or in the result, for `twin` and for `profile`.
    MUTANTS, each for each of the four: said by `_warn` in place of
    `_caution_at_once` (lost); its mark not handed on by `_session_begun`
    (said twice on the titled sheet); said once the question about the file
    is answered. ...and the caution left out of `_Session.held_before`, or
    of the session begun again (on the screen and not in the result).
    """
    table = _cautioned(tmp_path, monkeypatch, kind)
    alone = cli.run([command, f"{table}"], screen=[], questions_need_a_person=False)
    expected = _of_the_opening(alone)
    assert sorted(one.key for one in expected) == sorted(CAUTIONS), "premise: a run nobody answers gives the four"
    _cleared(table)
    result, said, person = _typed(command, table, _answers_for(kind))
    assert result.verdict in (results.NO_MISS, results.MISSED), said[-2500:]
    assert about_the_file(person.seen[0]) == (kind == "title"), person.seen
    assert _of_the_opening(result) == expected
    asked_at = said.index(person.seen[0][0])
    assert [one.key for one in expected if said.count(one.words) != 1] == []
    assert [one.key for one in expected if said.index(one.words) > asked_at] == []


@pytest.mark.parametrize("command", ["twin", "profile"])
@pytest.mark.parametrize("kind", ["plain", "title"])
def test_nothing_but_the_cautions_is_new_on_the_screen(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, command: str, kind: str
) -> None:
    """Every other text, every question with the answers it takes, and every other caution of the result are those of the same run with the four left out, and no caution of the run is said twice: nothing else of the description made before the questions is shown, and no caution waits for a line -- Enter answers nothing there as anywhere.

    MUTANTS: that description shown in place of dropped (`_profile_rounds`);
    a line asked for after a caution.
    """
    table = _cautioned(tmp_path, monkeypatch, kind)
    screens: "list[list[tuple[str, str]]]" = []
    people: "list[Person]" = []
    made: "list[results.Result]" = []
    for left_out in (False, True):
        for name in THEIR_FUNCTIONS if left_out else ():
            monkeypatch.setattr(cli, name, lambda *_given: None)
        _cleared(table)
        screen: "list[tuple[str, str]]" = []
        person = Person(table.parent, _answers_for(kind))
        made.append(cli.run([command, f"{table}"], screen=screen, ask=person))
        screens.append(screen)
        people.append(person)
    assert made[0].verdict == made[1].verdict and made[1].verdict in (results.NO_MISS, results.MISSED)
    words = [f"{one.words}\n" for one in _of_the_opening(made[0])]
    assert len(words) == len(CAUTIONS) and _of_the_opening(made[1]) == []
    assert [text for _stream, text in screens[0]].count(words[0]) == 1
    assert [one for one in screens[0] if one[1] not in words] == screens[1]
    assert people[0].seen == people[1].seen
    assert [one for one in made[0].warnings if one.key not in CAUTIONS] == list(made[1].warnings)
    assert made[1].warnings, "premise: the run says other cautions too"
    for result, screen in zip(made, screens):
        said = "".join(text for _stream, text in screen)
        each = [one.words for one in result.warnings]
        assert [one for one in each if each.count(one) > 1 or said.count(one) > 1] == []


@pytest.mark.parametrize("command", ["twin", "profile"])
def test_a_table_refused_has_its_cautions_said_once_before_the_refusal(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, command: str
) -> None:
    """Below the table floor nothing is asked, and what the description held back is shown with the refusal: the four stand before it, once, and once in the result.

    MUTANT: `_caution_at_once` saying it among the texts held back as well.
    """
    table = _cautioned(tmp_path, monkeypatch, "title")
    person = Person(table.parent, [])
    screen: "list[tuple[str, str]]" = []
    result = cli.run([command, f"{table}"], screen=screen, ask=person, small_tables_refused=True)
    assert result.verdict == results.REFUSED and result.refusal is not None
    assert person.seen == []
    held = _of_the_opening(result)
    assert sorted(one.key for one in held) == sorted(CAUTIONS)
    said = "".join(text for _stream, text in screen)
    assert [said.count(one.words) for one in held] == [1] * len(CAUTIONS)
    refused_at = said.index("below its floor")
    assert [one.key for one in held if said.index(one.words) > refused_at] == []


def test_at_the_terminal_the_cautions_stand_before_the_first_prompt(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """The command as typed at a terminal: the four are on the error stream when the first line is asked for, and not a second time after it.

    MUTANT: `_on_the_real_screen` left out of `_caution_at_once`.
    """
    table = _cautioned(tmp_path, monkeypatch, "plain")
    person = Person(table.parent, [])
    until_asked: "list[str]" = []

    def typed(_prompt: str) -> object:
        until_asked.append(capsys.readouterr().err)
        return person[0]

    monkeypatch.setattr("builtins.input", typed)
    monkeypatch.setattr(cli, "_a_person_at_the_terminal", lambda: True)
    assert cli.main(["profile", f"{table}"]) == 0
    after = "".join(until_asked[1:]) + capsys.readouterr().err
    for opening in (
        "Your private synthtwin folder, /work/private, is on a network drive", "The table N:\\work\\book.xls is on a network drive",
        "synthtwin read your table from the sheet 'Data'", "is an Excel 97-2003 workbook (.xls)",
    ):
        assert until_asked[0].count(opening) == 1 and opening not in after, opening


@pytest.mark.parametrize("command", ["twin", "profile"])
@pytest.mark.parametrize("kind", ["plain", "title"])
def test_what_the_run_needs_is_read_before_the_first_question(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, command: str, kind: str
) -> None:
    """What the start-of-run check says of this computer's memory: once, before anything is asked, and in the result with the words it has with nobody at the keyboard. Every other text and every question are those of a computer the run fits.

    The memory is pretended: not to be read, as on Windows, and too little
    beside the other programs. `twin` says it of its first step there; what
    it says of the later ones before each of them stands as it did.
    RED before the repair, and on version 0.1.0: not before the first step.
    MUTANTS: `_profile_weighed` leaving the screen held; its cautions left
    out of `_Session.held_before`, or of the session begun again; the table
    weighed again there; weighed once the question about the file is answered.
    """
    table = _table(tmp_path, kind)
    fits, without, somebody = _typed(command, table, _answers_for(kind))
    _cleared(table)
    monkeypatch.setattr(cli, "_total_memory", lambda: None)
    monkeypatch.setattr(sizing, "room_of", lambda *_given, **_named: sizing.ROOM_CLOSE_OTHERS)
    result, said, person = _typed(command, table, _answers_for(kind))
    assert result.verdict in (results.NO_MISS, results.MISSED), said[-2500:]
    told = [one for one in result.warnings if one.key == results.CAUTION_MEMORY_NOT_READ]
    assert len(told) == (3 if command == "twin" else 1), "before each step"
    assert said.count(told[0].words) == 1 and said.index(told[0].words) < said.index(person.seen[0][0])
    for one in told:
        assert said.count(f"{one.words}\n") == 1
        said = said.replace(f"{one.words}\n", "")
    assert said == without and person.seen == somebody.seen
    assert [one for one in result.warnings if one not in told] == list(fits.warnings)
    # ...and, last, nobody there: that run reads the title's table otherwise, which this computer's record would note.
    _cleared(table)
    alone = cli.run([command, f"{table}"], screen=[], questions_need_a_person=False)
    assert told[0] == [one for one in alone.warnings if one.key == results.CAUTION_MEMORY_NOT_READ][0]


@pytest.mark.parametrize("command", ["twin", "profile"])
def test_a_table_this_computer_cannot_hold_is_refused_once_with_no_question(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, command: str
) -> None:
    """Too large for the memory: the refusal is read once, nobody is asked anything, and no file and no folder is made. Green on the program before the repair too."""
    table = _table(tmp_path, "title")
    monkeypatch.setattr(cli, "_total_memory", lambda: 1_000_000)
    result, said, person = _typed(command, table, [])
    assert result.verdict == results.REFUSED and result.refusal is not None
    assert result.refusal.step == results.STEP_MEMORY
    assert said.count(result.refusal.words) == 1 and result.refusal.words.count("Nothing was written.") == 1
    assert person.seen == []
    assert sorted(one.name for one in table.parent.iterdir()) == [table.name]


def test_at_the_terminal_the_hours_of_a_long_run_are_said_before_the_first_prompt(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """The line with the hours each step takes, which a long run gives at a terminal alone: on the output stream when the first line is asked for, and not again after it. Every run counts as a long one here.

    RED before the repair, and on version 0.1.0: `profile` never gave it,
    `twin` not before its first step.
    MUTANT: `_profile_weighed` leaving the screen held.
    """
    monkeypatch.setattr(cli, "_LONG_RUN_SECONDS", 0.0)
    monkeypatch.setattr(cli.os, "isatty", lambda _stream: True)
    table = _table(tmp_path, "plain")
    person = Person(table.parent, [])
    until_asked: "list[str]" = []

    def typed(_prompt: str) -> object:
        until_asked.append(capsys.readouterr().out)
        return person[0]

    monkeypatch.setattr("builtins.input", typed)
    monkeypatch.setattr(cli, "_a_person_at_the_terminal", lambda: True)
    assert cli.main(["profile", f"{table}"]) == 0
    opening = "Expected on a computer as fast as the one synthtwin was measured on"
    assert until_asked[0].count(opening) == 1 and until_asked[0].index(opening) < until_asked[0].index("====")
    assert opening not in "".join(until_asked[1:]) + capsys.readouterr().out


# -- a run stopped there ---------------------------------------------------------------------------------------------


@pytest.mark.parametrize("command", ["twin", "profile"])
def test_the_end_of_input_at_that_question_writes_nothing(tmp_path: pathlib.Path, command: str) -> None:
    """Ctrl+D at the first question: refused in the words of any other question, no file and no folder made."""
    table = _table(tmp_path, "title")
    result, said, person = _typed(command, table, [None])
    assert result.verdict == results.REFUSED
    assert errors.the_questions_were_not_finished() in " ".join(said.split())
    assert len(person.seen) == 1
    assert sorted(one.name for one in table.parent.iterdir()) == [table.name]


def test_a_line_handed_in_with_no_answer_says_that_question(tmp_path: pathlib.Path) -> None:
    """A blank line handed in there stops the run and says the question with its answers in words (the owner's ruling of 2026-12-14).

    MUTANT: `_unanswered_listed` leaving out `_Session.file_on_screen` -- a
    list of nothing.
    """
    table = _table(tmp_path, "title")
    result, said, _person = _typed("profile", table, [""])
    assert result.verdict == results.REFUSED
    words = " ".join(said.split())
    assert f"(1) {asking.FIRST_ROW_SUBJECT}: 1 = " in words
    assert "then the questions about your columns" in words
    assert sorted(one.name for one in table.parent.iterdir()) == [table.name]


@pytest.mark.parametrize("stop", ["COLUMN(S) LOOK LIKE ID NUMBERS", "WHO IS EACH ROW ABOUT?"])
@pytest.mark.parametrize("answer", [asking.ANSWER_FIRST_ROW_NAMES, asking.ANSWER_FIRST_ROW_DATA])
def test_a_run_stopped_later_says_that_question_again(tmp_path: pathlib.Path, answer: str, stop: str) -> None:
    """Nothing of a round stopped before its last screen is kept, so the list of what is left to answer begins with how the file is read, said once, whether its answer changed the reading or not.

    MUTANTS: `_unanswered_listed` leaving out `_Session.file_prompts` -- after
    the answer that changed the reading, a person is told of the columns
    alone, and hands in one line too few; its filter of the round's entries
    left out -- the question said twice after the other answer.
    """
    class Stopping(Person):
        def __getitem__(self, place):  # type: ignore[no-untyped-def]
            line = super().__getitem__(place)
            return "" if stop in self.seen[len(self.seen) - 1][0] else line

    table = _table(tmp_path, "title")
    screen: "list[tuple[str, str]]" = []
    result = cli.run(["profile", f"{table}"], screen=screen, ask=Stopping(table.parent, [answer]))
    assert result.verdict == results.REFUSED
    words = " ".join("".join(text for _stream, text in screen).split())
    left = words[words.index(f"(1) {asking.FIRST_ROW_SUBJECT}: 1 = ") :]
    assert left.count(asking.FIRST_ROW_SUBJECT) == 1 and "(2) " in left
    assert ("report_no" if answer == asking.ANSWER_FIRST_ROW_NAMES else "column_1") in left


@pytest.mark.parametrize("command", ["twin", "profile"])
def test_a_table_below_the_floor_is_refused_with_no_question(tmp_path: pathlib.Path, command: str) -> None:
    """Fewer rows than the table floor: refused in one message, and nobody is asked how the file is read for a table that gets no twin.

    MUTANT: the question put whatever the rows.
    """
    table = _table(tmp_path, "title")
    person = Person(table.parent, [])
    screen: "list[tuple[str, str]]" = []
    result = cli.run([command, f"{table}"], screen=screen, ask=person, small_tables_refused=True)
    assert result.verdict == results.REFUSED
    assert "this table is below its floor" in " ".join("".join(text for _stream, text in screen).split())
    assert person.seen == []


# -- the questions file: two runs, and the option that is the shortest way ------------------------------------------------


def test_the_refusal_names_the_option_and_the_option_is_a_way_out(tmp_path: pathlib.Path) -> None:
    """Both answers in one questions file: refused as before, and the words name the command line that gets the person on -- typed here as they say it.

    RED before the repair: no option named. MUTANT: `--replace` left out of
    the words -- the command they name is refused by the files the first run
    wrote.
    """
    table = _table(tmp_path, "title")
    questions = table.parent / f"{table.stem}-questions.json"
    assert cli.run(["profile", f"{table}"], screen=[]).verdict == results.NO_MISS
    document = json.loads(questions.read_text(encoding="utf-8"))
    document["about_your_file"][0]["your_answer"] = asking.ANSWER_FIRST_ROW_NAMES
    document["asked"][0]["your_answer"] = asking.ANSWER_IDENTIFIER
    questions.write_text(json.dumps(document), encoding="utf-8", newline="\n")
    screen: "list[tuple[str, str]]" = []
    refused = cli.run(["profile", f"{table}", "--answers", f"{questions}"], screen=screen)
    assert refused.verdict == results.UNUSABLE
    words = " ".join("".join(text for _stream, text in screen).split())
    assert "will not act on both at once" in words
    said = words.split("without that file and with ")[1].split(", which says the same")[0]
    assert said == "--first-row names --replace"
    assert cli.run(["profile", f"{table}", *said.split()], screen=[]).verdict == results.NO_MISS
    after = json.loads(questions.read_text(encoding="utf-8"))
    assert [entry["column"] for entry in after["asked"]] == ["report_no"]
    assert after["about_your_file"] == []


def test_the_refusal_names_the_character_between_the_columns_too() -> None:
    """The option of the other answer that changes a name, a tab by its word."""
    changed = [asking.FIRST_ROW_SUBJECT, asking.DELIMITER_SUBJECT]
    written = asking.Answers((), (), (), delimiter=";", first_row=asking.ANSWER_FIRST_ROW_DATA)
    assert cli._reading_typed_as(written, changed) == '--first-row data --delimiter ";"'
    written = asking.Answers((), (), (), delimiter="\t")
    assert cli._reading_typed_as(written, [asking.DELIMITER_SUBJECT]) == "--delimiter tab"
    assert cli._DELIMITER_SPELLINGS["tab"] == "\t"


def test_answers_about_columns_handed_in_beside_the_keyboard_are_refused_not_misplaced(tmp_path: pathlib.Path) -> None:
    """A questions file whose column answers were given under made-up names, the first row still open in it, handed to a keyboard run: answered as the names there, the file's `column_1` would name another column, so the run stops in the refusal's words.

    MUTANT: `written` left as the file has it -- `column_1`'s answer is read
    against the table's own names.
    """
    table = _table(tmp_path, "title")
    questions = table.parent / f"{table.stem}-questions.json"
    assert cli.run(["profile", f"{table}"], screen=[]).verdict == results.NO_MISS
    document = json.loads(questions.read_text(encoding="utf-8"))
    document["asked"][0]["your_answer"] = asking.ANSWER_IDENTIFIER
    questions.write_text(json.dumps(document), encoding="utf-8", newline="\n")
    result, said, person = _typed(
        "profile", table, [asking.ANSWER_FIRST_ROW_NAMES], None, "--answers", f"{questions}"
    )
    assert result.verdict == results.UNUSABLE
    assert len(person.seen) == 1, "a question about a column was put before the refusal"
    assert "--first-row names --replace" in " ".join(said.split())


# -- a table that raises none ----------------------------------------------------------------------------------------


@pytest.mark.parametrize("command", ["twin", "profile"])
def test_a_table_without_such_a_question_is_asked_as_before(tmp_path: pathlib.Path, command: str) -> None:
    """No heading of the first question, the round's numbers begin at 1, and the last screen says nothing of the file: green on the program before the repair too."""
    result, said, person = _typed(command, _table(tmp_path, "plain"), [])
    assert result.verdict in (results.NO_MISS, results.MISSED), said[-2500:]
    assert FIRST not in said and "by your answer:" not in said.split(LAST)[1].split("Type go")[0]
    assert "is about how your file is read" not in said
    assert not any(about_the_file(one) for one in person.seen)
    assert "QUESTION 1 OF " in said


def test_a_session_begun_again_keeps_nothing_of_the_columns() -> None:
    """Every field of the new session is a new session's, but where the lines handed in stand, that the table was weighed, the four cautions of its opening and that they were said, and the prompts about the file with their answers.

    What a session notes about a column stands under the names of the
    reading given up; a field added later is new here without a word.
    MUTANTS: one more field handed on; every caution handed on.
    """
    record = asking.question_records([], [], asking.file_questions(False, first_row_seen="seen"))[0]
    before = cli._Session([], [])
    before.answered = 3
    before.weighed = True
    before.persons_said = ["column_1"]
    before.questions = (record,)
    before.held_counts = {"column_1": (1, 2)}
    of_the_opening = [results.Caution(key, "", "words") for key in CAUTIONS]
    before.warnings = [*of_the_opening, results.Caution(results.CAUTION_WITHHELD, "column_1", "words")]
    before.record_place_said = before.data_place_said = before.sheets_said = before.kind_said = True
    cli._file_prompt_kept(before, [record])
    before.file_answers = {record.subject: asking.ANSWER_FIRST_ROW_NAMES}
    after = cli._session_begun([], [], before)
    fresh = cli._session_begun([], [])
    kept = {
        name for name in vars(after)
        if vars(after)[name] != vars(fresh)[name]
    }
    assert kept == {
        "answered", "weighed", "record_place_said", "data_place_said", "sheets_said", "kind_said", "warnings",
        "file_prompts", "file_answers", "put", "round_keys", "prompted",
    }
    assert after.warnings == of_the_opening
    assert after.put == [("", record.role, record.reason)]
