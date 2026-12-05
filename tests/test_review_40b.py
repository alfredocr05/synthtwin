"""Release 40b's landing: the outside review's items fixed in its one fix round, each case red on its mutant.

Item 1. A table kept as a workbook is drawn from its inside record since this release (lane POLISH-1), so its twin's
made-up dates reach `cli._outcome_of_a_drawn_twin`, which excuses a date ladder or tail miss only where every twin
date lies in the months the real column held dates in (`_within_the_real_months`). That check read the twin again
with first-row names: on a workbook whose names stand below a title (row 4 here, with no frozen pane to say so) it
found no date column by its name, the misses the record excuses stood, and validate ended with 3 on a twin that met
its description. It now reads the twin as `validation.measure` reads it (`validation.read_as_described`: the
description's header position, encoding, delimiter and the rest), under the description loaded the shipped way, its
chain read: the landing's first version of this repair loaded it unswitched, which refuses a description whose chain
is filled, so on every such table -- a CSV with a patient column among them -- nothing was excused (caught by the
landing's own byte pair: 103 misses on the scale table). Mutants: the first-row reading put back; the unswitched load.

Item 7. The journey helper and the job script take a person declaration only with a column name in it: `--person`
alone, `--person=` or `--person ''` stop before any work, as no declaration does.

Item 3. The line the journey prints to type again keeps each word a word: a table, folder or option holding a space
or a quote is quoted as the shell reads it back.
"""

from __future__ import annotations

import contextlib
import datetime
import io
import json
import os
import pathlib
import shutil
import subprocess
import sys
import typing

import pytest

import workbooks as W
from synthtwin import cli, contract, inside, validation

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
JOURNEY = REPO_ROOT / "scripts" / "linux" / "run-journey.sh"
JOB_SCRIPT = REPO_ROOT / "scripts" / "linux" / "job_script.py"
FLOOR_ROWS = 20000
HEAD = "THIS TWIN WAS DRAWN FROM THE INSIDE RECORD"
NAMES = ("patient_no", "recorded_on", "ward", "score", "flag")
WARDS = ("north", "south", "east", "west", "annex")
_EPOCH = datetime.date(1899, 12, 30)
# The names stand on row 4: a title on row 1, rows 2 and 3 blank, and no frozen pane or filter to say where they are.
NAMES_ROW = 4
# One record of nothing inside the table, after this many records.
EMPTY_AFTER = 4
# Ten records a patient, so 2,000 patients: the description holds its chain (`grain` among it), which the drawn
# twin's months check must read as validate reads it.
ROWS_A_PATIENT = 10


def _serial(day: datetime.date) -> str:
    return f"{(day - _EPOCH).days}"


def _titled(days: "list[datetime.date]") -> bytes:
    """A workbook of the five columns, its names on row 4 under a title, the dates stored as dates in a date format,
    one record of nothing inside it (so the reader must know where the names stand to count its records)."""
    body: "list[tuple[int, list[str]]]" = [(1, [W.cell("A1", "Ward extract", "inlineStr")])]
    body += [(NAMES_ROW, [W.cell(f"{letter}{NAMES_ROW}", name, "inlineStr")
                          for letter, name in zip("ABCDE", NAMES)])]
    number = NAMES_ROW
    for place, day in enumerate(days):
        number = number + 1
        if place == EMPTY_AFTER:
            body += [(number, [])]
            number = number + 1
        body += [(number, [
            W.cell(f"A{number}", f"P{place // ROWS_A_PATIENT:05d}", "inlineStr"),
            W.cell(f"B{number}", _serial(day), "", 1),
            W.cell(f"C{number}", WARDS[(place * 7) % len(WARDS)], "inlineStr"),
            W.cell(f"D{number}", f"{40 + (place * 37) % 61}"),
            W.cell(f"E{number}", "yes" if (place * 11) % 5 == 0 else "no", "inlineStr"),
        ])]
    return W.package([
        ("[Content_Types].xml", W._content_types(1, False, False, False)),
        ("_rels/.rels", W._root_rels()),
        ("xl/workbook.xml", W._workbook([("Data", "")])),
        ("xl/_rels/workbook.xml.rels", W._workbook_rels(1, False)),
        ("xl/styles.xml", W._styles()),
        ("xl/worksheets/sheet1.xml", W.sheet(body, dimension=f"A1:E{number}")),
    ])


def _january(rows: int) -> "list[datetime.date]":
    """The real dates: January 1 to 28 of 2024, in turn."""
    return [datetime.date(2024, 1, 1 + place % 28) for place in range(rows)]


def _places(folder: pathlib.Path) -> inside.Places:
    from synthtwin import installation

    return inside.Places(pathlib.Path(folder, "installation", "synthtwin", "inside"), (), (),
                         installation.system_name(), ())


def _command(folder: pathlib.Path, argv: "list[str]") -> "tuple[int, str]":
    import reliability_battery as B

    said = io.StringIO()
    with pytest.MonkeyPatch.context() as patch, B.installed(folder):
        patch.setattr(inside, "default_places", lambda: _places(folder))
        with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
            code = cli.main(argv)
    return int(code), said.getvalue()


def _drawn_and_validated(folder: pathlib.Path, table: pathlib.Path, declared: "list[str]") -> "dict[str, typing.Any]":
    """The table at the floor: described, drawn from its record at seed 0, and validated; the MISSED checks the
    drawn-twin step was handed and what it left are kept."""
    out = folder / "out"
    out.mkdir()
    code, said = _command(folder, ["profile", f"{table}", "--out-dir", f"{out}", *declared])
    assert code == 0, said[-800:]
    description = out / f"{table.stem}-profile.json"
    made, built = _command(folder, ["generate", f"{description}", "--out-dir", f"{out}", "--seed", "0"])
    assert made == 0, built[-800:]
    seen: "dict[str, list[tuple[str, str]]]" = {}
    original = cli._outcome_of_a_drawn_twin

    def watched(described: str, checked: str, outcome: "typing.Any") -> "typing.Any":
        seen["handed"] = [(each.column, each.fact) for each in outcome.checks if each.verdict == validation.MISSED]
        after = original(described, checked, outcome)
        seen["left"] = [(each.column, each.fact) for each in after.checks if each.verdict == validation.MISSED]
        return after

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(cli, "_outcome_of_a_drawn_twin", watched)
        checked, measured = _command(folder, ["validate", f"{description}", "--out-dir", f"{out}"])
    return {"folder": folder, "out": out, "description": description, "built": built, "checked": checked,
            "measured": measured, "seen": seen,
            "document": json.loads(description.read_text(encoding="utf-8"))}


@pytest.fixture(scope="module")
def titled(tmp_path_factory: pytest.TempPathFactory) -> "dict[str, typing.Any]":
    """The titled workbook, its patient column not named (so its description holds no chain)."""
    folder = tmp_path_factory.mktemp("titled-workbook")
    book = folder / "data" / "wards.xlsx"
    book.parent.mkdir()
    book.write_bytes(_titled(_january(FLOOR_ROWS)))
    return _drawn_and_validated(folder, book, [])


@pytest.fixture(scope="module")
def chained(tmp_path_factory: pytest.TempPathFactory) -> "dict[str, typing.Any]":
    """The same table as a CSV file, its patient column named: its description holds the chain (`grain` among it),
    so the months check must load the description the shipped way, its chain read. The landing's own measurement
    caught a reading that refused such a description: it excused nothing, and the scale table's twin kept 103
    misses."""
    folder = tmp_path_factory.mktemp("chained-csv")
    table = folder / "data" / "wards.csv"
    table.parent.mkdir()
    lines = [",".join(NAMES)]
    for place, day in enumerate(_january(FLOOR_ROWS)):
        lines += [f"P{place // ROWS_A_PATIENT:05d},{day.isoformat()},{WARDS[(place * 7) % len(WARDS)]},"
                  f"{40 + (place * 37) % 61},{'yes' if (place * 11) % 5 == 0 else 'no'}"]
    table.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return _drawn_and_validated(folder, table, ["--person", "patient_no"])


def _met(drawn: "dict[str, typing.Any]") -> None:
    """The dates the record made up moved the ladder or tails (the step is handed such misses on `recorded_on`);
    every twin date lies in January, so each is excused, nothing is left missed and validate ends with 0."""
    assert drawn["built"].startswith(HEAD), drawn["built"][:300]
    handed = [fact for column, fact in drawn["seen"]["handed"] if column == "recorded_on"]
    assert any(fact in cli._INSIDE_RANGE_GUARDED_FACTS for fact in handed), drawn["seen"]["handed"]
    assert drawn["seen"]["left"] == [], drawn["seen"]["left"]
    assert drawn["checked"] == 0, drawn["measured"][-1200:]
    assert "NO CHECKABLE OBLIGATION WAS MISSED." in drawn["measured"]


def test_item_1_a_titled_workbook_s_drawn_twin_meets_its_description(titled: "dict[str, typing.Any]") -> None:
    _met(titled)


def test_item_1_a_drawn_twin_whose_description_holds_its_chain_meets_it(chained: "dict[str, typing.Any]") -> None:
    assert chained["document"]["relationships"]["grain"] is not None
    _met(chained)


def _mini_twin(folder: pathlib.Path, days: "list[datetime.date]") -> pathlib.Path:
    path = folder / "wards-twin.xlsx"
    path.write_bytes(_titled(days))
    return path


def test_item_1_the_months_are_read_by_name_below_a_title(titled: "dict[str, typing.Any]",
                                                          tmp_path: pathlib.Path) -> None:
    """The months check itself, on the record's own dates zone: a twin of January dates is within the real months,
    and one date in March is not; both found by the column's name under the title."""
    record = inside.load_record(cli._inside_record_at(f"{titled['description']}", _places(titled["folder"]).private))
    loaded = contract.load_profile(f"{titled['description']}")
    assert loaded.source.workbook is not None and loaded.source.workbook.rows_above_header == NAMES_ROW - 1
    inside_days = [datetime.date(2024, 1, 1 + (place * 5) % 31) for place in range(400)]
    (tmp_path / "in").mkdir()
    within = cli._within_the_real_months(record["zones"], f"{_mini_twin(tmp_path / 'in', inside_days)}",
                                         {"recorded_on"}, loaded)
    assert within == {"recorded_on"}
    (tmp_path / "out").mkdir()
    outside = inside_days[:200] + [datetime.date(2024, 3, 9)] + inside_days[200:]
    assert cli._within_the_real_months(record["zones"], f"{_mini_twin(tmp_path / 'out', outside)}",
                                       {"recorded_on"}, loaded) == set()


# -- items 3 and 7: the journey helper's line and the person declaration ------------------------------------------

POSIX = pytest.mark.skipif(os.name == "nt" or shutil.which("sh") is None, reason="run-journey.sh is a POSIX script")


def _helpers() -> "typing.Any":
    import test_shared_linux_tools as S

    return S


def _words(line: str) -> "list[str]":
    """The words the shell reads from a printed line (after its leading `sh `)."""
    shell = shutil.which("sh")
    assert shell is not None
    done = subprocess.run([shell, "-c", "set -- " + line[len("sh "):] + '; for word in "$@"; do printf "[%s]\\n" "$word"; done'],
                          capture_output=True, text=True, check=True, timeout=60)
    return [word[1:-1] for word in done.stdout.splitlines()]


@POSIX
@pytest.mark.parametrize("declared", (["--person"], ["--person="], ["--person", ""], ["--person", "--code", "x"]))
def test_item_7_a_person_declaration_without_a_column_stops_the_journey_before_any_work(
    tmp_path: pathlib.Path, declared: "list[str]"
) -> None:
    S = _helpers()
    bundle, table, calls = S._bundle(tmp_path)
    code, said = S._journey(bundle, table, "--", *declared)
    assert code == 1, said
    assert "--person needs the name of the column" in said
    assert not (table.parent / "visits-synthtwin").exists() and S._commands(calls) == []


@pytest.mark.parametrize("declared", (["--person"], ["--person="], ["--person", ""], ["--person", "--code", "x"]))
def test_item_7_the_job_script_writes_no_job_for_a_person_declaration_without_a_column(declared: "list[str]") -> None:
    sys.path.insert(0, f"{JOB_SCRIPT.parent}")
    try:
        import job_script
    finally:
        sys.path.remove(f"{JOB_SCRIPT.parent}")
    assert not job_script.person_named(declared)
    assert job_script.person_named(["--person", "patient_no"]) and job_script.person_named(["--person=patient_no"])
    for flags in ([], ["--no-person"]):
        said = io.StringIO()
        with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
            code = job_script.main(["visits.csv", *flags, "--rows", "20000", "--columns", "9", "--", *declared])
        assert code == 1 and "--person needs the name of the column" in said.getvalue(), said.getvalue()


@POSIX
def test_item_3_the_line_to_type_keeps_each_word_a_word(tmp_path: pathlib.Path) -> None:
    """A table and a folder with spaces, a seed, and option values with a space, a quote and a mark of the shell:
    each printed line, read back by the shell, hands the journey the very words typed."""
    S = _helpers()
    bundle, _table, calls = S._bundle(tmp_path)
    table = tmp_path / "data dir" / "my visits.csv"
    table.parent.mkdir()
    table.write_text("patient_no,visit_day,sbp\nP1,2024-01-02,120\n", encoding="utf-8", newline="\n")
    folder = tmp_path / "out dir"
    folder.mkdir()
    options = ["--identifier", "record id", "--code", "it's", "--missing-value", "$(none)"]
    code, said = S._journey(bundle, table, folder, "3", "--", *options)
    assert code == 1 and S._commands(calls) == [], said
    lines = [line.strip() for line in said.splitlines()]
    script = f"{bundle / 'scripts' / 'run-journey.sh'}"
    named = [line for line in lines if line.startswith("sh ") and " --person " in line]
    assert len(named) == 1, lines
    assert _words(named[0]) == [script, f"{table}", f"{folder}", "3", "--", "--person", "patient_no", *options]
    none = [line for line in lines if line.startswith("sh ") and " --no-person " in line]
    assert len(none) == 1, lines
    assert _words(none[0]) == [script, "--no-person", f"{table}", f"{folder}", "3", "--", *options]
