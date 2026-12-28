"""Reading a spreadsheet workbook with the standard library alone.

WHAT THIS MODULE IS FOR. A researcher's table very often arrives as a
workbook rather than as delimited text, and until this module synthtwin
refused every one of them. Reading one is not like reading a CSV file:
a CSV file's cells ARE their characters, while a workbook's cells are
typed, and what a reader shows a person is worked out from the type,
the stored number and a format code that lives somewhere else entirely.
The measured study behind plan P4-D77 read the same probe workbooks
four ways and found the readers disagreeing about nearly every one of
those answers -- a text cell of digits comes back as an integer from
pandas and as its characters from openpyxl, a date is a number wearing
a format, and an empty-string cell and an absent cell are one thing to
one reader and two to another. So this module records what the cell
HOLDS, never what some reader would make of it, and the description
publishes the spelling rule beside it.

AND THE OTHER KINDS A RESEARCHER HOLDS (lane FORMATS-1, the owner's words
of 2026-12-03: every Excel file is read, never refused): the old `.xls`
(BIFF8 in a compound file), the binary `.xlsb` (BIFF12), the OpenDocument
`.ods`, Excel 2003 XML, and the web page holding a table that many systems
save as `.xls` are read here too, each into the cells an `.xlsx` holding
the same table reads as (`Book`, `compound_book`, `binary_book`,
`opendocument_book`, `markup_book`), so everything below reads them as it
reads an `.xlsx`; their twin is an `.xlsx`. A workbook of several sheets is
read at the sheet holding the most cells or the one named, the others
holding rows described as holding nothing.

WHY THE STANDARD LIBRARY ALONE. synthtwin's offline guarantee is a
property of its import graph (plan D6), and every workbook library
would have to enter that graph as a third runtime dependency. The two
Python writers also corrupt exactly the cells this landing exists to
carry. So the package reads a workbook with `zipfile` and
`xml.parsers.expat` and nothing else; openpyxl is a DEVELOPMENT
dependency that the tests use as an independent oracle and that
`src/synthtwin` never imports.

WHAT THIS MODULE REFUSES, AND WHY EVERY CAP IS NAMED. A workbook is a
zip package of XML, and both halves of that sentence are an attack
surface on a file synthtwin was pointed at by somebody who did not
write it. The study measured each of these rather than assuming it:

* A document type declaration is refused outright, before any content
  is parsed. It is how both the entity-expansion and the external-entity
  attacks are written, and no workbook a spreadsheet writes has one.
* The total expanded size, the expansion ratio of any one member, the
  row and column counts, the shared-string count and the length of one
  cell's text are each capped, and each cap is its own refusal naming
  what was too big and what to do. A zip bomb of 5.2 MB expanding to
  46 MB cost the two libraries 20 seconds and 445 MB with no limit
  applied by either.
* Nothing is ever extracted to a path, so a member named with `..`
  reaches no filesystem; it is refused by name all the same, because a
  package holding one is not a workbook a spreadsheet wrote.
* A formula is never evaluated and an external link is never followed.
  What a formula cell carries into the description is its CACHED value
  and whether a cache existed at all -- which is what every reader but
  a spreadsheet application sees.
* A macro project is never read and never copied, and the report names
  the workbook as carrying one.

THE BOUNDARY, AND WHY THE PACKAGE IS OPENED SOMEWHERE ELSE. This module
OPENS NOTHING. It is reached by the loader and by the description
producer -- `contract` reads a workbook block against the vocabulary
below -- and `contract` is in the GENERATOR's import graph, so a module
that opened a file could not live here: the generator never reads a
table, and the rule is that the module which opens one is not in its
graph at any instant (plan P2-D1). The split is the same one `dialect`
already has. Everything here works on bytes and records already in
hand; `reading.opened_workbook` is what turns a path into those bytes,
and it lives beside the only other code in this package that opens the
user's table.
"""

import dataclasses
import xml.parsers.expat

from synthtwin import dialect, errors, native, parsing

# -- what a workbook is, decided by its opening bytes ------------------
#
# NEVER BY THE FILE'S NAME. The study found that many exports named
# `.xls` are really HTML or 2003 XML, that an encrypted workbook is a
# compound file whatever it is called, and that a `.xlsm` is an ordinary
# zip package. A reader that trusts the extension mis-routes all three
# and reports the wrong trouble to the person.

KIND_PACKAGE = "package"
KIND_COMPOUND = "compound"
KIND_MARKUP = "markup"
KIND_OTHER = "other"

_ZIP_MARK = b"PK\x03\x04"
_EMPTY_ZIP_MARK = b"PK\x05\x06"
_COMPOUND_MARK = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"

# The caps. Each is a named refusal of its own; none of them is a
# guess, and the numbers Excel itself enforces are used where they
# exist rather than numbers of this package's own invention.
MAXIMUM_ROWS = dialect.SHEET_MAXIMUM_ROWS
MAXIMUM_COLUMNS = dialect.SHEET_MAXIMUM_COLUMNS
MAXIMUM_EXPANDED_BYTES = 128_000_000
MAXIMUM_MEMBER_RATIO = 200
MAXIMUM_SHARED_STRINGS = 1_000_000
MAXIMUM_CELL_CHARACTERS = 32_767
MAXIMUM_MEMBERS = 4_096
# THE LONGEST CELL REFERENCE A SPREADSHEET CAN SPELL (plan P4-D287).
# `XFD1048576` is the last cell of the last sheet and is ten characters;
# this leaves room for a spelling nobody has met and refuses anything
# beyond it as the column past the last that it is, so a reference of a
# hundred thousand letters is turned away by its LENGTH rather than
# after the work of reading it.
MAXIMUM_REFERENCE_CHARACTERS = 32
# THE CAP THAT BOUNDS THE WORK ITSELF, AND THE MEASUREMENT IT IS SET
# FROM (repair of landing 2b.10).
#
# The measured zip bomb passes every SIZE cap honestly -- 5.2 megabytes
# packing to 46, a ratio of under nine, its million rows sitting at
# exactly Excel's own maximum -- and spends it all on one sheet of a
# million styled cells. Nothing about its size is unusual; what is
# unusual is how many cells that size buys, so the cell count is what
# has to be capped.
#
# THE FIRST WRITING OF THIS CAP WAS A GUESS AND THE GUESS WAS WRONG. It
# stood at four million cells, and a review measured what that costs: a
# legal 13-megabyte package of three million cells took 172 seconds and
# 1.78 gigabytes of peak resident memory, so a file sitting at the cap
# would have cost something like 2.4 gigabytes and four minutes. A cap
# that admits that is not a bound on anything.
#
# What a cell actually costs was then measured rather than reasoned
# about: 1,048,708 cells read in 4.3 seconds at 632 megabytes of
# maximum resident set size, which is about 600 bytes a cell (the cell
# itself, its place in the sheet's index, and its column's four
# per-cell lists). One million cells is therefore about 600 megabytes
# and a few seconds, and that is where the cap sits. A table of fifty
# thousand rows by twenty columns clears it; the study's bomb does NOT,
# and is refused by this cap rather than read -- which is what the
# earlier report of this landing claimed and had not measured.
MAXIMUM_CELLS = 1_000_000
# THE MARKUP ONE CELL TAKES AT MOST, for the package's cap where a run reads
# more cells than `MAXIMUM_CELLS` (lane FORMATS-1): an OpenDocument cell
# holding a number is written in about 110 bytes, an `.xlsx` one in 25 to 60.
EXPANDED_BYTES_A_CELL = 160


def kind_of(data: bytes) -> str:
    """Which kind of file these opening bytes begin.

    Guarantees:

    - Inputs: the first bytes of a file, however few.
    - Determinism: a fixed function of the bytes. Nothing is opened and
      the file's name is never consulted.
    - Errors raised: none. A file this cannot place is KIND_OTHER, and
      the caller decides what to say about it.
    """
    if not isinstance(data, bytes):
        raise TypeError("internal check: a file's opening bytes were not bytes")
    if data[:4] == _ZIP_MARK or data[:4] == _EMPTY_ZIP_MARK:
        return KIND_PACKAGE
    if data[:8] == _COMPOUND_MARK:
        return KIND_COMPOUND
    lead = 0
    while lead < len(data) and data[lead : lead + 1] in (
        b" ",
        b"\t",
        b"\r",
        b"\n",
        b"\xef",
        b"\xbb",
        b"\xbf",
    ):
        lead = lead + 1
    if data[lead : lead + 1] == b"<" and _opens_markup(data[lead + 1 :]):
        return KIND_MARKUP
    return KIND_OTHER


# WHAT MARKUP OPENS WITH, AND WHY A LESS-THAN SIGN ALONE IS NOT IT (plan
# P4-D172). The first writing called any file whose first character was
# `<` markup, and a delimited table whose first header cell was
# `<5 ng/mL` -- a detection limit, written the way a laboratory writes
# one -- was refused as a web page and told to save itself from Excel,
# where the same bytes had been read correctly before. What an HTML or
# XML export opens with is a declaration, a comment or one of a few
# element names, followed by the end of that name.
_MARKUP_OPENINGS = (
    b"?xml",
    b"!doctype",
    b"!--",
    b"html",
    b"head",
    b"body",
    b"meta",
    b"table",
    b"style",
    b"workbook",
    b"?mso-application",
)


def _opens_markup(after: bytes) -> bool:
    """Whether the bytes after a `<` begin a declaration or a known element.

    Letters are compared without their case, byte by byte, and an element
    name has to END there -- a space, a line break, `>` or `/` -- so
    `<tablespoon` is not `<table`. A comment needs no ending.

    AND AN ELEMENT'S NAME ENDING IN A SPACE IS NOT ENOUGH (plan P4-D174).
    A header cell `<body temp` or `<table 2` ends the name in a space too,
    and such a table was refused as a web page. What follows a space in
    markup is the tag's end or an attribute -- a name and `=` -- so an
    element name is markup where it is followed by `>` or `/`, or by
    spaces and then one of those or an attribute. A declaration (`<?xml`,
    `<!doctype`) keeps the plain rule: nothing a table writes opens so.
    """
    for opening in _MARKUP_OPENINGS:
        if len(after) < len(opening):
            continue
        same = True
        for index in range(len(opening)):
            held = after[index]
            if 65 <= held <= 90:
                held = held + 32
            if held != opening[index]:
                same = False
                break
        if not same:
            continue
        if opening == b"!--":
            return True
        if len(after) == len(opening):
            return True
        if opening[0] in (63, 33):
            if after[len(opening)] in (32, 9, 10, 13, 62, 47):
                return True
            continue
        if _tag_goes_on(after[len(opening) :]):
            return True
    return False


def _tag_goes_on(rest: bytes) -> bool:
    """Whether the bytes after an element's name read as the rest of a tag.

    `>` or `/` straight away; or spaces, and then `>`, `/`, the next
    tag's `<`, the end of the bytes read, or an attribute -- a name of
    letters, figures, `_`, `:`, `.` or `-` beginning with a letter, `_`
    or `:`, then spaces and `=`.
    """
    at = 0
    if at < len(rest) and rest[at] in (62, 47):
        return True
    spaced = False
    while at < len(rest) and rest[at] in (32, 9, 10, 13):
        at = at + 1
        spaced = True
    if not spaced:
        return False
    if at >= len(rest) or rest[at] in (62, 47, 60):
        return True
    first = rest[at]
    if not (_is_letter(first) or first in (95, 58)):
        return False
    while at < len(rest) and (
        _is_letter(rest[at]) or 48 <= rest[at] <= 57 or rest[at] in (95, 58, 46, 45)
    ):
        at = at + 1
    while at < len(rest) and rest[at] in (32, 9, 10, 13):
        at = at + 1
    return at < len(rest) and rest[at] == 61


def _is_letter(held: int) -> bool:
    """Whether one byte is an ASCII letter."""
    return 65 <= held <= 90 or 97 <= held <= 122


# -- the package, opened under every cap -------------------------------
#
# THE STRING CHECKS BELOW ARE NOT DECORATION. The offline audit accepts a
# method call only on a value it can trace to an allowlisted API or has
# been shown to be a string (plan D6.2). A zip member's name and an
# element's name both arrive from outside this module's sight -- one
# from the package's own directory, one from the parser -- so each one
# passes an exact type gate before any text method touches it.


def _after_colon(name: str) -> str:
    """The local part of an element name, after any namespace prefix."""
    if not isinstance(name, str):
        raise TypeError("internal check: an element name was not text")
    return name.split(":")[-1]


def names_a_place_outside(name: str) -> bool:
    """Whether a member name reaches outside the package it is in."""
    if not isinstance(name, str):
        raise TypeError("internal check: a part's name was not text")
    if name.startswith("/") or name.startswith("\\"):
        return True
    return ".." in name.split("/")


# The two ways a member is packed that this reader can expand: stored as
# it stands, and deflated. Every other method in the standard's list is
# one the standard library does not implement (plan P4-D289).
PACKING_STORED = 0
PACKING_DEFLATED = 8
PACKINGS_READ = (PACKING_STORED, PACKING_DEFLATED)
# The bit a zip entry sets to say its contents are encrypted.
PACKING_ENCRYPTED_BIT = 0x1


def is_packaged_unreadably(flags: int, packing: int) -> bool:
    """Whether a package member cannot be expanded at all (plan P4-D289).

    True where the member is encrypted, and where it is packed by a
    method this reader does not expand. Both are read off the package's
    own listing, so neither costs a byte of expansion, and both would
    otherwise leave the standard library as an exception with no
    sentence in it -- `RuntimeError` for the password and
    `NotImplementedError` for the method.

    Guarantees: accepts the member's flag bits and its packing method;
    returns a bool. Determinism: a fixed function of the two. Raises
    TypeError on a value that is not a whole number. No I/O of any kind.
    """
    if not isinstance(flags, int) or not isinstance(packing, int):
        raise TypeError("internal check: a member's packing was not a number")
    if flags & PACKING_ENCRYPTED_BIT:
        return True
    return packing not in PACKINGS_READ


def names_a_folder(name: str) -> bool:
    """Whether a member name is a folder rather than a part."""
    if not isinstance(name, str):
        raise TypeError("internal check: a part's name was not text")
    return name.endswith("/")


# -- the XML, parsed with no document type declaration accepted --------


@dataclasses.dataclass
class _Walk:
    """What one parse accumulates.

    The handlers below grow these lists with `+=` on an ATTRIBUTE rather
    than on a name of their own. That is not a style choice: a name
    rebound inside a nested function would be a local of that function,
    and the one keyword that would fix it -- `nonlocal` -- is refused
    outright by the offline audit, as is `.append`. An attribute keeps
    one object and never rebinds a name.
    """

    depth: "list[str]"
    open_names: "list[str]"
    open_marks: "list[dict[str, str]]"
    text: "list[str]"
    found: "list[tuple[str, dict[str, str], str]]"
    stopped: "list[str]"


@dataclasses.dataclass
class _StringWalk:
    """What the walk over the stored text accumulates."""

    items: "list[str]"
    pending: str
    inside: bool
    stopped: int
    # How deep the walk stands inside a PHONETIC run (`rPh`), whose text
    # is a reading aid shown above the cell and never the cell's value.
    phonetic: int


@dataclasses.dataclass
class _CellWalk:
    """What the walk over one sheet accumulates, cell by cell.

    NOTHING HERE HOLDS THE DOCUMENT. The first writing of this module
    collected every element of a part and then read the cells out of
    that list, which is fine for a workbook of a few hundred cells and
    was measured costing 920 megabytes on a sheet of a million -- about
    876 bytes for every cell, nearly all of it the element records
    rather than the cells. A sheet is the one part of a workbook that
    has no bound a person would notice, so it is walked as it parses and
    only the cells are kept.
    """

    cells: "list[Cell]"
    strings: "tuple[str, ...]"
    formats: "tuple[str, ...]"
    reference: str
    marked_kind: str
    style: int
    value: str
    inline: str
    in_value: bool
    in_inline: bool
    formula: bool
    cached: bool
    last_row: int
    last_column: int
    frozen: int
    filtered: str
    tabled: bool
    stopped: int
    # Inside an inline string, whether the walk stands in one of its text
    # runs, and how deep inside a phonetic run (plan P4-D167).
    in_text: bool
    phonetic: int
    # WHETHER THIS CELL CARRIED AN INLINE STRING AT ALL (plan P4-D285).
    # `in_inline` says where the walk STANDS and is cleared the moment
    # `</is>` is read, which is before the cell is classified; this
    # remembers that the element was there, so a cell holding the empty
    # inline string is told from a cell holding nothing.
    had_inline: bool
    # EACH SPELLING OF A STORED NUMBER HELD ONCE (lane FORMATS-1): a sheet's
    # numbers repeat -- ages, counts, the serial numbers of dates -- and each
    # cell held its own copy of the text, about fifty bytes a cell. Measured
    # on an invented visits sheet of 100,000 rows by 9 columns (lane
    # FORMATS-1's report gives the figures).
    spellings: "dict[str, str]" = dataclasses.field(default_factory=dict)


def elements(
    data: bytes, shown: str, wanted: "tuple[str, ...]"
) -> "list[tuple[str, dict[str, str], str]]":
    """Every element of `wanted`, with its marks and its own text.

    Guarantees:

    - Inputs: one member's bytes, the path for a refusal, and the local
      element names to collect. Namespaces are not resolved: every
      writer the study measured puts the spreadsheet vocabulary in the
      default namespace, so the name after any colon identifies an
      element.
    - Order: a document type declaration stops the parse BEFORE any
      content is seen, whatever the declaration says. That one rule is
      what closes both the entity-expansion and the external-entity
      families at once: no entity is ever defined, so no entity can be
      external, and nothing is ever fetched.
    - Determinism: a fixed function of the bytes.
    - Errors raised: ProfileError for a declaration, for markup this
      cannot read, and for a cell's text past its cap.
    - Boundary: nothing is opened and nothing is fetched.
    """
    walk = _Walk([], [], [], [], [], [])

    def declared(
        name: str, system: "str | None", public: "str | None", internal: int
    ) -> None:
        walk.stopped += ["declaration"]
        raise ValueError("a document type declaration is not read")

    def started(name: str, marks: "dict[str, str]") -> None:
        local = _after_colon(name)
        walk.depth += [local]
        if local in wanted:
            walk.open_names += [local]
            walk.open_marks += [marks]
            walk.text += [""]

    def ended(name: str) -> None:
        local = _after_colon(name)
        if walk.depth:
            del walk.depth[-1]
        if local in wanted and walk.open_names:
            walk.found += [
                (walk.open_names[-1], walk.open_marks[-1], walk.text[-1])
            ]
            del walk.open_names[-1]
            del walk.open_marks[-1]
            del walk.text[-1]

    def texted(piece: str) -> None:
        if not walk.text:
            return
        grown = walk.text[-1] + piece
        if len(grown) > MAXIMUM_CELL_CHARACTERS:
            walk.stopped += ["length"]
            raise ValueError("a cell's text is past its cap")
        walk.text[-1] = grown

    parser = xml.parsers.expat.ParserCreate()
    parser.StartDoctypeDeclHandler = declared
    parser.StartElementHandler = started
    parser.EndElementHandler = ended
    parser.CharacterDataHandler = texted
    parser.buffer_text = True
    try:
        parser.Parse(data, True)
    except ValueError as error:
        if walk.stopped and walk.stopped[0] == "declaration":
            raise errors.ProfileError(
                errors.workbook_declares_a_document_type(shown)
            ) from error
        raise errors.ProfileError(
            errors.workbook_cell_too_long(shown, MAXIMUM_CELL_CHARACTERS)
        ) from error
    except xml.parsers.expat.ExpatError as error:
        raise errors.ProfileError(
            errors.workbook_part_unreadable(shown)
        ) from error
    return walk.found


# -- what a cell holds -------------------------------------------------
#
# THESE CLASSES ARE THE CELL'S OWN, NOT A READER'S. The study's first
# finding is that every reader derives something different from the same
# cell: a text cell of digits is an integer to pandas and its characters
# to openpyxl; an empty-string cell, an absent cell and a styled blank
# are three things in the file and one thing (a missing value) to
# pandas. A description that recorded what a reader made of a cell could
# not be written back, so what is recorded here is what the file holds.

CELL_ABSENT = dialect.SHEET_CELL_ABSENT
CELL_BLANK = dialect.SHEET_CELL_BLANK
CELL_EMPTY = dialect.SHEET_CELL_EMPTY
CELL_TEXT = dialect.SHEET_CELL_TEXT
CELL_NUMBER = dialect.SHEET_CELL_NUMBER
CELL_BOOLEAN = dialect.SHEET_CELL_BOOLEAN
CELL_ERROR = dialect.SHEET_CELL_ERROR
CELL_DATE = dialect.SHEET_CELL_DATE
CELL_CLASSES = dialect.SHEET_CELL_CLASSES

# The error cells a spreadsheet writes, by kind. A kind outside this
# list is carried as its own characters and counted as an error all the
# same. The list lives in `dialect`, where the twin's writer reads it.
ERROR_KINDS = dialect.SHEET_ERROR_KINDS

BOOLEAN_TRUE = dialect.SHEET_BOOLEAN_TRUE
BOOLEAN_FALSE = dialect.SHEET_BOOLEAN_FALSE

# Excel's built-in number formats, by id. The study found that Excel
# RENUMBERS custom ids when it saves and drops unused ones, so a
# description that published an id would describe a different format
# after an ordinary re-save. The code is published instead, and these
# are the codes the ids below stand for.
BUILT_IN_FORMATS = {
    0: "General",
    1: "0",
    2: "0.00",
    3: "#,##0",
    4: "#,##0.00",
    9: "0%",
    10: "0.00%",
    11: "0.00E+00",
    12: "# ?/?",
    13: "# ??/??",
    14: "mm-dd-yy",
    15: "d-mmm-yy",
    16: "d-mmm",
    17: "mmm-yy",
    18: "h:mm AM/PM",
    19: "h:mm:ss AM/PM",
    20: "h:mm",
    21: "h:mm:ss",
    22: "m/d/yy h:mm",
    37: "#,##0 ;(#,##0)",
    38: "#,##0 ;[Red](#,##0)",
    39: "#,##0.00;(#,##0.00)",
    40: "#,##0.00;[Red](#,##0.00)",
    45: "mm:ss",
    46: "[h]:mm:ss",
    47: "mmss.0",
    48: "##0.0E+0",
    49: "@",
}

GENERAL_FORMAT = "General"

# What a format code MEANS, which is what decides a cell's type in every
# reader the study measured. A date is a number wearing a format, so the
# kind of format is the only thing that says so.
FORMAT_PLAIN = dialect.SHEET_FORMAT_PLAIN
FORMAT_DATE = dialect.SHEET_FORMAT_DATE
FORMAT_DATETIME = dialect.SHEET_FORMAT_DATETIME
FORMAT_TIME = dialect.SHEET_FORMAT_TIME
FORMAT_ELAPSED = dialect.SHEET_FORMAT_ELAPSED
FORMAT_TEXT = dialect.SHEET_FORMAT_TEXT
FORMAT_KINDS = dialect.SHEET_FORMAT_KINDS


@dataclasses.dataclass(frozen=True, slots=True)
class Cell:
    """One cell, exactly as the file holds it.

    WHY THIS ONE CARRIES SLOTS AND THE OTHERS DO NOT (repair of landing
    2b.10). A sheet holds one of these per cell and nothing else in this
    package is allocated a million times, so the per-instance dictionary
    an ordinary object carries is the whole of the reader's memory cost
    at the caps. Removing it is what let the cell cap be set from a
    measurement rather than from hope; the figures are in the caps'
    own comment above.

    ``text`` is the cell's own characters for text, the stored number's
    own spelling for a number, the kind for an error and the word for a
    boolean. ``formula`` says the cell carries one, and ``cached`` says
    whether a value was stored beside it -- the pair the study found the
    readers disagreeing about, since a formula with no cache reads as a
    missing value everywhere but in a spreadsheet application.
    """

    row: int
    column: int
    kind: str
    text: str
    number_format: str
    formula: bool
    cached: bool


def _marked(marks: "dict[str, str]", key: str, fallback: str) -> str:
    """One attribute of an element, or ``fallback`` where it has none.

    The offline audit refuses `.get` on a value it cannot trace, and an
    element's marks come from the parser, so the lookup is written out.
    """
    if key in marks:
        found = marks[key]
        if isinstance(found, str):
            return found
    return fallback


def _all_figures(text: str) -> bool:
    """Whether every character is an ASCII digit, and there is one.

    Written with ordinals rather than `isdigit`: the offline audit
    traces a method call on a gated parameter and not on text this
    module built character by character, and `isdigit` is true of
    figures in other writing systems that `int` then refuses.
    """
    if not isinstance(text, str):
        raise TypeError("internal check: a number's spelling was not text")
    if not text:
        return False
    for character in text:
        place = ord(character)
        if place < 48 or place > 57:
            return False
    return True


def _significant_figures(figures: str) -> str:
    """The figures with the zeros that only place them removed from both ends."""
    if not isinstance(figures, str):
        raise TypeError("internal check: a number's figures were not text")
    start = 0
    while start < len(figures) and figures[start] == "0":
        start = start + 1
    end = len(figures)
    while end > start and figures[end - 1] == "0":
        end = end - 1
    return figures[start:end]


def stored_number_spelling(text: str) -> str:
    """A number cell's stored text, with the binary noise of its writer removed.

    WHY A STORED NUMBER IS RESPELT AT ALL (repair of the stage-2b
    integration). A workbook stores a DOUBLE, and the characters it is
    stored under are the writer's choice and not the person's: what a
    person sees is decided by the cell's number format. openpyxl and
    pandas store `79.1` as `79.09999999999999` (sixteen significant
    figures) and Excel stores it as `79.099999999999994` (seventeen).
    Every reader hands both back as the double 79.1. Read verbatim, that
    noise was published as fourteen- and fifteen-place fraction widths,
    and the real workbook then failed its own description: measured on
    400 one-decimal values, 167 of them stored at sixteen figures, exit 3
    on the real file and on its twin, where the shortest spelling of the
    same values validated at exit 0.

    Guarantees: a fixed function of the text. A text holding a point or
    an exponent is respelt from the shortest spelling of the double it
    stores, and only where that spelling needs FEWER significant figures
    than the stored text -- so `2.50`, `45000` and `1E-3` come back
    unchanged, and a text holding figures only is never touched, which
    keeps a whole number past 2**53 in the figures the person stored.
    The respelling keeps the stored text's notation: positional stays
    positional, an exponent keeps its letter, its sign and its count of
    figures, and a leading plus stays. Anything that is not a plain
    stored number comes back as it was.

    ONE READING OF THE NOISE. The files review's repair read the same
    noise a second time, as `stored_number`, before any class was known;
    at the merge of that repair the two were measured against each
    other's cases and this one kept, with the plus and the exponent's
    width that one held (plan P4-D174).
    """
    if not isinstance(text, str):
        raise TypeError("internal check: a number's spelling was not text")
    body = text
    sign = ""
    if body[:1] in ("-", "+"):
        sign = body[:1]
        body = body[1:]
    marker = ""
    exponent = ""
    place = body.find("e")
    if place >= 0:
        marker = "e"
    else:
        place = body.find("E")
        if place >= 0:
            marker = "E"
    if marker:
        exponent = body[place + 1 :]
        body = body[:place]
    if exponent[:1] in ("-", "+"):
        if not _all_figures(exponent[1:]):
            return text
    elif marker and not _all_figures(exponent):
        return text
    whole = body
    fraction = ""
    point = body.find(".")
    if point >= 0:
        whole = body[:point]
        fraction = body[point + 1 :]
    if not marker and point < 0:
        return text
    if (whole and not _all_figures(whole)) or (
        fraction and not _all_figures(fraction)
    ):
        return text
    if not whole and not fraction:
        return text
    value = float(text)
    if value != value or value in (float("inf"), float("-inf")):
        return text
    shortest = repr(abs(value))
    short_exponent = 0
    place = shortest.find("e")
    if place >= 0:
        short_exponent = int(shortest[place + 1 :])
        shortest = shortest[:place]
    short_point = shortest.find(".")
    short_whole = shortest
    short_fraction = ""
    if short_point >= 0:
        short_whole = shortest[:short_point]
        short_fraction = shortest[short_point + 1 :]
    stored = _significant_figures(whole + fraction)
    figures = short_whole + short_fraction
    # Where the first significant figure stands, counted as a power of
    # ten, is what places the figures again after the zeros are removed.
    lead = 0
    while lead < len(figures) and figures[lead] == "0":
        lead = lead + 1
    kept = _significant_figures(figures)
    if len(kept) >= len(stored):
        return text
    if not kept:
        return sign + "0"
    power = len(short_whole) - lead - 1 + short_exponent
    if marker:
        mantissa = kept[:1]
        if len(kept) > 1:
            mantissa = mantissa + "." + kept[1:]
        # THE EXPONENT KEEPS ITS WRITER'S SIGN AND WIDTH (merge of the
        # files review's repair, whose own reading of the noise kept them):
        # `6.9000000000000006E-02` is `6.9E-02`, and `1E+05` keeps its plus.
        figures_wanted = len(exponent) - (1 if exponent[:1] in ("-", "+") else 0)
        shown = f"{abs(power)}"
        while len(shown) < figures_wanted:
            shown = "0" + shown
        mark = "-" if power < 0 else ("+" if exponent[:1] == "+" else "")
        return sign + mantissa + marker + mark + shown
    if power < 0:
        return sign + "0." + "0" * (-power - 1) + kept
    if power + 1 >= len(kept):
        return sign + kept + "0" * (power + 1 - len(kept))
    return sign + kept[: power + 1] + "." + kept[power + 1 :]


def _whole_number(text: str, fallback: int) -> int:
    """A whole number written in figures, or ``fallback``."""
    if not isinstance(text, str):
        raise TypeError("internal check: a number's spelling was not text")
    if not text:
        return fallback
    figures = text
    if text[:1] == "-":
        figures = text[1:]
    if not _all_figures(figures):
        return fallback
    return int(text)


def reference_column(reference: str) -> int:
    """The column a cell reference names, counting from one.

    `A1` is column 1 and `AB7` is column 28. A reference this cannot
    read yields 0, and the caller places the cell by its order instead.

    IT STOPS AT THE LAST COLUMN A SPREADSHEET HAS (plan P4-D287, the
    repair of review item 8 of the files review of 2026-09-18). Past
    `MAXIMUM_COLUMNS` the answer no longer decides anything -- every
    caller refuses such a cell -- so the walk stops there and returns
    one more than the last column, which is the smallest number that
    still says "past the last". It used to run to the end of the
    letters and build the base-26 integer they spell, which is
    quadratic in their number for a reference that will be refused
    anyway: one cell of a 160 KB worksheet, referenced by 160,000
    letters, is stored uncompressed well inside the archive caps, and
    neither the cell cap nor the size cap bounds this work. MEASURED
    before this rule, from 10,000 letters to 40,000 to 160,000: 0.012 s,
    0.175 s and 2.771 seconds to refuse one invalid cell.

    Guarantees: a fixed function of the reference; raises TypeError on a
    value that is not text. Determinism: no I/O of any kind.
    """
    if not isinstance(reference, str):
        raise TypeError("internal check: a cell reference was not text")
    number = 0
    for character in reference:
        place = ord(character)
        if 65 <= place <= 90:
            number = number * 26 + (place - 64)
        elif 97 <= place <= 122:
            number = number * 26 + (place - 96)
        else:
            break
        if number > MAXIMUM_COLUMNS:
            return MAXIMUM_COLUMNS + 1
    return number


def reference_row(reference: str) -> int:
    """The row a cell reference names, counting from one, or 0."""
    if not isinstance(reference, str):
        raise TypeError("internal check: a cell reference was not text")
    figures = ""
    for character in reference:
        place = ord(character)
        if 48 <= place <= 57:
            figures = figures + character
    return _whole_number(figures, 0)


def format_kind(code: str) -> str:
    """Which kind of thing a number wearing this format code is.

    Guarantees: a fixed function of the code; raises TypeError on a
    value that is not text. The rule is `dialect.sheet_format_kind`'s
    (plan P4-D189), asked here so that the reader, the loader and the
    writer answer the question one way.
    """
    if not isinstance(code, str):
        raise TypeError("internal check: a format code was not text")
    return dialect.sheet_format_kind(code)


# -- the parts of a workbook -------------------------------------------


@dataclasses.dataclass(frozen=True)
class SheetEntry:
    """One sheet the workbook declares, in workbook order."""

    name: str
    state: str
    part: str


@dataclasses.dataclass(frozen=True)
class Reading:
    """One sheet of one workbook, read.

    ``cells`` holds every cell the sheet carries, in row-major order.
    ``sheets`` names every sheet the workbook declares so the person can
    be told what was chosen and what else was there.
    """

    cells: "tuple[Cell, ...]"
    sheets: "tuple[SheetEntry, ...]"
    # ONE ENTRY PER SHEET, in workbook order: the block of cells a sheet
    # that is NOT the table's holds, as (rows, columns) counted from A1,
    # and None for the sheet the table was read from, whose own facts
    # describe it (plan P4-D82). A sheet holding nothing is (0, 0).
    sheet_extents: "tuple[tuple[int, int] | None, ...]"
    chosen: str
    chosen_hidden: bool
    epoch_1904: bool
    has_macro_project: bool
    frozen_rows: int
    autofilter: str
    table_names: "tuple[str, ...]"
    defined_names: int
    last_row: int
    last_column: int
    # THE SHEETS, BESIDE THE TABLE'S, THAT HOLD RECORDS (lane FORMATS-1),
    # by their place in workbook order, from 1: each is described as a
    # sheet holding nothing and written empty in the twin, and the run
    # says so. Empty where no other sheet holds two rows or more.
    tables_elsewhere: "tuple[int, ...]" = ()
    # Whether the table's sheet was chosen as the visible sheet holding
    # the most cells (no --sheet given) rather than named.
    chosen_by_size: bool = False
    # THE CELL CAP THE SHEET WAS READ UNDER (lane FORMATS-1), which the
    # table's rectangle is held to as well (`table_of`).
    most_cells: int = 1_000_000  # MAXIMUM_CELLS, written out: the name stands below
    # WHICH KIND OF WORKBOOK WAS READ (lane FORMATS-1): BOOK_KIND_XLSX for
    # an `.xlsx` or `.xlsm` package, else the `Book` kind read.
    book_kind: str = "xlsx"  # BOOK_KIND_XLSX, written out: the name stands below


@dataclasses.dataclass(frozen=True)
class Book:
    """A workbook of another kind than `.xlsx`, read whole (lane FORMATS-1).

    The old `.xls`, the binary `.xlsb` and the OpenDocument `.ods` hold
    the same facts an `.xlsx` holds -- sheets, their states, a date
    system, cells of the same classes wearing number formats -- in other
    layouts, so each is read into this: its sheets in workbook order
    (each one's ``part`` a name of this module's making), and ``pages``,
    every sheet's `sheet_cells` result by that name. `read_parts` reads a
    Book as it reads an `.xlsx`'s members. ``kind`` names the layout read.
    """

    kind: str
    sheets: "tuple[SheetEntry, ...]"
    epoch_1904: bool
    defined_names: int
    has_macro_project: bool
    pages: "dict[str, tuple[tuple[Cell, ...], int, int, int, str, bool]]"


def _extent_of(cells: "tuple[Cell, ...]") -> "tuple[int, int]":
    """The block of cells a sheet holds: how many rows and columns, from A1.

    Counted over the cells that HOLD something, because that is what a
    reader's frame spans: a styled blank and an absent cell are nothing
    to every reader the study measured, and a sheet of them reads back
    as no table at all.
    """
    rows = 0
    columns = 0
    for cell in cells:
        if cell.kind in (CELL_ABSENT, CELL_BLANK):
            continue
        if cell.row > rows:
            rows = cell.row
        if cell.column > columns:
            columns = cell.column
    return (rows, columns)


def _is_table_part(name: str) -> bool:
    """Whether a member name is one of the workbook's defined tables."""
    if not isinstance(name, str):
        raise TypeError("internal check: a part's name was not text")
    return name.startswith("xl/tables/")


def _part_named(parts: "dict[str, bytes]", name: str) -> bytes:
    """One member's bytes, or nothing where the package has no such part."""
    if name in parts:
        return parts[name]
    return b""


def shared_strings(parts: "dict[str, bytes]", shown: str, most: int = 0) -> "tuple[str, ...]":
    """The workbook's table of stored text, in its own order.

    A shared string may be split into runs by its formatting -- the
    study's rich-text case -- and every reader joins the runs and drops
    the formatting, so the runs are joined here and the formatting is
    not carried: it marks part of one cell's text, which is a fact about
    one row and not about the table.

    A PHONETIC RUN IS NOT PART OF THE VALUE (plan P4-D167). A string may
    carry `<rPh>` runs -- the reading of its characters, which a
    spreadsheet shows above them -- and each holds a `<t>` of its own.
    The first writing collected every `<t>`, so a cell whose visible
    text is `alpha` and whose reading is `READING` was read as
    `alphaREADING`, which is not what pandas or openpyxl hand back, and
    the twin carried the joined word. Text inside a phonetic run is
    passed over.
    """
    data = _part_named(parts, "xl/sharedStrings.xml")
    if not data:
        return ()
    walk = _StringWalk([], "", False, 0, 0)

    def declared(
        name: str, system: "str | None", public: "str | None", internal: int
    ) -> None:
        walk.stopped = 1
        raise ValueError("a document type declaration is not read")

    def started(name: str, marks: "dict[str, str]") -> None:
        local = _after_colon(name)
        if local == "si":
            walk.pending = ""
        if local == "rPh":
            walk.phonetic = walk.phonetic + 1
        if local == "t" and not walk.phonetic:
            walk.inside = True

    def ended(name: str) -> None:
        local = _after_colon(name)
        if local == "t":
            walk.inside = False
            return
        if local == "rPh":
            if walk.phonetic:
                walk.phonetic = walk.phonetic - 1
            return
        if local == "si":
            walk.items += [walk.pending]
            walk.pending = ""
            if len(walk.items) > (most if most > MAXIMUM_SHARED_STRINGS else MAXIMUM_SHARED_STRINGS):
                walk.stopped = 2
                raise ValueError("the stored text is past its cap")

    def texted(piece: str) -> None:
        if not walk.inside:
            return
        grown = walk.pending + piece
        if len(grown) > MAXIMUM_CELL_CHARACTERS:
            walk.stopped = 3
            raise ValueError("a cell's text is past its cap")
        walk.pending = grown

    parser = xml.parsers.expat.ParserCreate()
    parser.StartDoctypeDeclHandler = declared
    parser.StartElementHandler = started
    parser.EndElementHandler = ended
    parser.CharacterDataHandler = texted
    parser.buffer_text = True
    try:
        parser.Parse(data, True)
    except ValueError as error:
        if walk.stopped == 1:
            raise errors.ProfileError(
                errors.workbook_declares_a_document_type(shown)
            ) from error
        if walk.stopped == 2:
            raise errors.ProfileError(
                errors.workbook_too_many_shared_strings(
                    shown, most if most > MAXIMUM_SHARED_STRINGS else MAXIMUM_SHARED_STRINGS
                )
            ) from error
        raise errors.ProfileError(
            errors.workbook_cell_too_long(shown, MAXIMUM_CELL_CHARACTERS)
        ) from error
    except xml.parsers.expat.ExpatError as error:
        raise errors.ProfileError(
            errors.workbook_part_unreadable(shown)
        ) from error
    return tuple(walk.items)


def number_formats(parts: "dict[str, bytes]", shown: str) -> "tuple[str, ...]":
    """The format code of each cell style, by its place in the style table.

    The code and never the id, for the reason the study measured: Excel
    renumbers custom ids on every save and drops the unused ones, so two
    saves of one workbook name the same format by different numbers.
    """
    data = _part_named(parts, "xl/styles.xml")
    if not data:
        return ()
    found = elements(
        data, shown, ("numFmt", "cellStyleXfs", "cellXfs", "xf")
    )
    codes: "dict[int, str]" = {}
    styles: "list[str]" = []
    inside = False
    # A CELL'S STYLE NUMBER COUNTS INSIDE `cellXfs` ALONE, and a styles
    # part holds a second run of the same element: `cellStyleXfs`, the
    # NAMED styles, which a cell never points at. The parse hands each
    # element back as it CLOSES, so `cellStyleXfs` arrives once its own
    # children have -- and how many have arrived by then is exactly how
    # many belong to it. Counting them is what keeps `s="3"` meaning the
    # fourth cell style rather than the fourth element of the part; with
    # the two runs run together every format code on a workbook written
    # by Excel comes out shifted.
    named = 0
    for name, marks, _piece in found:
        if name == "numFmt":
            number = _whole_number(_marked(marks, "numFmtId", ""), -1)
            if number >= 0:
                codes[number] = _marked(marks, "formatCode", GENERAL_FORMAT)
            continue
        if name == "cellStyleXfs":
            named = len(styles)
            continue
        if name == "cellXfs":
            inside = True
            continue
        if name == "xf":
            styles += [_marked(marks, "numFmtId", "0")]
    if not inside:
        return ()
    styles = styles[named:]
    out: "list[str]" = []
    for held in styles:
        number = _whole_number(held, 0)
        if number in codes:
            out += [codes[number]]
            continue
        if number in BUILT_IN_FORMATS:
            out += [BUILT_IN_FORMATS[number]]
            continue
        out += [GENERAL_FORMAT]
    return tuple(out)


def _relationship_targets(
    parts: "dict[str, bytes]", shown: str
) -> "dict[str, str]":
    """Which part each of the workbook's relationships points at."""
    data = _part_named(parts, "xl/_rels/workbook.xml.rels")
    out: "dict[str, str]" = {}
    if not data:
        return out
    for _name, marks, _piece in elements(data, shown, ("Relationship",)):
        out[_marked(marks, "Id", "")] = _marked(marks, "Target", "")
    return out


def _inside_xl(target: str) -> str:
    """A relationship target as a member name of the package."""
    if not isinstance(target, str):
        raise TypeError("internal check: a part's target was not text")
    if target.startswith("/"):
        return target[1:]
    if target.startswith("xl/"):
        return target
    return "xl/" + target


def workbook_parts(
    parts: "dict[str, bytes]", shown: str
) -> "tuple[tuple[SheetEntry, ...], bool, int]":
    """The sheets the workbook declares, its date system and its names."""
    data = _part_named(parts, "xl/workbook.xml")
    if not data:
        raise errors.ProfileError(errors.workbook_unreadable(shown))
    found = elements(data, shown, ("sheet", "workbookPr", "definedName"))
    targets = _relationship_targets(parts, shown)
    sheets: "list[SheetEntry]" = []
    epoch = False
    names = 0
    for name, marks, _piece in found:
        if name == "workbookPr":
            epoch = _marked(marks, "date1904", "0") in ("1", "true")
            continue
        if name == "definedName":
            names = names + 1
            continue
        relation = _marked(marks, "r:id", _marked(marks, "id", ""))
        part = ""
        if relation in targets:
            part = _inside_xl(targets[relation])
        sheets += [
            SheetEntry(
                name=_marked(marks, "name", ""),
                state=_marked(marks, "state", "visible"),
                part=part,
            )
        ]
    return (tuple(sheets), epoch, names)


def chosen_sheet(
    sheets: "tuple[SheetEntry, ...]",
    wanted: str,
    shown: str,
    positions: bool = False,
) -> SheetEntry:
    """Which sheet the table is on: the one named, else the first visible.

    `read_parts` asks this for the sheet named alone; with none named it
    takes the visible sheet holding the most cells (`_largest_sheet`,
    lane FORMATS-1), which asks this for the first visible one to begin
    from and to refuse a workbook with no visible sheet.

    THE FIRST VISIBLE SHEET, WHICH IS NOT WHAT THE READERS DO, and the
    difference is deliberate and published. pandas and readxl both take
    the first sheet in workbook order even when it is hidden; the study
    measured a workbook whose hidden first sheet made pandas read a
    one-column table of nothing. A hidden sheet is one the person put
    out of the way, so synthtwin passes over it and SAYS which sheet it
    settled on.
    """
    if wanted:
        for entry in sheets:
            if entry.name == wanted:
                return entry
        if positions:
            raise errors.ProfileError(
                errors.checked_workbook_sheet_not_found(shown, len(sheets))
            )
        known: "list[str]" = []
        for entry in sheets:
            known += [entry.name]
        raise errors.ProfileError(
            errors.workbook_sheet_not_found(shown, wanted, known)
        )
    for entry in sheets:
        if entry.state == "visible" and entry.part:
            return entry
    raise errors.ProfileError(errors.workbook_has_no_sheet(shown))


def sheet_cells(
    data: bytes, shown: str, strings: "tuple[str, ...]",
    formats: "tuple[str, ...]", most: int = 0,
) -> "tuple[tuple[Cell, ...], int, int, int, str, bool]":
    """Every cell of one sheet, with the sheet's own cheap facts.

    Returns the cells, the last row and column any cell stands in, how
    many rows are frozen at the top, the autofilter's range, and whether
    the sheet carries a defined table.

    Guarantees:

    - Determinism: a fixed function of the part's bytes, the stored text
      and the style table.
    - Memory: bounded by the CELLS the sheet holds and not by its size.
      The walk keeps no element of the document, which is what lets a
      sheet of a million rows be read without holding the million
      element records that the first writing of this module kept.
    - Errors raised: ProfileError for a document type declaration, for
      markup this cannot read, for a cell's text past its cap, and for
      each of the row, column and cell caps by name.
    - Boundary: nothing is opened, nothing is fetched, no formula is
      evaluated. A formula cell yields its CACHED value and the record
      that a cache existed; the formula's own text is never carried,
      because it is cross-column structure this version does not model
      and it can hold constants out of other rows.
    """
    # THE CELL CAP OF THIS READING (lane FORMATS-1): `MAXIMUM_CELLS`, or the
    # larger number of cells this computer's memory holds read from a
    # workbook where the run says so (`most`, `reading.read_table`'s
    # ``workbook_cells``).
    cap = most if most > MAXIMUM_CELLS else MAXIMUM_CELLS
    walk = _CellWalk(
        [], strings, formats, "", "", 0, "", "", False, False, False,
        False, 0, 0, 0, "", False, 0, False, 0, False,
    )

    def declared(
        name: str, system: "str | None", public: "str | None", internal: int
    ) -> None:
        walk.stopped = 1
        raise ValueError("a document type declaration is not read")

    def started(name: str, marks: "dict[str, str]") -> None:
        local = _after_colon(name)
        if local == "c":
            walk.reference = _marked(marks, "r", "")
            if len(walk.reference) > MAXIMUM_REFERENCE_CHARACTERS:
                walk.stopped = 5
                raise ValueError("a cell reference past the last column")
            walk.marked_kind = _marked(marks, "t", "n")
            walk.style = _whole_number(_marked(marks, "s", "0"), 0)
            walk.value = ""
            walk.inline = ""
            walk.had_inline = False
            walk.formula = False
            walk.cached = False
            return
        if local == "v":
            walk.in_value = True
            walk.value = ""
            return
        if local == "f":
            walk.formula = True
            return
        if local == "is":
            walk.in_inline = True
            walk.had_inline = True
            walk.inline = ""
            return
        if local == "rPh" and walk.in_inline:
            walk.phonetic = walk.phonetic + 1
            return
        if local == "t" and walk.in_inline:
            walk.in_text = not walk.phonetic
            return
        if local == "row":
            number = _whole_number(_marked(marks, "r", "0"), 0)
            if number > MAXIMUM_ROWS:
                walk.stopped = 4
                raise ValueError("a row past the last a spreadsheet has")
            if number > walk.last_row:
                walk.last_row = number
            return
        if local == "pane":
            # A SPLIT IS NOT A FREEZE (plan P4-D169). `ySplit` counts ROWS
            # only on a frozen pane; on a split pane it is a distance in
            # twentieths of a point, and a split at `3000` was published as
            # three thousand frozen rows -- which the loader then refused
            # as an edited description, so a real workbook's own
            # description would not load.
            #
            # AND A SPLIT THAT LEAVES NO ROW BELOW IT IS HELD ONE ROW
            # INSIDE THE SHEET (the repair of the skeptic's finding 5 on
            # P4-D288). `ySplit="1048576"` freezes every row a worksheet
            # has, so the cell below the split is `A1048577` -- a
            # reference no spreadsheet can spell. MEASURED on the tree
            # before this line: the description published `frozen_rows
            # 1048576`, the loader took it (WB4 asked `>` and not `>=`)
            # and the twin's own pane came out `topLeftCell="A1048577"`,
            # which openpyxl tolerates and no spreadsheet should be
            # handed. The largest split a sheet can spell is one row
            # inside it, and that is what such a pane is read as.
            state = _marked(marks, "state", "split")
            if state in ("frozen", "frozenSplit"):
                asked = _whole_number(_marked(marks, "ySplit", "0"), 0)
                walk.frozen = (
                    MAXIMUM_ROWS - 1 if asked >= MAXIMUM_ROWS else asked
                )
            return
        if local == "autoFilter":
            walk.filtered = _marked(marks, "ref", "")
            return
        if local == "tablePart":
            walk.tabled = True

    def texted(piece: str) -> None:
        if walk.in_value:
            grown = walk.value + piece
            if len(grown) > MAXIMUM_CELL_CHARACTERS:
                walk.stopped = 3
                raise ValueError("a cell's text is past its cap")
            walk.value = grown
            return
        # ONLY THE TEXT RUNS OF AN INLINE STRING ARE ITS VALUE (plan
        # P4-D167). The first writing took every character inside `<is>`,
        # so the indentation a writer puts between elements -- `<is>\n
        # <t>North</t>\n </is>` -- became part of the cell, and so did a
        # phonetic run's reading.
        if walk.in_inline and walk.in_text:
            grown = walk.inline + piece
            if len(grown) > MAXIMUM_CELL_CHARACTERS:
                walk.stopped = 3
                raise ValueError("a cell's text is past its cap")
            walk.inline = grown

    def ended(name: str) -> None:
        local = _after_colon(name)
        if local == "v":
            walk.in_value = False
            walk.cached = True
            return
        if local == "is":
            walk.in_inline = False
            walk.in_text = False
            walk.phonetic = 0
            return
        if local == "t" and walk.in_inline:
            walk.in_text = False
            return
        if local == "rPh" and walk.in_inline:
            if walk.phonetic:
                walk.phonetic = walk.phonetic - 1
            return
        if local != "c":
            return
        column = reference_column(walk.reference)
        row = reference_row(walk.reference)
        if column > MAXIMUM_COLUMNS:
            walk.stopped = 5
            raise ValueError("a column past the last a spreadsheet has")
        if row > MAXIMUM_ROWS:
            walk.stopped = 4
            raise ValueError("a row past the last a spreadsheet has")
        code = GENERAL_FORMAT
        if 0 <= walk.style < len(walk.formats):
            code = walk.formats[walk.style]
        kind = CELL_NUMBER
        held = walk.value
        if walk.marked_kind == "s":
            kind = CELL_TEXT
            place = _whole_number(walk.value, -1)
            held = ""
            if 0 <= place < len(walk.strings):
                held = walk.strings[place]
        elif walk.marked_kind == "inlineStr":
            kind = CELL_TEXT
            held = walk.inline
        elif walk.marked_kind == "str":
            kind = CELL_TEXT
            held = walk.value
        elif walk.marked_kind == "b":
            kind = CELL_BOOLEAN
            held = BOOLEAN_TRUE if walk.value == "1" else BOOLEAN_FALSE
        elif walk.marked_kind == "e":
            kind = CELL_ERROR
            held = walk.value
        elif walk.marked_kind == "d":
            # A DATE STORED AS ITS ISO TEXT (plan P4-D168). It is its own
            # class, spelled as the text the file holds, so the column
            # machinery reads a column of dates and the twin writes the
            # cell back the way the file did. It used to fall through to
            # the number class here.
            kind = CELL_DATE
            held = walk.value
        # A CELL PRESENT WITH NO VALUE AT ALL IS NOT AN EMPTY STRING.
        # Excel writes a styled blank as `<c r="A6" s="9"/>`, and the
        # study found every reader folding that, the empty-string cell
        # and the absent cell into one missing value. They are three
        # different things in the file and the twin has to write back
        # the one it was given.
        #
        # AND AN EMPTY INLINE STRING IS AN EMPTY STRING (plan P4-D285,
        # the repair of review item 6 of the files review of
        # 2026-09-18). The question asked here is whether the cell
        # carried a value ELEMENT, and `<is><t></t></is>` is one; this
        # asked `walk.in_inline`, which `</is>` has already cleared by
        # the time a cell is classified, and `walk.inline`, which an
        # empty string leaves falsy -- so 60 cells holding `""` were
        # read as 60 styled blanks and written back as blanks. MEASURED
        # on 120 rows alternating `<c t="inlineStr"><is><t></t></is></c>`
        # with texts: the description published `blank 60, empty 0`,
        # openpyxl read `""` from the source and `None` from the twin
        # for those 60 records, and both files validated with nothing
        # missed. `had_inline` remembers the element itself.
        if not walk.cached and not walk.had_inline and not walk.inline:
            if kind in (CELL_NUMBER, CELL_TEXT, CELL_DATE):
                kind = CELL_BLANK
                held = ""
        elif kind == CELL_TEXT and not held:
            kind = CELL_EMPTY
        if kind == CELL_NUMBER:
            held = stored_number_spelling(held)
            if held in walk.spellings:
                held = walk.spellings[held]
            else:
                walk.spellings[held] = held
        if row > walk.last_row:
            walk.last_row = row
        if column > walk.last_column:
            walk.last_column = column
        walk.cells += [
            Cell(
                row=row,
                column=column,
                kind=kind,
                text=held,
                number_format=code,
                formula=walk.formula,
                cached=walk.cached,
            )
        ]
        if len(walk.cells) > cap:
            walk.stopped = 6
            raise ValueError("more cells than the walk will read")
        walk.value = ""
        walk.inline = ""
        walk.had_inline = False
        walk.formula = False
        walk.cached = False

    parser = xml.parsers.expat.ParserCreate()
    parser.StartDoctypeDeclHandler = declared
    parser.StartElementHandler = started
    parser.EndElementHandler = ended
    parser.CharacterDataHandler = texted
    parser.buffer_text = True
    try:
        parser.Parse(data, True)
    except ValueError as error:
        if walk.stopped == 1:
            raise errors.ProfileError(
                errors.workbook_declares_a_document_type(shown)
            ) from error
        if walk.stopped == 4:
            raise errors.ProfileError(
                errors.workbook_too_many_rows(shown, MAXIMUM_ROWS)
            ) from error
        if walk.stopped == 5:
            raise errors.ProfileError(
                errors.workbook_too_many_columns(shown, MAXIMUM_COLUMNS)
            ) from error
        if walk.stopped == 6:
            raise errors.ProfileError(
                errors.workbook_holds_too_many_cells(shown, cap)
            ) from error
        raise errors.ProfileError(
            errors.workbook_cell_too_long(shown, MAXIMUM_CELL_CHARACTERS)
        ) from error
    except xml.parsers.expat.ExpatError as error:
        raise errors.ProfileError(
            errors.workbook_part_unreadable(shown)
        ) from error
    return (
        tuple(walk.cells), walk.last_row, walk.last_column, walk.frozen,
        walk.filtered, walk.tabled,
    )


def _refuse_empty_sheet(
    shown: str, name: str, position: int, positions: bool
) -> None:
    """Refuse a chosen sheet holding nothing, by name or by position."""
    if positions:
        raise errors.ProfileError(
            errors.checked_workbook_sheet_is_empty(shown, position)
        )
    raise errors.ProfileError(errors.workbook_sheet_is_empty(shown, name))


def read_parts(
    parts: "dict[str, bytes]",
    shown: str,
    wanted: str = "",
    positions: bool = False,
    book: "Book | None" = None,
    most: int = 0,
    wanted_position: int = 0,
) -> Reading:
    """Read one sheet of a workbook: its cells and the facts about it.

    ``wanted_position``, where ``wanted`` names no sheet, is the sheet's
    place in workbook order, counting from one (release 40c's outside
    review, item 4: the checks read the real table's sheet by its place
    where its description withholds the sheet's name); a place no sheet
    stands at is refused naming the count of sheets, as a checked
    workbook's sheet not found is.

    ``book`` is a workbook of another kind read whole (`compound_book`,
    `binary_book`, `opendocument_book`; lane FORMATS-1): its sheets and
    every sheet's cells, in the classes and format codes an `.xlsx` holding
    the same table reads as, so everything below reads it as it reads an
    `.xlsx`. ``parts`` is then empty.

    Guarantees:

    - Inputs: the package's members already expanded (`reading.
      opened_workbook` does that, under every cap), the path as the
      person wrote it, and the sheet they named with `--sheet`, or
      nothing, and then the visible sheet holding the most cells is the
      table's (`_largest_sheet`; lane FORMATS-1).
    - Determinism: a fixed function of those members and the name.
    - Errors raised: ProfileError for every refusal this module names.
    - Boundary: opens nothing, writes nothing, never evaluates a
      formula, never follows a link, and never reads a macro project.
    - Refusals: where ``positions`` is set -- the validate path, which
      measures a file nobody promised was the reader's own (V9) -- every
      refusal here names a sheet by its POSITION and never by its name,
      because a sheet's name is text out of that file (plan P4-D170).
    """
    has_macro = False
    for name in sorted(parts):
        if name == "xl/vbaProject.bin":
            has_macro = True
    if book is None:
        strings = shared_strings(parts, shown, most)
        formats = number_formats(parts, shown)
        sheets, epoch, names = workbook_parts(parts, shown)
    else:
        strings = ()
        formats = ()
        sheets = book.sheets
        epoch = book.epoch_1904
        names = book.defined_names
        has_macro = book.has_macro_project
    # WHICH SHEET IS THE TABLE WHEN NONE IS NAMED (lane FORMATS-1, the
    # owner's words of 2026-12-03: "you should not refuse"). The sheet
    # holding the most cells among the visible ones -- the first of them on
    # a tie -- where the first writing took the first visible sheet and a
    # workbook whose notes, codebook or summary sheet stood before the data
    # was described as that sheet, or refused. Each sheet is read once:
    # what this choice read is kept for the walk over the other sheets.
    seen: "dict[str, tuple[tuple[Cell, ...], int, int, int, str, bool]]" = {}
    if book is not None:
        for key in sorted(book.pages):
            seen[key] = book.pages[key]
    if wanted:
        entry = chosen_sheet(sheets, wanted, shown, positions)
    elif wanted_position:
        if not 1 <= wanted_position <= len(sheets):
            raise errors.ProfileError(errors.checked_workbook_sheet_not_found(shown, len(sheets)))
        entry = sheets[wanted_position - 1]
    else:
        entry = _largest_sheet(sheets, parts, shown, strings, formats, seen, positions, frozenset(seen), most)
    chosen_position = 0
    for index in range(len(sheets)):
        if sheets[index] is entry:
            chosen_position = index + 1
    data = _part_named(parts, entry.part)
    if not data and entry.part not in seen:
        _refuse_empty_sheet(shown, entry.name, chosen_position, positions)
    if entry.part in seen:
        cells, last_row, last_column, frozen, filtered, tabled = seen[entry.part]
    else:
        cells, last_row, last_column, frozen, filtered, tabled = sheet_cells(
            data, shown, strings, formats, most
        )
    if not cells:
        _refuse_empty_sheet(shown, entry.name, chosen_position, positions)
    # WHAT EVERY OTHER SHEET HOLDS (plan P4-D82; lane FORMATS-1 for the
    # sheets holding a table). A workbook's other sheets used to be written EMPTY,
    # so a reader met a different workbook: measured with pandas, the
    # default sheet of a hidden-first book reads as one column and no
    # rows on the real file and as nothing at all on the twin. The block
    # of cells each such sheet holds is published and written back with
    # synthtwin's own word in every cell, which is the most a twin may
    # carry of a sheet this description does not describe.
    #
    # A sheet holding a TABLE cannot be carried that way: its values are
    # somebody's rows, and a frame of withheld words where a table stood
    # would hand a reader statistics of nothing while the file still
    # opened. A TABLE ONE COLUMN WIDE IS A TABLE (plan P4-D170): any block
    # of two rows or more is records, whatever its width; a block of one
    # row -- a title, a note -- is carried by its shape.
    #
    # SUCH A SHEET IS NO LONGER REFUSED (lane FORMATS-1, the owner's words
    # of 2026-12-03). It was (plan P4-D82, the owner's ruling of 2026-09-17
    # item 3), and the remedy the refusal named was a copy of the workbook
    # made by hand. Now the description holds ONE table, as WB7 asks, and
    # every other sheet holding records -- a notes sheet, a codebook, a
    # second table -- is described as a sheet holding NOTHING: the twin
    # writes it empty, under its own name or the neutral one, in its own
    # place, so code that reads the table's sheet by name or by place reads
    # the twin's, and code that reads the other sheet finds no rows rather
    # than made-up ones. Its place is kept in `tables_elsewhere`, and the
    # run says so, naming the sheet it read (`cli`). Nothing of such a
    # sheet is published: not its name beyond the published-name rule
    # every sheet's name meets, not its size. A checked file is read the
    # same way, so the real workbook and its twin both read as described.
    extents: "list[tuple[int, int] | None]" = []
    elsewhere: "list[int]" = []
    for index in range(len(sheets)):
        other = sheets[index]
        if other is entry:
            extents += [None]
            continue
        page = _part_named(parts, other.part)
        if not page and other.part not in seen:
            extents += [(0, 0)]
            continue
        if other.part in seen:
            other_cells = seen[other.part][0]
        else:
            other_cells = sheet_cells(page, shown, strings, formats, most)[0]
        rows, columns = _extent_of(other_cells)
        if rows >= 2:
            elsewhere += [index + 1]
            extents += [(0, 0)]
            continue
        extents += [(rows, columns)]
    tables: "list[str]" = []
    if tabled:
        for name in sorted(parts):
            if _is_table_part(name):
                for held, marks, _piece in elements(
                    parts[name], shown, ("table", "autoFilter")
                ):
                    if held == "autoFilter":
                        # A defined table keeps its filter in its own
                        # part rather than in the sheet, which is where
                        # the study's Excel-shaped book puts it.
                        if not filtered:
                            filtered = _marked(marks, "ref", "")
                        continue
                    tables += [_marked(marks, "displayName",
                                       _marked(marks, "name", ""))]
    return Reading(
        cells=cells,
        sheets=sheets,
        sheet_extents=tuple(extents),
        chosen=entry.name,
        chosen_hidden=entry.state != "visible",
        epoch_1904=epoch,
        has_macro_project=has_macro,
        frozen_rows=frozen,
        autofilter=filtered,
        table_names=tuple(tables),
        defined_names=names,
        last_row=last_row,
        last_column=last_column,
        tables_elsewhere=tuple(elsewhere),
        chosen_by_size=not wanted,
        book_kind=book.kind if book is not None else BOOK_KIND_XLSX,
        most_cells=most if most > MAXIMUM_CELLS else MAXIMUM_CELLS,
    )


def _held_count(cells: "tuple[Cell, ...]") -> int:
    """How many of a sheet's cells hold something (a styled blank and an absent cell hold nothing)."""
    count = 0
    for cell in cells:
        if cell.kind not in (CELL_ABSENT, CELL_BLANK):
            count = count + 1
    return count


def _largest_sheet(
    sheets: "tuple[SheetEntry, ...]",
    parts: "dict[str, bytes]",
    shown: str,
    strings: "tuple[str, ...]",
    formats: "tuple[str, ...]",
    seen: "dict[str, tuple[tuple[Cell, ...], int, int, int, str, bool]]",
    positions: bool,
    fixed: "frozenset[str]" = frozenset(),
    most: int = 0,
) -> SheetEntry:
    """The visible sheet holding the most cells, the first of them on a tie (lane FORMATS-1).

    Every visible sheet is read once and the largest one's reading kept in
    ``seen`` by its part, so the walk over the other sheets does not read
    it again; ``fixed`` names the parts ``seen`` held before (a workbook of
    another kind, read whole), which are never let go.
    A hidden sheet is passed over as `chosen_sheet` passes it, and a
    workbook with no visible sheet is refused in its words. Guarantees: a
    fixed function of the members; raises what `sheet_cells` raises.
    """
    best = chosen_sheet(sheets, "", shown, positions)
    largest = -1
    for entry in sheets:
        if entry.state != "visible" or not entry.part:
            continue
        if entry.part in seen:
            found = seen[entry.part]
        else:
            page = _part_named(parts, entry.part)
            if not page:
                continue
            found = sheet_cells(page, shown, strings, formats, most)
        held = _held_count(found[0])
        if held > largest:
            # ...the sheet read last is kept only while it is the largest,
            # so no more than two sheets' cells are held at once; a sheet
            # passed over is read again for its block of cells below.
            if best.part in seen and best.part not in fixed:
                del seen[best.part]
            seen[entry.part] = found
            best = entry
            largest = held
    return best


# -- from cells to a table --------------------------------------------
#
# THE SPELLING RULE IS THE SEAM. Every column path in this package reads
# TEXT, because a delimited file's cells are text and nothing else. A
# workbook's cells are not, so each class is written as one piece of
# text here, once, and the description publishes which class each cell
# came from beside the count. That is what lets the existing column
# machinery read a workbook column without knowing it is one, and what
# lets the twin write back the class it was given rather than whatever
# a reader would have made of the text.


def spelled(kind: str, text: str) -> str:
    """One cell as the column machinery reads it.

    A cell holding nothing -- absent, or present with no value at all --
    spells as the empty text, which is what an absent cell is in a
    delimited file. The two are told apart by the published census and
    not by the spelling, because no spelling could tell them apart and
    still be read back as the same value.
    """
    if not isinstance(kind, str) or not isinstance(text, str):
        raise TypeError("internal check: a cell's class or text was not text")
    if kind in (CELL_ABSENT, CELL_BLANK):
        return ""
    return text


@dataclasses.dataclass(frozen=True)
class Sheet:
    """One sheet read as a table, with the facts about how it sits.

    ``columns`` and ``classes`` hold one list per column, column-major
    and the same length, so a column's cells and what each cell WAS are
    read together. ``no_value`` is the set of spellings the reading took
    as no value where it counted a column's clocks (`table_of`), kept so
    every later question about the clocks is the reading's own
    (`stored_as_clocks`).
    """

    names: "tuple[str, ...]"
    header_cells: "tuple[str, ...]"
    columns: "list[list[str]]"
    classes: "list[list[str]]"
    formats: "list[list[str]]"
    formulas: "list[list[bool]]"
    n_rows: int
    header_row: int
    rows_above: int
    empty_rows_inside: int
    trailing_blank_rows: int
    trailing_blank_columns: int
    no_value: "frozenset[str]" = frozenset()


def _table_width(widths: "list[int]") -> int:
    """How wide the table is: the widest row of content it holds.

    THE WIDEST AND NOT THE COMMONEST, and the difference is a defect
    this rule was measured into. A data row may leave cells out -- an
    absent value, a formatted blank -- so the width most rows share can
    be NARROWER than the table; the study's Excel-shaped book has a
    28-cell header over data rows of 27, where the commonest width is
    27 and picking it stepped over the header and named the columns out
    of a record. No row can be WIDER than the set of columns the table
    has, so the widest row is the table's width, and a row above the
    table -- a title, a banner -- is narrower and is passed over.
    """
    widest = 0
    for width in widths:
        if width > widest:
            widest = width
    return widest


def _header_row_of(
    held: "dict[int, dict[int, Cell]]",
    content_rows: "list[int]",
    widths: "list[int]",
    wanted: int,
    first_column: int,
) -> int:
    """Which row of content holds the names (plan P4-D165).

    THE FIRST ROW HOLDING TWO CELLS OR MORE, AND NOT THE FIRST ROW
    REACHING THE WIDEST. The first writing took the first row as wide as
    the widest row, which is right for a title of one cell above a table
    of four -- and wrong for a header that leaves one of its own cells
    blank. Measured: a header `record_key`, blank, `arm` over thirty-one
    records is two cells wide against records of three, so the header
    was stepped over, the FIRST RECORD became the column names --
    `CASE-ZEBRA-471`, `37`, `amber`, one person's whole row published as
    names -- and the table lost that record. A title, a banner or a note
    above a table is ONE cell; a header of a table two or more columns
    wide is two or more, whichever of its cells are blank. So the header
    is the first row of content holding two cells, or the first reaching
    the table's width where the table is one column wide, or the written
    row index -- a header one narrower than the table whose missing cell
    is the first -- where the table is two wide.
    """
    for index in range(len(content_rows)):
        number = content_rows[index]
        if widths[index] >= 2 or widths[index] == wanted:
            return number
        missing_corner = (
            widths[index] == wanted - 1
            and (
                first_column not in held[number]
                or held[number][first_column].kind == CELL_BLANK
            )
        )
        if missing_corner:
            return number
    return content_rows[0]


def _first_row_of(reference: str) -> int:
    """The first row a range such as `A4:D200` names, or 0."""
    if not isinstance(reference, str):
        raise TypeError("internal check: a range was not text")
    place = reference.find(":")
    return reference_row(reference if place < 0 else reference[:place])


def marks_the_header(reading: Reading, header_row: int) -> bool:
    """Whether the sheet says in so many words that this row is its header.

    THE AUTOFILTER ALONE, AND NOT THE FROZEN PANE (plan P4-D281, the
    repair of review item 2 of the files review of 2026-09-18). This is
    the reader's question, and the reader asks it for one purpose: to
    decide whether a row standing under furniture may be published as
    the column NAMES without asking anybody (the owner's ruling of
    2026-09-17, item 8; plan P4-D232). Waiving that ruling takes
    evidence of the same standing as a column of numbers under a name
    that is not one, and an autofilter is that: its range BEGINS at a
    row, which is a person saying "these are the headings I filter by",
    and it is written on a header and never on a record.

    A FROZEN PANE SAYS WHERE THE SCROLLING STOPS AND NOT WHAT THE ROW
    IS. A person freezes two rows to keep a banner and a heading in
    view, or one row to keep a heading, or four to keep a logo -- the
    split is a viewing convenience, it falls where the person dragged
    it, and no reader can tell which of those a given split was.
    Measured on the tree before this rule, at a floor of five: a sheet
    holding `Study overview` in `A1` and two texts in `A2`/`B2` over 120
    records was read with placeholder names, 121 records and no text of
    that row anywhere; adding `<pane ySplit="2" state="frozen"/>` and
    nothing else published BOTH of that row's values as the column
    names, dropped the row count to 120 and copied them into the twin's
    own header, and the description passed every contract check. One
    attribute of a view turned a row the ruling protects into schema.

    `_marked_by_the_sheet` below is the OTHER question -- which of the
    rows standing above the table is the header -- and the pane still
    counts there, because that question is asked only among rows the
    reader has already settled are furniture, and answering it wrongly
    costs a row's PLACE and never its publication.

    Guarantees: accepts the workbook reading and a row number; returns a
    bool. Determinism: a fixed function of the two. Raises nothing. No
    I/O of any kind.
    """
    return bool(reading.autofilter) and _first_row_of(
        reading.autofilter
    ) == header_row


def _marked_by_the_sheet(reading: Reading, header_row: int) -> bool:
    """Whether the sheet itself marks this row as its header (P4-D174).

    Each a thing a person does to a header and never to a record: the
    rows frozen at the top end at that row, or the autofilter -- a
    defined table's included -- begins at it. Both are published and
    written back, so a twin is marked the same way. A merged banner was
    measured as evidence and taken out again: the twin merges nothing.
    """
    if reading.frozen_rows == header_row:
        return True
    return bool(reading.autofilter) and _first_row_of(reading.autofilter) == header_row


def _row_leads_the_table(cells: "dict[int, Cell]") -> bool:
    """Whether a row of one cell above the header is furniture (P4-D186).

    THE PREAMBLE RULE, ASKED OF A ROW. A row holding nothing but one
    cell of text that is empty, holds a space or begins with `#` is what
    a delimited file's survey steps over as a blank, title or comment
    line (`dialect.lone_field_leads_a_table`); its SHAPE is published as
    `rows_above_header` and its text never is. A row of one word, or of
    one number, date, truth value or error, is not furniture: it is the
    names of a table that leaves its other names blank, exactly as a
    text file's one-word line is.
    """
    for place in sorted(cells):
        entry = cells[place]
        if entry.kind in (CELL_BLANK, CELL_ABSENT, CELL_EMPTY):
            continue
        if entry.kind != CELL_TEXT:
            return False
        if entry.text and not dialect.lone_field_leads_a_table(entry.text):
            return False
    return True


def texts_alone_above(reading: Reading, above: int) -> "tuple[tuple[int, str, bool], ...]":
    """The text of each row standing above a sheet's records, and whether it is a value of its column.

    A TITLE AND A RECORD WITH ONE CELL FILLED HAVE ONE SHAPE, and the rule
    that steps over the first stepped over the second (plan P4-D746): a
    sheet without names lost the records above its first full one,
    whichever way its first row was declared. A title is written once; a
    value of a column stands in it again and again. ``above`` is how many
    rows stand above the records, one cell each (`_header_row_of`). A
    comment and a drawn line are no value however often they stand
    (`_comment_or_drawn_line`).

    Guarantees: accepts the sheet's reading and the count; returns one
    entry for each such row holding text, in row order: its number, its
    text, and whether the text stands twice or more in its column, the
    rows above and the records counted together. Determinism: a fixed
    function of the two. Raises nothing. No I/O of any kind.
    """
    alone: "dict[int, Cell]" = {}
    times: "dict[int, dict[str, int]]" = {}
    if above > 0:
        for cell in reading.cells:
            if cell.row <= above and cell.kind == CELL_TEXT:
                alone[cell.row] = cell
                if cell.column not in times:
                    times[cell.column] = {}
                times[cell.column][cell.text] = 0
    if not alone:
        return ()
    for cell in reading.cells:
        if cell.kind == CELL_TEXT and cell.column in times and cell.text in times[cell.column]:
            times[cell.column][cell.text] += 1
    found: "list[tuple[int, str, bool]]" = []
    for row in sorted(alone):
        text = alone[row].text
        again = times[alone[row].column][text] > 1
        found += [(row, text, again and not _comment_or_drawn_line(text))]
    return tuple(found)


def _comment_or_drawn_line(text: str) -> bool:
    """Whether a text standing alone above a table is a comment or a drawn line, and so no value of a column.

    A comment begins with `#`. A drawn line, as `- - -`, holds neither a
    letter nor a figure: nothing but the signs of ASCII, of Latin-1 below
    U+00C0 and of U+2000 to U+2BFF, the dashes, bullets and box-drawing
    signs among them. Any other character is read as a letter.

    Guarantees: a fixed function of the text. Raises TypeError for what
    is not text. No I/O of any kind.
    """
    if not isinstance(text, str):
        raise TypeError("internal check: a cell's text was not text")
    if text.strip()[0:1] == "#":
        return True
    for one in text:
        if "0" <= one <= "9" or "a" <= one <= "z" or "A" <= one <= "Z":
            return False
        if one > "\u00bf" and not "\u2000" <= one <= "\u2bff":
            return False
    return True


def _settled_header_row(
    reading: Reading,
    held: "dict[int, dict[int, Cell]]",
    content_rows: "list[int]",
    header_row: int,
    names_on_top: bool,
    published_header: int,
    records: bool,
) -> int:
    """Which row holds the names, where rows of one cell stand above it.

    THE HEADER RULE STEPS OVER ROWS OF ONE CELL, AND THE PREAMBLE RULE
    SAYS WHICH OF THEM IT MAY STEP OVER (plan P4-D186, which withdraws
    P4-D174's question). A title above the names is one cell, and so is
    a header naming one column and leaving the others blank -- `subject`
    in `A1` over records of three texts, whose first record the rule took
    for the names and published whole. P4-D174 stopped every such sheet
    and asked, which refused workbooks a text file of the same rows is
    read from without a question. The rows stepped over are now asked
    what a delimited file's lines are asked: each row that leads the
    table (`_row_leads_the_table`) is furniture, published by its count
    and never by its text, and the first row that does not is the names.
    The row taken as names then meets the same question a text file's
    header does -- a row that reads as a record stops the run and asks.

    What settles it before that, in order: the sheet marking the rule's
    row (`_marked_by_the_sheet`); the person's `--first-row names`, which
    puts the names on the first row of content; the validator's
    ``published_header``, the row the checked description puts its
    names on, where that is one of the rows in question. A reading of
    records (``records``) names the row its records start on the same
    way, the description's or the one `texts_alone_above` found (plan
    P4-D746), and there that row comes first: a sheet of records has no
    header for its frozen rows to mark, and two frozen rows over records
    whose first held `not obtained` alone cost that record.
    """
    stepped: "list[int]" = []
    for number in content_rows:
        if number < header_row:
            stepped += [number]
    if records:
        for number in stepped:
            if number == published_header:
                return number
    if not stepped or _marked_by_the_sheet(reading, header_row):
        return header_row
    if names_on_top:
        return content_rows[0]
    if published_header == header_row:
        return header_row
    for number in stepped:
        if number == published_header:
            return number
    for number in stepped:
        if not _row_leads_the_table(held[number]):
            return number
    return header_row


def _read_as_one_column(
    column: "list[str]",
    held: "dict[int, dict[int, Cell]]",
    place: int,
    rows: "tuple[int, int]",
    kinds_of: "dict[str, str]",
    epoch_1904: bool,
    timed: bool,
    clocks: int,
    days: bool = False,
) -> None:
    """Spell a column's date and time cells one way for the whole column.

    THE DAY A DATE FORMAT HIDES A TIME IN (plan P4-D382). A date format
    shows a cell's day and hides its time, and every reader hands the
    time back all the same: pandas and openpyxl return a date-time.
    `dialect.sheet_serial_moment` spells each cell alone, a whole day as
    `YYYY-MM-DD` and anything else as a moment, so a column of moments
    with a few cells at midnight read as a few bare dates among moments.
    Measured on 1,000 moments wearing `m/d/yyyy`, six of them at
    midnight: the column was read as moments with those six counted
    unparsed, the twin wrote them as text, and `validate` exited 3 on
    the twin of the person's own table -- the commonest shape there is,
    since a column of moments holds well under one in a hundred at
    midnight. Where ``timed`` -- MORE than one in a hundred of the
    column's dated date-format cells hold a time (`DAYS_PER_TIMED_CELL`)
    -- each date-format cell read as a whole day is spelled as the
    moment at midnight it is.

    THE FEW TIMED CELLS AMONG DAYS. Where ``days`` -- some date-format
    cells hold a time, but one in a hundred or fewer -- each of those
    cells is spelled as the day its format shows, `YYYY-MM-DD`, so the
    column reads as days with every cell parsed. Measured on 995
    weekday dates beside 5 timed cells under `m/d/yyyy`: spelled as
    moments, the twin lost the weekday census and fell on a weekend
    0.282 of the time against the source's 0.0; left unparsed, the
    twin wrote 5 text cells, `validate` exited 3 and pandas read the
    twin's column as text (and so at 1, 10, 40 and 50 timed cells). A
    column of whole days alone is neither, and reads as dates as it
    always did.

    THE CLOCKS (see `dialect.sheet_serial_second`). ``clocks`` is
    `CLOCKS_NONE` where the column's time-format numbers are not every
    present cell of it holding a value -- a word the run reads as no
    value is not present (`table_of`'s ``no_value``) -- or not every one
    a whole second of the day; otherwise each is spelled as its clock,
    `HH:MM` where it is `CLOCKS_MINUTES` -- every one at second nought
    -- and `HH:MM:SS` where it is `CLOCKS_SECONDS`. ``rows`` is the table's first and
    last sheet row, so a cell at sheet row `n` stands at `n - rows[0]`.

    WHY A SECOND PASS AND NOT A LIST. The walk keeps three facts per
    column and no record per cell: a column of a million dates that
    needs no respelling costs nothing here, and one that does is walked
    once more over the cells already held.

    Guarantees: changes ``column`` in place at date-format and time-format
    number cells and nowhere else. Determinism: a fixed function of the
    arguments. Raises nothing. No I/O of any kind.
    """
    if not timed and not days and clocks == CLOCKS_NONE:
        return
    first, last = rows
    for number in range(first, last + 1):
        if number not in held or place not in held[number]:
            continue
        standing = held[number][place]
        if standing.kind != CELL_NUMBER:
            continue
        kind = kinds_of[standing.number_format]
        at = number - first
        if kind == FORMAT_DATE and days:
            if dialect.sheet_moment_kind(column[at]) == FORMAT_DATETIME:
                column[at] = column[at][0:10]
            continue
        if kind == FORMAT_DATE and timed:
            if dialect.sheet_moment_kind(column[at]) == FORMAT_DATE:
                column[at] = dialect.sheet_serial_moment(
                    spelled(standing.kind, standing.text),
                    FORMAT_DATETIME,
                    epoch_1904,
                    0,
                )
            continue
        if kind == FORMAT_TIME and clocks != CLOCKS_NONE:
            second = dialect.sheet_serial_second(
                spelled(standing.kind, standing.text)
            )
            column[at] = dialect.sheet_clock_text(
                second, clocks == CLOCKS_SECONDS
            )


# A COLUMN OF MOMENTS OR A COLUMN OF DAYS (`_read_as_one_column`): a
# column whose date-format cells hold a time in more than one cell of
# every DAYS_PER_TIMED_CELL + 1 is read as moments; one with fewer timed
# cells is read as days, each timed cell as the day its format shows.
# The line is the default parse line, `taxonomy.Settings`'s
# `minimum_parse_rate` of 0.99, read as cells: one cell in a hundred is
# the share a column may hold of another kind and still read as one.
DAYS_PER_TIMED_CELL = 99

# How a column's time-format numbers are spelled (`_read_as_one_column`):
# left as numbers, read as `HH:MM`, or read as `HH:MM:SS`.
CLOCKS_NONE = 0
CLOCKS_MINUTES = 1
CLOCKS_SECONDS = 2


def table_of(
    reading: Reading,
    shown: str = "",
    records_from_the_top: bool = False,
    names_on_top: bool = False,
    published_header: int = 0,
    records_from_the_header: bool = False,
    no_value: "frozenset[str]" = frozenset(),
) -> Sheet:
    """The table a sheet holds: its names, its cells and where it sits.

    ``no_value`` holds the spellings this run reads as no value -- a
    word the vocabulary reads so, such as `NA`, or one named with
    `--missing-value` (`taxonomy.missing_cells`, handed over by the
    caller, `reading.no_value_spellings`) -- and a cell holding one is
    not a present cell where the clocks of its column are counted
    (`_read_as_one_column`). Empty, every value cell is present.

    THE HEADER IS FOUND BY WIDTH, and the rule is `_header_row_of`'s:
    rows a person puts above a table -- a title, a merged banner, a note
    -- hold one cell where a header of the table holds two or more.

    ``records_from_the_top`` is the person's `--first-row data` (plan
    P4-D165): no row holds names, every row from the sheet's first is a
    record, and the columns are named by the caller. The workbook branch
    of the reader used to drop that declaration, so a person who said
    their first row was a record still had it published as names.

    ``records_from_the_header`` is the reader's own answer where the row
    the header rule found cannot be told from a record (the owner's
    ruling of 2026-09-17, item 8; plan P4-D232): the rows ABOVE that row
    stay furniture, counted and never published, and the row itself is
    the first record. It differs from ``records_from_the_top`` in
    exactly that: a title above the table is a title either way, and
    reading it as a record would publish its text as a value of the
    first column, which contract FD11 and plan P4-D80 forbid at every
    smallest group.

    WHERE THE HEADER IS NOT SETTLED (`_header_unsettled`, plan P4-D174),
    ``names_on_top`` is the person's `--first-row names`: the first row
    of content holds the names, as every reader takes it. The validator
    passes ``published_header`` instead -- the row the description's
    `rows_above_header` puts the names on -- and it settles the reading
    where it is one of the two. Otherwise the header rule's row stands
    and the sheet says it is unsettled.

    THE COLUMNS START AT THE SHEET'S FIRST COLUMN (plan P4-D165). A table
    whose header begins in `C1` is three columns wide to every reader --
    pandas reads the two columns before it as columns holding nothing --
    and the first writing started the table at its first column of
    content, so its twin moved the table to `A1` and code that reached a
    column by its position reached a different one. The columns before
    the table's first content are columns of the table, holding nothing,
    as they are to the readers.

    Rows holding nothing INSIDE the table stay: every reader keeps them
    as a record of nothing, so the rows between the header and the last
    row of content are all counted whether the file writes them or not.
    Rows and columns of formatted blanks BELOW and BEYOND the table are
    not the table: the readers trim them, the sheet's own last row and
    column count them, and they are published as a fact of their own.

    Errors raised: ProfileError where the table's rectangle -- every
    place from its first row and column to its last, stored or not --
    passes `MAXIMUM_CELLS`. That is measured BEFORE any column is built,
    because a sheet storing two cells far apart used to pass the cap on
    stored cells and then build a table of a million.
    """
    held: "dict[int, dict[int, Cell]]" = {}
    for cell in reading.cells:
        if cell.row not in held:
            held[cell.row] = {}
        held[cell.row][cell.column] = cell
    content_rows: "list[int]" = []
    content_columns: "dict[int, bool]" = {}
    for number in sorted(held):
        filled = False
        for place in sorted(held[number]):
            if held[number][place].kind != CELL_BLANK:
                filled = True
                content_columns[place] = True
        if filled:
            content_rows += [number]
    if not content_rows or not content_columns:
        return Sheet((), (), [], [], [], [], 0, 0, 0, 0, 0, 0)
    places = sorted(content_columns)
    first_column = places[0] if places[0] < 1 else 1
    last_column = places[len(places) - 1]
    last_row = content_rows[len(content_rows) - 1]
    # Counted over the cells each row STORES, never over the span, so the
    # work here is bounded by the cells already read.
    widths: "list[int]" = []
    for number in content_rows:
        width = 0
        for place in held[number]:
            if place < first_column or place > last_column:
                continue
            if held[number][place].kind != CELL_BLANK:
                width = width + 1
        widths += [width]
    wanted = _table_width(widths)
    header_row = 0
    top = content_rows[0] if content_rows[0] < 1 else 1
    above = 0
    if not records_from_the_top:
        header_row = _header_row_of(
            held, content_rows, widths, wanted, first_column
        )
        header_row = _settled_header_row(
            reading, held, content_rows, header_row, names_on_top,
            published_header, records_from_the_header,
        )
        top = header_row + 1
        if records_from_the_header:
            # The row the header rule found is a record, and every row
            # above it is furniture still (plan P4-D232).
            top = header_row
            above = header_row - 1 if header_row else 0
            header_row = 0
    span = (last_row - top + 1) * (last_column - first_column + 1)
    spanned = reading.most_cells if reading.most_cells > MAXIMUM_CELLS else MAXIMUM_CELLS
    if span > spanned:
        raise errors.ProfileError(
            errors.workbook_table_spans_too_many_cells(shown, spanned)
        )
    # EVERY ROW ABOVE THE HEADER, AND NOT ONLY THE ROWS OF CONTENT
    # (repair of landing 2b.10). The count published here is what the
    # twin writes above its own header, so a row the source had and
    # this count leaves out is a row the twin does not have. A blank row
    # between a title and the header is not content, and the twin came up
    # short by exactly those rows until the count was read off the
    # header's own row number: measured on the study's titled book,
    # pandas read 15 rows from the source and 13 from its twin. Where
    # every row is a record there is no header and nothing stands above.
    rows_above = header_row - 1 if header_row else above
    header_cells: "list[str]" = []
    if header_row:
        for place in range(first_column, last_column + 1):
            if place in held[header_row]:
                entry = held[header_row][place]
                header_cells += [spelled(entry.kind, entry.text)]
                continue
            header_cells += [""]
    names = dialect.named_columns(tuple(header_cells))
    columns: "list[list[str]]" = []
    classes: "list[list[str]]" = []
    formats: "list[list[str]]" = []
    formulas: "list[list[bool]]" = []
    for _place in range(first_column, last_column + 1):
        columns += [[]]
        classes += [[]]
        formats += [[]]
        formulas += [[]]
    n_rows = 0
    empty_inside = 0
    # A DATE CELL IS READ AS ITS DATE (`dialect.sheet_serial_moment`):
    # the kind of each code is worked out once, not once per cell, and
    # so are the figures it shows after the second (plan P4-D259).
    kinds_of: "dict[str, str]" = {}
    figures_of: "dict[str, int]" = {}
    held_once: "dict[str, str]" = {}
    # FACTS ABOUT A COLUMN AND NOT ABOUT A CELL (plan P4-D382), gathered
    # in this one walk and settled after it by `_read_as_one_column`:
    # how many date-format cells held a time and how many were read as
    # whole days; how many cells hold a value and how many are
    # time-format numbers; whether every one of those is a whole second
    # of the day, and whether any is off the minute.
    timed: "list[int]" = []
    whole: "list[int]" = []
    valued: "list[int]" = []
    clocked: "list[int]" = []
    clockable: "list[bool]" = []
    off_minute: "list[bool]" = []
    for _place in range(first_column, last_column + 1):
        timed += [0]
        whole += [0]
        valued += [0]
        clocked += [0]
        clockable += [True]
        off_minute += [False]
    for number in range(top, last_row + 1):
        n_rows = n_rows + 1
        holding = False
        for place in range(first_column, last_column + 1):
            index = place - first_column
            standing: "Cell | None" = None
            if number in held and place in held[number]:
                standing = held[number][place]
            if standing is None:
                columns[index] += [""]
                classes[index] += [CELL_ABSENT]
                formats[index] += [GENERAL_FORMAT]
                formulas[index] += [False]
                continue
            shown_text = spelled(standing.kind, standing.text)
            if standing.kind == CELL_NUMBER:
                code = standing.number_format
                if code not in kinds_of:
                    kinds_of[code] = format_kind(code)
                    figures_of[code] = dialect.sheet_format_figures(code)
                stored = shown_text
                shown_text = dialect.sheet_serial_moment(
                    shown_text,
                    kinds_of[code],
                    reading.epoch_1904,
                    figures_of[code],
                )
                if kinds_of[code] == FORMAT_DATE:
                    read_as = dialect.sheet_moment_kind(shown_text)
                    if read_as == FORMAT_DATETIME:
                        timed[index] = timed[index] + 1
                    elif read_as == FORMAT_DATE:
                        whole[index] = whole[index] + 1
                elif kinds_of[code] == FORMAT_TIME:
                    clocked[index] = clocked[index] + 1
                    second = dialect.sheet_serial_second(stored)
                    if second < 0:
                        clockable[index] = False
                    elif second % 60:
                        off_minute[index] = True
            # ...each text held once a sheet (lane FORMATS-1): a date's text
            # is made anew for each cell, and the table's columns live
            # through the whole description.
            if shown_text in held_once:
                shown_text = held_once[shown_text]
            else:
                held_once[shown_text] = shown_text
            columns[index] += [shown_text]
            classes[index] += [standing.kind]
            formats[index] += [standing.number_format]
            formulas[index] += [standing.formula]
            if standing.kind in dialect.SHEET_VALUE_CLASSES and (
                standing.kind == CELL_NUMBER or shown_text not in no_value
            ):
                valued[index] = valued[index] + 1
            if standing.kind not in (CELL_ABSENT, CELL_BLANK):
                holding = True
        if not holding:
            empty_inside = empty_inside + 1
    # A ROW OF TOTALS UNDER THE TABLE IS REFUSED IN WORDS (lane FORMATS-1),
    # as a delimited file's is (lane ZOO-X; the owner's decision that such a
    # row stays refused): the last row, and no other, opening with a word
    # naming a total (`dialect.TOTAL_WORDS`) under at least
    # `dialect.ROWS_ABOVE_LINES_LEAST` rows. Measured on an invented visits
    # workbook with a `Total` row of sums under 20,000 rows: it was read as
    # a 20,001st visit, its sum the column's largest value by far.
    if columns and n_rows - 1 >= dialect.ROWS_ABOVE_LINES_LEAST:
        totals = 0
        last_total = -1
        for at in range(len(columns[0])):
            if parsing.folded(columns[0][at]) in dialect.TOTAL_WORDS:
                totals = totals + 1
                last_total = at
        if totals == 1 and last_total == n_rows - 1:
            raise errors.ProfileError(errors.total_row_under_the_table(shown))
    for index in range(len(columns)):
        # A COLUMN IS READ AS CLOCKS ONLY WHERE EVERY PRESENT CELL HOLDING
        # A VALUE IS A TIME-FORMAT NUMBER. A word the run reads as no
        # value -- `NA`, or one named with `--missing-value` -- is not a
        # present cell (the repair of review item 3 of landing R3):
        # counted, 31 `NA` cells beside 969 whole-minute clocks left the
        # column numbers, and its twin, read by openpyxl, held 968 times
        # and a date-time, 968 of them off the minute, with no miss
        # reported. Any other value cell beside them leaves the column the
        # numbers it read as before, and where the clocks are most of its
        # present cells the profile refuses it (`mixed_storage`).
        clocks = CLOCKS_NONE
        if clocked[index] and clocked[index] == valued[index]:
            if clockable[index]:
                clocks = CLOCKS_SECONDS if off_minute[index] else CLOCKS_MINUTES
        _read_as_one_column(
            columns[index],
            held,
            first_column + index,
            (top, last_row),
            kinds_of,
            reading.epoch_1904,
            # A COLUMN OF MOMENTS AND NOT A COLUMN OF DAYS: more than
            # one dated cell in a hundred holds a time. A column of days
            # with fewer timed cells stays a column of days and reads each
            # timed cell as the day it shows -- spelling every day as a
            # midnight moment there cost the column its weekday census
            # (measured: 995 weekday dates beside 5 timed cells, twin
            # weekend share 0.003 -> 0.282), and leaving the timed cells
            # unparsed wrote them as text and failed the twin's own
            # validation (measured at 1, 5, 10, 40 and 50 in 1,000).
            timed[index] * DAYS_PER_TIMED_CELL > whole[index],
            clocks,
            0 < timed[index]
            and timed[index] * DAYS_PER_TIMED_CELL <= whole[index],
        )
    trailing_rows = 0
    for number in sorted(held):
        if number > last_row:
            trailing_rows = trailing_rows + 1
    trailing_columns = 0
    counted: "dict[int, bool]" = {}
    for number in sorted(held):
        for place in sorted(held[number]):
            if place > last_column:
                counted[place] = True
    trailing_columns = len(counted)
    return Sheet(
        names=names,
        header_cells=tuple(header_cells),
        columns=columns,
        classes=classes,
        formats=formats,
        formulas=formulas,
        n_rows=n_rows,
        header_row=header_row,
        rows_above=rows_above,
        empty_rows_inside=empty_inside,
        trailing_blank_rows=trailing_rows,
        trailing_blank_columns=trailing_columns,
        no_value=no_value,
    )


# -- what the description publishes about a workbook -------------------
#
# WHAT IS NOT HERE IS THE POINT. The disclosure rule names the facts of
# a workbook that measure or name one person, and none of them is in
# this block: not the sheet's NAME (a sheet or a title can be somebody's
# name), not a column width (an autofit width measures the longest value
# in the column, so it is a measurement of one cell), not a comment or
# its author, not a hidden row, not per-row styling, not a hyperlink's
# target, not the document's author or company, and not any cache of
# real values. The sheet is published by its POSITION and the person is
# told on their own screen which sheet was read.
#
# WHICH COUNTS ARE HELD TO THE SMALLEST GROUP, AND WHICH ARE NOT, said
# exactly rather than in general (repair of landing 2b.10; the comment
# here read "every count" while five of them were published raw, a count
# of one among them).
#
# HELD, through `dialect.sheet_census` and `dialect.sheet_count`: every
# per-column census, each column's formulas and `empty_rows_inside`.
# What these count is ROWS OF THE TABLE -- a row per person, in most
# tables anyone brings here -- so a count of one names the row that holds
# it, a count one short of the whole names the row that does not, and a
# count withheld beside published ones names it again by subtraction
# (plan P4-D164). The rules are written once, in `dialect`, and contract
# WB3 is their executable form on the loader's side.
#
# NOT HELD, and each for the same stated reason: `rows_above_header`,
# `trailing_blank_rows`, `trailing_blank_columns`, `frozen_rows`,
# `defined_names`, `sheet_count` and `sheet_position` count the SHEET'S
# FURNITURE and not the table's records. One title row above a header,
# one frozen row, one column of formatted blanks beyond the last column
# and one defined name are facts about how somebody laid a sheet out;
# none of them is a row of data, so no person is named or counted by
# publishing one of them, and the twin cannot be written without them.
# A count of these is not a count of anybody.
#
# `sheet_names` is neither: a name is published only when it is one this
# version would write itself, which the publication guard settles, and
# withheld otherwise.

WORKBOOK_KEYS = dialect.SHEET_KEYS

WORKBOOK_COLUMN_KEYS = dialect.SHEET_COLUMN_KEYS

DATE_SYSTEM_1900 = dialect.SHEET_DATE_SYSTEM_1900
DATE_SYSTEM_1904 = dialect.SHEET_DATE_SYSTEM_1904
DATE_SYSTEMS = dialect.SHEET_DATE_SYSTEMS


def _counted(kinds: "list[str]", every: "tuple[str, ...]") -> "dict[str, int]":
    """How many of these entries are each key of a closed key space."""
    counts: "dict[str, int]" = {}
    for key in every:
        counts[key] = 0
    for kind in kinds:
        if kind in counts:
            counts[kind] = counts[kind] + 1
    return counts


def _census(
    kinds: "list[str]", every: "tuple[str, ...]", total: int, floor: int
) -> "dict[str, object]":
    """One census over a closed key space, under `dialect.sheet_census`."""
    published = dialect.sheet_census(_counted(kinds, every), every, total, floor)
    out: "dict[str, object]" = {}
    for key in every:
        out[key] = published[key]
    return out


def _present_cells(census: "dict[str, object]") -> "int | None":
    """How many cells of a column the published census says are THERE.

    THE SECOND POPULATION A FORMULA COUNT LIES IN (round 2 of the
    review, the disclosure pass, item 6). Every class but `absent`
    holds a cell the sheet carries, and a formula is one of those, so
    this is the total a reader subtracts the formula count from. It is
    a fact of the CENSUS and of nothing else: the answer is None where
    any class of it is withheld, because a census holding a count back
    publishes no total for a reader to subtract from in the first
    place.

    Guarantees: accepts one published cell-class census; returns the
    present cells or None. Determinism: a fixed function of the census,
    whose keys are read in the closed order. Raises nothing. No I/O.
    """
    present = 0
    for key in CELL_CLASSES:
        if key not in census:
            return None
        counted = census[key]
        if not isinstance(counted, int):
            return None
        if key == CELL_ABSENT:
            continue
        present = present + counted
    return present


def _format_census(
    codes: "list[str]", total: int, floor: int
) -> "dict[str, object]":
    """What KIND of thing each cell's format makes it, counted.

    THE KIND AND NOT THE CODE, and the reason is a disclosure one rather
    than a convenience. A format code is text out of the file -- a
    custom one may spell a currency, a unit or a label somebody typed --
    and every published sentence in this package is a form it can
    rebuild from its own vocabulary. A census keyed by codes would
    publish that text as a KEY. The kind is what the readers actually
    act on (the study's finding: a date is a number wearing a format,
    and the kind of format decides the type), it is one of six words of
    synthtwin's own, and it is what the twin needs to write the column
    back. The code itself is read, and decides the kind; it is not
    published. That is a stated limit of this landing: a twin cannot
    reproduce a custom format code it was never told.
    """
    kinds: "list[str]" = []
    for code in codes:
        kinds += [format_kind(code)]
    return _census(kinds, FORMAT_KINDS, total, floor)


def _value_codes(classes: "list[str]", codes: "list[str]") -> "list[str]":
    """The format codes the cells HOLDING a value wear, in row order.

    A cell holding nothing wears a format nobody reads it through -- an
    absent cell wears none at all -- so a column two thirds empty used
    to publish the general format for its dates.
    """
    out: "list[str]" = []
    for index in range(len(codes)):
        if index < len(classes) and classes[index] in dialect.SHEET_VALUE_CLASSES:
            out += [codes[index]]
    return out


def _leading_code(
    classes: "list[str]",
    codes: "list[str]",
    kinds: "dict[str, object]",
    floor: int,
) -> str:
    """The format code this column may publish, from its commonest one.

    THE CODE IS PUBLISHED AS WRITTEN WHERE IT SPEAKS ONLY THE FORMAT
    LANGUAGE (plan P4-D189): a code built of that language's own tokens
    alone (`dialect.sheet_format_code_publishable`) -- `00000`,
    `yyyy-mm-dd hh:mm` -- is published as the source wrote it, so the
    twin wears it; what follows is the rule for every other code.

    THE CODE IS PUBLISHED NOW, AND ONLY EVER ONE OF OURS (plan P4-D79).
    Part 1 of this landing published the KIND alone and withheld the
    code, on the ground that a custom code is text out of the person's
    file. That reasoning stands and is unchanged -- what changed is that
    a twin of a workbook has to be WRITTEN, and a date column written
    with no format code comes back from every reader as a column of
    five-digit numbers. So the column's commonest code is published when
    it is one of Excel's own built-in codes, which are the standard's
    vocabulary and nobody's text, and otherwise the CANONICAL code of
    its kind is published in its place. A code somebody typed is never
    published and never written: the twin wears the standard spelling of
    a date rather than theirs, which is the landing's stated limit.

    IT IS THE COMMONEST AMONG THE CELLS HOLDING A VALUE, AND ONLY WHERE
    IT IS WORN BY THE LINE (plan P4-D164). The code a column publishes
    tells a reader which kind of cell is commonest without a count, and
    it is also what the twin writes a cell with where the census held
    every count back -- so it stands where it is a group's and never
    where it is one cell's: a code worn by fewer cells than the line
    gives way to the canonical code of the commonest KIND that reaches
    it, and to the general format where none does. A kind the census
    publishes as nought is never the one chosen.
    """
    line = dialect.sheet_line(floor)
    held = _value_codes(classes, codes)
    counts: "dict[str, int]" = {}
    kind_counts: "dict[str, int]" = {}
    for code in held:
        counts[code] = (counts[code] if code in counts else 0) + 1
        kind = format_kind(code)
        kind_counts[kind] = (kind_counts[kind] if kind in kind_counts else 0) + 1
    best = ""
    seen = 0
    for code in sorted(counts):
        if counts[code] > seen:
            seen = counts[code]
            best = code
    chosen = GENERAL_FORMAT
    if best and seen >= line and not _denied_kind(kinds, format_kind(best)):
        chosen = best
        if not dialect.sheet_format_code_publishable(best):
            chosen = _canonical_code(format_kind(best))
        return chosen
    widest = ""
    many = 0
    for kind in FORMAT_KINDS:
        if kind in kind_counts and kind_counts[kind] > many:
            many = kind_counts[kind]
            widest = kind
    if widest and many >= line and not _denied_kind(kinds, widest):
        return _canonical_code(widest)
    if not _denied_kind(kinds, FORMAT_PLAIN):
        return GENERAL_FORMAT
    # Every cell wears a kind other than plain, and no value-holding cell
    # wears one by the line: the kind the census counts most is written.
    most = FORMAT_PLAIN
    largest = 0
    for kind in FORMAT_KINDS:
        found = kinds[kind] if kind in kinds else None
        if isinstance(found, int) and found > largest:
            largest = found
            most = kind
    return _canonical_code(most)


def _denied_kind(kinds: "dict[str, object]", kind: str) -> bool:
    """Whether the published census says no cell wears this kind."""
    if kind not in kinds:
        return False
    found = kinds[kind]
    return isinstance(found, int) and not isinstance(found, bool) and found == 0


def _canonical_code(kind: str) -> str:
    """The canonical code of one kind of format."""
    canonical = dialect.SHEET_CANONICAL_FORMAT_CODES[kind]
    if isinstance(canonical, str):
        return canonical
    return GENERAL_FORMAT


def _value_class(classes: "list[str]", floor: int) -> "str | None":
    """Which class most of the column's value-holding cells are (P4-D164).

    THE ONE FACT A WITHHELD CENSUS STILL OWES THE TWIN. Where one cell of
    a column is unlike the rest -- one absent cell among two hundred
    texts of digits -- the census may publish no count at all, because
    any count it published would let a reader subtract the odd cell's.
    The twin then has nothing to tell a text of digits from a number by,
    and `00123` would be written as the number 123. So the commonest
    value class is published by NAME, without a count, where it is held
    by the line; a class held by fewer is not published.
    """
    counts = _counted(classes, dialect.SHEET_VALUE_CLASSES)
    best = ""
    seen = 0
    for kind in dialect.SHEET_VALUE_CLASSES:
        if counts[kind] > seen:
            seen = counts[kind]
            best = kind
    if best and seen >= dialect.sheet_line(floor):
        return best
    return None


def stored_as_dates(
    texts: "list[str]",
    classes: "list[str]",
    codes: "list[str]",
    missing: "tuple[bool, ...]" = (),
) -> bool:
    """Whether a workbook stores most of a column's present cells as dates.

    A cell is STORED AS A DATE where it is a number wearing a date or a
    date-and-time format that the reader read as its date
    (`dialect.sheet_moment_kind` of its text), or a date cell holding
    ISO text (`t="d"`, `dialect.sheet_iso_date`). The answer is true
    where those are more than half the cells holding a value
    (`dialect.SHEET_VALUE_CLASSES`) that are PRESENT, and it is what
    lets a column of stored dates be read as dates beside a few text
    cells no date format reads (`taxonomy._stored_date_format`, plan
    P4-D382).

    A MISSING WORD IS NOT A PRESENT CELL (review item 2 of landing R3).
    ``missing`` gives, by position, the cells the column's reading takes
    out as no value (`taxonomy.missing_cells`): a word such as `NA`, or
    one named with `--missing-value`. Counted among the value cells,
    1,000 `NA` cells beside 950 stored dates and 50 dates typed in as
    text put the stored dates under half, and the column was read as
    free text with a twin holding no date. Empty, no cell is taken out;
    `profile.stored_as_of` asks for the marks only of a column holding a
    stored date at all (`stored_date_counts`), because they cost 1.6 to
    1.8 s of CPU over a million cells.

    Guarantees: accepts one column's texts, cell classes and format
    codes, the same length, and ``missing`` empty or of that length;
    returns a bool. Determinism: a fixed function of the four. Raises
    nothing. No I/O of any kind.
    """
    held, dated = stored_date_counts(texts, classes, codes, missing)
    return held > 0 and dated * 2 > held


def stored_date_counts(
    texts: "list[str]",
    classes: "list[str]",
    codes: "list[str]",
    marks: "tuple[bool, ...]" = (),
) -> "tuple[int, int]":
    """How many value cells are present, and how many of them are stored dates.

    `stored_as_dates`'s walk, its rule stated there: a cell marked in
    ``marks`` is not counted. Guarantees: a fixed function of the four;
    returns the two counts. Raises nothing. No I/O of any kind.
    """
    held = 0
    dated = 0
    kinds_of: "dict[str, str]" = {}
    for index in range(len(classes)):
        kind = classes[index]
        if kind not in dialect.SHEET_VALUE_CLASSES or index >= len(texts):
            continue
        if index < len(marks) and marks[index]:
            continue
        held = held + 1
        text = texts[index]
        if kind == CELL_DATE:
            if dialect.sheet_iso_date(text):
                dated = dated + 1
            continue
        if kind != CELL_NUMBER or index >= len(codes):
            continue
        code = codes[index]
        if code not in kinds_of:
            kinds_of[code] = format_kind(code)
        if kinds_of[code] in _KINDS_READ_TOGETHER and (
            dialect.sheet_moment_kind(text)
        ):
            dated = dated + 1
    return held, dated


def stored_as_clocks(
    texts: "list[str]",
    classes: "list[str]",
    codes: "list[str]",
    no_value: "frozenset[str]" = frozenset(),
) -> bool:
    """Whether a workbook stores every present value cell of a column as a clock.

    True where at least one cell holds a value and every PRESENT cell
    that does is a number wearing a time format that the reader read as
    its clock (`_read_as_one_column`, `dialect.sheet_clock_serial` of
    its text). It is what keeps such a column from a list of labels
    whose held-back levels its twin could not write as clocks
    (`taxonomy._decide`, plan P4-D382).

    ``no_value`` is the reading's own set of spellings it took as no
    value (`Sheet.no_value`, `table_of`): a value cell other than a
    number holding one is no present cell (the repair of review item 3
    of landing R3) -- `NA` beside clocks, or a word named with
    `--missing-value` -- as it was none to the reader that spelled the
    clocks. Asked through the reading's set and not its settings, the
    question stops at the first cell that is neither, as it always did,
    so a column of text or of plain numbers costs one cell.

    Guarantees: accepts one column's texts, cell classes and format
    codes, the same length, and the set; returns a bool. Determinism: a
    fixed function of the four. Raises nothing. No I/O of any kind.
    """
    held = 0
    kinds_of: "dict[str, str]" = {}
    for index in range(len(classes)):
        kind = classes[index]
        if kind not in dialect.SHEET_VALUE_CLASSES:
            continue
        if (
            kind != CELL_NUMBER
            and index < len(texts)
            and texts[index] in no_value
        ):
            continue
        if kind != CELL_NUMBER or index >= len(texts) or index >= len(codes):
            return False
        code = codes[index]
        if code not in kinds_of:
            kinds_of[code] = format_kind(code)
        if kinds_of[code] != FORMAT_TIME:
            return False
        if not dialect.sheet_clock_serial(texts[index]):
            return False
        held = held + 1
    return held > 0


# THE TWO KINDS A COLUMN'S NUMBERS MAY WEAR TOGETHER (plan P4-D382): a
# date and a date with a time. Both are read as the instant they name,
# so a column wearing both is one column of dates and moments -- read
# jointly, as `iso-mixed`, where its whole days stay days -- and the
# twin writes each cell back wearing its own kind (`format_kinds`).
_KINDS_READ_TOGETHER = (FORMAT_DATE, FORMAT_DATETIME)

# ...and the kinds whose codes name the same instant whatever the code:
# a twin wearing one of two such codes on every cell shows each cell's
# own day and time, spelled one way, and every reader returns the same
# value from it. Two codes of any OTHER kind are still refused
# (`mixed_number_formats`).
_KINDS_OF_ONE_INSTANT = (FORMAT_DATE, FORMAT_DATETIME, FORMAT_TIME)


def mixed_storage(
    sheet: Sheet,
) -> "tuple[int, str, tuple[str, ...]] | None":
    """The first column whose numbers wear two kinds of format, or nothing.

    THE ONE MIX A TWIN CANNOT CARRY (review item 6 of the files review,
    plan P4-D166): a column whose NUMBER cells wear more than one kind of
    format -- some dates and some plain -- is refused, because the dates
    and the plain numbers are one distribution in the description and a
    date written as a plain number, or the other way, is a different
    value to every reader.

    A DATE BESIDE A DATE WITH A TIME IS NOT THAT MIX (plan P4-D382). Both
    are read as the instant they name, so the column is one column of
    dates and moments, read jointly; it was refused here, with a message
    saying some cells were "shown as dates or times and others not",
    which was false of it. Measured on 1,000 cells, half `m/d/yyyy` whole
    days and half `m/d/yyyy h:mm` moments: the whole table was refused.

    NUMBERS STORED AS TEXT ARE READ, AND NOT REFUSED (plan P4-D187). The
    rule this replaced refused a column where a cell of one value class
    was spelled the way another present class is written -- thirty
    numbers of 10 beside thirty texts of `1000` -- because the
    description does not say which values were stored which way. That
    refused a file the person expects to read. Each such cell is read as
    what the file stores, a TEXT cell holding its figures; the census
    publishes both counts, the column's values stay one distribution,
    and the twin writes the text count back as text cells spread evenly
    over the column (`sheetwriting.cell_classes`). Which VALUES were the
    text ones is not published, so is not kept, and the twin's report
    says so for the column.

    A TIME FORMAT OVER NUMBERS ON BOTH SIDES OF ONE DAY IS THAT MIX TOO
    (review item 3 of landing R3). A number under one day wearing a time
    format is a time of day to every reader, and one of a day or more is
    a date with a time whose format shows only the time: openpyxl hands
    back a `time` for the first and a `datetime` for the second. Such a
    column is no clock column (`_read_as_one_column`), so it was read as
    continuous numbers, and nothing in the description says which values
    were the dates. Measured on 1,000 `h:mm` cells, 11 of a day or more
    and 989 under one, all on whole minutes: openpyxl read the source as
    989 times and 11 date-times, the twin as 980 and 20, 999 of them off
    the minute, and `validate` reported no miss. Such a column is
    refused, with `errors.MIXED_DAYS`, before a description is written;
    and so is one whose time-format numbers stand inside one day and
    below nought, which openpyxl hands back as a date with a time too
    (`_clock_and_moment`).

    CLOCKS BESIDE A VALUE OF ANOTHER KIND ARE THAT MIX TOO (the repair of
    review item 3 of landing R3). A column whose time-format numbers are
    clock times at whole seconds is read as clocks only where nothing
    else stands beside them but a word the run reads as no value
    (`Sheet.no_value`, the reading's own); anything else -- a word such
    as `UNK` that the person has not named with `--missing-value` --
    left the column numbers, and their twin was drawn as a distribution
    of numbers: measured on 969 whole-minute `h:mm` clocks beside 31
    `UNK`, openpyxl read the source as 969 times and 31 strings and the
    twin as 968 times, a date-time and 31 strings, 968 of its times off
    the minute, and `validate` reported no miss. Where such clocks are
    most of the column's present value cells it is refused, with
    `errors.MIXED_CLOCKS`, and the refusal says how to name the word as
    missing (`_clocks_beside_other_values`). A column of text with a few
    clocks typed among it is not refused and reads as it did.

    Returns the column's index, `errors.MIXED_FORMATS`,
    `errors.MIXED_DAYS` or `errors.MIXED_CLOCKS`, and the kinds its
    numbers wear, in `FORMAT_KINDS` order, so the refusal can say which
    they are. Guarantees: a fixed function of the sheet; raises nothing.
    """
    for index in range(len(sheet.classes)):
        classes = sheet.classes[index]
        worn: "dict[str, bool]" = {}
        codes = sheet.formats[index]
        for row in range(len(classes)):
            if classes[row] == dialect.SHEET_CELL_NUMBER and row < len(codes):
                worn[format_kind(codes[row])] = True
        if len(worn) == 1 and FORMAT_TIME in worn:
            if _clock_and_moment(sheet.columns[index], classes, codes):
                return (index, errors.MIXED_DAYS, (FORMAT_TIME,))
            if _clocks_beside_other_values(
                sheet.columns[index], classes, sheet.no_value
            ):
                return (index, errors.MIXED_CLOCKS, (FORMAT_TIME,))
            continue
        if len(worn) < 2:
            continue
        together = True
        for kind in worn:
            if kind not in _KINDS_READ_TOGETHER:
                together = False
        if together:
            continue
        found: "list[str]" = []
        for kind in FORMAT_KINDS:
            if kind in worn:
                found += [kind]
        return (index, errors.MIXED_FORMATS, tuple(found))
    return None


def _clock_and_moment(
    texts: "list[str]", classes: "list[str]", codes: "list[str]"
) -> bool:
    """Whether a column's time-format numbers stand both inside one day and outside it.

    `mixed_storage`'s question for a column whose every number wears a
    time format, which is the only column it asks: a number from nought
    up to one day is a time of day to a reader such as openpyxl, and
    any other -- a day or more, or below nought -- a date with a time,
    the line drawn at the millisecond, where `dialect.sheet_serial_second`
    and openpyxl both round. BELOW NOUGHT IS OUTSIDE TOO (the repair of
    review item 3 of landing R3): asked only for a day or more, 989
    clocks beside 11 numbers below nought were read as continuous
    numbers, openpyxl read the source as 989 times and 11 date-times and
    the twin as 988 and 12, 996 of them off the minute, and `validate`
    reported no miss. A cell the reader already spelled as its clock
    holds no number and is a time of day. Guarantees: a fixed function
    of the three; raises nothing. No I/O of any kind.
    """
    inside = False
    outside = False
    for row in range(min(len(texts), len(classes), len(codes))):
        if classes[row] != dialect.SHEET_CELL_NUMBER:
            continue
        try:
            value = float(texts[row])
        except ValueError:
            inside = True
            continue
        # Asked through the one statement of the line, which also keeps
        # a number past the range of a product with the day's
        # milliseconds -- `9e307` -- from raising OverflowError here.
        if dialect.sheet_inside_the_day(value):
            inside = True
        else:
            outside = True
        if inside and outside:
            return True
    return False


def _clocks_beside_other_values(
    texts: "list[str]", classes: "list[str]", no_value: "frozenset[str]"
) -> bool:
    """Whether a column's clock numbers stand beside present values of another kind.

    `mixed_storage`'s question for a column whose every number wears a
    time format and none stands both sides of one day: true where every
    number is a clock at a whole second of the day the reader left
    unspelled (`dialect.sheet_serial_second` of its stored text), some
    other value cell is present -- its spelling not in ``no_value`` --
    and the clocks are more than half of the present value cells, the
    line `stored_as_dates` draws for stored dates. A column the reader
    spelled as clocks holds no such cell (`table_of`), and one holding a
    fraction of a second is read as numbers, which its twin keeps inside
    the day (`generation`, method G2.2). Guarantees: a fixed function
    of the three; raises nothing. No I/O of any kind.
    """
    clocks = 0
    others = 0
    for row in range(min(len(texts), len(classes))):
        kind = classes[row]
        if kind not in dialect.SHEET_VALUE_CLASSES:
            continue
        if kind == CELL_NUMBER:
            if dialect.sheet_serial_second(texts[row]) < 0:
                return False
            clocks = clocks + 1
            continue
        if texts[row] in no_value:
            continue
        others = others + 1
    return others > 0 and clocks > others


def mixed_number_formats(sheet: Sheet, floor: int) -> "tuple[int, str] | None":
    """The first column wearing two number formats of ONE kind, or nothing.

    THE MIX THE KIND CENSUS CANNOT CARRY (plan P4-D283, the repair of
    review item 4 of the files review of 2026-09-18). `mixed_storage`
    above refuses a column whose numbers wear two KINDS of format,
    because the description publishes one distribution and nothing that
    says which values were the dates. One level down, a column may wear
    two CODES of the same kind -- sixty cells written `0%` beside sixty
    written `0.0` -- and there the kind census says `plain 120` and is
    perfectly true, while `format_code` publishes the commonest of the
    two codes and the twin then writes that one code on every cell.

    MEASURED at a floor of five on 120 numeric cells repeating 0.1 to
    1.0, sixty formatted `0%` and sixty `0.0`: the description published
    the single code `0%`, seed 0 wrote all 120 cells with it, openpyxl
    read `{0%: 60, 0.0: 60}` from the source and `{0%: 120}` from the
    twin, and both files validated with nothing missed. Sixty values a
    person reads as `0.5` are read as `50%` off the twin, and code that
    picks cells out by their number format gets a different population.

    WHAT THE LINE DECIDES, AND WHY IT IS THE LINE. A code worn by fewer
    cells than the line is not a second population of the column: it is
    the stray cell somebody reformatted, and the owner's sixth ruling of
    2026-09-17 says a spelling under the floor is counted into the
    column's commonest spelling -- which is exactly what `_leading_code`
    already does with it. So this speaks only where TWO codes of one
    kind are each worn by the line or more, which is the case the
    description has no room for at all. Publishing a census of codes is
    the repair that keeps such a column, and until a description can
    carry one the column is declined by name rather than twinned wrong
    (principle 5).

    THE GENERAL FORMAT IS NOT ONE OF THE TWO, and counting it turned
    away the commonest workbook there is (the repair of the skeptic's
    finding 3 on this entry). `General` is what a cell wears when
    NOBODY gave it a format, and a numeric column where somebody
    formatted part of the range and left the rest alone is an ordinary
    spreadsheet, not two populations a person chose. MEASURED at a floor
    of five on 120 numeric cells, sixty carrying no style at all beside
    sixty carrying `0.00`: this rule refused the file where `c5d09d5`
    had described it and written a twin. It is also the code
    `_leading_code` FALLS BACK to when nothing else reaches the line, so
    counting it here could refuse a column on the strength of the very
    answer the reader would otherwise have given. The mixed columns
    Codex measured are untouched -- `0%` beside `0.0`, `#,##0.00` beside
    `"$"#,##0.00`, `0%` beside `0.00%` are each still refused -- and the
    part-formatted column is read again, publishing the one code
    somebody did choose. What that column still loses is named in the
    contract: sixty cells wearing no format are written wearing the
    column's chosen one.

    TWO CODES OF A DATE, A DATE WITH A TIME OR A CLOCK ARE READ, AND NOT
    REFUSED (plan P4-D382). Such a code changes how an instant is
    SPELLED and never which instant a person reads -- `m/d/yyyy` and
    `d-mmm-yy` show the same day -- and every reader returns the same
    value from either, where `0%` beside `0.0` shows one number as two.
    Measured on 1,000 whole days, half `m/d/yyyy` and half `d-mmm-yy`:
    the whole table was refused, with a message speaking of decimal
    places and percentages. Such a column now publishes its commonest
    code, and its twin wears it on every cell of the kind: the stated
    cost is that one spelling.

    Returns the column's index and `errors.MIXED_CODES`. Guarantees: a
    fixed function of the sheet and the floor; raises nothing. No I/O.
    """
    line = dialect.sheet_line(floor)
    for index in range(len(sheet.classes)):
        if index >= len(sheet.formats):
            continue
        worn: "dict[str, int]" = {}
        for code in _value_codes(sheet.classes[index], sheet.formats[index]):
            worn[code] = (worn[code] if code in worn else 0) + 1
        standing: "dict[str, int]" = {}
        for code in sorted(worn):
            if worn[code] < line or code == GENERAL_FORMAT:
                continue
            kind = format_kind(code)
            if kind in _KINDS_OF_ONE_INSTANT:
                continue
            standing[kind] = (standing[kind] if kind in standing else 0) + 1
        for kind in sorted(standing):
            if standing[kind] >= 2:
                return (index, errors.MIXED_CODES)
    return None


def _published_sheet_names(reading: Reading) -> "list[object]":
    """Each sheet's name where it may be published, else nothing.

    A sheet name is free text somebody typed and can hold a person's
    name, so it is published only when it is one synthtwin can rebuild
    from its own vocabulary (`dialect.sheet_name_published`) and is
    withheld otherwise. The twin writes a withheld sheet under a neutral
    name and the report says which were withheld, so nothing is lost
    silently.
    """
    out: "list[object]" = []
    for entry in reading.sheets:
        out += [dialect.sheet_name_published(entry.name)]
    return out


def _published_extents(reading: Reading) -> "list[object]":
    """Each sheet's block of cells as the description publishes it."""
    out: "list[object]" = []
    for held in reading.sheet_extents:
        if held is None:
            out += [None]
            continue
        out += [{"columns": held[1], "rows": held[0]}]
    return out


def as_the_twin_writes(
    classes: "list[str]", texts: "list[str]", emptied: "tuple[str, ...]"
) -> "list[str]":
    """A column's cell classes, with each cell the twin writes empty absent.

    ``emptied`` holds the spellings of absent cells whose spelling the
    column does not reproduce (plan P4-D174): a cell holding a value that
    reads as one of them is written holding nothing, so it is counted as
    a cell holding nothing -- absent -- and every other cell keeps its
    class. Guarantees: a fixed function of the arguments; raises nothing.
    """
    wanted: "dict[str, bool]" = {}
    for spelling in emptied:
        wanted[spelling] = True
    out: "list[str]" = []
    for index in range(len(classes)):
        kind = classes[index]
        if (
            kind in dialect.SHEET_VALUE_CLASSES
            and index < len(texts)
            and texts[index] in wanted
        ):
            kind = CELL_ABSENT
        out += [kind]
    return out


def document_of(
    reading: Reading,
    sheet: Sheet,
    floor: int,
    emptied: "tuple[tuple[str, ...], ...]" = (),
) -> "dict[str, object]":
    """The workbook as the description publishes it (contract 4.3b).

    Every key is always present, so the loader can require exactly this
    key set; a fact the workbook does not carry, or one the disclosure
    rule of `dialect.sheet_census` holds back, is `null` or nought.
    ``emptied`` is, per column, the absent spellings the twin writes
    empty (`as_the_twin_writes`); left out, no cell is moved.
    """
    position = 0
    for index in range(len(reading.sheets)):
        if reading.sheets[index].name == reading.chosen:
            position = index + 1
    columns: "list[object]" = []
    # One census per COLUMN, and not per name: a table read with
    # `--first-row data` has no names of its own (plan P4-D165).
    for index in range(len(sheet.columns)):
        total = sheet.n_rows
        formulas = 0
        if index < len(sheet.formulas):
            for carried in sheet.formulas[index]:
                if carried:
                    formulas = formulas + 1
        kinds = _format_census(sheet.formats[index], total, floor)
        classes = sheet.classes[index]
        if index < len(emptied):
            classes = as_the_twin_writes(
                classes, sheet.columns[index], emptied[index]
            )
        published_classes = _census(classes, CELL_CLASSES, total, floor)
        columns += [
            {
                "cell_classes": published_classes,
                "format_kinds": kinds,
                "format_code": _leading_code(
                    classes, sheet.formats[index], kinds, floor
                ),
                # ...AND INSIDE THE PRESENT CELLS THE CENSUS BESIDE IT
                # PUBLISHES (round 2 of the review, the disclosure pass,
                # item 6). A formula cell is a PRESENT cell, and on a
                # column of holes the present cells are very much the
                # smaller population: `sheet_count` says what twenty
                # formulas beside twenty-one present cells gave away.
                "formulas": dialect.sheet_count(
                    formulas, total, floor, _present_cells(published_classes)
                ),
                "value_class": _value_class(classes, floor),
            }
        ]
    return {
        "autofilter": bool(reading.autofilter),
        "columns": columns,
        "date_system": (
            DATE_SYSTEM_1904 if reading.epoch_1904 else DATE_SYSTEM_1900
        ),
        "defined_names": reading.defined_names,
        "defined_table": bool(reading.table_names),
        # HELD TO THE SMALLEST GROUP LIKE EVERY OTHER COUNT OF RECORDS
        # (repair of landing 2b.10, plan P4-D164). This one counts ROWS OF
        # THE TABLE: "exactly one record here holds nothing" names that
        # record, and "all but one" names the record that does not, which
        # is what the twin's third clause forbids. The layout counts below
        # are exempt and say why in the comment above WORKBOOK_KEYS.
        "empty_rows_inside": dialect.sheet_count(
            sheet.empty_rows_inside, sheet.n_rows, floor
        ),
        "frozen_rows": reading.frozen_rows,
        "macro_project": reading.has_macro_project,
        "rows_above_header": sheet.rows_above,
        "sheet_count": len(reading.sheets),
        # THE BLOCK OF CELLS EVERY OTHER SHEET HOLDS (plan P4-D82), so
        # that the twin can carry a sheet of the same shape and a reader
        # meets the same workbook. Nothing of what those cells HELD is
        # published: this is how much room they take and nothing else,
        # which is furniture in the same sense as the rows above a header
        # -- and the sheet the table was read from publishes none,
        # because the table's own facts describe it.
        "sheet_extents": _published_extents(reading),
        "sheet_hidden": reading.chosen_hidden,
        "sheet_names": _published_sheet_names(reading),
        "sheet_position": position,
        "trailing_blank_columns": sheet.trailing_blank_columns,
        "trailing_blank_rows": sheet.trailing_blank_rows,
    }




# -- THE OTHER WORKBOOK KINDS: .xls, .xlsb and .ods (lane FORMATS-1) --------
#
# THE OWNER'S WORDS OF 2026-12-03: every Excel file a researcher really
# holds is read, never refused. Three kinds besides `.xlsx` and `.xlsm`
# are still met: the old `.xls` (Excel 97-2003: BIFF8 records inside a
# compound file, [MS-XLS] and [MS-CFB]), the binary `.xlsb` (BIFF12
# records inside a zip package, [MS-XLSB]) and the OpenDocument `.ods`
# (XML inside a zip package, ODF 1.2). Each holds the facts an `.xlsx`
# holds -- sheets and their states, the date system, cells of the same
# classes wearing number formats -- so each is read here, with the
# standard library alone, into the cells an `.xlsx` holding the same
# table reads as (`Book`), and `read_parts` reads the rest exactly as it
# reads an `.xlsx`. No library enters: a workbook library would put a new
# runtime dependency inside the offline guarantee (plan P4-D77), and
# these layouts are published.
#
# WHAT IS READ, AND WHAT IS NOT. Every value a cell stores: numbers, text,
# booleans, errors, a formula's CACHED value (never its formula, which is
# never evaluated), styled blanks; each cell's number format by its code;
# each sheet's name and state; the date system; a frozen pane. Not read,
# and so absent from the description as from an `.xlsx` without them:
# the filters of an `.xls`, defined tables, comments and drawings. The
# twin of such a workbook is an `.xlsx` (no writer of the other layouts
# is admitted), and the run says so.
#
# WHAT IS REFUSED, IN WORDS: a workbook protected by a password (its
# cells are encrypted), an Excel 5.0/95 workbook (BIFF5, whose text has
# no Unicode), and a compound file holding no workbook. Every offset and
# count read from the bytes is checked against the bytes' length before
# it is followed, and every chain against a loop, so a damaged or hostile
# file is refused rather than read past its end.

BOOK_KIND_XLSX = "xlsx"
BOOK_KIND_XLS = "xls"
BOOK_KIND_XLSB = "xlsb"
BOOK_KIND_ODS = "ods"
BOOK_KIND_XML = "xml"
BOOK_KIND_HTML = "html"

# What each binary kind's error codes write, by code ([MS-XLS] 2.5.97.2).
_BINARY_ERRORS = {
    0x00: "#NULL!", 0x07: "#DIV/0!", 0x0F: "#VALUE!", 0x17: "#REF!",
    0x1D: "#NAME?", 0x24: "#NUM!", 0x2A: "#N/A", 0x2B: "#GETTING_DATA",
}

_CFB_MARK = bytes([0xD0, 0xCF, 0x11, 0xE0, 0xA1, 0xB1, 0x1A, 0xE1])
_CFB_FREE = 0xFFFFFFFF
_CFB_END = 0xFFFFFFFE
_SHEET_STATES = ("visible", "hidden", "veryHidden", "veryHidden")

class _Broken(ValueError):
    """A layout this reader cannot follow: an offset past the end, a chain that loops."""


class _TooMany(ValueError):
    """Cells, rows or columns past a cap, met while an OpenDocument sheet is walked."""


class _TooLong(ValueError):
    """One cell's text past the cap a spreadsheet cell holds, met while a page or an XML workbook is walked."""


def _little(data: bytes, at: int, width: int) -> int:
    """The unsigned whole number ``width`` bytes at ``at`` hold, least significant first; _Broken past the end."""
    if not isinstance(data, bytes):
        raise TypeError("internal check: a workbook's bytes were not bytes")
    if at < 0 or at + width > len(data):
        raise _Broken("past the end")
    return native.from_little(data[at : at + width])


def _double_at(data: bytes, at: int) -> float:
    """The IEEE double eight bytes at ``at`` hold."""
    return native.double_of_bits(_little(data, at, 8))


def _error_word(code: int) -> str:
    """The error a binary code names, `#N/A` for a code no spreadsheet writes."""
    return _BINARY_ERRORS[code] if code in _BINARY_ERRORS else "#N/A"


def _exponent_written(power: str) -> str:
    """A shortest text's exponent (`-05`, `+20`) as a spreadsheet writes one (`-5`, `+20`)."""
    if not isinstance(power, str):
        raise TypeError("internal check: an exponent was not text")
    sign = "-" if power.startswith("-") else "+"
    figures = power.lstrip("+-").lstrip("0")
    return sign + (figures if figures else "0")


def _number_spelling(value: float) -> str:
    """A stored double as an `.xlsx` cell's number text reads after `stored_number_spelling`.

    The shortest text that reads back to the double (`native.double_text`),
    whole values in figures alone, an exponent written as a spreadsheet
    writes one (`1E-5`, `1.5E+20`); zero is `0`, as a spreadsheet stores it.
    """
    if value == 0:
        return "0"
    text = native.double_text(value)
    cut = text.find("e")
    if cut < 0:
        return text
    return text[:cut] + "E" + _exponent_written(text[cut + 1 :])


def _rk_value(rk: int) -> float:
    """An RK number's value ([MS-XLS] 2.5.217): a 30-bit whole number or a double's high 30 bits, maybe divided by 100."""
    if rk & 0x02:
        whole = rk >> 2
        if whole & (1 << 29):
            whole = whole - (1 << 30)
        value = float(whole)
    else:
        value = native.double_of_bits((rk & 0xFFFFFFFC) << 32)
    if rk & 0x01:
        value = value / 100
    return value


def _format_code(formats: "dict[int, str]", number: int) -> str:
    """A number format's code by its id: the workbook's own, else Excel's built-in one, else General."""
    if number in formats:
        return formats[number]
    if number in BUILT_IN_FORMATS:
        return BUILT_IN_FORMATS[number]
    return GENERAL_FORMAT


def _style_code(styles: "list[int]", formats: "dict[int, str]", style: int) -> str:
    """The format code a cell style wears, General for a style the workbook does not hold."""
    if 0 <= style < len(styles):
        return _format_code(formats, styles[style])
    return GENERAL_FORMAT


def _binary_cell(row: int, column: int, kind: str, text: str, code: str, formula: bool, cached: bool) -> Cell:
    """One cell of another kind, classed as the same cell of an `.xlsx` is (the walk in `sheet_cells`)."""
    if kind == CELL_TEXT and not text and cached:
        kind = CELL_EMPTY
    if kind == CELL_NUMBER:
        text = stored_number_spelling(text)
    return Cell(row=row, column=column, kind=kind, text=text, number_format=code, formula=formula, cached=cached)


def _page_of(
    cells: "list[Cell]", shown: str, most: int, frozen: int = 0, filtered: str = ""
) -> "tuple[tuple[Cell, ...], int, int, int, str, bool]":
    """A sheet's cells in row-major order, with its last row and column, as `sheet_cells` hands them over."""
    cap = most if most > MAXIMUM_CELLS else MAXIMUM_CELLS
    if len(cells) > cap:
        raise errors.ProfileError(errors.workbook_holds_too_many_cells(shown, cap))
    ordered = True
    for place in range(1, len(cells)):
        before = cells[place - 1]
        here = cells[place]
        if (here.row, here.column) <= (before.row, before.column):
            ordered = False
            break
    held = cells
    if not ordered:
        places = sorted([(cells[place].row, cells[place].column, place) for place in range(len(cells))])
        held = [cells[found[2]] for found in places]
    last_row = 0
    last_column = 0
    for cell in held:
        if cell.row > MAXIMUM_ROWS:
            raise errors.ProfileError(errors.workbook_too_many_rows(shown, MAXIMUM_ROWS))
        if cell.column > MAXIMUM_COLUMNS:
            raise errors.ProfileError(errors.workbook_too_many_columns(shown, MAXIMUM_COLUMNS))
        if cell.row > last_row:
            last_row = cell.row
        if cell.column > last_column:
            last_column = cell.column
    return (tuple(held), last_row, last_column, frozen, filtered, False)


# -- the compound file ([MS-CFB]) and BIFF8 ([MS-XLS]) --


@dataclasses.dataclass
class _Compound:
    """A compound file's bytes and its sector tables, as `_cfb_streams` reads them."""

    data: bytes
    size: int
    sectors: int
    fat: "list[int]"


def _cfb_sector(held: _Compound, number: int) -> bytes:
    """One regular sector's bytes; _Broken past the file's end.

    A last sector the file holds only part of is read whole, its missing
    bytes noughts, so a sector-table list read from it ends where it ends
    rather than failing past its end (release 40c's outside review, item
    18: a one-byte list sector raised an IndexError, no words).
    """
    begin = (number + 1) * held.size
    if number < 0 or begin >= len(held.data):
        raise _Broken("a sector past the end")
    page = held.data[begin : begin + held.size]
    return page if len(page) == held.size else page + bytes(held.size - len(page))


def _cfb_chain(table: "list[int]", start: int, limit: int) -> "list[int]":
    """The sectors of one chain from ``start``; _Broken where it loops or leaves the table."""
    found: "list[int]" = []
    at = start
    while at != _CFB_END:
        if at < 0 or at >= len(table) or len(found) > limit:
            raise _Broken("a chain leaves its table")
        found += [at]
        at = table[at]
    return found


def _cfb_words(page: bytes) -> "list[int]":
    """A sector's 32-bit entries."""
    words: "list[int]" = []
    for place in range(len(page) // 4):
        words += [_little(page, 4 * place, 4)]
    return words


def _cfb_regular(held: _Compound, start: int, length: int) -> bytes:
    """A stream kept in regular sectors."""
    gathered = bytearray()
    for number in _cfb_chain(held.fat, start, held.sectors):
        gathered += _cfb_sector(held, number)
    if len(gathered) < length:
        raise _Broken("a stream shorter than its size")
    return bytes(gathered[:length])


def _cfb_small(mini_fat: "list[int]", mini: bytes, start: int, length: int) -> bytes:
    """A stream kept in the mini stream's 64-byte sectors."""
    gathered = bytearray()
    for number in _cfb_chain(mini_fat, start, len(mini) // 64 + 1):
        gathered += mini[number * 64 : number * 64 + 64]
    if len(gathered) < length:
        raise _Broken("a stream shorter than its size")
    return bytes(gathered[:length])


def _cfb_streams(data: bytes) -> "dict[str, bytes]":
    """Every stream at the top of a compound file, by name (the root storage's own streams alone)."""
    if not isinstance(data, bytes):
        raise TypeError("internal check: a workbook's bytes were not bytes")
    if data[:8] != _CFB_MARK or len(data) < 512:
        raise _Broken("no compound file")
    shift = _little(data, 30, 2)
    if shift not in (9, 12) or _little(data, 32, 2) != 6:
        raise _Broken("an unknown sector size")
    size = 1 << shift
    held = _Compound(data, size, (len(data) + size - 1) // size, [])
    listed: "list[int]" = []
    for place in range(109):
        listed += [_little(data, 76 + 4 * place, 4)]
    following = _little(data, 68, 4)
    hops = 0
    while following not in (_CFB_END, _CFB_FREE):
        hops += 1
        if hops > held.sectors:
            raise _Broken("the sector table's list loops")
        words = _cfb_words(_cfb_sector(held, following))
        listed += words[: len(words) - 1]
        following = words[len(words) - 1]
    count = _little(data, 44, 4)
    if count > len(listed):
        raise _Broken("more sector-table sectors than listed")
    # A SECTOR-TABLE SECTOR LISTED TWICE is no file a writer makes, and a
    # small file listing one sector many times read it as many tables
    # (release 40c's outside review, item 14): refused before any is read.
    if len(set(listed[:count])) != count:
        raise _Broken("a sector-table sector listed twice")
    fat: "list[int]" = []
    for number in listed[:count]:
        fat += _cfb_words(_cfb_sector(held, number))
    held.fat = fat
    gathered = bytearray()
    for number in _cfb_chain(fat, _little(data, 48, 4), held.sectors):
        gathered += _cfb_sector(held, number)
    directory = bytes(gathered)
    entries: "list[tuple[str, int, int, int, int, int, int]]" = []
    for at in range(0, len(directory) - 127, 128):
        length = _little(directory, at + 64, 2)
        name = str(directory[at : at + length - 2], "utf-16-le", "replace") if 2 <= length <= 64 else ""
        entries += [(
            name, directory[at + 66], _little(directory, at + 68, 4), _little(directory, at + 72, 4),
            _little(directory, at + 76, 4), _little(directory, at + 116, 4), _little(directory, at + 120, 4),
        )]
    if not entries or entries[0][1] != 5:
        raise _Broken("no root storage")
    mini_fat: "list[int]" = []
    mini_start = _little(data, 60, 4)
    if mini_start not in (_CFB_END, _CFB_FREE):
        for number in _cfb_chain(fat, mini_start, held.sectors):
            mini_fat += _cfb_words(_cfb_sector(held, number))
    root = entries[0]
    mini = b""
    if root[5] not in (_CFB_END, _CFB_FREE) and root[6]:
        mini = _cfb_regular(held, root[5], root[6])
    cutoff = _little(data, 56, 4)
    found: "dict[str, bytes]" = {}
    # The root's own entries: its child and every sibling reached from it
    # (the left and right siblings of [MS-CFB] 2.6.4), each visited once.
    waiting = [root[4]]
    visited: "dict[int, bool]" = {}
    walked = 0
    while walked < len(waiting):
        number = waiting[walked]
        walked += 1
        if number in (_CFB_FREE, _CFB_END) or number in visited or number >= len(entries):
            continue
        visited[number] = True
        name, kind, left, right, _child, start, length = entries[number]
        waiting += [left, right]
        if kind != 2:
            found[name] = b""
        elif length < cutoff:
            found[name] = _cfb_small(mini_fat, mini, start, length)
        else:
            found[name] = _cfb_regular(held, start, length)
    return found


def compound_book(data: bytes, shown: str, most: int = 0) -> Book:
    """An Excel 97-2003 workbook (`.xls`) read whole from its file's bytes (lane FORMATS-1).

    Guarantees: a fixed function of the bytes; opens nothing. Raises
    ProfileError, in words, for a workbook protected by a password (an
    encrypted `.xlsx` is such a compound file too), an Excel 5.0/95
    workbook, a compound file holding no workbook (a Word document), and
    a file damaged past reading.
    """
    try:
        streams = _cfb_streams(data)
    except _Broken as error:
        raise errors.ProfileError(errors.workbook_unreadable(shown)) from error
    if "EncryptionInfo" in streams or "EncryptedPackage" in streams:
        raise errors.ProfileError(errors.workbook_is_protected(shown))
    stream = b""
    for name in sorted(streams):
        if _folded_name(name) == "workbook":
            stream = streams[name]
    if not stream:
        for name in sorted(streams):
            if _folded_name(name) == "book":
                raise errors.ProfileError(errors.workbook_is_too_old(shown))
        raise errors.ProfileError(errors.workbook_is_not_a_workbook(shown))
    try:
        return _biff8_book(stream, shown, most)
    except _Broken as error:
        raise errors.ProfileError(errors.workbook_unreadable(shown)) from error


def _folded_name(name: str) -> str:
    """A stream's name, its case folded (the workbook stream is `Workbook` in any case)."""
    if not isinstance(name, str):
        raise TypeError("internal check: a stream's name was not text")
    return name.casefold()


@dataclasses.dataclass(frozen=True)
class _Record:
    """One BIFF8 record: its kind, and its data with each CONTINUE record's apart after it."""

    kind: int
    pieces: "tuple[bytes, ...]"


def _biff_records(stream: bytes, at: int) -> "list[_Record]":
    """The records of one substream from ``at`` to its EOF, each CONTINUE kept beside the record it continues."""
    kinds: "list[int]" = []
    pieces: "list[list[bytes]]" = []
    while at + 4 <= len(stream):
        kind = _little(stream, at, 2)
        length = _little(stream, at + 2, 2)
        if at + 4 + length > len(stream):
            raise _Broken("a record past the end")
        data = stream[at + 4 : at + 4 + length]
        last = len(kinds) - 1
        if kind == 0x003C and kinds and kinds[last] in (0x00FC, 0x0207, 0x0204, 0x041E):
            # A continuation is kept apart: a text crossing into one
            # reads its flags byte again there (`_cursor_characters`).
            # Each is added to its record's list, so a run of them costs
            # its length and not its square (release 40c's outside review,
            # item 16: the pieces were a tuple built again at each one).
            pieces[last] += [data]
        else:
            kinds += [kind]
            pieces += [[data]]
        at = at + 4 + length
        if kind == 0x000A:
            break
    return [_Record(kinds[place], tuple(pieces[place])) for place in range(len(kinds))]


@dataclasses.dataclass
class _Cursor:
    """A place in a record's pieces, stepping into the next piece where one ends ([MS-XLS] 2.5.293)."""

    pieces: "tuple[bytes, ...]"
    piece: int = 0
    at: int = 0


def _cursor_take(cursor: _Cursor, width: int) -> bytes:
    """The next ``width`` bytes, across pieces."""
    held = bytearray()
    while len(held) < width:
        if cursor.piece >= len(cursor.pieces):
            raise _Broken("a record shorter than its content")
        piece = cursor.pieces[cursor.piece]
        if cursor.at >= len(piece):
            cursor.piece += 1
            cursor.at = 0
            continue
        room = min(width - len(held), len(piece) - cursor.at)
        held += piece[cursor.at : cursor.at + room]
        cursor.at += room
    return bytes(held)


def _cursor_number(cursor: _Cursor, width: int) -> int:
    return native.from_little(_cursor_take(cursor, width))


def _cursor_characters(cursor: _Cursor, count: int, wide: bool) -> str:
    """``count`` characters, each piece a text crosses into beginning with its own flags byte."""
    text = ""
    left = count
    while left:
        if cursor.piece >= len(cursor.pieces):
            raise _Broken("a text past its record")
        piece = cursor.pieces[cursor.piece]
        if cursor.at >= len(piece):
            cursor.piece += 1
            cursor.at = 0
            if cursor.piece >= len(cursor.pieces):
                raise _Broken("a text past its record")
            wide = bool(_cursor_take(cursor, 1)[0] & 0x01)
            continue
        each = 2 if wide else 1
        room = min(left, (len(piece) - cursor.at) // each)
        if room <= 0:
            raise _Broken("a character split across records")
        held = piece[cursor.at : cursor.at + room * each]
        text = text + str(held, "utf-16-le" if wide else "latin-1", "replace")
        cursor.at += room * each
        left -= room
    return text


def _cursor_string(cursor: _Cursor, count_width: int) -> str:
    """An XLUnicodeRichExtendedString: its count, flags, runs and extension stepped past."""
    count = _cursor_number(cursor, count_width)
    flags = _cursor_take(cursor, 1)[0]
    runs = _cursor_number(cursor, 2) if flags & 0x08 else 0
    extended = _cursor_number(cursor, 4) if flags & 0x04 else 0
    text = _cursor_characters(cursor, count, bool(flags & 0x01))
    _cursor_take(cursor, 4 * runs)
    _cursor_take(cursor, extended)
    return text


def _biff8_book(stream: bytes, shown: str, most: int) -> Book:
    globals_ = _biff_records(stream, 0)
    if not globals_ or globals_[0].kind != 0x0809 or len(globals_[0].pieces[0]) < 4:
        raise _Broken("no workbook's first record")
    if _little(globals_[0].pieces[0], 0, 2) != 0x0600:
        raise errors.ProfileError(errors.workbook_is_too_old(shown))
    formats: "dict[int, str]" = {}
    styles: "list[int]" = []
    sheets: "list[tuple[str, int, int, int]]" = []
    strings: "list[str]" = []
    epoch = False
    names = 0
    for record in globals_:
        kind = record.kind
        data = record.pieces[0]
        if kind == 0x002F:
            raise errors.ProfileError(errors.workbook_is_protected(shown))
        if kind == 0x0022:
            epoch = _little(data, 0, 2) == 1
        elif kind == 0x041E:
            cursor = _Cursor(record.pieces)
            number = _cursor_number(cursor, 2)
            formats[number] = _cursor_string(cursor, 2)
        elif kind == 0x00E0:
            styles += [_little(data, 2, 2)]
        elif kind == 0x0085:
            cursor = _Cursor(record.pieces)
            place = _cursor_number(cursor, 4)
            state = _cursor_number(cursor, 1) & 0x03
            sort = _cursor_number(cursor, 1)
            sheets += [(_cursor_string(cursor, 1), place, state, sort)]
        elif kind == 0x00FC:
            cursor = _Cursor(record.pieces)
            _cursor_number(cursor, 4)
            unique = _cursor_number(cursor, 4)
            for _ in range(unique):
                strings += [_cursor_string(cursor, 2)]
        elif kind == 0x0018:
            names += 1
    entries: "list[SheetEntry]" = []
    pages: "dict[str, tuple[tuple[Cell, ...], int, int, int, str, bool]]" = {}
    for index in range(len(sheets)):
        name, place, state, sort = sheets[index]
        part = f"sheet{index + 1}"
        entries += [SheetEntry(name=name, state=_SHEET_STATES[state], part=part)]
        if sort != 0:
            # A chart, a macro sheet or a module holds no table: an empty sheet.
            pages[part] = ((), 0, 0, 0, "", False)
            continue
        pages[part] = _biff8_sheet(stream, place, strings, styles, formats, shown, most)
    return Book(BOOK_KIND_XLS, tuple(entries), epoch, names, False, pages)


def _biff8_cell(
    record: _Record, strings: "list[str]", styles: "list[int]", formats: "dict[int, str]"
) -> "tuple[Cell | None, tuple[int, int, str] | None]":
    """One cell record's cell, or where a formula's cached text follows in a STRING record, where it stands."""
    data = record.pieces[0]
    kind = record.kind
    row = _little(data, 0, 2) + 1
    column = _little(data, 2, 2) + 1
    wear = _style_code(styles, formats, _little(data, 4, 2))
    if kind == 0x0203:
        return (_binary_cell(row, column, CELL_NUMBER, _number_spelling(_double_at(data, 6)), wear, False, True), None)
    if kind == 0x027E:
        return (_binary_cell(row, column, CELL_NUMBER, _number_spelling(_rk_value(_little(data, 6, 4))), wear, False, True), None)
    if kind == 0x00FD:
        index = _little(data, 6, 4)
        text = strings[index] if 0 <= index < len(strings) else ""
        return (_binary_cell(row, column, CELL_TEXT, text, wear, False, True), None)
    if kind == 0x0204:
        cursor = _Cursor(record.pieces)
        _cursor_take(cursor, 6)
        return (_binary_cell(row, column, CELL_TEXT, _cursor_string(cursor, 2), wear, False, True), None)
    if kind == 0x0205:
        value = _little(data, 6, 1)
        if _little(data, 7, 1):
            return (_binary_cell(row, column, CELL_ERROR, _error_word(value), wear, False, True), None)
        word = BOOLEAN_TRUE if value else BOOLEAN_FALSE
        return (_binary_cell(row, column, CELL_BOOLEAN, word, wear, False, True), None)
    if kind == 0x0201:
        return (_binary_cell(row, column, CELL_BLANK, "", wear, False, False), None)
    if _little(data, 12, 2) != 0xFFFF:
        return (_binary_cell(row, column, CELL_NUMBER, _number_spelling(_double_at(data, 6)), wear, True, True), None)
    sort = _little(data, 6, 1)
    if sort == 0x00:
        return (None, (row, column, wear))
    if sort == 0x01:
        word = BOOLEAN_TRUE if _little(data, 8, 1) else BOOLEAN_FALSE
        return (_binary_cell(row, column, CELL_BOOLEAN, word, wear, True, True), None)
    if sort == 0x02:
        return (_binary_cell(row, column, CELL_ERROR, _error_word(_little(data, 8, 1)), wear, True, True), None)
    return (_binary_cell(row, column, CELL_TEXT, "", wear, True, True), None)


def _biff8_sheet(
    stream: bytes, place: int, strings: "list[str]", styles: "list[int]", formats: "dict[int, str]", shown: str,
    most: int,
) -> "tuple[tuple[Cell, ...], int, int, int, str, bool]":
    """One worksheet's cells from its substream at ``place``.

    THE CAP AS THE CELLS ARE GATHERED (release 40c's outside review, item
    15): a sheet past the cap is refused at the record that passes it, not
    once every cell is held.
    """
    cap = most if most > MAXIMUM_CELLS else MAXIMUM_CELLS
    cells: "list[Cell]" = []
    frozen_flag = False
    frozen = 0
    pending: "tuple[int, int, str] | None" = None
    for record in _biff_records(stream, place):
        if len(cells) > cap:
            raise errors.ProfileError(errors.workbook_holds_too_many_cells(shown, cap))
        kind = record.kind
        data = record.pieces[0]
        if pending is not None and kind == 0x0207:
            text = _cursor_string(_Cursor(record.pieces), 2)
            cells += [_binary_cell(pending[0], pending[1], CELL_TEXT, text, pending[2], True, True)]
            pending = None
            continue
        if pending is not None and kind in (0x04BC, 0x0221, 0x0236):
            # A shared, array or table formula's own record stands between
            # a formula and the text it cached.
            continue
        pending = None
        if kind in (0x0203, 0x027E, 0x00FD, 0x0204, 0x0205, 0x0006, 0x0201):
            cell, pending = _biff8_cell(record, strings, styles, formats)
            if cell is not None:
                cells += [cell]
            continue
        if kind in (0x00BD, 0x00BE):
            row = _little(data, 0, 2) + 1
            first = _little(data, 2, 2)
            width = 6 if kind == 0x00BD else 2
            for step in range((len(data) - 6) // width):
                at = 4 + step * width
                wear = _style_code(styles, formats, _little(data, at, 2))
                if kind == 0x00BD:
                    text = _number_spelling(_rk_value(_little(data, at + 2, 4)))
                    cells += [_binary_cell(row, first + step + 1, CELL_NUMBER, text, wear, False, True)]
                else:
                    cells += [_binary_cell(row, first + step + 1, CELL_BLANK, "", wear, False, False)]
            continue
        if kind == 0x023E:
            frozen_flag = bool(_little(data, 0, 2) & 0x0008)
        elif kind == 0x0041:
            frozen = _little(data, 2, 2)
    return _page_of(cells, shown, most, frozen if frozen_flag and frozen < MAXIMUM_ROWS else 0)


# -- the binary workbook ([MS-XLSB]) --


def _brt_records(data: bytes) -> "list[tuple[int, bytes]]":
    """A BIFF12 part's records: (kind, data); each kind and size a run of 7-bit groups."""
    if not isinstance(data, bytes):
        raise TypeError("internal check: a workbook's bytes were not bytes")
    found: "list[tuple[int, bytes]]" = []
    at = 0
    while at < len(data):
        kind = 0
        for step in range(2):
            if at >= len(data):
                raise _Broken("a record's kind past the end")
            byte = data[at]
            at += 1
            kind |= (byte & 0x7F) << (7 * step)
            if not byte & 0x80:
                break
        size = 0
        for step in range(4):
            if at >= len(data):
                raise _Broken("a record's size past the end")
            byte = data[at]
            at += 1
            size |= (byte & 0x7F) << (7 * step)
            if not byte & 0x80:
                break
        if at + size > len(data):
            raise _Broken("a record past the end")
        found += [(kind, data[at : at + size])]
        at += size
    return found


def _wide_text(data: bytes, at: int) -> "tuple[str, int]":
    """An XLWideString at ``at``: its text and the offset after it."""
    count = _little(data, at, 4)
    if count == 0xFFFFFFFF:
        return ("", at + 4)
    end = at + 4 + 2 * count
    if end > len(data):
        raise _Broken("a text past its record")
    return (str(data[at + 4 : end], "utf-16-le", "replace"), end)


def _member_ends(member: str, ending: str) -> bool:
    """Whether a member's name ends with ``ending`` (one of the two written below)."""
    if not isinstance(member, str):
        raise TypeError("internal check: a member's name was not text")
    if ending == "sharedStrings.bin":
        return member.endswith("sharedStrings.bin")
    return member.endswith("styles.bin")


def binary_book(parts: "dict[str, bytes]", shown: str, most: int = 0) -> Book:
    """An Excel binary workbook (`.xlsb`) read whole from its package's members (lane FORMATS-1).

    Guarantees: a fixed function of the members; opens nothing. Raises
    ProfileError, in words, for a package damaged past reading.
    """
    try:
        return _binary_book(parts, shown, most)
    except _Broken as error:
        raise errors.ProfileError(errors.workbook_unreadable(shown)) from error


def _binary_book(parts: "dict[str, bytes]", shown: str, most: int) -> Book:
    targets: "dict[str, str]" = {}
    relations = _part_named(parts, "xl/_rels/workbook.bin.rels")
    if relations:
        for _name, marks, _piece in elements(relations, shown, ("Relationship",)):
            targets[_marked(marks, "Id", "")] = _marked(marks, "Target", "")
    shared = "xl/sharedStrings.bin"
    styled = "xl/styles.bin"
    for key in sorted(targets):
        member = _inside_xl(targets[key])
        if _member_ends(member, "sharedStrings.bin"):
            shared = member
        if _member_ends(member, "styles.bin"):
            styled = member
    strings: "list[str]" = []
    for kind, data in _brt_records(_part_named(parts, shared)):
        if kind == 0x0013:
            strings += [_wide_text(data, 1)[0]]
    formats: "dict[int, str]" = {}
    styles: "list[int]" = []
    inside = False
    for kind, data in _brt_records(_part_named(parts, styled)):
        if kind == 0x002C:
            formats[_little(data, 0, 2)] = _wide_text(data, 2)[0]
        elif kind == 0x0269:
            inside = True
        elif kind == 0x026A:
            inside = False
        elif kind == 0x002F and inside:
            styles += [_little(data, 2, 2)]
    epoch = False
    entries: "list[SheetEntry]" = []
    names = 0
    for kind, data in _brt_records(_part_named(parts, "xl/workbook.bin")):
        if kind == 0x0099:
            epoch = bool(_little(data, 0, 4) & 0x01)
        elif kind == 0x009C:
            state = _little(data, 0, 4)
            relation, after = _wide_text(data, 8)
            name = _wide_text(data, after)[0]
            part = _inside_xl(targets[relation]) if relation in targets else ""
            entries += [SheetEntry(name=name, state=_SHEET_STATES[state if state < 3 else 3], part=part)]
        elif kind == 0x0027:
            names += 1
    pages: "dict[str, tuple[tuple[Cell, ...], int, int, int, str, bool]]" = {}
    for entry in entries:
        if entry.part and entry.part not in pages:
            pages[entry.part] = _binary_sheet(_part_named(parts, entry.part), strings, styles, formats, shown, most)
    return Book(BOOK_KIND_XLSB, tuple(entries), epoch, names, "xl/vbaProject.bin" in parts, pages)


def _binary_sheet(
    data: bytes, strings: "list[str]", styles: "list[int]", formats: "dict[int, str]", shown: str, most: int
) -> "tuple[tuple[Cell, ...], int, int, int, str, bool]":
    """One worksheet's cells from its BIFF12 part.

    THE SHORT CELL RECORDS (release 40c's outside review, item 8): Excel
    also writes a cell as a record of kinds 12 to 18 -- blank, RK, error,
    bool, real, text and shared text -- that carries no column; the cell
    stands one column after the row's previous one. Each is read as its
    long form is, where they were passed over and a score written so read
    as missing. THE CAP AS THE CELLS ARE GATHERED (item 15): a sheet past
    the cap is refused at the cell that passes it, not once all are held.
    A FROZEN PANE (item 9) is either of the pane's two frozen flags.
    """
    cap = most if most > MAXIMUM_CELLS else MAXIMUM_CELLS
    cells: "list[Cell]" = []
    row = 0
    last_column = -1
    frozen = 0
    filtered = ""
    for kind, record in _brt_records(data):
        if kind == 0x0000:
            row = _little(record, 0, 4) + 1
            last_column = -1
            continue
        if 0x0001 <= kind <= 0x000B:
            last_column = _little(record, 0, 4)
            cells += [_binary_record_cell(kind, record, row, strings, styles, formats)]
            if len(cells) > cap:
                raise errors.ProfileError(errors.workbook_holds_too_many_cells(shown, cap))
            continue
        if kind in _SHORT_CELLS:
            last_column += 1
            whole = bytes([last_column & 0xFF, (last_column >> 8) & 0xFF, (last_column >> 16) & 0xFF, (last_column >> 24) & 0xFF]) + record
            cells += [_binary_record_cell(_SHORT_CELLS[kind], whole, row, strings, styles, formats)]
            if len(cells) > cap:
                raise errors.ProfileError(errors.workbook_holds_too_many_cells(shown, cap))
            continue
        if kind == 0x0097 and len(record) >= 29 and record[28] & 0x03:
            split = _double_at(record, 8)
            frozen = int(split) if 0 <= split < MAXIMUM_ROWS else 0
        elif kind == 0x00A1 and len(record) >= 16:
            filtered = (
                f"{_column_letters(_little(record, 8, 4) + 1)}{_little(record, 0, 4) + 1}:"
                f"{_column_letters(_little(record, 12, 4) + 1)}{_little(record, 4, 4) + 1}"
            )
    return _page_of(cells, shown, most, frozen, filtered)


# The short cell records ([MS-XLSB] kinds 12 to 18, written by Excel beside
# the long ones), each by the long kind whose content follows its column:
# blank, RK, error, bool, real, text, shared text.
_SHORT_CELLS = {0x000C: 0x0001, 0x000D: 0x0002, 0x000E: 0x0003, 0x000F: 0x0004, 0x0010: 0x0005, 0x0011: 0x0006, 0x0012: 0x0007}


def _binary_record_cell(
    kind: int, record: bytes, row: int, strings: "list[str]", styles: "list[int]", formats: "dict[int, str]"
) -> Cell:
    """One BIFF12 cell record's cell ([MS-XLSB] 2.4.304 onward: blank, RK, error, bool, real, text, shared text, and the four formulas)."""
    column = _little(record, 0, 4) + 1
    wear = _style_code(styles, formats, _little(record, 4, 3))
    formula = kind >= 0x0008
    if kind == 0x0001:
        return _binary_cell(row, column, CELL_BLANK, "", wear, False, False)
    if kind == 0x0002:
        return _binary_cell(row, column, CELL_NUMBER, _number_spelling(_rk_value(_little(record, 8, 4))), wear, False, True)
    if kind in (0x0003, 0x000B):
        return _binary_cell(row, column, CELL_ERROR, _error_word(_little(record, 8, 1)), wear, formula, True)
    if kind in (0x0004, 0x000A):
        word = BOOLEAN_TRUE if _little(record, 8, 1) else BOOLEAN_FALSE
        return _binary_cell(row, column, CELL_BOOLEAN, word, wear, formula, True)
    if kind in (0x0005, 0x0009):
        return _binary_cell(row, column, CELL_NUMBER, _number_spelling(_double_at(record, 8)), wear, formula, True)
    if kind in (0x0006, 0x0008):
        return _binary_cell(row, column, CELL_TEXT, _wide_text(record, 8)[0], wear, formula, True)
    index = _little(record, 8, 4)
    text = strings[index] if 0 <= index < len(strings) else ""
    return _binary_cell(row, column, CELL_TEXT, text, wear, False, True)


def _column_letters(number: int) -> str:
    """A column's letters from its number (1 is A)."""
    letters = ""
    while number > 0:
        number, left = divmod(number - 1, 26)
        letters = chr(65 + left) + letters
    return letters


# -- the OpenDocument spreadsheet (ODF 1.2) --

# ODF's namespace for each prefix this reader names (the prefix a file
# uses is its own choice, so elements are matched by namespace).
_ODF_OFFICE = "urn:oasis:names:tc:opendocument:xmlns:office:1.0"
_ODF_TABLE = "urn:oasis:names:tc:opendocument:xmlns:table:1.0"
_ODF_TEXT = "urn:oasis:names:tc:opendocument:xmlns:text:1.0"
_ODF_STYLE = "urn:oasis:names:tc:opendocument:xmlns:style:1.0"
_ODF_NUMBER = "urn:oasis:names:tc:opendocument:xmlns:datastyle:1.0"
_ODF_MIMETYPE = b"application/vnd.oasis.opendocument.spreadsheet"
# The data styles' element names, and the date of the 1900 system's day 0
# from 1970-01-01 (Excel's serial number of a day is its days since
# 1899-12-30, one more before 1900-03-01 for the day 1900-02-29 it counts).
_ODF_STYLES = (
    "number-style", "currency-style", "percentage-style", "date-style",
    "time-style", "boolean-style", "text-style",
)
_SERIAL_DAYS = 25569


def is_opendocument(parts: "dict[str, bytes]") -> bool:
    """Whether a package's members are an OpenDocument spreadsheet's (its `mimetype` member says so)."""
    return _part_named(parts, "mimetype") in (_ODF_MIMETYPE, _ODF_MIMETYPE + b"\n", _ODF_MIMETYPE + b"\r\n")


def is_binary_workbook(parts: "dict[str, bytes]") -> bool:
    """Whether a package's members are an Excel binary workbook's (it holds `xl/workbook.bin`, no `xl/workbook.xml`)."""
    return "xl/workbook.bin" in parts and "xl/workbook.xml" not in parts


@dataclasses.dataclass
class _OdfWalk:
    """What the walk over an OpenDocument spreadsheet accumulates."""

    styles: "dict[str, str]" = dataclasses.field(default_factory=dict)
    data_styles: "dict[str, str]" = dataclasses.field(default_factory=dict)
    hidden_styles: "dict[str, bool]" = dataclasses.field(default_factory=dict)
    style_name: str = ""
    building: str = ""
    code: str = ""
    in_style_text: bool = False
    elapsed: bool = False
    sheets: "list[SheetEntry]" = dataclasses.field(default_factory=list)
    pages: "dict[str, tuple[tuple[Cell, ...], int, int, int, str, bool]]" = dataclasses.field(default_factory=dict)
    cells: "list[Cell]" = dataclasses.field(default_factory=list)
    row: int = 0
    column: int = 0
    row_repeat: int = 1
    row_cells: "list[tuple[int, str, str, str, bool]]" = dataclasses.field(default_factory=list)
    in_cell: bool = False
    cell_repeat: int = 1
    cell_kind: str = ""
    cell_value: str = ""
    cell_code: str = GENERAL_FORMAT
    cell_formula: bool = False
    stated: bool = False
    text: str = ""
    paragraphs: int = 0
    in_paragraph: int = 0
    annotation: int = 0
    total: int = 0
    most: int = 0


def _odf_split(name: str) -> "tuple[str, str]":
    """An element's or attribute's namespace and local name, as expat hands them with a space between."""
    if not isinstance(name, str):
        raise TypeError("internal check: a markup name was not text")
    pieces = name.split(" ")
    if len(pieces) < 2:
        return ("", name)
    return (pieces[0], pieces[len(pieces) - 1])


def _odf_mark(marks: "dict[str, str]", space: str, local: str, fallback: str) -> str:
    key = space + " " + local
    return marks[key] if key in marks else fallback


def _odf_date_serial(text: str) -> "str | None":
    """An ODF date or date-time value as the serial number of the 1900 date system, written as a stored number is; None where it is not one."""
    if not isinstance(text, str):
        raise TypeError("internal check: a date value was not text")
    body = text.strip()
    body = body[: _zone_cut(body)]
    stamp = ""
    cut = body.find("T")
    if cut >= 0:
        stamp = body[cut + 1 :]
        body = body[:cut]
    days = native.date_of_text(body)
    if days is None:
        return None
    serial = days + _SERIAL_DAYS
    if 0 < serial < 61:
        serial = serial - 1
    if not stamp:
        return f"{serial}"
    point = stamp.find(".")
    fraction = 0.0
    if point >= 0:
        figures = stamp[point + 1 :]
        stamp = stamp[:point]
        if figures and figures.isdigit() and figures.isascii():
            fraction = int(figures) / (10 ** len(figures))
    clock = native.clock_of_text(stamp)
    if clock is None:
        return None
    return _number_spelling(serial + (clock[0] + fraction) / 86400)


def _zone_cut(text: str) -> int:
    """Where an ODF date or date-time value's zone (`Z`, `+02:00`, `-05:00`) begins: its length where it writes none.

    xsd's date and date-time may end in a zone (release 40c's outside
    review, item 10: `2024-01-02Z` and `2024-01-02T03:04:05Z` were read as
    no value and their cells left out); the value is read without it, its
    clock as the file writes it, as an `.xlsx` cell, which holds no zone,
    keeps it.
    """
    if not isinstance(text, str):
        raise TypeError("internal check: a date value was not text")
    if text.endswith("Z"):
        return len(text) - 1
    tail = text[-6:]
    if len(text) > 10 and len(tail) == 6 and tail[0] in "+-" and tail[3] == ":" and tail[1:3].isdigit() and tail[4:6].isdigit():
        return len(text) - 6
    return len(text)


def _odf_duration(text: str) -> "str | None":
    """An ODF time value (`PT12H30M00S`, `P1DT12H`, `P2D`) as a fraction of a day, written as a stored number is; None for one it cannot place (years and months have no length in days)."""
    if not isinstance(text, str):
        raise TypeError("internal check: a time value was not text")
    body = text.strip()
    negative = body.startswith("-")
    if negative:
        body = body[1:]
    if not body.startswith("P") or len(body) < 3:
        return None
    total = 0.0
    figures = ""
    clock = False
    for character in body[1:]:
        if character == "T" and not figures and not clock:
            clock = True
            continue
        if character in "0123456789.":
            figures += character
            continue
        number = native.exact_double(figures) if figures else None
        if number is None:
            return None
        figures = ""
        if character == "D" and not clock:
            total += number * 86400
        elif character == "H" and clock:
            total += number * 3600
        elif character == "M" and clock:
            total += number * 60
        elif character == "S" and clock:
            total += number
        else:
            return None
    if figures:
        return None
    value = total / 86400
    return _number_spelling(-value if negative else value)


def _odf_literal(piece: str) -> str:
    """A data style's literal text in a spreadsheet's format language: plain where it needs no quotes, else quoted."""
    if not isinstance(piece, str):
        raise TypeError("internal check: a style's text was not text")
    for character in piece:
        if character not in "-/:., ()":
            return '"' + piece.replace('"', "") + '"'
    return piece


def _odf_style_piece(local: str, marks: "dict[str, str]") -> str:
    """One element of an ODF data style in a spreadsheet's format language."""
    long = _odf_mark(marks, _ODF_NUMBER, "style", "short") == "long"
    places = _whole_number(_odf_mark(marks, _ODF_NUMBER, "decimal-places", "0"), 0)
    tail = "." + "0" * places if 0 < places <= 30 else ""
    if local == "year":
        return "yyyy" if long else "yy"
    if local == "month":
        if _odf_mark(marks, _ODF_NUMBER, "textual", "false") == "true":
            return "mmmm" if long else "mmm"
        return "mm" if long else "m"
    if local == "day":
        return "dd" if long else "d"
    if local == "day-of-week":
        return "dddd" if long else "ddd"
    if local == "hours":
        return "hh" if long else "h"
    if local == "minutes":
        return "mm" if long else "m"
    if local == "seconds":
        return ("ss" if long else "s") + tail
    if local == "am-pm":
        return "AM/PM"
    if local == "number":
        grouped = _odf_mark(marks, _ODF_NUMBER, "grouping", "false") == "true"
        # ...its least count of figures before the point, as written
        # (release 40c's outside review, item 12: `7` styled to five
        # figures shows `00007`, and was read as `7`).
        digits = _whole_number(_odf_mark(marks, _ODF_NUMBER, "min-integer-digits", "1"), 1)
        figures = "0" * (digits if 1 <= digits <= 30 else 1)
        return ("#,##" + figures if grouped else figures) + tail
    if local == "scientific-number":
        return "0" + tail + "E+00"
    return ""


def _odf_cell_started(walk: _OdfWalk, marks: "dict[str, str]", covered: bool) -> None:
    """A cell begins: its repeat count, its formula, its value as its type stores it, and its data style's code."""
    walk.in_cell = not covered
    count = _whole_number(_odf_mark(marks, _ODF_TABLE, "number-columns-repeated", "1"), 1)
    walk.cell_repeat = count if 1 <= count <= MAXIMUM_COLUMNS else MAXIMUM_COLUMNS
    walk.cell_formula = bool(_odf_mark(marks, _ODF_TABLE, "formula", ""))
    walk.text = ""
    walk.paragraphs = 0
    walk.stated = False
    walk.cell_kind = ""
    walk.cell_value = ""
    style = _odf_mark(marks, _ODF_TABLE, "style-name", "")
    data_style = walk.styles[style] if style in walk.styles else ""
    walk.cell_code = walk.data_styles[data_style] if data_style in walk.data_styles else GENERAL_FORMAT
    if covered:
        return
    kind = _odf_mark(marks, _ODF_OFFICE, "value-type", "")
    if kind in ("float", "percentage", "currency"):
        number = native.exact_double(_odf_mark(marks, _ODF_OFFICE, "value", ""))
        if number is not None:
            walk.cell_kind = CELL_NUMBER
            walk.cell_value = _number_spelling(number)
            if kind == "percentage" and walk.cell_code == GENERAL_FORMAT:
                walk.cell_code = "0%"
    elif kind == "date":
        stated = _odf_mark(marks, _ODF_OFFICE, "date-value", "")
        serial = _odf_date_serial(stated)
        if serial is not None:
            walk.cell_kind = CELL_NUMBER
            walk.cell_value = serial
            if format_kind(walk.cell_code) == FORMAT_PLAIN:
                walk.cell_code = "yyyy-mm-dd hh:mm:ss" if "T" in stated else "yyyy-mm-dd"
    elif kind == "time":
        fraction = _odf_duration(_odf_mark(marks, _ODF_OFFICE, "time-value", ""))
        if fraction is not None:
            walk.cell_kind = CELL_NUMBER
            walk.cell_value = fraction
            if format_kind(walk.cell_code) == FORMAT_PLAIN:
                walk.cell_code = "hh:mm:ss"
    elif kind == "boolean":
        walk.cell_kind = CELL_BOOLEAN
        walk.cell_value = BOOLEAN_TRUE if _odf_mark(marks, _ODF_OFFICE, "boolean-value", "false") == "true" else BOOLEAN_FALSE
    elif kind == "string":
        walk.cell_kind = CELL_TEXT
        written = _odf_mark(marks, _ODF_OFFICE, "string-value", "")
        if written:
            walk.cell_value = written
            walk.stated = True
    if kind and kind != "void" and not walk.cell_kind:
        # A VALUE OF A TYPE THIS READER CANNOT PLACE IS READ AS THE TEXT THE
        # CELL SHOWS (release 40c's outside review, item 10): a duration in
        # years or a date it does not read was left out, so a present cell
        # read as missing; now it is the cell's shown text, never nothing.
        walk.cell_kind = CELL_TEXT


def _odf_cell_ended(walk: _OdfWalk) -> None:
    """A cell ends: a cell holding a value joins its row, once for each column it repeats over."""
    value = walk.cell_value
    if walk.cell_kind == CELL_TEXT and not walk.stated:
        value = walk.text
    if walk.cell_kind:
        if walk.column + walk.cell_repeat > MAXIMUM_COLUMNS:
            raise _TooMany("columns past the last")
        for step in range(walk.cell_repeat):
            walk.row_cells += [(walk.column + step + 1, walk.cell_kind, value, walk.cell_code, walk.cell_formula)]
    walk.column += walk.cell_repeat
    walk.in_cell = False


def _odf_row_ended(walk: _OdfWalk) -> None:
    """A row ends: its cells written out once for each row it repeats over (a run of empty rows is passed over)."""
    if walk.row_cells:
        if walk.row + walk.row_repeat > MAXIMUM_ROWS:
            raise _TooMany("rows past the last")
        for step in range(walk.row_repeat):
            for column, kind, value, code, formula in walk.row_cells:
                walk.cells += [_binary_cell(walk.row + step + 1, column, kind, value, code, formula, True)]
                walk.total += 1
            if walk.total > (walk.most if walk.most > MAXIMUM_CELLS else MAXIMUM_CELLS):
                raise _TooMany("more cells than the walk will read")
    walk.row += walk.row_repeat


def _odf_started(walk: _OdfWalk, name: str, marks: "dict[str, str]") -> None:
    space, local = _odf_split(name)
    if space == _ODF_NUMBER and local in _ODF_STYLES:
        walk.building = _odf_mark(marks, _ODF_STYLE, "name", "")
        walk.code = "@" if local == "text-style" else ""
        # A TIME STYLE THAT DOES NOT TRUNCATE is an elapsed time (release
        # 40c's outside review, item 11): `[h]:mm`, 36 hours shown as 36,
        # where it was read as a clock of the day, `hh:mm`.
        walk.elapsed = local == "time-style" and _odf_mark(marks, _ODF_NUMBER, "truncate-on-overflow", "true") == "false"
    elif space == _ODF_NUMBER and walk.building:
        piece = _odf_style_piece(local, marks)
        if walk.elapsed and local == "hours" and piece:
            piece = "[" + piece + "]"
            walk.elapsed = False
        walk.code = walk.code + piece
        walk.in_style_text = local == "text"
    elif space == _ODF_STYLE and local == "style":
        walk.style_name = _odf_mark(marks, _ODF_STYLE, "name", "")
        data_style = _odf_mark(marks, _ODF_STYLE, "data-style-name", "")
        if data_style:
            walk.styles[walk.style_name] = data_style
    elif space == _ODF_STYLE and local == "table-properties":
        if _odf_mark(marks, _ODF_TABLE, "display", "true") == "false" and walk.style_name:
            walk.hidden_styles[walk.style_name] = True
    elif space == _ODF_OFFICE and local == "annotation":
        walk.annotation += 1
    elif space == _ODF_TABLE and local == "table":
        hidden = _odf_mark(marks, _ODF_TABLE, "style-name", "") in walk.hidden_styles
        part = f"table{len(walk.sheets) + 1}"
        walk.sheets += [SheetEntry(name=_odf_mark(marks, _ODF_TABLE, "name", ""), state="hidden" if hidden else "visible", part=part)]
        walk.cells = []
        walk.row = 0
        walk.total = 0
    elif space == _ODF_TABLE and local == "table-row":
        count = _whole_number(_odf_mark(marks, _ODF_TABLE, "number-rows-repeated", "1"), 1)
        walk.row_repeat = count if 1 <= count <= MAXIMUM_ROWS else MAXIMUM_ROWS
        walk.row_cells = []
        walk.column = 0
    elif space == _ODF_TABLE and local in ("table-cell", "covered-table-cell"):
        _odf_cell_started(walk, marks, local == "covered-table-cell")
    elif space == _ODF_TEXT and walk.in_cell and not walk.annotation:
        if local == "p":
            if walk.paragraphs > 0:
                walk.text = walk.text + "\n"
            walk.paragraphs += 1
            walk.in_paragraph += 1
        elif local == "s" and walk.in_paragraph:
            count = _whole_number(_odf_mark(marks, _ODF_TEXT, "c", "1"), 1)
            walk.text = walk.text + " " * (count if 1 <= count <= MAXIMUM_CELL_CHARACTERS else 1)
        elif local == "tab" and walk.in_paragraph:
            walk.text = walk.text + "\t"
        elif local == "line-break" and walk.in_paragraph:
            walk.text = walk.text + "\n"


def _odf_ended(walk: _OdfWalk, name: str, shown: str) -> None:
    space, local = _odf_split(name)
    if space == _ODF_NUMBER and local == "text":
        walk.in_style_text = False
    elif space == _ODF_NUMBER and local in _ODF_STYLES and walk.building:
        if local == "percentage-style" and "%" not in walk.code:
            walk.code = walk.code + "%"
        walk.data_styles[walk.building] = walk.code if walk.code else GENERAL_FORMAT
        walk.building = ""
        walk.code = ""
    elif space == _ODF_OFFICE and local == "annotation":
        walk.annotation -= 1
    elif space == _ODF_TEXT and local == "p" and walk.in_paragraph and not walk.annotation:
        walk.in_paragraph -= 1
    elif space == _ODF_TABLE and local in ("table-cell", "covered-table-cell"):
        _odf_cell_ended(walk)
    elif space == _ODF_TABLE and local == "table-row":
        _odf_row_ended(walk)
    elif space == _ODF_TABLE and local == "table":
        walk.pages[walk.sheets[len(walk.sheets) - 1].part] = _page_of(walk.cells, shown, walk.most)
        walk.cells = []


def _odf_texted(walk: _OdfWalk, piece: str) -> None:
    if walk.in_style_text and walk.building:
        walk.code = walk.code + _odf_literal(piece)
    elif walk.in_cell and walk.in_paragraph and not walk.stated and not walk.annotation:
        # ...and an annotation's text is no part of its cell where the note
        # stands INSIDE the cell's paragraph, as ODF allows (release 40c's
        # outside review, item 2): a header `status` holding a note naming
        # a person read `statusPatient ...`.
        grown = walk.text + piece
        if len(grown) > MAXIMUM_CELL_CHARACTERS:
            raise _TooLong("a cell's text is past its cap")
        walk.text = grown


def opendocument_book(parts: "dict[str, bytes]", shown: str, most: int = 0) -> Book:
    """An OpenDocument spreadsheet (`.ods`) read whole from its package's members (lane FORMATS-1).

    Each cell's value is the one the file stores beside its shown text
    (`office:value`, `office:date-value`, `office:time-value`,
    `office:boolean-value`, the paragraphs of a text), a date as the
    serial number of the 1900 date system, as an `.xlsx` stores it; its
    number format is the code its data style reads as in a spreadsheet's
    format language (`_odf_style_piece`). An empty cell and a covered
    (merged) cell are absent, an annotation is no part of its cell, and a
    run of repeated cells or rows holding a value is written out cell by
    cell. Guarantees: a fixed function of the members; opens nothing.
    Raises ProfileError, in words, for markup it cannot read, a document
    type declaration, and each cap.
    """
    walk = _OdfWalk(most=most)
    for member in ("styles.xml", "content.xml"):
        data = _part_named(parts, member)
        if data:
            _odf_parse(data, walk, shown)
    return Book(BOOK_KIND_ODS, tuple(walk.sheets), False, 0, False, walk.pages)


def _odf_parse(data: bytes, walk: _OdfWalk, shown: str) -> None:
    def declared(name: str, system: "str | None", public: "str | None", internal: int) -> None:
        raise _Broken("a document type declaration is not read")

    def started(name: str, marks: "dict[str, str]") -> None:
        _odf_started(walk, name, marks)

    def ended(name: str) -> None:
        _odf_ended(walk, name, shown)

    def texted(piece: str) -> None:
        _odf_texted(walk, piece)

    parser = xml.parsers.expat.ParserCreate(namespace_separator=" ")
    parser.StartDoctypeDeclHandler = declared
    parser.StartElementHandler = started
    parser.EndElementHandler = ended
    parser.CharacterDataHandler = texted
    parser.buffer_text = True
    try:
        parser.Parse(data, True)
    except _TooLong as error:
        raise errors.ProfileError(errors.workbook_cell_too_long(shown, MAXIMUM_CELL_CHARACTERS)) from error
    except _TooMany as error:
        raise errors.ProfileError(
            errors.workbook_holds_too_many_cells(shown, walk.most if walk.most > MAXIMUM_CELLS else MAXIMUM_CELLS)
        ) from error
    except _Broken as error:
        raise errors.ProfileError(errors.workbook_declares_a_document_type(shown)) from error
    except xml.parsers.expat.ExpatError as error:
        raise errors.ProfileError(errors.workbook_part_unreadable(shown)) from error


# -- a page of markup a system saved as a workbook (lane FORMATS-1) --------
#
# MANY SYSTEMS "EXPORT TO EXCEL" AS A WEB PAGE OR AS EXCEL 2003'S XML and
# name the file `.xls` or `.xml`; Excel opens both as a workbook, so a
# researcher holds them as Excel files. Both were refused as markup, and
# a page whose `<html>` carried an attribute was read as a table of ONE
# column, its markup the cells (the opening was decided on eight bytes).
# Each is read here into the cells an `.xlsx` holding the same table
# reads as:
#
# * EXCEL 2003 XML (SpreadsheetML: `<Workbook xmlns="urn:schemas-
#   microsoft-com:office:spreadsheet">`), each `Worksheet` a sheet, each
#   `Cell`'s `Data` typed by its `ss:Type` (Number, String, DateTime,
#   Boolean, Error), its number format by its style's `NumberFormat`, a
#   formula's cached value as the `Data` beside it;
# * A WEB PAGE'S TABLES (`<table>`), each a sheet, each `td`/`th` a cell:
#   a number where the cell says so (Excel's own `x:num`) or its text is
#   one written plainly (no grouping, no leading nought but a decimal's,
#   so codes such as `0250` stay text), else text; a `colspan` or
#   `rowspan` cell holds its value in its first place and nothing in the
#   rest, as a merged cell does. Scripts, styles and comments hold no
#   cell. A page holding no table is refused as before.
#
# Markup is parsed with expat where it is XML; a web page is not XML, so
# it is walked here a tag at a time, by the rules a browser's own reading
# of a table keeps (a cell or a row ends where the next begins).

_SS_NAMESPACE = "urn:schemas-microsoft-com:office:spreadsheet"
_SS_EXCEL = "urn:schemas-microsoft-com:office:excel"
_SS_FORMATS = {
    "general": GENERAL_FORMAT, "general number": GENERAL_FORMAT, "general date": "m/d/yyyy h:mm",
    "long date": "dddd, mmmm d, yyyy", "medium date": "d-mmm-yy", "short date": "m/d/yyyy",
    "long time": "h:mm:ss AM/PM", "medium time": "h:mm AM/PM", "short time": "h:mm", "percent": "0.00%",
    "fixed": "0.00", "standard": "#,##0.00", "scientific": "0.00E+00", "currency": "#,##0.00",
    "yes/no": GENERAL_FORMAT, "true/false": GENERAL_FORMAT, "on/off": GENERAL_FORMAT,
}
_HTML_ENTITIES = {"amp": "&", "lt": "<", "gt": ">", "quot": '"', "apos": "'", "nbsp": " "}
# A line break a page asks for (`<br>`, a new paragraph) inside a cell,
# kept apart from the page's own line ends, which are spaces.
_LINE_BREAK = "\ue000"
# The elements whose content is no cell's text.
_HTML_SKIPPED = ("script", "style", "head", "title")
_NAME_CHARACTERS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789:-"


def markup_book(data: bytes, shown: str, most: int = 0) -> Book:
    """A page of markup saved as a workbook, read whole: Excel 2003 XML, or a web page's tables (lane FORMATS-1).

    Guarantees: a fixed function of the bytes; opens nothing. Raises
    ProfileError, in words, for markup holding no table
    (`errors.workbook_is_markup`, as before), a document type declaration
    in an XML workbook, and each cap.
    """
    if not isinstance(data, bytes):
        raise TypeError("internal check: a workbook's bytes were not bytes")
    text = _markup_text(data)
    if _SS_NAMESPACE in text[:4096] and "Workbook" in text[:4096]:
        return _spreadsheetml_book(data, shown, most)
    try:
        book = _html_book(text, shown, most)
    except _TooLong as error:
        raise errors.ProfileError(errors.workbook_cell_too_long(shown, MAXIMUM_CELL_CHARACTERS)) from error
    except _TooMany as error:
        # In words, as every other kind's cap is (release 40c's outside
        # review, item 18: the page's cap escaped as the reader's own
        # exception).
        raise errors.ProfileError(
            errors.workbook_holds_too_many_cells(shown, most if most > MAXIMUM_CELLS else MAXIMUM_CELLS)
        ) from error
    if book is None:
        raise errors.ProfileError(errors.workbook_is_markup(shown))
    return book


def _markup_text(data: bytes) -> str:
    """Markup's bytes as text: UTF-8 (its mark taken off) where they decode so, UTF-16 behind its mark, else Windows-1252."""
    if data[:3] == bytes([0xEF, 0xBB, 0xBF]):
        data = data[3:]
    if data[:2] in (bytes([0xFF, 0xFE]), bytes([0xFE, 0xFF])):
        try:
            return str(data, "utf-16", "strict")
        except UnicodeDecodeError:
            return str(data, "latin-1", "strict")
    try:
        return str(data, "utf-8", "strict")
    except UnicodeDecodeError:
        return str(data, "cp1252", "replace")


# -- Excel 2003 XML --


@dataclasses.dataclass
class _SsWalk:
    """What the walk over an Excel 2003 XML workbook accumulates."""

    formats: "dict[str, str]" = dataclasses.field(default_factory=dict)
    style: str = ""
    sheets: "list[SheetEntry]" = dataclasses.field(default_factory=list)
    pages: "dict[str, tuple[tuple[Cell, ...], int, int, int, str, bool]]" = dataclasses.field(default_factory=dict)
    cells: "list[Cell]" = dataclasses.field(default_factory=list)
    row: int = 0
    column: int = 0
    in_cell: bool = False
    cell_style: str = ""
    cell_formula: bool = False
    cell_across: int = 0
    in_data: bool = False
    data_type: str = ""
    text: str = ""
    had_data: bool = False
    in_visible: bool = False
    visible_text: str = ""
    comment: int = 0
    most: int = 0


def _spreadsheetml_book(data: bytes, shown: str, most: int) -> Book:
    walk = _SsWalk(most=most)

    def declared(name: str, system: "str | None", public: "str | None", internal: int) -> None:
        raise _Broken("a document type declaration is not read")

    def started(name: str, marks: "dict[str, str]") -> None:
        _ss_started(walk, name, marks)

    def ended(name: str) -> None:
        _ss_ended(walk, name, shown)

    def texted(piece: str) -> None:
        if walk.in_data and not walk.comment:
            grown = walk.text + piece
            if len(grown) > MAXIMUM_CELL_CHARACTERS:
                raise _TooLong("a cell's text is past its cap")
            walk.text = grown
        elif walk.in_visible:
            walk.visible_text = walk.visible_text + piece

    parser = xml.parsers.expat.ParserCreate(namespace_separator=" ")
    parser.StartDoctypeDeclHandler = declared
    parser.StartElementHandler = started
    parser.EndElementHandler = ended
    parser.CharacterDataHandler = texted
    parser.buffer_text = True
    try:
        parser.Parse(data, True)
    except _TooLong as error:
        raise errors.ProfileError(errors.workbook_cell_too_long(shown, MAXIMUM_CELL_CHARACTERS)) from error
    except _TooMany as error:
        raise errors.ProfileError(
            errors.workbook_holds_too_many_cells(shown, most if most > MAXIMUM_CELLS else MAXIMUM_CELLS)
        ) from error
    except _Broken as error:
        raise errors.ProfileError(errors.workbook_declares_a_document_type(shown)) from error
    except xml.parsers.expat.ExpatError as error:
        raise errors.ProfileError(errors.workbook_part_unreadable(shown)) from error
    return Book(BOOK_KIND_XML, tuple(walk.sheets), False, 0, False, walk.pages)


def _stripped(text: str) -> str:
    """A text without the spaces around it."""
    if not isinstance(text, str):
        raise TypeError("internal check: a cell was not text")
    return text.strip()


def _midnight(text: str) -> bool:
    """Whether an Excel 2003 XML date-time is a day alone: no `T`, or its clock at midnight."""
    if not isinstance(text, str):
        raise TypeError("internal check: a date-time was not text")
    return "T" not in text or text.endswith("T00:00:00.000") or text.endswith("T00:00:00")


def _folded_spaces(text: str) -> str:
    """A cell's text as a browser shows it: every run of spaces, tabs and line ends one space, none at either end;
    a line break the page asked for (`_LINE_BREAK`) kept as one."""
    if not isinstance(text, str):
        raise TypeError("internal check: a cell was not text")
    out = ""
    for line in text.split(_LINE_BREAK):
        folded = _one_line(line)
        if folded:
            out = folded if not out else out + "\n" + folded
    return out


def _one_line(text: str) -> str:
    """One line of a cell's text, its runs of spaces each one space, none at either end."""
    if not isinstance(text, str):
        raise TypeError("internal check: a cell was not text")
    folded = ""
    for piece in text.split():
        folded = piece if not folded else folded + " " + piece
    return folded


def _offset(value: int) -> int:
    """A place in a text, as a plain whole number."""
    return int(value)


def _ss_format(code: str) -> str:
    """An Excel 2003 XML number format: its named formats as Excel's codes, a code as written."""
    if not isinstance(code, str):
        raise TypeError("internal check: a format was not text")
    folded = code.lower()
    if folded in _SS_FORMATS:
        return _SS_FORMATS[folded]
    return code if code else GENERAL_FORMAT


def _ss_started(walk: _SsWalk, name: str, marks: "dict[str, str]") -> None:
    space, local = _odf_split(name)
    if space == _SS_NAMESPACE and local == "Style":
        walk.style = _odf_mark(marks, _SS_NAMESPACE, "ID", "")
    elif space == _SS_NAMESPACE and local == "NumberFormat" and walk.style:
        walk.formats[walk.style] = _ss_format(_odf_mark(marks, _SS_NAMESPACE, "Format", ""))
    elif space == _SS_NAMESPACE and local == "Worksheet":
        part = f"worksheet{len(walk.sheets) + 1}"
        walk.sheets += [SheetEntry(name=_odf_mark(marks, _SS_NAMESPACE, "Name", ""), state="visible", part=part)]
        walk.cells = []
        walk.row = 0
    elif space == _SS_NAMESPACE and local == "Row":
        number = _whole_number(_odf_mark(marks, _SS_NAMESPACE, "Index", "0"), 0)
        walk.row = number if number > walk.row else walk.row + 1
        walk.column = 0
        if walk.row > MAXIMUM_ROWS:
            raise _TooMany("rows past the last")
    elif space == _SS_NAMESPACE and local == "Cell":
        number = _whole_number(_odf_mark(marks, _SS_NAMESPACE, "Index", "0"), 0)
        walk.column = number if number > walk.column else walk.column + 1
        if walk.column > MAXIMUM_COLUMNS:
            raise _TooMany("columns past the last")
        walk.in_cell = True
        walk.cell_style = _odf_mark(marks, _SS_NAMESPACE, "StyleID", "")
        walk.cell_formula = bool(_odf_mark(marks, _SS_NAMESPACE, "Formula", ""))
        walk.cell_across = _whole_number(_odf_mark(marks, _SS_NAMESPACE, "MergeAcross", "0"), 0)
        walk.had_data = False
        walk.text = ""
    elif space == _SS_NAMESPACE and local == "Comment":
        # A CELL'S COMMENT IS NO PART OF THE CELL (release 40c's outside
        # review, item 1): its `ss:Data` is the note's text, and read as
        # the cell's it joined the cell's own -- a header `status` beside a
        # note naming a person became `statusPatient ...`, a name the twin's
        # header would carry, and a number beside a note became text. An
        # `.xlsx` cell's comment is kept apart from the cell, and so is
        # this one.
        walk.comment += 1
    elif space == _SS_NAMESPACE and local == "Data" and walk.in_cell and not walk.comment:
        walk.in_data = True
        walk.had_data = True
        walk.data_type = _odf_mark(marks, _SS_NAMESPACE, "Type", "String")
    elif space == _SS_EXCEL and local == "Visible":
        walk.in_visible = True
        walk.visible_text = ""


def _ss_ended(walk: _SsWalk, name: str, shown: str) -> None:
    space, local = _odf_split(name)
    if space == _SS_NAMESPACE and local == "Style":
        walk.style = ""
    elif space == _SS_NAMESPACE and local == "Comment":
        walk.comment = walk.comment - 1 if walk.comment else 0
    elif space == _SS_NAMESPACE and local == "Data" and not walk.comment:
        walk.in_data = False
    elif space == _SS_EXCEL and local == "Visible":
        walk.in_visible = False
        if walk.sheets and _stripped(walk.visible_text) in ("SheetHidden", "SheetVeryHidden"):
            last = walk.sheets[len(walk.sheets) - 1]
            walk.sheets[len(walk.sheets) - 1] = SheetEntry(name=last.name, state="hidden", part=last.part)
    elif space == _SS_NAMESPACE and local == "Cell" and walk.in_cell:
        code = walk.formats[walk.cell_style] if walk.cell_style in walk.formats else GENERAL_FORMAT
        cell = _ss_cell(walk, code)
        if cell is not None:
            walk.cells += [cell]
            if len(walk.cells) > (walk.most if walk.most > MAXIMUM_CELLS else MAXIMUM_CELLS):
                raise _TooMany("more cells than the walk will read")
        walk.column += walk.cell_across
        walk.in_cell = False
    elif space == _SS_NAMESPACE and local == "Worksheet" and walk.sheets:
        walk.pages[walk.sheets[len(walk.sheets) - 1].part] = _page_of(walk.cells, shown, walk.most)
        walk.cells = []


def _ss_cell(walk: _SsWalk, code: str) -> "Cell | None":
    """One Excel 2003 XML cell, classed as the same cell of an `.xlsx` is; None for a cell holding nothing and wearing no style."""
    if not walk.had_data:
        if not walk.cell_style:
            return None
        return _binary_cell(walk.row, walk.column, CELL_BLANK, "", code, walk.cell_formula, False)
    kind = walk.data_type
    text = walk.text
    stripped = _stripped(text)
    if kind == "Number":
        number = native.exact_double(stripped)
        if number is not None:
            return _binary_cell(walk.row, walk.column, CELL_NUMBER, _number_spelling(number), code, walk.cell_formula, True)
    elif kind == "DateTime":
        serial = _odf_date_serial(text)
        if serial is not None:
            if format_kind(code) == FORMAT_PLAIN:
                code = "yyyy-mm-dd" if _midnight(stripped) else "yyyy-mm-dd hh:mm:ss"
            return _binary_cell(walk.row, walk.column, CELL_NUMBER, serial, code, walk.cell_formula, True)
    elif kind == "Boolean":
        word = BOOLEAN_TRUE if stripped in ("1", "true", "TRUE") else BOOLEAN_FALSE
        return _binary_cell(walk.row, walk.column, CELL_BOOLEAN, word, code, walk.cell_formula, True)
    elif kind == "Error":
        return _binary_cell(walk.row, walk.column, CELL_ERROR, stripped, code, walk.cell_formula, True)
    return _binary_cell(walk.row, walk.column, CELL_TEXT, text, code, walk.cell_formula, True)


# -- a web page's tables --


@dataclasses.dataclass
class _HtmlWalk:
    """What the walk over a web page's tables accumulates: each top-level table's cells."""

    tables: "list[list[Cell]]" = dataclasses.field(default_factory=list)
    depth: int = 0
    row: int = 0
    column: int = 0
    taken: "dict[int, int]" = dataclasses.field(default_factory=dict)
    in_cell: bool = False
    text: str = ""
    number: str = ""
    across: int = 1
    down: int = 1
    total: int = 0
    most: int = 0


def _html_book(text: str, shown: str, most: int) -> "Book | None":
    """A web page's top-level tables as sheets (`Table 1`, `Table 2` ...), or None where it holds none."""
    walk = _HtmlWalk(most=most)
    _html_walk(text, walk)
    if not walk.tables:
        return None
    sheets: "list[SheetEntry]" = []
    pages: "dict[str, tuple[tuple[Cell, ...], int, int, int, str, bool]]" = {}
    for index in range(len(walk.tables)):
        part = f"table{index + 1}"
        sheets += [SheetEntry(name=f"Table {index + 1}", state="visible", part=part)]
        pages[part] = _page_of(walk.tables[index], shown, most)
    return Book(BOOK_KIND_HTML, tuple(sheets), False, 0, False, pages)


def _html_unescaped(text: str) -> str:
    """A web page's text with its character references read: the five XML names, `&nbsp;` as a space, `&#NN;` and `&#xHH;`."""
    if not isinstance(text, str):
        raise TypeError("internal check: a page's text was not text")
    if "&" not in text:
        return text
    out = ""
    at = 0
    while at < len(text):
        sign = text.find("&", _offset(at))
        if sign < 0:
            return out + text[at:]
        out = out + text[at:sign]
        end = text.find(";", _offset(sign + 1), _offset(sign + 12))
        if end < 0:
            out = out + "&"
            at = sign + 1
            continue
        name = text[sign + 1 : end]
        lowered = name.lower()
        if lowered in _HTML_ENTITIES:
            out = out + _HTML_ENTITIES[lowered]
        elif name[:2] in ("#x", "#X") and name[2:] and _hex_figures(name[2:]):
            out = out + _referenced(int(name[2:], 16))
        elif name[:1] == "#" and name[1:].isdigit() and name[1:].isascii() and len(name) <= 8:
            out = out + _referenced(int(name[1:]))
        else:
            out = out + text[sign : end + 1]
        at = end + 1
    return out


def _referenced(number: int) -> str:
    """The character a numeric reference names, or the replacement character where it names none.

    A number past the last character or one of the halves a pair of UTF-16
    words is written with names no character, and a browser shows the
    replacement character for it (release 40c's outside review, item 18:
    `&#xFFFFFF;` stopped the run with a ValueError, no words).
    """
    if number < 0 or number >= 0x110000 or 0xD800 <= number <= 0xDFFF:
        return "\ufffd"
    return chr(number)


def _hex_figures(text: str) -> bool:
    if not isinstance(text, str):
        raise TypeError("internal check: a reference was not text")
    if len(text) > 6:
        return False
    for character in text:
        if character not in "0123456789abcdefABCDEF":
            return False
    return True


def _html_attribute(tag: str, wanted: str) -> str:
    """One attribute's value of a tag's text (``wanted`` lower case), or ""."""
    if not isinstance(tag, str):
        raise TypeError("internal check: a tag was not text")
    if not isinstance(wanted, str):
        raise TypeError("internal check: an attribute's name was not text")
    lowered = tag.lower()
    at = 0
    while True:
        found = lowered.find(f"{wanted}", _offset(at))
        if found < 0:
            return ""
        before = lowered[found - 1 : found] if found else " "
        after = found + len(wanted)
        rest = lowered[after:].lstrip()
        if before in (" ", "\t", "\n", "\r") and rest.startswith("="):
            value = tag[len(tag) - len(rest) + 1 :].lstrip()
            if value[:1] in ('"', "'"):
                end = value.find(value[:1], 1)
                return _html_unescaped(value[1 : end if end > 0 else len(value)])
            cut = 0
            while cut < len(value) and value[cut] not in " \t\n\r>":
                cut += 1
            return _html_unescaped(value[:cut])
        at = found + 1


def _html_number(text: str) -> bool:
    """Whether a cell's text is a number written plainly: a sign, figures, a point and figures; no leading nought but a decimal's."""
    if not isinstance(text, str):
        raise TypeError("internal check: a cell was not text")
    body = text[1:] if text[:1] == "-" else text
    cut = body.find(".")
    whole = body if cut < 0 else body[:cut]
    fraction = "" if cut < 0 else body[cut + 1 :]
    if not whole or not whole.isdigit() or not whole.isascii():
        return False
    if len(whole) > 1 and whole[:1] == "0":
        return False
    if cut >= 0 and (not fraction or not fraction.isdigit() or not fraction.isascii()):
        return False
    return len(whole) <= 15


def _html_close_cell(walk: _HtmlWalk) -> None:
    """The cell standing open ends: its text, its spaces folded as a browser shows them, as a number or a text."""
    if not walk.in_cell:
        return
    walk.in_cell = False
    shown_text = _folded_spaces(_html_unescaped(walk.text))
    row = walk.row
    column = walk.column
    if shown_text or walk.number:
        number = native.exact_double(_stripped(walk.number)) if walk.number else None
        if number is None and _html_number(shown_text):
            number = native.exact_double(shown_text)
        table = walk.tables[len(walk.tables) - 1]
        if number is not None:
            table += [_binary_cell(row, column, CELL_NUMBER, _number_spelling(number), GENERAL_FORMAT, False, True)]
        else:
            table += [_binary_cell(row, column, CELL_TEXT, shown_text, GENERAL_FORMAT, False, True)]
        walk.total += 1
    # THE PLACES A SPAN COVERS COUNT AGAINST THE CAP TOO (release 40c's
    # outside review, item 17): each is held until its row is reached, and
    # a few cells spanning a thousand rows and columns each held millions
    # from under a kilobyte of markup while the cap counted the few.
    walk.total += walk.down * walk.across - 1
    if walk.total > (walk.most if walk.most > MAXIMUM_CELLS else MAXIMUM_CELLS):
        raise _TooMany("more cells than the walk will read")
    for down in range(walk.down):
        for across in range(walk.across):
            if down or across:
                walk.taken[(row + down) * (MAXIMUM_COLUMNS + 1) + column + across] = 1
    walk.column = column + walk.across - 1


def _html_open_cell(walk: _HtmlWalk, tag: str) -> None:
    _html_close_cell(walk)
    if walk.row == 0:
        walk.row = 1
    walk.column += 1
    while (walk.row * (MAXIMUM_COLUMNS + 1) + walk.column) in walk.taken:
        walk.column += 1
    if walk.column > MAXIMUM_COLUMNS:
        raise _TooMany("columns past the last")
    walk.in_cell = True
    walk.text = ""
    walk.number = _html_attribute(tag, "x:num")
    across = _whole_number(_html_attribute(tag, "colspan"), 1)
    down = _whole_number(_html_attribute(tag, "rowspan"), 1)
    walk.across = across if 1 <= across <= 1000 else 1
    walk.down = down if 1 <= down <= 1000 else 1


def _html_walk(text: str, walk: _HtmlWalk) -> None:
    """The page walked a tag at a time; each top-level table's cells gathered (a table inside a cell is its cell's text)."""
    if not isinstance(text, str):
        raise TypeError("internal check: a page was not text")
    at = 0
    length = len(text)
    while at < length:
        sign = text.find("<", _offset(at))
        if sign < 0:
            sign = length
        if walk.in_cell and walk.depth == 1:
            walk.text = walk.text + text[at:sign]
            if len(walk.text) > MAXIMUM_CELL_CHARACTERS * 8:
                raise _TooLong("a cell's text is past its cap")
        if sign >= length:
            break
        if text.startswith("<!--", _offset(sign)):
            end = text.find("-->", _offset(sign + 4))
            at = length if end < 0 else end + 3
            continue
        end = _html_tag_end(text, sign + 1)
        tag = text[sign + 1 : end]
        at = end + 1
        closing = tag.startswith("/")
        name = _html_tag_name(tag[1:] if closing else tag)
        if name in _HTML_SKIPPED and not closing:
            stop = text.lower().find(f"</{name}", _offset(at))
            at = length if stop < 0 else stop
            continue
        _html_tag(walk, name, closing, tag)


def _html_tag_end(text: str, at: int) -> int:
    """Where a tag ends: the first `>` outside a quoted attribute value."""
    if not isinstance(text, str):
        raise TypeError("internal check: a page was not text")
    quote = ""
    while at < len(text):
        character = text[at]
        if quote:
            if character == quote:
                quote = ""
        elif character in ('"', "'"):
            quote = character
        elif character == ">":
            return at
        at += 1
    return len(text)


def _html_tag_name(tag: str) -> str:
    """A tag's element name, lower case."""
    if not isinstance(tag, str):
        raise TypeError("internal check: a tag was not text")
    cut = 0
    while cut < len(tag) and (tag[cut] in _NAME_CHARACTERS):
        cut += 1
    return tag[:cut].lower()


def _html_tag(walk: _HtmlWalk, name: str, closing: bool, tag: str) -> None:
    """One tag's part in the tables' reading."""
    if name == "table":
        if closing:
            if walk.depth == 1:
                _html_close_cell(walk)
            walk.depth = walk.depth - 1 if walk.depth else 0
        else:
            walk.depth += 1
            if walk.depth == 1:
                walk.tables += [[]]
                walk.row = 0
                walk.column = 0
                walk.taken = {}
                walk.total = 0
        return
    if walk.depth != 1:
        return
    if name == "tr":
        _html_close_cell(walk)
        if not closing:
            walk.row += 1
            walk.column = 0
            if walk.row > MAXIMUM_ROWS:
                raise _TooMany("rows past the last")
    elif name in ("td", "th"):
        if closing:
            _html_close_cell(walk)
        else:
            _html_open_cell(walk, tag)
    elif name in ("br", "p", "div", "li") and walk.in_cell:
        walk.text = walk.text + _LINE_BREAK
