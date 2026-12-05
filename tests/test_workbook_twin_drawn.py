"""Gate file of lane POLISH-1, item 2: a table kept as a workbook gets the twin the same table gets as a CSV.

BEFORE. `synthtwin profile` wrote the inside record for a workbook as for a
CSV, but `synthtwin generate` built a workbook's twin from the description
alone (`record = None if packaged ...`), and the generator refused the record
on a twin whose cells it had dealt their classes (`generate_inside`: "draws a
delimited twin"). So a table kept in Excel got a twin with none of the
relations the record carries -- each patient's rows, the dependence of one
column on another, which cells are empty together -- with no word at the
start, and the run ended as an ordinary one. Measured on the visits table at
the floor: every twin patient's arm one value on the CSV path, on about half
of the workbook path's patients (a coin per row).

NOW. The workbook's twin is drawn from the record, and the workbook's cells
are dealt their classes, format kinds and kinds of date over the FINISHED
twin by the writer (`generation.generate_inside` hands back no `SheetDealt`
for a drawn twin), its reserved records still the first rows.

WHAT IT HOLDS, each clause red on its mutant (lane POLISH-1's report):

* The workbook's twin opens "THIS TWIN WAS DRAWN FROM THE INSIDE RECORD" and
  each twin patient's arm is one value, the visit counting the patient's rows
  (mutants: the command reads no record for a workbook; the generator refuses
  the record on a dealt twin).
* TWO TABLES OF ONE STUDY, BOTH KEPT AS WORKBOOKS (lane W5-F14's link): the
  orders workbook's twin, built `--linked-to` the cohort workbook's
  description, is linked (mutant: no link for a workbook twin) and holds
  persons of the cohort twin `generate` writes, the cohort's record read as
  `generate` reads it (mutant: the other table's record not read for a
  workbook, so the persons are those of its description-alone twin).
* THE SAME TABLE THROUGH BOTH PATHS. The visits table saved as a workbook
  (numbers stored as numbers, dates as dates, some pressures absent) and the
  same table as synthtwin reads that workbook, saved as a CSV, each described
  in an installation of its own under the battery's one test key with the
  truthful answers and twinned at seed 0: the two descriptions differ only in
  `source.workbook`, the format's own block; the two twins hold the same text
  in every cell as synthtwin reads them back; and the workbook twin meets
  every checkable obligation its description sets, the workbook's own cell
  classes among them.
* THE CELLS' CLASSES DEALT OVER THE FINISHED TWIN: the cohort table kept as a
  workbook (a weight absent on some rows, a lab value written `<0.5` among
  numbers, an admission date) is drawn from its record and meets every
  checkable obligation, every column's workbook.cell-classes HELD (mutant:
  the classes dealt on the description's twin kept on the drawn one -- 1,994
  weights moved onto rows the draw left empty, the dates written from the
  description's twin, 16 obligations missed, measured).
"""

from __future__ import annotations

import contextlib
import csv
import datetime
import io
import json
import pathlib
import typing

import pytest

import reliability_battery as B
import reliability_tables as T
import workbooks as W
from synthtwin import cli, inside, installation, reading

FLOOR_ROWS = 20000
HEAD = "THIS TWIN WAS DRAWN FROM THE INSIDE RECORD"
PERSON = T.PERSON["T2"]
# Every ninth record's pressure absent, so a column holds two cell classes (a number and an absent cell) whose
# rows the draw decides.
ABSENT_EVERY = 9
_EPOCH = datetime.date(1899, 12, 30)


def _table() -> str:
    """The visits table at the floor, its pressure absent on every ninth record."""
    lines = T.text("T2", FLOOR_ROWS, 1).splitlines()
    names = lines[0].split(",")
    place = names.index("sbp")
    out = [lines[0]]
    for number, line in enumerate(lines[1:]):
        cells = line.split(",")
        if number % ABSENT_EVERY == 4:
            cells[place] = ""
        out += [",".join(cells)]
    return "\n".join(out) + "\n"


def _column(place: int) -> str:
    letters = ""
    place = place + 1
    while place:
        place, rest = divmod(place - 1, 26)
        letters = chr(65 + rest) + letters
    return letters


def _book(text: str) -> bytes:
    """The table as a spreadsheet saves it: numbers stored as numbers, ISO dates as dates in a date format."""
    rows = list(csv.reader(io.StringIO(text)))
    body: "list[tuple[int, list[str]]]" = []
    for number, row in enumerate(rows):
        written: "list[str]" = []
        for place, value in enumerate(row):
            reference = f"{_column(place)}{number + 1}"
            if value == "":
                continue
            if number == 0:
                written += [W.cell(reference, value, "inlineStr")]
            elif len(value) == 10 and value[4] == "-" and value[7] == "-":
                serial = (datetime.date.fromisoformat(value) - _EPOCH).days
                written += [W.cell(reference, f"{serial}", "", 1)]
            elif value.replace(".", "", 1).lstrip("-").isdigit():
                written += [W.cell(reference, value)]
            else:
                written += [W.cell(reference, value, "inlineStr")]
        body += [(number + 1, written)]
    return W.package([
        ("[Content_Types].xml", W._content_types(1, False, False, False)),
        ("_rels/.rels", W._root_rels()),
        ("xl/workbook.xml", W._workbook([("Data", "")])),
        ("xl/_rels/workbook.xml.rels", W._workbook_rels(1, False)),
        ("xl/styles.xml", W._styles()),
        ("xl/worksheets/sheet1.xml",
         W.sheet(body, dimension=f"A1:{_column(len(rows[0]) - 1)}{len(rows)}")),
    ])


def _as_read(path: pathlib.Path) -> "tuple[list[str], list[list[str]]]":
    """A table's names and columns as synthtwin's own reader reads them, a workbook or a CSV."""
    table = reading.read_table(f"{path}")
    return list(table.column_names), [list(column) for column in table.columns]


def _places(folder: pathlib.Path) -> inside.Places:
    """The run's own installation's private folder, as `reliability_battery.installed` makes it."""
    return inside.Places(pathlib.Path(folder, "installation", "synthtwin", "inside"), (), (),
                         installation.system_name(), ())


def _command(folder: pathlib.Path, argv: "list[str]") -> "tuple[int, str]":
    said = io.StringIO()
    with pytest.MonkeyPatch.context() as patch, B.installed(folder):
        patch.setattr(inside, "default_places", lambda: _places(folder))
        with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
            code = cli.main(argv)
    return int(code), said.getvalue()


def _route(folder: pathlib.Path, source: pathlib.Path, table: str = "T2") -> "dict[str, typing.Any]":
    """Route S on one file in an installation of its own: profile, the truthful answers round by round, generate."""
    out = folder / "out"
    out.mkdir(parents=True)
    stem = source.stem
    questions = out / f"{stem}-questions.json"
    code, said = _command(folder, ["profile", f"{source}", "--out-dir", f"{out}", "--replace"])
    for _round in range(B.ROUNDS):
        if code != 0:
            break
        written, _left = B.answer_questions(questions, table)
        if not written:
            break
        code, said = _command(folder, ["profile", f"{source}", "--out-dir", f"{out}", "--answers", f"{questions}",
                                       "--replace-description"])
    assert code == 0, said[-600:]
    description = out / f"{stem}-profile.json"
    made, built = _command(folder, ["generate", f"{description}", "--out-dir", f"{out}", "--seed", "0", "--replace"])
    assert made == 0, built[-600:]
    twin = sorted(path for path in out.iterdir() if path.name.startswith(f"{stem}-twin."))[0]
    checked, measured = _command(folder, ["validate", f"{description}", "--twin", f"{twin}", "--out-dir", f"{out}",
                                          "--replace"])
    return {"description": json.loads(description.read_text(encoding="utf-8")), "built": built, "twin": twin,
            "validate": checked, "measured": measured}


@pytest.fixture(scope="module")
def pair(tmp_path_factory: pytest.TempPathFactory) -> "dict[str, typing.Any]":
    root = tmp_path_factory.mktemp("workbook-pair")
    book = root / "book" / "visits.xlsx"
    book.parent.mkdir()
    book.write_bytes(_book(_table()))
    names, columns = _as_read(book)
    text = root / "text" / "visits.csv"
    text.parent.mkdir()
    with open(text, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(names)
        for row in range(len(columns[0])):
            writer.writerow([column[row] for column in columns])
    return {"book": _route(root / "book-run", book), "text": _route(root / "text-run", text)}


def test_a_workbook_s_twin_is_drawn_from_the_inside_record(pair: "dict[str, typing.Any]") -> None:
    built = pair["book"]["built"]
    assert built.startswith(HEAD), built[:300]
    names, columns = _as_read(pair["book"]["twin"])
    person, arm, visit = (columns[names.index(name)] for name in (PERSON, "arm", "visit"))
    arms: "dict[str, set[str]]" = {}
    seen: "dict[str, int]" = {}
    for row in range(len(person)):
        arms.setdefault(person[row], set()).add(arm[row])
        seen[person[row]] = seen.get(person[row], 0) + 1
        assert visit[row] == f"{seen[person[row]]}"
    assert len(arms) > 1000 and all(len(held) == 1 for held in arms.values())


def test_the_two_descriptions_differ_only_in_the_workbook_s_own_block(pair: "dict[str, typing.Any]") -> None:
    book, text = pair["book"]["description"], pair["text"]["description"]
    assert text["source"]["workbook"] is None and book["source"]["workbook"] is not None
    book["source"]["workbook"] = None
    assert book == text


def test_the_two_twins_hold_the_same_text_in_every_cell(pair: "dict[str, typing.Any]") -> None:
    book_names, book_columns = _as_read(pair["book"]["twin"])
    text_names, text_columns = _as_read(pair["text"]["twin"])
    assert book_names == text_names
    assert pair["book"]["twin"].suffix == ".xlsx" and pair["text"]["twin"].suffix == ".csv"
    differing = sum(1 for one, other in zip(book_columns, text_columns) for a, b in zip(one, other) if a != b)
    assert [len(column) for column in book_columns] == [len(column) for column in text_columns]
    assert differing == 0
    absent = book_columns[book_names.index("sbp")].count("")
    assert absent > 0, "the pressure column holds two classes of cell"


def test_the_workbook_twin_meets_every_checkable_obligation_its_cells_classes_among_them(
    pair: "dict[str, typing.Any]",
) -> None:
    measured = pair["book"]["measured"]
    assert pair["book"]["validate"] == 0, measured[-800:]
    assert "NO CHECKABLE OBLIGATION WAS MISSED." in measured
    classes = [line.strip() for line in measured.splitlines() if line.strip().startswith("workbook.cell-classes")]
    assert len(classes) >= len(pair["book"]["description"]["columns"])
    assert all(line.endswith(": HELD") for line in classes), [line for line in classes if not line.endswith(": HELD")]


def test_the_drawn_twin_s_quality_report_counts_no_obligation_below_none(pair: "dict[str, typing.Any]") -> None:
    """Item 4 at the floor: the drawn visits twin, whose report said "it closed over -5 obligation(s)" (lane POLISH-1)."""
    for side in ("book", "text"):
        measured = pair[side]["measured"]
        assert "closed over -" not in measured
        assert "On this file it closed over " in measured or "On this file the rule closed over nothing" in measured
        if "more between-columns family line(s) read WITHHELD" in measured and "the rule closed over nothing" in measured:
            assert "report reads WITHHELD by it." in measured


@pytest.fixture(scope="module")
def linked(tmp_path_factory: pytest.TempPathFactory) -> "dict[str, typing.Any]":
    """The cohort and the orders of lane W5-F14's test, each kept as a workbook, profiled and twinned linked."""
    import test_inside_links as L

    folder = tmp_path_factory.mktemp("workbook-linked")
    cohort = L._cohort(L.FLOOR_PERSONS, 7)
    child = L._orders(cohort, 7)
    data = folder / "data"
    data.mkdir()
    text = ",".join(L.ORDER) + "\n" + "".join(
        ",".join(cohort[name][at] for name in L.ORDER) + "\n" for at in range(L.FLOOR_PERSONS))
    book = data / "cohort.xlsx"
    book.write_bytes(_book(text))
    orders = data / "orders.xlsx"
    key = L.ORDER[0]
    orders.write_bytes(_book(f"{key}\n" + "".join(f"{each}\n" for each in child)))
    out = folder / "out"
    out.mkdir()
    said: "dict[str, str]" = {}
    for name, argv in (
        ("cohort", ["profile", f"{book}", "--out-dir", f"{out}", "--person", key]),
        ("orders", ["profile", f"{orders}", "--out-dir", f"{out}", "--person", key, "--linked-to", f"{book}"]),
        ("cohort twin", ["generate", f"{out / 'cohort-profile.json'}", "--seed", "0"]),
        ("orders twin", ["generate", f"{out / 'orders-profile.json'}", "--seed", "0", "--linked-to",
                         f"{out / 'cohort-profile.json'}"]),
    ):
        code, words = _command(folder, argv)
        assert code == 0, (name, words[-600:])
        said[name] = words
    return {"out": out, "said": said, "key": key}


def test_a_table_linked_to_a_workbook_cohort_holds_that_cohort_twin_s_persons(linked: "dict[str, typing.Any]") -> None:
    out = linked["out"]
    assert linked["said"]["cohort twin"].startswith(HEAD)
    names, columns = _as_read(out / "cohort-twin.xlsx")
    persons = set(columns[names.index(linked["key"])])
    _names, child = _as_read(out / "orders-twin.xlsx")
    assert "is linked to the twin of" in linked["said"]["orders twin"]
    assert child[0] and set(child[0]) <= persons


@pytest.fixture(scope="module")
def cohort_book(tmp_path_factory: pytest.TempPathFactory) -> "dict[str, typing.Any]":
    """The battery's cohort table at the floor kept as a workbook, by route S."""
    root = tmp_path_factory.mktemp("workbook-cohort")
    book = root / "book" / T.FILES["T1"].replace(".csv", ".xlsx")
    book.parent.mkdir()
    book.write_bytes(_book(T.text("T1", FLOOR_ROWS, 1)))
    return _route(root / "run", book, "T1")


def test_a_cohort_workbook_s_drawn_twin_holds_every_cell_class(cohort_book: "dict[str, typing.Any]") -> None:
    assert cohort_book["built"].startswith(HEAD), cohort_book["built"][:300]
    measured = cohort_book["measured"]
    assert cohort_book["validate"] == 0, measured[-800:]
    assert "NO CHECKABLE OBLIGATION WAS MISSED." in measured
    classes = [line.strip() for line in measured.splitlines() if line.strip().startswith("workbook.cell-classes")]
    assert len(classes) >= len(cohort_book["description"]["columns"])
    assert all(line.endswith(": HELD") for line in classes), [line for line in classes if not line.endswith(": HELD")]
