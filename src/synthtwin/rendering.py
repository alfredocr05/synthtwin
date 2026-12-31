"""The two files a `generate` run leaves behind (plan P2-D10).

One command writes two artifacts, and they are two different kinds of
thing, so they are rendered by two functions here rather than by one:

* `twin_csv` turns the built twin into the exact bytes of the twin
  table. Its reader is a PROGRAM -- the researcher's own analysis code,
  or the profiler reading the twin back -- so nothing here may alter a
  cell for the sake of a screen. The byte rules are method G2 and are
  written out in `twin_csv`'s own docstring, because "CSV" is not one
  format and a rule left unstated is a rule two programs will disagree
  about.
* `report` turns the same run into the plain-language report. Its reader
  is a PERSON, so every column name, label and spelling in it goes
  through `parsing.visible` before it reaches the text -- a name out of
  somebody's table can carry an escape sequence, and a report is opened
  in a terminal as often as in an editor.

WHY THE REPORT SAYS THE SAME THINGS EVERY RUN. A twin is a file of
values that look like data and are not; whoever picks it up next may not
be the person who built it. So the report states, on every run and
whether or not anything went wrong: which seed built it; that the
columns were built one at a time and carry no structure between them;
that the rows were built one at a time and the description never said
what one row of the real table is; where the twin's values come from and
the one case in which a twin row can nonetheless equal a real one; that
all six files of a full run carry facts computed from real data; and
which cells common spreadsheet software will read as a formula. None of
those is conditional on anything, because a warning that appears only
sometimes is a warning nobody comes to expect.

WHAT IT MEASURES AND WHAT IT DOES NOT. Nothing here recomputes anything:
every number in this report is one the GENERATOR measured on the cells it
had just written, and this module puts words around it. Two kinds of
measurement arrive. A DEVIATION is a published fact the twin could not
meet, with the value achieved beside the value published. An
APPROXIMATION is a fact the contract never obliged the twin to meet
exactly -- an average, an interior rung of a ladder, the count of
different dates -- carrying its published value, the value the twin's own
cells hold, and the two ends of the bound method G12 fixes for it. Both
are printed in full, so no fact is approximate and unchecked.

What is still NOT here is a fidelity verdict: no claim that the twin is
good enough for a purpose, and no measure of anything the description
never published. A verdict of the second kind now exists and is a
different command's: `synthtwin validate` measures a written file
against the description and writes the quality report. This report
teaches that command rather than letting its own silence read as a pass,
and it passes no verdict of its own even so -- what it prints is what
the generator measured while writing the cells.

THE BOUNDARY THIS MODULE UPHOLDS (plan P2-D1). It reads the loaded
description and the built twin, and nothing else. It opens no file,
writes no file, and imports neither the table reader nor pandas, directly
or through anything it imports: `contract` reads one description file,
`generation` reads none at all, and `parsing` imports nothing outside
this package.

Imports here stay within the allowlist (plan D6.2): this module imports
`typing`, for the annotation of the twin's pieces (plan P4-D415), and
otherwise only from this package.
"""

import dataclasses
import typing

from synthtwin import chain_grades, contract, dialect, generation, parsing, roles

# -- the twin's bytes (method G2) -------------------------------------

# The three characters that decide whether a field has to be quoted, and
# the quote character itself. A field holding a comma would otherwise
# read as two fields; a field holding a line feed or a carriage return
# would otherwise read as two rows.
_QUOTE = '"'
_COMMA = ","
_NEWLINE = "\n"
_RETURN = "\r"

# The byte-order mark, written as an escape because a character nobody
# can see has no business sitting in source anybody has to read. A first
# column name beginning with it must be quoted whatever else it holds:
# written plainly it would begin the file with the mark's own bytes, and
# the reader that then opens the twin consumes them -- so the column
# would come back under a different name than the description publishes
# (plan P2-D10, method G2 exception 1).
_MARKER = "\ufeff"

# The characters that make common spreadsheet software read a cell as a
# formula rather than as text (plan P2-D10, residual R-P2-6). The twin
# is never altered to avoid them -- a published label has to be written
# as it was published, or the counts the twin exists to reproduce stop
# holding -- so they are counted and warned about instead.
_FORMULA_LEADERS = ("=", "+", "-", "@", "\t", "\r")

# -- the report's words -----------------------------------------------

_RULE = "=" * 66

# What each column holds, in words, keyed by the axis the generator
# dispatched on rather than by the role name (plan P2-D3). A reader of
# the report and a reader of the code are then looking at the same
# question.
_TYPE_WORDS = {
    "unknown": "no values at all",
    "numeric": "numbers this file format cannot hold",
    "constant": "one repeated value",
    "binary": "two possible values",
    "datetime": "dates or times",
    "count": "whole numbers that count things",
    "continuous": "measured numbers",
    "categorical": "a set of categories",
    "long_tail_labels": (
        "many different values, some of them repeated often enough to "
        "name"
    ),
    "code": "record numbers or codes (you named this column)",
    "text": "free text",
}

# What the description's own words for a stand-in decision mean. The
# codes are the profiler's; these are the same two decisions written for
# a person, and neither table holds a value of anybody's table.
#
# THE KEYS WERE WRONG AND SO NOTHING WAS TRANSLATED (review of the
# shipped reports, 2026-08-15). They read `missing` and `kept`, and the
# profiler's own words are `read_as_missing` and `kept_as_a_number`, so
# every lookup missed and an ordinary report printed the machine code:
# "-999 in 13 row(s): read_as_missing, because outlier_and_frequent",
# in a document whose whole promise is being written for a person, and
# beside a summary of the same profile saying it in English. The reason
# codes had no table here at all and now have the summary's own, word
# for word, so the two pages describing one decision cannot describe it
# differently. The suite holds both tables to the producer's constants,
# because a table keyed on a code nobody publishes fails silently --
# which is exactly how this survived.
_VERDICT_WORDS = {
    "read_as_missing": "counted as 'no value'",
    "kept_as_a_number": "kept as a number",
}
_REASON_WORDS = {
    "outlier_and_frequent": (
        "far outside the rest of the column, and in enough rows to be a "
        "convention rather than a reading"
    ),
    "not_an_outlier": (
        "inside the range the rest of the column covers, so it reads as "
        "an ordinary value"
    ),
    "too_rare": (
        "in too few rows to be a convention, and removing it would throw "
        "away a real reading"
    ),
    "too_few_other_values": (
        "there are too few other values in this column to judge it against"
    ),
    "kept_by_you": "you named it with --keep-value",
}


def _shown(value: object) -> str:
    """One value out of a description, safe to put into the report.

    Anything synthtwin did not write itself -- a column name, a label,
    an absent-value spelling, a sentence the profiler recorded -- goes
    through here first. Every character that instructs a display is
    shown as text, the line feed included, so a value cannot forge a
    line that reads as though synthtwin wrote it.
    """
    return parsing.visible(f"{value}")


def _joined(items: "list[str]") -> str:
    """Names in a row, separated by commas, without a text method.

    The offline policy accepts a text method only with arguments it has
    resolved, and a list built while the program runs is not one (plan
    D6.2), so the commas are put in by hand.
    """
    text = ""
    for item in items:
        text = item if not text else f"{text}, {item}"
    return text


def _needs_quoting(cell: str) -> "tuple[bool, bool]":
    """Whether ``cell`` must be quoted, and whether it holds a quote.

    Two answers from one walk of the cell, because the second decides
    whether the more expensive doubling step is needed at all: a field
    is quoted when it holds a comma, a quote character, a carriage
    return or a line feed, and only a field holding a quote character
    has to have anything rewritten inside it.
    """
    special = False
    quoted = False
    for character in cell:
        if character == _QUOTE:
            quoted = True
            special = True
        elif (
            character == _COMMA
            or character == _NEWLINE
            or character == _RETURN
        ):
            special = True
    return (special, quoted)


def _field(cell: str, always: bool) -> str:
    """One cell as it is written in the twin (method G2).

    ``always`` is the canonical exception: the first column name of a
    header row beginning with the byte-order mark is quoted whether or
    not anything else about it needs quoting.
    """
    special, quoted = _needs_quoting(cell)
    if not special and not always:
        return cell
    if not quoted:
        return f"{_QUOTE}{cell}{_QUOTE}"
    body = ""
    for character in cell:
        body = body + character
        if character == _QUOTE:
            body = body + _QUOTE
    return f"{_QUOTE}{body}{_QUOTE}"


def _begins_with_the_marker(cell: str) -> bool:
    """True when ``cell`` starts with the byte-order mark."""
    for character in cell:
        return character == _MARKER
    return False


def _line(cells: "tuple[str, ...]", header: bool) -> str:
    """One whole line of the twin, without its line ending.

    Two canonical exceptions to minimal quoting live here (method G2).
    The first: a header row whose first name begins with the byte-order
    mark has that name quoted. The second: a row of a ONE-column table
    whose only cell is absent is written as two quote characters rather
    than as nothing, because a line with nothing on it is not a row that
    any reader agrees about -- the shipped reader refuses it, since it
    cannot tell a record whose one value is missing from a blank line
    somebody left in the file, and the second reader drops it. Two quote
    characters read back as an empty cell, which is what an absent value
    is. The exception cannot arise with two or more columns: a row of
    absent cells is then written as commas, which is not an empty line.
    """
    if len(cells) == 1:
        one = cells[0]
        if not one:
            return f"{_QUOTE}{_QUOTE}"
    text = ""
    for place in range(len(cells)):
        if place:
            text = text + _COMMA
        always = header and place == 0 and _begins_with_the_marker(cells[place])
        text = text + _field(cells[place], always)
    return text


def twin_csv(twin: generation.Twin) -> str:
    """The twin table's exact text, ready to be written (method G2).

    Guarantees:

    - Inputs: one twin as `generation.generate` built it, and nothing
      else. No path, no file: everything this needs the twin already
      carries, the written form of its source table included.
    - Determinism: a fixed function of the twin. The same twin always
      gives the same text, character for character, on every platform:
      the line endings are in the text, so the caller writes it without
      translating any.
    - Errors raised: none. Every cell is text by the time it arrives
      here, and no rule below can fail on any text.
    - Boundary: nothing is read and nothing is written; this hands back
      the text and the caller decides what becomes of it.

    THE FORMAT IS THE SOURCE'S (owner ruling 2026-09-15, plan P4-D86).
    The twin is written the way the description records the real table
    was: its delimiter, its quoting per column and per kind of cell, its
    escaping, its line endings line by line, its byte-order mark, its
    last line ending or the lack of one, its blank lines, its preamble,
    its separator hint, its metadata rows, its header cells as written
    and its trailing delimiters (`dialect.twin_text`, which states the
    rules). An ordinary table -- a comma, UTF-8, line feeds, minimal
    quoting, a final line ending -- is written exactly as every twin was
    written before: fields separated by a comma, a field quoted when and
    only when it holds a comma, a quote character, a carriage return or
    a line feed, a quote character inside a quoted field written twice,
    and the two canonical exceptions -- a header row whose first name
    begins with the byte-order mark has that name quoted, and the one
    cell of a one-column row that holds nothing is written as two quote
    characters.

    The header row is written when the description says the column names
    came from the table's own file, and not written when it says
    synthtwin made them up; the columns are in the description's own
    order. The caller writes the text in the description's
    `source.encoding`.
    """
    return "".join(twin_csv_pieces(twin))


def twin_csv_pieces(twin: generation.Twin) -> "typing.Iterator[str]":
    """The twin table's exact text, in pieces, never made whole (plan P4-D415).

    Guarantees: the pieces joined in order are `twin_csv`'s text, for a
    twin `generation.generate` or `generation.generate_held` built, or
    one built by hand; the rows are read one at a time
    (`generation.twin_rows`), so a held twin never becomes text objects
    all at once. Determinism, errors and boundary as `twin_csv`'s.
    """
    form = twin.form
    if form is None:
        form = dialect.ordinary(len(twin.names), twin.n_rows, twin.write_header)
    return dialect.twin_pieces(
        twin.names, generation.twin_rows(twin), twin.write_header, form, twin.n_rows
    )


# -- the report (plan P2-D10, P2-D11) ---------------------------------


def _formula_hazard(twin: generation.Twin) -> "tuple[int, list[str]]":
    """How many cells a spreadsheet reads as a formula, and where.

    The header names are counted too when a header row is written: a
    column name beginning with one of those characters is a cell of the
    file like any other.
    """
    total = 0
    named: list[str] = []
    for place in range(generation.twin_width(twin)):
        hits = 0
        if twin.write_header:
            for leader in _FORMULA_LEADERS:
                if _first_character(twin.names[place]) == leader:
                    hits = hits + 1
        # A block of the column at a time (plan P4-D415).
        for block in generation.twin_column_blocks(twin, place):
            for cell in block:
                for leader in _FORMULA_LEADERS:
                    if _first_character(cell) == leader:
                        hits = hits + 1
        if hits:
            named += [f"'{_shown(twin.names[place])}'"]
        total = total + hits
    return (total, named)


def _leads_a_formula(twin: generation.Twin, place: int) -> bool:
    """Whether some data cell of column ``place`` begins as a formula does."""
    for block in generation.twin_column_blocks(twin, place):
        for cell in block:
            if _first_character(cell) in _FORMULA_LEADERS:
                return True
    return False


def _first_character(cell: str) -> str:
    """The first character of ``cell``, or nothing when it is empty."""
    for character in cell:
        return character
    return ""


def _seed_lines(twin: generation.Twin) -> "list[str]":
    """The seed, and what running the command again does."""
    return [
        f"Seed: {twin.seed}.",
        "Run the command again on the same description, with the same seed",
        "and the same version of synthtwin, and you get this twin again,",
        "byte for byte. A different seed gives a different twin that follows",
        "the description just as closely -- neither of them is the more",
        "correct one.",
    ]


def _header_lines(profile: contract.Profile) -> "list[str]":
    """Which header the twin was given, and what that name is worth.

    The second half is required rather than a nicety (plan P2-D6). The
    profiler can take a first row AS names by convention, because nothing
    in the file settled the question; a report that said only "the names
    were written" would hide a warning the description carries, and the
    person would develop against a twin whose first record is missing.
    """
    source = profile.source
    if source.header_source == "file":
        lines = [
            "The twin's first line holds the column names, because the",
            "description says your table's own file supplied them.",
        ]
    else:
        lines = [
            "The twin has no line of column names, because the description",
            "says the names were made up (column_1, column_2, and so on).",
            "The names are in the description, and the twin's columns are",
            "in the same order. The description gives the reason in these",
            f"words: {_shown(source.header_evidence)}",
        ]
    if source.header_by_convention:
        lines += [
            "",
            "Those names were ASSUMED to be names. Nothing in your table",
            "settled the question, so what the twin carries as column names",
            "may in fact be your table's first record -- and if it is, that",
            "record is missing from every count the description holds and",
            "from the twin. The description records the reason in these",
            f"words: {_shown(source.header_evidence)}",
            "If that first row was data, describe the table again with",
            "'--first-row data' and build the twin from the new description.",
        ]
    return lines


def _encoding_lines(profile: contract.Profile) -> "list[str]":
    """How the real file was read, and the form the twin is written in.

    THE TWIN IS WRITTEN THE WAY THE TABLE WAS (owner ruling 2026-09-15,
    plan P4-D86), so this paragraph states that form rather than a fixed
    one, and names the three places the twin cannot follow its table:
    the text of the lines before the names, which is published at no
    smallest group at all, quoting the table did in no single way, and a
    line ending pattern it reproduces only where the description placed
    it.
    """
    source = profile.source
    form = source.dialect
    mark = "with" if form.byte_order_mark else "without"
    spaced = ", each followed by one space" if form.initial_space else ""
    if form.line_endings_spread:
        endings = "line endings of several kinds"
    elif not form.line_endings:
        endings = "no line endings"
    elif len(form.line_endings) == 1:
        endings = f"{dialect.ENDING_WORDS[form.line_endings[0].ending]} endings"
    else:
        endings = "line endings changing where your table's change"
    last = (
        "a line ending after the last line"
        if form.final_line_ending
        else "no line ending after the last line"
    )
    lines = [
        "The twin is written the way the description records your table",
        "was: "
        f"{dialect.ENCODING_WORDS[source.encoding]}, {mark} a byte-order mark;",
        f"fields separated by {dialect.DELIMITER_WORDS[form.delimiter]}{spaced};",
        f"{endings}, and {last}. Quoting, blank lines, the",
        "lines before the column names and the order of the rows follow",
        "your table too.",
    ]
    if form.preamble_withheld:
        lines += [
            "The lines your table has before its column names are written",
            "as stand-ins: none of their text is published, at any",
            "smallest group, and the twin holds a neutral line of the",
            "same shape in each one's place.",
        ]
    if form.line_endings_spread:
        lines += [
            f"Your table's line endings change kind more than "
            f"{dialect.MAXIMUM_ENDING_RUNS} times, so",
            "the description records how many lines end each way, and the",
            "twin ends as many lines each way with the rarer endings spread",
            "evenly, not on the lines where your table has them.",
        ]
    if form.blank_lines_spread is not None:
        lines += [
            f"Your table has blank lines in more than "
            f"{dialect.MAXIMUM_BLANK_PLACES} places, so the",
            "description records how many there are and where the first and",
            "last stand, and the twin spreads as many evenly between those",
            "two places, not in every place your table has them.",
        ]
    # WHERE THE RECORDS HOLDING NOTHING STAND IS AN APPROXIMATION, AND
    # THE REPORT SAYS SO (review item CODEX-13). The description
    # publishes how many such records lead the table, stand inside it
    # and follow it, and never WHICH rows they are (the published order,
    # `row_order`, is read without such records and places none of
    # them): a row of a real table holding nothing is a fact about that
    # row. So the twin
    # spreads the interior ones evenly, and until this sentence nothing
    # said it had -- measured on a table whose one empty record stood
    # at row 7 and whose twin held it at row 60.
    if form.empty_rows_interior:
        lines += [
            f"Your table holds {form.empty_rows_interior} record(s) with "
            f"nothing in them",
            "between its records. The twin holds as many, spread evenly",
            "through it, and not in the rows yours has them: which rows",
            "those are is a fact about your own rows, so it is not",
            "published and the twin cannot follow it.",
        ]
    mixed = 0
    for column in form.columns:
        if dialect.QUOTE_MIXED in column.quoting:
            mixed = mixed + 1
    if mixed:
        lines += [
            f"Your table quoted the cells of {mixed} column(s) in no single",
            "way; the twin quotes those cells only where a reader needs it.",
        ]
    # THE HEADER AND THE ROWS UNDER IT ARE COUNTED HERE TOO (review item
    # CODEX-14). This walked the DATA columns alone, so a header written
    # `"record_id",arm` -- quoted in no single way -- was published as
    # `mixed`, written bare into the twin, and reported nowhere, while
    # the page above claimed the twin's quoting follows the source.
    if form.header_quoting == dialect.QUOTE_MIXED:
        lines += [
            "Your table quoted the cells of its HEADER row in no single",
            "way; the twin quotes each name only where a reader needs it,",
            "so the header line's quoting is not the one your table has.",
        ]
    if form.header_rows and form.header_rows_quoting == dialect.QUOTE_MIXED:
        lines += [
            "Your table quoted the rows describing the columns in no",
            "single way; the twin quotes those cells only where a reader",
            "needs it.",
        ]
    if source.used_fallback_encoding:
        return lines + [
            "The description records that your table was not readable as",
            f"UTF-8 and was read as {dialect.ENCODING_WORDS[source.encoding]},",
            "so any accented letter in a published label reached the twin",
            "through that reading, and is written back in it.",
        ]
    return lines + [
        (
            f"The description records that your table was read as "
            f"{dialect.ENCODING_WORDS[source.encoding]} "
            f"(encoding: {_shown(source.encoding)})."
        ),
    ]


def _workbook_lines(profile: contract.Profile) -> "list[str]":
    """What the twin of a workbook writes where the table's own could not be.

    SAID ONLY FOR A WORKBOOK, so a delimited table's report keeps its
    bytes. Two things a person who reads the twin by hand meets first:

    WHICH NAME THE TABLE'S SHEET IS WRITTEN UNDER (plan P4-D188). A
    sheet's name is published only where it is one synthtwin can rebuild
    from its own vocabulary (`dialect.sheet_name_published`); the twin
    writes a published name as published and a withheld one under the
    neutral name `dialect.twin_sheet_names` gives it. The report used to
    say neither, so `read_excel(sheet_name="Visits")` failed on a twin
    whose sheet was `Sheet1` with nothing on the page saying why.

    WHICH VALUES WERE STORED AS TEXT (plan P4-D187). A column holding
    figures some of which the table stored as text publishes both counts
    and one distribution; the twin writes the text count spread evenly
    over the column, and which values were the text ones is not
    published. Said where more of the column's values read as numbers
    (`n_numeric`) than its cells stored as numbers.
    """
    form = profile.source.workbook
    if form is None:
        return []
    names = dialect.twin_sheet_names(form.sheet_names)
    position = form.sheet_position
    lines = ["", "The twin is written as a workbook, as your table was."]
    if 1 <= position <= len(names):
        written = names[position - 1]
        published = form.sheet_names[position - 1]
        if published is not None:
            lines += [
                f"The sheet holding your table is written under its own "
                f"name, {_shown(written)},",
                "because the description publishes that name, so code that",
                "names the sheet finds it in the twin.",
            ]
        else:
            lines += [
                f"The sheet holding your table is written under the name "
                f"{_shown(written)}.",
                "Its own name is withheld from the description, because a",
                "sheet's name can be somebody's name, so code that names the",
                "sheet by the name your table gives it will not find it in",
                "the twin; name it by its position or by the name above.",
            ]
    others = 0
    for place in range(len(form.sheet_names)):
        if place + 1 != position and form.sheet_names[place] is None:
            others = others + 1
    if others:
        lines += [
            f"{others} other sheet name(s) are withheld the same way, and",
            "the twin writes those sheets under neutral names too.",
        ]
    for place in range(len(profile.columns)):
        column = profile.columns[place]
        if place >= len(form.columns):
            break
        census = form.columns[place].cell_classes
        texts = _published_class(census, dialect.SHEET_CELL_TEXT)
        numbers = _published_class(census, dialect.SHEET_CELL_NUMBER)
        # Only where some of the text cells hold figures: more of the
        # column's values read as numbers than the cells stored as ones.
        if texts <= 0 or numbers <= 0 or column.n_numeric <= numbers:
            continue
        lines += [
            f"'{_shown(column.name)}' stores {texts} of its values as text "
            f"and {numbers} as numbers,",
            "and some of those stored as text are figures, as in your",
            "table. The description does not say which values were stored",
            "which way, so the twin spreads the text cells evenly over the",
            "column: code that keeps only the cells stored as numbers, or",
            "only those stored as text, picks out different values here",
            "than on your table.",
        ]
    return lines


def _published_class(census: "dict[str, int | None]", kind: str) -> int:
    """A class's published count, or nought where withheld or absent."""
    if kind not in census:
        return 0
    found = census[kind]
    return found if isinstance(found, int) else 0


# THE SHARED SECTION'S HEADING ON A TWIN OF A DESCRIPTION THAT CARRIES A
# CHAIN (lane CHON, plan P4-D464; LANE ST RULINGS 2 (5), LANE CHON RULINGS 1
# (8): the words are this lane's; lane CHc may refine them with the claim
# text): ST's block, then paragraphs 2 and 3, which hold of every twin;
# no longer than the section's rule, and never the block's own first words
# ("What you can analyse on this twin"), which its item 1 says.
CHAINED_HEADING = "BETWEEN COLUMNS, AND TWO THINGS TRUE OF EVERY TWIN"


def _independence_lines(grain: bool = False) -> "list[str]":
    """What the twin carries between columns and across a person's rows, stated in every report.

    Three paragraphs (plan P2-D11, residual R-P2-3, restated by lane DOCS
    once the inside record and the patient layer shipped): 1, what a
    column built from the description alone carries between columns --
    nothing -- and where the relations between columns come from instead
    (the inside record; a twin drawn from it says so at the top of the
    report, `cli._inside_report_head`); 2, what the twin carries across
    one person's rows, which depends on whether the description names
    the person (``grain``: the description publishes the patient layer,
    `contract.RelationshipManifest.grain`); 3, that numbers on the twin
    are not results. On a twin of a switched description the chain's
    block takes paragraph 1's place (`report`).

    The load-bearing words are the ones the charter, `README.md`,
    `SECURITY.md`, the package docstring, the command's status screen,
    the profiler's summary and the quality report use -- the relations
    between columns come from the inside record, a twin built from the
    description alone carries none beyond what the description
    publishes, a drawn date has the day of the month made up, and any
    effect the twin shows is checked on the real table -- and
    `tests/test_claim_inventory.py` holds every one of those surfaces to
    them. A reader who believes the twin carries more than it does gets a
    number, not an error; one told it carries less never runs the
    analysis the twin was built for.

    Guarantees: a fixed function of ``grain``; no I/O; raises nothing.
    """
    first = [
        "1. BETWEEN COLUMNS. This description publishes nothing between",
        "   columns, so a column built from the description alone carries",
        "   no relation to any other column: not a taller person weighing",
        "   more, not a later date costing more, not a code that only ever",
        "   appears beside one region, not two columns left empty in the",
        "   same rows. The relations between columns come from the inside",
        "   record, a model of your table that 'synthtwin profile' fits on",
        "   the computer that holds it and keeps there; a twin drawn from",
        "   it says so at the top of this report and names the columns",
        "   drawn. Analysis code developed on the twin is meant to run",
        "   unchanged on your table, and nothing here guarantees that it",
        "   will: a step that depends on more than the twin holds, such",
        "   as a cut into quartiles, can succeed on the twin and fail on",
        "   your table. A number computed from two columns built from the",
        "   description alone means nothing about your table.",
        "",
    ]
    if grain:
        rows = [
            "2. EACH PERSON'S ROWS. Your description names the person each",
            "   row is about. The twin's persons have as many rows each as",
            "   your table's persons do, in the same proportions, and in",
            "   order; where the twin was drawn from the inside record, each",
            "   person's dates also run as one timeline, a date keeping the",
            "   real month, weekday and time of day with the day of the",
            "   month made up. Each person's repeated readings keep only part",
            "   of that person's own level and slope, so a patient's variance",
            "   in a mixed model, the correlation of one person's readings and",
            "   one patient's repeated events come out weaker on the twin than",
            "   on your table. Anything else about groups of rows -- per",
            "   visit, per site -- is not carried: check on your table any",
            "   finding about persons that the twin shows.",
            "",
        ]
    else:
        rows = [
            "2. EVERY ROW WAS BUILT ON ITS OWN, because your description",
            "   names no person who stands on several rows, so it never says",
            "   what one row of your table is. Where you named an",
            "   IDENTIFIER column, the twin does repeat its identities in the",
            "   same pattern yours does -- how many of them appear once,",
            "   twice or eight times is a published fact of that column and",
            "   the twin holds it. What carries nothing further is WHICH",
            "   identity gets which count, and which rows share one: the rows",
            "   of a subject in the twin hold unrelated dates, readings and",
            "   outcomes. So anything that groups rows -- an average per",
            "   person, a repeated-measures model, the number of visits one",
            "   person had -- behaves differently on the twin than it will on",
            "   your table, and a twin of a repeated-measures table",
            "   misdescribes the subject-level truth. Where one person stands",
            "   on several rows, name that column with --person and describe",
            "   the table again.",
            "",
        ]
    return first + rows + [
        "3. NUMBERS COMPUTED ON THE TWIN ARE NOT RESEARCH RESULTS. Develop",
        "   your analysis on the twin, then run the finished analysis on",
        "   your real table, inside the environment that holds it.",
    ]


# THE TWIN CAN SHOW A RELATIONSHIP THE TABLE DOES NOT HAVE (lane CHON's
# repair 1, LANE CHON RULINGS 6 (1)(B); P4-D464): paragraph 3 says it on a
# twin whose description carries a chain; every other twin keeps paragraph
# 3 word for word. ITS FIGURES ARE LANE CHG'S, as this comment asked once
# that lane landed (batch 4u's outside review, item 8): plan P4-D492 and
# P4-D464's amendment of 2026-11-11, restated 2026-11-13 at the lane's
# repair 1 from the stamps of `K-BC-03`, measured on invented tables at
# 20,000 rows through the commands a person types, the grouping gate on:
# on a table whose columns are unrelated a median of 7.6 and a largest of
# 9.5 per cent of its 105 pairs called related over nine twins (2.9 on a
# fresh sample); on the battery's cohorts 15.0, 14.0 and 16.1 per cent of
# the effects that are not significant come out significant (10.0, 9.9 and
# 10.6 on a fresh sample). The figures before the gate were one pair in
# seven and 17 in 100 (9 on a fresh sample).
_INVENTED_RELATIONSHIPS = [
    "   The twin can also show a relationship your table does not have:",
    "   measured on invented tables where the columns are unrelated,",
    "   about one pair of columns in thirteen tests as related on the",
    "   twin, one in ten at the most (about one in thirty-five on a",
    "   fresh sample of the same patients), and on invented cohorts",
    "   about 14 to 16 in 100 of the effects that are not significant",
    "   come out significant on the twin (about 10 on a fresh sample).",
    "   Use the twin to develop your code and to see effects that are",
    "   really there: check on your table any effect the twin shows,",
    "   and never read a negative finding from the twin.",
]


def _between_columns_lines(profile: contract.Profile, twin: generation.Twin) -> "list[str]":
    """THE SHARED REPORT'S BLOCK, on a twin of a switched description only (lane ST, plan P4-D458; contract 4.6b.8).

    Under the heading `chain_grades.HEADING`, one line for each analysis
    family F1 to F10 in its STRUCTURAL grade (`chain_grades`), one line
    for each pair with the word the description's `words` holds, read and
    never recomputed, a family this twin dealt against a moved target
    graded `A` and named "moved in this twin" on its pairs, and 4.6b.13's
    line on describing each table once. Nothing else: no estimate, rate,
    gap, precision, sample size, judged word or reason a pair was left
    out. On a twin of a switched description that publishes no chain, the
    block grades every family between columns `N` and gives no reason. On
    a twin of any other description it is empty, and the independence
    paragraph stands word for word.
    """
    relationships = profile.relationships
    # ...F10 naming each column of dates whose twin writes record numbers
    # (Codex's review of batch 4q, item 3), from the description's own facts.
    not_dates = _not_date_twins(profile)
    if not relationships.ladder:
        if not relationships.switched:
            return []
        # A description made with the switch whose chain is off: the
        # block, every family between columns graded N, and no reason.
        off = ["1. " + chain_grades.HEADING]
        off += [f"{code} {name}: {grade}." for code, name, grade in chain_grades.off_grades(not_dates)]
        return off + [chain_grades.ONCE_LINE, ""]
    words = relationships.words
    pinned = any(word == "pinned" for _first, _second, word in words)
    moved_children = {deviation.column for deviation in twin.deviations if deviation.fact == "chain"}
    # A family moved in this twin downgrades the family lines too, before
    # they are written (LANE ST RULINGS 5 (3), Codex's item 6).
    moved_named = tuple(_shown(family.child) for family in relationships.chain if family.child in moved_children)
    lines = ["1. " + chain_grades.HEADING]
    for code, name, grade in chain_grades.family_grades(pinned, False, moved_named, not_dates):
        lines += [f"{code} {name}: {grade}."]
    moved_pairs: "set[tuple[str, str]]" = set()
    for family in relationships.chain:
        if family.child not in moved_children:
            continue
        members = [family.child] + [name for name, _level in family.parents]
        for first in members:
            for second in members:
                if first != second:
                    moved_pairs |= {(first, second)}
    lines += [chain_grades.PAIRS_HEADING]
    for first, second, word in words:
        said = word
        if (first, second) in moved_pairs:
            said = f"{word}; {chain_grades.MOVED}, so A (approximate) here"
        lines += [f"   {_shown(first)} and {_shown(second)}: {said}"]
    if relationships.set_aside:
        # The columns the size guard's degraded chain is not drawn over
        # (lane CHON, plan P4-D464), named as the description lists them.
        named = ""
        for name in relationships.set_aside:
            named += (", " if named else "") + _shown(name)
        lines += [f"{chain_grades.SET_ASIDE}: {named}."]
    lines += [chain_grades.ONCE_LINE, ""]
    return lines


def _not_date_twins(profile: contract.Profile) -> "tuple[str, ...]":
    """The columns whose twin writes record numbers where the table holds dates, shown (`chain_grades.NOT_DATES`).

    Each column held as an identifier whose twin writes the made-up values
    of some date layout of it as record numbers, from the description's own
    facts (`generation.dates_written_as_record_numbers`: its published
    `made_up_years` holding no run of a kind of year a date layout or its
    grain's reading writes), as the private report reads the description it
    wrote (Codex's review of batch 4q, item 3).
    """
    named: "list[str]" = []
    for column in profile.columns:
        facts = column.facts
        if not isinstance(facts, contract.IdentifierFacts):
            continue
        grain = column.time_grain
        if generation.dates_written_as_record_numbers(
            list(facts.layout_forms),
            facts.made_up_years,
            grain.reading.kind if grain is not None else None,
            grain.reading.member if grain is not None else "",
        ):
            named += [_shown(column.name)]
    return tuple(named)


def _invented_columns(profile: contract.Profile) -> "frozenset[str]":
    """The columns whose every value the twin made up (contract 6.10).

    Three roles publish no value of the table anywhere in their block --
    record numbers, free text, and numbers too large to hold -- and so
    does any column declared a record number, whatever its role. A cell
    of one of those columns was invented by synthtwin; a cell of any
    other MAY be a value the description published. The report needs
    the difference because it tells the reader two different things
    about a spreadsheet hazard, and saying the wrong one is a lie about
    where the cell came from.
    """
    made_up: list[str] = []
    for column in profile.columns:
        if column.structural_role == "identifier" or column.role in (
            "free_text",
            "numeric_unrepresentable",
        ):
            made_up += [column.name]
    return frozenset(made_up)


# THE THREE INVENTION CLASSES (plan P4-D2) live in `roles` (lane S5a,
# plan P4-D437), so `validate`'s result reads the one rule this report
# reads; these names are that rule's.
_MADE_UP_NOTHING = roles.MADE_UP_NOTHING
_MADE_UP_EVERYTHING = roles.MADE_UP_EVERYTHING
_MADE_UP_HELD_BACK = roles.MADE_UP_HELD_BACK
_MADE_UP_UNCARRIED = roles.MADE_UP_UNCARRIED
_held_back_cells = roles.held_back_cells
_made_up_class = roles.made_up_class
_uncarried_cells = roles.uncarried_cells


def _made_up_lines(
    column: contract.ColumnBlock, floor: int, from_the_record: bool = False, unit: str = "rows"
) -> "list[str]":
    """What this column's twin cells are, said once and unconditionally.

    Plan P4-D2 item 1. Before this section existed the only place a
    report said a cell was invented was inside the spreadsheet warning,
    and only when a cell there began with a formula character -- so a
    reader of an ordinary free-text column met a twin full of made-up
    text and no sentence anywhere saying so. The sentence is now a
    property of the CLASS, not of what the cells happen to look like.

    ``from_the_record``: the inside record wrote this column's held-back
    cells again in the real column's own forms (`generation.INSIDE_TEXT_NOTE`),
    and they can then be the table's own rarer values -- never said made
    up (lane FIX-A: measured, a diagnosis one patient holds stood in 20
    twin cells while this sentence called them "neutral stand-ins").
    ``unit`` is what the smallest group was counted in -- `patients` where
    the description names a person column, else `rows` (lane FIX-A, the
    seventh outside review's item 5: a diagnosis five patients hold on 100
    rows was said held back as fewer than 11 rows share).
    """
    made_up = _made_up_class(column)
    # WHAT THESE SENTENCES MAY NOT SAY (review item P4-C1-F1). An
    # earlier wording had the invented cells "meet its counts, lengths
    # and shapes" -- an achievement claim, and one this same page can
    # contradict two sections higher up, because a twin does not always
    # meet every published fact and the deviation list is where it says
    # so. A column of record numbers whose length range cannot supply
    # the distinct values it owes is the standing example: three
    # distinctness facts are reported missed there, by the owner's own
    # ruling. So the sentences below say what the cells were built to
    # meet, never what they met, and send the reader to the section that
    # answers the second question.
    if made_up == _MADE_UP_EVERYTHING:
        return [
            (
                f"  synthtwin MADE UP all {column.n_present} of this "
                f"column's present value(s)."
            ),
            "  They were built to meet the facts your description",
            "  publishes and nothing else; the sections above name every",
            "  such fact the twin could not meet. A number you compute",
            "  from these cells describes synthtwin's invention and says",
            "  nothing about your table.",
            # ...AND A MADE-UP VALUE CAN COINCIDE WITH A REAL ONE (plan
            # P4-D244, the final review of 2026-09-18). synthtwin never
            # reads your table, so it cannot avoid drawing a value your
            # table also holds: measured, 40 of 2,000 made-up subject
            # numbers of a five-figure layout were numbers the real
            # column held, at each of two seeds, which is the chance
            # rate. No row of the twin is a row of your table and every
            # other field of those rows differs -- but a reader who sees
            # a familiar record number beside invented cells has to be
            # told what it is, or the sentence above reads as a promise
            # this one keeps.
            "  A made-up value can be one your table also holds by",
            "  chance: synthtwin never reads your table, so it cannot",
            "  avoid drawing one. A value here is never evidence that a",
            "  row of this twin belongs to whoever holds it in yours.",
        ]
    if made_up == _MADE_UP_HELD_BACK:
        facts = column.facts
        if not isinstance(facts, contract.LabelFacts):
            return []
        held = _held_back_cells(facts)
        if from_the_record:
            return [
                (
                    f"  synthtwin wrote {held} of this column's "
                    f"{column.n_present} present value(s) from the record"
                ),
                (
                    f"  kept on this computer: the labels and spellings fewer than {floor} {unit}"
                ),
                "  share are not in your description, so the record wrote those",
                "  cells again in your column's own forms, and they can be your",
                (
                    f"  table's own rarer values. The other {column.n_present - held} are "
                    f"value(s) your"
                ),
                "  description publishes.",
            ]
        return [
            (
                f"  synthtwin MADE UP {held} of this column's "
                f"{column.n_present} present value(s):"
            ),
            (
                f"  the labels and spellings fewer than {floor} {unit} share "
                f"are not in"
            ),
            "  your description, so the twin carries neutral stand-ins at",
            (
                f"  their counts instead. The other "
                f"{column.n_present - held} are value(s) your"
            ),
            "  description publishes. A number you compute from the",
            "  made-up cells describes synthtwin's invention and says",
            "  nothing about your table.",
        ]
    if made_up == _MADE_UP_UNCARRIED:
        uncarried = _uncarried_cells(column)
        return [
            (
                f"  synthtwin MADE UP {uncarried} of this column's "
                f"{column.n_present} present value(s):"
            ),
            "  your description counts those cells but carries no value",
            "  for them, so the twin writes counted stand-ins in their",
            (
                f"  place. The other {column.n_present - uncarried} were "
                f"built from the facts your"
            ),
            "  description publishes. A number you compute from the",
            "  made-up cells describes synthtwin's invention and says",
            "  nothing about your table.",
        ]
    return []


def _written_from_the_record(outcome: "generation.ColumnOutcome") -> bool:
    """Whether the inside record wrote this column's held-back cells again in the real column's own forms (lane FIX-A)."""
    return any(
        held.subject == generation.INSIDE_DRAWN_SUBJECT and held.note == generation.INSIDE_TEXT_NOTE
        for held in outcome.remarks
    )


def _made_up_totals(profile: contract.Profile) -> "tuple[int, int]":
    """How many columns are invented outright, and how many in part (a twin of the description alone)."""
    whole, part, _again = _made_up_counts(profile)
    return whole, part


def _made_up_counts(
    profile: contract.Profile, twin: "generation.Twin | None" = None
) -> "tuple[int, int, int]":
    """How many columns are invented outright, how many in part, and how many hold cells the record wrote again.

    A column whose held-back cells the inside record wrote again in the
    real column's own forms (`_written_from_the_record`) is counted apart
    and never as made up (the landing of 40f, after lane FIX-A's decision
    1: they can be the table's own rarer values). Without ``twin`` -- a
    twin of the description alone -- the third count is 0 and the first
    two are what they were.
    """
    whole = 0
    part = 0
    again = 0
    for place in range(len(profile.columns)):
        made_up = _made_up_class(profile.columns[place])
        if made_up == _MADE_UP_EVERYTHING:
            whole = whole + 1
        elif made_up == _MADE_UP_HELD_BACK and twin is not None and _written_from_the_record(twin.outcomes[place]):
            again = again + 1
        elif made_up in (_MADE_UP_HELD_BACK, _MADE_UP_UNCARRIED):
            part = part + 1
    return whole, part, again


def made_up_warning(profile: contract.Profile, twin: "generation.Twin | None" = None) -> str:
    """The one screen line naming what this twin invented (P4-D2 item 2).

    Guarantees:

    - Inputs: a loaded description; no file, no table, no clock.
    - Determinism: a fixed function of the description.
    - Errors raised: none.
    - Boundary: names counts and no value of any column, so it is safe
      on every surface the report itself is safe on.

    It counts BOTH kinds. A line that counted only the columns invented
    outright would read "0 of 1" over a twin whose one column carries
    invented labels, which is the shape of sentence this phase exists to
    remove.
    """
    whole, part, again = _made_up_counts(profile, twin)
    total = len(profile.columns)
    # ...AND THE CELLS THE RECORD WROTE AGAIN, NEVER COUNTED AS MADE UP (the landing
    # of 40f, after lane FIX-A's decision 1); said only where there are some, so a
    # twin of the description alone keeps its line word for word.
    written_again = (
        f" In {again} more column(s) the record kept on this computer wrote again, in "
        f"your column's own forms, the cells your description does not publish: "
        f"they can be your table's own rarer values."
        if again
        else ""
    )
    return (
        f"{whole} of this twin's {total} column(s) hold nothing but values "
        f"synthtwin made up, and {part} more column(s) hold some made-up "
        f"cells beside values your description publishes.{written_again} The report says "
        f"which, and how many, column by column."
    )


def _formula_lines(
    profile: contract.Profile, twin: generation.Twin
) -> "list[str]":
    """The spreadsheet warning, which appears whatever the count is.

    The hazard is counted and the columns are named, and the twin is
    NOT altered: a published label has to be written as the description
    publishes it, or the counts the twin exists to reproduce stop
    holding (plan P2-D10, residual R-P2-6). Quoting is not offered as
    protection, because it is not protection: the quoting belongs to the
    file format and the spreadsheet strips it before it decides what the
    cell is.

    AND IT SAYS WHICH KIND OF CELL EACH COLUMN HOLDS (owner decision 9,
    2026-08-13). This paragraph used to tell every reader that a
    hazardous cell was a value their description published, which is
    false for a column that publishes no values at all: there the cell
    was INVENTED. Both facts are worth a sentence, and neither is worth
    a sentence that says the other.

    AND THE NECESSITY IS NOT CLAIMED OF EVERY SUCH CELL, in this
    docstring any more than in the paragraph it describes (review round
    4's standing owner item). This said the invented cell "opens with a
    sign because the description's own counts leave no other spelling
    of that width -- which is itself the proof that the real column held
    such values", flatly, of every one of them. That holds only WHERE
    the counts leave no other spelling, and synthtwin does not always
    reach for the fewest such cells it could: where a twin carries more
    of them than the description forced, the extra ones are a limit of
    synthtwin and prove nothing about the real column. The lines below
    say exactly that to the reader, and a private docstring that says
    otherwise is the same false sentence with a smaller audience.
    """
    total, named = _formula_hazard(twin)
    made_up = _invented_columns(profile)
    # A HAZARDOUS HEADER IS NOT AN INVENTED CELL (review item P3-C5-F8).
    # The count above takes the header row's names beside the data,
    # because a name is a cell of the file like any other -- but a name
    # came from the description, and calling it made-up would be the
    # same class of false sentence this paragraph was rewritten to
    # remove. So the invented list is built from DATA cells only, and a
    # column whose only hazard is its name is left out of it.
    invented: list[str] = []
    for place in range(generation.twin_width(twin)):
        name = twin.names[place]
        if name not in made_up:
            continue
        if _leads_a_formula(twin, place):
            invented += [f"'{_shown(name)}'"]
    lines = [
        "Common spreadsheet software reads a cell that begins with  =  +  -",
        "@  a tab or a carriage return as a formula rather than as text,",
        "and works out something of its own instead of showing you the",
        "value. Some spreadsheets can be made to reach other files or other",
        "programs that way.",
        "",
    ]
    if total:
        lines += [
            f"This twin has {total} such cell(s), in these columns:",
            f"  {_joined(named)}",
        ]
        touched = [one for one in named if one in invented]
        if touched:
            lines += [
                "",
                "Some of those cells synthtwin MADE UP, in these columns:",
                f"  {_joined(touched)}",
                "Those columns publish no value of your table, so every",
                "value in them is invented. Where your description's own",
                "counts leave no other way to spell a value of that width,",
                "that is also how you know your real column held values",
                "written the same way. It is not so for every one of these",
                "cells: synthtwin does not always reach for the fewest it",
                "could, and this report cannot tell you which cell is",
                "which. The paragraph below says what that means.",
            ]
    else:
        lines += [
            "No cell of this twin begins with one of those characters, and",
            "no twin is checked for it only when somebody suspects it, so",
            "the count is printed either way.",
        ]
    return lines + [
        "",
        "synthtwin does not change those cells, and there is no spelling",
        "that would make a spreadsheet read them as text. Where the value",
        "is one your description published, it has to be written exactly",
        "as published or the counts the twin exists to reproduce stop",
        "holding. Where synthtwin invented it, it reached for that shape",
        "to meet a count your description states. Where those counts",
        "leave no other spelling of that width, your own table held",
        "values written that way -- that is what the count says. But",
        "synthtwin does not always reach for the fewest such cells it",
        "could: where a twin carries more of them than the description",
        "forced, that is a limit of synthtwin and is written down in its",
        "plan, not something your table asked for.",
        "",
        "Quotation marks around a cell are NOT protection: they belong to",
        "the file format, and a spreadsheet removes them before it decides",
        "what the cell is.",
        "",
        "What to do: open the twin with the program that will use it --",
        "your analysis code -- or with a spreadsheet's 'import as text'",
        "route, rather than by double-clicking the file. And if this",
        "matters to your work, it is worth settling in your real table",
        "rather than working around it here: values written that way",
        "behave the same way there, which is why the twin has them at",
        "all.",
    ]


def _deviation_lines(twin: generation.Twin) -> "list[str]":
    """Every published fact the twin could not meet, achieved and published.

    The list is the generator's own measurement, in its own column
    order; nothing is added to it here and nothing is left out of it
    here. Where it is empty, the report says what that does and does not
    mean, because "nothing to report" is a claim in its own right.
    """
    lines = [
        "The description publishes facts about your real table, and the",
        "twin was built to hold every one of them. Where one of them could",
        "not be held exactly, it is named here with the value the twin",
        "actually holds beside the value the description publishes.",
        "",
    ]
    if not twin.deviations:
        lines += [
            "Nothing was given up in this run: every published fact this",
            "method reproduces exactly was reproduced exactly.",
            "",
        ]
    # A TWIN CAN MEET EVERY FACT AND STILL HOLD SOMETHING WORTH KNOWING
    # (P4-G2-R4-F1), and this section is the wrong place to describe it
    # -- these are not missed facts. So it is pointed at, not restated.
    if twin.remarks:
        lines += [
            "Separately from anything above: this twin holds something a",
            f"reader should know about in {len(twin.remarks)} case(s), "
            f"where no",
            "published fact was missed to produce it. Each one is named in",
            "its own column's block further down, under 'What the twin",
            "holds'.",
            "",
        ]
    for deviation in twin.deviations:
        lines += [
            f"'{_shown(deviation.column)}' -- {_shown(deviation.fact)}",
            f"  the description says: {_shown(deviation.published)}",
            f"  the twin holds:       {_shown(deviation.achieved)}",
            f"  what that means:      {_shown(deviation.note)}",
            "",
        ]
    # WHAT THE LADDER PUBLISHES IS NOT NINE STEPS BETWEEN TWO ENDS ANY
    # MORE (stage 3; review of 2026-09-23, finding 7). This paragraph
    # said "the nine steps between its smallest and its largest value"
    # and then that every one of them was measured. Measured on 100
    # readings 0.125 to 99.125: the description publishes three rungs and
    # withholds both ends and six of the nine, so the sentence named six
    # measurements that were never made and two values never published.
    # It now names what a run actually measures: the rungs the
    # description carries, and each tail's distances from its boundary.
    return lines + [
        "Some facts are approximate by construction and are not listed",
        "here, because being approximate is not the same as being given",
        "up. A column's average, its spread, the shape of its values,",
        "every rung of its ladder the description publishes, how far each",
        "of its two tails lies from its boundary where that is published,",
        "and the middle length of a piece of text are all built to land",
        "close to the description's numbers rather than on them. A rung the",
        "description withholds -- since stage 3 that is normally both ends",
        "and the rungs nearest them -- is not among them, because there is",
        "no published number to land close to. Every fact that IS among",
        "them was measured on this twin and the next section prints it,",
        "with the range it was allowed and whether it landed inside.",
    ]


def _averages_shortened(twin: generation.Twin) -> generation.Twin:
    """The twin with the averages, the spreads and the tails' distances of each column a telephone or a record's number was
    typed in (`Twin.unshown`) as this page prints them, with four figures; its percentiles stand, each of them one cell's
    number (`inside_text.numbers_unshown` sees to those)."""
    from synthtwin import inside_text

    approximations: "list[generation.Approximation]" = []
    for found in twin.approximations:
        if found.column in twin.unshown[2] and found.fact[0:12] != "percentiles.":
            found = dataclasses.replace(found, published=inside_text.with_four_figures(found.published),
                                        lowest=inside_text.with_four_figures(found.lowest),
                                        highest=inside_text.with_four_figures(found.highest))
        approximations += [found]
    deviations: "list[generation.Deviation]" = []
    for missed in twin.deviations:
        if missed.column in twin.unshown[2] and missed.fact[0:12] != "percentiles.":
            missed = dataclasses.replace(missed, published=inside_text.with_four_figures(missed.published))
        deviations += [missed]
    return dataclasses.replace(twin, approximations=tuple(approximations), deviations=tuple(deviations))


def _codes_shortened(twin: generation.Twin) -> generation.Twin:
    """The twin with the percentiles of each column of one person's codes (`Twin.codes`) as this page prints them, noughts for the last
    two figures of a number (`inside_text.without_last_figures`; plan P4-D784): each of them is one person's number, in the
    description, which stays behind, and in the twin. The averages and spreads stand: they are nobody's."""
    from synthtwin import inside_text

    short = inside_text.without_last_figures
    approximations = [
        dataclasses.replace(found, published=short(found.published), achieved=short(found.achieved), lowest=short(found.lowest),
                            highest=short(found.highest))
        if found.column in twin.codes and found.fact[0:12] == "percentiles." else found for found in twin.approximations]
    deviations = [
        dataclasses.replace(missed, published=short(missed.published), achieved=short(missed.achieved), note=short(missed.note))
        if missed.column in twin.codes and missed.fact[0:12] == "percentiles." else missed for missed in twin.deviations]
    return dataclasses.replace(twin, approximations=tuple(approximations), deviations=tuple(deviations))


def _numbers_of_few_unshown(twin: generation.Twin) -> generation.Twin:
    """The twin with every statistic this page prints of it said without the numbers of few people (`Twin.unshown`;
    `inside_text.numbers_unshown`; plan P4-D747): this page leaves with the twin, and prints a column's largest number and
    its percentiles as the description, which stays behind, holds them. The statistics alone: a seed, a count of rows and a
    column's name are nobody's number, whatever they look like."""
    from synthtwin import inside_text

    typed, long_ones, _columns = twin.unshown
    approximations: "list[generation.Approximation]" = []
    for found in twin.approximations:
        approximations += [dataclasses.replace(
            found, published=inside_text.numbers_unshown(found.published, typed, long_ones),
            achieved=inside_text.numbers_unshown(found.achieved, typed, long_ones),
            lowest=inside_text.numbers_unshown(found.lowest, typed, long_ones),
            highest=inside_text.numbers_unshown(found.highest, typed, long_ones),
            note=inside_text.numbers_unshown(found.note, typed, long_ones))]
    deviations: "list[generation.Deviation]" = []
    for missed in twin.deviations:
        deviations += [dataclasses.replace(
            missed, published=inside_text.numbers_unshown(missed.published, typed, long_ones),
            achieved=inside_text.numbers_unshown(missed.achieved, typed, long_ones),
            note=inside_text.numbers_unshown(missed.note, typed, long_ones))]
    outcomes: "list[generation.ColumnOutcome]" = []
    for outcome in twin.outcomes:
        said: "list[generation.Remark]" = []
        for held in outcome.remarks:
            said += [dataclasses.replace(held, held=inside_text.numbers_unshown(held.held, typed, long_ones),
                                         note=inside_text.numbers_unshown(held.note, typed, long_ones))]
        outcomes += [dataclasses.replace(outcome, remarks=tuple(said))]
    return dataclasses.replace(twin, approximations=tuple(approximations), deviations=tuple(deviations),
                               outcomes=tuple(outcomes))


def _said(sentence: str, hidden: "tuple[tuple[float, ...], tuple[float, ...], tuple[str, ...]]") -> str:
    """A sentence of the description as this page prints it, with none of the numbers of few people (``hidden``)."""
    if hidden[0] or hidden[1]:
        from synthtwin import inside_text

        sentence = inside_text.numbers_unshown(sentence, hidden[0], hidden[1])
    return _shown(sentence)


def _approximation_lines(twin: generation.Twin) -> "list[str]":
    """Every approximated fact, measured, with the range it was allowed.

    The list is the generator's own measurement, in its own column order
    and its own fact order; nothing is computed here. Each entry gets
    its plain-language name, the two values side by side, the two ends
    of the bound and the answer -- because an approximated fact whose
    bound nobody printed is a fact a reader has to take on trust, and
    this repository treats a check whose result is not shown as a check
    that was not made (plan P2-D11, contract section 2.2).

    THE RANGE IS NOT A MARGIN AROUND THE PUBLISHED VALUE, AND THE PAGE
    NOW SAYS SO (review of the shipped reports, 2026-08-15). Every one
    of these ranges is worked out from the description and the size of
    the column, so a range can lie wholly above or wholly below the
    value printed on the line above it. Three date rungs of one
    ordinary column did: the description said 2023-11-23, the twin held
    2023-11-20, and the range ran 2023-11-19 to 2023-11-21 -- with a
    preamble telling the reader that "inside the range" means the twin
    did what the method promises and never saying the range could
    exclude the published value. Nothing was wrong with the arithmetic;
    the page contradicted itself. So the preamble says what the range
    is made of and that it can miss the value beside it, and any fact
    where it does gets a line of its own saying it, because a reader
    meets the line and not the preamble.
    """
    lines = [
        "A fact in this section is APPROXIMATE by construction: the method",
        "that builds the twin cannot land on it exactly, so instead it",
        "promises a RANGE, worked out from the way the cells are built and",
        "from the size of your column. Every one of them is measured on the",
        "twin's own cells and printed here with the description's value",
        "beside it. 'Inside the range' means the twin did what this method",
        "promises; it does not mean the two numbers are equal, and the two",
        "numbers are both printed so you can see the difference yourself.",
        "",
        "A RANGE IS NOT ALWAYS A MARGIN AROUND THE DESCRIPTION'S VALUE.",
        "It is what the method allows the twin's own value, worked out",
        "from the description and the size of your column. A few ranges",
        "are margins and are centred on the value beside them; most are",
        "not, and one of those can sit wholly above or wholly below it --",
        "most often at the top of a column of dates, where the twin's",
        "rung is read at a slightly different share of the column from",
        "the share the rung's name names. Where a range does not cover",
        "the description's value, this report says so on that fact's own",
        "lines. Either way 'inside the range' means only that the method",
        "kept the promise it made -- it does not mean the two values are",
        "close. Compare the two values yourself; they are both printed.",
        "",
    ]
    if not twin.approximations:
        return lines + [
            "This twin has no approximated fact at all: no column of",
            "numbers, dates or free text, so nothing here was approximate.",
        ]
    outside = 0
    for found in twin.approximations:
        if not found.inside:
            outside = outside + 1
    lines += [
        (
            f"{len(twin.approximations)} approximated fact(s) were measured "
            f"on this twin."
        ),
    ]
    if outside:
        lines += [
            f"{outside} of them landed OUTSIDE the range this method",
            "promises. Each one that did is also named in the section above,",
            "because a promise this method could not keep is a fact the twin",
            "did not hold.",
            "",
        ]
    else:
        lines += [
            "Every one of them landed inside the range this method promises.",
            "",
        ]
    missing = 0
    for found in twin.approximations:
        if not found.covers_published:
            missing = missing + 1
    if missing:
        lines += [
            (
                f"On {missing} of them the range does not cover the "
                f"description's own"
            ),
            "value at all, which the paragraph above says is not a fault.",
            "Each of those says so again on its own lines below.",
            "",
        ]
    shown = ""
    for found in twin.approximations:
        if found.column != shown:
            shown = found.column
            lines += [f"'{_shown(found.column)}'"]
        result = "inside the range"
        if not found.inside:
            result = "OUTSIDE the range"
        lines += [
            f"  {_shown(found.note)} ({_shown(found.fact)})",
            (
                f"    the description says {_shown(found.published)}; "
                f"the twin holds {_shown(found.achieved)}"
            ),
            (
                f"    allowed anywhere from {_shown(found.lowest)} to "
                f"{_shown(found.highest)}: {result}"
            ),
        ]
        lines = lines + _range_miss_lines(found)
    return lines


def _range_miss_lines(found: generation.Approximation) -> "list[str]":
    """Said where a range does not reach the value printed above it.

    Printed on the fact's own lines rather than left to the preamble,
    because a reader meets the line and not the preamble (review of the
    shipped reports, 2026-08-15). Empty where the range covers the
    published value, which is most of them.
    """
    if found.covers_published:
        return []
    return [
        (
            f"    this range does not cover the description's own "
            f"value ({_shown(found.published)}):"
        ),
        "      it is the range the method allows the twin here,",
        "      worked out from the description and the size of this",
        "      column, and not a margin around that value. The two",
        "      values above are what to compare.",
    ]


def _missing_lines(
    column: contract.ColumnBlock, floor: int, profile: contract.Profile
) -> "list[str]":
    """How the real table wrote its absent cells, and which the twin holds.

    THE PROMISE THIS DOCSTRING USED TO MAKE WAS WITHDRAWN BY THE CODE
    AND NOT BY THE WORDS (residual R-P4-70). It said every absent cell
    of the twin is written empty, so the spellings live here and
    nowhere else, citing residual R-P2-2. That was true of version 5.
    **P4-D6.1 closed R-P2-2**: version 6 writes each published
    `missing_by_source` spelling into the twin at its count (C6-115) --
    and this sentence stayed behind. (Until plan P4-D6.4 it kept blank
    the cells a judged pass put there; since the owner's ruling of
    2026-09-15 those are written as the source wrote them too.)

    IT IS A DISCLOSURE SENTENCE, WHICH IS WHY IT MATTERED. Measured on
    four twins at seed 7: a declared `-9.99` column came out with 0
    blank cells and 20 wearing `-9.99`; a joined column declaring
    `-1/-1` the same; an affixed column declaring `EUR 0.00` the same.
    All three printed a sentence telling the researcher their own
    spelling had stayed behind in the description, while the twin they
    were about to move held it twenty times over, character for
    character. The one case that survived the measurement was a judged
    `-999` stand-in, which C6-116 then wrote blank; plan P4-D6.4 writes
    it back as well, so the sentence now fits only a column whose absent
    cells are all blank or all pooled below the floor.

    So the split is asked of `generation.spellings_the_twin_reproduces`,
    which is the WRITE rule itself rather than a second reading of it,
    and it is marked per spelling below rather than totalled: a reader
    deciding what their twin carries needs it against the spelling.

    TWO GROUPINGS OF ONE SET OF CELLS, SAID TO BE THAT (review of the
    shipped reports, 2026-08-15). `missing_by_source` and
    `missing_by_class` count the SAME absent cells -- once by the
    spelling the table wrote, once by the reason each was counted
    absent -- so a column with eight empty cells printed
    `(blank): 8 cell(s)` and `counted absent because nothing was
    written there: 8` one under the other, and the two lines read as
    sixteen cells. The two groupings are now introduced as two
    groupings of the same cells, with the total named once above them.

    AND A POOLED NAME IS NEVER A CLAIM ABOUT WHAT WAS WRITTEN. Both
    maps pool everything under the publication floor into the single
    key `(withheld)`, which is synthtwin's word for "not published
    here" and is not a spelling any table used nor a reason any cell
    was absent. Printed straight it said both of those things: at the
    default floor the same eight EMPTY cells printed as
    `(withheld): 8 cell(s)` and `counted absent because a spelling held
    back, because too few rows wrote it that way: 8` -- a report
    telling a researcher their blanks carried some marker they had to
    account for, which was false of every one of them. The pooled entry
    of each map now says what pooling is: how many cells the map does
    not name, and why the map does not name them.

    AND THE FIRST GROUP IS NO LONGER CALLED A GROUPING BY SPELLING
    (plan amendment A-P3-30). It was, while `missing_by_source` was the
    whole of it. Contract version 5 took the blank count and the pooled
    count out of that map and gave each a field of its own, so the
    group now holds up to three kinds of line and only one of them is a
    spelling -- and on a column whose absent cells are ALL blank it read
    `By the spelling your table used: 11 cell(s) with nothing written
    in them`, which tells a researcher their empty cells wore something.
    The heading asks what the table WROTE in those cells, which is a
    question "nothing" is an answer to.
    """
    if not column.n_missing:
        return []
    # WHICH OF THESE CELLS THE TWIN ACTUALLY HOLDS (residual R-P4-70).
    # The rule is the generator's and is asked of the generator, so the
    # report cannot disagree with the file it describes.
    reproduced = generation.spellings_the_twin_reproduces(column, profile)
    carried = 0
    for spelling in reproduced:
        carried = carried + column.missing_by_source[spelling]
    if carried == column.n_missing:
        lines = [
            "  The twin WRITES every one of these cells the way your table",
            "  wrote them, spelling for spelling, rather than leaving them",
            "  empty. Code that filters on your own word for 'no value'",
            "  does the same thing on the twin as on your table -- and the",
            "  twin carries that word out of this run, so it travels under",
            "  the same rules the description does.",
        ]
    elif carried:
        lines = [
            f"  The twin WRITES {carried} of these cells the way your table",
            "  wrote them, spelling for spelling, and leaves the other",
            f"  {column.n_missing - carried} as empty cells; which is which",
            "  is marked below. For the spellings it writes, code that",
            "  filters on your own word for 'no value' does the same thing",
            "  on the twin as on your table -- and the twin carries those",
            "  words out of this run, so they travel under the same rules",
            "  the description does.",
        ]
    else:
        lines = [
            "  The twin writes every one of them as an empty cell, so how",
            "  your table wrote them is here rather than in the twin.",
        ]
    lines += [
        f"  The two groups below are two groupings of the same "
        f"{column.n_missing} cell(s) --",
        "  once by what your table wrote in them, once by the reason each",
        "  was counted absent -- so their numbers are not added together.",
        "  By what your table wrote in them:",
    ]
    lines = lines + _by_spelling_lines(column, floor, profile)
    lines += ["  By the reason each was counted absent:"]
    return lines + _by_reason_lines(column, floor)


def _by_spelling_lines(
    column: contract.ColumnBlock, floor: int, profile: contract.Profile
) -> "list[str]":
    """The absent cells grouped by the spelling the table wrote.

    THE SPELLING IS SHOWN, NEVER PRINTED RAW (contract 5 C5-3). From
    version 5 the description stores a key character for character, so
    a key can hold something that instructs a terminal. `_shown` puts
    every one of them through the display boundary here, at the moment
    of printing, and the printed characters are the ones version 4
    printed (C5-4). What moved is the file, not the page.

    AND THE TWO COUNTS ARE NOT SPELLINGS (contract 5 section 5). The
    blank cells and the pooled remainder are two numbers of their own
    now, and each is printed as what it is: cells with nothing written
    in them, and cells the floor will not let this report name.
    """
    lines: list[str] = []
    pooled = column.n_missing_withheld
    if column.n_missing_blank:
        lines += [
            (
                f"    {column.n_missing_blank} cell(s) with nothing "
                f"written in them"
            )
        ]
    # MARKED ONE BY ONE, because the split is per spelling and a reader
    # deciding what their twin carries needs it against the spelling
    # rather than as a total (residual R-P4-70). Every published
    # spelling is written at its count, a judged pass's included since
    # plan P4-D6.4, and the line is still asked of the write rule so the
    # page and the file cannot part.
    reproduced = generation.spellings_the_twin_reproduces(column, profile)
    for spelling in sorted(column.missing_by_source):
        count = column.missing_by_source[spelling]
        if spelling in reproduced:
            lines += [
                f"    {_shown(spelling)}: {count} cell(s) -- the twin "
                f"writes this spelling in all of them"
            ]
    if pooled:
        lines += [
            f"    {pooled} cell(s) whose spelling is not named here:",
            (
                f"      fewer than {floor} of this column's cells were "
                f"written any one of"
            ),
            "      those ways, so the description does not publish the",
            "      spelling and neither does this report.",
        ]
    if not lines:
        lines = [
            "    the description names no spelling for these cells, so",
            "    this report names none either.",
        ]
    return lines


def _by_reason_lines(
    column: contract.ColumnBlock, floor: int
) -> "list[str]":
    """The absent cells grouped by why each was counted absent."""
    classes = column.missing_by_class
    reasons = [
        (classes.blank, "nothing was written there"),
        (classes.declared_missing, "a value you named with --missing-value"),
        (
            classes.numeric_sentinel,
            "a number this column used as a stand-in for 'no value'",
        ),
        (classes.text_code, "a code such as NA that reads as 'no value'"),
        # THE SIXTH REASON, and its line was missing entirely (review
        # item P4-HOLE-F5): a column with twelve placeholder cells
        # printed a reason table adding to nothing while the block
        # beside it counted twelve absent.
        (
            classes.date_sentinel,
            "a date this column used as a stand-in for 'no value'",
        ),
    ]
    lines: list[str] = []
    for count, reason in reasons:
        if count:
            lines += [f"    {reason}: {count} cell(s)"]
    if classes.withheld:
        lines += [
            f"    {classes.withheld} cell(s) whose reason is not named here:",
            (
                f"      fewer than {floor} of this column's cells fell "
                f"under any one of"
            ),
            "      those reasons, so the description does not publish the",
            "      reason and neither does this report. This is not a",
            "      reason of its own, and it says nothing at all about",
            "      what those cells held.",
        ]
    return lines


def _sentinel_lines(column: contract.ColumnBlock) -> "list[str]":
    """What was decided about each stand-in number, and one consequence.

    The consequence is worth its line every time (residual R-P2-13): a
    twin value can land on one of those numbers by ordinary arithmetic,
    and describing the twin again would then count it absent -- exactly
    as the real column's own cells were counted.

    A COLUMN THAT PUBLISHES NO VALUE CARRIES `(withheld)` IN PLACE OF
    THE CANDIDATE, and that is not a number this column used. Printed
    where the number goes it read as one -- "(withheld) in 40 row(s):
    kept as a number" names a spelling no table wrote. The line now
    says the number is not named here, which is what the description
    holds.

    THE HEADING NO LONGER SAYS THE TWIN DOES NOT REPRODUCE THEM (plan
    P4-D6.4). It did while C6-116 wrote a judged pass's cells blank. The
    owner's ruling of 2026-09-15 has the twin write them as the table
    wrote them, and the absent-cell block above this one says so per
    spelling, so a heading still saying the opposite would have been
    the two blocks of one column disagreeing.
    """
    if not column.sentinel_verdicts:
        return []
    # THE CANDIDATES ARE OF TWO KINDS AND THE PAGE SAYS SO (review item
    # P4-HOLE-F5). A placeholder day is not a number, and a section
    # headed "numbers this column used" that then prints `9999-12-31`
    # tells its reader the wrong thing about what the column held.
    days = 0
    numbers = 0
    for verdict in column.sentinel_verdicts:
        if verdict.candidate in parsing.calendar_placeholders():
            days = days + 1
        else:
            numbers = numbers + 1
    if numbers and days:
        opening = (
            "  Values this column used as stand-ins for 'no value' -- "
            "numbers and"
        )
        lines = [
            opening,
            "  dates both -- and what synthtwin decided about each:",
        ]
    elif days:
        lines = [
            "  Dates this column used as stand-ins for 'no value', and what",
            "  synthtwin decided about each:",
        ]
    else:
        lines = [
            "  Numbers this column used as stand-ins for 'no value', and what",
            "  synthtwin decided about each:",
        ]
    for verdict in column.sentinel_verdicts:
        decision = verdict.verdict
        if decision in _VERDICT_WORDS:
            decision = _VERDICT_WORDS[decision]
        because = verdict.reason
        if because in _REASON_WORDS:
            because = _REASON_WORDS[because]
        named = f"{_shown(verdict.candidate)}"
        if verdict.candidate == contract.WITHHELD:
            named = "a value not named here"
        lines += [
            (
                f"    {named} in "
                f"{verdict.n_occurrences} row(s): {_shown(decision)}, "
                f"because {_shown(because)}"
            )
        ]
    if days and not numbers:
        return lines + [
            "  A date the twin worked out can land on one of those days by",
            "  ordinary interpolation. Describing the twin again would",
            "  count that cell absent, exactly as your own column's cells",
            "  were counted.",
        ]
    return lines + [
        "  A value the twin worked out can land on one of those spellings",
        "  by arithmetic alone. Describing the twin again would count that",
        "  cell absent, exactly as your own column's cells were counted.",
    ]


def _named_census(facts: contract.DatetimeFacts) -> bool:
    """Whether the census of marks names at least one mark."""
    for name in facts.datetime_separators:
        if name != contract.WITHHELD:
            return True
    return False


def _mark_lines(facts: contract.DatetimeFacts) -> "list[str]":
    """What the twin does with the mark between the day and the clock.

    Said in the one form that is true for the column (stage 2 audit): a
    column whose census names every value's mark, one with a pooled
    remainder, one whose every mark was pooled, and one mixing whole
    dates with moments.
    """
    if facts.resolution != "datetime":
        return []
    lines: "list[str]" = []
    if not _named_census(facts) and facts.parser_family in contract.CLOCK_FORM_MEMBERS:
        lines = [
            "  Between the day and the time of day it writes a space, the one",
            "  mark that way of writing a date and time uses.",
        ]
    elif not _named_census(facts):
        # A POOLED MARK IS WRITTEN WITH THE MARKS THE CENSUS DOES NOT NAME
        # (landing 2b.3), so the sentence says that and no more: which
        # of them the table wrote, the description does not say. Since
        # plans P4-D220 and P4-D222 a pool of marks is the whole census,
        # split evenly; the sentence for a pool beside a named mark went
        # with that pool, which contract D12 refuses.
        lines = [
            "  Every mark your table wrote between the day and the time of",
            "  day was held by too few values to name, so the twin spreads",
            "  those values over the marks a date and time can wear, each on",
            "  fewer values than the smallest group, which need not be the",
            "  marks your table used.",
        ]
    else:
        lines = [
            "  Between the day and the time of day it writes the marks your",
            "  table wrote, each as often as the description records it.",
        ]
        # ...AND A SLASHED STAMP'S OWN WRITTEN CLOCK (landing T1), which
        # its one word names.
        for name in sorted(facts.datetime_separators):
            style = parsing.stamp_style(name)
            if style is not None and style != parsing.DEFAULT_CLOCK_STYLE:
                lines += [
                    "  Its time of day is written as your table wrote it: "
                    f"{parsing.clock_style_said(style)}.",
                ]
    if facts.parser_family == "iso-mixed" and not facts.all_at_midnight:
        lines += [
            "  A value your table wrote as a bare date is written with a time",
            "  of day, and takes the mark most of the column wore.",
        ]
    return lines


def _datetime_lines(column: contract.ColumnBlock) -> "list[str]":
    """The date spelling the twin keeps, or the one part of it it does not.

    SINCE LANDING 2b.6 THE TWIN WRITES EVERY READING IN ITS OWN SPELLING,
    and this paragraph went on saying otherwise until plan P4-D180: a
    column of `03/17/2024 14:05` stamps was written `11/14/2021 23:46`
    in its twin while the page beside it said the twin wrote the
    international form, that the spelling was NOT kept, and that code
    reading the dates with an explicit format needed that format changed
    -- a warning that sends somebody to change working code, which is
    what review item P4-DATE3-F5 closed for the ISO readings alone. The
    one part of a spelling the twin can still lose is the mark between
    the day and the clock where every mark was held back, and that is
    the one case this paragraph now warns about.
    """
    facts = column.facts
    if not isinstance(facts, contract.DatetimeFacts):
        return []
    lines = [
        "  The twin writes this column's dates in the spelling your table",
        "  wrote them in, at the same precision your table had and with an",
        "  offset only where the description records one.",
    ]
    # THE TWO SPELLINGS PLAN P4-D39 KEEPS, said where a person meets the
    # twin. Only on a column that writes a clock: a whole date has no mark
    # and no time of day to keep.
    lines = lines + _mark_lines(facts)
    if facts.all_at_midnight:
        lines += [
            "  Every moment of this column stood at midnight, so every moment",
            "  of the twin's column stands at midnight too.",
        ]
    if facts.resolution == "datetime" and not _named_census(facts):
        # With every mark held back the twin writes a T, which need not
        # be what the table wrote (stage 2 audit).
        return lines + [
            (
                f"  Your table's own spelling was read as "
                f"'{_shown(facts.parser_family)}', and its mark between the"
            ),
            "  day and the time of day is NOT kept: code that reads dates",
            "  with an explicit format may need that format changed for the",
            "  twin.",
        ]
    return lines + [
        (
            f"  Your table's own spelling was read as "
            f"'{_shown(facts.parser_family)}', and the twin keeps it, so"
        ),
        "  code that reads these dates with an explicit format needs no",
        "  change for the twin.",
    ]


def _any_spelling_travels(profile: contract.Profile) -> bool:
    """Whether any column of this description has a spelling the twin writes.

    Asked of the whole document because the sentence it governs is
    printed once for the whole document. A page that announced carried
    spellings over a table whose holes are all blanks would contradict
    every column block under it (residual R-P4-70).
    """
    for column in profile.columns:
        if generation.spellings_the_twin_reproduces(column, profile):
            return True
    return False


def _column_lines(
    column: contract.ColumnBlock,
    outcome: generation.ColumnOutcome,
    notes: "list[str]",
    floor: int,
    profile: contract.Profile,
    hidden: "tuple[tuple[float, ...], tuple[float, ...], tuple[str, ...]]" = ((), (), ()),
) -> "list[str]":
    """One column's block: what it holds, and what only the description has.

    The two counts on the second line come from the OUTCOME, which the
    generator counted from the cells it had written, beside the two the
    description publishes. Printing the description's numbers alone
    would have been a sentence that cannot be wrong and therefore says
    nothing; printing both means a reader can see that they agree.

    `notes` is what the description says was held back for this column,
    already collected by the caller so that this walks the note list once
    for the whole document rather than once per column. `floor` is the
    description's own publication floor, which the absent-cell block
    needs to say why a pooled group is not named. `hidden` are the numbers
    of few people no sentence of the block prints (`Twin.unshown`).
    """
    words = column.statistical_type
    if words in _TYPE_WORDS:
        words = _TYPE_WORDS[words]
    # "WITH NO VALUE", NOT "EMPTY" (plan P4-D6.4). The count is every
    # absent cell of the twin, and a twin writes a published hole
    # spelling -- `NA`, `-9.99`, and since P4-D6.4 a judged `-999` --
    # into its cells rather than leaving them empty. The sentence said
    # the twin "leaves 13 cell(s) empty" over a `reading` column holding
    # thirteen `-999` cells and no blank, while the block below it said
    # the twin writes every one of them as the table did. Which absent
    # cells carry a spelling is `_missing_lines`' to say, per spelling.
    lines = [
        f"'{_shown(column.name)}' -- {words}",
        (
            f"  The twin holds {outcome.n_present} value(s) and "
            f"{outcome.n_missing} cell(s) with no value, counted from its own"
        ),
        (
            f"  cells; the description records {column.n_present} and "
            f"{column.n_missing}."
        ),
    ]
    # WHAT THE CELLS ARE comes before how the column was read, because a
    # reader who stops after three lines has met the one fact that
    # decides whether anything below is worth computing on (plan P4-D2).
    # ...AND WHERE THE INSIDE RECORD WROTE ITS HELD-BACK CELLS AGAIN, SAID SO (lane FIX-A).
    from_the_record = _written_from_the_record(outcome)
    lines = lines + _made_up_lines(
        column, floor, from_the_record, "patients" if profile.settings.person_columns else "rows"
    )
    if column.detection_evidence:
        lines += [
            (
                f"  How synthtwin read this column: "
                f"{_said(column.detection_evidence, hidden)}"
            )
        ]
    # ...AND WHAT THE CAP'S NUMBER MEANS IN A COLUMN OF AGES WRITTEN WITH IT (the owner's words of 2026-12-11: "exact
    # ages keep being written as the number 90 meaning '90 or older'"), where the twin writes the column's values; a
    # column of groups says its own groups (`top_coded_bands`), and a column made up whole holds no age of yours.
    if column.top_coded and not column.top_coded_bands and _made_up_class(column) != _MADE_UP_EVERYTHING:
        lines += [_capped_age_line(column.top_coded)]
    for remark in column.remarks:
        lines += [f"  Note from the description: {_said(remark, hidden)}"]
    # WHAT THIS COLUMN'S TWIN HOLDS THAT MISSED NOTHING (P4-G2-R4-F1).
    # These are NOT deviations and must never be printed as though they
    # were: every published fact of the column can be met exactly while
    # one of them is true, so a heading saying a fact could not be held
    # would tell the reader an exact fact failed when it succeeded. The
    # label therefore names the twin rather than the description, and
    # the sentence beside it says which is which.
    for held in outcome.remarks:
        lines += [
            f"  What the twin holds -- {_shown(held.subject)}:",
            f"    {_shown(held.held)}",
            f"    {_shown(held.note)}",
        ]
    for note in notes:
        lines += [f"  Held back from the description: {_said(note, hidden)}"]
    # ...AND THE DESCRIPTION'S OWN NOTE SAYS THE TWIN MAKES THOSE VALUES UP, which a
    # twin drawn from the record does not (the landing of 40f, after lane FIX-A's
    # decision 1): said beside it, the description's bytes unchanged.
    if notes and from_the_record and _made_up_class(column) == _MADE_UP_HELD_BACK:
        lines += [
            "  This twin was drawn from the record kept on this computer, so those",
            "  cells are not made up: the record wrote them again in your column's",
            "  own forms, and they can be your table's own rarer values.",
        ]
    lines = lines + _missing_lines(column, floor, profile)
    lines = lines + _sentinel_lines(column)
    lines = lines + _datetime_lines(column)
    if column.n_sentinel_candidates_unpublished:
        lines += [
            (
                f"  {column.n_sentinel_candidates_unpublished} other "
                f"number(s) were looked at as possible stand-ins and are"
            ),
            "  not named in the description, so they are not named here",
            "  either.",
        ]
    return lines + [""]


# The unit an age is counted in, by the mark its block's `top_coded` names (`contract.TOP_CODE_MARKS`).
_UNIT_OF_THE_MARK = {1080: "months", 4695: "weeks", 32871: "days"}


def _capped_age_line(mark: int) -> str:
    """The twin report's one line saying what the cap's number means in a column of ages (the owner's words of 2026-12-11).

    90 for ages in years; the mark of the unit otherwise (1,080 months,
    4,695 weeks, 32,871 days: `contract.TOP_CODE_MARKS`), which stands for
    90 years. Said in words true of every such column: an age past the cap
    is written as the cap, or, where few patients hold those ages, as the
    largest age below it (`top_category_pooled`), or, where the ages' ends
    are pooled, as the top end (`top_coded_ends`) -- never as it is. A
    fixed function of the mark. Raises nothing. No I/O.
    """
    if mark == contract.TOP_CODE:
        return f'  In this column no age over {mark - 1} is written as it is: {mark} means "{mark} or older".'
    unit = _UNIT_OF_THE_MARK[mark] if mark in _UNIT_OF_THE_MARK else "its unit"
    return (
        f"  In this column no age of {contract.TOP_CODE} years or more is written as it is: {mark}, counted in "
        f'{unit}, means "{contract.TOP_CODE} years or older".'
    )


def _notes_for(profile: contract.Profile, name: str) -> "list[str]":
    """The description's publication notes for one column, in its order."""
    found: list[str] = []
    for note in profile.publication_notes:
        if note.column == name:
            found += [note.note]
    return found


def _verdict_lines() -> "list[str]":
    """What this report is not, and which command produces the other thing.

    The teaching chain's middle link, in the file rather than only on the
    screen (plan P3-D6, P3-D7 stage 2). Everything above is a MEASUREMENT
    the generator took on the cells it had just written; none of it is a
    verdict, and the sentence that used to sit here said a verdict was
    later work. It is not later work any more, so the report names the
    command instead -- and states in the same breath what that command's
    verdict does and does not mean, because a reader who runs it on the
    strength of this paragraph will read its answer through this one.

    No path is named, here or anywhere in this report: the same run
    writes the same bytes wherever its files are put. The command line
    with this twin's own paths in it is printed by the command when the
    run finishes.
    """
    return [
        "This report passes NO verdict on how good the twin is. Every",
        "number above is one the generator measured on the cells it had",
        "just written, with the published value beside it; none of it is a",
        "judgement about whether the twin is good enough for anything.",
        "",
        "There is a command that measures a written file against this",
        "description and writes a verdict: `synthtwin validate`, run on",
        "the description with --twin and the path of the file to check.",
        "The command that wrote this twin printed that line with the paths",
        "already filled in. What it produces is a quality report saying",
        "which of the description's obligations the file meets, which it",
        "misses, and which nothing written in a CSV can evidence either",
        "way -- and a passing one means exactly that no checkable",
        "obligation was missed. It is not a verdict that the twin is fit",
        "for an analysis, it checks nothing this description does not",
        "publish, and it cannot tell a synthetic file from a real one.",
    ]


def _table_notes(profile: contract.Profile) -> "list[str]":
    """The description's notes about the WHOLE TABLE, in its own order.

    A note naming no column is about the table (plan P4-D341), and this
    report RENDERS IT FROM THE DESCRIPTION rather than deciding
    anything: the population floor is the command's rule, applied once
    where the table is read, and every page of the run repeats the one
    sentence the description carries. A report that worked the notice
    out for itself would be a second place for the rule to live, and a
    twin built from an older description would carry a sentence that
    description never said.
    """
    found: "list[str]" = []
    for note in profile.publication_notes:
        if note.column == "":
            found += [note.note]
    return found


# A REPEATING RECORD NUMBER NOBODY HAS SAID NAMES THE PATIENT (lane VALUES; the
# catalogue's kind `undeclared_record_number_long`). Its question is open, so
# it is described as record numbers, and the census of how many rows each of
# its values covers is the even one its printed counts imply (lane HX's review,
# item 5: nobody named it, so its real census is not published). Its twin then
# gives every value the same number of rows -- 4 or 5 where the real values
# covered 1 to 14 rows -- and keeps no patient's rows together. That was
# silent: the report called the column one "you named", and nothing said that
# visits per patient, a patient's first visit, repeated measures, clustering
# and random effects computed on the twin do not follow the table. It is said
# now, on the screen and high in this report, wherever such a column stands and
# the description names no person column.
def _unanswered_evidence() -> str:
    """The sentence a record-number column whose question is open is described with (`taxonomy.as_unanswered_identity`)."""
    from synthtwin import taxonomy

    return taxonomy.rendered(taxonomy.EVIDENCE_UNANSWERED_IDENTITY, ())


def persons_not_named(profile: contract.Profile) -> "list[tuple[str, int, int, int, int]]":
    """Each column held as record numbers while its question is open whose values repeat, where the description names
    no person column: its name, its present cells, its different values, and the fewest and most rows the twin gives
    one value (its published census). Empty where the description names a person column or none such stands.

    Guarantees: a fixed function of the loaded description; names columns and published counts, never a value.
    Raises nothing.
    """
    if profile.settings.person_columns or profile.relationships.grain is not None:
        return []
    found: "list[tuple[str, int, int, int, int]]" = []
    for column in profile.columns:
        facts = column.facts
        if not isinstance(facts, contract.IdentifierFacts):
            continue
        if f"{column.detection_evidence}" != _unanswered_evidence():
            continue
        sizes = [int(f"{key}") for key in facts.n_distinct_by_occurrences if facts.n_distinct_by_occurrences[key] > 0]
        if not sizes or max(sizes) < 2:
            continue
        found += [(column.name, column.n_present, column.n_distinct, min(sizes), max(sizes))]
    return found


def rows_said(fewest: int, most: int) -> str:
    """'4 or 5', '4', or '3 to 5' rows."""
    if fewest == most:
        return f"{fewest}"
    if most == fewest + 1:
        return f"{fewest} or {most}"
    return f"{fewest} to {most}"


def person_not_named_warning(profile: contract.Profile) -> str:
    """The screen's caution for `persons_not_named`, or "" where none stands (lane VALUES).

    Guarantees: a fixed function of the loaded description; names columns
    and counts the description publishes, never a value. Raises nothing.
    """
    said = ""
    for name, present, different, fewest, most in persons_not_named(profile):
        shown = parsing.visible(name)
        said = said + (" " if said else "") + (
            f"'{shown}' repeats ({different} different values over {present} rows) and nobody has said whether it "
            f"names the patient each row is about, so this twin gives every one of its values {rows_said(fewest, most)} "
            "rows and keeps no patient's rows together: visits per patient, a patient's first visit, repeated "
            "measures, clustering and random effects computed on it do not follow your table. If it names the "
            f"patient, answer `identifier` to its question in the questions file (or type --person {shown}) and "
            "describe the table again; if it names a record of the person (a visit, an order), answer `record`."
        )
    return said


def _person_not_named_lines(profile: contract.Profile) -> "list[str]":
    """`person_not_named_warning` as a section of this report, or nothing (the bytes of every other report stand)."""
    said = person_not_named_warning(profile)
    if not said:
        return []
    return [_RULE, "WHO THE ROWS ARE ABOUT: NOBODY HAS SAID", _RULE, "", said]


# DATES OFF THE CALENDAR ON A TWIN THE INSIDE RECORD DID NOT WRITE (release
# 40e; the owner's decisions of 2026-12-05). A date column the description
# holds as record numbers -- a birth date or a birth year, a date written as
# an Excel or day count and answered under Safe Harbor, dates in disguise --
# or holds in people, is written by the inside record's dates zone on the
# route that writes the record: a birth by its real year (an age of 90 or
# more as one year), every other such date on the real calendar with the day
# of the month made up. A twin built from the description alone -- the
# record refused by its folder, written beside another version of the
# description, or not found because the description was moved, renamed or
# taken to another computer or account -- writes such a column in years no
# date of the table takes, or leaves it empty: an age or an interval
# computed from it means nothing. That was said only in the column's remark,
# in the description's words; it is said now on the screen, by name.
def held_date_columns(profile: contract.Profile) -> "list[str]":
    """The columns a description holds whose twin, built from the description alone, writes dates off the calendar,
    in the table's order: a column publishing a room of made-up years (`made_up_years`); one held in people whose
    `time_grain` reads dates, stamps or counted dates; and one held as record numbers with no grain whose remark names
    the counting system the person declared for it (`REMARK_COUNTED_DATES_NOT_READ`,
    `REMARK_DATES_WRITTEN_AS_COUNTS`) or whose name says it holds years of birth (`inside_dates.names_birth_years`) --
    the readings the inside record's dates zone takes them under (`cli._inside_held_date_readings`).

    Guarantees: a fixed function of the loaded description; names columns,
    never a value. A column of clock times alone is never one (its twin
    writes valid times). Raises nothing.
    """
    from synthtwin import date_counts, grains, inside_dates, taxonomy

    declared: "set[str]" = set()
    for system in date_counts.MEMBERS:
        for form in (taxonomy.REMARK_COUNTED_DATES_NOT_READ, taxonomy.REMARK_DATES_WRITTEN_AS_COUNTS):
            declared |= {taxonomy.rendered(form, (system,))}
    found: "list[str]" = []
    for column in profile.columns:
        facts = column.facts
        grain = column.time_grain
        roomed = isinstance(facts, contract.IdentifierFacts) and facts.made_up_years is not None
        timed = grain is not None and grain.rung == grains.HELD and grain.reading.kind != grains.CLOCK
        counted = column.role == "identifier" and grain is None and any(f"{each}" in declared for each in column.remarks)
        years = column.role == "identifier" and grain is None and inside_dates.names_birth_years(column.name)
        if roomed or timed or counted or years:
            found += [column.name]
    return found


def dates_off_the_calendar(profile: contract.Profile, twin: generation.Twin) -> "list[str]":
    """The columns of `held_date_columns` that the inside record's dates zone did not write on this twin, in the
    table's order.

    Guarantees: a fixed function of the loaded description and the twin's
    remarks (a column the record wrote carries `INSIDE_DRAWN_SUBJECT`);
    names columns, never a value. Raises nothing.
    """
    drawn = {each.column for each in twin.remarks if each.subject == generation.INSIDE_DRAWN_SUBJECT}
    return [name for name in held_date_columns(profile) if name not in drawn]


def dates_off_the_calendar_warning(profile: contract.Profile, twin: generation.Twin) -> str:
    """The screen's caution for `dates_off_the_calendar`, or "" where none stands (release 40e).

    Two forms: the twin built from the description alone (no column of it
    carries `INSIDE_DRAWN_SUBJECT`), which says how to have it drawn from
    the inside record; and a twin the record drew whose dates zone left
    such a column as the description wrote it. Guarantees: a fixed
    function of the loaded description and the twin's remarks; names
    columns, never a value. Raises nothing.
    """
    names = dates_off_the_calendar(profile, twin)
    if not names:
        return ""
    shown = [f"'{parsing.visible(name)}'" for name in names]
    listed = shown[0]
    for place in range(1, len(shown)):
        listed = f"{listed}{' and ' if place == len(shown) - 1 else ', '}{shown[place]}"
    one = len(shown) == 1
    held = (f"{listed} {'holds' if one else 'hold'} dates your description keeps as record numbers or in people "
            "(a birth date or a birth year, or dates held under Safe Harbor)")
    effect = (f"so {'its' if one else 'their'} dates on this twin are made up in years no date of your table "
              "takes, or left empty where no such year exists: an age, a length of stay or a count by month "
              f"computed from {'it' if one else 'them'} on this twin means nothing.")
    if any(each.subject == generation.INSIDE_DRAWN_SUBJECT for each in twin.remarks):
        return (f"{held}, and the inside record could not write {'it' if one else 'them'} on the calendar, "
                f"{effect} Compute ages from an age column where your table has one.")
    return (
        f"{held}, and this twin was built from the description alone, without the inside record, {effect} To have "
        f"{'it' if one else 'them'} on the calendar -- a birth by its real year, an age of 90 or more as one year, "
        "other dates by their real month and weekday with the day of the month made up -- build the twin on the "
        "computer that described the table: synthtwin twin does both steps, or run synthtwin generate on the "
        "description where synthtwin profile wrote it. The inside record is found by the description's place, so "
        "a description moved, renamed or copied to another folder, computer or account is built without it."
    )


def _small_population_lines(profile: contract.Profile) -> "list[str]":
    """The table-wide notes as a section of this report, or nothing.

    Conditional for `_lowered_floor_lines`' reason: a line saying the
    table was large enough, printed on every ordinary run, is how a
    report trains its reader to skip the paragraph that matters.
    """
    said = _table_notes(profile)
    if not said:
        return []
    lines = [
        _RULE,
        "ABOUT THE TABLE THIS TWIN WAS DESCRIBED FROM",
        _RULE,
        "",
    ]
    for sentence in said:
        lines += [f"{sentence}."]
    return lines


def _lowered_floor_lines(profile: contract.Profile) -> "list[str]":
    """Said only where the description was made under a lowered floor.

    SINCE PLAN P4-D426 NO PERSON REACHES IT. The owner answered on
    2026-10-23 that the floor of 11 is a minimum: `--smallest-group`
    under 11 is refused, writing nothing, and `generate` and `validate`
    refuse a description recorded under 11. Such a description is made
    now only through `cli.main`'s internal keyword
    `internal_smallest_group`, for
    the suite and the measurement drivers, and this text is kept byte
    for byte for them.

    THIS REPORT IS ONE OF THE FOUR THAT MUST SAY IT (owner ruling
    2026-08-14, plan amendment A-P3-11). `--smallest-group` below the
    default now runs end to end, and the ruling that let it through
    ruled with it that the cost be made visible on the face of every
    artifact. A reader is handed one file, not the set: somebody who
    receives this report and the twin and never opens the description's
    JSON has, until now, no way at all of learning that the counts in
    front of them go down to two rows -- this report never mentioned the
    floor in any run.

    IT IS CONDITIONAL, unlike everything under "three things that are
    true of every twin". Those are limits of the product, printed always
    so that nobody comes to expect their absence. This is a fact about
    ONE description which is false of an ordinary one, and a line saying
    "the floor was not lowered" on every ordinary run is how a report
    trains its reader to skip the paragraph that matters.

    Guarantees:

    - Inputs: the description this twin was built from. Nothing else.
    - Determinism: a fixed function of one number in it.
    - Errors raised: none.
    - Boundary: no value of any table reaches it; it names counts.
    """
    floor = profile.settings.small_cell_floor
    if floor >= contract.SMALL_GROUP_NOTICE_LINE:
        return []
    usual = contract.SMALL_GROUP_NOTICE_LINE
    # THE DEFAULT IS NAMED AS THE DEFAULT (plan P4-D316). This read "a
    # description holds nothing back for being a small group unless it
    # is asked to", which was true while the default was 1. It is 11
    # since 2026-09-22, and a description below it was either made with
    # a smaller --smallest-group or made before that day at the old
    # default, so the sentence names the floor and not who chose it.
    default = contract.DEFAULT_SMALL_CELL_FLOOR
    lines = [
        _RULE,
        (
            f"THIS DESCRIPTION NAMES GROUPS AS SMALL AS {floor} ROW(S)"
        ),
        _RULE,
        "",
        (
            f"By default a description pools every group under {default} "
            f"rows into a"
        ),
        "count that names none of them. This description was made with",
        f"a smallest group of {floor}: it names values as few as {floor} row(s)",
        "shared, together with how many rows that is -- and the twin",
        "beside this report was built to hold those counts exactly, so",
        "the twin carries them and so does this page.",
        "",
    ]
    # "a group of 1 is 1 people" is not English, so at a floor of one the
    # sentence is the one that is true there rather than the general one
    # with a bad number in it.
    if floor < 2:
        lines += [
            "A published group can be a single row. If one row of the real",
            "table is one person, the description says out loud that exactly",
            "one person -- on their own -- had that value, and the twin",
            "writes it in exactly one row.",
            "",
        ]
    else:
        lines += [
            f"If one row of the real table is one person, a group of {floor}",
            f"is {floor} people.",
            "",
        ]
    # WHAT THE USUAL NUMBER PREVENTS IS SAID IN ITS OWN UNIT (review of
    # 2026-09-23, finding 6). This read "That is what the usual 11
    # prevents", beside other pages saying eleven stops a group pointing
    # at one person -- and the disclosure floor counts ROWS (plan
    # P4-D348), which the owner accepted. Measured on 100 declared people
    # of twelve visits each: a value one person holds publishes the count
    # 12 at the default floor. So the sentence now says which unit each
    # floor is counted in rather than promising what the usual number
    # cannot deliver.
    return lines + [
        "What that can mean for a person: somebody who already knows one",
        "true thing about someone in the real table -- that they are in it",
        "at all -- can find the small group that person must be in and read",
        "off everything else the description says about that group. The",
        f"usual {usual} keeps a published group bigger than that, and this",
        "description does not.",
        "",
        f"What even the usual {usual} does not do: it counts ROWS. Where",
        "the real table holds several rows per person, twelve visits of one",
        "patient are twelve rows, so a value only that patient has is",
        f"published with the count twelve at a floor of {usual} as well.",
        "The one number counted in people is the SIZE of the table it was",
        "made from. Whoever approves data leaving your environment should",
        "be told this before any of these files moves.",
        "",
    ]


def _handling_lines() -> "list[str]":
    """Where the twin's values come from, and how the files are handled.

    The record claim is a PROVENANCE claim and is written as one (plan
    P2-D11). A claim about the RESULT -- that the twin holds nothing of
    the reader's -- would be false: allocating a published count exactly
    can leave the arithmetic no other answer than a row that matches a
    real one. Saying where the values came from is a claim synthtwin can
    keep.

    The load-bearing phrases here are deliberately the same ones the
    charter, `README.md`, `SECURITY.md`, the package docstring, the
    command's status screen and the profiler's summary use, and
    `tests/test_claim_inventory.py` holds all of them to it. One product
    saying this one way is the point; six paraphrases would leave a
    reader wondering which surface to believe.
    """
    return [
        "WHERE THE TWIN'S VALUES CAME FROM. Building the twin read no",
        "table: it samples or copies no row of yours, and every cell was",
        "worked out from the description, the inside record where one",
        "stood beside it (a model fitted on your table that holds none of",
        "its rows) and the seed. That says where the values came from,",
        "and it is the claim synthtwin makes.",
        "",
        "It does NOT say that no row of the twin can equal a row of your",
        "table. The description publishes counts, and holding a count",
        "exactly can force a twin row to match a real one. A table of 100",
        "rows and one column, whose single label is shared by all of them,",
        "publishes that label with the count 100 -- so the twin holds it",
        "in all 100 rows, and every row matches. Nothing was copied; there",
        "was nothing else to write. 100 rows is the shortest true example:",
        "synthtwin describes no table under 20,000 rows, and the same",
        "arithmetic holds there for any column its published facts pin.",
        "The fewer a table's columns, the more often that happens.",
        "",
        "HOW TO KEEP THESE FILES. All six files of a full run -- the",
        "description, the plain-language summary beside it, the",
        "questions file, this twin, this report and the quality report",
        "'synthtwin validate' writes -- carry facts computed from your",
        "real data: counts, ranges, published labels and the spellings",
        "named above. Keep all six under the rules your institution",
        "applies to the table itself, and check with whoever approves",
        "data leaving your environment before you move any of them",
        "anywhere. synthtwin offers no formal privacy guarantee:",
        "nothing here bounds, mathematically, what someone could work",
        "out from the twin.",
    ]


def report(profile: contract.Profile, twin: generation.Twin) -> str:
    """The whole plain-language report, as the text printed and written.

    Guarantees:

    - Inputs: the description this run was given, loaded by
      `contract.load_profile`, and the twin `generation.generate` built
      from it. Nothing else: no path, no table, no file, no clock. The
      report names no file path, so the same run writes the same report
      wherever its two files are put.
    - Determinism: a fixed function of those two values. Every list it
      prints is in the description's own order or sorted, and nothing
      consults the environment or a random source.
    - Errors raised: none, for a description the loader accepted and a
      twin the generator built from it.
    - Boundary: no file is opened, and no value appears here that the
      description does not already carry or that the generator did not
      measure while building the twin. The real table is not read, not
      named and not reachable from here.
    - Display: every column name, label, spelling and recorded sentence
      passes through `parsing.visible` before it reaches the text, so a
      value carrying an escape sequence is shown rather than obeyed
      (plan P2-D10). The caller puts the finished text through the
      display boundary once more on its way to the screen and to disk.

    What it always says, whatever the run did: the seed; what the twin
    carries between columns (the chain's block on a switched description,
    else that a column built from the description alone carries no
    relation and that the relations come from the inside record); what
    it carries across one person's rows, by whether the description names
    the person (`_independence_lines`); where the twin's values came
    from and the one case in which a twin row can equal a real one; that
    all six files a full run leaves behind carry facts computed from
    real data and are kept
    under the institution's rules; which cells a spreadsheet reads as a
    formula; every published fact the twin could not meet, with the
    value achieved beside the value published; and every fact the
    contract calls approximated, with the value achieved beside the
    value published, the two ends of the range this method promises for
    it, and whether the twin landed inside.

    What it says only on the runs it is true of, and why that one is
    conditional: that the description was made with the smallest group
    size LOWERED below the default, what a group that small can reveal
    about a person, and that the twin holds those counts too (owner
    ruling 2026-08-14, plan amendment A-P3-11). `_lowered_floor_lines`
    carries the reasoning. On a description made at the default floor
    this report's bytes are exactly what they were before that section
    existed.
    """
    if twin.unshown[2]:
        twin = _averages_shortened(twin)
    if twin.codes:
        twin = _codes_shortened(twin)
    if twin.unshown[0] or twin.unshown[1]:
        twin = _numbers_of_few_unshown(twin)
    lines = [
        _RULE,
        "synthtwin: your synthetic twin, and what it carries",
        _RULE,
        "",
        "This report describes the twin table written beside it. The twin",
        (
            f"has {twin.n_rows} row(s) and {len(twin.names)} column(s), in "
            f"the description's own"
        ),
        "order. Read this before you use the twin, and keep the two files",
        "together: this is the only place that says which facts the twin",
        "holds exactly, which it holds approximately, and which it does not",
        "hold at all.",
        "",
    ]
    lines = lines + _seed_lines(twin) + [""]
    lines = lines + _header_lines(profile) + [""]
    lines = lines + _encoding_lines(profile)
    lines = lines + _workbook_lines(profile)
    # HIGH IN THE PAGE, and before the sections a person skims for their
    # own column. It is a fact about what the reader is holding, so it
    # goes where a reader who stops after one screen still meets it.
    # Nothing at all -- not even a blank line -- on an ordinary run, so
    # that the bytes of a report made under the default floor are the
    # bytes they were before this section existed.
    lowered = _lowered_floor_lines(profile)
    if lowered:
        lines = lines + [""] + lowered
    # AND THE SAME PLACE FOR THE SAME REASON (plan P4-D341): what the
    # reader is holding, high enough in the page to meet a reader who
    # stops after one screen, and nothing at all where the description
    # carries no such note.
    population = _small_population_lines(profile)
    if population:
        lines = lines + [""] + population
    # ...AND WHO THE ROWS ARE ABOUT, where a repeating record number's question
    # is open and no person column is named (lane VALUES): nothing otherwise.
    unnamed = _person_not_named_lines(profile)
    if unnamed:
        lines = lines + [""] + unnamed
    block = _between_columns_lines(profile, twin)
    lines += [
        "",
        _RULE,
        # ON A TWIN OF A DESCRIPTION THAT CARRIES A CHAIN the block takes
        # paragraph 1's place, so the heading over it says what follows
        # (lane CHON, plan P4-D464; LANE ST RULINGS 2 (5)); every other twin
        # keeps it word for word.
        CHAINED_HEADING if block else "THREE THINGS THAT ARE TRUE OF EVERY TWIN THIS VERSION BUILDS",
        _RULE,
        "",
    ]
    # PARAGRAPH 2 BY WHETHER THE DESCRIPTION NAMES THE PERSON (lane DOCS):
    # the patient layer (`grain`) gives each twin person their rows in order.
    standing = _independence_lines(profile.relationships.grain is not None)
    if block:
        # ON A SWITCHED TWIN THE BLOCK TAKES PARAGRAPH 1'S PLACE (plan
        # P4-D458); paragraphs 2 and 3 stand word for word.
        second = 0
        while second < len(standing) and standing[second][:3] != "2. ":
            second = second + 1
        standing = standing[second:]
        # ...and where the description carries a chain, paragraph 3 says
        # the twin can show a relationship the table does not have (lane
        # CHON's repair 1, LANE CHON RULINGS 6 (1)(B)).
        if profile.relationships.ladder:
            standing = standing + _INVENTED_RELATIONSHIPS
    lines = lines + block + standing
    lines += [
        "",
        _RULE,
        "BEFORE YOU OPEN THE TWIN IN A SPREADSHEET",
        _RULE,
        "",
    ]
    lines = lines + _formula_lines(profile, twin)
    lines += [
        "",
        _RULE,
        "WHERE THE TWIN DOES NOT MATCH THE DESCRIPTION",
        _RULE,
        "",
    ]
    lines = lines + _deviation_lines(twin)
    lines += [
        "",
        _RULE,
        "HOW CLOSE THE APPROXIMATE FACTS CAME",
        _RULE,
        "",
    ]
    lines = lines + _approximation_lines(twin)
    lines += [
        "",
        _RULE,
        "COLUMN BY COLUMN: WHAT ONLY THE DESCRIPTION HOLDS",
        _RULE,
        "",
        # THIS PREAMBLE USED TO SAY, FLATLY, THAT THE TWIN REPRODUCES THE
        # VALUES (review item P4-C1-F2). It does where your description
        # publishes values; where it publishes none the cells are
        # synthtwin's own, and a page that says both without saying which
        # is which hands the reader two answers to one question.
        "Where your description publishes values, the twin writes them and",
        "reproduces the counts. Where it publishes none, the cells are",
        "synthtwin's own -- each block below says which of its cells are",
        "which. What no twin can carry -- what was held back as too rare",
        "to publish, and how synthtwin read each column -- is recorded",
        "here, once per column.",
        "",
    ]
    # AND THE EMPTY CELLS LEFT THAT LIST (residual R-P4-70). The
    # sentence above named "how your table wrote the cells it left
    # empty" among the things no twin can carry, which was true of
    # version 5 and stopped being true when P4-D6.1 made the twin write
    # each published spelling at its count. A reader deciding which
    # file carries their own word for "no value" was told the wrong
    # one.
    #
    # SAID ONLY WHERE IT IS TRUE OF THIS DESCRIPTION. Printed flatly it
    # would tell the reader of a table whose holes are all blanks or
    # judged stand-ins that their twin carries spellings, while every
    # column block below said the opposite -- one page, two answers,
    # which is the defect this landing is also closing elsewhere.
    if _any_spelling_travels(profile):
        lines += [
            "How your table wrote the cells it left empty is recorded here",
            "too -- and this twin CARRIES some of those spellings rather",
            "than leaving them behind, so each block below marks, spelling",
            "by spelling, which ones it writes and which it leaves as",
            "empty cells.",
            "",
        ]
    # The description's columns and the twin's outcomes are the same
    # list in the same order -- the schema order the contract fixes and
    # the generator consumes (S3) -- so the two are walked by position.
    for place in range(len(profile.columns)):
        column = profile.columns[place]
        lines = lines + _column_lines(
            column,
            twin.outcomes[place],
            _notes_for(profile, column.name),
            profile.settings.small_cell_floor,
            profile,
            twin.unshown,
        )
    # The count of what this twin invented, after the blocks that name it
    # column by column and before the page turns to what the report is
    # not (plan P4-D2 item 2). It prints on every run, whatever the
    # count is, for the reason the spreadsheet count prints on every run:
    # a number nobody sees until somebody suspects it is a number nobody
    # sees.
    whole, part, again = _made_up_counts(profile, twin)
    lines += [
        _RULE,
        "HOW MUCH OF THIS TWIN SYNTHTWIN MADE UP",
        _RULE,
        "",
        (
            f"{whole} of the {len(profile.columns)} column(s) hold nothing "
            f"but values"
        ),
        (
            f"synthtwin made up. {part} more column(s) hold some made-up "
            f"cells beside"
        ),
        "values your description publishes. The column blocks above say which",
        "columns those are and how many cells each one holds.",
        "",
    ]
    # ...AND THE COLUMNS WHOSE HELD-BACK CELLS THE RECORD WROTE AGAIN, counted apart and
    # never as made up (the landing of 40f, after lane FIX-A's decision 1).
    if again:
        lines += [
            f"In {again} more column(s) the record kept on this computer wrote",
            "again, in your column's own forms, the cells your description does",
            "not publish: they can be your table's own rarer values, and they are",
            "not counted above.",
            "",
        ]
    lines += [
        "Values synthtwin made up were built to meet the facts your",
        "description publishes and nothing else; where the twin could not",
        "meet one, the sections above name it. They are not your data, and",
        "a number computed from them is a number about synthtwin.",
        "",
        _RULE,
        "WHAT THIS REPORT IS NOT, AND WHAT TO RUN FOR THE OTHER THING",
        _RULE,
        "",
    ]
    lines = lines + _verdict_lines()
    lines = lines + ["", _RULE, ""] + _handling_lines()
    # The lines are joined by hand: the offline policy accepts a text
    # method only with arguments it has resolved, and a list built while
    # the program runs is not one (plan D6.2).
    text = ""
    for line in lines:
        text = text + line + _NEWLINE
    return text
