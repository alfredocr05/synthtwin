"""Every spreadsheet kind a researcher holds is read, never refused (lane FORMATS-1).

The owner's words of 2026-12-03: "My real tables can be Excel, Parquet,
or anything! You should not refuse." The workbook kinds still refused
before this lane -- the old `.xls` (Excel 97-2003), the binary `.xlsb` and
the OpenDocument `.ods` -- are read here into the cells an `.xlsx`
holding the same table reads as, and whatever a workbook holds beside
the table (a notes sheet, a codebook, a second table) no longer stops
the run. Every workbook is invented and written at run time
(`excel_kinds`; the `.xlsx` by the suite's cross-check writer,
`crosscheck.fixture_writer`), never committed. Each
section names what it proves:

1. THE SAME TABLE IN EVERY KIND READS THE SAME, cell for cell, as its
   `.xlsx` (numbers stored as RK, MULRK and doubles, hundredths, text
   crossing the shared-strings records, Unicode, dates and date-times
   in both date systems, booleans, errors, styled blanks, formulas'
   cached values, repeated and covered cells).
2. THE REFUSALS LEFT ARE IN WORDS: a password, Excel 5.0/95, a compound
   file holding no workbook, a damaged file -- and none quotes a value.
3. THE SHEET READ: the visible sheet holding the most cells, or the one
   named; every other sheet holding rows is described as holding
   nothing and the run says so; the checks read the sheet the
   description read.
4. A ROW OF TOTALS under a workbook's table is refused, as a CSV's is.
5. A LARGE SHEET: the reader's cell cap is the computer's to raise, on
   every kind.
6. THE WHOLE ROUTE: an `.xls` workbook's description and twin are its
   `.xlsx`'s, byte for byte and cell for cell.
"""

import contextlib
import datetime
import io
import json
import pathlib
import random
import sys
import typing

import pytest

import crosscheck
import excel_kinds as kinds
from synthtwin import errors, reading, sizing, twin_checks, workbook

ROWS = 300
WRITERS = {"xls": kinds.write_xls, "xlsb": kinds.write_xlsb, "ods": kinds.write_ods}


def _quiet(argv: "list[str]") -> "tuple[int, str]":
    """Run one synthtwin command in this process: its exit code and everything it said."""
    from synthtwin import cli

    out, err = io.StringIO(), io.StringIO()
    before = sys.argv
    sys.argv = ["synthtwin"] + argv
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = cli.main()
    except SystemExit as stop:
        code = 0 if stop.code is None else int(stop.code)
    finally:
        sys.argv = before
    return code, out.getvalue() + err.getvalue()


def _table(rows: int = ROWS, seed: int = 3) -> "list[list[object]]":
    """An invented visit table: names, then rows of every class a cell holds."""
    draw = random.Random(seed)
    start = datetime.date(2019, 1, 1)
    out: "list[list[object]]" = [["pid", "age", "dose", "weight", "admit", "seen", "site", "note", "flag", "big", "empty"]]
    for at in range(rows):
        note = ("Δζ-" * (at % 5)) + "café " + "x" * (at % 61) if at % 4 else "n"
        out += [[
            f"P{draw.randint(1, rows // 3):05d}",
            draw.randint(18, 95),
            draw.randint(1, 4000) / 100,
            round(draw.gauss(80, 12), 3),
            start + datetime.timedelta(days=draw.randint(0, 1500)),
            datetime.datetime(2020, 5, 1, 7, 30) + datetime.timedelta(minutes=draw.randint(0, 900_000)),
            draw.choice(["north", "south", "east"]),
            note,
            draw.random() < 0.5,
            round(draw.randint(10**10, 10**12) / 7, 3),
            kinds.Blank() if at % 9 == 0 else None,
        ]]
    return out


def _xlsx(path: pathlib.Path, sheets: "list[kinds.Sheet]", date1904: bool = False) -> pathlib.Path:
    """The same sheets as an `.xlsx`, written by the suite's cross-check writer with the formats the other writers use."""
    writer: "typing.Any" = crosscheck.fixture_writer()
    book = writer.Workbook()
    book.remove(book.active)
    if date1904:
        book.epoch = writer.utils.datetime.CALENDAR_MAC_1904
    for sheet in sheets:
        page = book.create_sheet(sheet.name)
        if sheet.hidden:
            page.sheet_state = "hidden"
        for r, row in enumerate(sheet.rows):
            for c, value in enumerate(row):
                if value is None:
                    continue
                cell = page.cell(row=r + 1, column=c + 1)
                if isinstance(value, kinds.Blank):
                    cell.number_format = "General"
                    cell.font = writer.styles.Font(bold=True)
                    continue
                cell.value = value
                if isinstance(value, datetime.datetime):
                    cell.number_format = "yyyy-mm-dd hh:mm:ss"
                elif isinstance(value, datetime.date):
                    cell.value = datetime.datetime(value.year, value.month, value.day)
                    cell.number_format = "yyyy-mm-dd"
    book.save(path)
    return path


def _cells(path: pathlib.Path, **options: object) -> "tuple[list[str], list[list[str]], reading.Table]":
    table = reading.read_table(str(path), in_groups=True, **options)  # type: ignore[arg-type]
    return list(table.column_names), [list(reading.column_values(table, at)) for at in range(len(table.column_names))], table


# -- 1. the same table in every kind reads the same ------------------------


@pytest.mark.parametrize("kind", sorted(WRITERS))
@pytest.mark.parametrize("date1904", [False, True])
def test_each_kind_reads_as_its_xlsx_cell_for_cell(tmp_path: pathlib.Path, kind: str, date1904: bool) -> None:
    sheets = [kinds.Sheet("Data", _table())]
    source = tmp_path / f"visits.{kind}"
    source.write_bytes(WRITERS[kind](sheets, date1904=date1904))
    names, columns, table = _cells(source)
    want_names, want_columns, want = _cells(_xlsx(tmp_path / "visits.xlsx", sheets, date1904))
    assert names == want_names
    assert table.n_rows == want.n_rows == ROWS
    for at in range(len(names)):
        assert columns[at] == want_columns[at], names[at]
    # ...and the sheet's date system, where the other kind keeps one.
    assert table.book is not None and want.book is not None
    if kind != "ods":
        assert table.book.epoch_1904 == date1904
    assert table.book.book_kind == kind


def test_a_small_workbook_kept_in_the_compound_files_mini_stream_is_read(tmp_path: pathlib.Path) -> None:
    """A workbook stream under 4096 bytes is kept in 64-byte mini sectors; it reads as the same table kept in regular ones."""
    rows: "list[list[object]]" = [["id", "n"]] + [[f"r{at}", at * 1.5] for at in range(40)]
    small = kinds.write_xls([kinds.Sheet("Data", rows)], small=True)
    assert len(small) < 4096 + 5 * 512
    (tmp_path / "small.xls").write_bytes(small)
    (tmp_path / "large.xls").write_bytes(kinds.write_xls([kinds.Sheet("Data", rows)]))
    assert _cells(tmp_path / "small.xls", first_row=reading.FIRST_ROW_NAMES)[1] == _cells(
        tmp_path / "large.xls", first_row=reading.FIRST_ROW_NAMES)[1]


def test_shared_strings_crossing_their_records_read_whole(tmp_path: pathlib.Path) -> None:
    """Excel splits a long shared string across CONTINUE records, a flags byte of its own at each; every text reads whole."""
    rows = _table(400)
    for room in (8224, 97, 31):
        source = tmp_path / f"crossing-{room}.xls"
        source.write_bytes(kinds.write_xls([kinds.Sheet("Data", rows)], sst_room=room))
        names, columns, _table_read = _cells(source)
        notes = columns[names.index("note")]
        assert notes == [row[7] for row in rows[1:]], room


def test_numbers_stored_as_rk_mulrk_and_hundredths_read_as_their_doubles(tmp_path: pathlib.Path) -> None:
    values = [0, 1, -1, 536870911, -536870912, 0.25, 12.34, -0.07, 1e-07, 123456789.123, 2**40]
    rows: "list[list[object]]" = [["a", "b", "c"]] + [[value, value, value] for value in values]
    for kind in sorted(WRITERS):
        source = tmp_path / f"numbers.{kind}"
        source.write_bytes(WRITERS[kind]([kinds.Sheet("Data", rows)]))
        _names, columns, _table_read = _cells(source, first_row=reading.FIRST_ROW_NAMES)
        for column in columns:
            assert [float(text) for text in column] == [float(value) for value in values], kind


def test_formulas_errors_and_blanks_are_the_cells_an_xlsx_holds(tmp_path: pathlib.Path) -> None:
    rows: "list[list[object]]" = [["n", "s", "b", "e", "blank", "nothing"]]
    rows += [[kinds.Formula(2.5 * at), kinds.Formula(f"s{at}"), kinds.Formula(at % 2 == 0), kinds.Error("#DIV/0!"), kinds.Blank(),
              kinds.Formula("")]
             for at in range(30)]
    for kind, read in (("xls", workbook.compound_book), ("xlsb", None)):
        data = WRITERS[kind]([kinds.Sheet("Data", rows)])
        if read is not None:
            book = read(data, "x")
        else:
            source = tmp_path / "f.xlsb"
            source.write_bytes(data)
            book = workbook.binary_book(reading.opened_workbook(str(source), "x"), "x")
        cells = book.pages[book.sheets[0].part][0]
        by_place = {(cell.row, cell.column): cell for cell in cells}
        first = [by_place[(2, column)] for column in range(1, 7)]
        assert [cell.kind for cell in first] == [
            workbook.CELL_NUMBER, workbook.CELL_TEXT, workbook.CELL_BOOLEAN, workbook.CELL_ERROR, workbook.CELL_BLANK,
            workbook.CELL_EMPTY,
        ], kind
        assert [cell.text for cell in first[:4]] == ["0", "s0", workbook.BOOLEAN_TRUE, "#DIV/0!"], kind
        assert [cell.formula for cell in first] == [True, True, True, False, False, True], kind
        assert first[4].cached is False and first[0].cached is True


def test_an_opendocument_sheet_repeats_covers_and_annotates_as_a_spreadsheet_writes(tmp_path: pathlib.Path) -> None:
    """Repeated rows and cells written out, covered (merged) cells absent, an annotation no part of its cell."""
    content = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<office:document-content xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
        'xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0" '
        'xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0"><office:body><office:spreadsheet>'
        '<table:table table:name="Data">'
        '<table:table-row><table:table-cell office:value-type="string"><text:p>a</text:p></table:table-cell>'
        '<table:table-cell office:value-type="string"><office:annotation><text:p>NOT A VALUE</text:p></office:annotation>'
        '<text:p>b</text:p></table:table-cell></table:table-row>'
        '<table:table-row table:number-rows-repeated="3">'
        '<table:table-cell table:number-columns-repeated="2" office:value-type="float" office:value="7">'
        '<office:annotation><text:p>NOT A VALUE</text:p></office:annotation><text:p>7</text:p></table:table-cell>'
        '</table:table-row>'
        '<table:table-row><table:table-cell table:number-columns-spanned="2" office:value-type="string">'
        '<text:p>wide <text:s text:c="2"/>text</text:p></table:table-cell><table:covered-table-cell/></table:table-row>'
        '<table:table-row table:number-rows-repeated="1048000"><table:table-cell table:number-columns-repeated="16384"/></table:table-row>'
        "</table:table></office:spreadsheet></office:body></office:document-content>"
    )
    buffer = io.BytesIO()
    import zipfile

    with zipfile.ZipFile(buffer, "w") as bundle:
        bundle.writestr("mimetype", "application/vnd.oasis.opendocument.spreadsheet")
        bundle.writestr("content.xml", content)
    book = workbook.opendocument_book({"mimetype": b"application/vnd.oasis.opendocument.spreadsheet",
                                       "content.xml": content.encode("utf-8")}, "x")
    cells = book.pages[book.sheets[0].part][0]
    assert [(cell.row, cell.column, cell.text) for cell in cells] == [
        (1, 1, "a"), (1, 2, "b"), (2, 1, "7"), (2, 2, "7"), (3, 1, "7"), (3, 2, "7"), (4, 1, "7"), (4, 2, "7"),
        (5, 1, "wide   text"),
    ]


# -- 2. the refusals left, in words ----------------------------------------


@pytest.mark.parametrize(
    "shape, words",
    [
        ("password", "protected by a password"),
        ("encrypted", "protected by a password"),
        ("excel95", "Excel 95 or earlier"),
        ("book", "Excel 95 or earlier"),
        ("document", "holds no workbook"),
        ("damaged", "could not be opened"),
    ],
)
def test_the_compound_files_left_are_refused_in_words(tmp_path: pathlib.Path, shape: str, words: str) -> None:
    sheets = [kinds.Sheet("Data", _table(50))]
    if shape == "password":
        data = kinds.write_xls(sheets, password=True)
    elif shape == "encrypted":
        data = kinds._cfb(b"\x00" * 5000, "EncryptionInfo")
    elif shape == "excel95":
        data = kinds.write_xls(sheets, version=0x0500)
    elif shape == "book":
        data = kinds.write_xls(sheets, stream_name="Book")
    elif shape == "document":
        data = kinds.write_xls(sheets, stream_name="WordDocument")
    else:
        data = kinds.write_xls(sheets)[:3000]
    source = tmp_path / "table.xls"
    source.write_bytes(data)
    with pytest.raises(errors.ProfileError) as raised:
        reading.read_table(str(source))
    said = f"{raised.value}"
    assert words in said, said
    assert "P0" not in said and "café" not in said


@pytest.mark.parametrize("kind", ["xlsb", "ods"])
def test_a_damaged_package_of_the_other_kinds_is_refused_in_words(tmp_path: pathlib.Path, kind: str) -> None:
    data = WRITERS[kind]([kinds.Sheet("Data", _table(50))])
    import zipfile

    damaged = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(data)) as source, zipfile.ZipFile(damaged, "w") as target:
        for name in source.namelist():
            body = source.read(name)
            if name.endswith(("sheet1.bin", "content.xml")):
                body = body[: len(body) // 2]
            target.writestr(name, body)
    path = tmp_path / f"table.{kind}"
    path.write_bytes(damaged.getvalue())
    with pytest.raises(errors.ProfileError) as raised:
        reading.read_table(str(path))
    assert "could not be" in f"{raised.value}" or "is not" in f"{raised.value}", f"{raised.value}"


# -- 3. the sheet read -------------------------------------------------------


def test_the_sheet_holding_the_most_cells_is_read_and_the_others_described_empty(tmp_path: pathlib.Path) -> None:
    notes = kinds.Sheet("Notes", [["Extract notes"], ["Rows are visits."], ["See the protocol."]])
    small = kinds.Sheet("Summary", [["group", "count"]] + [[f"g{at}", at] for at in range(40)])
    hidden = kinds.Sheet("Old", _table(600, seed=9), hidden=True)
    for kind in sorted(WRITERS):
        source = tmp_path / f"book.{kind}"
        source.write_bytes(WRITERS[kind]([notes, hidden, kinds.Sheet("Data", _table()), small]))
        table = reading.read_table(str(source))
        assert table.book is not None
        assert table.book.chosen == "Data", kind
        assert table.n_rows == ROWS
        assert table.book.chosen_by_size
        # Notes and Summary hold rows: described as holding nothing, so the
        # twin writes them empty; the hidden sheet is passed over for the
        # table, though it is larger, and is described the same way.
        assert table.book.tables_elsewhere == (1, 2, 4), kind
        assert table.book.sheet_extents == ((0, 0), (0, 0), None, (0, 0)), kind
        named = reading.read_table(str(source), sheet="Summary")
        assert named.book is not None and named.book.chosen == "Summary" and named.n_rows == 40
        assert not named.book.chosen_by_size


def test_a_title_sheet_of_one_row_is_carried_by_its_shape_and_not_read_as_the_table(tmp_path: pathlib.Path) -> None:
    source = tmp_path / "titled.xlsx"
    _xlsx(source, [kinds.Sheet("Title", [["Visit extract", "", "2024"]]), kinds.Sheet("Data", _table())])
    table = reading.read_table(str(source))
    assert table.book is not None and table.book.chosen == "Data"
    assert table.book.sheet_extents == ((1, 3), None)
    assert table.book.tables_elsewhere == ()


def test_the_run_says_which_sheet_it_read_and_what_the_twin_holds_on_the_others(tmp_path: pathlib.Path) -> None:
    from synthtwin import cli

    notes = kinds.Sheet("Notes", [["Extract notes"], ["Rows are visits."]])
    source = tmp_path / "book.xlsx"
    _xlsx(source, [notes, kinds.Sheet("Data", _table())])
    said: "list[str]" = []

    class Session:
        sheets_said = False

    original = cli._warn
    try:
        cli._warn = lambda message, caution="", column="", step="": said.append(f"{caution}|{message}")  # type: ignore[assignment]
        cli._sheets_said(reading.read_table(str(source)), str(source))
    finally:
        cli._warn = original  # type: ignore[assignment]
    assert len(said) == 1
    assert said[0].startswith("sheets-not-described|")
    assert "'Data'" in said[0] and "'Notes'" in said[0] and "EMPTY" in said[0] and "--sheet" in said[0]


def test_the_checks_read_the_sheet_the_description_read(tmp_path: pathlib.Path) -> None:
    """The carried item of lane POLISH-1: `synthtwin check` refused a workbook with a notes sheet even with --sheet."""
    notes = kinds.Sheet("Notes", [["Extract notes"], ["Rows are visits."]])
    source = tmp_path / "book.xlsx"
    _xlsx(source, [notes, kinds.Sheet("Data", _table())])
    outcome = twin_checks.run_checks(str(source), str(source), small_tables_refused=False, sheet="Data")
    assert outcome.checks
    # ...the sheet NAMED, where it is not the one holding the most cells: the
    # real workbook read there, its one-sheet twin beside it.
    other = kinds.Sheet("Other", [["code", "label"]] + [[f"c{at}", f"l{at}"] for at in range(2500)])
    real = tmp_path / "real.xlsx"
    _xlsx(real, [notes, kinds.Sheet("Data", _table()), other])
    twin = tmp_path / "twin.xlsx"
    _xlsx(twin, [kinds.Sheet("Data", _table(seed=8))])
    assert twin_checks.run_checks(str(real), str(twin), small_tables_refused=False, sheet="Data").checks
    with pytest.raises(errors.ProfileError):
        twin_checks.run_checks(str(real), str(twin), small_tables_refused=False, sheet="")
    described = tmp_path / "book-profile.json"
    described.write_text(json.dumps({"source": {"workbook": {"sheet_position": 2, "sheet_names": ["Notes", "Data"]}}}),
                         encoding="utf-8", newline="\n")
    assert twin_checks.sheet_described(str(described)) == "Data"
    described.write_text(json.dumps({"source": {"workbook": {"sheet_position": 2, "sheet_names": ["Notes", None]}}}),
                         encoding="utf-8", newline="\n")
    assert twin_checks.sheet_described(str(described)) == ""
    assert twin_checks.sheet_described(str(tmp_path / "missing.json")) == ""


# -- 4. a row of totals ------------------------------------------------------


@pytest.mark.parametrize("kind", ["xlsx", "xls"])
def test_a_row_of_totals_under_a_workbook_table_is_refused_in_words(tmp_path: pathlib.Path, kind: str) -> None:
    rows = _table(150)
    rows += [["Total", sum(row[1] for row in rows[1:]), None, None, None, None, None, None, None, None, None]]  # type: ignore[misc]
    source = tmp_path / f"totals.{kind}"
    if kind == "xls":
        source.write_bytes(kinds.write_xls([kinds.Sheet("Data", rows)]))
    else:
        _xlsx(source, [kinds.Sheet("Data", rows)])
    with pytest.raises(errors.ProfileError) as raised:
        reading.read_table(str(source))
    assert "names a total" in f"{raised.value}"
    # ...and a table whose LAST row is not the only one naming a total is read.
    rows[5][0] = "Total"
    source.write_bytes(kinds.write_xls([kinds.Sheet("Data", rows)])) if kind == "xls" else _xlsx(source, [kinds.Sheet("Data", rows)])
    assert reading.read_table(str(source)).n_rows == 151


# -- 5. a large sheet ----------------------------------------------------------


@pytest.mark.parametrize("kind", ["xlsx", "xls", "xlsb", "ods"])
def test_the_cell_cap_is_the_computers_to_raise(tmp_path: pathlib.Path, kind: str, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(workbook, "MAXIMUM_CELLS", 1000)
    sheets = [kinds.Sheet("Data", _table())]
    source = tmp_path / f"big.{kind}"
    if kind == "xlsx":
        _xlsx(source, sheets)
    else:
        source.write_bytes(WRITERS[kind](sheets))
    with pytest.raises(errors.ProfileError) as raised:
        reading.read_table(str(source))
    assert "more than 1000 cells" in f"{raised.value}"
    table = reading.read_table(str(source), workbook_cells=10_000)
    assert table.n_rows == ROWS
    with pytest.raises(errors.ProfileError) as again:
        reading.read_table(str(source), workbook_cells=2_000)
    assert "more than 2000 cells" in f"{again.value}"


def test_the_computers_workbook_cells_are_its_budget_over_a_cells_cost() -> None:
    gib = 1024 ** 3
    assert sizing.workbook_cells_most(8 * gib) == 8 * gib * 3 // 4 // sizing.WORKBOOK_CELL_BYTES
    assert sizing.workbook_cells_most(None) == sizing.workbook_cells_most(sizing.ORDINARY_INSTALLED_BYTES)
    assert sizing.workbook_cells_most(8 * gib) > workbook.MAXIMUM_CELLS


# -- 6. the whole route --------------------------------------------------------


def _places(folder: pathlib.Path) -> "typing.Any":
    """The run's own installation's private folder, as `reliability_battery.installed` makes it."""
    from synthtwin import inside, installation

    return inside.Places(pathlib.Path(folder, "installation", "synthtwin", "inside"), (), (),
                         installation.system_name(), ())


def _command(folder: pathlib.Path, argv: "list[str]") -> "tuple[int, str]":
    """One command in an installation of its own (the battery's test key), its inside record kept there."""
    import reliability_battery as battery
    from synthtwin import cli, inside

    said = io.StringIO()
    with pytest.MonkeyPatch.context() as patch, battery.installed(folder):
        patch.setattr(inside, "default_places", lambda: _places(folder))
        with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
            code = cli.main(argv)
    return int(code), said.getvalue()


def test_an_xls_workbook_is_described_and_twinned_as_its_xlsx_is(tmp_path: pathlib.Path) -> None:
    """20,000 rows (the table floor): the description byte for byte, the twin cell for cell, drawn from the record, an .xlsx."""
    sheets = [kinds.Sheet("Data", _table(20_000, seed=11))]
    folders = {}
    for kind in ("xls", "xlsx"):
        folder = tmp_path / kind
        out = folder / "table" / "out"
        out.mkdir(parents=True)
        source = folder / "table" / f"visits.{kind}"
        if kind == "xls":
            source.write_bytes(kinds.write_xls(sheets))
        else:
            _xlsx(source, sheets)
        code, said = _command(folder, ["profile", str(source), "--person", "pid", "--out-dir", str(out)])
        assert code == 0, said[-800:]
        if kind == "xls":
            assert "Excel 97-2003 workbook (.xls)" in said and "written as an Excel workbook (.xlsx)" in said
        code, said = _command(folder, ["generate", str(out / "visits-profile.json"), "--out-dir", str(out)])
        assert code == 0, said[-800:]
        assert "THIS TWIN WAS DRAWN FROM THE INSIDE RECORD" in said
        folders[kind] = out
    assert (folders["xls"] / "visits-profile.json").read_bytes() == (folders["xlsx"] / "visits-profile.json").read_bytes()
    twin = folders["xls"] / "visits-twin.xlsx"
    assert twin.is_file()
    _n, theirs, _t = _cells(twin)
    _n, ours, _t = _cells(folders["xlsx"] / "visits-twin.xlsx")
    assert theirs == ours


@pytest.mark.parametrize("ending", [".xls", ".xlsb", ".ods"])
def test_doctor_weighs_every_workbook_kind_at_the_readers_bound(tmp_path: pathlib.Path, ending: str) -> None:
    """`synthtwin doctor` knows a workbook by its name's ending; the other kinds are workbooks too."""
    from synthtwin import cli

    book = tmp_path / f"clinic{ending}"
    book.write_bytes(b"\x00" * 5000)
    small = cli._check_table(str(book), 512 * 1024 * 1024)
    assert "size does not say" in small.line
    plain = tmp_path / "clinic.csv"
    plain.write_bytes(b"\x00" * 5000)
    assert "size does not say" not in cli._check_table(str(plain), 512 * 1024 * 1024).line


def test_a_stored_double_is_spelt_as_a_spreadsheet_stores_it() -> None:
    """Whole values in figures, the shortest text otherwise, an exponent as Excel writes one (and as an .xlsx it saved reads)."""
    assert workbook._number_spelling(70.0) == "70"
    assert workbook._number_spelling(0.0) == "0"
    assert workbook._number_spelling(12.34) == "12.34"
    assert workbook._number_spelling(1e-07) == "1E-7"
    assert workbook._number_spelling(1.5e20) == "1.5E+20"
    assert workbook._number_spelling(-2.5e-12) == "-2.5E-12"


@pytest.mark.parametrize("command", ["profile", "validate"])
def test_the_commands_read_a_workbook_as_large_as_the_computer_holds(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, command: str
) -> None:
    """The cap a run reads under is the computer's (`sizing.workbook_cells_most`), on describe and on check alike."""
    source = tmp_path / "table" / "visits.xls"
    source.parent.mkdir()
    source.write_bytes(kinds.write_xls([kinds.Sheet("Data", _table())]))
    if command == "validate":
        code, said = _quiet(["profile", str(source)])
        assert code == 0, said[-600:]
    monkeypatch.setattr(workbook, "MAXIMUM_CELLS", 1000)
    for at, most in enumerate((None, 0)):
        if most is not None:
            monkeypatch.setattr(sizing, "workbook_cells_most", lambda installed: 0)
        out = tmp_path / f"out-{at}"
        out.mkdir()
        if command == "profile":
            code, said = _quiet(["profile", str(source), "--out-dir", str(out)])
        else:
            code, said = _quiet(["validate", str(source.parent / "visits-profile.json"), "--twin", str(source),
                                 "--out-dir", str(out)])
        if most is None:
            # Read (a table this small may miss an obligation of its own: 3).
            assert code in (0, 3), said[-600:]
        else:
            assert code == 1 and "more than 1000 cells" in said, said[-600:]


# -- 7. a page of markup a system saved as a workbook ------------------------


def _page(rows: "list[list[object]]", attributes: str = ' xmlns:o="urn:schemas-microsoft-com:office:office"') -> bytes:
    """A web page holding the table, as a system's "export to Excel" writes one (numbers marked as Excel marks them)."""
    out = [f"<html{attributes}><head><style>td {{ mso-number-format: General; }}</style>"
           "<script>var t = '<table><tr><td>not a cell</td></tr></table>';</script></head><body>",
           "<!-- <table><tr><td>a comment</td></tr></table> -->", "<table border=1>"]
    for at, row in enumerate(rows):
        cells = []
        for value in row:
            if at == 0:
                cells += [f"<th>{value}</th>"]
            elif isinstance(value, float):
                cells += [f'<td x:num="{value!r}">{value:,.2f}</td>']
            else:
                text = "" if value is None else f"{value}"
                cells += ["<td>" + text.replace("&", "&amp;").replace("<", "&lt;") + "</td>"]
        out += ["\n  <tr>" + "\n    ".join(cells) + "</tr>"]
    out += ["</table></body></html>"]
    return "".join(out).encode("utf-8")


def test_a_web_page_saved_as_a_workbook_is_read_as_its_table(tmp_path: pathlib.Path) -> None:
    """Its cells as a spreadsheet opening it reads them: numbers Excel marks or writes plainly, text, codes kept as text."""
    rows: "list[list[object]]" = [["pid", "dose", "code", "note"]]
    rows += [[f"P{at:04d}", at * 12.5 + 0.25, f"0{at % 900:03d}", f"a & b < c {at}"] for at in range(150)]
    source = tmp_path / "export.xls"
    source.write_bytes(_page(rows))
    names, columns, table = _cells(source)
    assert names == ["pid", "dose", "code", "note"] and table.n_rows == 150
    assert columns[1] == [workbook._number_spelling(row[1]) for row in rows[1:]]  # type: ignore[arg-type]
    assert columns[2] == [row[2] for row in rows[1:]]
    assert columns[3] == [row[3] for row in rows[1:]]
    assert table.book is not None and table.book.book_kind == workbook.BOOK_KIND_HTML
    # ...one table: the script's and the comment's text hold none.
    assert len(table.book.sheets) == 1


def test_a_web_page_s_spans_breaks_and_references_read_as_a_spreadsheet_shows_them() -> None:
    page = (
        "<table><tr><th>a</th><th>b</th><th>c</th></tr>"
        "<tr><td rowspan=2>x</td><td colspan=2>wide</td>"
        "<tr><td>1</td><td>2<br>more &#233;l&#xE8;ve&nbsp;one</td></tr>"
        "<tr><td>3<!-- a note: <b>x</b> --><td>4<td>5</table>"
        "<table><tr><td>small</td></tr></table>"
    ).encode("utf-8")
    book = workbook.markup_book(page, "x")
    assert [entry.name for entry in book.sheets] == ["Table 1", "Table 2"]
    cells = book.pages[book.sheets[0].part][0]
    assert [(cell.row, cell.column, cell.text) for cell in cells] == [
        (1, 1, "a"), (1, 2, "b"), (1, 3, "c"), (2, 1, "x"), (2, 2, "wide"), (3, 2, "1"), (3, 3, "2\nmore élève one"),
        (4, 1, "3"), (4, 2, "4"), (4, 3, "5"),
    ]
    with pytest.raises(errors.ProfileError) as raised:
        workbook.markup_book(b"<html><body><p>No table.</p></body></html>", "x")
    assert "web page or markup" in f"{raised.value}"


def test_a_page_whose_html_element_carries_attributes_is_no_table_of_one_column(tmp_path: pathlib.Path) -> None:
    """The silent misreading the eight opening bytes made: `<html xm` was no markup, so the page became one column."""
    rows: "list[list[object]]" = [["pid", "n"]] + [[f"P{at}", at] for at in range(120)]
    source = tmp_path / "export.xls"
    source.write_bytes(_page(rows))
    table = reading.read_table(str(source), in_groups=True)
    assert table.column_names == ["pid", "n"] and table.n_rows == 120


def _spreadsheetml(rows: "list[list[object]]", hidden_first: bool = True) -> bytes:
    """An Excel 2003 XML workbook (SpreadsheetML), as SAS's ExcelXP and older exports write one."""
    head = (
        '<?xml version="1.0"?>\n<?mso-application progid="Excel.Sheet"?>\n'
        '<Workbook xmlns="urn:schemas-microsoft-com:office:spreadsheet" xmlns:x="urn:schemas-microsoft-com:office:excel" '
        'xmlns:ss="urn:schemas-microsoft-com:office:spreadsheet">'
        '<Styles><Style ss:ID="d"><NumberFormat ss:Format="Short Date"/></Style>'
        '<Style ss:ID="t"><NumberFormat ss:Format="yyyy\\-mm\\-dd\\ hh:mm:ss"/></Style></Styles>'
    )
    hidden = (
        '<Worksheet ss:Name="Old"><Table><Row><Cell><Data ss:Type="String">old</Data></Cell></Row>'
        + "".join(f'<Row><Cell><Data ss:Type="Number">{at}</Data></Cell></Row>' for at in range(500))
        + '</Table><WorksheetOptions xmlns="urn:schemas-microsoft-com:office:excel"><Visible>SheetHidden</Visible>'
        "</WorksheetOptions></Worksheet>"
    ) if hidden_first else ""
    body = ['<Worksheet ss:Name="Data"><Table>']
    for at, row in enumerate(rows):
        cells = []
        for value in row:
            if value is None:
                cells += ['<Cell ss:StyleID="d"/>']
            elif at == 0 or isinstance(value, str):
                cells += [f'<Cell><Data ss:Type="String">{value}</Data></Cell>']
            elif isinstance(value, bool):
                cells += [f'<Cell><Data ss:Type="Boolean">{int(value)}</Data></Cell>']
            elif isinstance(value, datetime.datetime):
                cells += [f'<Cell ss:StyleID="t"><Data ss:Type="DateTime">{value.isoformat()}.000</Data></Cell>']
            elif isinstance(value, datetime.date):
                cells += [f'<Cell ss:StyleID="d"><Data ss:Type="DateTime">{value.isoformat()}T00:00:00.000</Data></Cell>']
            elif isinstance(value, kinds.Error):
                cells += [f'<Cell ss:Formula="=1/0"><Data ss:Type="Error">{value.code}</Data></Cell>']
            else:
                cells += [f'<Cell><Data ss:Type="Number">{value!r}</Data></Cell>']
        body += ["<Row>" + "".join(cells) + "</Row>"]
    body += ["</Table></Worksheet></Workbook>"]
    return (head + hidden + "".join(body)).encode("utf-8")


def test_an_excel_2003_xml_workbook_reads_as_its_xlsx(tmp_path: pathlib.Path) -> None:
    rows = [[row[at] for at in (0, 1, 2, 4, 5, 6, 8)] for row in _table()]
    source = tmp_path / "export.xml"
    source.write_bytes(_spreadsheetml(rows))
    names, columns, table = _cells(source)
    assert table.book is not None and table.book.chosen == "Data" and table.book.book_kind == workbook.BOOK_KIND_XML
    assert table.book.sheets[0].state == "hidden"
    want_names, want_columns, _want = _cells(_xlsx(tmp_path / "export.xlsx", [kinds.Sheet("Data", rows)]))
    assert names == want_names
    for at in range(len(names)):
        if names[at] in ("admit", "seen"):
            # The date and date-time columns: the same days and moments,
            # each wearing the format the XML workbook's own style names.
            assert [cell[:10] for cell in columns[at]] == [cell[:10] for cell in want_columns[at]], names[at]
        else:
            assert columns[at] == want_columns[at], names[at]


def test_every_workbook_kind_is_described_under_its_tables_own_name() -> None:
    """`visits.xls`, `.xlsb`, `.ods`, `.xml`, `.html` are described into `visits-profile.json`, as `visits.xlsx` is."""
    from synthtwin import profile

    for ending in (".xlsx", ".xlsm", ".xls", ".xlsb", ".ods", ".xml", ".html", ".htm", ".XLS"):
        assert profile.table_stem("visits" + ending) == "visits", ending
    assert profile.table_stem("visits.notes.xls") == "visits.notes"
