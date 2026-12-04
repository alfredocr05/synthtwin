"""What a run needs, read from the table's size before any hour of work (lane SCALE).

WHY THIS MODULE EXISTS. A table of tens of millions of rows takes hours
to describe and, held as synthtwin holds it today, more memory than an
ordinary computer has. A run that starts anyway either fails after hours
-- out of memory, the computer swapping to a standstill -- or finishes
on a computer nobody could use meanwhile. So before any hour of work the
command weighs what this table will need against this computer's
installed memory (`computer.installed_memory`) and says it in plain
words; where the memory cannot hold the run, it STOPS before starting
and says why and what to do. It never quietly does less work to fit:
nothing here changes what a run describes, builds or checks.

WHAT IS PREDICTED. For each step a person runs -- describing the table
(`profile`, one round; a later round of answers takes about as long
again, its relations fit kept: `answered_round_of`), building the twin
(`generate`), checking it (`validate`) and the five twin-versus-real
checks -- the seconds and the peak memory, from the table's rows and
columns:

- seconds: a fixed part, and a part a cell (a row of a column) taken at
  the LARGEST size measured, grown past it by the growth measured between
  the largest sizes (`Step.growth`), so a step that grows faster than its
  rows is predicted to keep doing so, and grown with the columns by the
  power measured from 50 to 150 columns (`Step.column_power`: a wider
  table's cell costs more, its columns being read against one another);
  and, for the description, the relations fit's part, a part a fitted row
  (at most `FIT_SAMPLE_ROWS`, the fit's own sample) a SQUARE of the
  columns (lane WIDE): every column is screened against every column
  before it, and each column's own fit is held to `PARENT_CAP` parents (and
  `PARENT_LATE` more its conditional pass may add), so
  past the widths where the cap binds the fit grows as the square of its
  columns. MEASURED (lane WIDE, the fit alone at 4,000 rows): 2.0 to 2.1
  from 50 to 100 columns and 1.4 to 1.8 from 100 to 150 on two invented
  tables whose numbers stay in range; the 3.2 lane SCALE measured on the
  `dense` shape between 50 and 150 columns came of that shape's numbers
  passing 1e99 and then binary64 from about the twenty-fourth number on
  (written `inf` in most cells past the sixtieth), each number's presence
  then fitted on twelve parents: a cube extrapolated from it put 300
  columns at 6 hours and 1,000 at 222 hours of fit at 20,000 rows, where
  a 302-column table measured 0.66 hours (lane W5-302). The square is
  anchored on the same two measured `dense` points (50 and 150 columns),
  so it still errs on the long side for a table whose numbers stay in range;
- peak memory: a fixed part and a part a column, beside the larger of a
  part a cell and, for the description, the fit's part a fitted row (a
  part of its own, `Step.fit_row_bytes`, and a part a column: lane WIDE,
  MEASURED, 57 bytes a fitted row a further column between 50 and 150
  columns at 20,000 rows, and 5.4 kilobytes a further fitted row at 50
  columns between 20,000 and 200,000 rows; the 150 bytes a fitted row a
  column held before put 300 columns at 20,000 rows at 1.8 GB where a
  302-column table measured 0.7 GB, lane W5-302) (the two peaks fall at
  different moments of the step), and,
  for a step whose peak a cell costs more at middling sizes than at the
  largest (validate and the checks read a whole table of text until the
  reader's own bound reads it in groups of columns; the twin's columns
  are worked on whole beside the finished ones), that part, capped
  (`Step.whole_mebibytes_most`; MEASURED: about 40 to 60 bytes a cell at
  100,000 to 200,000 rows, falling to 20 to 30 at 2,000,000); with
  `MEMORY_MARGIN_PERCENT` more.

The constants are measured on the lane's laptop (an Apple M4, one
process a step, the invented dense table of
`tools/measurements/kpi_inside_scale.py` from 20,000 to 2,000,000 rows
at 50 columns and at 150 columns at 20,000 rows; lane SCALE's report
gives every point) and written beside each. Past the sizes measured the
figures are EXTRAPOLATIONS, wider ones the more so, and the words say
"expected", never "measured". A computer whose one
core is slower takes proportionally longer (a typical office or virtual
Windows desktop is about one and a half to two and a half times slower a
core: an assumption, not measured here), which the words say.

WHAT IS NOT PREDICTED. A workbook's or another system's file's size on
disk does not say how large its table is, so `reading.glance` gives
nothing for one and no check is made before it is read. The figures are
for the shipped route (the inside record on); they hold no reading of
how many people the table holds or of its columns' kinds, which move
both figures by a factor the measurements bound but do not fix: the
memory is therefore taken at the measured peak with a margin, the side
the check errs on.

THE LIMIT. A step whose predicted peak passes `BUDGET_SHARE_NUMERATOR`
/ `BUDGET_SHARE_DENOMINATOR` of the installed memory is over this
computer's limit (the rest is for the system and the programs beside
it). Where the memory cannot be read (Windows: `computer.installed_memory`
says None), no limit is decided; the words give the need and the person
compares it.

SAFE BY DESIGN (lane WIDE-2; the outside review of release 38, item 5).
The constants above were measured on one invented table whose cells are
four bytes long on average, before the ties were read on every row up to
`TIE_ROWS` (lane STATS-E), and the check read no cell's width: it let
200,000 rows by 300 columns of six-decimal readings followed by 64
redundant noughts start on 8 GB at 5.5 GB predicted, where the ties'
texts alone hold more than 9 GB. So the memory is now predicted from what
the table's own opening shows of its CELLS (`Cells`, read by
`reading.glance`: the mean bytes a cell, the widest character, and which
columns repeated no spelling in the records read), on four rules:

1. A cell's text is held as Python holds it (`text_bytes`: CPython 3.11's
   layout, the largest of the versions synthtwin runs on), and every part
   that holds texts grows with it past the measured tables' width
   (`MEASURED_CELLS`): the reading's cells held at once, up to the most
   the reading holds (`READING_WALK_BYTES`, `READING_GROUP_BYTES`), and a
   twin's text read or written whole, up to its step's bound; and the
   reading's second reader holds a piece of the file as texts
   (`PIECE_CELLS`, `PIECE_TEXT_COPIES`, measured), whatever its rows.
2. Parts held AT ONCE are ADDED, never the larger taken: through the
   relations fit the description holds the fit's columns, every modelled
   and record-number column's cells on the ties' rows, and the group of
   the table the reading holds, together.
3. A part the code bounds by ROWS is counted from that bound: the ties'
   cells on `TIE_ROWS` rows (`inside_dates.TIE_ROWS`), the fit's on
   `FIT_SAMPLE_ROWS`, and, for a table the keyed zone reads, every column
   as text on `KEYED_ROWS` rows (`cli._KEYED_ZONE_MOST_ROWS`).
4. TWO FIGURES, and which of them decides what. The EXPECTED peak counts
   a pointer a row a column and one text a different spelling of each
   column (`texts_a_row`: a column's spellings estimated from the opening
   by `reading.glance`, every row's where none repeated; a column whose
   spellings repeat is held as one text a spelling: `inside_dates.
   tie_cells`); it decides the refusal. The peak AT MOST counts the ties'
   cells as all different and the keyed zone as read, which the opening
   cannot show either way (a sorted table's opening shows few of a sorted
   column's spellings); where it alone passes the limit, the run starts
   with a plain warning that it may not fit (`first_maybe_over`), never in
   silence. The twin's texts are counted the same way, and `generate`
   weighs them again on the description's own counts before its work.

THE WORKING COPIES HELD AS VALUES (lane WIDE-3). Through the relations
fit the description now holds each modelled column's values on the fit's
rows and its cells on the ties' rows as their values (a number in 8 bytes
or as a place of a byte or two among its different values, a label's code
in a byte or two), never as Python lists of floats and texts: the fit's
part a fitted row a column (`Step.fit_bytes`) and a tie's part a row
(`TIE_VALUE_BYTES`, `TIE_CODE_BYTES`) are measured on that code, a column
the opening reads as plain numbers (`Cells.numbers`) holds no tie's text
whatever its cells' length or how many differ, and the dates census held
beside the fit is counted (`CENSUS_ROW_BYTES`). The fit's part a fitted
row (`Step.fit_row_bytes`: each response's own design and fits, held
while it is fitted, one response at a time) is measured on the health-like
mix of codes of up to 15 levels, whose designs are wider than the dense
table's.

And past the sizes measured -- more than `MEASURED_ROWS_MOST` rows, more
than `MEASURED_COLUMNS_MOST` columns, or cells longer than
`MEASURED_CELL_BYTES_MOST` bytes on average or of characters past ASCII --
the peak AT MOST carries `UNMEASURED_MARGIN_PERCENT`, not
`MEMORY_MARGIN_PERCENT`: what was never measured warns, and the
refusal stays on what was.

Guarantees: every function is a fixed function of its arguments; no
file, no clock, no network, no process. Raises TypeError for a row or
column count that is not a whole number of nought or more, and for cells
(`Cells`) whose figures are not figures of nought or more.
"""

import dataclasses

# The measured size every part a cell is taken at: the largest table the
# proof runs described end to end (2,000,000 rows by 50 columns).
MEASURED_ROWS = 2_000_000
MEASURED_COLUMNS = 50

# The relations fit's sample, its rows at most (`inside_relations.SAMPLE_CAP`,
# repeated here so this module imports nothing).
FIT_SAMPLE_ROWS = 200_000

# The share of the installed memory one step may take before the check
# calls the run over this computer's limit: the rest is the system's and
# the other programs'.
BUDGET_SHARE_NUMERATOR = 3
BUDGET_SHARE_DENOMINATOR = 4

# What is added to each predicted peak: the peaks measured move with the
# table's kinds of columns and with what else the computer holds.
MEMORY_MARGIN_PERCENT = 25

# ...and what the peak AT MOST carries past the sizes measured (lane
# WIDE-2): a table of more rows, more columns or longer cells than any
# measured is an extrapolation, and the run is told it may not fit.
UNMEASURED_MARGIN_PERCENT = 50

# THE SIZES MEASURED: the largest table described end to end (2,000,000
# rows, lane SPEED-2M), the widest (302 columns at 20,000 rows, lane
# W5-302), and the longest cells (lane WIDE-2: 20,000 rows of 50 and of
# 150 columns, every number cell followed by 64 noughts, 37 and 46 bytes a
# cell on average).
MEASURED_ROWS_MOST = 2_000_000
MEASURED_COLUMNS_MOST = 302
MEASURED_CELL_BYTES_MOST = 37.0

MEBIBYTE = 1024 * 1024

# THE CELLS' TEXT, HELD (lane WIDE-2), as CPython 3.11 lays it out -- the
# largest of the versions synthtwin runs on (3.12 drops eight bytes of it):
# a text of ASCII characters is an object of 49 bytes and a byte a
# character, any other an object of at most 76 bytes and up to four bytes a
# character; each is allocated in blocks of `TEXT_BLOCK_BYTES`, and a list
# holds it by a pointer of `POINTER_BYTES`.
TEXT_ASCII_BYTES = 49
TEXT_OTHER_BYTES = 76
TEXT_BLOCK_BYTES = 16
POINTER_BYTES = 8

# What the reading holds a cell at beside its text (`reading._CELL_BYTES`:
# its place in the column's list and its quoting flag), and the most cells'
# bytes it holds at once: a walk of groups (`reading.WALK_BYTES`), and one
# group while a column is described and while the record reads the table
# (`reading.GROUP_BYTES`). Repeated here so this module imports nothing;
# `tests/test_start_check.py` holds them equal to the reading's.
READING_CELL_BYTES = 9
READING_WALK_BYTES = 768 * MEBIBYTE
READING_GROUP_BYTES = 256 * MEBIBYTE

# The rows the ties' cells are held on through the relations fit
# (`inside_dates.TIE_ROWS`: each modelled and record-number column's cells,
# every row up to it, else that many spread), and the rows on which the
# keyed zone holds every column of a keyed table as text
# (`cli._KEYED_ZONE_MOST_ROWS`); repeated and held equal as above.
TIE_ROWS = 200_000
KEYED_ROWS = 250_000

# THE WORKING COPIES HELD AS VALUES (lane WIDE-3). Through the relations fit
# the description holds each modelled column's cells on the ties' rows as
# what a tie reads of them (`inside_dates.TieHeld`): a number's value in 8
# bytes and a byte saying it holds one (`TIE_VALUE_BYTES`), a label's code
# in one or two bytes (`TIE_CODE_BYTES`) and one text a different spelling;
# only the record-number columns the identities read are held as texts (a
# pointer a row, a text a spelling). So a column its opening reads as plain
# numbers (`Cells.numbers`) costs `TIE_VALUE_BYTES` a row and no text,
# however many of its cells differ; a column of words whose spellings
# repeat a code a row and a text a spelling; one of a different word on
# every row (a record number) a pointer and a text a row; and where the
# opening does not say which columns are numbers, every column costs the
# most of each. A numeric record number (a medical record number written
# as figures) is held as text too; the margin carries it (16 MB a column at
# 200,000 rows).
TIE_VALUE_BYTES = 9
TIE_CODE_BYTES = 2

# THE DATES CENSUS (`inside_dates.Census`, lane IN-8), held through the fit
# too and never counted on its own before: each column of two to ten words
# (`inside_dates.PARENT_LEVELS`) a byte a row of the WHOLE table
# (`CENSUS_WORD_BYTES`, `inside_dates.CensusWords`, lane WIDE-3; a pointer
# a row before), each date column as two pointers (its days and its
# seconds). A column's estimated count of spellings says which columns are
# such words (`census_share`); a date column is not told by its opening,
# and the margin carries a few (3 MB a date column at 200,000 rows); the
# peak at most counts a pointer a row of every column (`CENSUS_ROW_BYTES`).
CENSUS_WORD_BYTES = 1
CENSUS_ROW_BYTES = 8
CENSUS_WORDS_MOST = 10

# How many texts of one column a step that reads a table holds while it
# works on that column, beside the reading's (the column's cells and a copy
# of each, as a reader trims them): every row's, past the reading's bound.
COLUMN_TEXT_COPIES = 2

# THE READING'S SECOND READER (lane WIDE-2, MEASURED). The reading checks
# every value against pandas, a piece of the file at a time
# (`reading._check_against_pandas`): a piece is at most `PIECE_CELLS` cells
# (`reading._pandas_rows_a_piece`: rows a power of two under 1,048,576 over
# the width), whatever the table's rows, and pandas holds it as about
# `PIECE_TEXT_COPIES` texts a cell. Measured on the `bounded` shape at
# 20,000 x 50 read in groups: 151, 185 and 531 MB above the process for 3.6,
# 6.0 and 36 bytes a cell (2.0, 2.4 and 4.9 texts a cell); 221 MB read whole
# at 36 bytes. A file of notes a kilobyte long a cell takes about 5 GB here.
PIECE_CELLS = 1_048_576
PIECE_TEXT_COPIES = 5


@dataclasses.dataclass(frozen=True)
class Cells:
    """What a table's cells cost to hold, as its opening shows them (lane WIDE-2, `reading.glance`).

    ``mean_bytes`` is the mean bytes a cell as the file writes it (its
    quotation marks and the delimiters left out); ``character_bytes`` 1
    where every byte read was ASCII, else the most bytes Python can hold
    one of its characters in (2, or 4 where a character past the Basic
    Multilingual Plane may stand); ``unique_share`` the share of columns
    of which no spelling came twice in the records read, and
    ``unique_bytes`` those columns' mean bytes a cell; ``columns``, where
    given, each column's count of different spellings over the whole
    table (infinity: a spelling of its own on every row, at any size) and
    its mean bytes a cell (estimated from the opening by `reading.glance`,
    or a description's own counts), which then supersedes the share; and
    ``numbers``, where given (one a column, as ``columns``), whether every
    cell of the column the opening read was one plain number (lane WIDE-3:
    such a column's working copies are held as values, never as texts).
    Estimates read from the first lines, never a count of the file.
    """

    mean_bytes: float
    character_bytes: int = 1
    unique_share: float = 1.0
    unique_bytes: float = 0.0
    columns: "tuple[tuple[float, float], ...]" = ()
    numbers: "tuple[bool, ...]" = ()


# THE CELLS OF THE TABLE EVERY CONSTANT BELOW WAS MEASURED ON: the scale
# harness's `dense` shape at 50 columns, as `reading.glance` reads its
# opening at 20,000 rows (lane WIDE-2): 4.2 bytes a cell on average, ASCII,
# one column of 50 repeating no spelling (its record number, 7 bytes a
# cell). A table whose cells are no longer and no more often different
# costs what was measured; a longer or more different one costs more.
MEASURED_CELL_BYTES = 4.22
MEASURED_CELLS = Cells(MEASURED_CELL_BYTES, 1, 0.02, 7.0)


def _figure(value: object, what: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not value >= 0.0 or value == float("inf"):
        raise TypeError(f"{what} is a figure of nought or more")
    return float(value)


def _cells_checked(cells: Cells) -> Cells:
    try:
        _figure(cells.mean_bytes, "a cell's mean bytes")
    except AttributeError as error:
        raise TypeError("the cells are described by sizing.Cells") from error
    _figure(cells.unique_bytes, "a cell's mean bytes")
    if _figure(cells.unique_share, "a share of columns") > 1.0:
        raise TypeError("a share of columns is at most one")
    for spellings, width in cells.columns:
        if spellings != float("inf"):
            _figure(spellings, "a count of spellings")
        _figure(width, "a cell's mean bytes")
    if cells.character_bytes not in (1, 2, 4):
        raise TypeError("a character is held in 1, 2 or 4 bytes")
    return cells


def texts_a_row(cells: Cells, columns: int, rows: int) -> float:
    """The texts a row of ``columns`` columns holds, where each column holds one text a different spelling among ``rows`` rows.

    A column of K different spellings held on ``rows`` rows holds K texts
    (`inside_dates.tie_cells`: one text a spelling), at most one a row: a
    row's share of them is min(K, rows) / rows. Read per column from
    ``cells.columns`` where given (their mean taken, times ``columns``),
    else as ``cells.unique_share`` of the columns holding a text a row and
    the rest none. Raises TypeError for counts that are not whole numbers.
    """
    many = float(_whole(columns, "a column count"))
    held = float(max(1, _whole(rows, "a row count")))
    if cells.columns:
        each = 0.0
        for spellings, width in cells.columns:
            share = 1.0 if spellings == float("inf") else min(_figure(spellings, "a count of spellings"), held) / held
            each = each + share * text_bytes(width, cells.character_bytes)
        return many * each / len(cells.columns)
    if cells.unique_share <= 0.0:
        return 0.0
    return many * cells.unique_share * text_bytes(cells.unique_bytes, cells.character_bytes)


def _numbers_known(cells: Cells) -> bool:
    """Whether ``cells`` says, column by column, which columns are numbers (`Cells.numbers` beside `Cells.columns`)."""
    return bool(cells.numbers) and len(cells.numbers) == len(cells.columns)


def worded_texts_a_row(cells: Cells, columns: int, rows: int) -> float:
    """`texts_a_row` of the ties' sources (lane WIDE-3): a column read as numbers holds no text (`TieHeld` holds its
    values), every other one a text a different spelling; where ``cells`` does not say which columns are numbers,
    every column is counted (`texts_a_row`). Raises TypeError for counts that are not whole numbers."""
    if not _numbers_known(cells):
        return texts_a_row(cells, columns, rows)
    many = float(_whole(columns, "a column count"))
    held = float(max(1, _whole(rows, "a row count")))
    each = 0.0
    for (spellings, width), number in zip(cells.columns, cells.numbers):
        if number:
            continue
        share = 1.0 if spellings == float("inf") else min(_figure(spellings, "a count of spellings"), held) / held
        each = each + share * text_bytes(width, cells.character_bytes)
    return many * each / len(cells.columns)


def tie_bytes_a_row(cells: Cells, columns: int) -> float:
    """What the ties' sources hold a row beside their texts (lane WIDE-3): `TIE_VALUE_BYTES` a column read as numbers,
    `TIE_CODE_BYTES` a column of words whose spellings repeat, `POINTER_BYTES` (the most of the two) a column of a word
    of its own on every row; `TIE_VALUE_BYTES` a column where ``cells`` does not say which columns are numbers."""
    many = float(_whole(columns, "a column count"))
    if not _numbers_known(cells):
        return many * TIE_VALUE_BYTES
    each = 0.0
    for (spellings, _width), number in zip(cells.columns, cells.numbers):
        each = each + (TIE_VALUE_BYTES if number else (POINTER_BYTES if spellings == float("inf") else TIE_CODE_BYTES))
    return many * each / len(cells.columns)


def worded_share(cells: Cells) -> float:
    """The share of columns not read as numbers (`Cells.numbers`): 1.0 where it is not known."""
    if not _numbers_known(cells):
        return 1.0
    return sum(1 for number in cells.numbers if not number) / len(cells.numbers)


def census_share(cells: Cells) -> float:
    """The share of columns the dates census holds a row of (lane WIDE-3): those whose estimated spellings are two to
    `CENSUS_WORDS_MOST` (`inside_dates.PARENT_LEVELS`); 1.0 where no column's spellings are known."""
    if not cells.columns:
        return 1.0
    held = sum(1 for spellings, _width in cells.columns if 2.0 <= spellings <= float(CENSUS_WORDS_MOST))
    return held / len(cells.columns)


def text_bytes(mean_bytes: float, character_bytes: int = 1) -> float:
    """What one cell's text of ``mean_bytes`` bytes costs held, at most: CPython 3.11's object, its characters at ``character_bytes`` each, rounded up to a block."""
    width = _figure(mean_bytes, "a cell's mean bytes")
    if character_bytes == 1:
        return TEXT_ASCII_BYTES + width + (TEXT_BLOCK_BYTES - 1)
    if character_bytes not in (2, 4):
        raise TypeError("a character is held in 1, 2 or 4 bytes")
    return TEXT_OTHER_BYTES + character_bytes * width + (TEXT_BLOCK_BYTES - 1)


def measured_size(rows: int, columns: int, cells: "Cells | None" = None) -> bool:
    """Whether a table of ``rows`` by ``columns`` and ``cells`` lies inside the sizes measured (`MEASURED_ROWS_MOST`, `MEASURED_COLUMNS_MOST`, `MEASURED_CELL_BYTES_MOST`)."""
    seen = _cells_checked(cells if cells is not None else MEASURED_CELLS)
    return (_whole(rows, "a row count") <= MEASURED_ROWS_MOST and _whole(columns, "a column count") <= MEASURED_COLUMNS_MOST
            and seen.mean_bytes <= MEASURED_CELL_BYTES_MOST and seen.character_bytes == 1)


@dataclasses.dataclass(frozen=True)
class Step:
    """One step's measured cost: its seconds and its peak memory, a fixed part and the parts that grow.

    ``seconds_fixed`` and ``mebibytes_fixed`` are what the step takes on a
    table of no rows; ``microseconds_a_cell`` and ``bytes_a_cell`` its part
    a cell at `MEASURED_ROWS` rows and `MEASURED_COLUMNS` columns;
    ``growth`` the exponent by which its part a cell grows with the rows
    past `MEASURED_ROWS` (0 where it grew as the rows did);
    ``column_power`` the exponent by which its part a cell's seconds grow
    with the columns; ``mebibytes_a_column`` its memory a column;
    ``fit_microseconds`` the relations fit's seconds, in millionths, a
    fitted row a square of the columns, ``fit_bytes`` its memory a fitted
    row a column and ``fit_row_bytes`` a fitted row (all nought for a step
    that fits nothing);
    ``whole_bytes_a_cell`` the memory a cell of a table read whole holds as
    text, and ``whole_mebibytes_most`` the most it holds read in groups;
    ``reads_a_table`` whether the step reads a table's cells as text (the
    description, the check, the five checks: the reading's cells held at
    once grow with a cell's length, rule 1); ``holds_the_twin`` whether it
    holds the twin's every cell as text (`generation.Twin`: a cell a text,
    one text a spelling where the draw shares it), so a column whose cells
    all differ holds a text a row.
    """

    name: str
    words: str
    seconds_fixed: float
    microseconds_a_cell: float
    growth: float
    mebibytes_fixed: float
    bytes_a_cell: float
    column_power: float = 0.0
    mebibytes_a_column: float = 0.0
    fit_microseconds: float = 0.0
    fit_bytes: float = 0.0
    fit_row_bytes: float = 0.0
    whole_bytes_a_cell: float = 0.0
    whole_mebibytes_most: float = 0.0
    reads_a_table: bool = False
    holds_the_twin: bool = False


# THE STEPS, MEASURED (lane SCALE's ladder and the 2,000,000 x 50 proof
# run of lane SPEED-2M, report 2; each constant is the lane report's). The
# relations fit's memory (lane WIDE-3, the fit alone under tracemalloc on
# the health-like mix, its columns held as values): 14.2 bytes a fitted row
# a further column between 100 and 300 columns at 5,000 rows (release 38:
# 28.2), and 6,012 bytes a further fitted row between 5,000 and 20,000 rows
# at 100 columns (release 38: 4,914; each response's design and fits, one
# response at a time, read on that table's codes of up to 15 levels; the
# 2,600 bytes held before were read on the dense table's labels of five)
# -- taken as 16 and 6,400 bytes.
STEPS = (
    Step("profile", "describing the table (one round of questions)", 60.0, 120.0, 0.08, 250.0, 24.0,
         column_power=0.45, mebibytes_a_column=1.2, fit_microseconds=4.5, fit_bytes=16.0, fit_row_bytes=6400.0,
         reads_a_table=True),
    Step("generate", "building the twin", 10.0, 125.0, 0.28, 70.0, 39.0, column_power=0.15, mebibytes_a_column=0.75,
         whole_bytes_a_cell=40.0, whole_mebibytes_most=600.0, holds_the_twin=True),
    Step("validate", "checking the twin", 10.0, 90.0, 0.05, 145.0, 27.0, column_power=0.30, mebibytes_a_column=1.4,
         whole_bytes_a_cell=60.0, whole_mebibytes_most=600.0, reads_a_table=True),
    Step("checks", "the five twin-versus-real checks", 10.0, 11.5, 0.15, 150.0, 21.0, column_power=0.30,
         mebibytes_a_column=1.0, whole_bytes_a_cell=60.0, whole_mebibytes_most=600.0, reads_a_table=True),
)


@dataclasses.dataclass(frozen=True)
class Need:
    """What one step needs: its predicted seconds, its EXPECTED peak memory in bytes, and its peak AT MOST.

    ``peak_bytes`` decides a refusal; ``most_bytes`` (never less) counts
    what the table's opening could not show -- every column's cells all
    different, and the keyed zone read -- and, past the sizes measured, a
    wider margin, and decides a warning; ``measured`` says whether the
    table lies inside the sizes measured (`measured_size`), and
    ``unshown`` whether the peak at most counts more than the expected
    one before its margin (what the opening could not show).
    """

    step: Step
    seconds: float
    peak_bytes: int
    most_bytes: int = 0
    measured: bool = True
    unshown: bool = False


def _whole(value: object, what: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise TypeError(f"{what} is a whole number of nought or more")
    return value


def need_of(step: Step, rows: int, columns: int, fitted: bool = True, cells: "Cells | None" = None) -> Need:
    """``step``'s predicted seconds and peak memory on a table of ``rows`` by ``columns`` whose cells are ``cells``.

    The part a cell is the measured one up to `MEASURED_ROWS` rows and
    grows by ``step.growth`` past it; the relations fit's part is counted
    where ``fitted`` (False: a round of answers whose fits are kept). The
    memory follows the module's four rules (SAFE BY DESIGN), ``cells``
    being `MEASURED_CELLS` where None (a description, which shows no
    cell): what holds texts grows with a cell's text past the measured
    width; the parts the relations fit's pass holds at once -- the fit's
    columns, the ties' cells and the reading's group -- are added; the
    ties' part counts a text a row for the share of columns whose opening
    repeated no spelling (expected) or for every column (at most), and the
    keyed zone's columns enter the peak at most. Each peak carries
    `MEMORY_MARGIN_PERCENT` more; past the sizes measured the peak at most
    carries `UNMEASURED_MARGIN_PERCENT`. Raises TypeError for a count that is not a whole
    number of nought or more, or cells that are not `Cells` of figures of
    nought or more.
    """
    rows = _whole(rows, "a row count")
    columns = _whole(columns, "a column count")
    seen = _cells_checked(cells if cells is not None else MEASURED_CELLS)
    count = float(rows) * float(columns)
    sampled = float(min(rows, FIT_SAMPLE_ROWS))
    grown = 1.0
    if rows > MEASURED_ROWS and step.growth > 0.0:
        grown = (float(rows) / float(MEASURED_ROWS)) ** step.growth
    if columns > MEASURED_COLUMNS and step.column_power > 0.0:
        grown = grown * (float(columns) / float(MEASURED_COLUMNS)) ** step.column_power
    seconds = step.seconds_fixed + count * step.microseconds_a_cell * grown / 1_000_000.0
    if fitted:
        width = float(columns)
        seconds = seconds + sampled * width * width * step.fit_microseconds / 1_000_000.0
    # RULE 1: a cell's text as held, against the measured tables'.
    text = text_bytes(seen.mean_bytes, seen.character_bytes)
    measured_text = text_bytes(MEASURED_CELLS.mean_bytes, MEASURED_CELLS.character_bytes)
    longer = max(0.0, text - measured_text)

    def held_at_once(each: float, most: float) -> float:
        return min(count * (READING_CELL_BYTES + each), most)

    described = count * step.bytes_a_cell
    group_more = 0.0
    if step.reads_a_table:
        # ...the reading's cells held at once, and the column a step works on, its cells and a copy of them.
        described = described + max(0.0, held_at_once(text, READING_WALK_BYTES)
                                    - held_at_once(measured_text, READING_WALK_BYTES))
        described = described + float(rows) * COLUMN_TEXT_COPIES * longer
        group_more = max(0.0, held_at_once(text, READING_GROUP_BYTES) - held_at_once(measured_text, READING_GROUP_BYTES))
    held = described
    most = described
    if step.holds_the_twin:
        # ...the twin's texts, past the measured table's: a text a different spelling of each column (expected); at
        # most every cell its own, where no column's count of spellings is known (a description's own counts are,
        # and `generate` weighs itself on them before its work).
        measured_row = texts_a_row(MEASURED_CELLS, columns, rows)
        held = described + float(rows) * max(0.0, texts_a_row(seen, columns, rows) - measured_row)
        every_row = texts_a_row(seen, columns, rows) if seen.columns else float(columns) * text
        most = described + float(rows) * max(0.0, every_row - measured_row)
    if step.reads_a_table:
        # ...and, while the table is read, the second reader's piece (freed before the description's work).
        piece = float(min(count, PIECE_CELLS)) * (POINTER_BYTES + text) * PIECE_TEXT_COPIES
        held = max(held, piece)
        most = max(most, piece)
    if step.fit_bytes > 0.0 or step.fit_row_bytes > 0.0:
        # RULES 2 AND 3: the fit's columns, the ties' cells, the dates census and the reading's group, held together;
        # the ties' cells held as values (lane WIDE-3), a text only for a column whose cells are not numbers.
        fit = sampled * (step.fit_row_bytes + float(columns) * step.fit_bytes) + group_more
        tie_rows = min(rows, TIE_ROWS)
        tied = float(tie_rows) * float(columns)
        census = float(rows) * float(columns)
        expected = (fit + census * census_share(seen) * CENSUS_WORD_BYTES
                    + float(tie_rows) * (tie_bytes_a_row(seen, columns) + worded_texts_a_row(seen, columns, tie_rows)))
        every = fit + census * CENSUS_ROW_BYTES + tied * (TIE_VALUE_BYTES + worded_share(seen) * (POINTER_BYTES + text))
        keyed = float(min(rows, KEYED_ROWS)) * float(columns) * (POINTER_BYTES + text) + held_at_once(
            text, READING_GROUP_BYTES)
        held = max(held, expected)
        most = max(most, every, keyed)
    whole = min(count * (step.whole_bytes_a_cell + (longer if step.whole_bytes_a_cell > 0.0 else 0.0)),
                step.whole_mebibytes_most * MEBIBYTE)
    fixed = (step.mebibytes_fixed + step.mebibytes_a_column * float(columns)) * MEBIBYTE
    inside = measured_size(rows, columns, seen)
    peak = (fixed + held + whole) * (100 + MEMORY_MARGIN_PERCENT) / 100.0
    at_most = (fixed + max(held, most) + whole) * (
        100 + (MEMORY_MARGIN_PERCENT if inside else UNMEASURED_MARGIN_PERCENT)) / 100.0
    return Need(step, seconds, int(peak), int(at_most), inside, most > held)


def needs_of(rows: int, columns: int, cells: "Cells | None" = None) -> "tuple[Need, ...]":
    """Every step's need on a table of ``rows`` by ``columns`` whose cells are ``cells`` (`need_of`), in the order a person runs them."""
    return tuple(need_of(step, rows, columns, cells=cells) for step in STEPS)


def answered_round_of(rows: int, columns: int, cells: "Cells | None" = None) -> Need:
    """A later round of the description (its answers), its relations fit kept: the description's need less the fit's time."""
    return need_of(STEPS[0], rows, columns, fitted=False, cells=cells)


def budget_of(installed: "int | None") -> "int | None":
    """The memory one step may take on a computer of ``installed`` bytes, or None where the memory was not read."""
    if installed is None:
        return None
    return _whole(installed, "an installed memory") * BUDGET_SHARE_NUMERATOR // BUDGET_SHARE_DENOMINATOR


# WHAT ONE CELL OF A WORKBOOK COSTS AT A RUN'S HEAVIEST STEP (lane FORMATS-1),
# measured on invented visits workbooks of 9 columns read, described, built
# and checked by `synthtwin twin` on the measuring Mac: 585 MB at its peak
# for 100,000 rows (900,000 cells) and 1,052 MB for 250,000 rows (2,250,000),
# about 274 MB and 346 bytes a cell; an OpenDocument sheet's markup costs
# about 70 bytes a cell more. Taken at 500 bytes a cell, a computer's budget
# holds what it was measured holding with room to spare: 8 GB, about 12.9
# million cells (a sheet of a million rows and 12 columns). A workbook's cell
# is held as an object of its own while its sheet is read, so it costs more
# than a delimited file's, which is read a group of columns at a time.
WORKBOOK_CELL_BYTES = 500


def workbook_cells_most(installed: "int | None") -> int:
    """How many cells of a workbook a run on a computer of ``installed`` bytes holds, its budget over `WORKBOOK_CELL_BYTES` (lane FORMATS-1).

    THE OWNER'S WORDS OF 2026-12-03: every workbook a researcher holds is
    read, never refused. The workbook reader's cell cap
    (`workbook.MAXIMUM_CELLS`, a million cells) bounds what a file built
    to exhaust a reader can cost; a run that knows its computer reads up to
    what that computer's memory holds instead. Where the memory was not
    read (`None`), an ordinary computer's (`ORDINARY_INSTALLED_BYTES`) is
    assumed. Guarantees: a fixed function of ``installed``; never below 0.
    """
    budget = budget_of(installed if installed is not None else ORDINARY_INSTALLED_BYTES)
    if budget is None:
        return 0
    return budget // WORKBOOK_CELL_BYTES


def first_over(needs: "tuple[Need, ...]", installed: "int | None") -> "Need | None":
    """The step of the largest peak among those passing this computer's budget (`budget_of`), or None (none does, or the memory was not read).

    The largest, so the words name the memory the whole run needs, not the
    first step's alone; the first such step in ``needs``' order on a tie.
    """
    budget = budget_of(installed)
    if budget is None:
        return None
    worst: "Need | None" = None
    for one in needs:
        if one.peak_bytes > budget and (worst is None or one.peak_bytes > worst.peak_bytes):
            worst = one
    return worst


def first_maybe_over(needs: "tuple[Need, ...]", installed: "int | None") -> "Need | None":
    """The step of the largest peak AT MOST among those whose peak at most passes this computer's budget, or None (lane WIDE-2).

    Read where `first_over` found none: a step whose expected peak fits
    but whose peak at most does not (every column's cells all different,
    the keyed zone read) MAY NOT FIT, and the run says so before it
    starts. None where none does, or where the memory was not read; the
    first such step in ``needs``' order on a tie.
    """
    budget = budget_of(installed)
    if budget is None:
        return None
    worst: "Need | None" = None
    for one in needs:
        most = max(one.most_bytes, one.peak_bytes)
        if most > budget and (worst is None or most > max(worst.most_bytes, worst.peak_bytes)):
            worst = one
    return worst


def gigabytes(size: int) -> str:
    """A size in bytes as a person reads a memory: '3.4 GB', '0.6 GB' (binary gigabytes, as a computer's memory is sold)."""
    return f"{_whole(size, 'a size') / (1024.0 * MEBIBYTE):.1f} GB"


def hours(seconds: float) -> str:
    """A duration as a person reads it: 'under a minute', 'about 25 minutes', 'about 3.5 hours'."""
    if seconds < 60.0:
        return "under a minute"
    if seconds < 3600.0:
        return f"about {int(round(seconds / 60.0))} minutes"
    return f"about {seconds / 3600.0:.1f} hours"


# WHAT A RUN WILL MEET ON THIS COMPUTER (lane MEM). The check above gives
# two lines: a step's expected peak past `budget_of` stops the run, and
# under it the run starts. A person needs a third answer between them: a
# computer is never running synthtwin alone, and the computer itself with
# the programs people keep open beside a long run -- a web browser, e-mail,
# an office program -- holds about `USUAL_PROGRAMS_BYTES` (an assumption,
# not measured here: about 2 to 3 GB for the computer itself and 1 to 2 GB
# for those programs, on macOS and Windows alike). So a run whose expected
# peak is past what is left once they are open (`open_room_of`), and within
# the budget, FITS ONLY IF THE OTHER PROGRAMS ARE CLOSED: it starts, and the
# person is told so before it does. The two lines that decide whether a
# run starts are not moved: `first_over` stops exactly what it stopped, and
# a run it lets start is the run it was. Where the memory is a limit set
# on this process alone (lane ENV: a notebook session, a batch job, a
# container, `computer.memory_limit`), those programs are not inside it --
# a notebook's browser runs on the person's own computer -- so the third
# answer is never given there (`open_room_of`'s ``limited``).
USUAL_PROGRAMS_BYTES = 4 * 1024 * MEBIBYTE

# The three answers (`room_of`), and the fourth where the memory cannot be
# read; `errors` holds a phrase for each, under these same words.
ROOM_FITS = "fits"
ROOM_CLOSE_OTHERS = "fits-if-others-closed"
ROOM_DOES_NOT_FIT = "does-not-fit"
ROOM_UNREAD = "memory-not-read"

# The memories computers are commonly sold with, in GB as a computer's
# memory is counted: where this computer's memory cannot be read (Windows),
# the words say what each of these would do with the run, and a computer's
# least memory is also said in the size a person would buy (`sold_size`).
SOLD_GIGABYTES = (8, 16, 24, 32, 48, 64, 96, 128, 192, 256, 384, 512, 768, 1024)

# The computer the owner's protected one is (8 GB, standard): where the
# memory cannot be read, a run that would not fit it with its programs open
# is told so on any screen, before it starts (`cli._weighed_before_starting`).
ORDINARY_INSTALLED_BYTES = 8 * 1024 * MEBIBYTE

GIBIBYTE = 1024 * MEBIBYTE


def open_room_of(installed: "int | None", limited: bool = False) -> "int | None":
    """The memory one step may take on a computer of ``installed`` bytes while the usual programs stay open, or None where the memory was not read.

    The smaller of the budget (`budget_of`) and what is left once
    `USUAL_PROGRAMS_BYTES` are held (never under nought). Where
    ``limited`` (lane ENV), ``installed`` is a limit the system running
    this process sets on it alone -- a notebook session, a batch job, a
    container (`computer.memory_limit`) -- which the person's browser,
    e-mail and office programs are not inside: the budget itself. Raises
    TypeError for an installed memory that is not a whole number of
    nought or more.
    """
    budget = budget_of(installed)
    if budget is None or installed is None:
        return None
    if limited:
        return budget
    return min(budget, max(0, installed - USUAL_PROGRAMS_BYTES))


def room_of(peak: int, installed: "int | None", limited: bool = False) -> str:
    """What a step of expected peak ``peak`` bytes meets on a computer of ``installed`` bytes: one of the `ROOM_` words.

    `ROOM_DOES_NOT_FIT` past the budget (`budget_of`: the line `first_over`
    stops a run at); `ROOM_CLOSE_OTHERS` past `open_room_of` and within the
    budget; `ROOM_FITS` within `open_room_of`; `ROOM_UNREAD` where the memory
    was not read (None). Where ``limited`` (``installed`` is a limit set on
    this process alone, `open_room_of`), never `ROOM_CLOSE_OTHERS`. A fixed
    function of its arguments. Raises TypeError for a size that is not a
    whole number of nought or more.
    """
    peak = _whole(peak, "a size")
    budget = budget_of(installed)
    room = open_room_of(installed, limited)
    if budget is None or room is None:
        return ROOM_UNREAD
    if peak > budget:
        return ROOM_DOES_NOT_FIT
    if peak > room:
        return ROOM_CLOSE_OTHERS
    return ROOM_FITS


def least_installed(peak: int) -> int:
    """The least installed memory, in bytes, whose budget (`budget_of`) holds a step of expected peak ``peak``: the run is not stopped there.

    Raises TypeError for a size that is not a whole number of nought or more.
    """
    return -(-_whole(peak, "a size") * BUDGET_SHARE_DENOMINATOR // BUDGET_SHARE_NUMERATOR)


def least_installed_open(peak: int) -> int:
    """The least installed memory, in bytes, on which a step of expected peak ``peak`` fits with the usual programs open (`open_room_of`).

    Raises TypeError for a size that is not a whole number of nought or more.
    """
    return max(least_installed(peak), _whole(peak, "a size") + USUAL_PROGRAMS_BYTES)


def sold_size(size: int) -> str:
    """The least memory computers are commonly sold with (`SOLD_GIGABYTES`) of ``size`` bytes or more, in words ('16 GB'), or '' past the largest.

    Raises TypeError for a size that is not a whole number of nought or more.
    """
    size = _whole(size, "a size")
    for each in SOLD_GIGABYTES:
        if each * GIBIBYTE >= size:
            return f"{each} GB"
    return ""


def gigabytes_up(size: int) -> str:
    """A size in bytes as `gigabytes` says it, rounded UP to a tenth ('9.3 GB'): for what is missing or needed, never said as less than it is.

    Raises TypeError for a size that is not a whole number of nought or more.
    """
    tenths = -(-_whole(size, "a size") * 10 // GIBIBYTE)
    return f"{tenths / 10.0:.1f} GB"


def columns_that_fit(
    rows: int, columns: int, cells: "Cells | None", installed: "int | None", steps: "tuple[str, ...]"
) -> "int | None":
    """The most columns, up to ``columns``, at which no step named in ``steps`` passes the budget of a computer of ``installed`` bytes, or None where the memory was not read.

    Each step's expected peak on ``rows`` rows (`need_of`, its cells
    ``cells`` taken as they are, column for column on average) grows with
    the columns, so the most that fit is found by halving; 0 where not one
    column fits at this many rows. The answer to "keep only the columns your
    analysis needs" in numbers. Raises TypeError as `need_of` does.
    """
    budget = budget_of(installed)
    if budget is None:
        return None
    rows = _whole(rows, "a row count")
    columns = _whole(columns, "a column count")
    chosen = tuple(step for step in STEPS if step.name in steps)

    def fits(width: int) -> bool:
        return all(need_of(step, rows, width, cells=cells).peak_bytes <= budget for step in chosen)

    low, high = 0, columns
    while low < high:
        middle = (low + high + 1) // 2
        if fits(middle):
            low = middle
        else:
            high = middle - 1
    return low


def rooms_on_sold(peak: int) -> "tuple[tuple[int, str], ...]":
    """What a step of expected peak ``peak`` meets on each computer of `SOLD_GIGABYTES` up to the first it fits with the usual programs open: (its memory in GB, `room_of`).

    Read where this computer's memory cannot be read: the person is told
    what an 8, 16, 24 GB... computer would do with the run. At least the
    first three sizes are given; past them, the sizes up to the first where
    the run fits (or every size, where it fits none). Raises TypeError for a
    size that is not a whole number of nought or more.
    """
    peak = _whole(peak, "a size")
    found: "list[tuple[int, str]]" = []
    for place, each in enumerate(SOLD_GIGABYTES):
        room = room_of(peak, each * GIBIBYTE)
        found += [(each, room)]
        if room == ROOM_FITS and place >= 2:
            break
    return tuple(found)
