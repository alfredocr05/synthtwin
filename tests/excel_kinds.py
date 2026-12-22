"""Invented workbooks in the other spreadsheet kinds, written at run time (lane FORMATS-1).

The owner's words of 2026-12-03: every Excel file a researcher holds is
read, never refused -- the old `.xls`, the binary `.xlsb` and the
OpenDocument `.ods` beside `.xlsx` and `.xlsm`. No library the tests may
use writes the first two, and committed data files are forbidden
(CLAUDE.md, "Test fixtures are built by seeded neutral scripts at
runtime"), so this module writes each kind from its published layout with
the standard library alone:

* `.xls`: Excel 97-2003, BIFF8 records inside a compound file ([MS-XLS],
  [MS-CFB]) -- a globals substream (dates' system, fonts, number formats,
  cell styles, the sheets, the shared strings) and one substream a sheet
  (numbers, shared strings, booleans, errors, formulas with their cached
  values, styled blanks, merged cells);
* `.xlsb`: Excel's binary workbook, BIFF12 records inside a zip package
  ([MS-XLSB]) -- the same facts, record for record;
* `.ods`: an OpenDocument spreadsheet, XML inside a zip package (ODF 1.2),
  with repeated cells and covered (merged) cells as a spreadsheet writes
  them.

A sheet is handed in as rows of values, each one of: None (no cell),
`Blank` (a styled blank), an int or a float (a number), a `datetime.date`
or `datetime.datetime` (a number wearing a date format), a str (text), a
bool, `Error(code)`, or `Formula(cached)` (a formula whose cached value
is ``cached``). Every writer is a fixed function of its arguments: the
same sheets give the same bytes.
"""

from __future__ import annotations

import dataclasses
import datetime
import io
import struct
import zipfile


@dataclasses.dataclass(frozen=True)
class Blank:
    """A styled blank: a cell present with no value."""


@dataclasses.dataclass(frozen=True)
class Error:
    """An error cell, by its code (`#N/A`, `#DIV/0!`, ...)."""

    code: str


@dataclasses.dataclass(frozen=True)
class Formula:
    """A formula cell; ``cached`` is the value stored beside it (a number, a text, a bool or None)."""

    cached: object


@dataclasses.dataclass(frozen=True)
class Sheet:
    """One sheet: its name, its rows, whether it is hidden, and its merged ranges (first row, last row, first column, last column; from 0)."""

    name: str
    rows: "list[list[object]]"
    hidden: bool = False
    merged: "tuple[tuple[int, int, int, int], ...]" = ()


_ERRORS = {"#NULL!": 0x00, "#DIV/0!": 0x07, "#VALUE!": 0x0F, "#REF!": 0x17, "#NAME?": 0x1D, "#NUM!": 0x24, "#N/A": 0x2A}
_DATE_FORMAT = "yyyy-mm-dd"
_STAMP_FORMAT = "yyyy-mm-dd hh:mm:ss"


def _serial(value: "datetime.date", date1904: bool) -> float:
    """A date's serial number in the workbook's date system (time of day as the fraction)."""
    base = datetime.datetime(1904, 1, 1) if date1904 else datetime.datetime(1899, 12, 30)
    moment = value if isinstance(value, datetime.datetime) else datetime.datetime(value.year, value.month, value.day)
    delta = moment - base
    return delta.days + (delta.seconds + delta.microseconds / 1_000_000) / 86400


def _format_of(value: object) -> int:
    """The cell style a value wears: 0 General, 1 a date, 2 a date-time."""
    if isinstance(value, datetime.datetime):
        return 2
    if isinstance(value, datetime.date):
        return 1
    return 0


def _strings(sheets: "list[Sheet]") -> "tuple[list[str], dict[str, int], int]":
    """The shared strings in first-met order, their places, and how many cells use them."""
    table: "list[str]" = []
    place: "dict[str, int]" = {}
    total = 0
    for sheet in sheets:
        for row in sheet.rows:
            for value in row:
                if isinstance(value, str):
                    total += 1
                    if value not in place:
                        place[value] = len(table)
                        table += [value]
    return table, place, total


# -- .xls: BIFF8 in a compound file ------------------------------------------


def _record(kind: int, data: bytes) -> bytes:
    return struct.pack("<HH", kind, len(data)) + data


def _xl_string(text: str, length_bytes: int = 2) -> bytes:
    """An XLUnicodeString: its count of characters, a flags byte, then the characters (8-bit where they fit)."""
    try:
        body = text.encode("latin-1")
        flags = 0
    except UnicodeEncodeError:
        body = text.encode("utf-16-le")
        flags = 1
    count = struct.pack("<H", len(text)) if length_bytes == 2 else struct.pack("<B", len(text))
    return count + bytes([flags]) + body


def _sst_records(table: "list[str]", total: int, room: int = 8224) -> bytes:
    """The SST record and its CONTINUE records, as Excel writes them: a string crossing into a CONTINUE goes on there
    after a flags byte of its own ([MS-XLS] 2.5.293); ``room`` is a record's most bytes (smaller in tests, to cross often)."""
    out = b""
    current = bytearray(struct.pack("<II", total, len(table)))
    kind = 0x00FC
    for text in table:
        try:
            text.encode("latin-1")
            wide = False
        except UnicodeEncodeError:
            wide = True
        header = struct.pack("<H", len(text)) + bytes([1 if wide else 0])
        if len(current) + len(header) + (2 if wide else 1) > room:
            out += _record(kind, bytes(current))
            kind, current = 0x003C, bytearray()
        current += header
        left = text
        while left:
            each = 2 if wide else 1
            fits = (room - len(current)) // each
            if fits <= 0:
                out += _record(kind, bytes(current))
                kind, current = 0x003C, bytearray([1 if wide else 0])
                continue
            piece, left = left[:fits], left[fits:]
            current += piece.encode("utf-16-le" if wide else "latin-1")
    return out + _record(kind, bytes(current))


def _rk_of(value: float) -> "int | None":
    """The RK number Excel stores a value as, where one holds it exactly: a whole number, or one of hundredths."""
    if float(value).is_integer() and -(2**29) <= value < 2**29:
        return ((int(value) << 2) | 0x02) & 0xFFFFFFFF
    hundred = round(value * 100)
    if -(2**29) <= hundred < 2**29 and hundred / 100 == value:
        return ((hundred << 2) | 0x03) & 0xFFFFFFFF
    return None


def _xls_runs(r: int, row: "list[object]") -> "tuple[list[bytes], set[int]]":
    """A row's runs of two or more RK numbers (MULRK) and of styled blanks (MULBLANK), as Excel writes them; the columns they take."""
    out: "list[bytes]" = []
    taken: "set[int]" = set()
    c = 0
    while c < len(row):
        value = row[c]
        rk = _rk_of(value) if isinstance(value, (int, float)) and not isinstance(value, bool) else None
        if rk is not None or isinstance(value, Blank):
            blank = isinstance(value, Blank)
            end = c
            pieces = b""
            while end < len(row):
                there = row[end]
                if blank and isinstance(there, Blank):
                    pieces += struct.pack("<H", 15)
                elif not blank and isinstance(there, (int, float)) and not isinstance(there, bool) and _rk_of(there) is not None:
                    pieces += struct.pack("<HI", 15, _rk_of(there))
                else:
                    break
                end += 1
            if end - c >= 2:
                out += [_record(0x00BE if blank else 0x00BD, struct.pack("<HH", r, c) + pieces + struct.pack("<H", end - 1))]
                taken.update(range(c, end))
                c = end
                continue
        c += 1
    return out, taken


def _xls_cells(sheet: Sheet, place: "dict[str, int]", date1904: bool) -> bytes:
    """A sheet's cell records, row by row: RK and MULRK where a number fits one, MULBLANK for runs of blanks."""
    out = []
    for r, row in enumerate(sheet.rows):
        runs, taken = _xls_runs(r, row)
        out += runs
        for c, value in enumerate(row):
            if value is None or c in taken:
                continue
            xf = 15 + _format_of(value)
            head = struct.pack("<HHH", r, c, xf)
            if isinstance(value, Blank):
                out += [_record(0x0201, head)]
            elif isinstance(value, bool):
                out += [_record(0x0205, head + bytes([1 if value else 0, 0]))]
            elif isinstance(value, Error):
                out += [_record(0x0205, head + bytes([_ERRORS[value.code], 1]))]
            elif isinstance(value, (int, float)):
                rk = _rk_of(value)
                if rk is not None:
                    out += [_record(0x027E, head + struct.pack("<I", rk))]
                else:
                    out += [_record(0x0203, head + struct.pack("<d", float(value)))]
            elif isinstance(value, (datetime.date, datetime.datetime)):
                out += [_record(0x0203, head + struct.pack("<d", _serial(value, date1904)))]
            elif isinstance(value, str):
                out += [_record(0x00FD, head + struct.pack("<I", place[value]))]
            elif isinstance(value, Formula):
                tokens = bytes([0x1E]) + struct.pack("<H", 1)
                tail = struct.pack("<HIH", 0, 0, len(tokens)) + tokens
                cached = value.cached
                if isinstance(cached, bool):
                    out += [_record(0x0006, head + bytes([1, 0, 1 if cached else 0, 0, 0, 0, 0xFF, 0xFF]) + tail)]
                elif isinstance(cached, (int, float)):
                    out += [_record(0x0006, head + struct.pack("<d", float(cached)) + tail)]
                elif isinstance(cached, str):
                    out += [_record(0x0006, head + bytes([0, 0, 0, 0, 0, 0, 0xFF, 0xFF]) + tail)]
                    out += [_record(0x0207, _xl_string(cached))]
                else:
                    out += [_record(0x0006, head + bytes([3, 0, 0, 0, 0, 0, 0xFF, 0xFF]) + tail)]
            else:
                raise TypeError(f"no cell for {value!r}")
    return b"".join(out)


def _xls_sheet(sheet: Sheet, place: "dict[str, int]", date1904: bool) -> bytes:
    rows = len(sheet.rows)
    columns = max((len(row) for row in sheet.rows), default=0)
    body = _record(0x0809, struct.pack("<HHHHII", 0x0600, 0x0010, 0x0DBB, 0x07CC, 0, 6))
    body += _record(0x0200, struct.pack("<IIHHH", 0, rows, 0, columns, 0))
    body += _xls_cells(sheet, place, date1904)
    if sheet.merged:
        refs = b"".join(struct.pack("<HHHH", *span) for span in sheet.merged)
        body += _record(0x00E5, struct.pack("<H", len(sheet.merged)) + refs)
    return body + _record(0x000A, b"")


def _cfb(stream: bytes, name: str = "Workbook") -> bytes:
    """A compound file holding one stream in regular sectors (padded to 4096 bytes at least)."""
    sector = 512
    free, end, fat_mark, difat_mark = 0xFFFFFFFF, 0xFFFFFFFE, 0xFFFFFFFD, 0xFFFFFFFC
    if len(stream) < 4096:
        stream = stream + bytes(4096 - len(stream))
    data = stream + bytes((-len(stream)) % sector)
    stream_sectors = len(data) // sector
    entries = sector // 4
    fat_count = 1
    difat_count = 0
    while True:
        total = stream_sectors + 1 + fat_count + difat_count
        need_fat = -(-total // entries)
        need_difat = 0 if need_fat <= 109 else -(-(need_fat - 109) // (entries - 1))
        if need_fat == fat_count and need_difat == difat_count:
            break
        fat_count, difat_count = need_fat, need_difat
    directory_at = stream_sectors
    fat_at = directory_at + 1
    difat_at = fat_at + fat_count
    fat = [free] * (fat_count * entries)
    for at in range(stream_sectors):
        fat[at] = at + 1 if at + 1 < stream_sectors else end
    fat[directory_at] = end
    for at in range(fat_count):
        fat[fat_at + at] = fat_mark
    for at in range(difat_count):
        fat[difat_at + at] = difat_mark

    def entry(label: str, kind: int, child: int, start: int, size: int) -> bytes:
        encoded = (label + "\x00").encode("utf-16-le")
        return (
            encoded + bytes(64 - len(encoded))
            + struct.pack("<HBBIII", len(encoded), kind, 1, free, free, child)
            + bytes(16) + struct.pack("<I", 0) + bytes(16)
            + struct.pack("<IQ", start, size)
        )

    directory = entry("Root Entry", 5, 1, end, 0) + entry(name, 2, free, 0, len(stream))
    directory += (entry("", 0, free, 0, 0)) * 2
    fat_sectors = [fat_at + at for at in range(fat_count)]
    header_difat = fat_sectors[:109] + [free] * (109 - min(109, fat_count))
    header = (
        bytes([0xD0, 0xCF, 0x11, 0xE0, 0xA1, 0xB1, 0x1A, 0xE1]) + bytes(16)
        + struct.pack("<HHHHH", 0x003E, 0x0003, 0xFFFE, 9, 6) + bytes(6)
        + struct.pack("<IIIIIIII", 0, fat_count, directory_at, 0, 4096, end, 0, difat_at if difat_count else end)
        + struct.pack("<I", difat_count)
        + struct.pack("<109I", *header_difat)
    )
    difat = b""
    rest = fat_sectors[109:]
    for at in range(difat_count):
        chunk = rest[at * (entries - 1): (at + 1) * (entries - 1)]
        chunk = chunk + [free] * (entries - 1 - len(chunk))
        following = difat_at + at + 1 if at + 1 < difat_count else end
        difat += struct.pack(f"<{entries}I", *(chunk + [following]))
    return header + data + directory + struct.pack(f"<{len(fat)}I", *fat) + difat


def _cfb_mini(stream: bytes, name: str = "Workbook") -> bytes:
    """A compound file holding one stream of under 4096 bytes in the MINI stream, as a small workbook is kept ([MS-CFB] 2.6)."""
    sector, free, end, fat_mark = 512, 0xFFFFFFFF, 0xFFFFFFFE, 0xFFFFFFFD
    assert len(stream) < 4096
    # A small stream of the document's own properties first, as Excel keeps
    # one, so the workbook does not begin at the mini stream's first sector.
    summary = bytes(range(200))
    leading = summary + bytes((-len(summary)) % 64)
    mini = leading + stream + bytes((-len(stream)) % 64)
    minis = len(mini) // 64
    first = len(leading) // 64
    container = mini + bytes((-len(mini)) % sector)
    container_sectors = len(container) // sector
    mini_fat = [at + 1 if at + 1 < first else end for at in range(first)]
    mini_fat += [at + 1 if at + 1 < minis else end for at in range(first, minis)]
    mini_fat += [free] * ((-len(mini_fat)) % 128)
    mini_fat_sectors = len(mini_fat) // 128
    directory_at = container_sectors + mini_fat_sectors
    fat_at = directory_at + 1
    fat = [free] * 128
    for at in range(container_sectors):
        fat[at] = at + 1 if at + 1 < container_sectors else end
    for at in range(mini_fat_sectors):
        fat[container_sectors + at] = container_sectors + at + 1 if at + 1 < mini_fat_sectors else end
    fat[directory_at] = end
    fat[fat_at] = fat_mark

    def entry(label: str, kind: int, child: int, start: int, size: int) -> bytes:
        encoded = (label + "\x00").encode("utf-16-le")
        return (
            encoded + bytes(64 - len(encoded))
            + struct.pack("<HBBIII", len(encoded), kind, 1, free, free, child)
            + bytes(16) + struct.pack("<I", 0) + bytes(16)
            + struct.pack("<IQ", start, size)
        )

    directory = entry("Root Entry", 5, 1, 0, len(mini)) + entry("\x05SummaryInformation", 2, free, 0, len(summary))
    directory += entry(name, 2, free, first, len(stream)) + entry("", 0, free, 0, 0)
    # The workbook as the summary's right sibling ([MS-CFB] 2.6.4).
    directory = directory[:128 + 72] + struct.pack("<I", 2) + directory[128 + 76 :]
    header = (
        bytes([0xD0, 0xCF, 0x11, 0xE0, 0xA1, 0xB1, 0x1A, 0xE1]) + bytes(16)
        + struct.pack("<HHHHH", 0x003E, 0x0003, 0xFFFE, 9, 6) + bytes(6)
        + struct.pack("<IIIIIIII", 0, 1, directory_at, 0, 4096, container_sectors, mini_fat_sectors, end)
        + struct.pack("<I", 0)
        + struct.pack("<109I", *([fat_at] + [free] * 108))
    )
    return (header + container + struct.pack(f"<{len(mini_fat)}I", *mini_fat) + directory
            + struct.pack("<128I", *fat))


def write_xls(
    sheets: "list[Sheet]", date1904: bool = False, sst_room: int = 8224, version: int = 0x0600,
    password: bool = False, stream_name: str = "Workbook", small: bool = False,
) -> bytes:
    """An Excel 97-2003 workbook (.xls) holding ``sheets``, as bytes.

    The rest are the shapes a reader must meet: ``sst_room`` the most bytes
    of a shared-strings record (smaller crosses into CONTINUE records more
    often), ``version`` the BOF's (0x0500 is Excel 5.0/95), ``password`` a
    FILEPASS record (the workbook encrypted), ``stream_name`` the stream
    the records are kept in (`Book` for Excel 5.0/95, `WordDocument` for
    a document that is no workbook), ``small`` the stream kept in the
    compound file's mini stream (a workbook of under 4096 bytes).
    """
    table, place, total = _strings(sheets)
    head = _record(0x0809, struct.pack("<HHHHII", version, 0x0005, 0x0DBB, 0x07CC, 0, 6))
    if password:
        head += _record(0x002F, struct.pack("<HHH", 1, 1, 1) + bytes(48))
    head += _record(0x0042, struct.pack("<H", 1200))
    head += _record(0x0022, struct.pack("<H", 1 if date1904 else 0))
    font = struct.pack("<HHHHHBBBB", 200, 0, 0x7FFF, 400, 0, 0, 0, 0, 0) + _xl_string("Arial", 1)
    head += _record(0x0031, font) * 5
    head += _record(0x041E, struct.pack("<H", 164) + _xl_string(_DATE_FORMAT))
    head += _record(0x041E, struct.pack("<H", 165) + _xl_string(_STAMP_FORMAT))
    style = struct.pack("<HHHBBBBIIH", 0, 0, 0xFFF5, 0x20, 0, 0, 0, 0, 0, 0x20C0)
    head += _record(0x00E0, style) * 15
    for number_format in (0, 164, 165):
        head += _record(0x00E0, struct.pack("<HHHBBBBIIH", 0, number_format, 0x0001, 0x20, 0, 0, 0, 0, 0, 0x20C0))
    names = [_record(0x0085, struct.pack("<IBB", 0, 1 if sheet.hidden else 0, 0) + _xl_string(sheet.name, 1)) for sheet in sheets]
    tail = _sst_records(table, total, sst_room) + _record(0x000A, b"")
    bodies = [_xls_sheet(sheet, place, date1904) for sheet in sheets]
    offset = len(head) + sum(len(name) for name in names) + len(tail)
    placed = b""
    for index, sheet in enumerate(sheets):
        placed += _record(0x0085, struct.pack("<IBB", offset, 1 if sheet.hidden else 0, 0) + _xl_string(sheet.name, 1))
        offset += len(bodies[index])
    if small:
        return _cfb_mini(head + placed + tail + b"".join(bodies), stream_name)
    return _cfb(head + placed + tail + b"".join(bodies), stream_name)


# -- .xlsb: BIFF12 in a zip package ------------------------------------------


def _varint(value: int, most: int) -> bytes:
    out = b""
    for _ in range(most):
        byte = value & 0x7F
        value >>= 7
        if value:
            out += bytes([byte | 0x80])
        else:
            return out + bytes([byte])
    raise ValueError("too large for its varint")


def _brt(kind: int, data: bytes = b"") -> bytes:
    return _varint(kind, 2) + _varint(len(data), 4) + data


def _wide(text: str) -> bytes:
    return struct.pack("<I", len(text.encode("utf-16-le")) // 2) + text.encode("utf-16-le")


def _rk(value: float) -> "bytes | None":
    """An RK number where the value fits one exactly (a whole number, or one of hundredths), else None."""
    rk = _rk_of(value)
    return None if rk is None else struct.pack("<I", rk)


def _xlsb_sheet(sheet: Sheet, place: "dict[str, int]", date1904: bool) -> bytes:
    rows = len(sheet.rows)
    columns = max((len(row) for row in sheet.rows), default=0)
    out = [_brt(0x0081), _brt(0x0094, struct.pack("<IIII", 0, max(rows - 1, 0), 0, max(columns - 1, 0))), _brt(0x0091)]
    formula = struct.pack("<I", 3) + bytes([0x1E]) + struct.pack("<H", 1) + struct.pack("<I", 0)
    for r, row in enumerate(sheet.rows):
        out += [_brt(0x0000, struct.pack("<IIHBBBI", r, 0, 300, 0, 0, 0, 0))]
        for c, value in enumerate(row):
            if value is None:
                continue
            cell = struct.pack("<II", c, 1 + _format_of(value))
            if isinstance(value, Blank):
                out += [_brt(0x0001, cell)]
            elif isinstance(value, bool):
                out += [_brt(0x0004, cell + bytes([1 if value else 0]))]
            elif isinstance(value, Error):
                out += [_brt(0x0003, cell + bytes([_ERRORS[value.code]]))]
            elif isinstance(value, (int, float)):
                packed = _rk(value)
                out += [_brt(0x0002, cell + packed) if packed is not None else _brt(0x0005, cell + struct.pack("<d", float(value)))]
            elif isinstance(value, (datetime.date, datetime.datetime)):
                out += [_brt(0x0005, cell + struct.pack("<d", _serial(value, date1904)))]
            elif isinstance(value, str):
                out += [_brt(0x0007, cell + struct.pack("<I", place[value]))]
            elif isinstance(value, Formula):
                cached = value.cached
                if isinstance(cached, bool):
                    out += [_brt(0x000A, cell + bytes([1 if cached else 0]) + struct.pack("<H", 0) + formula)]
                elif isinstance(cached, (int, float)):
                    out += [_brt(0x0009, cell + struct.pack("<d", float(cached)) + struct.pack("<H", 0) + formula)]
                else:
                    out += [_brt(0x0008, cell + _wide("" if cached is None else f"{cached}") + struct.pack("<H", 0) + formula)]
            else:
                raise TypeError(f"no cell for {value!r}")
    out += [_brt(0x0092)]
    if sheet.merged:
        out += [_brt(0x00B1, struct.pack("<I", len(sheet.merged)))]
        out += [_brt(0x00B0, struct.pack("<IIII", *span)) for span in sheet.merged]
        out += [_brt(0x00B2)]
    out += [_brt(0x0082)]
    return b"".join(out)


def _member(bundle: zipfile.ZipFile, name: str, data: "bytes | str") -> None:
    info = zipfile.ZipInfo(name, (2024, 1, 1, 0, 0, 0))
    info.compress_type = zipfile.ZIP_DEFLATED
    bundle.writestr(info, data)


def write_xlsb(sheets: "list[Sheet]", date1904: bool = False) -> bytes:
    """An Excel binary workbook (.xlsb) holding ``sheets``, as bytes."""
    table, place, total = _strings(sheets)
    book = [_brt(0x0083), _brt(0x0099, struct.pack("<II", 1 if date1904 else 0, 0) + _wide("")), _brt(0x008F)]
    for index, sheet in enumerate(sheets):
        state = 1 if sheet.hidden else 0
        book += [_brt(0x009C, struct.pack("<II", state, index + 1) + _wide(f"rId{index + 1}") + _wide(sheet.name))]
    book += [_brt(0x0090), _brt(0x0084)]
    strings = [_brt(0x009F, struct.pack("<II", total, len(table)))]
    strings += [_brt(0x0013, bytes([0]) + _wide(text)) for text in table]
    strings += [_brt(0x00A0)]
    styles = [_brt(0x0116), _brt(0x0267, struct.pack("<I", 2))]
    styles += [_brt(0x002C, struct.pack("<H", 164) + _wide(_DATE_FORMAT)), _brt(0x002C, struct.pack("<H", 165) + _wide(_STAMP_FORMAT))]
    # The named styles' own records first, as Excel writes them: a cell's
    # style counts among the cell styles alone, after them.
    styles += [_brt(0x0268), _brt(0x0272, struct.pack("<I", 1))]
    styles += [_brt(0x002F, struct.pack("<HHHHHBBHH", 0xFFFF, 14, 0, 0, 0, 0, 0, 0, 0)), _brt(0x0273)]
    styles += [_brt(0x0269, struct.pack("<I", 4))]
    for number_format in (0, 0, 164, 165):
        styles += [_brt(0x002F, struct.pack("<HHHHHBBHH", 0xFFFF, number_format, 0, 0, 0, 0, 0, 0, 0))]
    styles += [_brt(0x026A), _brt(0x0117)]
    sheet_types = "".join(
        f'<Override PartName="/xl/worksheets/sheet{index + 1}.bin" ContentType="application/vnd.ms-excel.worksheet"/>'
        for index in range(len(sheets))
    )
    content = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="bin" ContentType="application/vnd.ms-excel.sheet.binary.macroEnabled.main"/>'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/xl/workbook.bin" ContentType="application/vnd.ms-excel.sheet.binary.macroEnabled.main"/>'
        + sheet_types
        + '<Override PartName="/xl/styles.bin" ContentType="application/vnd.ms-excel.styles"/>'
        '<Override PartName="/xl/sharedStrings.bin" ContentType="application/vnd.ms-excel.sharedStrings"/>'
        "</Types>"
    )
    relations = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.bin"/>'
        "</Relationships>"
    )
    book_relations = "".join(
        f'<Relationship Id="rId{index + 1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" '
        f'Target="worksheets/sheet{index + 1}.bin"/>'
        for index in range(len(sheets))
    )
    count = len(sheets)
    book_relations += (
        f'<Relationship Id="rId{count + 1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.bin"/>'
        f'<Relationship Id="rId{count + 2}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/sharedStrings" Target="sharedStrings.bin"/>'
    )
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as bundle:
        _member(bundle, "[Content_Types].xml", content)
        _member(bundle, "_rels/.rels", relations)
        _member(
            bundle, "xl/_rels/workbook.bin.rels",
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            + book_relations + "</Relationships>",
        )
        _member(bundle, "xl/workbook.bin", b"".join(book))
        _member(bundle, "xl/styles.bin", b"".join(styles))
        _member(bundle, "xl/sharedStrings.bin", b"".join(strings))
        for index, sheet in enumerate(sheets):
            _member(bundle, f"xl/worksheets/sheet{index + 1}.bin", _xlsb_sheet(sheet, place, date1904))
    return buffer.getvalue()


# -- .ods: OpenDocument XML in a zip package --------------------------------


def _escaped(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def _ods_cell(value: object, span: "tuple[int, int] | None" = None) -> str:
    spanned = f' table:number-rows-spanned="{span[0]}" table:number-columns-spanned="{span[1]}"' if span else ""
    if value is None or isinstance(value, Blank):
        return f"<table:table-cell{spanned}/>"
    if isinstance(value, bool):
        word = "true" if value else "false"
        return f'<table:table-cell{spanned} office:value-type="boolean" office:boolean-value="{word}"><text:p>{word.upper()}</text:p></table:table-cell>'
    if isinstance(value, (int, float)):
        shown = repr(value) if isinstance(value, float) else f"{value}"
        return f'<table:table-cell{spanned} office:value-type="float" office:value="{shown}"><text:p>{shown}</text:p></table:table-cell>'
    if isinstance(value, datetime.datetime):
        moment = value.strftime("%Y-%m-%dT%H:%M:%S")
        return (
            f'<table:table-cell{spanned} table:style-name="stamp" office:value-type="date" office:date-value="{moment}">'
            f"<text:p>{value.strftime('%Y-%m-%d %H:%M:%S')}</text:p></table:table-cell>"
        )
    if isinstance(value, datetime.date):
        day = value.strftime("%Y-%m-%d")
        return f'<table:table-cell{spanned} table:style-name="day" office:value-type="date" office:date-value="{day}"><text:p>{day}</text:p></table:table-cell>'
    if isinstance(value, Error):
        return f'<table:table-cell{spanned} table:formula="of:=NA()" office:value-type="string" office:string-value=""><text:p>{_escaped(value.code)}</text:p></table:table-cell>'
    if isinstance(value, Formula):
        cached = value.cached
        if isinstance(cached, (int, float)) and not isinstance(cached, bool):
            return f'<table:table-cell{spanned} table:formula="of:=1" office:value-type="float" office:value="{cached!r}"><text:p>{cached!r}</text:p></table:table-cell>'
        return f'<table:table-cell{spanned} table:formula="of:=1" office:value-type="string"><text:p>{_escaped(f"{cached}")}</text:p></table:table-cell>'
    if isinstance(value, str):
        # Runs of spaces as a spreadsheet writes them: the first kept, the rest as <text:s/>.
        body = _escaped(value)
        return f'<table:table-cell{spanned} office:value-type="string"><text:p>{body}</text:p></table:table-cell>'
    raise TypeError(f"no cell for {value!r}")


def _ods_row(row: "list[object]", spans: "dict[int, tuple[int, int]]", covered: "set[int]") -> str:
    """One row, a run of equal empty cells written once with its repeat count, as spreadsheets write them."""
    cells: "list[str]" = []
    at = 0
    while at < len(row):
        if at in covered:
            cells += ["<table:covered-table-cell/>"]
            at += 1
            continue
        if row[at] is None:
            run = 1
            while at + run < len(row) and row[at + run] is None and (at + run) not in covered and (at + run) not in spans:
                run += 1
            cells += [f'<table:table-cell table:number-columns-repeated="{run}"/>' if run > 1 else "<table:table-cell/>"]
            at += run
            continue
        cells += [_ods_cell(row[at], spans.get(at))]
        at += 1
    return "<table:table-row>" + "".join(cells) + "</table:table-row>"


def write_ods(sheets: "list[Sheet]", date1904: bool = False) -> bytes:
    """An OpenDocument spreadsheet (.ods) holding ``sheets``, as bytes (``date1904`` names the 1904 null date)."""
    tables: "list[str]" = []
    for sheet in sheets:
        style = ' table:style-name="hidden"' if sheet.hidden else ""
        rows: "list[str]" = []
        for r, row in enumerate(sheet.rows):
            spans = {first_col: (last_row - first_row + 1, last_col - first_col + 1)
                     for first_row, last_row, first_col, last_col in sheet.merged if first_row == r}
            covered = {c for first_row, last_row, first_col, last_col in sheet.merged
                       if first_row <= r <= last_row for c in range(first_col, last_col + 1)
                       if not (r == first_row and c == first_col)}
            rows += [_ods_row(row, spans, covered)]
        tables += [f'<table:table table:name="{_escaped(sheet.name)}"{style}>' + "".join(rows) + "</table:table>"]
    null = '<table:calculation-settings><table:null-date table:date-value="1904-01-01"/></table:calculation-settings>' if date1904 else ""
    content = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<office:document-content xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
        'xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0" xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0" '
        'xmlns:style="urn:oasis:names:tc:opendocument:xmlns:style:1.0" xmlns:number="urn:oasis:names:tc:opendocument:xmlns:datastyle:1.0" '
        'office:version="1.2"><office:automatic-styles>'
        '<number:date-style style:name="N1"><number:year number:style="long"/><number:text>-</number:text>'
        '<number:month number:style="long"/><number:text>-</number:text><number:day number:style="long"/></number:date-style>'
        '<number:date-style style:name="N2"><number:year number:style="long"/><number:text>-</number:text>'
        '<number:month number:style="long"/><number:text>-</number:text><number:day number:style="long"/>'
        '<number:text> </number:text><number:hours number:style="long"/><number:text>:</number:text>'
        '<number:minutes number:style="long"/><number:text>:</number:text><number:seconds number:style="long"/></number:date-style>'
        '<style:style style:name="day" style:family="table-cell" style:data-style-name="N1"/>'
        '<style:style style:name="stamp" style:family="table-cell" style:data-style-name="N2"/>'
        '<style:style style:name="hidden" style:family="table"><style:table-properties table:display="false"/></style:style>'
        "</office:automatic-styles><office:body><office:spreadsheet>"
        + null + "".join(tables)
        + "</office:spreadsheet></office:body></office:document-content>"
    )
    manifest = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<manifest:manifest xmlns:manifest="urn:oasis:names:tc:opendocument:xmlns:manifest:1.0" manifest:version="1.2">'
        '<manifest:file-entry manifest:full-path="/" manifest:media-type="application/vnd.oasis.opendocument.spreadsheet"/>'
        '<manifest:file-entry manifest:full-path="content.xml" manifest:media-type="text/xml"/></manifest:manifest>'
    )
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as bundle:
        info = zipfile.ZipInfo("mimetype", (2024, 1, 1, 0, 0, 0))
        info.compress_type = zipfile.ZIP_STORED
        bundle.writestr(info, "application/vnd.oasis.opendocument.spreadsheet")
        _member(bundle, "META-INF/manifest.xml", manifest)
        _member(bundle, "content.xml", content)
    return buffer.getvalue()
