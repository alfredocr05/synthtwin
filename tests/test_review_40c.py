"""Release 40c's outside review: the items its one fix round answers, each red on the change taken back.

The review (one pass) of lanes FORMATS-1 and C2NAME on release 40b raised
nineteen items. These cases hold the fixed ones: a note in an Excel 2003
XML cell or inside an OpenDocument cell's paragraph read as the cell's
text (items 1, 2 -- a header could carry a person's name into the twin);
the checks reading another sheet of the real workbook where the
description withholds the sheet's name (item 4); an `.xlsb` cell written
as a short record, or a pane frozen without a split, read as nothing or
as the wrong header (items 8, 9); OpenDocument durations of days, dates
with a zone and elapsed times read as nothing or as clocks, and a number
style's least count of figures dropped (items 10, 11, 12); a sector-table
sector listed twice, a sheet's cap counted only after every cell is held,
a run of continuation records built again at each one, and a page's spans
held outside the cap (items 14 to 17); and a damaged file stopping the run
with the language's own error, no words (item 18). Each docstring names the
mutant that turns it red.
"""

from __future__ import annotations

import io
import json
import pathlib
import struct
import time
import typing
import zipfile

import pytest

import excel_kinds as kinds
import test_excel_kinds as made
from synthtwin import cli, errors, reading, twin_checks, workbook

_SS_HEAD = (
    '<?xml version="1.0"?>\n<?mso-application progid="Excel.Sheet"?>\n'
    '<Workbook xmlns="urn:schemas-microsoft-com:office:spreadsheet" xmlns:x="urn:schemas-microsoft-com:office:excel" '
    'xmlns:ss="urn:schemas-microsoft-com:office:spreadsheet" xmlns:html="http://www.w3.org/TR/REC-html40">'
)
_ODF_HEAD = (
    '<?xml version="1.0" encoding="UTF-8"?>'
    '<office:document-content xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
    'xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0" '
    'xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0" '
    'xmlns:style="urn:oasis:names:tc:opendocument:xmlns:style:1.0" '
    'xmlns:number="urn:oasis:names:tc:opendocument:xmlns:datastyle:1.0">'
)
_ODF_MIME = b"application/vnd.oasis.opendocument.spreadsheet"


def _cells(book: workbook.Book) -> "list[workbook.Cell]":
    return list(book.pages[book.sheets[0].part][0])


def _ods(body: str, styles: str = "") -> workbook.Book:
    content = (
        _ODF_HEAD + "<office:automatic-styles>" + styles + "</office:automatic-styles>"
        "<office:body><office:spreadsheet><table:table table:name=\"Data\">" + body
        + "</table:table></office:spreadsheet></office:body></office:document-content>"
    )
    return workbook.opendocument_book({"mimetype": _ODF_MIME, "content.xml": content.encode("utf-8")}, "x")


# -- items 1 and 2: a note is no part of its cell ----------------------------------------------------------------------


def test_an_excel_2003_xml_cell_s_comment_is_no_part_of_its_text_or_its_number() -> None:
    """Item 1 (Critical): a header's note joined its text, and a number beside a note became text.

    MUTANT: `walk.comment` never counted (the comment's `Data` read as the
    cell's): red -- the header reads `statusNOT A VALUE` and the number
    becomes a text.
    """
    page = (
        _SS_HEAD + '<Worksheet ss:Name="Data"><Table>'
        '<Row><Cell><Data ss:Type="String">status</Data><Comment ss:Author="x">'
        '<ss:Data><html:B>NOT A VALUE</html:B></ss:Data></Comment></Cell>'
        '<Cell><Data ss:Type="String">n</Data></Cell></Row>'
        '<Row><Cell><Data ss:Type="String">ok</Data></Cell>'
        '<Cell><Data ss:Type="Number">17</Data><Comment><ss:Data>NOT A VALUE</ss:Data></Comment></Cell></Row>'
        "</Table></Worksheet></Workbook>"
    ).encode("utf-8")
    cells = _cells(workbook.markup_book(page, "x"))
    assert [(cell.row, cell.column, cell.kind, cell.text) for cell in cells] == [
        (1, 1, workbook.CELL_TEXT, "status"), (1, 2, workbook.CELL_TEXT, "n"),
        (2, 1, workbook.CELL_TEXT, "ok"), (2, 2, workbook.CELL_NUMBER, "17"),
    ]


def test_an_opendocument_note_inside_the_cell_s_paragraph_is_no_part_of_its_text() -> None:
    """Item 2 (Critical): a note standing INSIDE the paragraph, as ODF allows, joined the header's text.

    MUTANT: `_odf_texted` reading text inside an annotation: red.
    """
    book = _ods(
        '<table:table-row><table:table-cell office:value-type="string"><text:p>status<office:annotation>'
        "<text:p>NOT A VALUE</text:p></office:annotation></text:p></table:table-cell></table:table-row>"
    )
    assert [cell.text for cell in _cells(book)] == ["status"]


# -- item 4: the checks read the real table's sheet by its place where its name is withheld ----------------------------


def _two_sheet_book(tmp_path: pathlib.Path) -> "tuple[pathlib.Path, list[list[object]]]":
    """A workbook whose larger first sheet `Data` and second sheet `Visits` hold the same columns: Visits' rows returned."""
    visits = made._table(300, seed=2)
    path = tmp_path / "table.xlsx"
    made._xlsx(path, [kinds.Sheet("Data", made._table(2500, seed=1)), kinds.Sheet("Visits", visits)])
    return path, visits


def test_the_checks_read_the_real_sheet_by_its_place_where_the_description_withholds_its_name(tmp_path: pathlib.Path) -> None:
    """Item 4 (High): `sheet_described` gave "" for a withheld name, so the real file was read at its largest sheet.

    The twin here copies every row of `Visits`; read against `Data` it is
    compared with other people. By the place the description records, C1
    reads the copies. MUTANTS: `sheet_number` not handed to the reader
    (`_read`), or `read_parts` passing over `wanted_position`: red.
    """
    real, visits = _two_sheet_book(tmp_path)
    twin = tmp_path / "twin.xlsx"
    made._xlsx(twin, [kinds.Sheet("Visits", visits)])
    assert reading.read_table(str(real), in_groups=True, sheet_number=2).n_rows == 300
    assert reading.read_table(str(real), in_groups=True).n_rows == 2500
    by_place = twin_checks.run_checks(str(real), str(twin), small_tables_refused=False, sheet_number=2)
    copies = [check for check in by_place.checks if check.code == "C1"][0]
    assert not copies.passed, copies.lines
    with pytest.raises(errors.ProfileError) as raised:
        reading.read_table(str(real), in_groups=True, sheet_number=3, refusals=reading.REFUSALS_NAME_POSITIONS)
    assert "it has 2 sheet(s)" in f"{raised.value}"


def test_the_place_is_read_only_where_the_name_is_withheld(tmp_path: pathlib.Path) -> None:
    described = tmp_path / "table-profile.json"

    def placed(book: "dict[str, object]") -> int:
        described.write_text(json.dumps({"source": {"workbook": book}}), encoding="utf-8", newline="\n")
        return twin_checks.sheet_number_described(str(described))

    assert placed({"sheet_position": 2, "sheet_count": 2, "sheet_names": [None, None]}) == 2
    assert placed({"sheet_position": 2, "sheet_count": 2, "sheet_names": ["Notes", "Data"]}) == 0
    assert placed({"sheet_position": 1, "sheet_count": 1, "sheet_names": [None]}) == 0
    assert placed({"sheet_position": 3, "sheet_count": 2, "sheet_names": [None, None]}) == 0
    assert twin_checks.sheet_number_described(str(tmp_path / "missing.json")) == 0


def test_synthtwin_check_hands_the_place_on(tmp_path: pathlib.Path, capsys: pytest.CaptureFixture[str]) -> None:
    """`synthtwin check` reads the real table's sheet by the place its description records: the copied twin fails C1.

    MUTANT: `cli` not handing `sheet_number` to `run_checks`: the real
    file is read at `Data`, so the copied twin is not met -- red.
    """
    real, visits = _two_sheet_book(tmp_path)
    folder = tmp_path / "table-synthtwin"
    folder.mkdir()
    made._xlsx(folder / "table-twin.xlsx", [kinds.Sheet("Visits", visits)])
    (folder / "table-profile.json").write_text(
        json.dumps({"source": {"workbook": {"sheet_position": 2, "sheet_count": 2, "sheet_names": [None, None]}}}),
        encoding="utf-8", newline="\n",
    )
    code = cli.main(["check", str(real)], small_tables_refused=False)
    said = capsys.readouterr()
    assert code == 3, said.err
    assert "FAIL  C1" in said.out, said.out


# -- items 8 and 9: the binary workbook's short cell records and a pane frozen without a split ------------------------


def _xlsb_rewritten(data: bytes, change: "typing.Callable[[list[tuple[int, bytes]]], list[tuple[int, bytes]]]") -> dict:
    parts: "dict[str, bytes]" = {}
    with zipfile.ZipFile(io.BytesIO(data)) as bundle:
        for name in bundle.namelist():
            parts[name] = bundle.read(name)
    sheet = "xl/worksheets/sheet1.bin"
    parts[sheet] = b"".join(kinds._brt(kind, record) for kind, record in change(workbook._brt_records(parts[sheet])))
    return parts


def _shortened(records: "list[tuple[int, bytes]]") -> "list[tuple[int, bytes]]":
    """Every cell record whose column follows the row's previous one, as Excel's short form: no column."""
    out: "list[tuple[int, bytes]]" = []
    last = -1
    for kind, record in records:
        if kind == 0x0000:
            last = -1
        elif 0x0001 <= kind <= 0x0007:
            column = struct.unpack("<I", record[:4])[0]
            if column == last + 1:
                out += [(kind + 11, record[4:])]
                last = column
                continue
            last = column
        out += [(kind, record)]
    return out


def test_an_xlsb_cell_written_as_a_short_record_is_read_as_its_long_form_is() -> None:
    """Item 8 (High): short records (kinds 12 to 18) were passed over, so a score written so read as missing.

    MUTANT: `_SHORT_CELLS` not read: red (the short cells absent).
    """
    rows: "list[list[object]]" = [["pid", "score", "note", "flag", "dose"]]
    rows += [[f"P{at:03d}", at * 3, f"n{at % 7}", at % 2 == 0, at / 8] for at in range(40)]
    data = kinds.write_xlsb([kinds.Sheet("Data", rows)])
    long = _cells(workbook.binary_book(_xlsb_rewritten(data, lambda records: records), "x"))
    short_parts = _xlsb_rewritten(data, _shortened)
    assert sum(1 for kind, _record in workbook._brt_records(short_parts["xl/worksheets/sheet1.bin"]) if kind >= 0x000C and kind <= 0x0012) > 100
    short = _cells(workbook.binary_book(short_parts, "x"))
    assert [(cell.row, cell.column, cell.kind, cell.text) for cell in short] == [
        (cell.row, cell.column, cell.kind, cell.text) for cell in long
    ]


@pytest.mark.parametrize("flags", [0x01, 0x02, 0x03])
def test_an_xlsb_pane_frozen_without_a_split_settles_the_header_as_a_frozen_one_does(flags: int) -> None:
    """Item 9 (High): `fFrozenNoSplit` was not read, so the title row above a frozen header became the names.

    MUTANT: only the first flag read (`& 0x01`): the 0x02 case red.
    """
    rows: "list[list[object]]" = [["Report"], ["pid", "value"]] + [[f"P{at}", at] for at in range(30)]
    data = kinds.write_xlsb([kinds.Sheet("Data", rows)])
    pane = struct.pack("<ddIIIB", 0.0, 2.0, 2, 0, 2, flags)

    def frozen(records: "list[tuple[int, bytes]]") -> "list[tuple[int, bytes]]":
        return records[:1] + [(0x0097, pane)] + records[1:]

    def read(parts: "dict[str, bytes]") -> "list[str]":
        book = workbook.binary_book(parts, "x")
        found = workbook.read_parts({}, "x", book=book)
        table = workbook.table_of(found, "x")
        return list(table.names)

    assert read(_xlsb_rewritten(data, lambda records: records)) != ["pid", "value"]
    assert read(_xlsb_rewritten(data, frozen)) == ["pid", "value"]


# -- items 10, 11 and 12: OpenDocument durations, zoned dates, elapsed times and a least count of figures -------------


def test_opendocument_durations_of_days_and_dates_with_a_zone_are_read_not_dropped() -> None:
    """Item 10 (High): `P1DT12H`, `P2D` and dates ending in a zone were read as nothing; a fraction before `Z` lost.

    MUTANTS: days not read in a duration; the zone not taken off; a value
    this reader cannot place left out rather than read as its shown text:
    each red.
    """
    def row(kind: str, mark: str, value: str, shown: str) -> str:
        return (f'<table:table-row><table:table-cell office:value-type="{kind}" office:{mark}="{value}">'
                f"<text:p>{shown}</text:p></table:table-cell></table:table-row>")

    book = _ods(
        row("time", "time-value", "P1DT12H", "36:00") + row("time", "time-value", "P2D", "48:00")
        + row("time", "time-value", "PT36H00M00S", "36:00")
        + row("date", "date-value", "2024-01-02Z", "2024-01-02")
        + row("date", "date-value", "2024-01-02T03:04:05.125Z", "2024-01-02 03:04:05")
        + row("date", "date-value", "2024-01-02T03:04:05+02:00", "2024-01-02 03:04:05")
        + row("time", "time-value", "P1Y", "a year")
    )
    texts = [cell.text for cell in _cells(book)]
    seconds = (3 * 3600 + 4 * 60 + 5) / 86400
    assert texts[:3] == ["1.5", "2", "1.5"], texts
    assert texts[3] == "45293", texts
    assert float(texts[4]) == pytest.approx(45293 + seconds + 0.125 / 86400, abs=1e-9), texts
    assert float(texts[5]) == pytest.approx(45293 + seconds, abs=1e-9), texts
    assert texts[6] == "a year" and _cells(book)[6].kind == workbook.CELL_TEXT


def test_an_opendocument_elapsed_time_style_and_a_least_count_of_figures_are_kept() -> None:
    """Items 11 and 12: a time style that does not truncate is `[hh]:mm`, not a clock; five figures at least is `00000`.

    MUTANTS: `truncate-on-overflow` not read; `min-integer-digits` not read:
    each red.
    """
    styles = (
        '<number:time-style style:name="N1" number:truncate-on-overflow="false"><number:hours number:style="long"/>'
        '<number:text>:</number:text><number:minutes number:style="long"/></number:time-style>'
        '<style:style style:name="ce1" style:family="table-cell" style:data-style-name="N1"/>'
        '<number:number-style style:name="N2"><number:number number:min-integer-digits="5"/></number:number-style>'
        '<style:style style:name="ce2" style:family="table-cell" style:data-style-name="N2"/>'
    )
    book = _ods(
        '<table:table-row><table:table-cell table:style-name="ce1" office:value-type="time" '
        'office:time-value="PT36H00M00S"><text:p>36:00</text:p></table:table-cell>'
        '<table:table-cell table:style-name="ce2" office:value-type="float" office:value="7">'
        "<text:p>00007</text:p></table:table-cell></table:table-row>",
        styles,
    )
    elapsed, padded = _cells(book)
    assert (elapsed.text, elapsed.number_format) == ("1.5", "[hh]:mm")
    assert (padded.text, padded.number_format) == ("7", "00000")


# -- items 14 to 17: work bounded before the cap is reached ----------------------------------------------------------


def test_a_sector_table_sector_listed_twice_is_refused_before_any_is_read() -> None:
    """Item 14 (High): the sector-table list's count bounded its slots, not its different sectors.

    MUTANT: the repeat not refused: the file reads (red).
    """
    data = bytearray(kinds.write_xls([kinds.Sheet("Data", made._table(40))]))
    count = struct.unpack_from("<I", data, 44)[0]
    first = struct.unpack_from("<I", data, 76)[0]
    struct.pack_into("<I", data, 44, count + 1)
    struct.pack_into("<I", data, 76 + 4 * count, first)
    with pytest.raises(errors.ProfileError) as raised:
        workbook.compound_book(bytes(data), "x")
    assert "could not be opened" in f"{raised.value}"


@pytest.mark.parametrize("kind", ["xls", "xlsb"])
def test_a_binary_sheet_past_the_cap_is_refused_as_its_cells_are_gathered(kind: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """Item 15 (High): both binary readers built every cell and only then counted them against the cap.

    MUTANTS: the cap read only in `_page_of`: red (every cell built first).
    """
    rows: "list[list[object]]" = [["a", "b", "c", "d"]] + [[at, at + 1, at + 2, at + 3] for at in range(250)]
    data = (kinds.write_xls if kind == "xls" else kinds.write_xlsb)([kinds.Sheet("Data", rows)])
    monkeypatch.setattr(workbook, "MAXIMUM_CELLS", 10)
    built = [0]
    real = workbook._binary_cell

    def counted(*args: object) -> workbook.Cell:
        built[0] += 1
        return real(*args)  # type: ignore[arg-type]

    monkeypatch.setattr(workbook, "_binary_cell", counted)
    with pytest.raises(errors.ProfileError) as raised:
        if kind == "xls":
            workbook.compound_book(data, "x")
        else:
            parts: "dict[str, bytes]" = {}
            with zipfile.ZipFile(io.BytesIO(data)) as bundle:
                for name in bundle.namelist():
                    parts[name] = bundle.read(name)
            workbook.binary_book(parts, "x")
    assert "more than 10 cells" in f"{raised.value}" or "10" in f"{raised.value}"
    assert built[0] <= 40, built[0]


def test_a_run_of_continuation_records_costs_its_length() -> None:
    """Item 16 (High): each CONTINUE copied the tuple of every piece before it, so a run of them cost its square.

    MUTANT: the pieces a tuple built again at each continuation: red (a
    hundred thousand empty continuations take minutes, not a second).
    """
    def record(kind: int, data: bytes = b"") -> bytes:
        return struct.pack("<HH", kind, len(data)) + data

    stream = record(0x0809, struct.pack("<HH", 0x0600, 0x0005)) + record(0x00FC, struct.pack("<II", 0, 0))
    stream += record(0x003C) * 100_000 + record(0x000A)
    started = time.perf_counter()
    found = workbook._biff_records(stream, 0)
    assert len(found) == 3 and len(found[1].pieces) == 100_001
    assert time.perf_counter() - started < 5.0


def test_a_page_s_spans_count_against_the_cap(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Item 17 (High): a span's covered places were held without counting, so a few cells held millions.

    MUTANT: the covered places not counted: red (the page is read).
    """
    monkeypatch.setattr(workbook, "MAXIMUM_CELLS", 1000)
    page = b"<html><body><table><tr><td rowspan=100 colspan=100>x</td><td>y</td></tr></table></body></html>"
    source = tmp_path / "export.xls"
    source.write_bytes(page)
    with pytest.raises(errors.ProfileError) as raised:
        reading.read_table(str(source), in_groups=True)
    assert "1000" in f"{raised.value}"


# -- item 18: a damaged file is refused in words -----------------------------------------------------------------------


def test_a_compound_file_whose_list_sector_is_cut_short_is_refused_in_words() -> None:
    """Item 18: a one-byte list sector raised IndexError, no words.

    MUTANT: a cut sector read as it is (no noughts after it): red.
    """
    head = bytearray(512)
    head[0:8] = bytes([0xD0, 0xCF, 0x11, 0xE0, 0xA1, 0xB1, 0x1A, 0xE1])
    struct.pack_into("<HH", head, 30, 9, 6)
    struct.pack_into("<I", head, 44, 1)
    struct.pack_into("<I", head, 68, 0)
    for place in range(109):
        struct.pack_into("<I", head, 76 + 4 * place, 0xFFFFFFFF)
    with pytest.raises(errors.ProfileError) as raised:
        workbook.compound_book(bytes(head) + b"\x00", "x")
    assert "could not be opened" in f"{raised.value}"


def test_a_page_s_reference_past_the_last_character_reads_as_the_replacement_character() -> None:
    """Item 18: `&#xFFFFFF;` raised ValueError; a browser shows the replacement character.

    MUTANT: `chr` of any number: red.
    """
    page = b"<table><tr><td>a&#xFFFFFF;b&#55296;c&#65;</td></tr></table>"
    assert [cell.text for cell in _cells(workbook.markup_book(page, "x"))] == ["a�b�cA"]


def test_a_page_s_cell_past_a_cell_s_length_is_refused_in_its_own_words(tmp_path: pathlib.Path) -> None:
    """Item 18: the page's cap on one cell's text escaped as the reader's own exception.

    MUTANT: `_TooLong` not turned into its words in `markup_book`: red.
    """
    source = tmp_path / "export.xls"
    source.write_bytes(b"<html><body><table><tr><td>" + b"x" * 300_000 + b"</td></tr></table></body></html>")
    with pytest.raises(errors.ProfileError) as raised:
        reading.read_table(str(source), in_groups=True)
    assert "more than 32767" in f"{raised.value}"


def test_an_error_out_of_the_other_kinds_readers_is_the_damaged_file_s_refusal(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Item 18: the readers of `.xls`, `.xlsb`, `.ods` and markup refuse what they cannot follow in words.

    MUTANT: the reader's dispatch not guarding them: red (IndexError).
    """
    source = tmp_path / "table.xls"
    source.write_bytes(kinds.write_xls([kinds.Sheet("Data", made._table(40))]))

    def broken(*_args: object, **_kwargs: object) -> workbook.Book:
        raise IndexError("a layout past its checks")

    monkeypatch.setattr(workbook, "compound_book", broken)
    with pytest.raises(errors.ProfileError) as raised:
        reading.read_table(str(source), in_groups=True)
    assert "could not be opened" in f"{raised.value}"
