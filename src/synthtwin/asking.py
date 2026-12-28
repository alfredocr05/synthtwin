"""What synthtwin cannot know, and how it asks.

THE ONE THING THE VALUES CANNOT SETTLE (plan P4-D19). A column of
`213`, `08`, `141` is a column of vaccine codes or a column of counts,
and the two are written identically. Read as counts it publishes an
average, a spread and points along a range -- all of them meaningless
for a code, and the boundary each of its tails is measured from IS a
REAL CODE besides -- and its twin loses the leading zeros, so `08`
comes back as `8` and a reader that splits on width
breaks. Read as codes it keeps every spelling exactly and publishes how
many rows carried each, which is what the column is for.

`taxonomy._decide`'s RULE 5 has said since review item P1-R6-F7 that
this cannot be settled from the values: it deleted a rule that guessed
codes from their width, recorded that "nothing may be routed by the
WIDTH of its text", and named the owner of the table as the only one
who knows. This module is the other half of that sentence. It does not
decide anything. It works out which columns are worth ASKING about,
and the person answers.

THE DIFFERENCE BETWEEN ROUTING AND ASKING, because the deleted rule
looked at exactly the same evidence this module looks at. A rule that
ROUTES on padding is wrong because it is a guess presented as a fact,
and a wrong guess is silent. Choosing which QUESTION to put to a person
is not a guess: the person answers, the answer is recorded in the
profile's `forced_codes`, and a wrong signal here costs one skipped
question rather than a wrong description. That is why the evidence the
deleted rule used is admissible here and inadmissible there.

AND THE RULING TO ROUTE ON PADDING WAS MEASURED AND WITHDRAWN
(A-P4-59 clause 3; amendment A-P4-60, 2026-09-10). It said an
unanswered column of figures should be read as CODES. Built, it was
run against the suite, and three things came back that no argument
survives:

* **The owner has already settled this, the other way.** Review item
  P1-R6-F7 deleted a rule that routed on width AND ON THE LEADING
  ZERO, and the owner settled the policy that replaced it. The test
  that records it -- `tests/test_p1r6f7_one_policy.py` -- names
  `00501` and `000000`..`000049` among the columns that must land
  where the ordinary rules put them. A leading zero is not a signal
  outside that finding; it is half of what the finding is about.
* **The harm it was meant to prevent is already prevented, and better.**
  Plan decision P4-D14 publishes the FIELD WIDTH of a padded column, so
  the twin of `00100` is written `00100` and a length check, a
  fixed-width slice or a join on the code runs on the real table. The
  argument for routing was that the twin loses the padding. It does
  not, and has not since P4-D14.
* **Routing would have cost the distribution.** The column would have
  become labels, so the average, the spread and the ends of a genuine
  padded measurement would have gone -- against the tool's second goal,
  to keep results close to the real ones.

What is left of the ruling is what this module was already for: the
column IS asked about, its shape is described, `code` is one of the
answers offered, and since amendment A-P4-58 the question can be
answered without anybody at the keyboard by filling in the questions
file and handing it back with `--answers`. Asking was always the
owner's own first principle here -- "it's better to ask the user than
make wrong guesses" -- and the answer path is what was missing, not a
rule.

WHAT IS NOT ASKED ABOUT, stated so nobody reads silence as clearance.
Only the roles that publish numeric statistics over the cells are
reached -- `count`, `continuous` and `numeric_unrepresentable`. A
column of `HCC19` lands on `affixed_number`, which publishes
percentiles over the numeric CORE and is as wrong for a code as the
numeric roles are; it is not asked about because `$1,200` and `45%`
land there too and are genuine measurements, so there is no signal that
separates them. `--code` is accepted for such a column and does the
right thing with it; it is the asking that stops short, not the fix.
"""

import dataclasses

from synthtwin import dialect
from synthtwin import errors
from synthtwin import parsing
from synthtwin import taxonomy
# -- 3b.R4 (P4-D384): the twelve systems that write dates as counts.
from synthtwin import date_counts
from synthtwin import results

# The roles that publish a ladder of real values. A column here that is
# really a coding system publishes real codes as its endpoints.
NUMERIC_ROLES = (
    taxonomy.ROLE_COUNT,
    taxonomy.ROLE_CONTINUOUS,
    taxonomy.ROLE_UNREPRESENTABLE,
)

# THE ROLES A COLUMN OF JOINED NUMBERS LANDS ON UNDECLARED (plan
# P4-D21). `120/80` is not a number, not a date and not a clock time,
# so it falls to free text -- or, where few enough readings repeat, to
# a label role. Both are asked about, because both are what a blood
# pressure column looks like when nobody has said what it is. AND THE
# JOINED ROLE ITSELF (plan P4-D40): a pair of plain whole numbers joined
# by a slash is read as joined numbers from its values, and a coding
# system can be written that way too, so the question is still put and
# `code` and `identifier` are still offered.
JOINED_ROLES = (
    taxonomy.ROLE_TEXT,
    taxonomy.ROLE_LONG_TAIL,
    taxonomy.ROLE_CATEGORICAL,
    taxonomy.ROLE_JOINED,
)

# The two readings a person is offered, and the third that already had
# an option. The words are the ones the help screen uses.
ANSWER_MEASUREMENT = "measurement"
ANSWER_CODE = "code"
ANSWER_IDENTIFIER = "identifier"
# ...and `not sure`, a written answer of the questions file where a question keeps
# something hidden while it is open (lane FIXD1, `not_sure_offered`).
ANSWER_NOT_SURE = "not sure"
ANSWER_JOINED = "joined"
# ...and the fourth declaration a question can stand for (landing 2b.2):
# the column writes a point between its thousands and a comma for its
# decimals, which is `--decimal-comma`.
ANSWER_DECIMAL_COMMA = "decimal_comma"
# ...and the seventh (landing T1, plan P4-D370): the column is a 12-hour
# clock written without AM or PM, which is `--twelve-hour`. Nothing in
# `8:34` or `12:15` says which clock wrote it, so where every hour of a
# column lies in 1 to 12 the run asks (the owner's ruling of 2026-10-01:
# "If we can't guess and we need more informations, there is no big deal
# to ask for what we need").
ANSWER_TWELVE_HOUR = "twelve-hour"
BECAUSE_TWELVE_HOUR = "hours-from-one-to-twelve-and-no-am-or-pm"
# ...and Q-CLOCK (lane TR, plan P4-D473; the zoo-fix reading page's ZR.2):
# the column holds clock times written as figures, `0742` or
# `074512.123456`, which is rule 5c's reading (`taxonomy._figure_clock_reading`).
# Offered only where rule 5c's two conditions hold -- every present cell one
# shape of figures, every value on the clock's grid -- and never inferred:
# on whole figures it is one more answer of the padded or fixed-width
# question, whose hold stands until answered; with a fraction, where no
# identity question is put, it is one more answer of the checklist's entry
# for a measurement, which holds nothing. Its kept answers are a family of
# their own (`_FAMILY_FIGURES`).
ANSWER_CLOCK_FIGURES = "clock-figures"
# ...and the tenth (landing 3b.5, plan P4-D373): a column of clock times
# holding few enough different values for a set of labels -- the shift
# starts `07:00`, `15:00` and `23:00` -- is read as clock times since that
# landing, and a list of labels is written exactly alike, so the run asks.
# a question left open keeps the times; `code` is `--code`, which reads it as labels.
BECAUSE_FEW_CLOCK_TIMES = "few-times-of-day-each-shared-by-many-rows"
# ...and the question of a column of sentences (lane NOTES, plan P4-D481;
# the orchestrator's LANE NOTES RULINGS 1 (6), N2): its answer `text` says
# the column is free text, notes or comments, which is the reading that
# stands where nobody answers, and is kept so the question is not put again;
# `identifier` is record numbers, as on every question offering it. Its kept
# answers are a family of their own (`_FAMILY_SENTENCES`).
ANSWER_TEXT = "text"
BECAUSE_SENTENCES = "values-written-as-sentences"

# THE FIFTH DECLARATION, AND THE FIRST THAT IS NOT ABOUT A COLUMN (plan
# P4-D81). Some survey exports write two rows UNDER the column names
# that describe those columns rather than holding anybody's record.
# synthtwin used to recognise that shape and act on it, which meant a
# file it recognised WRONGLY had two of its records taken out of the
# table and published whole as schema text (review item CODEX-2). So
# the shape is a question now, and these are its two answers: the rows
# are records of the table (the reading that stands where nobody
# answers), or they describe the columns.
ANSWER_DATA = "data"
ANSWER_METADATA_ROWS = "metadata-rows"
# ...and the third, for the one row an instrument export writes under the
# names with each column's unit (lane ZOO-Y, plan P4-D517; `dialect.
# _units_row_shape`). It is NOT the reading that stands where nobody answers
# (batch 4z's fix round, the outside review's item 1): a unit may hold
# figures and so may a patient's identifier, so the row stays a record until
# the person answers that it names the units.
ANSWER_UNITS_ROW = "units-row"
METADATA_ROWS_UNITS = 1

# How many rows the answer declares. The shape synthtwin recognises is
# exactly two, and two is what the description can carry (contract FD9).
METADATA_ROWS_DECLARED = 2

# What the question is ABOUT, where a column question names its column.
# It names no value and no cell: it is a fact about the file's shape.
METADATA_SUBJECT = "the rows under your column names"

BECAUSE_EXPORT_SHAPE = "export-metadata-shape"
BECAUSE_UNITS_SHAPE = "units-row-shape"
# ...and the same question asked from the other side: the person
# DECLARED such rows on a file that does not wear that shape, so the
# rows stayed in the table and the question is put in the file where
# they can answer it after reading what it costs (review of landing
# 2b.17, MAJOR; the CODEX-2 ruling read the other way round).
BECAUSE_DECLARED_UNSEEN = "declared-metadata-rows-not-seen"

# THE SIXTH DECLARATION, AND THE SECOND ABOUT THE FILE (plan P4-D110,
# review item CODEX-4): which character separates the columns, asked
# only where the file reads equally well under more than one. Each
# answer is a word a person can type in a JSON file, which a tab is not.
DELIMITER_SUBJECT = "the character between your columns"
BECAUSE_DELIMITER_TIE = "reads-equally-well-with-two-delimiters"
ANSWER_DELIMITERS = {
    "comma": ",",
    "semicolon": ";",
    "tab": "\t",
    "vertical-bar": "|",
}

# THE SEVENTH DECLARATION, AND THE THIRD ABOUT THE FILE (the owner's
# ruling of 2026-09-17, item 8; plan P4-D232): which row the column
# names are in, asked wherever the first row could not be told from a
# record of the table. The reading that stands where nobody answers is
# that the row is a RECORD -- the columns are named `column_1`,
# `column_2` and so on and every row is kept -- because that reading
# publishes no text of a row that may be somebody's data, and the other
# publishes all of it.
FIRST_ROW_SUBJECT = "which row your column names are in"
BECAUSE_FIRST_ROW_UNTOLD = "first-row-not-told-from-a-record"
ANSWER_FIRST_ROW_NAMES = "names"
ANSWER_FIRST_ROW_DATA = "first-record"

# THE EIGHTH DECLARATION, AND THE FOURTH ABOUT THE FILE (lane R1 of
# stage 3b, plan P4-D381; the owner's ruling of 2026-10-01: "If we can't
# guess and we need more informations, there is no big deal to ask"):
# whether the day or the month comes first, asked where a column of
# dates reads every cell both ways, so nothing in its values can say.
# The answer `day-first` is `--day-first`, which reaches every such
# column of the file. Landing T1 asked the same question in the same
# words; merged, the two are this one question.
DAY_FIRST_SUBJECT = "the order of the day and the month in your dates"
BECAUSE_DAY_AND_MONTH = "day-and-month-read-either-way"
ANSWER_MONTH_FIRST = "month-first"
ANSWER_DAY_FIRST = "day-first"

# THE NINTH, AND IT IS ABOUT A COLUMN AGAIN (lane R1, plan P4-D381): a
# column of dates or times that writes a few repeated codes where it has
# none -- `UNK`, `00/00/0000`, `0000-00-00`, a warehouse key's `-1`, `99:99` --
# misses the date rule's line by them and is read as labels or numbers,
# and its twin then holds strings no date reader takes. The answer
# `missing` is `--missing-value` naming each code; `real-value` is
# `--keep-value` naming each, which keeps the reading and stops the
# question; a question left open keeps the reading the column has.
BECAUSE_DATE_CODES = "dates-or-times-beside-a-few-repeated-codes"
ANSWER_NO_DATE = "missing"
ANSWER_REAL_VALUE = "real-value"

# Why a column was worth asking about. Each is shown to the person, so
# each says what was SEEN and not what it was taken to mean.
# QUESTION Q5, THE CENTURY OF A TWO-FIGURE YEAR (landing R2a, plan
# P4-D383). Each answer is named by the years it reads, never by a product
# that may or may not use the window: the first, the one a question left open keeps, is the POSIX
# window every two-figure member reads, and the others are the three a
# description may declare (`parsing.CENTURY_WINDOW_YEARS`).
BECAUSE_TWO_FIGURE_YEARS = "years-written-with-two-figures"
ANSWER_CENTURY_POSIX = "1969-2068"
ANSWER_CENTURY_1930 = "1930-2029"
ANSWER_CENTURY_1940 = "1940-2039"
ANSWER_CENTURY_1900 = "1900-1999"
CENTURY_ANSWERS = {
    ANSWER_CENTURY_1930: 1930,
    ANSWER_CENTURY_1940: 1940,
    ANSWER_CENTURY_1900: 1900,
}
# THE LAYOUTS NOTHING IN THE CELLS CAN TELL FROM A CODE (landing R2a; the R2
# design skeptic, m4): three numbers joined by a mark no named member reads
# with a two-figure year, and a run of 12 or 14 figures. Read as dates, and
# asked; a question left open keeps the dates.
BECAUSE_DATES_LIKE_CODES = "dates-written-like-codes"
# QUESTION Q6, A COLUMN MOSTLY OF DATES (landing R2c, plan P4-D383). Where
# the best reading of a column reads half its cells or more but not the
# date rule's line, or where only a day-of-the-year layout reads it
# (`2023076`, which an accession number writes alike), its cells cannot
# settle whether it holds dates. The answer `dates` is `--date-column`:
# the column is read at half its cells and the rest are left unread,
# written as made-up stand-ins; a question left open keeps the reading the column has.
BECAUSE_MOSTLY_DATES = "mostly-dates-beside-other-values"
BECAUSE_DAYS_OF_THE_YEAR = "figures-that-may-be-days-of-the-year"
ANSWER_DATES = "dates"
# The cells the question's first look takes, evenly spaced and then at
# scattered places (`taxonomy.scattered_places`): a column no reading
# reads on either sample is asked nothing and read no further, and the
# cells the readings they show read are counted over the whole column
# (the Codex review of landing R2c, item 6).
DATE_COLUMN_SAMPLE_CELLS = 64
# The offsets census's own member for a cell written with none (contract
# NO_OFFSET): a run whose census names it alone is asked as the bare run.
_NO_OFFSET = "(none)"
BECAUSE_PADDED = "padded"
BECAUSE_FIXED_WIDTH = "fixed-width"
BECAUSE_JOINED = "two-numbers"
# ...and the two a number grouped between its thousands raises (landing
# 2b.2). A column of `123 456 789` reads as numbers since that landing,
# and every value the same number of figures is what an identifier looks
# like whatever mark groups it. A column of `12.345` reads as decimals,
# and three figures after every point is what a point between thousands
# looks like.
BECAUSE_GROUPED_FIXED_WIDTH = "grouped-fixed-width"
BECAUSE_POINT_THOUSANDS = "three-figures-after-the-point"
# ...AND THE ONE QUESTION ABOUT WHO THE ROWS ARE (plan P4-D340, and
# the repair of landing 3.2). Asked of a column whose values REPEAT
# and are either MANY or written as CODES, and only where nothing at
# all was declared as holding record numbers: that shape is how a
# table with several rows per subject is written, and nothing else in
# this tool can reach it. The uniqueness pointer cannot -- it fires
# only where almost every value differs, which is the opposite shape --
# so a table of 12 subjects over 1,196 rows was described with every
# subject's identifier published beside its visit count and nothing
# said about it. ONE REASON COVERS BOTH ROUTES on purpose: what the
# person is being asked is the same question with the same two
# answers, and `_shape_of` renders what was actually seen -- how many
# different values over how many cells -- rather than restating the
# route that found it. `asking._names_people` holds both routes.
BECAUSE_REPEATS_AND_MANY = "repeats-and-many-different-values"
# QUESTION Q-ID OF THE ZOO-FIX READING PAGE (plan P4-D419's ZR.2; lane
# CODES-3, plan P4-D428): a column whose every present cell, words aside,
# is a DICOM UID with two points or more (`parsing.is_a_uid`), on any
# reading but dates and clock times (`_a_column_of_uids`). One more shape
# of HX's question about figures (plan P4-D401), never a second question:
# it offers `keep`, `code` and `identifier`, and holds the column as record
# numbers until it is answered.
BECAUSE_FIGURES_JOINED_BY_POINTS = "whole-numbers-joined-by-points"
# WHOLE NUMBERS EACH ON ONE ROW, OR IN SEQUENCE, OR PREFIXED IDS OF FIVE
# FIGURES (lane HX5, plan P4-D436): a column read as plain or affixed
# whole numbers, words and placeholders aside, whose values repeat on
# fewer than two rows each on average -- the line every route of the
# person rule asks from, so the two never meet -- and are every one
# different, or run in sequence, or are letters and five figures or more
# (`_whole_numbers_each_on_one_row`). One more shape of HX's question about
# figures (plan P4-D401), never a second question: it offers `keep`,
# `code` and `identifier`, and holds the column as record numbers until it
# is answered.
BECAUSE_EACH_ON_ONE_ROW = "whole-numbers-each-on-one-row-or-in-sequence"
# QUESTION Q3, "NUMBER OR DATE?" (landing R4, plan P4-D384): a column of
# numbers whose values lie where a counting system writes dates -- Excel's
# serials, SAS's and Stata's days and seconds, Unix seconds -- read as
# numbers, and asked whether they are dates. Its answers are the
# members that read the column inside 1900 to 2050, each named by the word
# `--date-count` takes; a question left open keeps the numbers. Where the column is also
# asked as figures all one width, the two are one question.
BECAUSE_DATE_COUNTS = "inside-a-date-counting-band"
# SEVERAL VALUES IN A CELL, WRITTEN AS RECORD NUMBERS ARE (plan P4-D424,
# lane HX4): a column whose cells are lists -- values separated by `;`,
# `|`, `,` or spaces -- every value of which holds a run of five figures
# or more, or which an identity route reaches taken as one column
# (`_listed_record_numbers`). Its question offers `code` and `identifier`
# beside `keep`, and holds the column until answered (plan P4-D401).
BECAUSE_LISTED_RECORD_NUMBERS = "several-values-written-as-record-numbers"

# QUESTION Q-UNIT (lane UN-1a, plan P4-D438; P4-D419's ZR.2): a column
# rule 7 kept as labels whose every cell the answer `measurement` would
# read as a number beside a unit -- every level clears the floor, so the
# exact list stands, or a word stands in front (`Stage 2`, amendment
# A-P4-58). Its answers are the labels kept (left open), `measurement` and
# `code`; it offers no `identifier` and holds nothing. Where another
# question is already put to the column, that question offers these
# answers too, and no second question is put (`with_unit_answers`).
BECAUSE_UNIT = "a-number-beside-the-same-word-or-mark"

# QUESTION Q-COMMA (lane UN-1b, plan P4-D443; the zoo-fix plan's 2.1b (c)
# v2.1): a column whose commas may be its decimal point, or may separate
# two choices, where the cells cannot settle which -- every comma cell
# one figure either side (`2,5`), or two whole numbers picked from one
# list (`3,11` sorted, or `11,3` beside `3,11` and `11`)
# (`parsing.decimal_comma_inferred`). Its answers are the values kept as
# written (left open) and `decimal_comma`; it holds nothing.
BECAUSE_COMMA = "a-comma-between-figures"
# ...and ITS MIRROR, the question a point with three figures after it
# raises asked of a comma: every comma has exactly three figures after
# it and every value without one is below a thousand, which a comma
# between thousands writes too. Read with the comma between thousands
# until answered; answers `measurement` (left open), `decimal_comma`, `code`.
BECAUSE_COMMA_THOUSANDS = "three-figures-after-the-comma"

# QUESTION Q-KEYED (lane KV, plan P4-D487): a value column whose kind and
# scale a key column decides -- a long table's measurement column under the
# column that says which measurement each row is -- is described key by key
# (`profile.keyed_pairs_read`); one question a keyed pair, on the value
# column, its words naming no value: the number of keys and the readings
# seen. `keyed` (left open: unanswered means keyed) or `keep` (one measurement,
# described as one column). It holds nothing: every key block meets every
# floor and Safe Harbor rule a column of its name would.
BECAUSE_KEYED = "a-value-column-typed-by-a-key-column"
ANSWER_KEYED = "keyed"

# A fixed-width all-digit column is asked about from three digits up.
# Below that the shape is too common to mean anything: a column of `1`
# to `9` is one digit wide and is almost always a count, and asking
# about every such column is the noise that makes a person stop reading
# the questions.
_NARROWEST_FIXED_WIDTH = 3


def _is_plain_whole_number(text: str) -> bool:
    """True where the text is digits and nothing else.

    No sign, no point, no exponent, no space. Those are how a
    MEASUREMENT is written; a code is bare digits. The test is on
    fixed ASCII rather than `str.isdigit`, for the reason
    `parsing._is_a_digit` gives: the five supported Pythons carry five
    Unicode databases, and `str.isdigit` is true of characters this
    project must not read as figures.
    """
    if not text:
        return False
    for character in text:
        if not ("0" <= character <= "9"):
            return False
    return True


def _grouped_figures(text: str) -> "str | None":
    """The figures of a cell written as figures grouped in threes, or None.

    A cell qualifies where `parsing.thousands_mark` finds one mark
    grouping its figures and nothing but figures and that mark stands in
    it -- no sign, no point, no exponent -- which is how an identifier
    grouped for reading is written: `123 456 789`.
    """
    mark = parsing.thousands_mark(text)
    if not mark:
        return None
    figures = ""
    for character in text:
        if character == mark:
            continue
        if not ("0" <= character <= "9"):
            return None
        figures = figures + character
    return figures


def _without_sign_or_padding(text: str) -> str:
    """A cell with its outer spaces and its sign notation taken off.

    The notations the reader accepts on a number (landing 2b.2): a
    leading `+` or `-`, the minus sign U+2212, brackets around the
    figures, and a trailing minus. The shape questions below ask about
    the figures and the point, and a sign or a padded cell says nothing
    about whether the point groups thousands (integration repair: one
    `+1.500`, or one ` 1.500 `, among 599 plain cells silenced the
    question, and a column counted in thousands published a mean of
    1.4995 with nothing asked).
    """
    body = parsing.trimmed(text)
    if len(body) >= 2 and body[:1] == "(" and body[len(body) - 1 :] == ")":
        body = body[1 : len(body) - 1]
    elif len(body) >= 2 and body[len(body) - 1 :] == "-" and body[:1] != "-":
        body = body[: len(body) - 1]
    elif body[:1] in ("+", "-", parsing.MINUS_SIGN):
        body = body[1:]
    return body


def _point_between_thousands(text: str) -> bool:
    """Whether a cell could be a whole number with a point between thousands.

    One to three figures, not led by a zero, then a point, then exactly
    three figures, after an optional minus: `12.345`, `-1.500`. A
    thousands group never begins `0.`, so a column of proportions
    written `0.125` is not asked about.
    """
    if not isinstance(text, str):
        raise TypeError("a cell to ask about must be text")
    body = text
    if body[:1] == "-":
        body = body[1:]
    point = -1
    for place in range(len(body)):
        if body[place] == "." and point < 0:
            point = place
    if point < 1 or point > 3:
        return False
    head = body[:point]
    tail = body[point + 1 :]
    if head[:1] == "0" or len(tail) != 3:
        return False
    return _is_plain_whole_number(head) and _is_plain_whole_number(tail)


def _written_below_a_thousand(text: str) -> bool:
    """Whether a cell is a whole number below a thousand, written plainly.

    One to three figures, not led by a zero unless it is `0` itself,
    after an optional minus: `523`, `-7`, `0`. Written with a point
    between its thousands, a number below a thousand has no point at all,
    so these are the cells a column of `12.345` holds beside them.
    """
    if not isinstance(text, str):
        raise TypeError("a cell to ask about must be text")
    body = text
    if body[:1] == "-":
        body = body[1:]
    if len(body) < 1 or len(body) > 3:
        return False
    if body[:1] == "0" and body != "0":
        return False
    return _is_plain_whole_number(body)


def why_worth_asking(values: "list[str]") -> "str | None":
    """The reason to ask about this column, or None to stay quiet.

    Guarantees:

    - Inputs: every present cell of one column, as text.
    - Determinism: a fixed function of those cells.
    - Errors raised: none.
    - Boundary: returns a REASON, never a value. Nothing a cell holds
      leaves this function.

    Two signals, and a column showing either is asked about:

    - a leading zero on a cell more than one character long. A
      measurement is not padded -- nobody writes an age as `08` -- so
      padding is the strongest thing a column of digits can show.
    - every cell exactly the same number of digits, at least three of
      them. Fixed width is what a code has and a measurement does not:
      real quantities spread across widths.

    AND TWO THAT A GROUPED NUMBER RAISES (landing 2b.2):

    - every cell figures alone or figures grouped in threes by one mark,
      at least one of them grouped, and every cell the same number of
      FIGURES. `123 456 789` is read as a number since that landing,
      and a register of nine-figure identifiers grouped for reading
      would otherwise publish real identifiers of its own -- the
      boundary each tail is measured from, and a rung a group of rows
      shares -- with nothing asked.
    - at least one cell one to three figures, a point and exactly three
      figures, and every other cell a whole number below a thousand
      written plainly. Read undeclared, `12.345` is twelve and a bit;
      written with a point between thousands it is twelve thousand, and
      only the person holding the table knows which. The reading is not
      changed: the question offers `--decimal-comma` as an answer.

    THE SMALL NUMBERS DO NOT SILENCE IT (the verification of landing
    2b.2). The first rule asked only where EVERY cell had a point, and a
    count written the German way writes `523` for five hundred and
    twenty-three: a column of 900 such counts, a third of them below a
    thousand, published a mean of 184 for a true mean in the thousands
    with nothing asked, on three seeds of three. A cell below a thousand
    is what that column must hold, and one written any other way -- a
    point with one or two figures after it, a fourth figure before it --
    still settles the reading, so the column stays unasked.
    """
    if not values:
        return None
    grouped = False
    figures_of: "list[str]" = []
    for value in values:
        if _is_plain_whole_number(value):
            figures_of += [value]
            continue
        figures = _grouped_figures(value)
        if figures is None:
            pointed = False
            for cell in values:
                body = _without_sign_or_padding(cell)
                if _point_between_thousands(body):
                    pointed = True
                elif not _written_below_a_thousand(body):
                    return None
            if pointed:
                return BECAUSE_POINT_THOUSANDS
            return None
        grouped = True
        figures_of += [figures]
    if grouped:
        counted = {len(figures) for figures in figures_of}
        if len(counted) == 1:
            if sorted(counted)[0] >= _NARROWEST_FIXED_WIDTH:
                return BECAUSE_GROUPED_FIXED_WIDTH
        return None
    for value in values:
        if len(value) > 1 and value[0] == "0":
            return BECAUSE_PADDED
    widths = {len(value) for value in values}
    if len(widths) == 1:
        only = sorted(widths)[0]
        if only >= _NARROWEST_FIXED_WIDTH:
            return BECAUSE_FIXED_WIDTH
    return None


def why_joined_is_worth_asking(values: "list[str]") -> "str | None":
    """The reason to ask whether a column holds joined numbers.

    Every present cell splits, on ONE separator, into the same number
    of NUMBERS -- two or more, each of which may carry one decimal
    point, which is what a ventilator ratio of `1:1.5` needs. This
    docstring said "whole numbers" until 2026-08-26 while the function
    it describes returned its reason for `1:1.5`. That is what a blood
    pressure looks like, and it is also exactly what a laboratory code
    looks like, which is why this raises a QUESTION and decides
    nothing.
    """
    if not values:
        return None
    for separator in taxonomy.JOINED_SEPARATORS:
        parts = 0
        for value in values:
            split = taxonomy.splits_into_numbers(value, separator)
            if split is None:
                parts = 0
                break
            if parts and len(split) != parts:
                parts = 0
                break
            parts = len(split)
        if parts >= 2:
            return BECAUSE_JOINED
    return None


def reads_each_number(role: str) -> bool:
    """Whether a column on this role is described one number at a time.

    The joined role (plan P4-D21, and P4-D40 for the shape read from the
    values) describes each position of a cell as a quantity and
    publishes no whole cell; neither sentence written for a label role
    or a text role says that.

    Guarantees: accepts a role name; returns whether it is the joined
    role. Determinism: a function of the name. Raises nothing. No I/O.
    """
    return role == taxonomy.ROLE_JOINED


def publishes_its_values(role: str) -> bool:
    """Whether a column on this role publishes the values themselves.

    WHAT A SCREEN MAY SAY ABOUT A COLUMN IT IS ASKING ABOUT (review
    round 1 of landing L16, item 2). The joined question reaches three
    roles and they do not agree on this: a column of few enough
    different pairs publishes every one of them with the rows that
    carried it, and a column of three hundred different pairs reaches
    free text and publishes NONE of them. One sentence covering both
    told the second kind that its values were kept as written, which
    is the opposite of the profile written beside it.

    It asks `taxonomy.ROLES_PUBLISHING_NOTHING`, which is the closed
    enumeration that already answers this question for every role, so
    a role added later cannot be missed here.

    Guarantees: accepts a role name; returns whether that role
    publishes any value of the column. Determinism: a function of the
    name against a closed tuple. Raises nothing. No I/O of any kind.
    """
    return role not in taxonomy.ROLES_PUBLISHING_NOTHING


@dataclasses.dataclass(frozen=True)
class Choice:
    """One answer a person may give, and what taking it would publish.

    A CHOICE IS DATA, NOT PROSE AT A CALL SITE (plan amendment
    A-P4-58). The questions file and the terminal prompt are the same
    question asked in two places, and Phase 7 will ask it in a third.
    Where each of them writes its own words they drift, and a person
    answering one is answering a different question from the person
    answering another. So the words live here, once, and every surface
    renders them.

    `publishes` is the half a person actually decides on. "Codes" and
    "measurements" are labels for a choice whose real content is what
    the description will carry: an average over the values, or every
    value kept with the rows that held it.
    """

    answer: str
    means: str
    publishes: str


@dataclasses.dataclass(frozen=True)
class Question:
    """One column synthtwin cannot read on its own, ready to be put.

    THE SHAPE IS DESCRIBED, NOT SHOWN (owner ruling 2026-09-10, on the
    disclosure rule amendment A-P4-58 fixes for the questions file).
    This carried four of the column's real values until then, because a
    question about a column seemed unanswerable without them. It is
    not: what a person needs is what synthtwin SAW, and the shape says
    that without carrying a cell off the machine -- "every value is
    written in figures alone, all five characters wide" answers the
    question that four copies of `99213` answers, and travels where
    they may not.

    That matters because the file travels and the screen does not. A
    person hands the file to a colleague, keeps it beside the profile,
    or opens it on another machine; the plan's rule for it is that it
    may name the column, the choices and any spelling the description
    itself would publish, and no value of the table. Showing values on
    the screen while withholding them in the file would make one
    question into two, which is the thing that rule exists to stop.

    A dataclass rather than a written constructor, for the reason
    `taxonomy.Settings` gives: the offline policy accepts no
    double-underscore name in this source (plan D6.2).
    """

    name: str
    role: str
    reason: str
    shape: str
    choices: "list[Choice]"
    taken: str


# THE READING THAT STANDS WHERE NOBODY ANSWERS, as an answer of its
# own (review round 1 of landing L17a, item 3). A joined-looking column
# of three hundred different pairs lands on `free_text`, and this
# recorded `joined` as the reading taken -- so the prompt told a person
# that pressing Enter kept a reading Enter does not give them, and the
# file would have said so in writing. The standing reading is not one
# of the three declarations; it is what the column already is.
ANSWER_KEEP = "keep"


def _clock_publishes(floor: int, role: str = taxonomy.ROLE_CLOCK) -> str:
    """What a column of clock times or of moments publishes, as a choice says it."""
    along = "along the day"
    if role == taxonomy.ROLE_DATETIME:
        along = "along its range of dates and times"
    said = (
        f"points {along} and the two tails beyond them, but neither end: "
        f"each end is published only where at least {floor} rows share "
        f"the value"
    )
    if role == taxonomy.ROLE_CLOCK:
        # ...AND THE CENSUS OF A CLOCK (landing 3b.5, plan P4-D373).
        said = (
            f"{said}; and every time at least {floor} rows share that "
            f"stands out from the times beside it, with how many rows "
            f"share it, and how many of the others fall in each stretch "
            f"of the day, each such count at least {floor}"
        )
    return said


def _publishes_under(answer: str, role: str, floor: int) -> str:
    """What the description carries if this answer is taken.

    DERIVED FROM THE ROLE AND THE FLOOR, never a constant (review round
    1 of landing L17a, item 4). Two measured sentences were false:

    * a column of 400-figure integers takes `numeric_unrepresentable`,
      which publishes NO numeric statistic at all, and the measurement
      choice promised it an average, a spread and ends;
    * at a smallest-group size of eleven a categorical column withholds
      its rare levels, and the code choice promised that every value is
      kept exactly as written -- which is the whole point of that
      answer, and not true above a floor of one.

    AND IT DOES NOT SAY WHO CHOSE THE FLOOR (plan P4-D316). It read
    "because you asked for groups of 11", which was true while the
    default was 1 and every floor above it had been typed. The default
    is 11 since 2026-09-22, so most runs at that floor asked for nothing,
    and the sentence now names the rule rather than a request.

    AND NO CHOICE PROMISES AN END STAGE 3 WITHHELD (review of
    2026-09-23, finding 7). The measurement, joined-number and
    decimal-comma choices each read "a smallest and a largest", and a
    description written after stage 3 publishes an end only where at
    least the floor's rows share it. Measured on 100 readings 0.125 to
    99.125: `min`, `max` and six of the nine interior rungs are withheld,
    so the person answering was deciding on a promise of two values the
    answer cannot deliver. Each of the three now names the tail instead,
    with the floor the end would have to clear.

    A choice that overstates what it buys is worse than no choice: the
    person is deciding on this sentence, and it is the only part of the
    question they cannot check for themselves.

    Guarantees: accepts an answer word, the role the column holds now,
    and the publication floor; returns one sentence. Determinism: a
    function of the three. Raises nothing. No I/O, and no value of any
    table is reachable from here.
    """
    if answer == ANSWER_IDENTIFIER:
        return "no value of the column at all"
    if answer == ANSWER_MEASUREMENT:
        if role == taxonomy.ROLE_UNREPRESENTABLE:
            return (
                "how its numbers are WRITTEN -- how many figures, how "
                "many carry a sign -- and no average, smallest or "
                "largest, because numbers this large are past what this "
                "file format can hold"
            )
        return (
            f"an average, a spread and points along its range, but "
            f"neither end: each end is published only where at least "
            f"{floor} rows share the value, and otherwise the "
            f"description carries a boundary, how many rows lie beyond "
            f"it and, where its tail rule lets it, how far beyond they "
            f"lie"
        )
    if answer == ANSWER_JOINED or (
        answer == ANSWER_KEEP and role == taxonomy.ROLE_JOINED
    ):
        return (
            f"each number inside the cell described on its own, with its "
            f"own average, spread and points along its range, and its "
            f"own two ends published only where at least {floor} rows "
            f"share them"
        )
    if answer == ANSWER_DECIMAL_COMMA:
        return (
            f"an average, a spread and points along its range, but "
            f"neither end unless at least {floor} rows share it, with "
            f"every point read as a mark between thousands and every "
            f"comma as the decimal point"
        )
    if answer == ANSWER_CODE:
        if floor > 1:
            return (
                f"every value that at least {floor} rows share, exactly "
                f"as written and with the number of rows that carried "
                f"it; rarer ones counted together and never named, "
                f"because no group of fewer than {floor} rows is named"
            )
        return (
            "every value exactly as written, with the number of rows "
            "that carried it, and no average at all"
        )
    if answer == ANSWER_TWELVE_HOUR:
        return (
            f"{_clock_publishes(floor, role)}, read on a 12-hour clock: 12 "
            f"is the hour after midnight, and the twin writes hours 1 to 12 "
            f"only, as your table does"
        )
    if answer == ANSWER_CLOCK_FIGURES:
        # -- lane TR (P4-D473): rule 5c's reading, as a clock column's.
        return (
            f"{_clock_publishes(floor, taxonomy.ROLE_CLOCK)}, each time read "
            f"from its figures -- two of hour, two of minute, and two of "
            f"second where written -- and the twin writes its times in the "
            f"same figures, a fraction of a second written as noughts"
        )
    if answer == ANSWER_TEXT:
        # -- lane NOTES (P4-D481): a column of sentences as free text.
        return (
            "no value of the column: how long its values are, how many "
            "words they hold and how often they repeat, which is what it "
            "publishes now, and the twin writes made-up text of those "
            "lengths"
        )
    # ANSWER_KEEP: whatever the column already is.
    if role == taxonomy.ROLE_CLOCK or role == taxonomy.ROLE_DATETIME:
        return f"what it publishes now: {_clock_publishes(floor, role)}"
    if not publishes_its_values(role):
        return "no value of the column at all, which is what it does now"
    if floor > 1:
        return (
            f"what it publishes now: every value that at least {floor} "
            f"rows share, with its count, and the rarer ones counted "
            f"together"
        )
    return (
        "what it publishes now: every value as written, with the number "
        "of rows that carried it"
    )


def shared_by(floor: int, named: bool) -> str:
    """Who must share a value for the twin to write it, in a physician's words (`twin_under`, lane FIX-A).

    ``floor`` of the patients where ``named`` (a column said or typed to name
    them), else that many rows, or patients where a column says who they are.
    Guarantees: a fixed function of the two; raises nothing; no I/O.
    """
    if named:
        return f"{floor} or more of your patients"
    return f"{floor} or more rows ({floor} or more patients where a column says who the patient is)"


def twin_under(answer: str, role: str, floor: int, named: bool = False) -> str:
    """What the twin does with a column if this answer is taken, in a physician researcher's words (the owner's rule of 12-08, lane ASKFIX).

    The screen says it beside each answer of a question, as
    `_publishes_under` says what the summary of the table carries: one
    sentence, no word of synthtwin's own making. Derived from the answer,
    the role the column holds now and the floor, as that one is.
    NEVER A PROMISE THE TWIN MAY NOT KEEP (lane FIX-A, the outside review
    I40F's items 9 and 10): a value or a word is said written ONLY WHERE
    enough share it -- ``floor`` of the patients where ``named`` (a column
    said or typed to name them), else that many rows, or patients where a
    column says who they are: counted in patients, twenty rows of one
    patient stay replaced, which "each value 11 or more rows share" had
    promised kept; and free text keeps the words enough patients write,
    which "none of your words" had denied. Guarantees: a fixed function of
    the four; raises nothing; no I/O.
    """
    if answer == ANSWER_RECORD:
        # ...a stay of the patient (lane FIXH1): its rows kept together, a stay at a time, inside the patient.
        return (
            "the twin shows none of its values and writes made-up ones of the same length and shape; once a column "
            "names the patient, each stay's rows are kept together inside its patient -- the rows a stay, the stay's "
            "own facts once a stay, and its rows' values following them"
        )
    if answer == ANSWER_IDENTIFIER or answer == ANSWER_SAFE_HARBOR_YES:
        return "the twin shows none of its values and writes made-up ones of the same length and shape"
    if answer == ANSWER_MEASUREMENT:
        return "the twin keeps its average, its spread and how it moves with the other columns"
    if answer == ANSWER_CODE:
        if floor > 1:
            return (
                f"the twin writes a value as it is only where {shared_by(floor, named)} share it, and "
                f"replaces the rarer ones with made-up values"
            )
        return "the twin writes every value as it is written"
    if answer == ANSWER_JOINED:
        return "the twin keeps each number of a cell, each with its own average and spread"
    if answer == ANSWER_DECIMAL_COMMA:
        return "the twin reads the comma as the decimal point and keeps the average and the spread"
    if answer == ANSWER_TWELVE_HOUR:
        return "the twin reads the times on a 12-hour clock and writes hours 1 to 12, as your table does"
    if answer == ANSWER_CLOCK_FIGURES:
        return "the twin reads the figures as clock times and writes its times in the same figures"
    if answer == ANSWER_TEXT:
        return (
            f"the twin writes made-up text of the same lengths, and a word of yours only where "
            f"{shared_by(max(floor, 1), named)} write it"
        )
    if answer == ANSWER_SAFE_HARBOR_NO:
        return "the twin keeps its values, the rarer ones still replaced with made-up values"
    if answer != ANSWER_KEEP:
        return "the twin reads the column that way"
    if role == taxonomy.ROLE_CLOCK or role == taxonomy.ROLE_DATETIME:
        return "the twin keeps its times as synthtwin reads them now"
    if not publishes_its_values(role):
        return "the twin shows none of its values, as now"
    if floor > 1:
        return (
            f"the twin keeps a value only where {shared_by(floor, named)} share it and replaces the rarer ones, "
            f"as now"
        )
    return "the twin keeps its values as they are written, as now"

def _clock_figures_choice(role: str, floor: int) -> Choice:
    """Q-CLOCK's answer `clock-figures` (lane TR, plan P4-D473; ZR.2)."""
    return Choice(
        ANSWER_CLOCK_FIGURES,
        "clock times written as figures alone -- `0742` is 07:42, and "
        "`074512` is 07:45:12",
        _publishes_under(ANSWER_CLOCK_FIGURES, role, floor),
    )


def _numeric_choices(
    taken: str, role: str, floor: int
) -> "list[Choice]":
    """The three answers a column of figures may take.

    `taken` names the reading that stands where nobody answers, and it
    is put FIRST: a person reads the first of three as the default
    whatever the words underneath say, so the order has to agree with
    the behaviour or the list itself misleads.
    """
    every = [
        Choice(
            ANSWER_MEASUREMENT,
            "measurements -- quantities somebody counted or measured",
            _publishes_under(ANSWER_MEASUREMENT, role, floor),
        ),
        Choice(
            ANSWER_CODE,
            "codes -- a coding system, where the value stands for a "
            "thing rather than counting one",
            _publishes_under(ANSWER_CODE, role, floor),
        ),
        Choice(
            ANSWER_IDENTIFIER,
            "ID numbers -- a number given to one visit, sample or patient, never shown",
            _publishes_under(ANSWER_IDENTIFIER, role, floor),
        ),
    ]
    first: list[Choice] = []
    rest: list[Choice] = []
    for choice in every:
        if choice.answer == taken:
            first += [choice]
        else:
            rest += [choice]
    return first + rest


def _point_choices(role: str, floor: int) -> "list[Choice]":
    """The answers a column of `12.345`-shaped figures may take (landing 2b.2).

    The reading taken first, because a question left open keeps it: the point is a
    decimal point. The second is the declaration that reads it the other
    way, and the last two are the ones every column of figures is
    offered.
    """
    return [
        Choice(
            ANSWER_MEASUREMENT,
            "measurements written with a decimal point -- `12.345` is "
            "twelve and a bit",
            _publishes_under(ANSWER_MEASUREMENT, role, floor),
        ),
        Choice(
            ANSWER_DECIMAL_COMMA,
            "measurements written with a point between thousands and a "
            "comma for decimals -- `12.345` is twelve thousand three "
            "hundred and forty-five",
            _publishes_under(ANSWER_DECIMAL_COMMA, role, floor),
        ),
        Choice(
            ANSWER_CODE,
            "codes -- a coding system, where the value stands for a "
            "thing rather than counting one",
            _publishes_under(ANSWER_CODE, role, floor),
        ),
        Choice(
            ANSWER_IDENTIFIER,
            "ID numbers -- a number given to one visit, sample or patient, never shown",
            _publishes_under(ANSWER_IDENTIFIER, role, floor),
        ),
    ]


def _joined_choices(role: str, floor: int) -> "list[Choice]":
    """The answers a column of two-numbers-in-one-cell may take.

    THE FIRST ONE IS WHAT ENTER GIVES YOU, and it is not `joined`
    (review round 1, item 3). Such a column is read as text or as
    labels today; declaring it joined is an affirmative answer that
    CHANGES the reading. Listing the change as the default told a
    person that doing nothing would describe their blood pressures,
    when doing nothing leaves them undescribed.

    A column already read as joined numbers from its values (plan
    P4-D40) keeps that reading while its question is open, and is not offered `joined`
    again: the answer would change nothing.
    """
    if role == taxonomy.ROLE_CLOCK:
        # A CLOCK READ FROM ITS VALUES (landing T1). `8:34` is a time of
        # day and also two numbers joined by a colon -- a duration in
        # minutes and seconds is written so -- and the reader takes the
        # clock, so a question left open keeps it and the other readings are offered.
        return [
            Choice(
                ANSWER_KEEP,
                "leave it as it is -- synthtwin reads these cells as times "
                "of day",
                _publishes_under(ANSWER_KEEP, role, floor),
            ),
            Choice(
                ANSWER_JOINED,
                "measurements written as two numbers in one cell, such as "
                "a duration in minutes and seconds",
                _publishes_under(ANSWER_JOINED, role, floor),
            ),
            Choice(
                ANSWER_CODE,
                "codes -- a coding system that writes its codes in parts",
                _publishes_under(ANSWER_CODE, role, floor),
            ),
            Choice(
                ANSWER_IDENTIFIER,
                "ID numbers -- a number given to one visit, sample or patient, never shown",
                _publishes_under(ANSWER_IDENTIFIER, role, floor),
            ),
        ]
    if role == taxonomy.ROLE_JOINED:
        return [
            Choice(
                ANSWER_KEEP,
                "leave it as it is -- synthtwin reads each number in "
                "these cells on its own",
                _publishes_under(ANSWER_KEEP, role, floor),
            ),
            Choice(
                ANSWER_CODE,
                "codes -- a coding system that writes its codes in parts",
                _publishes_under(ANSWER_CODE, role, floor),
            ),
            Choice(
                ANSWER_IDENTIFIER,
                "ID numbers -- a number given to one visit, sample or patient, never shown",
                _publishes_under(ANSWER_IDENTIFIER, role, floor),
            ),
        ]
    return [
        Choice(
            ANSWER_KEEP,
            "leave it as it is -- synthtwin reads these cells as text",
            _publishes_under(ANSWER_KEEP, role, floor),
        ),
        Choice(
            ANSWER_JOINED,
            "measurements written as two numbers in one cell, such as "
            "a blood pressure",
            _publishes_under(ANSWER_JOINED, role, floor),
        ),
        Choice(
            ANSWER_CODE,
            "codes -- a coding system that writes its codes in parts",
            _publishes_under(ANSWER_CODE, role, floor),
        ),
        Choice(
            ANSWER_IDENTIFIER,
            "ID numbers -- a number given to one visit, sample or patient, never shown",
            _publishes_under(ANSWER_IDENTIFIER, role, floor),
        ),
    ]


# -- 3b.R4 (P4-D384): question Q3 --------------------------------------


@dataclasses.dataclass(frozen=True)
class DateCountsSaid:
    """What a column's own remarks say about it as dates written as counts.

    The rule that asked and the set-aside numbers it holds (NF113), as
    words of this package's own, and each member offered with the years
    the block's published edges name in it (NF114), in the description's
    own order.
    """

    rule: str
    aside: "tuple[str, ...]"
    readings: "tuple[tuple[str, int, int], ...]"


def _date_counts_said(block: "dict[str, object]") -> "DateCountsSaid | None":
    """Question Q3's evidence, read off the remarks the description carries.

    ONE RULE, ONE PLACE: the producer decides whether a column of numbers
    lies where a counting system writes dates (`date_counts.asked_of`) and
    says so in NF113 and NF114, and the question is asked exactly where
    those remarks stand, from their own arguments. None where they do not.
    """
    remarks = block["remarks"] if "remarks" in block else []
    if not isinstance(remarks, list):
        return None
    rule = ""
    aside: "tuple[str, ...]" = ()
    readings: "list[tuple[str, int, int]]" = []
    for remark in remarks:
        if not isinstance(remark, taxonomy.Note):
            continue
        arguments = remark.arguments
        if remark.form == taxonomy.REMARK_NUMBERS_COULD_BE_DATES:
            rule = f"{arguments[0]}"
            aside = tuple(f"{word}" for word in arguments[1:6])
        elif remark.form == taxonomy.REMARK_READ_AS_COUNTED_DATES:
            first = arguments[1]
            last = arguments[2]
            if isinstance(first, int) and isinstance(last, int):
                readings += [(f"{arguments[0]}", first, last)]
    if not rule or not readings:
        return None
    return DateCountsSaid(rule, aside, tuple(readings))


def _date_count_shape(
    fixed: str, said: DateCountsSaid
) -> str:
    """What synthtwin saw of a column of numbers in a counting band, in the question's own words.

    The years each member names are those of the block's published edges,
    which the description carries already; the set-aside numbers are this
    package's own words; no value of the column appears.
    """
    readings = ""
    for member, first, last in said.readings:
        if readings:
            readings = readings + "; "
        readings = readings + (
            f"read as {date_counts.TABLE[member].means}, they run from "
            f"{taxonomy.edge_year_said(first)} to {taxonomy.edge_year_said(last)}"
        )
    opening = "nearly every value is a number"
    if fixed:
        opening = fixed
    aside = ""
    named = date_counts.aside_listed(said.aside)
    if named:
        aside = (
            f"; some cells hold {named}: numbers such a system writes where "
            f"no date was given, or that name no real day"
        )
    return f"{opening}; {readings}{aside}"


# The words between a counting system and the years its dates run over, in question Q3's answers.
_THE_COLUMN_RUNS_FROM = " -- the column then runs from "


def _after(text: str, mark: str) -> str:
    """A sentence from the end of a mark in it on, '' where the mark is not in it. Raises TypeError for words that are not text (the offline audit's type gate)."""
    if not isinstance(text, str):
        raise TypeError("a sentence must be text")
    if not isinstance(mark, str):
        raise TypeError("a mark must be text")
    at = text.find(mark)
    return text[at + len(mark):] if at >= 0 else ""


def date_count_years(choice: Choice) -> str:
    """The years a counting system's answer says its column runs over, `2018 to 2024` (`_date_count_choices`), for a list with a line a word (plan P4-D637); '' for any other answer. Raises nothing."""
    return _after(choice.means, _THE_COLUMN_RUNS_FROM) if choice.answer in date_counts.MEMBERS else ""


def _date_count_choices(
    role: str, floor: int, said: DateCountsSaid
) -> "list[Choice]":
    """Question Q3's answers: the numbers first, then each member, then code and identifier.

    A question left open keeps the numbers, which is the reading the run took. Each
    member's answer is the word `--date-count` takes, and what it means
    names the system and the years the column then runs over; what it
    publishes is the column's dates, written back as the same counts.
    """
    every = _numeric_choices(ANSWER_MEASUREMENT, role, floor)
    dated: "list[Choice]" = []
    aside = ""
    if date_counts.aside_listed(said.aside):
        aside = (
            ", and a cell holding a number that names no date in it, or its "
            "count for 1 January 1900 or 31 December 9999, is counted as no "
            "value and written back as it is"
        )
    for member, first, last in said.readings:
        dated += [
            Choice(
                member,
                f"dates, kept as {date_counts.TABLE[member].means}{_THE_COLUMN_RUNS_FROM}"
                f"{taxonomy.edge_year_said(first)} to {taxonomy.edge_year_said(last)}",
                f"{_clock_publishes(floor, taxonomy.ROLE_DATETIME)}; how its "
                f"dates spread over the days of the week where it holds whole "
                f"dates; and the twin writes each date back as the same count, "
                f"spelled as this column spells it{aside}",
            )
        ]
    return every[:1] + dated + every[1:]


def _date_count_question(
    name: str,
    role: str,
    reason: "str | None",
    present: "list[str]",
    said: DateCountsSaid,
    floor: int,
) -> Question:
    """Question Q3 for one column, merged with the fixed-width question where it is asked too."""
    fixed = ""
    if reason == BECAUSE_FIXED_WIDTH or reason == BECAUSE_EACH_ON_ONE_ROW:
        # ...and lane HX5's shape (plan P4-D436), held as the width
        # question's is (`unanswered_identities`).
        fixed = _shape_of(reason, present, floor)
    return Question(
        name,
        role,
        BECAUSE_DATE_COUNTS,
        _date_count_shape(fixed, said),
        _date_count_choices(role, floor, said),
        ANSWER_MEASUREMENT,
    )


@dataclasses.dataclass(frozen=True, eq=False)
class SplitColumns:
    """The present cells `questions_for` split out of the columns it read.

    Handed to `person_questions`, which asks `taxonomy.split_missing` the
    same question of the same columns under the same settings, so each
    column is split once. ``cells[place]`` is the column object the list
    ``present[place]`` was split from, and `person_questions` takes a
    list only where the table's column at that place IS that object and
    the settings are equal to ``settings``; anything else it splits
    itself.
    """

    settings: taxonomy.Settings
    cells: "dict[int, list[str]]"
    present: "dict[int, list[str]]"


def questions_for(
    document: "dict[str, object]",
    table_columns: "list[list[str]]",
    settings: taxonomy.Settings,
    already: "list[str]",
    decimal_commas: "tuple[str, ...]" = (),
) -> "list[Question]":
    """Every column worth asking about, in the table's own order.

    `questions_and_splits_for` without the present cells it split, for
    a caller that asks nothing after it.
    """
    return questions_and_splits_for(
        document, table_columns, settings, already, decimal_commas
    )[0]


def _clock_hours(
    present: "list[str]", stamps: bool
) -> "tuple[bool, bool, bool]":
    """What the clocks of a column show about their face (landing T1).

    Whether every clock it reads writes no marker, whether every such
    hour lies in 1 to 12 -- which a 24-hour clock and a 12-hour clock
    written without AM or PM both write -- and whether some hour is
    written in one figure. Counts nothing that is published.
    """
    seen = False
    unmarked = True
    within = True
    one_figure = False
    for value in present:
        parts = parsing.clock_parts(
            parsing.stamp_halves(value)[1] if stamps else value
        )
        if parts is None:
            continue
        seen = True
        if parts[5]:
            unmarked = False
            continue
        if parts[0] < 1 or parts[0] > 12:
            within = False
        if parts[4] == 1:
            one_figure = True
    return seen and unmarked, seen and unmarked and within, one_figure


def _layout_clock_hours(present: "list[str]", format_name: str) -> bool:
    """Whether every cell a layout column reads has its hour from 1 to 12 (landing R2b).

    Asked only of a layout whose clock could be a 12-hour clock written
    with no marker (`parsing.layout_asks_twelve_hours`), read as the
    column was read, on the 24-hour clock: the hour as written. False
    where no cell reads. Counts nothing that is published.
    """
    items = parsing.layout_items(format_name)
    if items is None:
        return False
    seen = False
    looked: "dict[str, int]" = {}
    for value in present:
        if value in looked:
            continue
        looked[value] = 1
        reading = parsing.layout_reading(value, items)
        if reading is None or len(reading[0]) < 19:
            continue
        seen = True
        hour = int(reading[0][11:13])
        if hour < 1 or hour > 12:
            return False
    return seen


def layout_read_in_part(block: "dict[str, object]") -> bool:
    """Whether a described column was read under a layout in part (landing R2c).

    Its `resolution_mix` counts cells under a form other than its format:
    the partial forms `taxonomy._partial_layout` read short of a full
    rank, `17MAR2023:12:15` beside `17MAR2023:12:15:30`. Such a column is
    read on the 24-hour clock whatever is declared, since the partial
    reader takes no dial; the 12-hour question is not put on it
    (`_clock_question`), and a `--twelve-hour` naming it is told why it
    reached nothing (the Codex review of landing I3a, item 2). False for
    a column under no layout. Guarantees: a function of the block. Raises
    nothing. No I/O of any kind.
    """
    if "format" not in block or not parsing.is_layout_name(f"{block['format']}"):
        return False
    mix = block["resolution_mix"] if "resolution_mix" in block else None
    if not isinstance(mix, dict):
        return False
    for key in mix:
        count = mix[key]
        if f"{key}" != f"{block['format']}" and isinstance(count, int) and count > 0:
            return True
    return False


def _clock_question(
    block: "dict[str, object]",
    present: "list[str]",
    floor: int,
    twelve_hours: "tuple[str, ...]",
) -> "Question | None":
    """The question a column of unmarked clocks may raise (landing T1).

    TWO THINGS ITS VALUES CANNOT SETTLE. A column of clock times whose
    hours are written in one figure is also two numbers joined by a
    colon, which is how a duration in minutes and seconds is written --
    the question it was asked as free text before it was read, kept (the
    T1 design skeptic, item 3). And where every hour lies in 1 to 12 and
    no cell writes AM or PM, a 24-hour clock and a 12-hour clock are
    written alike (item 1); the answer `twelve-hour` is `--twelve-hour`,
    and a question left open keeps the 24-hour reading. A column declared a 12-hour
    clock, a column writing a marker, and a column of two-figure hours
    some of which pass twelve raise nothing. Since landing R2b a column
    read under a layout whose clock writes a mark after its hour is asked
    the same question on the same terms; a compact clock, `1405`, is not.
    """
    name = f"{block['name']}"
    role = f"{block['role']}"
    stamps = (
        role == taxonomy.ROLE_DATETIME
        and "format" in block
        and f"{block['format']}" in parsing.SLASHED_STAMPS
    )
    # -- 3b.R2b (P4-D383): AND A LAYOUT COLUMN whose clock could be a
    # 12-hour clock written with no marker, `14:05` or `14.05.09`.
    laid = (
        role == taxonomy.ROLE_DATETIME
        and "format" in block
        and parsing.layout_asks_twelve_hours(f"{block['format']}")
    )
    if role != taxonomy.ROLE_CLOCK and not stamps and not laid:
        return None
    if name in twelve_hours:
        return None
    # -- the Codex review of landing I3a, item 2: NOT ON A LAYOUT COLUMN
    # READ IN PART. The partial reader takes no dial, so the answer that
    # reads 12:15 as a quarter past midnight would reach nothing: 800
    # stamps at 12:15:30 beside 200 at 12:15 were offered it and, answered,
    # still published the median 2023-03-21 12:15:30.
    if laid and layout_read_in_part(block):
        return None
    if laid:
        unmarked = True
        within = _layout_clock_hours(present, f"{block['format']}")
        one_figure = False
    else:
        unmarked, within, one_figure = _clock_hours(present, stamps)
    if not unmarked:
        return None
    # THE CELLS THE COLUMN DID NOT READ, as its description counts them,
    # so the 12-hour question does not say "every value" of a column
    # holding some that are no clock it reads (the T1 review's item 10).
    unread = block["n_unparsed"] if "n_unparsed" in block else 0
    remainder = unread if isinstance(unread, int) else 0
    choices: "list[Choice]" = []
    if role == taxonomy.ROLE_CLOCK and one_figure:
        choices = _joined_choices(role, floor)
    if within:
        twelve = Choice(
            ANSWER_TWELVE_HOUR,
            "a 12-hour clock written without AM or PM -- 12:15 is a "
            "quarter past midnight",
            _publishes_under(ANSWER_TWELVE_HOUR, role, floor),
        )
        if not choices:
            choices = [
                Choice(
                    ANSWER_KEEP,
                    "leave it as it is -- a 24-hour clock, 12:15 is a "
                    "quarter past noon",
                    _publishes_under(ANSWER_KEEP, role, floor),
                )
            ]
        choices = [choices[0], twelve] + choices[1:]
        return Question(
            name, role, BECAUSE_TWELVE_HOUR,
            _shape_of(BECAUSE_TWELVE_HOUR, present, floor, "", remainder),
            choices, ANSWER_KEEP,
        )
    if choices:
        # ...AND THE COLON QUESTION COUNTS THE CELLS ITS SENTENCE SAYS ARE
        # NOT numbers joined by a colon, which is not the cells the column
        # left unread: a clock of the other precision, `1:00:00` among
        # minutes, is unread and is such numbers all the same.
        apart = 0
        for value in present:
            split = taxonomy.splits_into_numbers(value, ":")
            if split is None or len(split) < 2:
                apart = apart + 1
        return Question(
            name, role, BECAUSE_JOINED,
            _shape_of(BECAUSE_JOINED, present, floor, ":", apart),
            choices, ANSWER_KEEP,
        )
    return None


def asks_about_a_clock(question: Question) -> bool:
    """Whether a question is `_clock_question`'s, about a column read as times of day.

    The 12-hour question, on a clock or a slashed stamp, and the colon
    question a clock whose hours show one figure keeps (landing T1), and
    the clock-or-labels question of a column of few shared times (landing
    3b.5, plan P4-D373; at its merge into T1's tree a scripted run put
    that column under "read as measurements"). A caller saying what such
    a column is read as must not take it for text or for figures (the T1
    review's item 8). Guarantees: a function of the question; raises
    nothing; opens nothing.
    """
    if question.reason == BECAUSE_TWELVE_HOUR or question.reason == BECAUSE_FEW_CLOCK_TIMES:
        return True
    return question.reason == BECAUSE_JOINED and question.role == taxonomy.ROLE_CLOCK


# What the clock-or-labels question's `code` means (landing 3b.5, plan
# P4-D373): the answer that reads a column of few shared times as labels.
# `offers_labels_written_as_times` finds it among a question's choices,
# wherever `_with_the_labels_answer` carried it.
_LABELS_WRITTEN_AS_TIMES = (
    "labels that happen to be written as times -- each value names a group, "
    "not a moment"
)


def offers_labels_written_as_times(question: Question) -> bool:
    """Whether a question offers the clock-or-labels question's `code` (P4-D373).

    The clock-or-labels question offers it, and so does a 12-hour
    question the labels answer joined (`_with_the_labels_answer`); the
    colon question's own `code`, codes written in parts, is another
    answer. A caller offering `--code` for labels written as times asks
    this (the merge of landing 3b.5 beside landing T1). Guarantees: a
    function of the question; raises nothing; opens nothing.
    """
    for choice in question.choices:
        if choice.answer == ANSWER_CODE and choice.means == _LABELS_WRITTEN_AS_TIMES:
            return True
    return False


def _clock_or_labels_question(
    block: "dict[str, object]",
    present: "list[str]",
    settings: taxonomy.Settings,
    n_rows: int,
) -> "Question | None":
    """The question a column of few clock times raises (landing 3b.5).

    WHAT THE VALUES CANNOT SETTLE. Since plan P4-D373 a column of clock
    times is read as clock times however few different values it holds,
    where it used to be a set of labels once it held no more than the
    categories line (`taxonomy.categories_ceiling`). Both readings fit
    such a column: as times its shared values are published as heaps with
    their counts and the rest as counts of ten-minute stretches, and the
    twin writes times of day; as labels every value at least the floor's
    rows share is published with its count and the rest counted together.
    A question left open keeps the times; `code` is `--code` on this column.

    ASKED WHERE THE DATA DOES NOT SETTLE IT: where the column holds few
    enough different values for a set of labels and EVERY TIME inside its
    range -- between the two tail boundaries, both included, or every
    time of a column with no tails -- is written by at least the census
    line's rows, as every value of a list of labels the floor publishes
    is (`_times_each_shared`). Three shift starts are such a column, and
    so are twelve neighbouring minutes written twenty rows each: they
    stand out from nothing, so they publish a census and no heap, and the
    repair round asked only where heaps held the body -- but that the
    values sit side by side does not say they are times (the landing's
    review, item 3: the seed-0 twin of those 240 rows wrote `14:01` 39
    times and `14:08` 10 where each label had 20). Walk-ins at 10,000
    rows, 713 different times most of them on a few rows, are times, and
    nobody is asked.

    Guarantees: accepts the column's block, its present cells, the
    settings and the table's rows; returns the question or None. No cell
    of the column appears in it. Determinism: a function of the four.
    Raises nothing. No I/O.
    """
    if f"{block['role']}" != taxonomy.ROLE_CLOCK:
        return None
    different = block["n_distinct_folded"] if "n_distinct_folded" in block else None
    if not isinstance(different, int):
        return None
    if different > taxonomy.categories_ceiling(n_rows, settings):
        return None
    floor = settings.small_cell_floor
    if not _times_each_shared(block, present, parsing.census_floor(floor)):
        return None
    role = taxonomy.ROLE_CLOCK
    return Question(
        f"{block['name']}",
        role,
        BECAUSE_FEW_CLOCK_TIMES,
        _shape_of(BECAUSE_FEW_CLOCK_TIMES, present, floor),
        [
            Choice(
                ANSWER_KEEP,
                "leave it as it is -- times of day, such as when a shift "
                "starts",
                _publishes_under(ANSWER_KEEP, role, floor),
            ),
            Choice(
                ANSWER_CODE,
                _LABELS_WRITTEN_AS_TIMES,
                _publishes_under(ANSWER_CODE, role, floor),
            ),
        ],
        ANSWER_KEEP,
    )


def _times_each_shared(
    block: "dict[str, object]", present: "list[str]", line: int
) -> bool:
    """Whether every time inside a clock column's range is written by at
    least `line` rows (P4-D373; the landing's review, item 3).

    Inside its range: between the two tail boundaries, both included, or
    anywhere on a column with no tails, so a few stray times beyond the
    boundaries do not settle it. Each spelling is read once, in the
    column's form, and its rows added to the time it reads as; a cell the
    form leaves unread is no time and is not asked about.

    Guarantees: accepts the column's block, its present cells and the
    line; returns False where the block cannot be read or no time is
    inside. Determinism: a function of the three. Raises nothing. No I/O.
    """
    form = block["clock_form"] if "clock_form" in block else None
    if not isinstance(form, str) or form not in parsing.CLOCK_FORMS:
        return False
    lowest: "int | None" = None
    highest: "int | None" = None
    low = block["low_tail"] if "low_tail" in block else None
    high = block["high_tail"] if "high_tail" in block else None
    if isinstance(low, dict) and isinstance(high, dict):
        lowest = parsing.clock_ordinal(f"{low['boundary']}", form)
        highest = parsing.clock_ordinal(f"{high['boundary']}", form)
        if lowest is None or highest is None:
            return False
    spelled: "dict[str, int]" = {}
    for value in present:
        spelled[value] = (spelled[value] if value in spelled else 0) + 1
    rows_at: "dict[int, int]" = {}
    for spelling in spelled:
        at = parsing.clock_ordinal(spelling, form)
        if at is None:
            continue
        if lowest is not None and highest is not None and not lowest <= at <= highest:
            continue
        rows_at[at] = (rows_at[at] if at in rows_at else 0) + spelled[spelling]
    if not rows_at:
        return False
    for at in rows_at:
        if rows_at[at] < line:
            return False
    return True


def _with_the_labels_answer(question: Question, labels: Question) -> Question:
    """A clock column's question offering the labels answer too (P4-D373).

    THE LANDING'S REVIEW, ITEM 2: where the 12-hour question, or the colon
    question a clock in one figure raises, and the clock-or-labels
    question both fit one column, the first was asked alone and the second
    never was -- 100 rows each of `07:00`, `08:00` and `09:00` were
    offered `keep` and `twelve-hour`, so a person whose values name groups
    could not answer `code` in the questions file. One question per
    column, so the first is asked with every answer either offers: `code`
    joins it where it does not offer it already, and what was seen says
    why labels fit too.

    Guarantees: a function of the two questions; raises nothing; no I/O.
    """
    choices: "list[Choice]" = []
    offered = False
    for choice in question.choices:
        choices += [choice]
        if choice.answer == ANSWER_CODE:
            offered = True
    for choice in labels.choices:
        if choice.answer == ANSWER_CODE and not offered:
            choices += [choice]
    return Question(
        question.name,
        question.role,
        question.reason,
        f"{question.shape}; and {labels.shape}",
        choices,
        question.taken,
    )


def questions_and_splits_for(
    document: "dict[str, object]",
    table_columns: "list[list[str]]",
    settings: taxonomy.Settings,
    already: "list[str]",
    decimal_commas: "tuple[str, ...]" = (),
    people: "list[tuple[str, list[str]]] | None" = None,
) -> "tuple[list[Question], SplitColumns]":
    """Every column worth asking about, in the table's own order.

    Returned with the present cells split out of every column read on
    the way (`SplitColumns`), which `person_questions` takes rather than
    splitting the same columns again.

    ``people`` is the table's person columns read as the people they
    name (`people_of`), given by a caller that hands over a GROUP of the
    table's columns (`profile.questions_of` on a table read in groups;
    Codex's review of lane ID-ROOM4, item 2): a key whose person column
    stands in another group is counted in its people all the same, so the
    questions are the same whole and in groups. None reads them from
    ``document`` and ``table_columns``, the whole table.

    Guarantees:

    - Inputs: a profile document, the table's columns as text in the
      same order, the settings that produced it, and every column name
      already declared with `--code` or `--identifier`.
    - Determinism: a fixed function of the arguments.
    - Errors raised: none.
    - Boundary: opens no file and prints nothing. It decides what would
      be asked; whether anything is asked is the caller's.

    A column already declared is never asked about: the person has
    answered, and asking again would say their answer had not been
    heard. ``decimal_commas`` names the columns declared with
    `--decimal-comma`, which have answered the point question and only
    that one (the verification of landing 2b.2: a declared column of
    `2.433` beside `771` was still asked whether its point was a mark
    between thousands).
    """
    split_cells: "dict[int, list[str]]" = {}
    split_present: "dict[int, list[str]]" = {}
    blocks = document["columns"]
    if not isinstance(blocks, list):
        return [], SplitColumns(settings, split_cells, split_present)
    asked: list[Question] = []
    # THE PEOPLE THE TABLE IS COUNTED BY (lane ID-ROOM4, plan P4-D489): each
    # person column's cells as the people they name, for lane HX5's rule
    # counted in people (`_each_on_one_person`); none where the table
    # counts rows. A caller handing over a group gives the whole table's.
    if people is None:
        people = _people_of(blocks, table_columns, settings)
    position = 0
    for block in blocks:
        if not isinstance(block, dict):
            position = position + 1
            continue
        name = f"{block['name']}"
        role = f"{block['role']}"
        if name in already:
            position = position + 1
            continue
        if position >= len(table_columns):
            position = position + 1
            continue
        present, _absent = taxonomy.split_missing(
            table_columns[position], settings
        )
        split_cells[position] = table_columns[position]
        split_present[position] = present
        clock = _clock_question(
            block, present, settings.small_cell_floor,
            settings.forced_twelve_hour_clocks,
        )
        # ...or, where both readings fit, whether the times are labels
        # (landing 3b.5, plan P4-D373) -- and where both questions fit, the
        # first asked with every answer either offers (the review, item 2).
        labels = _clock_or_labels_question(
            block, present, settings, len(table_columns[position])
        )
        if clock is None:
            clock = labels
        elif labels is not None:
            clock = _with_the_labels_answer(clock, labels)
        if clock is not None:
            asked += [clock]
            position = position + 1
            continue
        # -- 3b.R2a (P4-D383): a layout nothing in its cells tells from a code.
        dates = _layout_question(block, present, settings.small_cell_floor)
        if dates is not None:
            asked += [dates]
            position = position + 1
            continue
        # -- Q-ID (lane CODES-3, plan P4-D428): a column of DICOM UIDs, on
        # any reading -- free text, labels, a number with words -- that is
        # not a date or a clock time (skeptic 1, items 4 and 9).
        if role not in _READ_AS_DATES_OR_TIMES and _a_column_of_uids(present):
            asked += [
                Question(
                    name,
                    role,
                    BECAUSE_FIGURES_JOINED_BY_POINTS,
                    _shape_of(
                        BECAUSE_FIGURES_JOINED_BY_POINTS,
                        present,
                        settings.small_cell_floor,
                    ),
                    _figures_joined_by_points_choices(
                        role, settings.small_cell_floor
                    ),
                    ANSWER_KEEP,
                )
            ]
            position = position + 1
            continue
        # -- lane HX5 (plan P4-D436): affixed numbers and numbers beside
        # labels, whole numbers each on one row, in sequence, or letters
        # and five figures; the numeric roles are asked below, after the
        # width questions, which keep their own.
        comma = name in decimal_commas
        # ...AND COUNTED IN PEOPLE beside a person column of the table (lane
        # ID-ROOM4, plan P4-D489): a second key that repeats on a person's
        # rows, one question and one hold, HX5's.
        holders: "list[list[str]]" = []
        if role in _EACH_ON_ONE_ROW_ROLES:
            holders = _holders_of(table_columns[position], present, people, name, settings)
        by_people = (
            role not in NUMERIC_ROLES
            and bool(holders)
            and not _whole_numbers_each_on_one_row(present, role, comma, name)
            and _each_on_one_person(present, holders, role, comma, name)
        )
        if by_people or (
            role not in NUMERIC_ROLES
            and _whole_numbers_each_on_one_row(present, role, comma, name)
        ):
            asked += [
                Question(
                    name,
                    role,
                    BECAUSE_EACH_ON_ONE_ROW,
                    (
                        _each_on_one_person_said(present, holders, comma, name, role)
                        if by_people
                        else _each_on_one_row_said(present, comma, name, role)
                    ),
                    _each_on_one_row_choices(role, settings.small_cell_floor),
                    ANSWER_KEEP,
                )
            ]
            position = position + 1
            continue
        if role not in NUMERIC_ROLES and role not in JOINED_ROLES:
            position = position + 1
            continue
        reason: "str | None"
        mark = ""
        remainder = 0
        if role == taxonomy.ROLE_JOINED:
            # THE PUBLISHED READING IS THE EVIDENCE (integration repair of
            # landing 2b.5). Rule 9c reads a pair spaced `1234 / 5`, and a
            # column with a cell that is not a pair, as joined numbers,
            # and the recogniser below re-parses on bare marks with every
            # cell a pair -- so both published an average of each number
            # with nothing asked, while the bare column was asked. A
            # column declared a measurement is in ``already`` above.
            reason = BECAUSE_JOINED
            mark = f"{block['separator']}" if "separator" in block else ""
            unparsed = block["n_unparsed"] if "n_unparsed" in block else 0
            remainder = unparsed if isinstance(unparsed, int) else 0
        elif role in JOINED_ROLES:
            reason = why_joined_is_worth_asking(present)
        else:
            reason = why_worth_asking(present)
        # ...AND A KEY WHOSE UNKNOWN PATIENTS ARE WRITTEN `-1` (plan
        # P4-D401): a placeholder of a minus sign and one figure does not
        # silence the question its other cells raise.
        shaped = present
        signs = 0
        if reason is None and role in NUMERIC_ROLES:
            beside = _beside_sign_placeholders(present)
            # ...AT EVERY WIDTH THE FIXED-WIDTH QUESTION READS (repair 1
            # of lane GG, plan P4-D440; skeptic 1, item 2): sixty patient
            # keys of three figures beside a warehouse key's `-1` on 2 % of rows
            # printed all sixty and wrote 19,556 of 20,000 twin cells real
            # at 20,000 rows, while the same keys without the `-1` were
            # held -- one ordinary token defeating a hold (lane HX4's
            # addendum). The placeholders are set aside under the same
            # cap, and the rest asked as they would be without them.
            #
            # ...AND WHATEVER THEIR SHARE OR WIDTH (repair 2 of lane GG, the
            # orchestrator's LANE GG RULINGS 3 (1), from its verify's item 2):
            # the same keys beside `-99` on 2 % of rows, or beside `-1` on
            # 40 %, printed all sixty (57 of 60) and wrote 19,617 (12,061)
            # of 20,000 twin cells real, so every negative whole number and
            # every run of nines is set aside where the sign route above
            # leaves the question unasked, provided the floor's number of
            # cells is left -- but a run of nines the column's other
            # numbers run on through is one of them (Codex's review of
            # lane GG, item 2: a pulse of 99 to 159 was held as a key).
            if not (
                beside
                and why_worth_asking(beside) in (BECAUSE_FIXED_WIDTH, BECAUSE_PADDED)
            ):
                beside = _beside_width_placeholders(
                    present, settings.small_cell_floor
                )
            if beside and why_worth_asking(beside) in (
                BECAUSE_FIXED_WIDTH,
                BECAUSE_PADDED,
            ):
                reason = why_worth_asking(beside)
                shaped = beside
                signs = len(present) - len(beside)
        # ...AND A WHOLE NUMBER EXPORTED AS A DECIMAL (lane CODES-3, plan
        # P4-D428; skeptic 1, item 3): `31000000.00`, the same noughts after
        # the point on every cell, is read as its bare figures, so the
        # fixed-width or padded question its figures raise is put and the
        # column held, as the same numbers written without the point are
        # (measured: read as a count, asked nothing, 598 of 600 real
        # encounter numbers in the twin and 19,998 of 20,000).
        noughts = ""
        if reason is None and role in NUMERIC_ROLES:
            bare = _without_nought_places(present)
            if bare and why_worth_asking(bare) in (BECAUSE_FIXED_WIDTH, BECAUSE_PADDED):
                reason = why_worth_asking(bare)
                shaped = bare
                noughts = (
                    "; each is written with the same noughts after a point, "
                    "set aside here"
                )
        if reason == BECAUSE_POINT_THOUSANDS and name in decimal_commas:
            reason = None
        # ...AND WHOLE NUMBERS EACH ON ONE ROW OR IN SEQUENCE (lane HX5,
        # plan P4-D436), where no width question is put: `9701` up, one a
        # row, crosses a power of ten and was a count asked nothing.
        by_people = False
        if (
            reason is None
            and role in NUMERIC_ROLES
            and _whole_numbers_each_on_one_row(present, role, comma, name)
        ):
            reason = BECAUSE_EACH_ON_ONE_ROW
        elif (
            reason is None
            and role in NUMERIC_ROLES
            and holders
            and _each_on_one_person(present, holders, role, comma, name)
        ):
            # ...counted in people beside a person column (plan P4-D489).
            reason = BECAUSE_EACH_ON_ONE_ROW
            by_people = True
        # -- 3b.R4 (P4-D384): QUESTION Q3, where the description's own
        # remarks say the column's numbers lie where a counting system
        # writes dates (NF113) -- one question with the fixed-width one
        # where both are asked, and a question left open keeps the numbers either way.
        counted_asked = _date_counts_said(block)
        if counted_asked is not None and role in NUMERIC_ROLES:
            asked += [
                _date_count_question(
                    name, role, reason, present, counted_asked,
                    settings.small_cell_floor,
                )
            ]
            position = position + 1
            continue
        if reason is not None:
            # THE READING RECORDED HERE IS THE ONE THE TOOL TAKES, and
            # never the one it ought to take. A questions file that
            # named a reading the run does not take would be the one
            # thing this file may never be, so both branches follow
            # `taxonomy.profile_column` exactly -- which is why the
            # padded column below says `measurement`, and why the
            # docstring records the ruling that would have made it say
            # `code` and the measurement that withdrew it.
            if reason == BECAUSE_JOINED:
                # ENTER KEEPS THE READING THE COLUMN ALREADY HAS, which
                # for a joined-looking column is text or labels and is
                # never `joined`: declaring it joined CHANGES the
                # reading (review round 1, item 3).
                choices = _joined_choices(role, settings.small_cell_floor)
                taken = ANSWER_KEEP
            elif reason == BECAUSE_POINT_THOUSANDS:
                choices = _point_choices(role, settings.small_cell_floor)
                taken = ANSWER_MEASUREMENT
            elif reason == BECAUSE_EACH_ON_ONE_ROW:
                # Lane HX5 (plan P4-D436): `keep` first, the reading in
                # force, as the list question puts it.
                choices = _each_on_one_row_choices(role, settings.small_cell_floor)
                taken = ANSWER_KEEP
            else:
                choices = _numeric_choices(
                    ANSWER_MEASUREMENT, role, settings.small_cell_floor
                )
                taken = ANSWER_MEASUREMENT
                # -- lane TR (P4-D473): Q-CLOCK is this question with one
                # more answer, where rule 5c's conditions hold; its hold
                # stands until it is answered (ZR.2).
                if (
                    reason in (BECAUSE_PADDED, BECAUSE_FIXED_WIDTH)
                    and role != taxonomy.ROLE_DATETIME
                    and taxonomy.clock_figures_fit(present)
                ):
                    choices += [
                        _clock_figures_choice(role, settings.small_cell_floor)
                    ]
            # A column of padded ages is counted in words as the top-code
            # reads it (plan P4-D427, its second repair): `103` written
            # `090` too, so the sentence names no count the top-coded
            # description would not.
            if reason == BECAUSE_PADDED and taxonomy.safe_harbor_reach(
                shaped, False, frozenset([""]), settings.small_cell_floor,
                False, True, said=taxonomy.named_as_an_age(name),
                # ...and a name naming a measurement leaves it out, as the
                # description reads it (lane RX-1, R3; a name opening with
                # a count word read with its values, lanes ZIPAGE-1, FIX-A1).
                measured=taxonomy.named_as_a_measurement_of(name, shaped, False, frozenset([""])),
            ) == taxonomy.SAFE_HARBOR_AGES:
                shaped = taxonomy.top_coded_cells(shaped)
            said = _shape_of(
                reason, shaped, settings.small_cell_floor, mark, remainder
            )
            if reason == BECAUSE_EACH_ON_ONE_ROW:
                # ...said under the column's own decimal comma and name,
                # as the rule read it (Codex's review of lane HX5, item 4).
                said = _each_on_one_row_said(present, comma, name, role)
                if by_people:
                    said = _each_on_one_person_said(present, holders, comma, name, role)
            asked += [
                Question(
                    name,
                    role,
                    reason,
                    said
                    + _signs_said(signs, len(present), settings.small_cell_floor)
                    + noughts,
                    choices,
                    taken,
                )
            ]
        position = position + 1
    return asked, SplitColumns(settings, split_cells, split_present)


def _comma_choices(role: str, floor: int) -> "list[Choice]":
    """Q-COMMA's two answers, the values kept as written first (plan P4-D443)."""
    return [
        Choice(
            ANSWER_KEEP,
            "values to keep as written -- each a label, or choices with a "
            "comma between them",
            _publishes_under(ANSWER_KEEP, role, floor),
        ),
        Choice(
            ANSWER_DECIMAL_COMMA,
            "numbers written with a comma for the decimal point -- `2,5` is "
            "two and a half",
            _publishes_under(ANSWER_DECIMAL_COMMA, role, floor),
        ),
    ]


def _comma_thousands_choices(role: str, floor: int) -> "list[Choice]":
    """The mirror question's three answers, the comma between thousands first (plan P4-D443)."""
    return [
        Choice(
            ANSWER_MEASUREMENT,
            "measurements written with a comma between their thousands -- "
            "`1,250` is one thousand two hundred and fifty",
            _publishes_under(ANSWER_MEASUREMENT, role, floor),
        ),
        Choice(
            ANSWER_DECIMAL_COMMA,
            "measurements written with a comma for the decimal point -- "
            "`1,250` is one and a quarter",
            _publishes_under(ANSWER_DECIMAL_COMMA, role, floor),
        ),
        Choice(
            ANSWER_CODE,
            "codes -- a coding system, where the value stands for a "
            "thing rather than counting one",
            _publishes_under(ANSWER_CODE, role, floor),
        ),
    ]


def _below_a_thousand_beside_commas(
    present: "list[str]", beside_a_unit: bool = False
) -> bool:
    """Whether every value without a comma is a whole number below a thousand, written plainly.

    The mirror of `why_worth_asking`'s point rule (landing 2b.2): a cell
    written any other way -- four figures with no comma, a sign, a word --
    settles that the comma is not a mark between thousands, or that the
    column is no column of such numbers, and nothing is asked.
    ``beside_a_unit`` reads each value's number without its unit and
    comparison first (`800 mg` is `800`; repair 1 of lane UN-1b, Codex
    item 6).
    """
    for value in present:
        if "," in value:
            continue
        body = _without_sign_or_padding(
            parsing.number_beside_a_unit(value) if beside_a_unit else value
        )
        if not _written_below_a_thousand(body):
            return False
    return True


def comma_questions(
    document: "dict[str, object]",
    table_columns: "list[list[str]]",
    settings: taxonomy.Settings,
    already: "list[str]",
    asked: "list[Question]",
    split: "SplitColumns | None" = None,
    decimal_commas: "tuple[str, ...]" = (),
) -> "list[Question]":
    """Question Q-COMMA and its mirror, to every column no other question reaches (plan P4-D443).

    LANE UN-1b (the zoo-fix plan's 2.1b (c) v2.1). A decimal comma is
    read undeclared only where the cells settle it
    (`parsing.decimal_comma_inferred`); where they cannot, the person who
    holds the table is asked, in one question about the data:

    - Q-COMMA, of a column read as labels or text whose every comma cell
      is one figure either side of the comma, or two whole numbers picked
      from one list -- a decimal written with a comma, or two choices.
      a question left open keeps the values as written;
    - its MIRROR, of a column read as numbers with a comma between
      thousands, bare or beside a unit (`1,250 mg`; repair 1, Codex item
      6), whose every comma has three figures after it and whose every
      other number is below a thousand -- `1,250` is one thousand two
      hundred and fifty, or one and a quarter. A question left open keeps the
      thousands.

    ONE QUESTION A COLUMN: a column some question already reaches -- the
    person question above all, which holds the column until answered
    (plan P4-D401) -- is not put this one, nor a column declared, nor
    one whose comma is declared, answered or inferred.

    Guarantees: accepts the description, the table's columns in order,
    the settings, the names declared already, the questions already put,
    what `questions_and_splits_for` split, and the columns whose comma is
    read as the decimal point; returns the new questions in the table's
    order. A fixed function of the arguments. Raises nothing. No I/O,
    and no cell of the table appears in what it returns.
    """
    blocks = document["columns"]
    if not isinstance(blocks, list):
        return []
    spoken: "dict[str, bool]" = {}
    for question in asked:
        spoken[question.name] = True
    found: "list[Question]" = []
    position = 0
    for block in blocks:
        if not isinstance(block, dict):
            position = position + 1
            continue
        name = f"{block['name']}"
        role = f"{block['role']}"
        if (
            name in already
            or name in spoken
            or name in decimal_commas
            or position >= len(table_columns)
            or role in _READ_AS_DATES_OR_TIMES
            or role == taxonomy.ROLE_IDENTIFIER
        ):
            position = position + 1
            continue
        if (
            split is not None
            and position in split.present
            and split.cells[position] is table_columns[position]
            and split.settings == settings
        ):
            present = split.present[position]
        else:
            present, _absent = taxonomy.split_missing(
                table_columns[position], settings
            )
        verdict = parsing.decimal_comma_inferred(present)
        floor = settings.small_cell_floor
        if verdict in (
            parsing.COMMA_ONE_FIGURE_EACH_SIDE, parsing.COMMA_TWO_PICKS
        ) and role not in NUMERIC_ROLES:
            found += [
                Question(
                    name,
                    role,
                    BECAUSE_COMMA,
                    _shape_of(BECAUSE_COMMA, present, floor),
                    _comma_choices(role, floor),
                    ANSWER_KEEP,
                )
            ]
        elif (
            verdict == parsing.COMMA_THREE_FIGURES
            and (role in NUMERIC_ROLES or role == taxonomy.ROLE_AFFIXED)
            and _below_a_thousand_beside_commas(
                present, role == taxonomy.ROLE_AFFIXED
            )
        ):
            found += [
                Question(
                    name,
                    role,
                    BECAUSE_COMMA_THOUSANDS,
                    _shape_of(BECAUSE_COMMA_THOUSANDS, present, floor),
                    _comma_thousands_choices(role, floor),
                    ANSWER_MEASUREMENT,
                )
            ]
        position = position + 1
    return found


def _unit_choices(role: str, floor: int) -> "list[Choice]":
    """Q-UNIT's three answers, the labels kept first (plan P4-D438)."""
    return [
        Choice(
            ANSWER_KEEP,
            "labels to keep as written -- a list of values, each its own "
            "category",
            _publishes_under(ANSWER_KEEP, role, floor),
        ),
        Choice(
            ANSWER_MEASUREMENT,
            "amounts in that unit -- quantities somebody counted or "
            "measured",
            _publishes_under(ANSWER_MEASUREMENT, role, floor),
        ),
        Choice(
            ANSWER_CODE,
            "codes -- a coding system, where the value stands for a "
            "thing rather than counting one",
            _publishes_under(ANSWER_CODE, role, floor),
        ),
    ]


def unit_questions(
    document: "dict[str, object]",
    table_columns: "list[list[str]]",
    settings: taxonomy.Settings,
    already: "list[str]",
    asked: "list[Question]",
    split: "SplitColumns | None" = None,
    decimal_commas: "tuple[str, ...]" = (),
    harbor_no: "tuple[str, ...]" = (),
) -> "tuple[list[Question], tuple[str, ...]]":
    """Question Q-UNIT, and every column it reaches (lane UN-1a, plan P4-D438).

    ASKED OF A COLUMN RULE 7 KEPT AS LABELS (`categorical`) where the
    answer `measurement` would read every cell as a number beside a
    unit (`taxonomy.reads_as_a_unit`): every level cleared the floor,
    so rule 7 kept its exact list, or a word stands in front of the
    number, which rule 7 does not stand aside for undeclared (`Stage 2`,
    `Grade 3`: amendment A-P4-58 asks rather than guesses). The answer
    `measurement` is rule 7's stand-aside (ii): the column is read as
    numbers. Measured on the health data zoo at 20,000 rows: the US
    vitals' `weight` in pounds keeps 161 levels, every one clearing the
    floor, so it stays an exact list unless the person says otherwise.

    ONE QUESTION A COLUMN. A column some question already reaches -- the
    person question above all, which holds the column until answered
    (plan P4-D401) -- is not put this one: its name is returned among
    the columns reached, and `with_unit_answers` adds `measurement` and
    `code` to the question it is put, so the person answers once.

    THE SAFE HARBOR QUESTION FIRST, THEN THIS ONE (plan P4-D634). A column
    that question reaches is put it alone, as an age or a ZIP code may
    stand among its amounts; once it is answered `no` (``harbor_no``) the
    column is asked this one like any other. Until then it never was: a
    laboratory value written `<5` or as a number, some of them past 89,
    answered `no`, stayed a list of labels, and its high values, each on a
    few rows, were pooled with nobody told.

    Guarantees: accepts the description, the table's columns in order,
    the settings, the names declared already, the questions already put
    and what `questions_and_splits_for` split; returns the new questions
    in the table's order and every column reached. A fixed function of
    the arguments. Raises nothing. No I/O, and no cell of the table
    appears in what it returns.
    """
    blocks = document["columns"]
    if not isinstance(blocks, list):
        return [], ()
    spoken: "dict[str, bool]" = {}
    for question in asked:
        spoken[question.name] = True
    found: "list[Question]" = []
    reached: "list[str]" = []
    position = 0
    for block in blocks:
        if not isinstance(block, dict):
            position = position + 1
            continue
        name = f"{block['name']}"
        role = f"{block['role']}"
        if (
            role != taxonomy.ROLE_CATEGORICAL
            or name in already
            or position >= len(table_columns)
        ):
            position = position + 1
            continue
        if (
            split is not None
            and position in split.present
            and split.cells[position] is table_columns[position]
            and split.settings == settings
        ):
            present = split.present[position]
        else:
            present, _absent = taxonomy.split_missing(
                table_columns[position], settings
            )
        # ...and never where the Safe Harbor question reaches the column
        # (plan P4-D427): that question is the one put, one a column,
        # until it is answered `no` (plan P4-D634).
        if taxonomy.reads_as_a_unit(
            present, settings, name in decimal_commas
        ) and (name in harbor_no or not taxonomy.safe_harbor_reach(
            present, name in decimal_commas, frozenset(),
            settings.small_cell_floor, True,
            # ...its name read as the description reads it (lane HB3-a2,
            # plan P4-D486): a column named as an age never leaves the
            # reach by the units its cells write.
            said=taxonomy.named_as_an_age(name),
            # ...and a name naming a measurement leaves it out of the age
            # reach, as the description reads it (lane RX-1, R3; a name
            # opening with a count word read with its values, lanes ZIPAGE-1, FIX-A1).
            measured=taxonomy.named_as_a_measurement_of(name, present, name in decimal_commas, frozenset()),
            # ...and one naming an amount, a time or a code system leaves it
            # out of the ZIP reach, as the description reads it (lane
            # PUBFIX-1; the name of a year waits on its years, there): a cost
            # written `<1000` or as a number was put neither question.
            zip_free=taxonomy.named_as_no_zip(name) and not taxonomy.named_as_years(name),
        )):
            reached += [name]
            if name not in spoken:
                found += [
                    Question(
                        name,
                        role,
                        BECAUSE_UNIT,
                        _shape_of(BECAUSE_UNIT, present, settings.small_cell_floor),
                        _unit_choices(role, settings.small_cell_floor),
                        ANSWER_KEEP,
                    )
                ]
        position = position + 1
    return found, tuple(reached)


def with_unit_answers(
    questions: "list[Question]", reached: "tuple[str, ...]", floor: int
) -> "list[Question]":
    """The questions put, each to a column Q-UNIT reaches offering its answers too (plan P4-D438).

    P4-D419's ZR.2: where two questions fit one column they are ONE
    question offering the answers of both. `measurement` and `code` are
    added after the answers the question already offers, so what a question left open keeps, the
    reading taken and the order a person reads stay as they were; a
    question that already offers one keeps its own words for it. A
    question that holds its column until answered (P4-D401) still
    holds it: `measurement` is one more answer that releases it. The
    list question of a register (P4-D424) is left as it is: a record
    number closed by `;`, quoted or written beside `pending` is a key,
    not an amount in a unit, as a letter flush in front is
    (`taxonomy.reads_as_a_unit`), and its question says what it is.

    Guarantees: accepts the questions, the columns reached and the
    floor; returns the questions in the same order. A fixed function of
    them. Raises nothing. No I/O.
    """
    if not reached:
        return questions
    out: "list[Question]" = []
    for question in questions:
        if question.name not in reached or question.reason in (
            BECAUSE_UNIT, BECAUSE_LISTED_RECORD_NUMBERS
        ):
            out += [question]
            continue
        offered = [choice.answer for choice in question.choices]
        more = [
            choice
            for choice in _unit_choices(question.role, floor)
            if choice.answer != ANSWER_KEEP and choice.answer not in offered
        ]
        out += [dataclasses.replace(question, choices=question.choices + more)]
    return out


# THE PLACEHOLDER A KEY WRITES FOR "NOBODY" (plan P4-D401). A warehouse
# key writes an unknown or not-applicable member as `-1` or `-2` beside
# keys all one width (measured: a patient key of six figures, unknown
# patients written `-1`), and the one short signed cell silenced the
# fixed-width question, so the key was read as a measurement with
# nothing asked -- and published 57 of its 60 real keys as rungs, mode
# and tail values. Set aside, such cells -- a minus sign and one figure,
# a lone `0`, or nines alone (lane HX's verify, item 1: `0` and
# `999999999` silenced it the same way), at most a third of the cells --
# leave the question the rest raise, WHERE THE REST ARE FIVE FIGURES OR
# MORE: a systolic pressure, a platelet count in thousands or a birth
# weight in grams writing `-1` or `-9` for a missing reading is three or
# four figures wide, and the rule held them (lane HX's tripwire, item 7).
_SIGN_PLACEHOLDER_SHARE = 3
_KEY_FIGURES = 5


def _a_width_placeholder(value: str) -> bool:
    """Whether a cell is a minus sign and one figure, a lone `0`, or nines alone."""
    if value == "0":
        return True
    if len(value) == 2 and value[0] == "-" and "1" <= value[1] <= "9":
        return True
    if len(value) < 2:
        return False
    for character in value:
        if character != "9":
            return False
    return True


def _without_nought_places(present: "list[str]") -> "list[str]":
    """Every cell's figures before the point, where each is a whole number written
    with the same noughts after one point (`31000000.00`); [] otherwise (P4-D428).

    A fixed function of the cells. Raises nothing. No I/O.
    """
    bare: "list[str]" = []
    places = -1
    for value in present:
        if not parsing.noughts_after_the_point(value):
            return []
        point = 0
        while value[point] != ".":
            point = point + 1
        if point < 1 or not _is_plain_whole_number(value[:point]):
            return []
        for character in value[point + 1:]:
            if character != "0":
                return []
        if places >= 0 and len(value) - point - 1 != places:
            return []
        places = len(value) - point - 1
        bare += [value[:point]]
    return bare


def _beside_sign_placeholders(present: "list[str]") -> "list[str]":
    """The cells left once the placeholders a key writes are set aside.

    A placeholder is a minus sign and one figure, a lone `0`, or nines
    alone (`_a_width_placeholder`). Empty where none is, where nothing
    else is left, where they are more than a third of the cells, or
    where a cell left is shorter than five characters. Guarantees: a
    fixed function of the cells. Raises nothing. No I/O.
    """
    rest: "list[str]" = []
    for value in present:
        if _a_width_placeholder(value):
            continue
        rest += [value]
    signs = len(present) - len(rest)
    if signs == 0 or not rest or signs * _SIGN_PLACEHOLDER_SHARE > len(present):
        return []
    for value in rest:
        if len(value) < _KEY_FIGURES:
            return []
    return rest


def _a_width_route_placeholder(value: str) -> bool:
    """Whether a cell is a placeholder the width route sets aside: a lone `0`,
    a negative whole number (`-1`, `-2`, `-99`, `-999`) or nines alone.

    Lane GG's repair 2, the orchestrator's LANE GG RULINGS 3 (1). Raises
    nothing.
    """
    if value == "0" or _all_nines(value):
        return True
    if len(value) < 2 or value[0] != "-" or value[1] == "0":
        return False
    for character in value[1:]:
        if not "0" <= character <= "9":
            return False
    return True


def _all_nines(value: str) -> bool:
    """Whether a cell is two nines or more and nothing else."""
    if len(value) < 2:
        return False
    for character in value:
        if character != "9":
            return False
    return True


def _beside_width_placeholders(present: "list[str]", floor: int) -> "list[str]":
    """The cells left once a key's placeholders are set aside, at any width and share.

    `_beside_sign_placeholders` without its five-figure condition (repair
    1 of lane GG, plan P4-D440; its skeptic 1, item 2) and without its
    cap of one cell in three (repair 2, the orchestrator's LANE GG
    RULINGS 3 (1), as lane SH's ADDENDUM 3 sets aside its reaches'
    placeholders whatever their share): the route that calls it puts a
    question only where the cells left are what the fixed-width or
    padded question asks of a column with no placeholder at all -- one
    width of three figures or more, or a leading nought -- so keys of
    three or four figures beside `-1`, `-99` or `999`, on 2 % of rows or
    on 40 %, are asked as the same keys without them are. A placeholder
    is a lone `0`, a negative whole number or nines alone
    (`_a_width_route_placeholder`) -- BUT A RUN OF NINES THE OTHER NUMBERS RUN ON
    THROUGH IS NOT ONE (Codex's review of lane GG, item 2): a pulse of 99
    to 159 holds `100` beside its `99`, so the `99` is one of its values
    and the column keeps the two widths it has, as it did before; the
    same cells as a key beside a placeholder `99` are one key of mixed
    width, which only the column's name can tell (lane HB's item 14,
    plan P4-D440's limits). The price is the one question a measurement
    of one width beside such a placeholder is now asked, which the same
    measurement without it was asked already (P4-D440 names them).
    Empty where no placeholder is, or where fewer than ``floor`` cells
    are left. Guarantees: a fixed function of the cells and the floor.
    Linear in the cells. Raises nothing. No I/O.
    """
    others: "dict[str, bool]" = {}
    for value in present:
        if not _a_width_route_placeholder(value):
            others[value] = True
    rest: "list[str]" = []
    for value in present:
        if _a_width_route_placeholder(value) and not (
            _all_nines(value)
            and (f"{int(value) + 1}" in others or f"{int(value) - 1}" in others)
        ):
            continue
        rest += [value]
    if len(rest) == len(present) or len(rest) < floor:
        return []
    return rest


def _uid_cells(present: "list[str]") -> "list[str]":
    """The cells of a column Q-ID reads as UIDs, words aside; [] where it reads none.

    Every present cell holding no figure at all (`UNKNOWN`, `Not
    known.`, `-`) is set aside, whatever their share, as the keys beside
    words set them aside (skeptic 1 of lane CODES-3, item 9: one
    `UNKNOWN` made 599 UIDs a number with words, and nothing was asked;
    the verify of its repair 1, finding 4: words on two cells in five);
    every other cell must be a UID (`parsing.is_a_uid`), and where words
    were set aside the UIDs fill the floor's cells at least. A fixed
    function of the cells. Raises nothing. No I/O.
    """
    uids: "list[str]" = []
    aside = 0
    for value in present:
        if _holds_no_figure(value):
            aside = aside + 1
            continue
        if not parsing.is_a_uid(value):
            return []
        uids += [value]
    if aside and len(uids) < _KEY_CELLS_AT_LEAST:
        return []
    return uids


def _a_column_of_uids(present: "list[str]") -> bool:
    """Q-ID's trigger (plan P4-D428): UIDs, every one different or each naming an item.

    The column's cells, words aside (`_uid_cells`), are DICOM UIDs with
    two points or more: the grammar `[012](\\.(0|[1-9]\\d*))+`. Where
    every one is different it is asked as the zoo's study UID was. Where
    they REPEAT -- a study or series UID on the rows of each of its images
    (skeptic 1, item 4: 30 series UIDs published as labels at 600 rows,
    1,000 at 20,000, the twin writing real ones on every row) -- it is
    asked where every different value holds an arc after its
    organisation's root (`_an_arc_naming_an_item`): the serial number,
    timestamp or random number a UID names one item by, which no version
    number (`2.1.0`) or section number holds. A column under the DICOM
    standard's own root is never asked.
    Over the battery's columns of figures and marks with nearly every
    value different -- `pressure` (figures and `/`) and `amount` (figures
    and one point) -- no cell is of the grammar (plan P4-D419's ZR.2). A
    fixed function of the cells. Raises nothing. No I/O, and no cell
    reaches what it returns.
    """
    uids = _uid_cells(present)
    if not uids:
        return False
    seen: "dict[str, bool]" = {}
    standard = True
    for value in uids:
        seen[value] = True
        standard = standard and value[: len(_THE_STANDARDS_ROOT)] == _THE_STANDARDS_ROOT
    if standard:
        # THE DICOM STANDARD'S OWN UIDS NAME NO ITEM (the verify of lane
        # CODES-3's repair 1, finding 5 (i)): a SOP Class UID
        # `1.2.840.10008.5.1.4.1.1.2` or a Transfer Syntax UID
        # `1.2.840.10008.1.2.1` names a kind of object or an encoding, the
        # same in every hospital, so a column under the standard's root
        # is never asked.
        return False
    if len(seen) == len(uids):
        return True
    for value in seen:
        if not _an_arc_naming_an_item(value):
            return False
    return True


_THE_STANDARDS_ROOT = "1.2.840.10008."


def _an_arc_naming_an_item(uid: str) -> bool:
    """Whether a UID holds an arc after its organisation's root (plan P4-D428).

    Read after the cut a published root takes (`parsing.
    uid_after_the_organisation`): the root ends before the first arc of
    five figures or more, three arcs after the organisation arc at the
    latest, at the first later arc of four figures or more, and at the
    fifth arc where no organisation arc is found, so what is left could
    name a study, a series, an image or a moment, and the organisation
    arc itself -- GE's 113619 -- names none (the verify of lane CODES-3's
    repair 1, finding 5 (i)). A version
    number `2.1.0`, a section number `1.2.3` and a code system's OID
    `2.16.840.1.113883.6.96` leave nothing after their root.
    """
    if not isinstance(uid, str):
        raise TypeError("a cell to ask about must be text")
    return bool(parsing.uid_after_the_organisation(uid))


# A COLUMN OF WHOLE NUMBERS EACH ON ONE ROW IS ASKED (lane HX5, plan
# P4-D436; the live exposure lane E0c's strict twin scan measured on
# ccebc947). The zoo's `titled_report.report_ref` -- `RPT` and six figures,
# one a row, in sequence -- was read as an affixed number and asked nothing:
# its description published the run's percentile ladder and the twin wrote
# the sequence again, 598 of 600 real references at 600 rows and 19,998 of
# 20,000 at 20,000. Plain figures crossing a power of ten (`99701` up, one
# a row) were a count publishing the same ladder, and `ACC` and six figures
# on about four rows in three were affixed numbers printing 50 real record
# numbers as rungs. Every route of the person rule asks from two rows a
# value on average (`PERSON_ROWS_PER_VALUE`), and the width question asks
# plain figures of one width only, so nothing reached them. So a column is
# asked where:
#
# * it is read as a count, a measurement, numbers too large for a float, an
#   affixed number or numbers beside labels (`_EACH_ON_ONE_ROW_ROLES`), and
#   is not the row index a writer put in front of the table (`Unnamed: 0`
#   or `rownames` holding 0, 1, 2, ... or 1, 2, 3, ... in file order: the
#   file's own numbering, which carries no fact beyond the row count and
#   which the twin writes as the row sequence, plan P4-D76);
# * its present cells are WORDS (no figure) and PLACEHOLDERS, set aside
#   whatever their share as route two's arm sets them aside (plan
#   P4-D428): `-1` to `-999`, a lone `0`, nines alone, minus nines of any
#   width (`-9999`), and any negative whole number at least the floor's
#   cells repeat (lane SH's addenda 2 and 3: `-9999` on one row in fifty
#   took a run out and published its ladder); and WHOLE NUMBERS: figures
#   alone as route four reads them (`_key_figures`: `100001`, `100001.0`,
#   `123,456`), after a sign (`-300001`, `+300001`: a `+` writes the same
#   number as none does, a `-` is a form of its own and no prefix for arm
#   (c); the verify of repair 1, item 1), or figures after an opening of
#   one to twelve letters, an opening of letters, one to four figures and
#   a mark (`S24-`, `AB12_`), or with a mark (`-`, `_` or `.`) and one or
#   two letters after them (`300001-A`, `300001.A`;
#   `_a_whole_number_after_letters`) -- the label after a sign, joined by
#   a mark or a space, or closed by one check letter (`#MR1000013`,
#   `MR.1000013`, `MR 1000013`, `MR1000013A`), and figures after a number
#   sign alone (`#1000013`; lane CZ-A2, plan P4-D469) --, or, where the column is read as an
#   affixed number, between the prefix and the suffix that reading takes
#   where the suffix holds a figure (`P200000Q4444`;
#   `_a_whole_number_between_affixes`, lane ID-ROOM2, plan P4-D457), or
#   five figures or more beside words, whatever follows them
#   (`Tarn,Ul,,1000013`, `MR #1000013`, `1000013^TARN^UL^^^`;
#   `_a_whole_number_beside_words`, lane CZ-A2's repair 1) --
#   and at most one present cell in a
#   hundred that is none of these (`_STRAY_SHARE`; lane HX4's addendum: one
#   ordinary token must not defeat a hold, so `99708.5` or `RPT300008A`
#   among references is set aside, never the column's reach);
# * the whole numbers fill the floor's cells (`_KEY_CELLS_AT_LEAST`), over
#   two different values or more, stand on FEWER than
#   `PERSON_ROWS_PER_VALUE` rows a value on average, and at least half of
#   the different values are WRITTEN with five figures or more, leading
#   noughts counted (`RPT000001` is six; the line of route four, of the
#   person rule's data-only route and of CODES-3's plain keys, P4-D428
#   (d)) -- one number written two ways is still one number for every
#   count (lane POP's ruling: `00123` and `123`);
# * and they are (a) every one different, or all but one value in a
#   hundred (`_NEARLY_ALL_DIFFERENT`), or (b) a run in sequence under one
#   opening (each the last one plus one, judged by the smallest, the
#   largest and the count, in time linear in the cells), through a set-
#   aside `0` or nines alone only where it stands inside the run, or (c)
#   more than half of them letters and five figures or more.
#
# NOT REACHED, on purpose (the owner's principle: true measurements are not
# asked): more than one present cell in a hundred carrying a decimal
# (`72.5`), a unit glued or spaced after its figures (`120 mg`, `12345mg`),
# a currency sign (`$1200`) or anything else no arm reads; a column whose
# values repeat (two rows a value on average or more, or more than one
# value in a hundred on two rows or more, outside a run or a prefixed
# key) -- the person rule's; numbers under five figures for the most part
# (scores, ages, years, row numbers of a short table: a column of one
# opening holding 20,000 different whole numbers, the owner's table floor,
# is five figures wide for the most part, so this line leaves out only
# what the command refuses); and a column a declared decimal comma reads
# as decimals (`9,701` under `--decimal-comma`). A measurement of whole
# numbers drawn from a wide range can be all different (charges in cents,
# Unix seconds) and is asked, one question whose `keep` restores it byte
# for byte: the price plan P4-D436 measures.
_EACH_ON_ONE_ROW_ROLES = (
    taxonomy.ROLE_COUNT,
    taxonomy.ROLE_CONTINUOUS,
    taxonomy.ROLE_UNREPRESENTABLE,
    taxonomy.ROLE_AFFIXED,
    taxonomy.ROLE_COMPOUND,
)
_OPENING_LETTERS_AT_MOST = 12
_OPENING_FIGURES_AT_MOST = 4
_OPENING_MARKS = "-_#"
_CLOSING_MARKS = "-_."
# A RECORD NUMBER'S LABEL WRITTEN WITH A SIGN, A MARK OR A CHECK LETTER
# (lane CZ-A2, plan P4-D469; batch 4q's fix round 2, section C): `#MR` and
# a number from 1,000,000 up, one a row, 1,000 people of 20 rows, was read
# as an affixed number no arm read, and its twin wrote 19,999 of 20,000
# real cells, while `MR1000013` and `MR-1000013` were held. So the opening
# may begin with one of `_LABEL_SIGNS` and a space or none before its
# letters (`#MR1000013`, `* MR1000013`, `@mr1000013`), the letters may be
# joined to the figures by one of `_LABEL_JOINS`, a space after it or none
# (`MR.1000013`, `MR: 1000013`, `MR/1000013`, `MR 1000013`), a number sign
# alone may stand before the figures (`#1000013`), and after an opening
# holding a letter one letter may close the figures with no mark, a check
# letter (`MR1000013A`). A currency sign or a percent sign is none of
# these, and a unit glued after figures with no letters before them
# (`12345mg`) stays unread.
#
# ...AND THE CLASS CLOSED, NOT ITS SPELLINGS (lane CZ-A2's repair 1, its
# skeptic's items 1 and 2): `MR #1000013`, `MR - 1000013` and
# `(MR1000013)`, one a row, still wrote 19,999 of 20,000 real cells, and
# one a person 20,000 with 1,000 values shown, as on the public head. So
# spaces may stand on both sides of the joining mark, or several alone
# (`MR #1000013`, `MR - 1000013`, `MR  1000013`), a tab as a space; an
# equals sign or a comma joins too (`MR=1000013`); one enclosing pair of
# `_ENCLOSING` may hold the whole cell (`(MR1000013)`, `[#MR1000013]`), its
# halves read into the opening and the closing; and the numero sign
# (U+2116) stands alone before figures as the number sign does. The
# figures alone in a pair (`(12345)`, a negative amount as an account
# writes it) are not read: the pair holds a label or nothing is read.
_LABEL_SIGNS = "#*!@~^&=\u2116"
_LABEL_JOINS = "-_#.:/=,"
_LABEL_SPACES = " \t"
_NUMBER_SIGN_ALONE = "#\u2116"
_ENCLOSING = {"(": ")", "[": "]", "{": "}"}
_SIGNS = "+-"
# The openings that are no prefix: none, and a minus sign alone.
_NO_PREFIX = ("", "-")
_CLOSING_LETTERS_AT_MOST = 2
# A run in sequence is read only where every number is at most this many
# figures, so the arithmetic stays far inside any integer conversion limit.
_SEQUENCE_FIGURES_AT_MOST = 18
_PREFIXED_FIGURES_AT_LEAST = 5
# At most one present cell in this many is read by no arm and set aside.
_STRAY_SHARE = 100
# At most one different value in this many stands on two rows or more for
# the column to count as all different.
_NEARLY_ALL_DIFFERENT = 100
# What each arm saw, for the words of the question (no count, no value).
_ARM_DIFFERENT = "different"
_ARM_NEARLY = "nearly"
_ARM_SEQUENCE = "sequence"
_ARM_PREFIXED = "prefixed"


def _ascii_letter(character: str) -> bool:
    """Whether one character is an ASCII letter."""
    return ("a" <= character <= "z") or ("A" <= character <= "Z")


def _a_whole_number_after_letters(value: str) -> "tuple[str, str, str] | None":
    """The opening, figures and closing of a cell written as a whole number with letters (P4-D436).

    One of: one to twelve ASCII letters, an optional `-`, `_` or `#`, then
    figures (`RPT300001`, `SPECIMEN300001`, `ACC-123456`); letters, one to
    four figures and one of those marks, then figures (`S24-10001`,
    `AB12_300001`); either of those, or figures alone, followed by `-`,
    `_` or `.` and one or two letters (`300001-A`, `300001.A`). And (lane
    CZ-A2, plan P4-D469) the letters after one of `_LABEL_SIGNS` and a
    space or none (`#MR1000013`, `* MR1000013`), joined to the figures by
    one of `_LABEL_JOINS` and a space or none, or by a space alone
    (`MR.1000013`, `MR: 1000013`, `MR 1000013`); the figures after a number
    sign alone (`#1000013`); and after an opening holding a letter, one
    letter closing the figures with no mark (`MR1000013A`). And (lane
    CZ-A2's repair 1) spaces or tabs on both sides of the joining mark, or
    several alone (`MR #1000013`, `MR - 1000013`), an equals sign or a
    comma joining (`MR=1000013`), any spaces after the sign, the numero
    sign (U+2116) alone before figures, and one enclosing pair of
    brackets around all of it (`(MR1000013)`: the opening `(MR`, the
    closing `)`). Nothing else: a unit glued to the figures (`12345mg`)
    has no mark and is not one, nor is a currency sign before them, nor
    figures alone in brackets (`(12345)`). The opening
    and closing are returned in upper case, so `rpt1` and `RPT1` share one;
    None where the cell is not of this form, or carries no letter at all.
    A fixed function of the text. Raises TypeError for a non-string. No I/O.
    """
    if not isinstance(value, str):
        raise TypeError("a cell to ask about must be text")
    # ...read with the product's spaces and dashes (lane CZ-A2's repair 2,
    # LANE CZ-A2 RULINGS 7 (2): `MR-1000013` written with a minus sign,
    # U+2212, was read by no reader and published), each reading of the
    # cell in turn, the first that reads taken (`taxonomy.plain_readings`:
    # the soft hyphen read as a dash and set aside; batch 4s's merge).
    for plain in taxonomy.plain_readings(value):
        found = _a_plain_number_after_letters(plain)
        if found is not None:
            return found
    return None


def _a_plain_number_after_letters(value: str) -> "tuple[str, str, str] | None":
    """`_a_whole_number_after_letters` on one reading of a cell read plain (`taxonomy.plain_readings`; batch 4s's merge)."""
    if not isinstance(value, str):
        raise TypeError("a cell to ask about must be text")
    if len(value) > 2 and value[0] in _ENCLOSING and value[-1] == _ENCLOSING[value[0]]:
        # ...one enclosing pair set aside, its halves read into the opening
        # and the closing (lane CZ-A2's repair 1: `(MR1000013)`), and read
        # ONCE (its repair 2, Codex's item 4: a pair inside it is read as
        # no label, so a cell of a thousand nested pairs costs one reading,
        # not one call a pair).
        inner = _a_labelled_number(value[1:-1])
        if inner is None or not inner[0]:
            return None
        return value[0] + inner[0], inner[1], inner[2] + value[-1]
    return _a_labelled_number(value)


def _a_labelled_number(value: str) -> "tuple[str, str, str] | None":
    """`_a_whole_number_after_letters` on a text read plain, with no enclosing pair read (lane CZ-A2's repair 2)."""
    if not isinstance(value, str):
        raise TypeError("a cell to ask about must be text")
    sign = ""
    if value[:1] in _LABEL_SIGNS:
        after = 1
        while after < len(value) and value[after] in _LABEL_SPACES:
            after = after + 1
        sign = value[:after]
        rest = value[after:]
        if sign[:1] in _NUMBER_SIGN_ALONE:
            # ...a number sign alone before the figures (`#1000013`); and
            # (lane CZ-A2's repair 2, LANE CZ-A2 RULINGS 5 (3) and 7 (2)) a
            # dash between them, any of the product's read plain, is a mark,
            # as `MR -1000013`'s is, never a minus sign (`#-1000013`: read
            # as a negative number it was published, 1,000 values and 20,000
            # real twin cells one a person, 19,999 real twin cells one a
            # row, at 20,000 rows), and the spaces and dashes after the
            # figures are set aside (`#1000013 `, read by no reader).
            marked = 0
            if rest[:1] == "-":
                marked = 1
                while marked < len(rest) and rest[marked] in _LABEL_SPACES:
                    marked = marked + 1
            last = len(rest)
            while last > marked and (rest[last - 1] in _LABEL_SPACES or rest[last - 1] == "-"):
                last = last - 1
            if _is_plain_whole_number(rest[marked:last]):
                return value[: len(sign) + marked], rest[marked:last], ""
            if marked:
                return None
        if not rest or not _ascii_letter(rest[0]):
            return None
        # ...the rest opens with a letter, which is no sign: one call more
        # at most, whatever the cell.
        found = _a_labelled_number(rest)
        if found is None or not found[0]:
            return None
        opening, figures, closing = found
        return value[: len(sign) + len(opening)].upper(), figures, closing
    end = len(value)
    # ...the spaces and dashes after the figures set aside (lane CZ-A2's
    # repair 2, LANE CZ-A2 RULINGS 5 (3): `MR.1000013 ` was read by no
    # reader).
    while end > 0 and (value[end - 1] in _LABEL_SPACES or value[end - 1] == "-"):
        end = end - 1
    closing = ""
    # The closing: a mark and one or two letters after the figures.
    back = end
    while back > 0 and end - back < _CLOSING_LETTERS_AT_MOST and _ascii_letter(value[back - 1]):
        back = back - 1
    if (
        back < end
        and back >= 2
        and value[back - 1] in _CLOSING_MARKS
        and "0" <= value[back - 2] <= "9"
    ):
        closing = value[back - 1:].upper()
        end = back - 1
    place = 0
    while place < end and place < _OPENING_LETTERS_AT_MOST and _ascii_letter(value[place]):
        place = place + 1
    if place < end and _ascii_letter(value[place]):
        return None
    if place > 0:
        # ...letters, one to four figures and a mark, then the figures.
        figured = place
        while figured < end and figured - place < _OPENING_FIGURES_AT_MOST and (
            "0" <= value[figured] <= "9"
        ):
            figured = figured + 1
        if figured > place and figured < end and value[figured] in _OPENING_MARKS:
            place = figured + 1
        else:
            # ...a mark joining the label to its figures, spaces beside it
            # or none, or spaces alone (lane CZ-A2: `MR.1000013`,
            # `MR: 1000013`, `MR 1000013`; its repair 1: `MR #1000013`,
            # `MR - 1000013`, `MR  1000013`).
            joined = place
            while joined < end and value[joined] in _LABEL_SPACES:
                joined = joined + 1
            if joined < end and value[joined] in _LABEL_JOINS:
                joined = joined + 1
                while joined < end and value[joined] in _LABEL_SPACES:
                    joined = joined + 1
            place = joined
        if (
            not closing
            and end - place >= 2
            and _ascii_letter(value[end - 1])
            and "0" <= value[end - 2] <= "9"
        ):
            # ...and one check letter closing the figures (`MR1000013A`).
            closing = value[end - 1].upper()
            end = end - 1
    if place == 0 and not closing:
        return None
    figures = value[place:end]
    if not _is_plain_whole_number(figures):
        return None
    return value[:place].upper(), figures, closing


def _a_whole_number_between_affixes(value: str, comma: bool = False) -> "tuple[str, str, str] | None":
    """The opening, figures and closing of an affixed number whose suffix holds a figure (lane ID-ROOM2, plan P4-D457).

    BATCH 4n OWES 10 (C1): sequential keys with a constant prefix AND
    suffix, each once (`P200000Q4444` upward), were read as affixed numbers
    and asked nothing, their percentiles were published and the twin wrote
    the real keys (19,998 of 20,000 cells at 20,000 rows), while the same
    keys bare or with the prefix alone were asked. The affixed reading's
    own split (`taxonomy.affixed_split`: the longest number in the cell,
    the text either side of it) is read here as the opening, the figures
    and the closing, where the figures are a plain whole number and the
    closing holds a figure: a unit or a currency written beside a number
    (`12345mg`, `12345 EUR`) holds none, and stays unread as before.
    The opening and closing are returned in upper case, as
    `_a_whole_number_after_letters` returns them; None where the cell is
    not of this form. A fixed function of the two. Raises TypeError for a
    non-string. No I/O.
    """
    if not isinstance(value, str):
        raise TypeError("a cell to ask about must be text")
    for split in _affixed_whole_numbers(value, comma):
        found = _read_between_affixes(*split)
        if found is not None:
            return found
    return None


# A RECORD NUMBER BESIDE WORDS IN AN AFFIXED CELL, WHATEVER FOLLOWS IT (lane
# CZ-A2's repair 1, its skeptic's items 1 and 2: the class closed at its
# cause, not by its spellings). The affixed reading publishes each cell's
# prefix and the statistics of its numbers, and lane HX5's arm read an
# affix only through a label of letters (`_a_whole_number_after_letters`)
# or a suffix holding a figure (`_a_whole_number_between_affixes`). So a
# family name, a given name and a record number joined by marks no reader
# names -- an empty part (`Tarn,Ul,,1000013`), a trailing flag
# (`Tarn,Ul,1000013,F`), an underscore, small letters, five figures --
# and a label after marks (`MR #1000013`, `(MR1000013)`), one a row at
# 1,000 people of 20 rows, each published 3,000 values or 126 and wrote
# 18,000 or 19,999 real twin cells, as on the public head. The affixed
# split (`taxonomy.affixed_split`: the longest number in the cell, the text
# either side of it) is now read as the opening, the figures and the
# closing where the figures are a plain whole number written five wide or
# more and the text BEFORE them holds a letter, whatever follows; or where
# nothing but a sign stands before them and the text after them opens with
# a mark that parts fields (`_FIELD_MARKS`) and holds a name of two parts or
# more (the number first, `1000013^TARN^UL^^^`) or a flag of one or two
# letters (`1000013,F`): a single word after the number (`185380;pending`,
# a status beside a record number in a list, which lane HX4's list
# question reads) is neither. A unit or a currency written after a number
# (`12345mg`, `12345 EUR`) opens with no such mark, and stays unread as
# before.
_FIELD_MARKS = ",;|^\t_"


def _affixed_whole_numbers(value: str, comma: bool) -> "list[tuple[str, str, str]]":
    """The affixed reading's split of each reading of a cell whose number is a plain whole number: the prefix, the figures, the suffix.

    `taxonomy.affixed_split`'s prefix and suffix as written and its core
    trimmed, a plain whole number or one after a sign; none for a reading
    with no such split, whose core is neither, or whose search would read
    too much of it. The cell is read with the product's spaces and dashes
    (`taxonomy.with_plain_marks`; lane CZ-A2's repair 2), so a minus sign
    (U+2212) before the figures is the `-` the readers take as a label's
    mark; and (batch 4s's merge) each reading of the cell
    (`taxonomy.plain_readings`: the soft hyphen read as a dash and set
    aside) gives its own split, in that order, each reader taking the first
    split it reads. A fixed function of the two. Raises nothing for text.
    No I/O.
    """
    found: "list[tuple[str, str, str]]" = []
    for plain in taxonomy.plain_readings(value):
        try:
            split = taxonomy.affixed_split(plain, comma)
        except errors.ProfileError:
            continue
        if split is None:
            continue
        prefix, core, suffix = split
        figures = parsing.trimmed(core)
        if not _is_plain_whole_number(figures) and not (
            figures[:1] in _SIGNS and figures[:1] != "" and _is_plain_whole_number(figures[1:])
        ):
            continue
        found += [(prefix, figures, suffix)]
    return found


def _read_between_affixes(prefix: str, figures: str, suffix: str) -> "tuple[str, str, str] | None":
    """`_a_whole_number_between_affixes` on a split already read: where the suffix holds a figure."""
    if not _is_plain_whole_number(figures):
        # ...a signed core is no number between affixes (lane ID-ROOM2's
        # reading, as it stood).
        return None
    for character in suffix:
        if "0" <= character <= "9":
            return parsing.trimmed(prefix).upper(), figures, parsing.trimmed(suffix).upper()
    return None


def _holds_a_letter(text: str) -> bool:
    """Whether text holds a letter of any script (`_a_letter_of_any_script`).

    Raises TypeError for a value that is not text (the offline audit
    reads the methods called on it as text's). No I/O.
    """
    if not isinstance(text, str):
        raise TypeError("a cell to ask about must be text")
    for character in text:
        if _a_letter_of_any_script(character):
            return True
    return False


# A LETTER OF ANY SCRIPT, READ WITHOUT A TABLE OF LETTERS (lane CZ-A2's
# repair 2: the offline audit admits no `str.isalpha`, which repair 1's
# reader called): a character with a capital and a small form (Latin,
# Greek, Cyrillic, Armenian ...), or one of the letters of the scripts
# that write no capital, read by their ranges, so a label written in them
# beside a record number is read as repair 1 read it (two Han characters,
# an Arabic, a Hebrew or a Devanagari word before seven figures, one a row
# and one a person: held there, and by no reader with the case alone). A
# currency sign, a degree sign or a unit's sign is no letter (the euro
# sign before five figures stays unread, as lane HX5's line has it).
#
# ...AND EVERY LETTER OF NO CASE, THE CLASS CLOSED (lane CZ-A2's follow-up,
# LANE CZ-A2 RULINGS 9 (2)): repair 2's twelve ranges (Hebrew, Arabic, the
# Indic scripts, Thai, Hangul, the kana and the Han ideographs) left out a
# label in Ethiopic before seven figures, one a person at 1,000 people of
# 20 rows: 1,000 values shown and 20,000 real twin cells at 20,000 rows;
# one a row 126 runs shown and 19,999 real twin cells; Khmer, Lao, Tibetan,
# Myanmar, Mongolian and the Canadian syllabics alike at the unit level,
# and 87,240 of the 127,667 letters of no case of Unicode 14.0 in all. The
# ranges are now one sorted list, the ranges apart from one another: the
# seven blocks of that ruling (U+1200 to U+137F, U+1780 to U+17FF, U+0E80
# to U+0EFF, U+0F00 to U+0FFF, U+1000 to U+109F, U+1800 to U+18AF, U+1400
# to U+167F) and repair 2's twelve, merged with every run of letters, marks
# and unassigned code points that holds a letter of no case (the categories
# Lo and Lm of Unicode 15.1, and the letters of no case Unicode 16.0 and
# 17.0 add, read from pyarrow's character classes). A run holds no figure,
# sign, punctuation mark, space, control or format character; the whole
# blocks hold their scripts' figures and signs (the riel sign, U+17DB,
# among them). A test reads every letter of no case of the running
# Python's Unicode from `unicodedata` and holds each inside a range, and
# the list sorted and apart, which the reading below relies on to stop at
# the first range above a character.
_UNCASED_LETTERS = (
    ("\u00aa", "\u00aa"), ("\u00ba", "\u00ba"), ("\u00f8", "\u02c1"), ("\u02c6", "\u02d1"),
    ("\u02e0", "\u02e4"), ("\u02ec", "\u02ec"), ("\u02ee", "\u02ee"), ("\u0300", "\u0374"),
    ("\u0376", "\u037d"), ("\u0483", "\u0559"), ("\u05c7", "\u05f2"), ("\u0620", "\u065f"),
    ("\u066e", "\u06d3"), ("\u06d5", "\u06dc"), ("\u06df", "\u06e8"), ("\u06ea", "\u06ef"),
    ("\u06fa", "\u06fc"), ("\u06ff", "\u06ff"), ("\u0710", "\u07bf"), ("\u07ca", "\u07f5"),
    ("\u07fa", "\u07fd"), ("\u0800", "\u082f"), ("\u083f", "\u085d"), ("\u085f", "\u0887"),
    ("\u0889", "\u088f"), ("\u0898", "\u08e1"), ("\u08e3", "\u0963"), ("\u0971", "\u0e3e"),
    ("\u0e40", "\u0e4e"), ("\u0e5c", "\u109f"), ("\u10fc", "\u138f"), ("\u1400", "\u167f"),
    ("\u1681", "\u169a"), ("\u169d", "\u16ea"), ("\u16f1", "\u1734"), ("\u1737", "\u193f"),
    ("\u1950", "\u19cf"), ("\u1a00", "\u1a1d"), ("\u1a20", "\u1a7f"), ("\u1aa7", "\u1aa7"),
    ("\u1aec", "\u1b4d"), ("\u1b80", "\u1baf"), ("\u1bba", "\u1bfb"), ("\u1c00", "\u1c3a"),
    ("\u1c4a", "\u1c4f"), ("\u1c5a", "\u1c7d"), ("\u1cd4", "\u1fbc"), ("\u2071", "\u2073"),
    ("\u207f", "\u207f"), ("\u208f", "\u209f"), ("\u212f", "\u2139"), ("\u2c00", "\u2ce4"),
    ("\u2d00", "\u2d6f"), ("\u2d71", "\u2dff"), ("\u2e2f", "\u2e2f"), ("\u3005", "\u3006"),
    ("\u3031", "\u3035"), ("\u303b", "\u303c"), ("\u3040", "\u318f"), ("\u31a0", "\u31bf"),
    ("\u31f0", "\u31ff"), ("\u3400", "\u4dbf"), ("\u4e00", "\ua48f"), ("\ua4c7", "\ua4fd"),
    ("\ua500", "\ua60c"), ("\ua610", "\ua61f"), ("\ua62a", "\ua672"), ("\ua67f", "\ua6e5"),
    ("\ua717", "\ua71f"), ("\ua722", "\ua788"), ("\ua78b", "\ua827"), ("\ua83a", "\ua873"),
    ("\ua878", "\ua8cd"), ("\ua8da", "\ua8f7"), ("\ua8fb", "\ua8fb"), ("\ua8fd", "\ua8ff"),
    ("\ua90a", "\ua92d"), ("\ua930", "\ua95e"), ("\ua960", "\ua9c0"), ("\ua9ce", "\ua9cf"),
    ("\ua9e0", "\ua9ef"), ("\ua9fa", "\uaa4f"), ("\uaa60", "\uaa76"), ("\uaa7a", "\uaadd"),
    ("\uaae0", "\uaaef"), ("\uaaf2", "\uab5a"), ("\uab5c", "\uab69"), ("\uab6c", "\uabea"),
    ("\uabfa", "\ud7ff"), ("\uf900", "\ufb28"), ("\ufb2a", "\ufbb1"), ("\ufbd3", "\ufd3d"),
    ("\ufd50", "\ufd8f"), ("\ufd92", "\ufdc7"), ("\ufdd0", "\ufdfb"), ("\ufe6c", "\ufefe"),
    ("\uff66", "\uffdf"), ("\ufffe", "\U000100ff"), ("\U000101fd", "\U000102e0"), ("\U000102fc", "\U0001031f"),
    ("\U00010324", "\U00010340"), ("\U00010342", "\U00010349"), ("\U0001034b", "\U0001039e"), ("\U000103a0", "\U000103cf"),
    ("\U000103d6", "\U0001049f"), ("\U000104aa", "\U0001056e"), ("\U00010570", "\U00010856"), ("\U00010860", "\U00010876"),
    ("\U00010880", "\U000108a6"), ("\U000108b0", "\U000108fa"), ("\U00010900", "\U00010915"), ("\U00010920", "\U0001093e"),
    ("\U00010940", "\U000109bb"), ("\U000109be", "\U000109bf"), ("\U00010a00", "\U00010a3f"), ("\U00010a59", "\U00010a7c"),
    ("\U00010a80", "\U00010a9c"), ("\U00010aa0", "\U00010ac7"), ("\U00010ac9", "\U00010aea"), ("\U00010af7", "\U00010b38"),
    ("\U00010b40", "\U00010b57"), ("\U00010b60", "\U00010b77"), ("\U00010b80", "\U00010b98"), ("\U00010bb0", "\U00010cf9"),
    ("\U00010d00", "\U00010d2f"), ("\U00010d4a", "\U00010d68"), ("\U00010d6f", "\U00010d8d"), ("\U00010e7f", "\U00010eac"),
    ("\U00010eae", "\U00010ecf"), ("\U00010efd", "\U00010f1c"), ("\U00010f27", "\U00010f50"), ("\U00010f5a", "\U00010f85"),
    ("\U00010f8a", "\U00010fc4"), ("\U00010fcc", "\U00011046"), ("\U00011070", "\U000110ba"), ("\U000110ce", "\U000110ef"),
    ("\U000110fa", "\U00011135"), ("\U00011144", "\U00011173"), ("\U00011176", "\U000111c4"), ("\U000111da", "\U000111da"),
    ("\U000111dc", "\U000111dc"), ("\U000111f5", "\U00011237"), ("\U0001123e", "\U000112a8"), ("\U000112aa", "\U000112ef"),
    ("\U000112fa", "\U000113b7"), ("\U000113d1", "\U000113d1"), ("\U000113d3", "\U000113d3"), ("\U000113e3", "\U0001144a"),
    ("\U0001145e", "\U000114c5"), ("\U000114c7", "\U000114cf"), ("\U000114da", "\U000115c0"), ("\U000115d8", "\U00011640"),
    ("\U00011644", "\U0001164f"), ("\U0001166d", "\U000116b8"), ("\U000116e4", "\U0001172f"), ("\U00011740", "\U0001183a"),
    ("\U000118f3", "\U00011943"), ("\U0001195a", "\U000119e1"), ("\U000119e3", "\U00011a3e"), ("\U00011a47", "\U00011a99"),
    ("\U00011a9d", "\U00011a9d"), ("\U00011aa3", "\U00011aff"), ("\U00011b68", "\U00011be0"), ("\U00011bfa", "\U00011c40"),
    ("\U00011c72", "\U00011d4f"), ("\U00011d5a", "\U00011d9f"), ("\U00011daa", "\U00011ddf"), ("\U00011dea", "\U00011ef6"),
    ("\U00011ef9", "\U00011f42"), ("\U00011f5b", "\U00011fbf"), ("\U00012000", "\U000123ff"), ("\U00012475", "\U00012ff0"),
    ("\U00012ff3", "\U0001342f"), ("\U00013440", "\U0001611d"), ("\U0001613a", "\U00016a5f"), ("\U00016a70", "\U00016abf"),
    ("\U00016aca", "\U00016af4"), ("\U00016af6", "\U00016b36"), ("\U00016b40", "\U00016b43"), ("\U00016b62", "\U00016d6c"),
    ("\U00016e9b", "\U00016fe1"), ("\U00016fe3", "\U00016ff3"), ("\U00016ff7", "\U0001bc9b"), ("\U0001da8c", "\U0001e13f"),
    ("\U0001e14a", "\U0001e14e"), ("\U0001e150", "\U0001e2ef"), ("\U0001e300", "\U0001e4ef"), ("\U0001e4fa", "\U0001e5ed"),
    ("\U0001e5f0", "\U0001e5f0"), ("\U0001e600", "\U0001e6e2"), ("\U0001e6e4", "\U0001e6e5"), ("\U0001e6e7", "\U0001e6ed"),
    ("\U0001e6f0", "\U0001e6f4"), ("\U0001e6f6", "\U0001e8c6"), ("\U0001e8d0", "\U0001e94f"), ("\U0001ed3e", "\U0001eeef"),
    ("\U0001fbfb", "\U000e0000"),
)


def _a_letter_of_any_script(character: str) -> bool:
    """Whether one character is a letter: a capital and a small form, or a letter of a script with no capital (see the note above)."""
    if not isinstance(character, str):
        raise TypeError("a cell to ask about must be text")
    if character.lower() != character.upper():
        return True
    for lowest, highest in _UNCASED_LETTERS:
        if character < lowest:
            # ...the ranges are sorted and apart: none further holds it.
            return False
        if character <= highest:
            return True
    return False


def _edges_set_aside(text: str) -> str:
    """A text read plain with the spaces and dashes at either end set aside (lane CZ-A2's repair 2)."""
    if not isinstance(text, str):
        raise TypeError("a cell to ask about must be text")
    return text.strip("- ")


def _a_name_or_a_flag_after(suffix: str) -> bool:
    """Whether the text after a number opens with a mark that parts fields and holds a name of two parts or more, or a flag (lane CZ-A2's repair 1).

    The parts are the text between such marks, spaces trimmed, empty
    ones set aside: two or more holding a letter (`^TARN^UL^^^`,
    `,tarn,ul`), or one part of one or two ASCII letters (`,F`); one
    word (`;pending`) is neither. The text is read plain (lane CZ-A2's
    repair 2, `taxonomy.with_plain_marks`): every space and dash at its
    head and at either end of a part is set aside, so a zero-width space,
    an en dash or a minus sign between the number and its mark
    (`1000013-,TARN,UL`) is no word. A fixed function of the text. Raises
    TypeError for a value that is not text. No I/O.
    """
    if not isinstance(suffix, str):
        raise TypeError("a cell to ask about must be text")
    text = taxonomy.with_plain_marks(suffix).lstrip("- ")
    if not text or text[0] not in _FIELD_MARKS:
        return False
    parts: "list[str]" = []
    piece = ""
    for character in text:
        if character in _FIELD_MARKS:
            parts += [_edges_set_aside(piece)]
            piece = ""
        else:
            piece = piece + character
    parts += [_edges_set_aside(piece)]
    parts = [part for part in parts if part]
    lettered = [part for part in parts if _holds_a_letter(part)]
    if len(lettered) >= 2:
        return True
    return (
        len(parts) == 1
        and len(parts[0]) <= _CLOSING_LETTERS_AT_MOST
        and all(_ascii_letter(character) for character in parts[0])
    )


def _a_run_of_five_figures(text: str) -> bool:
    """Whether text holds a run of five figures or more (`_PREFIXED_FIGURES_AT_LEAST`)."""
    run = 0
    for character in text:
        run = run + 1 if "0" <= character <= "9" else 0
        if run >= _PREFIXED_FIGURES_AT_LEAST:
            return True
    return False


# THE FORMS' RULE DEFERS A CELL ONLY WHERE IT HOLDS THE COLUMN (lane
# CZ-A2's repair 2, Codex's item 1, LANE CZ-A2 RULINGS 6 (1) and 7 (4)):
# lane HX5's arm and route two's register left every cell the forms' rule
# reads (`taxonomy.a_form_of_the_forms_rule`) to that rule, so a column of
# two identifier families -- `#MR` and seven figures for half the people,
# a blood-unit number for the other half, one a person at 1,000 people of
# 20 rows -- was read by neither: the blood-unit numbers stood below the
# rule's two-in-three line, so the rule did not hold the column either,
# and its 1,000 record numbers were published as levels and written in
# 20,000 real twin cells. A cell is now left to the forms' rule only where
# that rule holds the column (`taxonomy.identifier_form_hold`, read once a
# column); elsewhere it is read as any other cell, and in route two's
# register a cell the rule reads is a code: it names one thing.
def _forms_hold_the_column(present: "list[str]", held: "dict[str, bool]") -> bool:
    """Whether the forms' rule holds the column of these present cells, read once into ``held``."""
    if "" not in held:
        held[""] = taxonomy.identifier_form_hold("", present, frozenset()) != ""
    return held[""]


def _left_to_its_own_hold(value: str, present: "list[str]", held: "dict[str, bool]") -> bool:
    """Whether a cell is left to a hold of its own: a device identifier's (whatever its share), or the forms' rule's where it holds the column.

    A unique device identifier (`taxonomy.a_device_identifier`) keeps lane
    SH2's device hold and its Safe Harbor question, which take the column
    from one such cell (lane CZ-A2's repair 2: HIBCC identifiers read
    beside words were put the person question in its place).
    """
    if taxonomy.a_device_identifier(value):
        return True
    return taxonomy.a_form_of_the_forms_rule(value) and _forms_hold_the_column(present, held)


def _a_register_code_beside_words(value: str, present: "list[str]", held: "dict[str, bool]") -> bool:
    """Whether a cell no code's letters and figures alone write is a code of route two's register beside words.

    A cell the forms' rule reads, where that rule does not hold the column
    (see the note above); or a record number of five figures or more beside
    words (`_a_whole_number_beside_words`), read only where the cell, read
    plain, holds such a run and a letter (the reading asks a split of the
    cell, and a column nothing reads is split once a different text:
    K-S3-55). A device identifier is none: its own hold takes the column
    (`_left_to_its_own_hold`). Raises TypeError for a value that is not
    text. No I/O.
    """
    if taxonomy.a_device_identifier(value):
        return False
    if taxonomy.a_form_of_the_forms_rule(value):
        return not _forms_hold_the_column(present, held)
    for plain in taxonomy.plain_readings(value):
        # ...each reading of the cell (the soft hyphen as a dash and set
        # aside; batch 4s's merge).
        if _a_run_of_five_figures(plain) and _holds_a_letter(plain):
            return _a_whole_number_beside_words(value) is not None
    return False


def _read_beside_words(prefix: str, figures: str, suffix: str) -> "tuple[str, str, str] | None":
    """`_a_whole_number_beside_words` on a split already read (lane CZ-A2's repair 1)."""
    if figures[:1] in _SIGNS and figures[:1] != "":
        # ...a sign the split read into the number, after a label and a
        # space (`MR -1000013`), is the label's mark: read with the opening.
        prefix = prefix + figures[:1]
        figures = figures[1:]
    if len(figures) < _PREFIXED_FIGURES_AT_LEAST:
        return None
    if _a_run_of_five_figures(prefix) or _a_run_of_five_figures(suffix):
        # ...ONE record number beside words: a cell of several
        # (`R100000;R100001`, a list lane HX4's list question reads) is
        # none.
        return None
    if _holds_a_letter(prefix) or (
        parsing.trimmed(prefix) in _NO_PREFIX and _a_name_or_a_flag_after(suffix)
    ):
        return parsing.trimmed(prefix).upper(), figures, parsing.trimmed(suffix).upper()
    return None


def _a_whole_number_beside_words(value: str, comma: bool = False) -> "tuple[str, str, str] | None":
    """The opening, figures and closing of an affixed cell whose record number stands beside words (lane CZ-A2's repair 1).

    See the note above: the affixed reading's split, its figures a plain
    whole number written five wide or more, the text before them holding a
    letter whatever follows (`Tarn,Ul,,1000013`, `MR #1000013`,
    `Tarn,Ul,1000013,F`), or a sign or nothing before them and the text
    after them opening with one of `_FIELD_MARKS` and holding a name of two
    parts or more or a flag (`1000013^TARN^UL^^^`, `1000013,F`;
    `_a_name_or_a_flag_after`). The opening and closing are returned trimmed
    and in upper case, as `_a_whole_number_after_letters` returns them;
    None where the cell is not of this form: a unit or a currency after the
    figures (`12345mg`, `12345 EUR`), fewer than five figures (`Age 45`),
    a decimal (`Weight 72.5 kg`), or another run of five figures or more
    beside the number (`R100000;R100001`, a list). A fixed function of the
    two. Raises TypeError for a non-string. No I/O.
    """
    if not isinstance(value, str):
        raise TypeError("a cell to ask about must be text")
    for split in _affixed_whole_numbers(value, comma):
        found = _read_beside_words(*split)
        if found is not None:
            return found
    return None


def _key_reading(
    value: str,
    comma: bool,
    affixed: bool = False,
    present: "list[str] | None" = None,
    held: "dict[str, bool] | None" = None,
) -> "tuple[tuple[str, str, str], bool] | None":
    """One value's key as `_each_on_one_row_arm` counts it, and whether its figures are wide; None for a stray.

    The value's figures (`_key_figures`, a sign before them read as the
    arm reads it), or a whole number after letters, or a labelled record
    number written in two groups of figures, its label the opening and its
    groups one number, where the column is no column of periods (lane
    CZ-A2's follow-up 4: `_record_number_groups`, `_periods_in_two_groups`),
    or, in a column read as an affixed number (``affixed``), between the
    affixes that reading takes (`_read_between_affixes`; lane ID-ROOM2,
    plan P4-D457) or beside words whatever follows (`_read_beside_words`,
    where the cell is left to no hold of its own: lane CZ-A2's repairs 1
    and 2), on one split a cell, the figures with their leading noughts
    off; a value read none of these ways is a stray. Read for its figures
    only where no decimal comma is declared or the value holds no comma and
    no point. ``present`` is the column's present cells and ``held`` keeps
    the two facts of that column the lane CZ-A2 readings ask (whether the
    forms' rule holds the column, `_forms_hold_the_column`; whether its
    two-groups cells are periods), each read once a walk when a cell asks;
    with none given the column is read as empty. Guarantees: a fixed
    function of the value, the comma, whether the column is affixed and
    those two facts, which are fixed for a walk (batch 4s's merge of lane
    CZ-A2 into lane PRT-a's walk, plan P4-D468). Raises TypeError for a
    value that is not text. No I/O.
    """
    column: "list[str]" = present if present is not None else []
    facts: "dict[str, bool]" = held if held is not None else {}
    figures: "str | None" = None
    opening = ""
    closing = ""
    if not comma or ("," not in value and "." not in value):
        figures = _key_figures(value)
        if figures is None and value[:1] in _SIGNS:
            # A SIGN BEFORE THE FIGURES (the verify of repair 1, item
            # 1: `-300001` down read continuous and `+300001` up read
            # count, every real value copied): a `+` writes the same
            # number as none does, and a `-` opens a form of its own.
            figures = _key_figures(value[1:])
            if figures is not None and value[:1] == "-":
                opening = "-"
    if figures is None:
        lettered = _a_whole_number_after_letters(value)
        if lettered is None:
            # ...a labelled record number written in two groups of
            # figures, its label the opening and its groups one number
            # (lane CZ-A2's follow-up 4, `_record_number_groups`, the
            # register's reading, periods aside), read before the
            # affixed reading's split, which takes one group alone or
            # the space as a mark between thousands (`MR100 000` one a
            # row, read as `MR` and the number 100,000, wrote 19,999 real
            # twin cells at 20,000 rows on 7894ddbd).
            grouped = _record_number_groups(value)
            if grouped is not None and not _periods_in_two_groups(column, facts):
                lettered = grouped[0], grouped[1] + grouped[2], ""
        if lettered is None and affixed:
            # ...between the affixes the affixed reading takes, where its
            # suffix holds a figure (lane ID-ROOM2), or beside words
            # whatever follows (lane CZ-A2's repair 1), one split a cell's
            # reading (`taxonomy.plain_readings`; batch 4s's merge).
            for split in _affixed_whole_numbers(value, comma):
                lettered = _read_between_affixes(*split)
                if lettered is None and not _left_to_its_own_hold(value, column, facts):
                    # ...a cell the forms' rule reads (a name joined to a
                    # record number, a blood-unit number) keeps that
                    # rule's own question WHERE THAT RULE HOLDS THE
                    # COLUMN (lane CZ-A2's repair 2, Codex's item 1): a
                    # cell read so but a share below the rule's line is
                    # read here as any other.
                    lettered = _read_beside_words(*split)
                if lettered is not None:
                    break
        if lettered is None:
            return None
        opening, figures, closing = lettered
    # ONE NUMBER WRITTEN TWO WAYS IS ONE NUMBER (lane POP's ruling):
    # `00123` and `123` are the same value here -- and its WRITTEN
    # width is what the five-figure line reads (Codex's review, item
    # 2: `RPT000001` is six figures wide).
    key = (opening, _without_leading_noughts(figures), closing)
    return key, len(figures) >= _PREFIXED_FIGURES_AT_LEAST


def _without_leading_noughts(figures: str) -> str:
    """Figures with their leading noughts off, `0` where nothing else is left (P4-D436)."""
    if not isinstance(figures, str):
        raise TypeError("a cell to ask about must be text")
    return figures.lstrip("0") or "0"


def _minus_nines(value: str) -> bool:
    """Whether a cell is a minus sign and nines alone, of any width (`-9999`)."""
    if len(value) < 2 or value[0] != "-":
        return False
    for character in value[1:]:
        if character != "9":
            return False
    return True


def _the_row_sequence(name: str, present: "list[str]") -> bool:
    """Whether a column is the row index a writer put in front of the table (P4-D436).

    Named as the reader names a written index (`dialect.INDEX_NAMES`) and
    holding 0, 1, 2, ... or 1, 2, 3, ... in file order on every row.
    """
    if name not in dialect.INDEX_NAMES or not present:
        return False
    for start in dialect.SEQUENCE_STARTS:
        place = 0
        while place < len(present) and present[place] == f"{start + place}":
            place = place + 1
        if place == len(present):
            return True
    return False


def _each_on_one_row_arm(
    present: "list[str]",
    comma: bool = False,
    name: str = "",
    affixed: bool = False,
    holders: "list[str] | None" = None,
) -> "tuple[str, bool]":
    """Which arm of lane HX5's rule reaches the cells, and whether a cell was set aside unread (P4-D436).

    ("", False) where none does. See the note above. A fixed function of
    the cells, the column's declared decimal comma, its name and whether it
    is read as an affixed number (``affixed``: its cells are also read
    between the affixes that reading takes, `_a_whole_number_between_affixes`;
    lane ID-ROOM2, plan P4-D457), in time linear in the cells. Raises
    nothing. No I/O, and no cell reaches what it returns.

    COUNTED IN PEOPLE where ``holders`` is given (lane ID-ROOM4, plan
    P4-D489; `_each_on_one_person`): the merged key of the person on the
    row of each present cell, in the order of ``present``, from one person
    column. A value then stands on as many holders as the people it is
    written for, not on as many rows: fewer than two people a value on
    average, and every value on one person (or all but one in a hundred)
    for arm (a). Arm (b), a run in sequence under one opening, is read so
    without the five-figure line (RULING D4 of lane ID-ROOM4): a second
    key of four figures runs in sequence as record numbers do. Every
    other condition is the rows' arm's. The people are counted in a
    second pass that stops once the pairs of a value and a person reach
    two a value, so it holds at most that many.
    """
    if _the_row_sequence(name, present):
        return "", False
    # Whether the forms' rule holds the column, read once when a cell asks.
    held: "dict[str, bool]" = {}
    negatives: "dict[str, int]" = {}
    for value in present:
        if value[:1] == "-" and _is_plain_whole_number(value[1:]):
            negatives[value] = negatives[value] + 1 if value in negatives else 1
    numbers: "dict[tuple[str, str, str], int]" = {}
    wide: "dict[tuple[str, str, str], bool]" = {}
    # A lone `0` and nines alone are set aside as what a key writes for
    # nobody, and are also numbers a run in sequence passes through
    # (`99999` between `99998` and `100000`): kept apart for that test.
    nines: "dict[str, bool]" = {}
    cells = 0
    stray = 0
    # EACH SPELLING READ ONCE (lane PRT-a, plan P4-D468): a value's key
    # (`_key_reading`) is a fixed function of the value, the declared
    # comma and whether the column is read as an affixed number, and of
    # the two facts of the column lane CZ-A2's readings ask (``held``:
    # whether the forms' rule holds the column, whether its two-groups
    # cells are periods; batch 4s's merge), all fixed for the walk, so
    # the rows that write one spelling share it, held as lane S4d bounds
    # a memo of one answer per spelling
    # (`parsing.memo_takes`, with the note of texts met once,
    # `parsing.memo_notes`). This walk read every row again: 3 to 5 per
    # cent of the code-heavy and numeric describes at 200,000 rows (lane
    # PRT-0).
    keys_read: "dict[str, tuple[tuple[str, str, str], bool] | None]" = {}
    keys_noted: "dict[str, tuple[tuple[str, str, str], bool] | None]" = {}
    keys_older: "dict[str, tuple[tuple[str, str, str], bool] | None]" = {}
    answered = 0
    # Each present cell's key, kept for the second pass that counts the
    # people (lane ID-ROOM4, plan P4-D489): only where ``holders`` is given.
    cell_keys: "list[tuple[str, str, str] | None]" = []
    for place in range(len(present)):
        value = present[place]
        if _set_aside_beside_keys(value):
            if _is_plain_whole_number(value):
                nines[value] = True
            continue
        if value in negatives and (
            _minus_nines(value) or negatives[value] >= _KEY_CELLS_AT_LEAST
        ):
            continue
        if value in keys_read:
            answered = answered + 1
            read = keys_read[value]
        elif value in keys_noted or value in keys_older:
            # MET AGAIN PAST THE BOUND: taken now, with its first reading.
            read = keys_noted[value] if value in keys_noted else keys_older[value]
            keys_read[value] = read
            answered = answered + 1
        else:
            read = _key_reading(value, comma, affixed, present, held)
            if parsing.memo_takes(len(keys_read), answered):
                keys_read[value] = read
            elif parsing.memo_notes(len(keys_noted)):
                keys_noted[value] = read
            else:
                keys_older = keys_noted
                keys_noted = {}
        if read is None:
            stray = stray + 1
            # ...and once more than one present cell in a hundred is read
            # by no arm, none reaches the column (the stray line below),
            # so the rest are not read: the affixed reading costs a
            # split a cell (lane ID-ROOM2, plan P4-D457), and a column of
            # numbers beside a unit, every cell unread, stops here.
            if stray * _STRAY_SHARE > len(present):
                return "", False
            continue
        key, wide_figures = read
        cells = cells + 1
        if key in numbers:
            numbers[key] = numbers[key] + 1
        else:
            numbers[key] = 1
        if wide_figures:
            wide[key] = True
        if holders is not None:
            while len(cell_keys) < place:
                cell_keys += [None]
            cell_keys += [key]
    if stray * _STRAY_SHARE > len(present):
        return "", False
    if cells < _KEY_CELLS_AT_LEAST or len(numbers) < 2:
        return "", False
    if holders is not None:
        # ...COUNTED IN PEOPLE (plan P4-D489): each value's people stand in
        # for its rows, the walk stopping once the pairs reach two a value
        # (`pairs_held`, a count of its own: ``held`` above is the forms'
        # memo of lane CZ-A2's readings, batch 4t's merge of this lane).
        pairs: "dict[tuple[str, str, str], dict[str, bool]]" = {}
        limit = PERSON_ROWS_PER_VALUE * len(numbers)
        pairs_held = 0
        for place in range(min(len(cell_keys), len(holders))):
            counted = cell_keys[place]
            if counted is None:
                continue
            if counted not in pairs:
                pairs[counted] = {}
            if holders[place] not in pairs[counted]:
                pairs[counted][holders[place]] = True
                pairs_held = pairs_held + 1
                if pairs_held >= limit:
                    return "", False
        for key in numbers:
            numbers[key] = len(pairs[key]) if key in pairs else 0
    elif cells >= PERSON_ROWS_PER_VALUE * len(numbers):
        return "", False
    # ...the five-figure line, which a run in sequence passes where the
    # values are counted in people (RULING D4 of lane ID-ROOM4), read by
    # the arm's one test (`_a_run_in_sequence`, Codex's review of lane
    # ID-ROOM4, item 3).
    if len(wide) * 2 < len(numbers) and not (holders is not None and _a_run_in_sequence(numbers, nines)):
        return "", False
    unread = stray > 0
    repeated = 0
    prefixed = 0
    for key in numbers:
        opening, _figures, closing = key
        if numbers[key] > 1:
            repeated = repeated + 1
        # A sign alone is no prefix: a signed measurement that repeats is
        # not reached through arm (c).
        if (opening not in _NO_PREFIX or closing) and key in wide:
            prefixed = prefixed + 1
    if repeated == 0:
        return _ARM_DIFFERENT, unread
    if repeated * _NEARLY_ALL_DIFFERENT <= len(numbers):
        return _ARM_NEARLY, unread
    # A RUN: the smallest, the largest and the count of different values
    # say it in one pass (Codex's review of lane HX5, item 6), through a
    # set-aside `0` or nines alone standing INSIDE the run (its item 1):
    # the arm's one test.
    if _a_run_in_sequence(numbers, nines):
        return _ARM_SEQUENCE, unread
    if prefixed * 2 > len(numbers):
        return _ARM_PREFIXED, unread
    return "", False


def _a_run_in_sequence(
    numbers: "dict[tuple[str, str, str], int]", nines: "dict[str, bool]"
) -> bool:
    """Whether the keys read are one run in sequence under one opening, each the last one plus one (P4-D436, P4-D489).

    ARM (b) OF `_each_on_one_row_arm`, ITS ONE DEFINITION (Codex's review
    of lane ID-ROOM4, item 3; the orchestrator's LANE ID-ROOM4 RULINGS 6
    (1)): read by that arm, and before its five-figure line where the
    values are counted in people (RULING D4 of lane ID-ROOM4). One form
    of opening and closing, every number at most
    `_SEQUENCE_FIGURES_AT_MOST` figures, judged by the smallest, the
    largest and the count in one pass (Codex's review of lane HX5, item
    6); under no opening at all, a set-aside `0` or nines alone
    (``nines``, the plain whole numbers the walk set aside) standing
    INSIDE the run closes its gap, as record numbers written for nobody
    do (`99999` between `99998` and `100000`; a `0` or `999999` outside
    the run is no gap of it, Codex's review of lane HX5, item 1). A
    second copy of this test that left the nines out read `9999` bare
    among keys written `8,900` to `10,899` as a gap, and the twin wrote
    19,980 real keys beside a declared person. Raises nothing. No I/O.
    """
    forms: "dict[tuple[str, str], bool]" = {}
    smallest = -1
    largest = -1
    for opening, figures, closing in numbers:
        forms[(opening, closing)] = True
        if len(forms) > 1 or len(figures) > _SEQUENCE_FIGURES_AT_MOST:
            return False
        number = int(figures)
        smallest = number if smallest < 0 or number < smallest else smallest
        largest = number if number > largest else largest
    if not numbers:
        return False
    if largest - smallest + 1 == len(numbers):
        return True
    if ("", "") not in forms:
        return False
    closed = len(numbers)
    for value in nines:
        if len(value) > _SEQUENCE_FIGURES_AT_MOST:
            continue
        number = int(value)
        if smallest < number < largest and ("", _without_leading_noughts(value), "") not in numbers:
            closed = closed + 1
    return largest - smallest + 1 == closed


def _each_on_one_person(
    present: "list[str]",
    holders: "list[list[str]]",
    role: str,
    comma: bool = False,
    name: str = "",
) -> bool:
    """See `_each_on_one_person_arm`: whether it reaches the column under any person column."""
    return _each_on_one_person_arm(present, holders, role, comma, name)[0] != ""


def _each_on_one_person_arm(
    present: "list[str]",
    holders: "list[list[str]]",
    role: str,
    comma: bool = False,
    name: str = "",
) -> "tuple[str, bool]":
    """Lane HX5's trigger COUNTED IN PEOPLE, beside a person column of the table (lane ID-ROOM4, plan P4-D489).

    A key that repeats on a person's rows -- a second patient number, an
    encounter number -- stands on two rows a value or more, so the rows'
    arm never reaches it; beside a declared person (``holders`` the merged
    keys of the person on each present cell's row, one list a person
    column) it was read as a number and drawn inside its dense published
    range, and the twin wrote 19,990 of 20,000 real keys. Counted in the
    people each value stands on (`_each_on_one_row_arm`'s ``holders``), the
    same rule reaches it, and HX5's question and hold follow. Where the
    table names its people in more than one column, the arm is read under
    each, and reaching under one is enough (HIPAA first). Guarantees:
    accepts the present cells, their holders (one list a person column),
    the column's role, its declared decimal comma and its name; returns
    the arm and whether a cell was set aside unread, ("", False) where
    none reaches. A fixed function of them, linear in the cells. Raises
    nothing. No I/O, and no cell reaches what it returns.
    """
    if role not in _EACH_ON_ONE_ROW_ROLES:
        return "", False
    for keyed in holders:
        found = _each_on_one_row_arm(present, comma, name, role == taxonomy.ROLE_AFFIXED, keyed)
        if found[0]:
            return found
    return "", False


def _people_of(
    blocks: "list[object]",
    table_columns: "list[list[str]]",
    settings: taxonomy.Settings,
) -> "list[tuple[str, list[str]]]":
    """Each person column of the table with its cells as the people they name (plan P4-D489).

    The columns `settings.person_columns` names -- declared, said or
    answered to name the people the rows are about, whichever way they
    were said -- each cell read as `profile.subject_keys` reads a subject:
    its merged key (`parsing.merged_key`, the one rule), every spelling of
    nobody (`parsing.is_missing_text`, or a declared missing spelling,
    folded) one unknown person. Empty where the table counts rows.
    Linear in the cells. Raises nothing.
    """
    named: "list[tuple[str, list[str]]]" = []
    if not settings.person_columns:
        return named
    for place in range(min(len(blocks), len(table_columns))):
        block = blocks[place]
        if not isinstance(block, dict) or f"{block['name']}" not in settings.person_columns:
            continue
        named += [(f"{block['name']}", table_columns[place])]
    return people_of(named, settings)


def people_of(
    named: "list[tuple[str, list[str]]]", settings: taxonomy.Settings
) -> "list[tuple[str, list[str]]]":
    """Person columns, each name with its cells, read as the people they name (plan P4-D489).

    THE ONE READING of `_people_of`, whole table or group (Codex's review
    of lane ID-ROOM4, item 2: a table read in groups handed each group
    to `questions_and_splits_for`, so a key whose person column stood in
    another group was counted in rows, and the twin wrote 19,990 real
    keys where the whole reading held the column). Each cell is read as
    `profile.subject_keys` reads a subject: its merged key
    (`parsing.merged_key`, the one rule), every spelling of nobody
    (`parsing.is_missing_text`, or a declared missing spelling, folded)
    one unknown person. Guarantees: the columns in the order given, each
    with one key a row, every key of a spelling the one string. Linear in
    the cells. Raises nothing. No I/O.
    """
    found: "list[tuple[str, list[str]]]" = []
    nobody: "dict[str, bool]" = {}
    for spelling in settings.declared_missing_values:
        nobody[parsing.folded(spelling)] = True
    for name, cells in named:
        merged: "dict[str, str]" = {}
        keys: "list[str]" = []
        for cell in cells:
            if cell not in merged:
                if parsing.is_missing_text(cell) or parsing.folded(cell) in nobody:
                    merged[cell] = ""
                else:
                    merged[cell] = parsing.merged_key(cell)
            keys += [merged[cell]]
        found += [(name, keys)]
    # ...and the keys of one person, where another of the patient's columns says so, made one (plan P4-D768).
    joined = patients_columns([name for name, _keys in found], [keys for _name, keys in found])
    if len(joined) < 2:
        return found
    every = all_number_a_patient([found[each][0] for each in joined])
    ones = {joined[at]: one_key_a_person([found[each][1] for each in joined], at, every) for at in range(len(joined))}
    return [(found[at][0], ones[at] or found[at][1]) if at in ones else found[at] for at in range(len(found))]


def _holders_of(
    cells: "list[str]",
    present: "list[str]",
    people: "list[tuple[str, list[str]]]",
    name: str,
    settings: taxonomy.Settings,
) -> "list[list[str]]":
    """The person on the row of each present cell, one list a person column; empty for a person column itself (plan P4-D489).

    ``present`` is `taxonomy.split_missing`'s, the cells in row order with
    the absent ones left out, and whether a cell is absent is a fixed
    function of its text, so each present cell is matched to its row in
    one pass. Raises nothing.
    """
    if not people or name in settings.person_columns:
        return []
    held: "list[list[str]]" = []
    for _person, keys in people:
        row = 0
        keyed: "list[str]" = []
        for cell in present:
            while row < len(cells) and cells[row] != cell:
                row = row + 1
            keyed += [keys[row] if row < len(keys) else ""]
            row = row + 1
        held += [keyed]
    return held


def _each_on_one_person_said(
    present: "list[str]",
    holders: "list[list[str]]",
    comma: bool = False,
    name: str = "",
    role: str = "",
) -> str:
    """What `_each_on_one_person` saw, in words carrying no value or count, and what an answer then writes (P4-D489).

    EACH ARM SAYS WHAT ITS OWN CONDITION ESTABLISHES (Codex's review of
    lane ID-ROOM4, item 6; the orchestrator's LANE ID-ROOM4 RULINGS 6
    (6)): arm (a), every value on one person, or all but one in a
    hundred; arms (b) and (c) only that the values stand on fewer than
    two people each on average -- keys `P100000` to `P101999` on two
    people each but the last ran in sequence, and the question said each
    stood on the rows of one person.
    """
    arm, unread = _each_on_one_person_arm(present, holders, role, comma, name)
    said = "each value standing on the rows of one person"
    if arm == _ARM_NEARLY:
        said = "nearly each value standing on the rows of one person"
    elif arm == _ARM_SEQUENCE:
        said = (
            "running in sequence, each the last one plus one, with fewer "
            "than two people a value on average"
        )
    elif arm == _ARM_PREFIXED:
        said = (
            "most of them letters and five figures or more, with fewer than "
            "two people a value on average"
        )
    aside = ""
    if unread:
        aside = "; a few cells that read as none of these are set aside"
    # Each answer worded as it writes (skeptic 1 of lane ID-ROOM4, item 8):
    # the question offers keep, code and identifier.
    return (
        f"{_EACH_ON_ONE_ROW_OPENING} (words and fill-in values such as 'unknown' aside), {said}, "
        f"{_EACH_ON_ONE_PERSON_SEEN}{aside}; until this question itself is "
        f"answered it is described as record numbers; keep describes it as "
        f"it reads now, the twin then drawing its values inside the range the "
        f"description publishes, so that record numbers written in a run "
        f"come back as real ones; code describes it as codes, the twin "
        f"drawing made-up codes in the forms its values take; identifier "
        f"keeps it described as record numbers"
    )


# WHAT TELLS THE PEOPLE'S OWN QUESTION FROM THE ROWS' (lane ID-ROOM4, plan
# P4-D489; the orchestrator's LANE ID-ROOM4 RULINGS 4, item 1): the words
# it says it saw, and those a kept answer to it carries into the next
# round's file. Only an answer to this question releases its column.
_EACH_ON_ONE_PERSON_SEEN = "as a second patient number or an encounter number does"
PEOPLE_KEY_KEPT_SAW = (
    "You gave this answer in an earlier run to the question about values "
    "standing on the rows of one person or of few, "
    f"{_EACH_ON_ONE_PERSON_SEEN}; it is kept here."
)


def on_one_persons_rows(question: "Question") -> bool:
    """Whether a question is lane HX5's counted in people: a key beside a person, released only by its own answer (P4-D489)."""
    return (
        question.reason == BECAUSE_EACH_ON_ONE_ROW
        and _EACH_ON_ONE_PERSON_SEEN in question.shape
    )


def _on_one_persons_rows_entry(entry: object) -> bool:
    """Whether a questions file's entry is that question, asked here or kept from a round before (P4-D489).

    Read by index and never by `.get`, as `_entry_answer` reads (plan
    D6.2). Raises nothing. No I/O.
    """
    if not isinstance(entry, dict) or "what_synthtwin_saw" not in entry:
        return False
    saw = entry["what_synthtwin_saw"]
    return isinstance(saw, str) and _EACH_ON_ONE_PERSON_SEEN in saw


def kept_beside_own_questions(
    kept: "tuple[str, ...]",
    asked: "list[Question]",
    answered: "tuple[str, ...]",
) -> "tuple[str, ...]":
    """The columns answered `keep`, less those whose own question of a key beside a person is put and not answered so (P4-D489).

    THE PEOPLE'S QUESTION IS ITS OWN (skeptic 1 of lane ID-ROOM4, item
    1; the orchestrator's LANE ID-ROOM4 RULINGS 4, item 1). A `keep`
    given to the person question -- the truthful answer for a key beside
    the patient, "not a person: it repeats for some other reason" -- or to
    Q2 or Q6, in this round or an earlier one, released the second keys
    the people's question holds: 19,990, 19,999 and 19,990 of 20,000 twin
    cells were real keys, validate exiting 0. So a column whose question
    of this kind is among ``asked`` keeps its hold unless ``answered``
    (`Answers.people_keys_kept`) names it. Guarantees: ``kept`` in its
    own order, less those. A fixed function of the arguments. Raises
    nothing. No I/O.
    """
    own: "dict[str, bool]" = {}
    for question in asked:
        if on_one_persons_rows(question) and question.name not in answered:
            own[question.name] = True
    return tuple(name for name in kept if name not in own)


def _whole_numbers_each_on_one_row(
    present: "list[str]", role: str, comma: bool = False, name: str = ""
) -> bool:
    """Lane HX5's trigger (plan P4-D436); see the note above.

    Guarantees: accepts the present cells, the column's role, whether a
    decimal comma was declared for it and its name; returns a truth value.
    A fixed function of them. Raises nothing. No I/O, and no cell reaches
    what it returns.
    """
    if role not in _EACH_ON_ONE_ROW_ROLES:
        return False
    return _each_on_one_row_arm(present, comma, name, role == taxonomy.ROLE_AFFIXED)[0] != ""


def _each_on_one_row_said(
    present: "list[str]", comma: bool = False, name: str = "", role: str = ""
) -> str:
    """What `_whole_numbers_each_on_one_row` saw, in words carrying no value or count (P4-D436)."""
    arm, unread = _each_on_one_row_arm(present, comma, name, role == taxonomy.ROLE_AFFIXED)
    if arm == _ARM_DIFFERENT:
        said = "and every one is different, so each stands on one row"
    elif arm == _ARM_NEARLY:
        said = (
            "and all but a few of them are different, so nearly each stands "
            "on one row"
        )
    elif arm == _ARM_SEQUENCE:
        said = (
            "standing on fewer than two rows each on average and running in "
            "sequence, each the last one plus one"
        )
    else:
        said = (
            "standing on fewer than two rows each on average, most of them "
            "letters and five figures or more"
        )
    aside = ""
    if unread:
        aside = "; a few cells that read as none of these are set aside"
    return (
        f"{_EACH_ON_ONE_ROW_OPENING} (words and fill-in values such as 'unknown' aside), most "
        f"of them written with five figures or more, {said}{aside}"
    )


def _each_on_one_row_choices(role: str, floor: int) -> "list[Choice]":
    """The three answers lane HX5's question takes (plan P4-D436): `keep`, `code`, `identifier`.

    About the data and nothing else, in the words of the list question
    (plan P4-D424): `keep` says what the reading the column has now
    publishes -- a column read as numbers its numbers' statistics, and a
    column of numbers beside labels both its numbers' statistics and its
    words (Codex's review, item 5) -- never its values.
    """
    kept = _publishes_under(ANSWER_KEEP, role, floor)
    if role in NUMERIC_ROLES or role == taxonomy.ROLE_AFFIXED:
        kept = f"what it publishes now: {_publishes_under(ANSWER_MEASUREMENT, role, floor)}"
    elif role == taxonomy.ROLE_COMPOUND:
        kept = (
            f"what it publishes now: its numbers described as numbers -- "
            f"{_publishes_under(ANSWER_MEASUREMENT, role, floor)} -- and "
            f"its words: {_publishes_under(ANSWER_CODE, role, floor)}"
        )
    return [
        Choice(
            ANSWER_KEEP,
            "measurements or counts -- quantities somebody counted or "
            "measured, and the reading it has now is right",
            kept,
        ),
        Choice(
            ANSWER_CODE,
            "codes of a coding system, where each value stands for a "
            "thing rather than counting one",
            _publishes_under(ANSWER_CODE, role, floor),
        ),
        _each_on_one_row_identifier_choice(role, floor),
    ]


def _each_on_one_row_identifier_choice(role: str, floor: int) -> Choice:
    """The answer `identifier` of lane HX5's question, also offered where Q2 or Q6 takes its place (P4-D436)."""
    return Choice(
        ANSWER_IDENTIFIER,
        "record numbers -- each value names one record, report, "
        "sample, visit or person, and it is a key nothing should "
        "publish",
        _publishes_under(ANSWER_IDENTIFIER, role, floor),
    )


def _holds_no_figure(value: str) -> bool:
    """Whether a cell holds no figure at all: a word, a mark, words and marks."""
    for character in value:
        if "0" <= character <= "9":
            return False
    return True


def _figures_joined_by_points_choices(role: str, floor: int) -> "list[Choice]":
    """Q-ID's three answers (plan P4-D428): `keep` first, `code`, `identifier`.

    About the data and nothing else: what the column holds, in the words
    of HX3's offer of `code` (plan P4-D420) and of the person question's
    record-number answer.
    """
    return [
        Choice(
            ANSWER_KEEP,
            "not a record number -- the reading it has now is right",
            _publishes_under(ANSWER_KEEP, role, floor),
        ),
        Choice(
            ANSWER_CODE,
            "codes of a coding system, where each value stands for a "
            "thing and names no study, image, record or person",
            _publishes_under(ANSWER_CODE, role, floor),
        ),
        Choice(
            ANSWER_IDENTIFIER,
            "record numbers -- each value names one study, series, image, "
            "record or person, such as a DICOM unique identifier, and it "
            "is a key nothing should publish",
            _publishes_under(ANSWER_IDENTIFIER, role, floor),
        ),
    ]


def _signs_said(signs: int, population: int, floor: int) -> str:
    """The clause naming the placeholders set aside, or nothing where none was.

    "A negative whole number" is true of both routes: the sign route sets
    aside a minus sign and one figure, and the width route, since lane GG's
    repair 2 (LANE GG RULINGS 3 (1)), any negative whole number (`-99`,
    `-999`), where "a minus sign and one figure" named a `-999` wrongly.
    """
    if signs == 0:
        return ""
    return (
        f", beside {_sayable(signs, population, floor)} written as a "
        f"placeholder -- a negative whole number, a lone 0, or nines "
        f"alone"
    )


def keyed_questions(
    document: "dict[str, object]",
    found: "list[tuple[str, str, int, tuple[str, ...]]]",
    answered: "tuple[str, ...]",
    floor: int,
) -> "list[Question]":
    """Question Q-KEYED, one to each value column read as keyed and not answered (lane KV, plan P4-D487).

    ``found`` holds, for each pair the describe read as keyed, the key
    column, the value column, how many keys the floor's people hold and
    the readings the value column's cells take under them
    (`profile.KeyedPair`); ``answered`` the value columns already answered
    `keyed` or `keep`, never asked again. The words name no value of the
    table: the key column's name, the number of keys, the readings. The
    unanswered reading is `keyed`, so a person who leaves the question
    blank gets each key's own description. In the table's column order.
    Guarantees: a fixed function of its arguments. Raises nothing. No I/O.
    """
    order: "list[str]" = []
    blocks = document["columns"] if "columns" in document else []
    roles: "dict[str, str]" = {}
    held_whole: "dict[str, bool]" = {}
    if isinstance(blocks, list):
        for block in blocks:
            if isinstance(block, dict) and "name" in block:
                order += [f"{block['name']}"]
                roles[f"{block['name']}"] = f"{block['role']}" if "role" in block else ""
                # A value column held whole and described under no key -- a
                # question offering `identifier` open on it, whose own entry
                # the questions file then carries (plan P4-D401) -- is put
                # no Q-KEYED this round: one question a column, and that
                # one first (the whole suite of lane KV's build: a padded
                # patient key put Q-KEYED lost its codes question's entry).
                held_whole[f"{block['name']}"] = (
                    "role" in block and block["role"] == taxonomy.ROLE_IDENTIFIER and "by_key" not in block
                )
    asked: "list[Question]" = []
    for name in order:
        for key, value, keys, readings in found:
            if value != name or value in answered or held_whole[name]:
                continue
            # The readings joined by hand: the offline audit accepts a text
            # method's argument only where it resolves every value in it.
            written = ""
            for each in readings:
                written = f"{each}" if not written else f"{written}, {each}"
            shape = (
                f"each row's value is read by the column {key}, which says "
                f"which measurement the row holds: {keys} measurements held "
                f"by {floor} people or more, their values written as "
                f"{written}, one kind and scale under each; "
                f"until this question is answered the column is described "
                f"measurement by measurement (keyed), each measurement as a "
                f"column of its name would be, every floor and Safe Harbor "
                f"rule of such a column applied to it"
            )
            asked += [
                Question(
                    name,
                    roles[name] if name in roles else "",
                    BECAUSE_KEYED,
                    shape,
                    [
                        Choice(
                            ANSWER_KEYED,
                            f"each row's value is a measurement of the kind {key} names",
                            "each measurement's own description, held by the floor's "
                            "people, and the twin writes each row's value from its "
                            "measurement's description",
                        ),
                        Choice(
                            ANSWER_KEEP,
                            "the column holds one measurement",
                            "the column described as one column, its values drawn "
                            "apart from the measurement names",
                        ),
                    ],
                    ANSWER_KEYED,
                )
            ]
            break
    return asked


# -- one measurement's own question (lane IN-4c, plan P4-D514) ---------------
#
# A long table's key block -- one measurement's cells under the column that
# says which measurement each row holds -- is described as a column of its
# name would be, and a key block puts no question of its own (P4-D487, K7):
# where a column of that name and those values would be held until a
# question offering `identifier` is answered (figures of one width, two
# numbers joined by a slash), the block stays in that question's unanswered
# state, held, its twin made up. Nobody could answer it, so a blood
# pressure or a sodium result stayed made up after every truthful answer.
# Such a block is now put ITS OWN QUESTION, in a section of the questions
# file of its own (`MEASUREMENTS_ASKED`), only where the description cannot
# decide: the open question is the block's one hold, `measurement` or
# `code` would describe it, and the twin checks would not read its cells as
# an identifier column (`twin_checks.reads_as_an_identifier`; where they
# would, the block stays held and nothing is asked). Its answers:
# `identifier` (left open: unanswered, the block stays held), and `measurement`
# and `code` where each would describe the block. ONE QUESTION A KEY BLOCK,
# never asked again once answered: an answered entry is written back with
# its answer. The section holds nothing beyond its own blocks: no other
# question reads it, and an open one is not a question offering
# `identifier` on the table (rule U (c) is not moved by it).
MEASUREMENTS_ASKED = "measurements_asked"
MEASUREMENTS_ENTRIES = "measurements"
BECAUSE_KEY_BLOCK = "one-measurement-written-as-record-numbers-are"
MEASUREMENTS_QUESTION = (
    "Is each of these a measurement, a code, or record numbers?"
)
MEASUREMENTS_WHY = (
    "In a long table one column holds every measurement, and the column "
    "beside it says which measurement each row is. The values of these "
    "measurements are written the way record numbers and ZIP codes are "
    "also written -- figures of one width, whole numbers of four or five "
    "figures, or numbers joined by a slash -- so synthtwin holds them back "
    "until you say which they are. Answer `measurement` "
    "for a reading such as a blood pressure or a sodium result, `code` for "
    "a code, and `identifier` for record numbers, which keeps them held "
    "back. A blank answers nothing: synthtwin answers no question about a "
    "column for you, so a run with nobody at the keyboard writes nothing "
    "but this file while one is blank. Answer them together with `yes` "
    "beside `all_at_once`, the exceptions one by one below it; or in a "
    "plain-text answers file by the line `measurements_asked = yes`, and "
    "for an exception a line naming the measurement exactly as this file "
    "writes it, then `= identifier`; or at the keyboard, which puts them "
    "all in one question."
)
MEASUREMENT_ANSWERS = (ANSWER_IDENTIFIER, ANSWER_MEASUREMENT, ANSWER_CODE, ANSWER_NOT_SURE)

# ONE QUESTION FOR ALL OF THEM (plan P4-D672). A medicines table read row by
# row holds each dose in one column, and one of 1,000 units or more is a
# whole number of four or five figures, as a ZIP code is: of 25 ordinary
# medicines nine were made up in the twin -- cefazolin 2,000 mg near 9,800,
# every heparin dose in the tens of millions -- with no question that could
# free them, and a sodium result was asked about in this section alone, never
# at the keyboard. The section now opens with one question about all of them,
# answered `yes` once, an exception by its own entry below; the keyboard puts
# the same one. Its `yes` answers each entry left blank that says so
# (`MEASUREMENTS_BY_THE_YES`), and is kept as that entry's own answer. NOT an
# entry whose numbers each stand for one person, nor one whose numbers may be
# dates kept as counts (``alone``, `MeasurementAsked`): a record number, or the
# day of a last visit, under a name no reader knows looks so, and the person
# sees the names alone. Such a one is freed by its own answer or by none.
# ...AND ITS NUMBERS THAT WOULD READ AS DATES COME BACK WITH IT. A number of
# five figures reads as a count of days (`date_counts.date_in_disguise`) and is
# left blank until a person says it is none: a third of the white cell counts
# of an ordinary laboratory table, and the highest results of a heart test that
# no question ever named. So the question says dates are written so too, its
# `yes` says that none of the numbers is one, and a measurement held for such
# numbers alone (``held`` False) is among those it names; `not sure` leaves
# that one as it stands, its other numbers described.
MEASUREMENTS_TOGETHER = "all_at_once"
MEASUREMENTS_NAMED = "medicines_or_tests"
MEASUREMENTS_HIDDEN = "hidden_whatever_you_answer"
MEASUREMENTS_BY_THE_YES = "answered_by_yes_to_all"
# ...AND WHAT THE ANSWER ABOUT ALL OF THEM GAVE EACH ONE IT IS ABOUT, kept beside that one's own answer in every file
# written after: the same text file handed back says the same line, and it answers these again (`contract`), none found
# since. Where the two differ, the entry's own answer was given to it alone, and stands.
MEASUREMENTS_GIVEN_TO_ALL = "answer_to_all_at_once"
ANSWER_ALL_MEASUREMENTS = "yes"
MEASUREMENTS_TOGETHER_QUESTION = (
    "These medicines or tests hold whole numbers of four or five figures, or "
    "numbers all of one length. Are they all measurements, such as the dose "
    "given or the result?"
)
MEASUREMENTS_TOGETHER_WHY = (
    "ZIP codes, ID numbers and dates counted in days are written so too, so "
    "these numbers stay hidden, made up or left blank in the twin, until a "
    "person says."
)
ALL_MEASUREMENTS_MEANS = (
    "yes: every one named here is a measurement, and none of its numbers is a "
    "ZIP code, an ID number or a date, but for those answered otherwise below"
)
ALL_HIDDEN_MEANS = (
    "you are not sure: every one left blank below stays as it is now, its "
    "numbers made up, or left blank, in the twin"
)
HIDDEN_PUBLISHES = "what it publishes now: none of the numbers held back"

# THE NAMES NO ANSWER FREES (plan P4-D672): a row label that says a phone, a
# medical record, an account, a policy, a licence, a ZIP code or a date. Such a
# block, held, is asked nothing, stays held whatever is answered, and is named
# on the screen. Whole words, in the languages the tables come in; words that
# say a measurement as often (`cell`, `birth`, `ph`, `ext`) are not among
# them, and a block so named that nothing holds is described as before.
_PERSONS_NUMBER_WORDS = frozenset((
    "phone", "phones", "telephone", "telephones", "tel", "cellphone", "fax", "pager", "beeper", "email", "telefono",
    "tel\u00e9fono", "telefone", "telefon", "telefoon", "t\u00e9l\u00e9phone", "medrec", "ssn", "account", "accounts",
    "acct", "accts", "policy", "passport", "license", "licence", "subscriber", "beneficiary", "zip", "zips",
    "zipcode", "postal", "postcode", "plz", "postleitzahl", "cep", "prontuario", "prontu\u00e1rio", "expediente",
    "cedula", "c\u00e9dula", "dni", "cpf", "bsn", "pesel", "matricula", "matr\u00edcula", "matricule", "matricola",
    "dossier", "date", "dates", "dob", "fecha", "datum",
))
# ...two words that say so side by side.
_PERSONS_NUMBER_PAIRS = frozenset((
    ("social", "security"), ("seguro", "social"), ("medical", "record"), ("health", "record"), ("patient", "record"),
    ("historia", "clinica"), ("historia", "cl\u00ednica"), ("pin", "code"), ("data", "de"), ("data", "di"),
    ("date", "de"),
))
# ...and words that do only where a number's word follows (`CHART NO`, `NHS number`, `Hospital #`).
_NUMBERED_THINGS = frozenset((
    "mobile", "contact", "home", "work", "emergency", "chart", "hospital", "insurance", "medicare", "medicaid", "nhs",
    "health", "national", "identity", "certificate", "registration", "employee", "badge", "file", "donor", "donation",
    "unit", "bag", "lot", "room", "bed",
))
_NUMBER_SAID = frozenset(("num", "number", "no", "nbr", "nr", "nro", "numero", "n\u00famero", "num\u00e9ro"))


def names_a_persons_number(name: str) -> bool:
    """Whether a measurement's name says a number given to a person, a ZIP code or a date (plan P4-D672).

    Read whole, word by word, whatever its capitals and marks, one figure at
    a word's end set aside (`PHONE2`); a word ending in `nummer` says a
    number given, and three letters ending in RN a record's or a
    registration's number whatever letter opens them (`HRN`, `URN`) -- but
    for PRN, a medicine given as needed. NOT a name that also says a count, a length of time, a
    year or a cost (`taxonomy.named_as_no_zip`: `PHONE CALL MINUTES`).
    Guarantees: a fixed function of the name; reads no cell. Raises
    TypeError for a name that is not text. No I/O.
    """
    if not isinstance(name, str):
        raise TypeError("a measurement's name must be text")
    if taxonomy.named_as_no_zip(name):
        return False
    words: "list[str]" = []
    for word in _name_words(name.replace("#", " number ")):
        words += [word[:-1] if len(word) > 1 and _all_figures(word[-1:]) else word]
    for place in range(len(words)):
        following = words[place + 1] if place + 1 < len(words) else ""
        if (
            words[place] in _PERSONS_NUMBER_WORDS
            or words[place][-6:] == "nummer"
            or (len(words[place]) == 3 and words[place][-2:] == "rn" and words[place] != "prn")
            or (words[place], following) in _PERSONS_NUMBER_PAIRS
            or (words[place] in _NUMBERED_THINGS and following in _NUMBER_SAID)
        ):
            return True
    return False


@dataclasses.dataclass(frozen=True)
class MeasurementAsked:
    """One key block's own question, as the describe found it (lane IN-4c, plan P4-D514).

    ``column`` the value column; ``key`` the column that says which
    measurement each row holds; ``measurement`` the key block's name as
    the description writes it (a level it publishes); ``shape`` what the
    question holding the block saw, in its own words (a shape, never a
    value); ``releases`` each answer that would describe the block, with
    the role it would take. ``alone``: why no answer about all of them
    reaches it, in words, or '' (plan P4-D672): `ALONE_EACH_PERSONS`,
    `ALONE_ALL_DIFFERENT`, `ALONE_SOME_DATES`, or those of `may_be_dates`.
    ``held``: whether the
    whole block is held; False where only its numbers that would read as
    dates are left blank.
    """

    column: str
    key: str
    measurement: str
    shape: str
    releases: "tuple[tuple[str, str], ...]"
    alone: str = ""
    held: bool = True


ALONE_EACH_PERSONS = "almost every patient has one number of their own, as with an ID number"
ALONE_ALL_DIFFERENT = "nearly every number is a different one, as with an ID number"
ALONE_SOME_DATES = "some of the numbers may be dates counted in days"


def may_be_dates(block: "dict[str, object]") -> str:
    """That a described block's numbers may be dates kept as counts, with the years they would run over, or '' (plan P4-D672).

    Read off the remarks the description carries (`_date_counts_said`), as
    the question put to a whole column is; the years are those of its
    published edges, in the counting system that puts them latest and none
    to come. Raises nothing. No I/O.
    """
    said = _date_counts_said(block)
    if said is None:
        return ""
    _member, first, last = said.readings[0]
    for _other, start, end in said.readings:
        if last < end <= taxonomy.SAFE_HARBOR_REFERENCE_YEAR:
            first, last = start, end
    return (
        "the numbers may be dates counted in days or seconds, "
        f"from {taxonomy.edge_year_said(first)} to {taxonomy.edge_year_said(last)}"
    )


def freed_by_the_yes(one: MeasurementAsked) -> bool:
    """Whether the `yes` to the one question about all of them answers this block's (plan P4-D672): `measurement` would describe it, and nothing says it be asked by itself (``alone``)."""
    return not one.alone and ANSWER_MEASUREMENT in [answer for answer, _role in one.releases]


def _measurement_choices(
    releases: "tuple[tuple[str, str], ...]", floor: int
) -> "list[Choice]":
    """A key block's offers: `identifier` first (a question left open keeps it), then each answer that would describe it, with what that description publishes."""
    found = [
        Choice(
            ANSWER_IDENTIFIER,
            "ID numbers -- a number given to one visit, sample or patient, "
            "never shown; the measurement stays hidden",
            _publishes_under(ANSWER_IDENTIFIER, "", floor),
        )
    ]
    for answer, role in releases:
        if answer == ANSWER_MEASUREMENT:
            found += [
                Choice(
                    ANSWER_MEASUREMENT,
                    "measurements -- readings somebody took, such as a blood "
                    "pressure or a sodium result",
                    _publishes_under(
                        ANSWER_JOINED if role == taxonomy.ROLE_JOINED else ANSWER_MEASUREMENT,
                        role,
                        floor,
                    ),
                )
            ]
        elif answer == ANSWER_CODE:
            found += [
                Choice(
                    ANSWER_CODE,
                    "codes -- a coding system, where the value stands for a "
                    "thing rather than counting one",
                    _publishes_under(ANSWER_CODE, role, floor),
                )
            ]
        elif answer == ANSWER_NOT_SURE:
            found += [
                Choice(ANSWER_NOT_SURE, "you are not sure: it stays as it is now", HIDDEN_PUBLISHES)
            ]
    return found


def _measurement_entry(
    column: str,
    key: str,
    measurement: str,
    saw: str,
    choices: "list[Choice]",
    answer: str,
    by_the_yes: "bool | None" = None,
    held: bool = True,
    to_all: str = "",
) -> "dict[str, object]":
    """One entry of the `MEASUREMENTS_ASKED` section: open (``answer`` empty, ``by_the_yes`` whether the `yes` to all of them answers it, ``held`` whether it is held whole or described but for some of its numbers) or answered (``to_all`` what the answer about all of them gave it, where it was about it)."""
    offered: "list[dict[str, str]]" = []
    for choice in choices:
        offered += [
            {
                "answer": choice.answer,
                "means": choice.means,
                "then_the_description_publishes": choice.publishes,
            }
        ]
    entry: "dict[str, object]" = {
        "column": column,
        "measurement": measurement,
        "measurement_named_by": key,
        "what_synthtwin_saw": saw,
        "read_as_now": answer if answer else ANSWER_IDENTIFIER if held else ANSWER_MEASUREMENT,
        "answers_you_can_give": offered,
        "your_answer": answer,
    }
    if by_the_yes is not None:
        entry[MEASUREMENTS_BY_THE_YES] = by_the_yes
    if to_all:
        entry[MEASUREMENTS_GIVEN_TO_ALL] = to_all
    return entry


def _measurements_together(asked: "list[MeasurementAsked]", floor: int, hidden: "tuple[str, ...]") -> "dict[str, object]":
    """The one question about every open block its `yes` answers (plan P4-D672), with the names it is about and those no answer frees (``hidden``)."""
    entry: "dict[str, object]" = {
        "question": MEASUREMENTS_TOGETHER_QUESTION,
        "why": MEASUREMENTS_TOGETHER_WHY,
        MEASUREMENTS_NAMED: [one.measurement for one in asked if freed_by_the_yes(one)],
        "answers_you_can_give": [
            {"answer": ANSWER_ALL_MEASUREMENTS, "means": ALL_MEASUREMENTS_MEANS,
             "then_the_description_publishes": _publishes_under(ANSWER_MEASUREMENT, "", floor)},
            {"answer": ANSWER_NOT_SURE, "means": ALL_HIDDEN_MEANS,
             "then_the_description_publishes": HIDDEN_PUBLISHES},
        ],
        "your_answer": "",
    }
    if hidden:
        entry[MEASUREMENTS_HIDDEN] = list(hidden)
    return entry


def measurement_section(
    asked: "list[MeasurementAsked]",
    answered: "tuple[tuple[str, str, str], ...]",
    floor: int,
    hidden: "tuple[str, ...]" = (),
    together: "dict[tuple[str, str], str] | None" = None,
) -> "dict[str, object] | None":
    """The questions file's `MEASUREMENTS_ASKED` section, or None where it holds no entry (lane IN-4c, plan P4-D514).

    Every answer the run was given (``answered``: value column,
    measurement, answer, as `measurement_answers` read them), written back
    answered, in the order given, so the next round reads it again; then
    each block this run's describe put its own question (``asked``) that no
    answer names, open. The words name the value column, the key column
    and the measurement -- a level the description publishes -- and the
    shape the holding question saw; no value of the table. Before them,
    where any open entry takes it, the one question about all of them
    (`_measurements_together`, plan P4-D672), naming too the measurements
    held for their name (``hidden``). ``together``: what the answer about
    all of them gave each one it was about (`measurement_answers`), written
    beside that one's answer. Guarantees: a
    fixed function of its arguments. Raises nothing. No I/O.
    """
    entries: "list[dict[str, object]]" = []
    still: "list[MeasurementAsked]" = []
    named: "dict[tuple[str, str], bool]" = {}
    for column, measurement, answer in answered:
        folded = (column, parsing.folded(measurement))
        if folded in named:
            continue
        named[folded] = True
        key = ""
        for one in asked:
            if one.column == column and parsing.folded(one.measurement) == folded[1]:
                key = one.key
        to_all = together[folded] if together and folded in together else ""
        entries += [
            _measurement_entry(
                column,
                key,
                measurement,
                f"{ANSWERED_BEFORE_SAW} It is about the rows of the "
                f"measurement {measurement} in the column {column}.",
                _measurement_choices(
                    ((ANSWER_MEASUREMENT, ""), (ANSWER_CODE, ""))
                    + (((ANSWER_NOT_SURE, ""),) if to_all or answer == ANSWER_NOT_SURE else ()), floor
                ),
                answer,
                to_all=to_all,
            )
        ]
    for one in asked:
        if (one.column, parsing.folded(one.measurement)) in named:
            continue
        still += [one]
        saw = (
            f"in the rows where {one.key} is {one.measurement}, "
            f"{one.shape}{'; ' + one.alone if one.alone else ''}; until this question is answered those values "
            f"are held back: "
        ) + (
            "described as record numbers, none of them "
            "published, and the twin writes made-up values there. "
            "The answer identifier keeps them so"
            if one.held else
            "none of them published, and the twin leaves them "
            "blank; the measurement's other numbers are described"
        )
        entries += [
            _measurement_entry(
                one.column,
                one.key,
                one.measurement,
                saw,
                _measurement_choices(one.releases + (() if one.held else ((ANSWER_NOT_SURE, ""),)), floor),
                "",
                freed_by_the_yes(one),
                one.held,
            )
        ]
    if not entries:
        return None
    section: "dict[str, object]" = {"question": MEASUREMENTS_QUESTION, "why": MEASUREMENTS_WHY}
    if [one for one in still if freed_by_the_yes(one)]:
        section[MEASUREMENTS_TOGETHER] = _measurements_together(still, floor, hidden)
    section[MEASUREMENTS_ENTRIES] = entries
    return section


def _answer_about_all(section: "dict[object, object]", shown: str) -> str:
    """The answer given to the one question about all of them (plan P4-D672): empty, `yes` or `not sure`. Raises ValueError, in words for a person, for anything else written there."""
    together = section[MEASUREMENTS_TOGETHER] if MEASUREMENTS_TOGETHER in section else None
    written = together["your_answer"] if isinstance(together, dict) and "your_answer" in together else ""
    if not isinstance(written, str):
        raise ValueError(errors.answers_file_is_not_one(shown))
    if not parsing.trimmed(written):
        return ""
    for word in (ANSWER_ALL_MEASUREMENTS, ANSWER_NOT_SURE):
        if parsing.folded(word) == parsing.folded(parsing.trimmed(written)):
            return word
    raise ValueError(
        errors.answers_answer_is_not_offered(
            shown, f"{MEASUREMENTS_ASKED}, {MEASUREMENTS_TOGETHER}", written, [ANSWER_ALL_MEASUREMENTS, ANSWER_NOT_SURE]
        )
    )


def measurement_answers(
    document: object, shown: str, together: "dict[tuple[str, str], str] | None" = None
) -> "tuple[tuple[str, str, str], ...]":
    """Each key block's own question answered in a handed-back questions file: (value column, measurement, answer), in the file's order (lane IN-4c, plan P4-D514).

    Read from the `MEASUREMENTS_ASKED` section alone; nothing where the
    file has none. A blank answer is no answer (the block stays held). An
    answer is taken whatever its capitals and outer spaces; one the entry
    does not offer, or that is not `identifier`, `measurement` or `code`,
    is refused, as is an entry naming no column or no measurement, and
    two different answers for one measurement. THE ONE ANSWER ABOUT ALL OF
    THEM (plan P4-D672): `yes` answers `measurement` in each entry left
    blank that says it takes it, `not sure` leaves every one left blank as
    it stands (`identifier` where it is held whole, else its own `not
    sure`); an entry's own answer always stands. ``together``: what that
    answer gave each one it is about, here or in a file before (its value
    column and its name folded), is added to it, for the next file
    (`measurement_section`). Raises ValueError
    with a message written for a person. No I/O.
    """
    if not isinstance(document, dict) or MEASUREMENTS_ASKED not in document:
        return ()
    section = document[MEASUREMENTS_ASKED]
    listed = (
        section[MEASUREMENTS_ENTRIES]
        if isinstance(section, dict) and MEASUREMENTS_ENTRIES in section
        else None
    )
    if not isinstance(listed, list):
        raise ValueError(errors.answers_file_is_not_one(shown))
    found: "list[tuple[str, str, str]]" = []
    said: "dict[tuple[str, str], str]" = {}
    about_all = _answer_about_all(section, shown) if isinstance(section, dict) else ""
    place = 0
    for entry in listed:
        place += 1
        where = f"{MEASUREMENTS_ASKED}[{place}]"
        to_all = ""
        if isinstance(entry, dict) and about_all:
            by_the_yes = MEASUREMENTS_BY_THE_YES in entry and entry[MEASUREMENTS_BY_THE_YES] is True
            given = (
                ANSWER_MEASUREMENT if about_all != ANSWER_NOT_SURE
                else ANSWER_IDENTIFIER if "read_as_now" in entry and entry["read_as_now"] == ANSWER_IDENTIFIER
                else ANSWER_NOT_SURE)
            to_all = given if by_the_yes else ""
            if _entry_answer(entry, where) is None and (by_the_yes or about_all == ANSWER_NOT_SURE):
                entry = {**entry, "your_answer": given}
        if isinstance(entry, dict) and MEASUREMENTS_GIVEN_TO_ALL in entry:
            to_all = f"{entry[MEASUREMENTS_GIVEN_TO_ALL]}"
        read = _entry_answer(entry, where)
        if read is None:
            continue
        name, written, offered = read
        measurement = (
            entry["measurement"]
            if isinstance(entry, dict) and "measurement" in entry
            else None
        )
        if not isinstance(measurement, str) or not parsing.trimmed(measurement):
            raise ValueError(errors.answers_measurement_names_none(where))
        chosen = ""
        for word in offered:
            if parsing.folded(word) == parsing.folded(written):
                chosen = word
        if not chosen or chosen not in MEASUREMENT_ANSWERS:
            raise ValueError(
                errors.answers_answer_is_not_offered(
                    shown, f"{name} ({measurement})", written, list(offered)
                )
            )
        folded = (name, parsing.folded(measurement))
        if folded in said:
            if said[folded] != chosen:
                raise ValueError(
                    errors.measurement_answered_both_ways(shown, name, measurement)
                )
            continue
        said[folded] = chosen
        found += [(name, measurement, chosen)]
        if together is not None and to_all in MEASUREMENT_ANSWERS:
            together[folded] = to_all
    return tuple(found)


def file_questions(
    metadata_shape: bool,
    declared_unseen: int = 0,
    tied_delimiters: "tuple[str, ...]" = (),
    first_row_seen: str = "",
    day_or_month: "tuple[DayOrMonth, ...]" = (),
    units_shape: bool = False,
) -> "list[Question]":
    """The questions about the FILE rather than about a column.

    Four subjects: which row the column names are in
    (`_first_row_questions`, the owner's ruling of 2026-09-17 item 8,
    plan P4-D232), the rows under the column names
    (`_metadata_questions`), where the file reads equally well under
    more than one delimiter, which one it is written with
    (`_delimiter_questions`, plan P4-D110), and where no value of a
    column of dates can say, whether the day or the month comes first
    (`_day_first_questions`, plan P4-D381). In that order, which is the
    order a file is read in: which row the names are in is settled
    before anything under it can be described, and the cells are split
    before any of them is read as a date.

    Guarantees: a fixed function of the arguments; opens nothing; and
    carries no value of the table.
    """
    return (
        _first_row_questions(first_row_seen)
        + _metadata_questions(metadata_shape, declared_unseen, units_shape)
        + _delimiter_questions(tied_delimiters)
        + _day_first_questions(day_or_month)
    )


@dataclasses.dataclass(frozen=True)
class DayOrMonth:
    """One column of dates no value of which can say which comes first.

    `months` is how many different months of the year its dates fall in
    when read month first, and `days` how many different days of a
    month; read day first the two change places. Both are counts of
    calendar positions -- at most twelve each, since every day and
    month here is twelve or less -- and never of rows.
    """

    name: str
    months: int
    days: int


def day_or_month_seen(
    present: "list[str]", format_name: str
) -> "DayOrMonth | None":
    """Whether a column's dates read every cell both ways, and what each way gives.

    THE QUESTION A COLUMN OF DATES CANNOT ANSWER (lane R1 of stage 3b,
    plan P4-D381). `03/04/2024` is the 4th of March or the 3rd of April,
    and where every cell of a column has its day and its month both
    twelve or less, both readings parse every cell: the column is read
    month first by the ratified default, and nothing in it can say
    whether that is right. Measured on 668f276 over the columns of
    `tests/date_question_shapes.py`: a day-first column whose days all
    lie in 1 to 12 is read month first and its twin parses 453 of 1,000
    cells under the person's own `%d/%m/%Y`, and month starts written
    `01/03/2023`, every date of which that reading puts in January, 741.
    `--day-first` repairs both to 1,000.

    Asked only of the reading a column TOOK, and only where that is the
    month-first member of one of the classifier's slashed pairs
    (`taxonomy.SLASHED_PAIRS`: slashed, dotted and two-figure-year
    dates, and slashed dates with a clock). A column whose own values
    settle the order -- one cell only one reading parses -- reads the
    way they say and is not asked about, and neither is a column read
    day first, which a declaration or its own evidence chose.

    Each DIFFERENT spelling is parsed once, under both readings, so a
    column of a million cells over a few thousand dates costs a few
    thousand parses; the walk stops at the first cell one reading alone
    parses.

    Guarantees: accepts the present cells and the format member the
    column took; returns the column's two calendar counts, under the
    name the caller gives it, or None. Determinism: a function of the
    two. Raises TypeError if a cell is not text. No I/O, and no cell
    reaches what it returns.
    """
    pair: "tuple[str, str] | None" = None
    for candidate in taxonomy.SLASHED_PAIRS:
        if candidate[0] == format_name:
            pair = candidate
    # -- 3b.R2a (P4-D383): A LAYOUT WHOSE MONTH AND DAY ARE FIGURES JOINS
    # THE QUESTION (the R2 design, section 3), month first and its twin
    # with the two changed round; so a hyphenated `03-04-2024` column is
    # asked as a slashed one is.
    if _month_first_layout(format_name):
        pair = (format_name, parsing.layout_swapped(format_name))
    if pair is None or not present:
        return None
    seen: "dict[str, int]" = {}
    months: "dict[str, int]" = {}
    days: "dict[str, int]" = {}
    for value in present:
        if value in seen:
            continue
        seen[value] = 1
        month_first = parsing.parse_datetime(value, pair[0])
        day_first = parsing.parse_datetime(value, pair[1])
        if (month_first is None) != (day_first is None):
            return None
        if month_first is None:
            continue
        canonical = month_first[0]
        months[canonical[5:7]] = 1
        days[canonical[8:10]] = 1
    if not months:
        return None
    return DayOrMonth("", len(months), len(days))


def day_or_month_columns(
    document: "dict[str, object]",
    table_columns: "list[list[str]]",
    settings: taxonomy.Settings,
    split: "SplitColumns | None" = None,
    also: "tuple[DayOrMonth, ...]" = (),
) -> "tuple[DayOrMonth, ...]":
    """Every column of dates no value of which can say which comes first.

    Asked only of a column read under the month-first member of a
    slashed pair, so nothing is asked where `--day-first` was given, in
    either way it can be given: under it a column whose cells read both
    ways is read day first, which is the reading the person asked for,
    and a column still read month first is one whose own cells said so.
    That test is the block's format, made before any cell is split, so
    a column of dates read any other way costs nothing here. Each
    column's present cells are taken from ``split`` where `questions_
    and_splits_for` split that very column under these settings, and
    split here otherwise.

    ``also`` holds the columns of dates beside a few codes whose other
    cells read both ways (`date_codes_seen`): such a column is read
    as labels until the codes are answered, so its block names no
    format, and it is put in the same question rather than in the file
    the answering run writes. Each stands in the table's own place.

    Guarantees: a fixed function of the arguments, in the table's own
    column order; opens nothing; and no cell of any column appears in
    what it returns.
    """
    blocks = document["columns"]
    if not isinstance(blocks, list):
        return also
    found: "list[DayOrMonth]" = []
    # Each column of ``also`` by its name, once (the Codex review of lane
    # R1, item 9): it was walked once per column of the table.
    also_of: "dict[str, DayOrMonth]" = {}
    for one in also:
        if one.name not in also_of:
            also_of[one.name] = one
    position = 0
    for block in blocks:
        position = position + 1
        if not isinstance(block, dict) or position > len(table_columns):
            continue
        if f"{block['name']}" in also_of:
            # Once: a column of dates read whole but for its codes is
            # also a block with a format, and it is asked once.
            found += [also_of[f"{block['name']}"]]
            continue
        if f"{block['role']}" != taxonomy.ROLE_DATETIME:
            continue
        if "format" not in block:
            continue
        if f"{block['format']}" not in _MONTH_FIRST_MEMBERS and (
            not _month_first_layout(f"{block['format']}")
        ):
            continue
        if (
            split is not None
            and position - 1 in split.present
            and split.cells[position - 1] is table_columns[position - 1]
            and split.settings == settings
        ):
            present = split.present[position - 1]
        else:
            present, _absent = taxonomy.split_missing(
                table_columns[position - 1], settings
            )
        seen = day_or_month_seen(present, f"{block['format']}")
        if seen is not None:
            found += [DayOrMonth(f"{block['name']}", seen.months, seen.days)]
    return tuple(found)


# The month-first member of each of the classifier's slashed pairs: the
# readings the day-or-month question is asked of, beside the layouts
# `_month_first_layout` names.
_MONTH_FIRST_MEMBERS = tuple(pair[0] for pair in taxonomy.SLASHED_PAIRS)


def _month_first_layout(format_name: str) -> bool:
    """Whether a format is a layout whose figures read month first (landing R2a)."""
    if not isinstance(format_name, str):
        raise TypeError("a format reached the question as something else")
    return (
        parsing.is_layout_name(format_name)
        and parsing.layout_day_order(format_name) == "month-first"
    )


def _day_first_questions(
    found: "tuple[DayOrMonth, ...]",
) -> "list[Question]":
    """Which comes first, the day or the month, where no value can say.

    ONE QUESTION FOR THE FILE, because the answer is `--day-first` and
    that reaches every such column at once: a file written by one tool
    writes its dates one way. What it says was SEEN is the shape the
    columns share and, where one reading puts every date of a column on
    one calendar position and the other does not, that too -- read
    month first, month starts written `01/03/2023` all fall in January,
    which is the evidence a person needs to answer, and counts of
    calendar positions rather than of rows or cells.

    The reading that stands where nobody answers is month first, the
    ratified default, and it is the first choice because it is what
    a question left open keeps (no answer is taken by Enter since the
    owner's ruling of 2026-12-14; the order stays).
    """
    if not found:
        return []
    named = ""
    for one in found:
        quoted = f"'{one.name}'"
        named = quoted if not named else f"{named}, {quoted}"
    seen = (
        f"in {named}, every date's day and month are both 12 or less, so "
        f"each date reads as a real day with either one first, and nothing "
        f"in the values can say which your file writes first"
    )
    for one in found:
        if one.months == 1 and one.days > 1:
            seen = (
                f"{seen}; read month first, every date in '{one.name}' falls "
                f"in one month of the year, and read day first, every one "
                f"falls on one day of a month"
            )
        elif one.days == 1 and one.months > 1:
            seen = (
                f"{seen}; read month first, every date in '{one.name}' falls "
                f"on one day of a month, and read day first, every one falls "
                f"in one month of the year"
            )
    return [
        Question(
            DAY_FIRST_SUBJECT,
            "",
            BECAUSE_DAY_AND_MONTH,
            seen,
            [
                Choice(
                    ANSWER_MONTH_FIRST,
                    "the month comes first -- 03/04/2024 is the 4th of March",
                    (
                        "these columns as they are read now, month first, "
                        "and the twin writes their dates the same way"
                    ),
                ),
                Choice(
                    ANSWER_DAY_FIRST,
                    "the day comes first -- 03/04/2024 is the 3rd of April",
                    (
                        "every column of your file whose dates read either "
                        "way, read day first -- which is --day-first -- and "
                        "the twin writes their dates the same way; a column "
                        "whose own values say which comes first keeps that "
                        "order"
                    ),
                ),
            ],
            ANSWER_MONTH_FIRST,
        )
    ]


def _first_row_questions(seen: str) -> "list[Question]":
    """Which row the column names are in, where the file cannot say.

    THE QUESTION A FILE CANNOT ANSWER (the owner's ruling of 2026-09-17,
    item 8; plan P4-D232). A row of text above a table is the column
    names as often as it is the first record, and where the values below
    it mark it as a record -- or where a title stands above it, so that
    a headerless table and a headed one are the same bytes up to that
    row -- nothing in the file settles which. synthtwin takes the
    reading that publishes nothing of it: the columns are named
    `column_1`, `column_2` and so on and every row is kept, including
    that one. The other reading is a declaration, and this is where it
    is offered.

    WHAT IT SAYS WAS SEEN IS A FACT ABOUT THE FILE'S SHAPE, never a
    cell: a value in that row reads as a number, a value in it belongs
    among the values below it, or a line that is not a record stands
    above it. The row's own text is exactly what the standing reading
    withholds, so quoting it to ask about it would publish it.

    Guarantees: accepts what the file showed, in words, or the empty
    string where the reading was settled; returns at most one question;
    opens nothing; and carries no value of the table.
    """
    if not seen:
        return []
    return [
        Question(
            FIRST_ROW_SUBJECT,
            "",
            BECAUSE_FIRST_ROW_UNTOLD,
            seen,
            [
                Choice(
                    ANSWER_FIRST_ROW_DATA,
                    "the first row of the file is a record of the table",
                    (
                        "the columns are named column_1, column_2 and so "
                        "on, every row of the file is described, and no "
                        "text of the first row is published anywhere"
                    ),
                ),
                Choice(
                    ANSWER_FIRST_ROW_NAMES,
                    "the first row of the file holds the column names",
                    (
                        "the columns are named as that row names them, "
                        "which publishes its text in the description, in "
                        "the summary, in the twin and in the quality "
                        "report, and the table is described without it"
                    ),
                ),
            ],
            ANSWER_FIRST_ROW_DATA,
        )
    ]


def _delimiter_questions(tied: "tuple[str, ...]") -> "list[Question]":
    """Which delimiter a file that reads equally well two ways is written with.

    THE QUESTION THE CELLS CANNOT ANSWER (review item CODEX-4). A file
    written `id,pair|code` over rows such as `1,2|3` is two columns
    under the comma and two different columns under the vertical bar,
    and a count of the cells that read as numbers took the bar where an
    earlier version read the comma. Neither reading is wrong about the
    bytes, so the reading taken stands -- a file this tool twinned
    before may not be refused now -- and the person is asked. What the
    question names is the delimiters, never a cell.

    AND WHAT THE ANSWER COSTS IS SAID IN THE ANSWER (plan P4-D297, the
    merge-close of 2026-09-18). The merge skeptic measured the residue
    this question leaves: on `id,measure|low|high` over 120 rows of
    `i,{100+i%4}|90|110` the vertical bar wins and the comma is recorded,
    but the source's first column holds `0`, `1`, `2` beside its comma
    while the twin's holds `100|90|110`, so a comma reader finds two
    fields per row on the source and one on the twin. Both files
    validate at nought against the description, because no published
    fact is about the losing reading. Holding the twin's cells to the
    losing delimiter's field count as well would bind every made-up cell
    of every column to a second shape, against the length and form
    censuses those cells already owe; so the cost is stated here, where
    the person is choosing, rather than paid there.
    """
    if len(tied) < 2:
        return []
    word_of = {ANSWER_DELIMITERS[word]: word for word in ANSWER_DELIMITERS}
    choices: list[Choice] = []
    for one in tied:
        choices += [
            Choice(
                word_of[one],
                f"the columns are separated by {dialect.DELIMITER_WORDS[one]}",
                (
                    f"the file is read with {dialect.DELIMITER_WORDS[one]}, "
                    f"which decides every column name and every column's "
                    f"values, and the twin is written with it -- the "
                    f"twin's own cells are made up under this reading "
                    f"alone, so a reader that splits the twin by the "
                    f"other character need not find the rows your file "
                    f"gives it"
                ),
            )
        ]
    return [
        Question(
            DELIMITER_SUBJECT,
            "",
            BECAUSE_DELIMITER_TIE,
            (
                f"every record of your file splits cleanly, into one "
                f"steady number of columns, under {len(tied)} different "
                f"delimiters -- which need not be the same number of "
                f"columns under each -- so nothing in the values can "
                f"say which one your file uses"
            ),
            choices,
            word_of[tied[0]],
        )
    ]


def _metadata_questions(
    metadata_shape: bool, declared_unseen: int = 0, units_shape: bool = False
) -> "list[Question]":
    """The question about the rows under the column names.

    One subject, asked from either side: whether the rows under the
    column names describe those columns (plan P4-D81).

    WHERE THE SHAPE WAS SEEN it is asked because synthtwin will not act
    on a resemblance -- two records as wide as the header, the second
    every cell an ImportId object -- and NOTHING is done about it
    unless the person answers, because acting on the shape unasked is
    how a person's own record became schema text (review item
    CODEX-2).

    WHERE THE PERSON DECLARED SUCH ROWS AND THE SHAPE IS NOT THERE it
    is asked for the mirror-image reason (review of landing 2b.17,
    MAJOR). `--metadata-rows 2` on an ordinary table used to take two
    records out of it and publish them verbatim as the columns'
    description -- two people's rows, exempt from the smallest group,
    written into the twin, and gone from every count -- on the
    strength of a declaration the file plainly did not bear out. The
    rows now stay in the table and the person is asked here, where the
    answer says what it will cost before it is acted on. Answering
    `metadata-rows` in this file is what makes the declaration act,
    and it is a deliberate second step rather than a typing slip.

    Guarantees: a fixed function of the arguments; opens nothing; and
    carries no value of the table -- the shape it reports is a count of
    rows and the name of a marker synthtwin itself looks for.
    """
    if declared_unseen and not metadata_shape:
        return [
            Question(
                METADATA_SUBJECT,
                "",
                BECAUSE_DECLARED_UNSEEN,
                (
                    f"you said the {declared_unseen} row(s) under your "
                    f"column names describe those columns, and what "
                    f"synthtwin looked for and did not see is the shape "
                    f"such a file usually has: rows as wide as your "
                    f"table whose second holds a marker in every cell"
                ),
                [
                    Choice(
                        ANSWER_DATA,
                        "they are records of your table, like any other row",
                        (
                            "they stay in the table, counted and described "
                            "as data, which is what this run did"
                        ),
                    ),
                    Choice(
                        ANSWER_METADATA_ROWS,
                        (
                            "they describe the columns; they are not "
                            "anybody's record"
                        ),
                        (
                            "they are taken out of the table and published "
                            "as written, like the column names, and the "
                            "twin writes them back unchanged"
                        ),
                    ),
                ],
                ANSWER_DATA,
            )
        ]
    if units_shape and not metadata_shape:
        # A UNITS ROW (lane ZOO-Y, plan P4-D517): a record of the table
        # until the person answers that it names the units (batch 4z's fix
        # round).
        return [
            Question(
                METADATA_SUBJECT,
                "",
                BECAUSE_UNITS_SHAPE,
                (
                    "the row under your column names holds a short word or "
                    "mark, and no figure on its own, in each column whose "
                    "other cells are numbers, and nothing in the others -- "
                    "the shape of a row naming each column's unit"
                ),
                [
                    Choice(
                        ANSWER_UNITS_ROW,
                        "it names the columns' units; it is not anybody's record",
                        (
                            "it is taken out of the table and published as "
                            "written, like the column names, and the twin "
                            "writes it back unchanged under them"
                        ),
                    ),
                    Choice(
                        ANSWER_DATA,
                        "it is a record of your table, like any other row",
                        (
                            "it is counted and described as data, its words "
                            "among each column's other values, which is "
                            "what this run did"
                        ),
                    ),
                ],
                ANSWER_DATA,
            )
        ]
    if not metadata_shape:
        return []
    return [
        Question(
            METADATA_SUBJECT,
            "",
            BECAUSE_EXPORT_SHAPE,
            (
                "the two rows under your column names are each as wide as "
                "the table, and every cell of the second is an ImportId "
                "marker -- the shape some survey tools write to describe "
                "their columns"
            ),
            [
                Choice(
                    ANSWER_DATA,
                    "they are records of your table, like any other row",
                    (
                        "both rows are counted and described as data, and "
                        "the twin holds a made-up row in each one's place"
                    ),
                ),
                Choice(
                    ANSWER_METADATA_ROWS,
                    "they describe the columns; they are not anybody's record",
                    (
                        "both rows are taken out of the table and published "
                        "as written, like the column names, and the twin "
                        "writes them back unchanged"
                    ),
                ),
            ],
            ANSWER_DATA,
        )
    ]


def _joining_mark(values: "list[str]") -> str:
    """The one mark every cell of a joined-looking column splits on."""
    for separator in taxonomy.JOINED_SEPARATORS:
        parts = 0
        for value in values:
            split = taxonomy.splits_into_numbers(value, separator)
            if split is None:
                parts = 0
                break
            if parts and len(split) != parts:
                parts = 0
                break
            parts = len(split)
        if parts >= 2:
            return separator
    return ""


def _sayable(count: int, population: int, floor: int) -> str:
    """A count of cells, or the word for one the floor will not name.

    THE DISCLOSURE FLOOR REACHES THE SHAPE TOO (review round 1 of
    landing L17a, item 2). At a smallest-group size of eleven, a column
    of one `001` beside 299 ordinary numbers said "1 of them carry a
    leading zero" -- a count of one, on a surface the plan holds to
    naming no count below the floor, reaching the prompt and, once the
    file lands, a document that travels.

    "Some" is not a count. That a column carries padding at all is a
    fact about how it was written, which is what the question is about;
    HOW MANY carry it is a count of a group, and a group smaller than
    the floor is not named here any more than anywhere else.

    AND THE COMPLEMENT IS A GROUP TOO -- the whole of the shared rule
    `parsing.census_nameable`, asked here as every other surface asks it
    (plan P4-D273, the repair of the extra review round of 2026-09-18).
    The floor alone reads the count and not what is left beside it, and
    the description that stands next to this file absorbs a spelling
    below the line into the column's commonest (ruling 6 of 2026-09-17).
    **Measured** at a floor of eleven, on 399 values `00001` to `00399`
    and one `12345`: the description published `numeric_styles
    {"leading_zero": 400}`, which says every value is padded, while this
    file recounted the cells for itself and said "399 of them carry a
    leading zero" -- and 400 present cells less 399 is the one unpadded
    record, restored on the surface beside the one that hid it. The
    count is now spoken only where it AND what it leaves over reach the
    line, so the file says "some of them" and the pair says nothing.

    Guarantees: accepts the count, the cells it was counted over and the
    settings floor; returns words carrying no value of the table.
    Determinism: a fixed function of the three. Raises nothing. No I/O.
    """
    if parsing.census_nameable([count], [population], floor):
        return f"{count} of them"
    return "some of them"


def _shape_of(
    reason: str,
    present: "list[str]",
    floor: int,
    mark: str = "",
    remainder: int = 0,
) -> str:
    """What synthtwin SAW, in words carrying no value of the table.

    THE DISCLOSURE RULE OF THE QUESTIONS FILE, made into a sentence
    (amendment A-P4-58; owner ruling 2026-09-10). The file may name the
    column, the choices, and any spelling the description itself would
    publish -- a separator is one, because the joined role publishes it
    -- and no value of the table. A count of how many cells carry a
    leading zero is a count and not a value; a width is a width.

    THE FLOOR HAS NO DEFAULT (plan P4-D317). It was 1, so a caller that
    left it out would have counted at a floor of one whatever the person
    asked for; the one caller passes the settings floor.

    Guarantees: accepts a reason, the present cells and the settings
    floor; returns one sentence. Determinism: a fixed function of those.
    Raises nothing. No I/O. **No cell of the column appears in what it
    returns.**
    """
    if reason == BECAUSE_REPEATS_AND_MANY:
        # THE TWO COUNTS THE RULE WAS MEASURED ON, and nothing else: how
        # many different values the column holds and how many cells
        # they stand on. Both are counts a description publishes about
        # every column anyway (`n_distinct_folded` and `n_present`), so
        # the file carries nothing here it does not carry there -- and
        # no cell of the column reaches this sentence.
        different: "dict[str, int]" = {}
        for value in present:
            different[parsing.folded(value)] = 1
        # ON AVERAGE, AND THE WORD IS LOAD-BEARING (review of stage 3,
        # floor item 4). This said "so each one stands on more than
        # one row", which was true of route two while route two demanded
        # it of every value -- and one subject with a single visit
        # silenced the whole question for exactly that reason. The rule
        # is now the average on both routes, so a register of twelve
        # subjects one of whom has one visit IS asked about, and the
        # sentence that says what was seen may not claim of that column
        # something the column does not do.
        return (
            f"{len(different)} different value(s) over {len(present)} "
            f"cell(s), so they stand on more than one row each on average"
        )
    if reason == BECAUSE_EACH_ON_ONE_ROW:
        # Lane HX5's words (plan P4-D436): the shape, and no count.
        return _each_on_one_row_said(present)
    if reason == BECAUSE_FIGURES_JOINED_BY_POINTS:
        # Q-ID's words (plan P4-D419's ZR.2): the shape, and a made-up
        # example that is no cell (plan P4-D428).
        uids = _uid_cells(present)
        if len(set(uids)) == len(uids):
            return (
                "every value is different, and written as whole numbers "
                "joined by points, as the made-up 1.2.840.1 is"
            )
        return (
            "every value is written as whole numbers joined by points, as "
            "the made-up 1.2.840.1 is, and the values repeat on several rows"
        )
    if reason == BECAUSE_PADDED:
        padded = 0
        for value in present:
            if len(value) > 1 and value[0] == "0":
                padded = padded + 1
        return (
            f"every value is written in figures alone, and "
            f"{_sayable(padded, len(present), floor)} carry a leading zero"
        )
    if reason == BECAUSE_FIXED_WIDTH:
        # A COMPREHENSION RATHER THAN `add` (plan D6.2). The offline
        # audit reads the source and accepts no method call on a
        # value it cannot trace to an allowlisted API, which a local
        # set is not; `why_worth_asking` builds its widths the same
        # way one screen above.
        widths = {len(value) for value in present}
        only = 0
        for width in sorted(widths):
            only = width
        return (
            f"every value is written in figures alone, all {only} "
            f"characters wide"
        )
    if reason == BECAUSE_GROUPED_FIXED_WIDTH:
        # THE WIDTH IN FIGURES, NOT IN CHARACTERS: the mark between the
        # groups is not a figure, and "eleven characters" would name a
        # width no identifier has.
        counted: "list[int]" = []
        for value in present:
            figures = _grouped_figures(value)
            counted += [len(value) if figures is None else len(figures)]
        only = 0
        for width in sorted(counted):
            only = width
        return (
            f"every value is written in figures, grouped in threes, all "
            f"{only} figures long"
        )
    if reason == BECAUSE_TWELVE_HOUR:
        # WHAT BOTH CLOCKS WRITE, and no count: the shape alone is why.
        # ``remainder`` is the column's count of cells it did not read,
        # named under the floor as every count here is; where there are
        # some, the sentence is about the cells it read and not "every
        # value" (the T1 review's item 10).
        if remainder > 0:
            return (
                f"every time of day it reads has its hour from 1 to 12, "
                f"with no AM or PM, which a 24-hour clock and a 12-hour "
                f"clock both write, and "
                f"{_sayable(remainder, len(present), floor)} write no time "
                f"of day it reads"
            )
        return (
            "every value writes a time of day whose hour is from 1 to 12, "
            "with no AM or PM, which a 24-hour clock and a 12-hour clock "
            "both write"
        )
    if reason == BECAUSE_FEW_CLOCK_TIMES:
        # HOW MANY DIFFERENT TIMES, which the description publishes as
        # `n_distinct_folded`, and the line every time inside the range
        # reaches (`_times_each_shared`), a setting; nothing else.
        times: "dict[str, int]" = {}
        for value in present:
            times[parsing.folded(value)] = 1
        return (
            f"its values are times of day, every one inside its range written "
            f"by at least {parsing.census_floor(floor)} rows, and the column "
            f"holds only {len(times)} different value(s) over {len(present)} "
            f"cell(s), which a list of labels written as times also holds"
        )
    if reason == BECAUSE_COMMA:
        if parsing.decimal_comma_inferred(present) == parsing.COMMA_TWO_PICKS:
            return (
                "every value with a comma is two whole numbers with the "
                "comma between them, which is how a number is written with "
                "a comma for its decimal point and also how two choices "
                "picked from one list of codes are written"
            )
        return (
            "every value with a comma is one figure, the comma and one "
            "figure, which is how a number is written with a comma for its "
            "decimal point and also how two choices of a short list are "
            "written"
        )
    if reason == BECAUSE_COMMA_THOUSANDS:
        return (
            "every value with a comma has exactly three figures after it, "
            "and every value without one is below a thousand, which is also "
            "how numbers are written with a comma for their decimal point"
        )
    if reason == BECAUSE_POINT_THOUSANDS:
        return (
            "every value with a point has exactly three figures after it, "
            "and every value without one is below a thousand, which is "
            "also how numbers are written with a point between their "
            "thousands"
        )
    if reason == BECAUSE_JOINED:
        # ``mark`` is the separator a joined column publishes, spaces and
        # all; ``remainder`` its count of cells that are not such a pair,
        # named under the floor as every count here is.
        if not mark:
            mark = _joining_mark(present)
        if remainder > 0:
            return (
                f"values are two or more numbers with '{mark}' between "
                f"them, and {_sayable(remainder, len(present), floor)} "
                f"are not"
            )
        return (
            f"every value is two or more numbers with '{mark}' between "
            f"them"
        )
    if reason == BECAUSE_TWO_FIGURE_YEARS:
        # THE SHAPE AND NOTHING ELSE: no count of where the years fall,
        # since the latest or the earliest of them is a value of one row.
        return (
            "every date writes its year with two figures, which do not say "
            "which century it is in"
        )
    # -- 3b.R2c (P4-D383): question Q6. ``mark`` is the reading's own example
    # -- a made-up instant written in it, never a cell -- and ``remainder``
    # the cells it reads, named under the floor as every count here is.
    if reason == BECAUSE_MOSTLY_DATES:
        return (
            f"{_sayable(remainder, len(present), floor)} read as dates written "
            f"like {mark}, and the rest are written another way"
        )
    if reason == BECAUSE_DAYS_OF_THE_YEAR:
        return (
            f"the values are a four-figure year and three figures, as in "
            f"{mark}, which a date written as the year and its day of the "
            f"year is, and so are accession and record numbers"
        )
    if reason == BECAUSE_DATES_LIKE_CODES:
        # THE VALUES THE LAYOUT READS, AT THE LAYOUT'S OWN WIDTH (skeptic 1
        # of landing R2a, item 5). A column read on the date rule's line
        # holds cells the layout does not read: "every one reads as a
        # date" was said of room-bed codes that read 996 of 1,000, and the
        # widest cell of an HL7 column of 14 figures, seven of which wore
        # an offset, was named as all of them, 19. ``remainder`` carries
        # the run's own width.
        if mark == "-":
            return (
                "the values that read as dates are three numbers joined by "
                "'-', the last of two figures, each read as a date with a "
                "two-figure year; codes are written the same way"
            )
        if mark == ".":
            return (
                "the values that read as dates are three numbers joined by "
                "'.', the first two of one or two figures and the last of "
                "four, each read as a date; version numbers and codes are "
                "written the same way"
            )
        if mark == "?" or mark == "+":
            # ...AND A RUN SOME OF WHOSE CELLS END IN WHAT IS READ AS AN
            # OFFSET (skeptic 2 of landing R2a, item 3), OR EVERY ONE OF
            # THEM (the Codex review of landing R2a, item 3): the suffix an
            # identifier carries is the reading the question puts to the
            # person, so the sentence names it, and says of how many cells
            # only what the layout says -- some, where it is one some cells
            # omit, or each.
            which = "some of them" if mark == "?" else "each of them"
            return (
                f"the values that read as dates are written in figures, "
                f"{remainder} characters wide, {which} followed by what "
                f"is read as an offset from UTC, each read as a date and "
                f"time written without marks; identifiers that end in a "
                f"suffix are written the same way"
            )
        return (
            f"the values that read as dates are written in figures alone, "
            f"{remainder} characters wide, each read as a date and time "
            f"written without marks; identifiers are written the same way"
        )
    if reason == BECAUSE_UNIT:
        # The words P4-D419's ZR.2 fixes, a made-up example and no value.
        # It claims no more than the trigger reads (Codex's review of lane
        # UN-1a, item 7): a cell such as `see note` may stand beside the
        # numbers, and the answer `measurement` leaves it out of them.
        return (
            "its values are written as a number beside a word or mark, "
            "as the made-up `72 kg` is (any value written otherwise is "
            "left out of the numbers if they are read as amounts); is it "
            "an amount in that unit, a code, or labels to keep as written?"
        )
    return "this column could be read more than one way"


def _century_choices(
    role: str, floor: int, coded: bool = False, dated: bool = False
) -> "list[Choice]":
    """Question Q5's four answers, each named by its years (landing R2a).

    The first is the reading that stands where nobody answers, the POSIX
    window; each other is `--century COLUMN=YEAR` with its first year.
    ``coded`` is a column read as dates only once its codes are answered
    `missing` (the Codex review of landing R2a, item 5), and ``dated`` one
    read as dates only once question Q6 is answered `dates` (the Codex
    review of landing R2c, item 7); every choice says so: what it
    publishes now is not dates.
    """
    once = ""
    if coded:
        once = "once its codes are answered 'missing', "
    elif dated:
        once = "once it is answered 'dates', "

    def windowed(first: int) -> str:
        """What a description publishes with the years read from ``first``."""
        return (
            f"{once}{_clock_publishes(floor, role)}, with every two-figure "
            f"year read as one of {first} to {first + 99}, and the twin "
            f"writes its dates the same way"
        )

    kept = f"{once}{_clock_publishes(floor, role)}"
    if not once:
        kept = f"what it publishes now: {_clock_publishes(floor, role)}"
    return [
        Choice(
            ANSWER_CENTURY_POSIX,
            "the years lie in 1969 to 2068 -- 24 is 2024 and 75 is 1975",
            f"{kept}, with 00 to 68 read as 2000 to 2068 and 69 to 99 as "
            f"1969 to 1999",
        ),
        Choice(
            ANSWER_CENTURY_1930,
            "the years lie in 1930 to 2029 -- 24 is 2024 and 45 is 1945",
            windowed(1930),
        ),
        Choice(
            ANSWER_CENTURY_1940,
            "the years lie in 1940 to 2039 -- 35 is 2035 and 45 is 1945",
            windowed(1940),
        ),
        Choice(
            ANSWER_CENTURY_1900,
            "the years lie in 1900 to 1999 -- 24 is 1924 and 75 is 1975",
            windowed(1900),
        ),
    ]


def century_questions(
    document: "dict[str, object]",
    answered: "tuple[str, ...]" = (),
    also: "tuple[str, ...]" = (),
    dated: "tuple[str, ...]" = (),
) -> "list[Question]":
    """Question Q5, of every column of dates whose years are two figures.

    ASKED OF EVERY SUCH COLUMN (landing R2a; the R2 design skeptic, m5):
    the windows disagree about 00 to 29 as well as about 30 to 68, so no
    test of where the years fall settles that two answers would read the
    column alike, and a birth date of 1925 written `25` is read as 2025 by
    the default. Asked of a column read under a two-figure member or a
    layout with a two-figure year, unless its century was declared or
    answered (``answered``). A question left open keeps 1969 to 2068.

    AND OF A COLUMN THE CODES QUESTION WOULD READ SO (the Codex review of
    landing R2a, item 5): ``also`` names the columns of dates beside a few
    codes whose answer `missing` reads them with a two-figure year
    (`DateCodesSeen.century`), each read as labels until then, so its
    block names no such format. 970 births of 1931 to 1933 written
    `01JAN31` beside 30 `UNK` were asked about the code alone, and the run
    answering it read them as 2031 to 2033 and only then asked their
    century: a second round to read one column right. They are asked in
    the same file now, as the day-or-month question already was, each
    choice saying it holds once the codes are answered `missing`.

    AND OF A COLUMN QUESTION Q6 WOULD READ SO (``dated``, from
    `DateColumnsSeen.century`; the Codex review of landing R2c, item 7),
    each choice saying it holds once that question is answered `dates`.

    Guarantees: a function of the three, in the table's own column order;
    opens nothing; no cell of any column appears in what it returns.
    """
    blocks = document["columns"]
    found: "list[Question]" = []
    if not isinstance(blocks, list):
        return found
    floor = 11
    if "settings" in document and isinstance(document["settings"], dict):
        given = document["settings"]["small_cell_floor"]
        if isinstance(given, int) and not isinstance(given, bool):
            floor = given
    for block in blocks:
        if not isinstance(block, dict):
            continue
        name = f"{block['name']}"
        if name in answered:
            continue
        coded = name in also
        proposed = not coded and name in dated
        if not coded and not proposed and (
            f"{block['role']}" != taxonomy.ROLE_DATETIME or "format" not in block
        ):
            continue
        if not coded and not proposed and not reads_two_figure_years(
            f"{block['format']}"
        ):
            continue
        found += [
            Question(
                name,
                taxonomy.ROLE_DATETIME,
                BECAUSE_TWO_FIGURE_YEARS,
                _shape_of(BECAUSE_TWO_FIGURE_YEARS, [], floor),
                _century_choices(taxonomy.ROLE_DATETIME, floor, coded, proposed),
                ANSWER_CENTURY_POSIX,
            )
        ]
    return found


# -- 3b.R2c (P4-D383) -------------------------------------------------------


def _mostly_dates_sampled(present: "list[str]") -> bool:
    """Whether the readings two samples show may read half the column, counted over every cell.

    THE CHEAP FIRST LOOK OF QUESTION Q6 (the R2 design, section 3): each
    sampled cell is asked of every named member, of the grammar's layouts
    and of the day-of-the-year layouts, and the readings that read any of
    them are the column's candidates. A column of text or numbers shows
    none, and costs these few readings and nothing more.

    THE SAMPLE NEVER DECIDES THE HALF (the Codex review of landing R2c,
    item 6). Measured on f4623cc: 500 `state-i` before 500 ISO dates put
    33 dates among the 67 evenly spaced cells, one short of half, and
    neither Q6 nor Q2 was asked, though the declared reading reads 500 of
    the 1,000 -- the half the question promises; the rows reversed, it
    was asked. So the samples name the readings only -- the evenly spaced
    cells, then as many at scattered places no period of the rows lines
    up with (`taxonomy.scattered_places`) -- and the cells ANY of them
    reads are counted over every different spelling, weighed by its rows,
    stopping once the misses pass what the half leaves room for
    (`taxonomy.declared_line`): no single reading the declaration takes
    reads more than all of them together, so a column below that line is
    one the classifier would leave as it is. Where the count reaches it,
    the classifier, asked next, decides. A reading that reads half the
    column on no sampled cell of either look is the one it can miss.
    """
    total = len(present)
    if total < 1:
        return False
    step = max(1, total // DATE_COLUMN_SAMPLE_CELLS)
    readers: "dict[str, tuple[tuple[str, str], ...] | None]" = {}
    for places in (
        list(range(0, total, step)),
        taxonomy.scattered_places(total, DATE_COLUMN_SAMPLE_CELLS),
    ):
        for place in places:
            cell = present[place]
            for member in parsing.DATE_FORMATS:
                if member not in readers and parsing.parse_datetime(cell, member) is not None:
                    readers[member] = None
            for layout in parsing.layouts_of(cell) + parsing.ask_first_layouts_of(cell):
                if layout in readers:
                    continue
                items = parsing.compiled_layout(layout)
                if items is not None and parsing.layout_reading(cell, items) is not None:
                    readers[layout] = items
    if not readers:
        return False
    need = taxonomy.declared_line(total)
    room = total - need
    read = 0
    missed = 0
    counted = _spellings_counted(present)
    for text in counted:
        rows = counted[text]
        if _read_by_one_of(text, readers):
            read = read + rows
            if read >= need:
                return True
            continue
        missed = missed + rows
        if missed > room:
            return False
    return read >= need


def _read_by_one_of(
    text: str, readers: "dict[str, tuple[tuple[str, str], ...] | None]"
) -> bool:
    """Whether one of Q6's candidate readings reads a spelling (landing R2c): a member, or a layout's items."""
    for name in readers:
        items = readers[name]
        if items is None:
            if parsing.parse_datetime(text, name) is not None:
                return True
        elif parsing.layout_reading(text, items) is not None:
            return True
    return False


def _date_column_choices(role: str, floor: int, example: str) -> "list[Choice]":
    """Question Q6's two answers (landing R2c): the questions file's alone, never the terminal's.

    A question left open keeps the reading the column has; `dates` is `--date-column`,
    and says what it costs in its own words (the R2 design skeptic's open
    call): the values written another way are left unread and the twin
    writes them as made-up text.
    """
    return [
        Choice(
            ANSWER_KEEP,
            "leave it as it is -- synthtwin does not read this column as dates",
            _publishes_under(ANSWER_KEEP, role, floor),
        ),
        Choice(
            ANSWER_DATES,
            f"dates written like {example} -- the values written another way "
            f"are left unread, and the twin writes them as made-up text, so "
            f"code that reads their own spelling would not run on the twin",
            f"{_clock_publishes(floor, taxonomy.ROLE_DATETIME)}, and how many "
            f"values were left unread",
        ),
    ]


@dataclasses.dataclass(frozen=True)
class DateColumnsSeen:
    """What one pass of question Q6 over a table's columns found (landing R2c).

    `questions` are the Q6 questions to put. THE COLUMNS EACH ANSWER
    `dates` WOULD READ SO, for the same file's other date questions (the
    Codex review of landing R2c, item 7), as `DateCodesSeen` holds them
    for the codes question: `day_or_month`, those whose proposed reading
    is the month-first member of a slashed pair or a month-first layout
    and whose cells read both ways, for question Q1; and `century`, the
    names of those whose proposed reading takes a two-figure year, for
    question Q5.
    """

    questions: "tuple[Question, ...]" = ()
    day_or_month: "tuple[DayOrMonth, ...]" = ()
    century: "tuple[str, ...]" = ()


def date_column_questions(
    document: "dict[str, object]",
    table_columns: "list[list[str]]",
    settings: taxonomy.Settings,
    already: "list[str]",
    split: "SplitColumns | None" = None,
    decimal_commas: "tuple[str, ...]" = (),
    stored_as: "tuple[str, ...]" = (),
) -> "list[Question]":
    """The Q6 questions `date_columns_seen` finds, as a list."""
    return list(
        date_columns_seen(
            document,
            table_columns,
            settings,
            already,
            split,
            decimal_commas,
            stored_as,
        ).questions
    )


def date_columns_seen(
    document: "dict[str, object]",
    table_columns: "list[list[str]]",
    settings: taxonomy.Settings,
    already: "list[str]",
    split: "SplitColumns | None" = None,
    decimal_commas: "tuple[str, ...]" = (),
    stored_as: "tuple[str, ...]" = (),
) -> DateColumnsSeen:
    """Question Q6, of every column whose cells cannot settle whether it holds dates (landing R2c).

    THE R2 DESIGN, SECTION 3, AND ITS SKEPTIC'S M6. Asked of a column not
    read as dates or times, nobody declared, where one reading reads half
    its cells or more -- first by the readings two samples of
    `DATE_COLUMN_SAMPLE_CELLS` cells show, counted over every cell
    (`_mostly_dates_sampled`), then by the classifier itself under the declaration
    (`taxonomy.role_read`), which is what the answer `dates` promises: a
    member or a layout reading at least half of them but not the line, or
    a layout of the day of the year, which no column is read under
    undeclared. A column of dates beside a few repeated codes is R1's
    question Q2, not this one: R1's own trigger (`date_codes_of`) is
    asked first, and where it fires Q6 is not put.

    The answers: a question left open keeps the reading the column has; `dates` is
    `--date-column`, and says what it costs -- the cells the reading does
    not read are written in the twin as made-up text, so code that reads
    their own spelling would not run on it.

    AND IT STANDS BESIDE THE COLUMN'S OTHER DATE QUESTIONS (the Codex
    review of landing R2c, item 7). The reading the answer would take is
    handed to Q1 and Q5 in the same file, as the codes question hands its
    own (`DateColumnsSeen`). Measured on f4623cc: 700 births of 1931 to
    1933 written `DDMONYY` beside 300 different words were asked Q6
    alone, and the run answering `dates` read them as 2031 to 2033 before
    the century was ever asked; 700 dates whose days are all twelve or
    less were read month first with no Q1.

    Guarantees: a fixed function of the arguments, in the table's own
    column order; opens nothing; no cell of any column appears in what it
    returns.
    """
    seen = date_columns_seen_in_a_walk(
        document, table_columns, settings, already, split, decimal_commas,
        stored_as, True,
    )
    if seen is None:
        raise ValueError("synthtwin internal check: Q6 refused to describe")
    return seen


# The evidence of a column of dates the count in rows held (contract NF130).
_HELD_IN_ROWS = taxonomy.rendered(taxonomy.EVIDENCE_HELD_IN_ROWS, ())


def date_columns_seen_in_a_walk(
    document: "dict[str, object]",
    table_columns: "list[list[str]]",
    settings: taxonomy.Settings,
    already: "list[str]",
    split: "SplitColumns | None",
    decimal_commas: "tuple[str, ...]",
    stored_as: "tuple[str, ...]",
    describes: bool,
) -> "DateColumnsSeen | None":
    """`date_columns_seen`, or None where ``describes`` is False and a column would be described.

    A COLUMN IS DESCRIBED BESIDE ITS OWN GROUP OF COLUMNS, NEVER BESIDE A
    WALK (lane H3's second repair, plan P4-D423): asked of a walk of
    groups (`reading.column_walks`), which holds up to
    `reading.WALK_BYTES` of cells for steps that describe nothing, Q6's
    reading of a candidate under the declaration (`taxonomy.role_read`)
    held a describe's bytes beside the whole walk. Asked so, it answers
    None at the first column it would describe, and the caller asks the
    group again alone (`profile._by_groups`). Guarantees: otherwise
    `date_columns_seen`'s.
    """
    blocks = document["columns"]
    found: "list[Question]" = []
    order: "list[DayOrMonth]" = []
    centuries: "list[str]" = []
    if not isinstance(blocks, list):
        return DateColumnsSeen()
    position = 0
    for block in blocks:
        position = position + 1
        if not isinstance(block, dict) or position > len(table_columns):
            continue
        name = f"{block['name']}"
        role = f"{block['role']}"
        if name in already or name in settings.forced_date_columns:
            continue
        if role in (
            taxonomy.ROLE_DATETIME, taxonomy.ROLE_CLOCK, taxonomy.ROLE_EMPTY
        ):
            continue
        # A COLUMN OF DATES THE COUNT IN ROWS HELD (plan P4-D433, repair
        # round 1 of lane PS2, its skeptic's item 3) was read as dates and
        # held because too few rows hold them: no answer to Q6 would
        # publish one, so it is not asked.
        evidence = (
            block["detection_evidence"] if "detection_evidence" in block else ""
        )
        if evidence == _HELD_IN_ROWS:
            continue
        cells = table_columns[position - 1]
        if (
            split is not None
            and position - 1 in split.present
            and split.cells[position - 1] is cells
            and split.settings == settings
        ):
            present = split.present[position - 1]
        else:
            present, _absent = taxonomy.split_missing(cells, settings)
        if not _mostly_dates_sampled(present):
            continue
        # R1's own trigger, as the codes stand whatever was kept: a column
        # asked Q2, or answered `real-value` there, is Q2's.
        if date_codes_of(present, settings, len(cells), counting_kept=True) is not None:
            continue
        if not describes:
            return None
        declared = dataclasses.replace(
            settings,
            forced_date_columns=tuple(sorted(settings.forced_date_columns + (name,))),
        )
        storage = stored_as[position - 1] if position - 1 < len(stored_as) else ""
        try:
            answered, reading, n_read, held = taxonomy.role_read(
                name, cells, declared, name in decimal_commas, storage
            )
        except ValueError:
            continue
        if answered != taxonomy.ROLE_DATETIME or not reading or held < 1:
            continue
        floor = settings.small_cell_floor
        example = parsing.format_example(reading)
        if parsing.is_layout_name(reading) and parsing.layout_asks_first(reading):
            reason = BECAUSE_DAYS_OF_THE_YEAR
        else:
            reason = BECAUSE_MOSTLY_DATES
        dated_said = _shape_of(reason, present, floor, example, n_read)
        dated_choices = _date_column_choices(role, floor, example)
        # ONE QUESTION, NOT TWO (lane HX5, plan P4-D436; Codex's review,
        # item 3): where lane HX5's rule reaches the column too, this
        # question takes its place, saying its shape and offering its
        # `identifier`, and holds the column until answered
        # (`unanswered_identities`); HX5's own is not put
        # (`without_merged_questions`).
        comma = name in decimal_commas
        if _whole_numbers_each_on_one_row(present, role, comma, name):
            dated_said = f"{_each_on_one_row_said(present, comma, name, role)}; and {dated_said}"
            dated_choices += [_each_on_one_row_identifier_choice(role, floor)]
        found += [
            Question(name, role, reason, dated_said, dated_choices, ANSWER_KEEP)
        ]
        # ...and the reading it proposes, for Q1 and Q5 in the same file.
        if reading in _MONTH_FIRST_MEMBERS or _month_first_layout(reading):
            either = day_or_month_seen(present, reading)
            if either is not None:
                order += [DayOrMonth(name, either.months, either.days)]
        if reads_two_figure_years(reading):
            centuries += [name]
    return DateColumnsSeen(tuple(found), tuple(order), tuple(centuries))


def reads_two_figure_years(format_name: str) -> bool:
    """Whether a reading takes a two-figure year in the POSIX window: Q5's subject.

    A two-figure member, or a layout whose year is `{YY}`; a layout read in
    a window the person chose (`{YY1930}`) has had its question answered.
    Guarantees: a function of the name. Raises TypeError for anything that
    is not text. No I/O of any kind.
    """
    if not isinstance(format_name, str):
        raise TypeError("a format reached the question as something else")
    return format_name in parsing.TWO_FIGURE_MEMBERS or (
        parsing.layout_two_figure_year(format_name)
        == parsing.CENTURY_DEFAULT_FIRST_YEAR
    )


def _layout_question(
    block: "dict[str, object]", present: "list[str]", floor: int
) -> "Question | None":
    """Whether a column read under a layout nothing in its cells can tell from a code holds dates.

    THE LOW-EVIDENCE LAYOUTS (landing R2a; the R2 design skeptic, m4, under
    the owner's rule of the evening of 2026-10-01: infer, and ask where the
    data cannot settle it). Three numbers on `-` with a two-figure year --
    `9-14-29` is a unit, a room and a bed as readily as a day -- three on
    `.` with a four-figure year, a version's spelling (skeptic 1 of landing
    R2a, item 3), and a run of 12 or 14 figures, which an order number or
    an identifier with a date inside writes alike
    (`parsing.layout_low_evidence`). Such a column is
    READ AS DATES, which is what its cells say, and the question offers the
    two other readings; a question left open keeps the dates. For a run this is the
    fixed-width question a column of figures is asked, with the dates
    answer standing first because it is the reading taken.

    AND A RUN WHOSE OFFSET A FEW CELLS CARRY, NONE OF THEM NAMED (skeptic 2
    of landing R2a, item 3). A run ending in an offset some cells omit
    (`{+HHMM?}`, `{+HH:MM?}`, `{+HH?}`, a zulu word) whose census of
    offsets names `(none)` alone is asked as the bare run is, at the run's
    own width: 1,000 fourteen-figure identifiers, eight ending `-0001` to
    `-0008`, read under `{+HHMM?}` and were asked nothing, where the bare
    run had been asked, and twelve-figure ones ending `-01` or `-02` the
    same. An offset the census names marks a column of stamps, and it is
    not asked.

    AND A RUN EVERY CELL OF WHICH CARRIES ONE, NONE OF THEM NAMED (the
    Codex review of landing R2a, item 3). The suffix needs no cell without
    it: 1,000 accession numbers, a run of 14 figures with one of a hundred
    suffixes `-0000` to `-0139` on ten cells each, read under `{+HHMM}`
    with every offset in one pool, `{"(withheld)": 1000}`, and were asked
    nothing, where the bare run is asked. So the rule is a census that
    names no offset -- `(none)` alone, or the pool alone -- after an
    offset field written straight after the run, some cells omitting it or
    none; the sentence says which.

    Guarantees: a function of the three; opens nothing; no cell of the
    column appears in what it returns.
    """
    if f"{block['role']}" != taxonomy.ROLE_DATETIME or "format" not in block:
        return None
    shown = f"{block['format']}"
    mark = parsing.layout_low_evidence(shown)
    if mark is None:
        run = parsing.layout_before_its_offset(shown)
        offsets = block["utc_offsets"] if "utc_offsets" in block else {}
        if (
            run
            and parsing.layout_low_evidence(run) == ""
            and isinstance(offsets, dict)
            and len(offsets) == 1
            and (_NO_OFFSET in offsets or parsing.MISSING_WITHHELD in offsets)
        ):
            mark = "?" if parsing.layout_offset_optional(shown) else "+"
            shown = run
    if mark is None:
        return None
    # A run's width is the layout's own, 12 or 14 figures, whatever its
    # cells beside it are, and an offset after it is no part of it.
    width = len(parsing.layout_example(shown))
    return Question(
        f"{block['name']}",
        taxonomy.ROLE_DATETIME,
        BECAUSE_DATES_LIKE_CODES,
        _shape_of(BECAUSE_DATES_LIKE_CODES, present, floor, mark, width),
        [
            Choice(
                ANSWER_KEEP,
                "leave it as it is -- synthtwin reads these cells as dates",
                _publishes_under(ANSWER_KEEP, taxonomy.ROLE_DATETIME, floor),
            ),
            Choice(
                ANSWER_CODE,
                "codes -- a coding system that writes its codes in parts "
                "or in figures",
                _publishes_under(ANSWER_CODE, taxonomy.ROLE_DATETIME, floor),
            ),
            Choice(
                ANSWER_IDENTIFIER,
                "ID numbers -- a number given to one visit, sample or patient, never shown",
                _publishes_under(ANSWER_IDENTIFIER, taxonomy.ROLE_DATETIME, floor),
            ),
        ],
        ANSWER_KEEP,
    )


# A COLUMN NAMED ON THE CHECKLIST RATHER THAN ASKED ABOUT (owner
# ruling 2026-09-10, decision D14 of the close plan). Nothing in its
# values raised a question -- an unpadded, variable-width column of
# figures is written exactly as a count is -- so no rule can find it
# and no remark can honestly single it out. What reaches it is a
# person reading one list of every column that was read as a number.
BECAUSE_LISTED = "listed"
# ...and its sibling: a column already read as codes, listed so the
# person can see the whole register in one place and correct it if the
# reading is wrong.
BECAUSE_LISTED_AS_CODES = "listed-as-codes"
# ...AND A COLUMN OF FIGURES WRITTEN AS A CODE LIST THAT THE QUESTION OF AN
# AGE OVER 89 OR OF VALUES THAT READ AS DATES NAMED FIRST (lane L, plan
# P4-D612): listed beside that question, with what was seen
# (`codes_written_in_figures`), so `code` is offered where the column's other
# question offers none (`listed_code_shaped`).
BECAUSE_LISTED_CODE_SHAPED = "listed-code-shaped"
CODE_SHAPED_SEEN = (
    "read as a measurement, so its description carries statistics over these "
    "values; its values are few whole numbers with an empty stretch among "
    "values many rows share, as a list of codes, or a code for a missing "
    "answer beside a score, is written"
)


def codes_written_in_figures(present: "list[str]", floor: int, comma: bool = False, mark: int = 0) -> bool:
    """Whether a column's present cells are few whole numbers written as a code list is (lane L, plan P4-D612).

    The values, counted in rows (`inside_text.few_values_census`): at least
    three and at most `inside_text.FEW_VALUES_MOST` different whole numbers,
    every plain number whole, and an empty stretch inside their range with
    a value at least ``floor`` rows hold on each side (`inside_text.code_shaped`).
    Measured on the public tables (lane L): a discharge code, an intensive
    care group code, a survey's answers beside their reserve codes and a
    health survey's visit categories are taken; an age, a score of
    consecutive values and a count whose empty stretches lie in its tail
    are not. A measurement recorded in even steps or beside a code for a
    missing answer is taken too, which is why this DECIDES NOTHING: it
    chooses which column is listed with what was seen, and the person's
    answer reads it. ``comma``: the column's decimal mark is a comma, as the
    description read it (declared or inferred; Codex's review of lane L, item
    5: `3,0` to `105,0` read with a point were no whole numbers). A fixed
    function of the cells. ``mark`` (above nought): every whole number from it
    up is read as it, a top code's reading (`taxonomy.TOP_CODE`), so the
    answer says nothing of the values past it. Raises nothing; no I/O.
    """
    from synthtwin import inside_text

    try:
        census = inside_text.few_values_census(present, None, floor, comma, mark=mark)
    except TypeError:
        return False
    return census is not None and inside_text.code_shaped(census, floor)


def listed_code_shaped(question: Question) -> Question:
    """A checklist entry listing a column as a measurement, put again under `BECAUSE_LISTED_CODE_SHAPED` with what was
    seen (lane L, plan P4-D612): the same column, role, answers and reading taken. A fixed function of the entry."""
    return Question(question.name, question.role, BECAUSE_LISTED_CODE_SHAPED, CODE_SHAPED_SEEN, question.choices,
                    question.taken)


# The roles whose description carries statistics over the cells. A
# column here that is really a coding system publishes an average over
# its codes, which is the hazard the checklist exists to reach.
_MEASURED_ROLES = (
    taxonomy.ROLE_COUNT,
    taxonomy.ROLE_CONTINUOUS,
    taxonomy.ROLE_UNREPRESENTABLE,
    taxonomy.ROLE_AFFIXED,
    taxonomy.ROLE_COMPOUND,
)
# The roles that publish the values themselves. A code column that
# reached one of these is already described the way its owner wants,
# and is listed only so they can say if it is not.
_LABELLED_ROLES = (
    taxonomy.ROLE_CATEGORICAL,
    taxonomy.ROLE_LONG_TAIL,
)


def _looks_like_a_code(present: "list[str]") -> bool:
    """Whether these cells are written the way a coding system writes.

    Figures with a letter, a dot or a dash among them, no spaces, and
    short. This decides NOTHING -- it chooses which columns a person is
    shown on one list, and being shown costs a line of reading where
    being missed costs the column's description.
    """
    if not present:
        return False
    for value in present:
        if not value or len(value) > 20:
            return False
        figures = False
        for mark in value:
            if "0" <= mark <= "9":
                figures = True
            elif mark not in ".-_/" and not (
                "a" <= mark <= "z" or "A" <= mark <= "Z"
            ):
                return False
        if not figures:
            return False
    return True


def checklist_for(
    document: "dict[str, object]",
    table_columns: "list[list[str]]",
    settings: taxonomy.Settings,
    already: "list[str]",
    asked: "list[Question]",
    answered: "tuple[Question, ...]" = (),
) -> "list[Question]":
    """Every column read as a number, listed once for one question.

    THE SHAPES NO RULE CAN SEE (owner ruling 2026-09-10, decision D14).
    A register of drug concept identifiers six and seven figures wide,
    a column of month codes 1 to 12, a set of case-mix codes 5, 470 and
    871 -- each is written exactly as a count is written, each is
    published with an average over its codes, and NOTHING in the values
    can tell them apart from a quantity. The rule that would find them
    was deleted in review item P1-R6-F7 for guessing, and every
    replacement measured wrong.

    So they are not guessed at and not remarked at either: they are
    LISTED, once, under one question. A person who holds the table
    reads one list and names the ones that are codes. That is the
    cheapest true thing this tool can do about a class of column no
    amount of cleverness will reach.

    ONE QUESTION AND NOT N, which is what keeps it from being a burden
    (amendment A-P4-56, point 1). Asking is for what a count cannot
    settle; it is not a way to move work onto the person. A list of
    twelve columns with one question over it is a minute's reading. A
    separate question per column is a form nobody finishes.

    Guarantees:

    - Inputs: the profile document, the table's columns as text in the
      same order, the settings that produced it, the names already
      declared, the questions already asked so no column appears
      twice, and the columns whose date codes were answered kept
      (`DateCodesSeen.answered`). Those are not listed as already read
      as codes -- the answer settled what their values are -- but one
      the answer leaves read as a measurement IS listed, because its
      description still carries statistics over its values (second
      review of lane R1, item 3: a date-key column answered
      `real-value` had lost its line).
    - Determinism: a fixed function of the arguments.
    - Errors raised: none.
    - Boundary: opens no file, prints nothing, and no cell of any
      column appears in what it returns.
    """
    blocks = document["columns"]
    if not isinstance(blocks, list):
        return []
    spoken: list[str] = []
    for question in asked:
        spoken += [question.name]
    settled: list[str] = []
    for question in answered:
        settled += [question.name]
    listed: list[Question] = []
    position = 0
    for block in blocks:
        if not isinstance(block, dict):
            position = position + 1
            continue
        name = f"{block['name']}"
        role = f"{block['role']}"
        if name in already or name in spoken:
            position = position + 1
            continue
        if position >= len(table_columns):
            position = position + 1
            continue
        present, _absent = taxonomy.split_missing(
            table_columns[position], settings
        )
        if role in _MEASURED_ROLES:
            measured = _numeric_choices(
                ANSWER_MEASUREMENT,
                role,
                settings.small_cell_floor,
            )
            # -- lane TR (P4-D473): Q-CLOCK on a measurement no question of
            # its own asks -- figures with a fraction, `074512.123456`, where
            # rule 5c's conditions hold: one more answer of the checklist's
            # entry, which holds nothing (the zoo-fix reading page's ZR.2).
            if taxonomy.clock_figures_fit(present):
                measured += [
                    _clock_figures_choice(role, settings.small_cell_floor)
                ]
            listed += [
                Question(
                    name,
                    role,
                    BECAUSE_LISTED,
                    "read as a measurement, so its description carries "
                    "statistics over these values",
                    measured,
                    ANSWER_MEASUREMENT,
                )
            ]
        elif (
            role in _LABELLED_ROLES
            and name not in settled
            and _looks_like_a_code(present)
        ):
            listed += [
                Question(
                    name,
                    role,
                    BECAUSE_LISTED_AS_CODES,
                    "already read as codes: "
                    + _publishes_under(
                        ANSWER_KEEP, role, settings.small_cell_floor
                    ),
                    _numeric_choices(
                        ANSWER_CODE, role, settings.small_cell_floor
                    ),
                    ANSWER_CODE,
                )
            ]
        position = position + 1
    return listed


# THE ROLES A COLUMN THAT NAMES PEOPLE CAN HOLD (plan P4-D340): every
# role EXCEPT the ones whose description is a distribution over the
# numbers themselves, the calendar and clock roles, and the empty one.
# A subject number is written `P00017`, `SUBJ0004` or `A-1000` and is
# read as numbers wearing an affix, or as text, or as labels; a column
# read as plain numbers, as a date or as a clock time is reached by the
# checklist question instead, which lists every column read as a
# number so that a register of codes can be named there.
#
# WHY THE NUMERIC ROLES ARE OUT, measured rather than assumed. On the
# subject design's tables a `score` of whole numbers 0 to 100 repeats
# 3 to 28 times per value and a `weight` repeats 1.6 to 5.1 times, both
# with more different values than a set of categories may hold -- so
# every bounded scale the owner named on 2026-09-22 -- a pain score of
# 0 to 10, a risk grade, a rating item, a coma scale, ages in whole
# years -- would be asked about on this rule if the role did not
# exclude it.
_PERSON_ROLES_EXCLUDED = (
    taxonomy.ROLE_EMPTY,
    taxonomy.ROLE_COUNT,
    taxonomy.ROLE_CONTINUOUS,
    taxonomy.ROLE_UNREPRESENTABLE,
    taxonomy.ROLE_COMPOUND,
    taxonomy.ROLE_JOINED,
    taxonomy.ROLE_DATETIME,
    taxonomy.ROLE_CLOCK,
)

# HOW OFTEN A VALUE HAS TO STAND ON A ROW before the column can be
# naming people: two rows per different value on average. One is a key
# with a row each, which names nobody.
PERSON_ROWS_PER_VALUE = 2


def _names_people(
    present: "list[str]", role: str, n_rows: int, settings: taxonomy.Settings
) -> bool:
    """Whether this column looks like it names the people the rows are about.

    TWO ROUTES, EITHER OF WHICH ASKS. The first was the whole rule when
    landing 3.2 was written and could not reach the case the plan cites
    as its reason for existing; the second is the repair.

    ROUTE ONE -- MANY VALUES, REPEATING (plan P4-D340).

    * Its present values REPEAT: at least `PERSON_ROWS_PER_VALUE` rows
      per different folded value, on average. A value on one row each
      names a row, not a person.
    * It holds MORE DIFFERENT VALUES THAN A SET OF CATEGORIES COULD
      HAVE HAD in a table of this many rows -- `taxonomy.
      categories_ceiling`, the line `categorical_share` and
      `categorical_ceiling` already record in every description. That
      is the line, asked rather than restated.

    ROUTE TWO -- A REGISTER OF CODES (repair of landing 3.2). Route
    one's second condition is the exact COMPLEMENT of the rule that
    makes a column `categorical` (`_categorical_ceiling` over the same
    row count), so route one can only ever fire on a column that
    publishes NO levels -- and the column the plan was written about
    publishes every one of them. 12 subjects over 1,196 rows read as
    `categorical`, and `subject_id` came back with all twelve
    identifiers beside their visit counts and no question asked. So a
    column also clears the rule when

    * its present values REPEAT, which is route one's FIRST condition
      unchanged: at least `PERSON_ROWS_PER_VALUE` rows per different
      folded value, on average; and
    * every present cell is WRITTEN AS A CODE: inside the code alphabet
      (`parsing.is_code_text`, which is the positive evidence the
      identifier rule itself asks for) and carrying both a letter and a
      figure. The letter is what keeps a bare-figure column out -- a
      binary 0/1, a group coded 1/2/3, an ordinal 0 to 10 -- and the
      figure is what keeps a column of words out, `site`, `arm`,
      `North`, `yes`/`no`. Measured: with the figure alone required, a
      0/1 column clears the rule; with both required, no column of the
      battery that is not a code does.

    ROUTE TWO'S FIRST CONDITION WAS "EVERY VALUE ON TWO ROWS OR MORE",
    AND ONE SINGLE-VISIT SUBJECT SILENCED IT (review of stage 3, floor
    finding 4). The stricter form was recorded as a measured limit and
    left standing; the review reproduced what the limit costs, which is
    the whole question going unasked on a register of twelve subjects
    where ONE of them has one visit -- a register of people, published
    identifier by identifier, that one row decides. ONE ROW MAY NOT
    SETTLE WHO THE TABLE IS ABOUT, so the condition is now route one's
    average, counted and never divided. What it still keeps out is what
    the stricter form was for: a per-row key holds as many different
    values as it has cells, so `len(present) >= 2 x len(different)` is
    false of `record`, `subject` and `visit_id` by a factor of two,
    whether or not one value of them repeats.

    WHAT ROUTE TWO ALSO REACHES, AND IS ACCEPTED (ledger K-S3-02). A
    `ward-12`-shaped label column and a register of diagnosis-like
    codes are written exactly as a subject register is written, and
    nothing in the values tells them apart. They are asked about. The
    cost of a false positive here is ONE question whose standing answer
    is `keep`, and the cost of the miss it replaces was a description
    that published twelve people's identifiers; the trade is taken
    deliberately and the count is held at its measured value in the
    ledger. Route one already asked about a 60-ward column over 500
    rows and about a repeating free-text remarks column before this
    repair, which is why the docstring that said `ward` could not
    clear this rule was wrong when it was written.

    MEASURED ON THE BATTERIES THE RULE WAS CHOSEN ON. Over the four
    realistic families of `tests/kpi_shapes.py` (twelve columns, run
    with the declarations they ship and with every declaration removed)
    and five tables of the subject design -- fixed 100x5, fixed 150x3,
    geometric 1,000, and 1 to 8 visits over 40 and over 22 subjects --
    the rule is true of the five `subject_id` columns and of nothing
    else: `dose`
    (40 different values over 400 cells) and `note` (9 over 400) are
    sets of categories, fall at route one's second condition and are
    not written as codes; `record`, `subject` and `visit_id` are
    different on every row and fall at the first condition both routes
    now share; `score`, `weight`, `amount` and both date columns are
    excluded by role.

    Guarantees: accepts the present cells, the role the column holds,
    the table's rows and the settings; returns a truth value. A fixed
    function of those. Raises nothing. No I/O, and no cell reaches
    anything it returns.
    """
    if not present:
        return False
    # ROUTE FOUR -- A KEY OF FIGURES REPEATING ON ITS PATIENTS' ROWS (plan
    # P4-D401), asked whatever its reading but dates and clock times:
    # `_a_key_of_figures_repeating` says why the numeric roles' exclusion
    # below does not cover it.
    if _route_four_puts(present, role):
        return True
    return _names_people_past_route_four(present, role, n_rows, settings)


def _route_four_puts(present: "list[str]", role: str) -> bool:
    """Whether route four of the person rule puts the person question (plan P4-D401).

    The route's whole trigger, in one place: `_names_people` asks it
    first, and `person_questions` asks it to know which questions offer
    `code` (plan P4-D420). A fixed function of the cells and the role.
    Raises nothing. No I/O, and no cell reaches what it returns.
    """
    return (
        bool(present)
        and role not in _KEY_ROLES_EXCLUDED
        and _a_key_of_figures_repeating(present)
    )


def _names_people_past_route_four(
    present: "list[str]", role: str, n_rows: int, settings: taxonomy.Settings
) -> bool:
    """Routes one, two and three of `_names_people`, route four already asked.

    Split out so `person_questions` reads route four once (plan P4-D420)
    and the rule is the same function as before. A fixed function of
    the arguments. Raises nothing. No I/O.
    """
    if not present:
        return False
    if role in _PERSON_ROLES_EXCLUDED:
        return False
    different: "dict[str, int]" = {}
    for value in present:
        key = parsing.folded(value)
        if key in different:
            different[key] = different[key] + 1
        else:
            different[key] = 1
    # COUNTED, never divided: `len(present) / len(different) >= 2` is
    # the same question as this one and asks a float to decide a
    # question about rows.
    #
    # AND IT IS THE CONDITION BOTH ROUTES SHARE (review of stage 3,
    # floor item 4). Route two asked "every different value on two
    # rows or more" until then, which one subject with a single visit
    # made false -- so one row silenced the question on a register of
    # twelve people. The two routes now differ in their SECOND condition
    # alone: many values, or every cell a code.
    if len(present) < PERSON_ROWS_PER_VALUE * len(different):
        return False
    if len(different) > taxonomy.categories_ceiling(n_rows, settings):
        return True
    # ROUTE THREE -- A REGISTER EVERY CELL OF WHICH NAMES ONE PERSON (plan
    # P4-D401): e-mail addresses, telephone or social security numbers.
    # `_TELEPHONE_AND_SOCIAL_SECURITY_LAYOUTS` says why routes one and
    # two miss it.
    return (
        _a_register_of_codes(present)
        or _a_register_naming_one_person_a_cell(present)
        or _keys_beside_words(present)
    )


# ONE ORDINARY WORD DOES NOT SILENCE ROUTE TWO (lane CODES-3, plan
# P4-D428, the orchestrator's item (d) of 2026-10-23 from push critic 13's
# MAJOR 5; the rule of lane HX4's addendum: one ordinary token must not
# defeat a hold). Route two asks a register every cell of which is a code
# of letters and figures, so `R1000` to `R1039` or `AB100` to `AB139`,
# one key a cell on 600 or 20,000 rows, is held; and ONE `OTHER` among
# them made it a column of labels publishing all 40 keys with their
# counts (measured on af69aaef: 40 of 40 keys and 599 twin cells at 600
# rows, 40 and 19,999 at 20,000). So cells may be SET ASIDE, whatever
# their share (`_set_aside_within_reach`, below), where the keys fill the
# floor's cells (`_set_aside_beside_keys`: any cell holding no figure --
# `OTHER`, `Not known.`, `Other (specify)`, `?` -- and the placeholders a
# key writes for nobody, `-1` to `-999`, a lone `0`, nines alone; skeptic
# 1, item 2: `Not known.`, `-1`, `0` and `Other (specify)` published all
# 40 keys while only words of letters were set aside), where every other
# cell is a KEY: one to three letters and then three figures or more,
# nothing else. Narrower than route two's code on purpose: a scale `A1`
# to `A9`, an ICD-10 `E11` or `E11.9`, a stage `pT1c` and a lab code are
# no such key, so a column of them beside words is not asked (measured
# over the description batteries and the health data zoo, plan P4-D428).
_KEY_LETTERS_AT_MOST = 3
_KEY_FIGURES_AT_LEAST = 3


def _set_aside_beside_keys(value: str) -> bool:
    """Whether a cell beside keys is a word or a placeholder, set aside (P4-D428).

    A cell holding no figure (`_holds_no_figure`), or a placeholder of
    figures (`_a_placeholder_beside_keys`).
    """
    return _holds_no_figure(value) or _a_placeholder_beside_keys(value)


def _a_placeholder_beside_keys(value: str) -> bool:
    """Whether a cell is a minus sign and one to three figures, a lone `0` or nines alone."""
    if _a_width_placeholder(value):
        return True
    return (
        value[:1] == "-" and 2 <= len(value) <= 4 and _is_plain_whole_number(value[1:])
    )


# WORDS ARE SET ASIDE WHATEVER THEIR SHARE (the verify of lane CODES-3's
# repair 1, finding 4, a HIPAA case; the rule of lane SH's addendum 3 for
# its reaches): `R1000` to `R1039` beside `Unknown` on two cells in five,
# a mostly missing reference column, was read as labels and published 24
# keys (360 of 600 twin cells real). So a cell holding no figure, and a
# placeholder of figures (`-1` to `-999`, a lone `0`, nines alone), is
# set aside however many there are (`-99` on two cells in five published
# 25 lettered keys, and padded keys read as a count, one in their
# percentiles and 19,801 of 20,000 twin cells real): no measurement is
# written as a lettered key, nor as padded figures most of whose
# different values a nought leads, which the padded arm asks of its
# keys. The keys left must fill at least the floor's cells (eleven, the
# floor no user lowers), so a column of words with a stray key is not
# asked.
_KEY_CELLS_AT_LEAST = parsing.DEFAULT_SMALL_CELL_FLOOR


def _beside_keys_counted(
    present: "list[str]", padded: bool
) -> "tuple[dict[str, bool], int, int, int] | None":
    """The keys, key cells, words and placeholders of a column beside words (P4-D428).

    A key is a lettered key (`_a_lettered_key`), or where ``padded`` is
    true figures alone (`_a_padded_key_cell`). None where a present cell
    is neither a key, nor a word with no figure, nor a placeholder of
    figures. A fixed function of the cells. Raises nothing. No I/O.

    AND A KEY OF ROUTE TWO'S REGISTER (lane CZ-A2's repair 2, LANE CZ-A2
    RULINGS 7 (3); the standing rule that sparse tokens never defeat a key
    hold): where ``padded`` is false, a cell the register's labelled
    branch or its beside-words branch reads (`_a_register_key`: `#MR`
    and seven figures, `MR #1000013`, a name in small letters joined to a
    record number) is a key too. One person's twenty cells written
    `UNKNOWN` or `-1` beside such numbers, one a person at 1,000 people of
    20 rows, made the register no register, and 999 record numbers were
    published as levels and written in 20,000 real twin cells; the words
    and placeholders set aside here are this rule's own
    (`_set_aside_beside_keys`).
    """
    keys: "dict[str, bool]" = {}
    counted = 0
    words = 0
    placeholders = 0
    registered: "dict[str, bool]" = {}
    held: "dict[str, bool]" = {}
    for value in present:
        if padded and _a_padded_key_cell(value):
            keys[value] = True
            counted = counted + 1
        elif not padded and _a_lettered_key(value):
            keys[parsing.folded(value)] = True
            counted = counted + 1
        elif _holds_no_figure(value):
            words = words + 1
        elif _a_placeholder_beside_keys(value):
            placeholders = placeholders + 1
        elif padded and _a_note_beside_padded_keys(value):
            words = words + 1
        else:
            if padded:
                return None
            if value not in registered:
                registered[value] = _a_register_key(value, present, held)
            if not registered[value]:
                return None
            keys[parsing.folded(value)] = True
            counted = counted + 1
    return keys, counted, words, placeholders


def _a_note_beside_padded_keys(value: str) -> bool:
    """Whether a cell beside padded keys is a note: a letter, and no run of figures as wide as a key (LANE HB RULINGS 6, item 5).

    `0001000` upward beside `seen by dr 12 in clinic` in half the cells was no
    word beside keys, so it read as numbers beside labels with no question and
    its twin held 9,998 real keys at 20,000 rows. Only the padded arm reads it,
    whose keys no measurement is written as. A LETTER IS ANY LETTER, of any
    script (Codex's review of lane HB's close round, item 2; LANE HB RULINGS
    8, item 1): a note in another script beside `0001000` upward once each
    read as numbers beside labels and its twin held 9,997 real keys at 20,000
    rows. Read without a table of letters (the offline audit carries no
    `str.isalpha`, and such a table moves between releases, as `reading`
    says): an ASCII letter, or any character outside ASCII but a mark that
    groups figures (`parsing.GROUP_MARKS`), so every letter of every script
    counts, and so does a sign outside ASCII such as a degree sign, which
    only puts the question where it might not have been (HIPAA first). A
    fixed function of the cell. Raises TypeError for a cell that is not text.
    No I/O.
    """
    if not isinstance(value, str):
        raise TypeError("a cell to ask about must be text")
    letter = False
    run = 0
    for place in range(len(value)):
        if "0" <= value[place] <= "9":
            run = run + 1
            if run >= _PADDED_KEY_WIDTH:
                return False
            continue
        run = 0
        if ("a" <= value[place] <= "z") or ("A" <= value[place] <= "Z") or (
            not value[place].isascii() and value[place] not in parsing.GROUP_MARKS
        ):
            letter = True
    return letter


def _set_aside_within_reach(
    counted: int, words: int, placeholders: int
) -> bool:
    """Whether a column beside words keeps its keys in reach (P4-D428): see the note above."""
    return words + placeholders > 0 and counted >= _KEY_CELLS_AT_LEAST


def _a_lettered_key(value: str) -> bool:
    """Whether a cell is one to three letters and then three figures or more, alone."""
    letters = 0
    while letters < len(value) and (
        ("a" <= value[letters] <= "z") or ("A" <= value[letters] <= "Z")
    ):
        letters = letters + 1
    if letters < 1 or letters > _KEY_LETTERS_AT_MOST:
        return False
    figures = value[letters:]
    return len(figures) >= _KEY_FIGURES_AT_LEAST and _is_plain_whole_number(figures)


def _keys_beside_words(present: "list[str]") -> bool:
    """Route two beside words (plan P4-D428): keys repeating, words and placeholders aside.

    Every present cell a lettered key (`_a_lettered_key`) or set aside
    (`_set_aside_beside_keys`); one set aside at least, whatever their
    share, and the floor's key cells at least (`_set_aside_within_reach`);
    the keys repeat, `PERSON_ROWS_PER_VALUE` rows a different key on
    average, routes one and two's first condition read over the keys. A column of keys alone is route two's already. A
    fixed function of the cells. Raises nothing. No I/O.
    """
    found = _beside_keys_counted(present, False)
    if found is None:
        return False
    keys, counted, words, placeholders = found
    if not keys or not _set_aside_within_reach(counted, words, placeholders):
        return False
    return counted >= PERSON_ROWS_PER_VALUE * len(keys)


# THE READINGS ROUTE FOUR IS NOT PUT TO: none at all, dates, clock times
# and joined numbers. A column of dates written as counts is asked
# question Q3 already, and one of joined numbers is no key of figures.
_KEY_ROLES_EXCLUDED = (
    taxonomy.ROLE_EMPTY,
    taxonomy.ROLE_DATETIME,
    taxonomy.ROLE_CLOCK,
    taxonomy.ROLE_JOINED,
)


def _key_figures(value: str) -> "str | None":
    """The figures of a cell written as a whole number, or None.

    Plain figures (`100001`); figures with a point and zeros after it,
    as a table export writes a whole number held as a decimal
    (`100001.0`); figures grouped in threes by one mark (`123,456,789`,
    `123 456 789`); or figures grouped in threes by points, two points
    or more (`123.456.789`), which no decimal is written as.
    """
    if not isinstance(value, str):
        raise TypeError("a cell to ask about must be text")
    if _is_plain_whole_number(value):
        return value
    point = value.find(".")
    if point > 0 and value.count(".") == 1:
        whole = value[:point]
        after = value[point + 1:]
        if (
            _is_plain_whole_number(whole)
            and after
            and after == "0" * len(after)
        ):
            return whole
    grouped = _grouped_figures(value)
    if grouped is not None:
        return grouped
    groups = value.split(".")
    if len(groups) < 3:
        return None
    if not (1 <= len(groups[0]) <= 3) or not _is_plain_whole_number(groups[0]):
        return None
    for group in groups[1:]:
        if len(group) != 3 or not _is_plain_whole_number(group):
            return None
    joined = ""
    for group in groups:
        joined = joined + group
    return joined


def _a_key_placeholder(value: str) -> bool:
    """Whether a cell is what a key writes for nobody: a minus sign and one
    to three figures, or one word of letters alone. A lone `0` is a whole
    number (`_key_figures`), so route four counts it with the keys, as one
    narrow value beside values five figures wide."""
    if value[:1] == "-" and 2 <= len(value) <= 4:
        return _is_plain_whole_number(value[1:])
    if not value:
        return False
    for character in value:
        if not (("a" <= character <= "z") or ("A" <= character <= "Z")):
            return False
    return True


def _five_figures_or_more(value: str) -> bool:
    """Whether a whole number's figures, leading zeros off, are five or more."""
    if not isinstance(value, str):
        raise TypeError("a cell to ask about must be text")
    return len(value.lstrip("0")) >= _KEY_FIGURES


def _a_key_of_figures_repeating(present: "list[str]", any_width: bool = False) -> bool:
    """Route four: a key of figures, repeating on the rows of each patient.

    PLAN P4-D401 (lane HX's verify, item 1, and its tripwire, item 1; the
    orchestrator's addendum 2 of 2026-10-17). A warehouse key -- a
    `patient_key` drawn from one to three million, a register
    crossing a power of ten, keys written with `0`, `-99` or `UNKNOWN` for
    nobody, or exported as `100001.0` -- is read as a count or a
    measurement, asked nothing but the checklist, and published as rungs,
    percentiles, mode and tail values: 42 of 44 real keys and 426 twin
    cells at 600 rows, all 44 at 20,000. Routes one and two exclude the
    numeric readings, because a bounded scale repeats too; a scale is
    never five figures wide. So a column is asked the person question
    where:

    * every present cell is a whole number in figures (`_key_figures`)
      or a placeholder (`_a_key_placeholder`), fewer than half of them
      placeholders;
    * the whole numbers REPEAT -- at least `PERSON_ROWS_PER_VALUE` rows
      per different value, routes one and two's first condition -- over
      two different values or more;
    * and more than half of the different values are five figures or
      more.

    THE CATEGORIES CEILING IS NOT ASKED. The verify's wording asked for
    more different values than a set of categories may hold, and that
    line is a tenth of the rows: 60 at 600 rows and 1,000 at 20,000, so
    the 44 patients of every measured table fall under it at both sizes
    and the route would have held none of them.

    WHAT IT ALSO REACHES, AND IS ACCEPTED (the owner's principle of
    2026-10-01: HIPAA exposure is the one threat; the orchestrator's
    addendum 2): a measurement five figures wide that repeats -- a
    platelet count per microlitre, a charge in cents -- is asked the
    person question and held until answered. Plan P4-D401 lists the
    battery columns it reaches.

    Guarantees: accepts the present cells; returns a truth value. A
    fixed function of them. Raises nothing. No I/O, and no cell reaches
    anything it returns.
    """
    if _padded_beside_words(present):
        # ...and padded keys beside words (plan P4-D428).
        return True
    keys: "dict[str, int]" = {}
    present_keys = 0
    placeholders = 0
    # EACH SPELLING READ ONCE (lane PRT-a, plan P4-D468): `_key_figures` is
    # a fixed function of the value, so the rows that write one spelling
    # share its figures, held as lane S4d bounds a memo of one answer per
    # spelling (`parsing.memo_takes`, `parsing.memo_notes`).
    figures_read: "dict[str, str | None]" = {}
    figures_noted: "dict[str, str | None]" = {}
    figures_older: "dict[str, str | None]" = {}
    answered = 0
    for value in present:
        if value in figures_read:
            answered = answered + 1
            figures = figures_read[value]
        elif value in figures_noted or value in figures_older:
            # MET AGAIN PAST THE BOUND: taken now, with its first figures.
            figures = figures_noted[value] if value in figures_noted else figures_older[value]
            figures_read[value] = figures
            answered = answered + 1
        else:
            figures = _key_figures(value)
            if parsing.memo_takes(len(figures_read), answered):
                figures_read[value] = figures
            elif parsing.memo_notes(len(figures_noted)):
                figures_noted[value] = figures
            else:
                figures_older = figures_noted
                figures_noted = {}
        if figures is None:
            if not _a_key_placeholder(value):
                return False
            placeholders = placeholders + 1
            continue
        present_keys = present_keys + 1
        if figures in keys:
            keys[figures] = keys[figures] + 1
        else:
            keys[figures] = 1
    if placeholders * 2 >= len(present) or len(keys) < 2:
        return False
    if present_keys < PERSON_ROWS_PER_VALUE * len(keys):
        return False
    if any_width:
        # ...of any width where the column's NAME says it is a key
        # (`_named_key_puts`, plan P4-D442), over MORE than two different
        # values: a column of `0` and `1` named `subject_id` is a flag, and
        # two values are no register of persons (lane HB's skeptic 1, item
        # 1 (c): P4-D341's own premise).
        return len(keys) >= NAMED_KEY_LEAST_VALUES
    wide = 0
    for figures in keys:
        if _five_figures_or_more(figures):
            wide = wide + 1
    return wide * 2 > len(keys)


# THE WORDS OF A COLUMN'S NAME THAT SAY IT IS A KEY OR AN IDENTIFIER (plan
# P4-D442, lane HB item (14); GG's skeptic 1, item 2): read whole, as lane
# SH2 reads a place's words -- the name cut into its words at every mark,
# at each capital after a small letter and before the last capital of a
# run of capitals a small letter follows (`PatientStudyKey` is
# `patient`, `study`, `key`; `PAT_KEY` is `pat`, `key`; `CSN` is `csn`)
# -- a closed list, never an ending, so `paid`, `valid`, `turkey` and
# `monkey` name no key; and one word opening with one of `KEY_OPENINGS`
# and closing with `id` or `key` (`patid`, `encounterkey`, `personid`).
# A NUMBER WORD AFTER AN OPENING NAMES A KEY TOO (lane HB's skeptic 1, item
# 3): `patient_num`, `med_rec_no`, `PERSON_NBR`, `acct_num` -- the number
# word the next word after an opening -- and `recno`, `acctnum`, one word
# joined so. `fin` (a financial number) names a key only as the name's
# LAST word, so `fin_class`, a financial class's codes, names none.
KEY_WORDS = frozenset({
    "id", "ids", "key", "keys", "identifier", "identifiers",
    "uid", "uids", "guid", "uuid", "empi", "csn",
})
KEY_LAST_WORDS = frozenset({"fin"})
NUMBER_WORDS = ("num", "number", "no", "nbr", "nr")
# The fewest different values a column named as a key is asked over.
NAMED_KEY_LEAST_VALUES = 3
KEY_OPENINGS = (
    "patient", "pat", "person", "member", "subject", "subj", "durable",
    "encounter", "enc", "visit", "record", "rec", "account", "acct",
    "admission", "adm", "episode", "case", "specimen", "accession",
    "order", "study", "sample", "client", "resident", "beneficiary", "fin",
)
KEY_CLOSINGS = ("id", "key")


def key_name_words(name: str) -> "list[str]":
    """A column's name cut into its words, in small letters (plan P4-D442).

    Cut at every character that is not an ASCII letter, before each
    capital that follows a small letter, and before the last capital of
    a run of capitals that a small letter follows. A fixed function of
    the name. Raises TypeError for a name that is not text. No I/O.
    """
    if not isinstance(name, str):
        raise TypeError("a column's name must be text")
    words: "list[str]" = []
    word = ""
    for place in range(len(name)):
        character = name[place]
        before = name[place - 1] if place > 0 else ""
        after = name[place + 1] if place + 1 < len(name) else ""
        letter = "a" <= character <= "z" or "A" <= character <= "Z"
        capital = "A" <= character <= "Z"
        if not letter:
            if word:
                words += [word]
            word = ""
            continue
        if word and capital and (
            "a" <= before <= "z"
            or (
                "A" <= before <= "Z"
                and "a" <= after <= "z"
                and not _closes_a_plural(name, place)
            )
        ):
            words += [word]
            word = ""
        # ...in small letters, an ASCII capital read one place down.
        word = word + (chr(ord(character) + 32) if capital else character)
    if word:
        words += [word]
    return words


def _closes_a_plural(name: str, place: int) -> bool:
    """Whether the capital at ``place`` closes a run of capitals made plural by one small `s` (plan P4-D442).

    AN ACRONYM'S PLURAL IS ONE WORD (Codex's review of lane HB, item 2):
    `patient_IDs` was cut `patient`, `i`, `ds`, so no word named a key and
    sixty keys `10` to `69` were printed with all 1,200 twin cells real,
    where `patient_ID` was held. The capital is not cut from the run before
    it where the one small letter after it is `s` and no small letter
    follows that `s` (`IDs`, `UIDs`, `IDsList`). A fixed function of the
    two. Raises nothing. No I/O.
    """
    if place + 1 >= len(name) or name[place + 1] != "s":
        return False
    following = name[place + 2] if place + 2 < len(name) else ""
    return not "a" <= following <= "z"


def _a_key_word(word: str) -> bool:
    """Whether one word of a name is one of `KEY_WORDS` or its plural in `s` (`csns`, `uuids`; plan P4-D442)."""
    if word in KEY_WORDS:
        return True
    last = len(word) - 1
    return last > 0 and word[last] == "s" and word[:last] in KEY_WORDS


def named_as_a_key(name: str) -> bool:
    """Whether a column's name says it is a key or an identifier (plan P4-D442).

    A word of the name (`key_name_words`) is one of `KEY_WORDS` or its
    plural (`_a_key_word`), or one of `KEY_LAST_WORDS` as the name's last word, or opens with one of
    `KEY_OPENINGS` and closes with one of `KEY_CLOSINGS` or `NUMBER_WORDS`
    and nothing between (`patid`, `personkey`, `recno`), or is one of
    `KEY_OPENINGS` with one of `NUMBER_WORDS` the next word (`patient_num`,
    `med_rec_no`), or is a key of a thing a value may name -- a device, a
    plan, a policy, a household, a licence -- joined to a key word or with
    a number's word next (`deviceid`, `policyno`, `device_no`:
    `taxonomy.a_key_of_what_a_value_may_name`; lane FIX-A, the second
    release review's item 1). A fixed function of the name. Raises
    TypeError for a name that is not text. No I/O.
    """
    words = key_name_words(name)
    for place in range(len(words)):
        word = words[place]
        if _a_key_word(word):
            return True
        if word in KEY_LAST_WORDS and place == len(words) - 1:
            return True
        following = words[place + 1] if place + 1 < len(words) else ""
        for opening in KEY_OPENINGS:
            if word == opening and following in NUMBER_WORDS:
                return True
            for closing in KEY_CLOSINGS + NUMBER_WORDS:
                if word == opening + closing:
                    return True
        if taxonomy.a_key_of_what_a_value_may_name(word, following):
            return True
    return False


# KEYS BETWEEN COMMAS (plan P4-D442, lane HB's repair; skeptic 1, item 2).
# A column of record numbers written as lists -- `1000123,1000456` -- reads
# as free text or as labels, and the free-text walk fills a cell of figures
# from the bottom of its room upward (`1000000`, `1000001`, ...), so a
# register numbered from there is written back key for key: 4,008 real key
# tokens in the twin and 3,265 twin cells equal to a real cell at 20,000
# rows, on lane HB's base and on the merged line alike (lane HX4's hold, P4-D424,
# does not reach it). A key between commas is letters (at most three) then
# five figures or more, or letters then four figures or more.
_LIST_KEY_LETTERS_AT_MOST = 3
_LIST_KEY_FIGURES = 5
_LIST_KEY_FIGURES_AFTER_LETTERS = 4
_LISTED_ROLES = (taxonomy.ROLE_TEXT, taxonomy.ROLE_LONG_TAIL, taxonomy.ROLE_CATEGORICAL)


def _a_list_key(token: str) -> bool:
    """Whether one token between commas is a record number's (plan P4-D442): letters then figures."""
    if not isinstance(token, str):
        raise TypeError("a token must be text")
    letters = 0
    while letters < len(token) and (
        "a" <= token[letters] <= "z" or "A" <= token[letters] <= "Z"
    ):
        letters = letters + 1
    figures = len(token) - letters
    if letters > _LIST_KEY_LETTERS_AT_MOST or figures < 1:
        return False
    for character in token[letters:]:
        if not "0" <= character <= "9":
            return False
    return figures >= _LIST_KEY_FIGURES or (
        letters > 0 and figures >= _LIST_KEY_FIGURES_AFTER_LETTERS
    )


def _keys_between_commas_put(present: "list[str]", role: str) -> bool:
    """Whether a column of record numbers between commas is asked the person question (plan P4-D442)."""
    return _keys_between_commas(present, role) > 0


# The opening of the person question's sentence where it was put to keys
# between commas (plan P4-D442): `unanswered_identities` holds such a column
# read as free text, as it holds Q-ID's (P4-D428).
_KEYS_BETWEEN_COMMAS_SHAPE = "record numbers between commas: "


def _spaces_trimmed(field: str) -> str:
    """A list cell's field without the spaces around it (plan P4-D442). Raises TypeError for a non-string."""
    if not isinstance(field, str):
        raise TypeError("a list field must be text")
    return field.strip(" ")


def _keys_between_commas(present: "list[str]", role: str) -> int:
    """The different keys of a column of record numbers between commas, or 0 where it is none (plan P4-D442).

    Read as free text or labels; at least one cell in ten a list (two
    tokens or more between commas); at most one cell in three holding a
    token that is no key (`_a_list_key`), so one ordinary word does not
    defeat it (the orchestrator's LANE HX4 ADDENDUM); the keys REPEAT, at
    least `PERSON_ROWS_PER_VALUE` tokens a different key, over
    `NAMED_KEY_LEAST_VALUES` different keys or more. Unanswered, the column
    is held (P4-D401) and its twin is written by the record-number walk,
    each key of a list cell kept off the real (method G9.6b, step 6 (a)).
    A fixed function of the cells and the role. Raises nothing. No I/O.
    """
    if not present or role not in _LISTED_ROLES:
        return 0
    keys: "dict[str, int]" = {}
    tokens = 0
    listed = 0
    worded = 0
    for value in present:
        fields: "list[str]" = []
        field = ""
        for character in value:
            if character == ",":
                fields += [_spaces_trimmed(field)]
                field = ""
                continue
            field = field + character
        fields += [_spaces_trimmed(field)]
        if len(fields) > 1:
            listed = listed + 1
        keyed = True
        for token in fields:
            if not _a_list_key(token):
                keyed = False
                continue
            tokens = tokens + 1
            keys[token] = (keys[token] if token in keys else 0) + 1
        if not keyed:
            worded = worded + 1
    if (
        listed * 10 >= len(present)
        and worded * 3 <= len(present)
        and len(keys) >= NAMED_KEY_LEAST_VALUES
        and tokens >= PERSON_ROWS_PER_VALUE * len(keys)
    ):
        return len(keys)
    return 0


# A COLUMN OF NAMES OF THINGS (lane FIXG1, plan P4-D602): at most this share of its different values, in tenths, may
# be values that could name a person (`profile.could_name_a_person`), and its different values read are at most
# `THINGS_SPELLINGS_READ`.
THINGS_NAMING_SHARE_TENTHS = 1
THINGS_SPELLINGS_READ = 65_536
# A KEY WRITTEN IN WORDS is no column of names of things (lane FIXG1): where at least this share, in tenths, of its
# different values read the same once their numbers and their words of fewer than `THINGS_FRAME_LETTERS` letters are
# set aside (`participant AB registry`, `participant AC registry`), the values differ by a code alone, as a person's
# key does, and the column is asked as before.
THINGS_FRAME_SHARE_TENTHS = 5
THINGS_FRAME_LETTERS = 4


def _frame_of(cell: str) -> str:
    """A value's words of `THINGS_FRAME_LETTERS` letters or more, folded, in their order: what is left of a key
    written in words once its code is set aside. Raises TypeError for a cell that is not text; no I/O."""
    from synthtwin import inside_text

    frame = ""
    for kind, written in inside_text.word_tokens(cell):
        if kind == "w" and len(written) >= THINGS_FRAME_LETTERS:
            frame = frame + " " + parsing.folded(written) if frame else parsing.folded(written)
    return frame


def _names_of_things(present: "list[str]") -> bool:
    """Whether a column's different values are names of things: nine in ten or more of them read as words that could
    name nobody, and no one layout holds half of them (lane FIXG1, plan P4-D602; round 3 of the public-data trials,
    class G9).

    "Is this the patient number?" was put to drug, operation and diagnosis
    names and to the descriptions of billing codes, because many different
    values repeating is also what a patient number does. A patient number
    is a key, a whole number, figures and marks, or a person's name; a name
    of a thing is words. A value could name a person
    (`profile.could_name_a_person`, lane FIXB1's reading of who counts as people)
    where it is a key by its shape, a whole number however written,
    figures and marks, a shape the word screen's net refuses (a telephone
    number, a date, an e-mail, a long run of figures, a street address), a
    person's name or a given name, or anything else that is not two runs of
    two letters or more; such a column, a column of codes and a column of
    persons' names are asked as before (HIPAA first). A KEY WRITTEN IN
    WORDS is asked as before too: where half or more of the different
    values share one layout once their numbers and short words are set
    aside (`_frame_of`: `participant AB registry` beside `participant AC
    registry`, `propofol 10 mg/mL emulsion` beside `propofol 20 mg/mL
    emulsion`), the values differ by a code alone, as a person's key does
    (measured: a patient keyed `participant AB registry` had been freed and
    the birth dates beside it counted in rows). Read over the different
    values (each spelling once, at most `THINGS_SPELLINGS_READ` of them, in
    the order first met), not the rows. Guarantees: a fixed function of
    the cells. Raises TypeError for a cell that is not text. No I/O.
    """
    from synthtwin import profile

    seen: "set[str]" = set()
    frames: "dict[str, int]" = {}
    naming = 0
    widest = 0
    for cell in present:
        if cell in seen:
            continue
        if len(seen) >= THINGS_SPELLINGS_READ:
            break
        seen |= {cell}
        if profile.could_name_a_person(cell):
            naming += 1
            if naming * 10 > THINGS_NAMING_SHARE_TENTHS * THINGS_SPELLINGS_READ:
                return False
        frame = _frame_of(cell)
        frames[frame] = (frames[frame] if frame in frames else 0) + 1
        widest = frames[frame] if frames[frame] > widest else widest
    return (bool(seen) and naming * 10 <= THINGS_NAMING_SHARE_TENTHS * len(seen)
            and widest * 10 < THINGS_FRAME_SHARE_TENTHS * len(seen))


def _named_key_puts(name: str, present: "list[str]", role: str) -> bool:
    """Whether a column NAMED as a key is asked the person question whatever its values' width (plan P4-D442).

    Route four (`_route_four_puts`) asks a key of figures repeating where
    most of its different values are five figures or more, because a
    bounded scale repeats too and is never so wide; sixty keys `10` to
    `69` beside `-1` (GG's skeptic 1, item 2: a `PatientStudyKey` of
    two figures) are read by value as an age would be, and printed all
    60 with 19,556 of 20,000 twin cells real at 20,000 rows. Where the
    column's NAME says it is a key (`named_as_a_key`), route four's other
    conditions are asked of any width: every present cell a whole number
    or a placeholder, fewer than half placeholders, repeating, and at least
    `NAMED_KEY_LEAST_VALUES` different values (a two-value flag named
    `subject_id` is no register). A fixed function of the arguments.
    Raises nothing. No I/O.
    """
    return (
        bool(present)
        and role not in _KEY_ROLES_EXCLUDED
        and named_as_a_key(name)
        and _a_key_of_figures_repeating(present, True)
    )


def _named_person_repeats(name: str, present: "list[str]", role: str) -> bool:
    """Whether a column whose NAME says the person, of keys some of which repeat, is asked the person question (lane ASKFIX).

    THE PATIENT COLUMN OF A TABLE WHERE MOST PATIENTS HAVE ONE ROW. Routes
    one to four ask a column whose values stand on two rows each ON AVERAGE
    (`PERSON_ROWS_PER_VALUE`), which keeps a key of one row each out. A
    hospital's encounters table holds most patients once and some many
    times: MEASURED on the public diabetes table (101,766 encounters of
    71,518 patients, 1.42 rows a patient, 16,773 patients on two rows or
    more), `patient_nbr` was put no person question, read as a count of
    things -- its percentiles, mode and tails real patient numbers -- and
    the three admission code columns its name-key route reached were taken
    as the people instead (lane PUBDATA, 2026-12-07).

    So a column is asked here where its name, read whole, says the person
    and no record of the person (`names_a_person`: `patient_nbr`,
    `PatientID`, `subject_id`, `member_no`), it is no date, clock time or
    pair of numbers (`_KEY_ROLES_EXCLUDED`), every present cell is a key --
    a whole number (`_key_figures`), or letters and figures with no space
    (`parsing.is_code_text` holding a figure) -- or a placeholder
    (`_a_key_placeholder`, fewer than half of them), it holds
    `NAMED_KEY_LEAST_VALUES` different keys or more, and ONE KEY AT LEAST
    STANDS ON TWO ROWS: whatever the average, a person's key that repeats
    is the person's column or a record of the person, and its question
    holds it until it is answered. A key of one row each is left to the
    questions that ask it (`BECAUSE_EACH_ON_ONE_ROW`).

    Guarantees: a fixed function of the three; raises TypeError for a cell
    that is not text; no I/O, and no cell reaches what it returns. Memory:
    one entry a different key.
    """
    if not present or role in _KEY_ROLES_EXCLUDED or not names_a_person(name):
        return False
    keys: "dict[str, bool]" = {}
    read: "dict[str, str]" = {}
    placeholders = 0
    repeated = False
    for value in present:
        if value in read:
            key = read[value]
        else:
            # ...the spaces around a key read as the census reads them (the final
            # review's item 11: " 1000000 " is the patient 1000000).
            text = parsing.trimmed(value)
            figures = _key_figures(text)
            if figures is not None:
                key = figures
            elif _a_key_placeholder(text):
                key = ""
            elif parsing.is_code_text(text) and any("0" <= mark <= "9" for mark in text):
                key = text
            else:
                return False
            if parsing.memo_takes(len(read), 0):
                read[value] = key
        if not key:
            placeholders = placeholders + 1
            continue
        if key in keys:
            repeated = True
        else:
            keys[key] = True
    if placeholders * 2 >= len(present):
        return False
    # ...AND NO SHORT LIST OF CODES (lane FIX-A, the release review's stats
    # item): `person_code` holding a claim's person codes 1 to 4, `PID` or
    # `member` holding a few codes, were put the person question -- left open
    # with nobody at the keyboard it held the column whole, held every other
    # short code list with one rare code beside it (no rare value is released
    # while such a question is open) and kept every relation between columns
    # off; at Enter it made the column up. Keys that are a short list of codes
    # by their shape (at most `taxonomy.LEVELS_READ_AS_CODES_AT_MOST` of them,
    # each a short code: `taxonomy.key_named_codes`'s value test) name no
    # person of a table at the owner's floor, as a key-named short list does
    # not (the owner's ruling Q2); a register of patient numbers is longer.
    if len(keys) <= taxonomy.LEVELS_READ_AS_CODES_AT_MOST and taxonomy.key_named_codes("", list(keys)):
        return False
    return repeated and len(keys) >= NAMED_KEY_LEAST_VALUES


# ...AND A PADDED KEY BELOW FIVE FIGURES BESIDE WORDS (lane CODES-3, plan
# P4-D428, the orchestrator's item (d)). `0100` to `0139`, one key a cell,
# is held by the padded question while every cell is figures; one `OTHER`
# made the column a count and 20 % of them labels, asked nothing, and
# the labels published all 40 keys (measured on af69aaef: 40 of 40 and
# 16,000 twin cells at 20,000 rows). So route four also asks where cells
# are set aside as route two's arm sets them aside
# (`_set_aside_beside_keys`: `NOT KNOWN`, `Unknown.`, `N.K.` and a lone
# `0` among them, skeptic 1's item 2) -- words and placeholders whatever
# their share (`_set_aside_within_reach`) -- and every other
# cell is figures alone of one width, four or more, repeating, more than
# half of the different keys led by a nought: the padded question's own
# signal, which no measurement is written with. A column of such keys
# alone stays the padded question's, as before.
_PADDED_KEY_WIDTH = 4


def _a_padded_key_cell(value: str) -> bool:
    """Whether a cell is figures alone and no placeholder of figures (P4-D428)."""
    return _is_plain_whole_number(value) and not _a_placeholder_beside_keys(value)


def _padded_beside_words(present: "list[str]") -> bool:
    """Route four's padded arm (plan P4-D428); see the note above."""
    found = _beside_keys_counted(present, True)
    if found is None:
        return False
    keys, counted, words, placeholders = found
    if not _set_aside_within_reach(counted, words, placeholders):
        return False
    # ...WHETHER OR NOT THEY REPEAT (LANE HB RULINGS 6, item 5): `0001000` upward once
    # each beside notes held real keys as the same keys on six rows each did.
    if len(keys) < 2:
        return False
    widths: "dict[int, bool]" = {}
    led = 0
    for figures in keys:
        widths[len(figures)] = True
        if figures[0] == "0":
            led = led + 1
    if len(widths) != 1 or len(sorted(keys)[0]) < _PADDED_KEY_WIDTH:
        return False
    return led * 2 > len(keys)


def _repeats_naming_one_person_a_cell(present: "list[str]", role: str) -> bool:
    """Route three alone, for a table whose people are already declared.

    PLAN P4-D401. Declaring who the rows are about answers the person
    question for the table, so routes one and two -- which also reach
    code registers -- are not put again. A column every cell of which is
    an e-mail address, or a telephone or social security number, still
    names one person a cell beside the declared one, and repeating it
    publishes each person's address on the rows that carry it (measured
    on 68dae22f: 102 of 146 real addresses on a long table of 150
    patients with its record number declared). It is asked about, and
    held until answered.

    Guarantees: accepts the present cells and the column's role; returns
    a truth value. A fixed function of them. Raises nothing. No I/O.
    """
    if role in _PERSON_ROLES_EXCLUDED or not present:
        return False
    different: "dict[str, bool]" = {}
    for value in present:
        different[parsing.folded(value)] = True
    if len(present) < PERSON_ROWS_PER_VALUE * len(different):
        return False
    return _a_register_naming_one_person_a_cell(present)


def _a_register_of_codes(present: "list[str]") -> bool:
    """Route two's second condition: every cell is written as a code.

    Split out so that each half of the rule can be mutated on its own
    and so that the loop over the cells stops at the first cell that is
    not a code rather than folding the whole column first. The half that
    asks how often a value repeats is the caller's, because both routes
    ask it and one question belongs in one place.

    AND A RECORD NUMBER BESIDE ITS LABEL WRITTEN WITH A SIGN OR A MARK
    (lane CZ-A2, plan P4-D469): a register of one number a person, 1,000
    people of 20 rows, written `#MR1000013`, `MR.1000013`, `MR/1000013`,
    `MR#1000013` or `#1000013`, holds characters no code is written with,
    was read as labels, and published all 1,000 numbers with 20,000 twin
    cells real, while `MR1000013` was asked. A cell lane HX5's arm reads
    as a labelled number (`_a_whole_number_after_letters`: a label of
    letters, or a number sign, before figures written five wide or more)
    is a code here too; `Stage 2` and `Grade 3`, whose figures are few,
    are not.

    AND ONE RECORD NUMBER A PERSON BESIDE WORDS, WHATEVER FOLLOWS IT (lane
    CZ-A2's repair 1, its skeptic's items 1 and 2): `MR #1000013`,
    `(MR1000013)` and a name joined to its record number with an empty
    part (`Tarn,Ul,,1000013`), one a person at 1,000 people of 20 rows,
    were read as labels, published 1,000 values and wrote 20,000 real
    twin cells, as on the public head. A cell the affixed split reads as
    five figures or more beside words (`_a_whole_number_beside_words`) is
    a code here too, each different cell read once, unless the forms'
    rule reads it (`taxonomy.a_form_of_the_forms_rule`: a name joined to
    a record number keeps the Safe Harbor question, a blood-unit number
    its share's question).

    AND A CELL THE FORMS' RULE READS IS LEFT TO IT ONLY WHERE THAT RULE
    HOLDS THE COLUMN (lane CZ-A2's repair 2, Codex's item 1; see
    `_forms_hold_the_column`): elsewhere it is a code here, letters or
    figures alone (a whole number of fifteen figures) among them, so two
    identifier families in one column, neither on two cells in three, are
    a register of codes.

    AND A MARK INSIDE THE FIGURES (lane CZ-A2's follow-up, LANE CZ-A2
    RULINGS 9 (2)): the code alphabet is read on the cell read plain
    (`taxonomy.with_plain_marks`), so `MR100` and a soft hyphen or an en
    dash before `0013` is a code as `MR100-0013` is: one a person at 1,000
    people of 20 rows, each was read as labels, published 1,000 values and
    wrote 20,000 real twin cells at 20,000 rows on repair 2's head. A space
    between two groups of figures is read as written here, `MR100 0013` no
    code; the register's key reads it (lane CZ-A2's follow-up 4: the
    two-groups branch of `_a_register_key`, `_record_number_groups`).

    Guarantees: accepts the present cells; returns a truth value. A
    fixed function of them. Raises nothing. No I/O, and no cell reaches
    anything it returns.
    """
    if not present:
        return False
    codes: "dict[str, bool]" = {}
    held: "dict[str, bool]" = {}
    for value in present:
        if not any(parsing.is_code_text(plain) for plain in taxonomy.plain_readings(value)):
            if value[:1] == "[" and value[-1:] == "]":
                # ...a record number in square brackets is lane HX4's list
                # of one record number a cell (`[R123456]`), which its list
                # question holds: no code of this register (lane CZ-A2's
                # repair 1 reads the other pairs, `(MR1000013)`).
                return False
            if value not in codes:
                codes[value] = _a_register_key(value, present, held)
            if not codes[value]:
                return False
            continue
        figure = False
        letter = False
        for character in value:
            if "0" <= character <= "9":
                figure = True
            elif ("a" <= character <= "z") or ("A" <= character <= "Z"):
                letter = True
        if not figure or not letter:
            if value not in codes:
                codes[value] = taxonomy.a_form_of_the_forms_rule(value) and not _forms_hold_the_column(
                    present, held
                )
            if not codes[value]:
                return False
    return True


def _a_register_key(value: str, present: "list[str]", held: "dict[str, bool]") -> bool:
    """Whether a cell no code's letters and figures alone write is a key of route two's register (lane CZ-A2).

    Read by the register's labelled branch (`_a_whole_number_after_letters`:
    an opening and five figures or more), its two-groups branch
    (`_record_number_groups`, where the column is no column of periods and
    the cell is left to no hold of its own) or its beside-words branch
    (`_a_register_code_beside_words`). ``held`` keeps whether the forms'
    rule holds the column of ``present``, and whether its two-groups cells
    are periods. Raises TypeError for a value that is not text. No I/O.
    """
    labelled = _a_whole_number_after_letters(value)
    if labelled is not None and labelled[0] and len(labelled[1]) >= _PREFIXED_FIGURES_AT_LEAST:
        return True
    if (
        _record_number_groups(value) is not None
        and not _left_to_its_own_hold(value, present, held)
        and not _periods_in_two_groups(present, held)
    ):
        return True
    return _a_register_code_beside_words(value, present, held)


# A LABELLED RECORD NUMBER WRITTEN IN TWO GROUPS OF FIGURES (lane CZ-A2's
# follow-up 4, LANE CZ-A2 RULINGS 10 (2)): `MR100 0013` and `MR1000 013`,
# the groups parted by one space of the product's one definition (a plain,
# a no-break or a thin space or a tab: `taxonomy.with_plain_marks` writes
# each ` `, the tab kept, those with no width set aside), one a person at
# 1,000 people of 20 rows, were read as labels, published 1,000 values and
# wrote 20,000 real twin cells at 20,000 rows, on the public head as on the
# lane's; and one a row `MR100 000`, read as `MR` and a number whose
# thousands a space parts, wrote 19,999 real twin cells. Route two's
# register key and lane HX5's arm read such a cell as one record number
# only where its shape says one: one to twelve letters of any script (a
# sign before them as the label reader reads one, the spaces and dashes at
# either end set aside), figures, ONE such space (a run of them since lane
# CZ-G, below) and figures closing the
# cell, each group two figures or more and six figures or more in all
# (`taxonomy._NUMBER_FIGURES_AT_LEAST`, a record number's fewest), so a
# fiscal quarter (`Q3 2024`: a group of one
# figure) and a version (`v10 12`: four figures) are none; and not in a
# column every such cell of which is a period, a year (four figures from
# 1900 to 2099) beside two figures or a second year (`W23 2024`,
# `FY2023 24`, `FY2023 2024`). Over the zoo's catalogue at 20,000 rows (77
# tables, 839 columns, 2,485,093 different cells) the shape reads no cell.
# AND (lane CZ-G, plan P4-D493, item 4; LANE CZ-A2 RULINGS 11 (2), limit (n)):
# a run of such spaces between the groups (`MR100  0013`), one dash joining the
# label to the first group (`MR-100 0013`) and the cell in round or curly
# brackets (`(MR100 0013)`; square brackets are lane HX4's list of one record
# number): each one a person at 1,000 people of 20 rows published 1,000 values
# and wrote 20,000 real twin cells at 20,000 rows on the public head. Five
# figures in all (limit (m), `MR10 000`) stays unread: priced, it held five-
# figure versions (`v10 123`), amounts written after their currency
# (`EUR10 000`), dashed codes and lots (`ICD-10 123`, `LOT-10 200`), each a
# column of 20,000 cells, by route two (plan P4-D493's stated limits).
_GROUP_FIGURES_AT_LEAST = 2
# ...and six figures in all: a record number's fewest, the six taxonomy's
# readers of a record number take (its `_NUMBER_FIGURES_AT_LEAST`, which the
# offline audit lets no other module read).
_GROUPS_FIGURES_AT_LEAST = 6
_GROUPS_ENCLOSED = (("(", ")"), ("{", "}"))
_PERIOD_YEAR_FIGURES = 4
_PERIOD_YEAR_FROM = "1900"
_PERIOD_YEAR_TO = "2099"
_PERIOD_BESIDE_FIGURES = 2
_PERIODS_HELD = "two groups are periods"


def _record_number_groups(value: str) -> "tuple[str, str, str] | None":
    """The label and the two groups of figures of a labelled record number written in two groups (see the note above); None for any other cell.

    The cell is read plain (`taxonomy.with_plain_marks`), its spaces and
    dashes at either end set aside (`_edges_set_aside`), as the label
    reader sets them aside, and read by `_groups_of_a_plain_cell`, each
    reading of the cell in turn (`taxonomy.plain_readings`: the soft hyphen
    read as a dash and set aside; batch 4s's merge); a tab at either end is
    set aside with them (lane CZ-G, LANE CZ-G RULINGS 3 (3): the plain
    reading keeps a tab, which parts a joined name's fields, and
    `\tMR100 0013` was read as no groups by any reader where ` MR100 0013`
    was). A fixed function of the text. Raises TypeError for a value that
    is not text. No I/O.
    """
    if not isinstance(value, str):
        raise TypeError("a cell to ask about must be text")
    for plain in taxonomy.plain_readings(value):
        edged = _edges_and_tabs_set_aside(plain)
        found = _groups_of_a_plain_cell(edged)
        for opening, closing in _GROUPS_ENCLOSED:
            # ...the cell in one pair of brackets (lane CZ-G, item 4).
            if found is None and edged[:1] == opening and edged[-1:] == closing:
                found = _groups_of_a_plain_cell(_edges_set_aside(edged[1:-1]))
        if found is not None:
            return found
    return None


def _edges_and_tabs_set_aside(text: str) -> str:
    """A text read plain with the spaces, dashes and tabs at either end set aside (`_record_number_groups`; lane CZ-G)."""
    if not isinstance(text, str):
        raise TypeError("a cell to ask about must be text")
    return text.strip("\t- ")


def _groups_of_a_plain_cell(plain: str) -> "tuple[str, str, str] | None":
    """`_record_number_groups` on a cell read plain, its ends set aside (lane CZ-A2's follow-up 4).

    One of `_LABEL_SIGNS` and spaces or none, one to
    `_OPENING_LETTERS_AT_MOST` letters of any script
    (`_a_letter_of_any_script`), one dash or none, a group of figures, a
    run of spaces (` ` or the tab, `_LABEL_SPACES`, as the label reader
    reads a text read plain) and a group of figures closing the cell; each
    group `_GROUP_FIGURES_AT_LEAST` figures or more, the two
    `_GROUPS_FIGURES_AT_LEAST` or more together (lane CZ-G widened the
    dash and the run of spaces; `_record_number_groups` the brackets). The label, its sign with
    it, is returned in upper case, as `_a_whole_number_after_letters`
    returns an opening. A fixed function of the text. Raises TypeError for
    a value that is not text. No I/O.
    """
    if not isinstance(plain, str):
        raise TypeError("a cell to ask about must be text")
    place = 0
    if plain[:1] != "" and plain[:1] in _LABEL_SIGNS:
        place = 1
        while place < len(plain) and plain[place] in _LABEL_SPACES:
            place = place + 1
    letters = place
    while place < len(plain) and place - letters < _OPENING_LETTERS_AT_MOST and _a_letter_of_any_script(plain[place]):
        place = place + 1
    label_end = place
    if place > letters and plain[place:place + 1] == "-":
        # ...one dash joining the label to the first group (lane CZ-G, item 4).
        place = place + 1
    first = place
    while place < len(plain) and "0" <= plain[place] <= "9":
        place = place + 1
    if label_end == letters or place == first or place >= len(plain) or plain[place] not in _LABEL_SPACES:
        return None
    mark = place
    while place < len(plain) and plain[place] in _LABEL_SPACES:
        # ...a run of spaces between the groups (lane CZ-G, item 4).
        place = place + 1
    second = place
    while place < len(plain) and "0" <= plain[place] <= "9":
        place = place + 1
    if place != len(plain):
        return None
    opening, closing = plain[first:mark], plain[second:]
    if (
        len(opening) < _GROUP_FIGURES_AT_LEAST
        or len(closing) < _GROUP_FIGURES_AT_LEAST
        or len(opening) + len(closing) < _GROUPS_FIGURES_AT_LEAST
    ):
        return None
    return plain[:first].upper(), opening, closing


def _a_year_of_a_period(figures: str) -> bool:
    """Whether a group of figures reads as a year: four figures from 1900 to 2099 (see the note above)."""
    return len(figures) == _PERIOD_YEAR_FIGURES and _PERIOD_YEAR_FROM <= figures <= _PERIOD_YEAR_TO


def _a_period(year: str, other: str) -> bool:
    """Whether two groups read as a period: a year beside two figures or beside a second year (see the note above)."""
    return _a_year_of_a_period(year) and (len(other) == _PERIOD_BESIDE_FIGURES or _a_year_of_a_period(other))


def _periods_in_two_groups(present: "list[str]", held: "dict[str, bool]") -> bool:
    """Whether every cell of the column read in two groups (`_record_number_groups`) is a period, read once into ``held``.

    A period: a year (`_a_year_of_a_period`) beside a group of
    `_PERIOD_BESIDE_FIGURES` figures or beside a second year, either group
    first (`W23 2024`, `FY2023 24`, `FY2023 2024`). False where no cell is
    read in two groups. A fixed function of the cells. Raises TypeError
    for a cell that is not text. No I/O.
    """
    if _PERIODS_HELD not in held:
        periods = False
        seen: "dict[str, bool]" = {}
        for value in present:
            if value in seen:
                continue
            seen[value] = True
            groups = _record_number_groups(value)
            if groups is None:
                continue
            if not (_a_period(groups[1], groups[2]) or _a_period(groups[2], groups[1])):
                periods = False
                break
            periods = True
        held[_PERIODS_HELD] = periods
    return held[_PERIODS_HELD]


def _is_an_address(value: str) -> bool:
    """Whether one cell is written as an e-mail address (route three)."""
    marks = 0
    at = -1
    place = 0
    for character in value:
        if character == "@":
            marks = marks + 1
            at = place
        elif character == " " or character == "\t":
            return False
        place = place + 1
    if marks != 1 or at < 1:
        return False
    after = value[at + 1:]
    dot = -1
    place = 0
    for character in after:
        if character == ".":
            dot = place
        place = place + 1
    return 0 < dot < len(after) - 1


def person_questions(
    document: "dict[str, object]",
    table_columns: "list[list[str]]",
    settings: taxonomy.Settings,
    already: "list[str]",
    asked: "list[Question]",
    split: "SplitColumns | None" = None,
) -> "list[Question]":
    """The question about who the rows are, where nobody has said.

    ASKED ONLY WHERE THE POPULATION IS COUNTED IN PEOPLE ALREADY, which
    is `settings.person_columns` -- the declared identifiers that REPEAT
    -- and NOT where any identifier at all is declared (review of stage
    3, floor item 4). A DECLARATION IS NOT AN ANSWER TO THIS
    QUESTION unless it settles who the rows are about, and one that is
    different on every row settles nothing: it names a ROW.
    `taxonomy.repeating_identifiers` says at length what that
    distinction cost when it was measured, and the same distinction is
    what this rule reads. Measured on the tree before this repair: 1,196
    visits over twelve people with a unique-per-row `visit_id` declared
    and nothing else left `person_columns` correctly EMPTY -- the
    population was counted in rows -- while the declaration silenced the
    question, so the run published the twelve subject codes, asked
    nothing, and printed neither the population notice nor the notice
    that it had counted rows. Declaring the subject column refuses the
    same table as twelve people.

    ASKING IS PART OF THE PRODUCT (amendments A-P4-56 and A-P4-58), and
    this is the column class nothing else reaches. Until it existed a
    table of 12 subjects over 1,196 rows passed the population floor on
    its rows with no notice, and `subject_id` was described as a set of
    categories with every subject's identifier published beside its
    visit count. THAT EXACT CASE was still unreachable when landing 3.2
    was written -- the rule's second condition was the complement of
    the one that makes a column `categorical`, so it could fire only on
    a column publishing no levels -- and route two of
    `_names_people` is what reaches it.

    Guarantees:

    - Inputs: the profile document, the table's columns as text in the
      same order, the settings that produced it -- whose
      `person_columns` is what says whether anybody has settled who the
      rows are about -- the names already declared any way at all, the
      questions already asked so no column is asked twice, and what
      `questions_and_splits_for` split out of the same columns, taken
      where it was split from the same column under the same settings
      so no column is split twice (none means every column is split
      here).
    - Determinism: a fixed function of the arguments, in the table's
      own column order.
    - Errors raised: none.
    - Boundary: opens no file, prints nothing, and no cell of any
      column appears in what it returns.
    """
    # A TABLE WHOSE PEOPLE ARE DECLARED is asked route three alone (plan
    # P4-D401, `_repeats_naming_one_person_a_cell`).
    declared_people = bool(settings.person_columns)
    blocks = document["columns"]
    if not isinstance(blocks, list):
        return []
    spoken: "list[str]" = []
    for question in asked:
        spoken += [question.name]
    rows = document["n_rows"]
    if not isinstance(rows, int):
        return []
    found: "list[Question]" = []
    position = 0
    for block in blocks:
        if not isinstance(block, dict):
            position = position + 1
            continue
        name = f"{block['name']}"
        role = f"{block['role']}"
        if name in already or name in spoken:
            position = position + 1
            continue
        if position >= len(table_columns):
            position = position + 1
            continue
        if (
            split is not None
            and position in split.present
            and split.cells[position] is table_columns[position]
            and split.settings == settings
        ):
            present = split.present[position]
        else:
            present, _absent = taxonomy.split_missing(
                table_columns[position], settings
            )
        # ROUTE FOUR'S QUESTION OFFERS `code` (plan P4-D420, lane HX3):
        # read once here, the trigger unchanged (`_names_people`).
        listed = 0 if declared_people else _keys_between_commas(present, role)
        by_route_four = not declared_people and (
            _route_four_puts(present, role)
            or _named_key_puts(name, present, role)
            or listed > 0
        )
        if (
            # ...beside a person said, too (lane ASKFIX, the final review's
            # item 8): with `--person` typed, a second column whose name says
            # the person was put no question and read as a count, its mode and
            # points real patient numbers.
            (_repeats_naming_one_person_a_cell(present, role) or _named_person_repeats(name, present, role))
            if declared_people
            else by_route_four
            # ...BUT NOT A COLUMN OF NAMES OF THINGS (lane FIXG1, plan P4-D602; round 3 of the public-data trials,
            # class G9): drug, operation, diagnosis and code-description names, whose different values read as
            # words that could name nobody (`_names_of_things`), were asked "is this the patient number?". A
            # column whose NAME says the person (`names_a_person`: `patient`, `subject`) is asked whatever it holds.
            or (_names_people_past_route_four(present, role, rows, settings)
                and not (_names_of_things(present) and not names_a_person(name)))
            # ...and a column named as the person whose keys repeat at all,
            # whatever their average (lane ASKFIX, `_named_person_repeats`).
            or _named_person_repeats(name, present, role)
        ):
            found += [
                Question(
                    name,
                    role,
                    BECAUSE_REPEATS_AND_MANY,
                    # ...said of KEYS where it was put to keys between commas
                    # (plan P4-D442): a count of different keys and of cells,
                    # no value, and the opening the hold reads.
                    f"{_KEYS_BETWEEN_COMMAS_SHAPE}{listed} different key(s) "
                    f"over {len(present)} cell(s), each on more than one row "
                    f"on average"
                    if listed
                    else _shape_of(
                        BECAUSE_REPEATS_AND_MANY,
                        # A column read under the Safe Harbor top-code is
                        # counted so in words too (plan P4-D427): its
                        # different values are those of the top-coded
                        # cells, as its description's are. Whether the
                        # question is put is still read on its own cells.
                        taxonomy.top_coded_cells(
                            present, False, frozenset(),
                            _mark_of(block["top_coded"]),
                            # ...its age words as its block records them
                            # (plan P4-D477).
                            "top_coded_words" in block,
                        )
                        if "top_coded" in block
                        else present,
                        settings.small_cell_floor,
                    ),
                    _person_choices(
                        role, settings.small_cell_floor, by_route_four
                    ),
                    ANSWER_KEEP,
                )
            ]
        position = position + 1
    return found


def _person_choices(
    role: str, floor: int, offers_code: bool = False
) -> "list[Choice]":
    """The answers the person question may take: two, or three by route four.

    `keep` is first because it is what standing still gives: nobody
    declared this column, so the reading in force is the one it already
    has, and a list whose first entry is not the standing reading
    misleads whatever the words underneath say.

    `code` SECOND, WHERE ROUTE FOUR PUT THE QUESTION (plan P4-D420, lane
    HX3). Route four asks a column of whole numbers five figures wide or
    more that repeat, read as a count or a measurement, and only the
    checklist offered such a column `code` -- a round later, since a
    column put the person question is not listed. Measured on the health
    data zoo (batch 4d's integration, P4-D399): a diagnoses export's
    SNOMED ids, eight and nine figures, answered `keep` in the one round
    a person answers, wrote codes the real never writes and lost values
    11 or more real rows hold. So the question offers `code` there, worded
    about the data and nothing else, and the answer is the checklist's own
    `code`: the same declaration (`answers_in`), the same description,
    summary and twin. Routes one to three, which ask labels and text, are
    offered the two answers as before.
    """
    choices = [
        Choice(
            ANSWER_KEEP,
            "no, not the patient -- it repeats for another reason, and "
            "synthtwin's reading of it is right",
            _publishes_under(ANSWER_KEEP, role, floor),
        ),
    ]
    if offers_code:
        choices += [
            Choice(
                ANSWER_CODE,
                "no, not the patient -- codes, such as diagnoses, procedures "
                "or medicines: each value stands for a thing and repeats "
                "because that thing is recorded on many rows",
                _publishes_under(ANSWER_CODE, role, floor),
            )
        ]
    choices += [
        Choice(
            ANSWER_IDENTIFIER,
            "yes, the patient or participant -- the people the rows are "
            "about: rows with the same value belong to one person, and its "
            "numbers are never shown",
            _publishes_under(ANSWER_IDENTIFIER, role, floor),
        ),
    ]
    return choices


# NO VALUE OF A COLUMN WHOSE IDENTITY QUESTION IS STILL OPEN (plan
# P4-D401, the owner's pattern of 2026-09-17, ruling 8: "an ambiguous
# first row: do not guess, ask ... a record is never published as the
# column names"; applied literally by the orchestrator's ruling of
# 2026-10-16). A column put one of the questions the ruling names, each
# offering `identifier` -- the person question, the two-numbers
# question, and the question whose answers are a measurement, a code or
# a record number (asked of padded figures, of figures all one width or
# grouped in threes, and of a date count where every value is also one
# width) -- is described as record numbers until somebody answers: none
# of its values, level names, rungs, percentiles, mode, tail values,
# forms or prefixes is published, and the twin writes the placeholders a
# declared record number gets. Measured on 68dae22f: a long table of 600
# rows over 44 patients, its `record` asked and unanswered, published 26
# of the 44 real record numbers as level names; a numeric patient key
# published 57 of its 60 keys as rungs, mode and tail values.
#
# WHY NO NARROWER LINE. Lane HX's build held only cells written as record
# numbers (a run of seven figures, or an e-mail address) and its first
# review measured what that let through: a Medicare beneficiary
# identifier, `REC123456`, `E123456`, `AC-1234-5678`, `123-456-789`, six
# plain figures, a padded `001000000` and a grouped `123,456,789` --
# every one asked a question offering `identifier`, every one published
# whole. No shape of the cells separates a record number from a code;
# the answer is what tells. The price, accepted by the same ruling: a
# column of codes or measurements asked such a question is held until
# answered (plan P4-D401 lists the battery columns that are).
HOLDING_REASONS = (
    BECAUSE_REPEATS_AND_MANY,
    BECAUSE_JOINED,
    BECAUSE_PADDED,
    BECAUSE_FIXED_WIDTH,
    BECAUSE_GROUPED_FIXED_WIDTH,
    # ...and a list of record numbers in one cell (plan P4-D424).
    BECAUSE_LISTED_RECORD_NUMBERS,
    # ...and Q-ID, one more holding shape (plan P4-D428): described as
    # record numbers until it is answered, though its free-text reading
    # publishes no value either.
    BECAUSE_FIGURES_JOINED_BY_POINTS,
    # ...and whole numbers each on one row or in sequence (plan P4-D436,
    # lane HX5).
    BECAUSE_EACH_ON_ONE_ROW,
)

# THE QUESTIONS ABOUT DATES AND TIMES HOLD NOTHING where the run read
# the column as dates or times. Each offers `identifier` beside
# the readings it is about -- dates written like codes, dates counted
# from a day, days of the year, mostly dates, a twelve-hour clock -- and
# its cells were read, or nearly read, as dates or times, which no record
# number is written as. Held, the twin of every unanswered table of HL7
# stamps or clock times would write record numbers where its dates and
# times stood, and code written on it would not run on the real table
# (measured over the suite's description batteries: 98 failures in 11
# files, nearly all of them dates and clocks). A birth date is a Safe
# Harbor identifier no question flags, and lane HX2 owns it (plan
# P4-D401). The checklist of columns read as numbers holds nothing
# either: nothing in their values raised a doubt, and it lists every
# measurement of every table.
_READ_AS_DATES_OR_TIMES = (taxonomy.ROLE_DATETIME, taxonomy.ROLE_CLOCK)

# THE ONE DATE QUESTION THAT HOLDS is the date-count question, whose
# column is read as numbers while it is open: a ten-figure national
# provider or account number reads as seconds since 1970 as well
# (measured on lane HX's build: 38 real values published), and five-figure
# ZIP codes as spreadsheet days (plan P4-D427). Lane HX held it only
# where every value was also one width; it now holds at every width, as
# every question offering `identifier` holds (the orchestrator's LANE SH
# ADDENDUM 6).
# The width question's opening words, where every value is also one
# width (lane HX5's gate reads them).
_FIGURES_ALL_ONE_WIDTH = "every value is written in figures alone, all "
# ...and lane HX5's (plan P4-D436): whole numbers each on one row or in
# sequence, inside a counting band, are held as the width question holds.
_EACH_ON_ONE_ROW_OPENING = "its values are whole numbers, alone or with letters"
# The date questions that take lane HX5's place where both reach a column
# (plan P4-D436): the codes question (Q2) and Q6.
_TAKING_EACH_ON_ONE_ROW = (
    BECAUSE_DATE_CODES,
    BECAUSE_MOSTLY_DATES,
    BECAUSE_DAYS_OF_THE_YEAR,
)


def without_merged_questions(asked: "list[Question]") -> "list[Question]":
    """``asked`` less lane HX5's question of a column a date question took it into (plan P4-D436).

    One question a column, never two (Codex's review of lane HX5, item
    3): where Q2 or Q6 carries HX5's shape and `identifier`, HX5's own is
    not put. Guarantees: the list in its own order, less those. A
    function of it. Raises nothing. No I/O.
    """
    merged: "dict[str, bool]" = {}
    for question in asked:
        if (
            question.reason in _TAKING_EACH_ON_ONE_ROW
            and question.shape[: len(_EACH_ON_ONE_ROW_OPENING)] == _EACH_ON_ONE_ROW_OPENING
        ):
            merged[question.name] = True
    return [
        question
        for question in asked
        if not (question.reason == BECAUSE_EACH_ON_ONE_ROW and question.name in merged)
    ]


def offers_identifier(question: "Question") -> bool:
    """Whether a question offers the answer `identifier`."""
    for choice in question.choices:
        if choice.answer == ANSWER_IDENTIFIER:
            return True
    return False


def offers_record(question: "Question") -> bool:
    """Whether a question offers the answer `record` (lane FIXH1)."""
    for choice in question.choices:
        if choice.answer == ANSWER_RECORD:
            return True
    return False


def _offers_the_stay(entry: object) -> bool:
    """Whether a questions file's entry offers `record` in `RECORD_STAY_MEANS`'s words (lane FIXH1). Raises nothing."""
    choices = entry["answers_you_can_give"] if isinstance(entry, dict) and "answers_you_can_give" in entry else None
    for choice in choices if isinstance(choices, list) else []:
        if (isinstance(choice, dict) and "answer" in choice and choice["answer"] == ANSWER_RECORD
                and "means" in choice and choice["means"] == RECORD_STAY_MEANS):
            return True
    return False


def identifier_says_the_person(entry: object) -> bool:
    """Whether a questions file's entry is the person question (lane FIXH1): its `identifier` answer means the person
    (`PERSON_ANSWER_MEANS`), not an ID number beside a stay (`RECORD_STAY_MEANS`). Raises nothing."""
    choices = entry["answers_you_can_give"] if isinstance(entry, dict) and "answers_you_can_give" in entry else None
    for choice in choices if isinstance(choices, list) else []:
        if (isinstance(choice, dict) and "answer" in choice and choice["answer"] == ANSWER_IDENTIFIER
                and "means" in choice and choice["means"] == PERSON_ANSWER_MEANS):
            return True
    return False


def _says_the_patient(entry: object, offered: "tuple[str, ...]") -> bool:
    """Whether `identifier` written at a questions file's entry, which offers ``offered``, says the column is the patient (plan P4-D636).

    A question that also offers `record` is the person question as a
    switched run writes it: `identifier` says the person -- unless it names
    an ID number beside the stay a column's own question offers (lane
    FIXH1, `RECORD_STAY_MEANS`). Raises nothing.
    """
    return ANSWER_RECORD in offered and (identifier_says_the_person(entry) or not _offers_the_stay(entry))


def unanswered_identities(
    asked: "list[Question]",
    document: "dict[str, object]",
    declared: "tuple[str, ...]" = (),
) -> "tuple[str, ...]":
    """The columns described as record numbers until their question is answered.

    A column is held back where a question put to it offers `identifier`
    -- whichever question it is, `HOLDING_REASONS` or not (plan P4-D427,
    the orchestrator's LANE SH ADDENDUM 6) -- nobody has answered it,
    nothing declares the column, and its reading publishes values (free
    text and the like publish none already) and is not one of dates or
    times.

    ``asked`` is the run's questions, every one of them unanswered: a
    column answered `identifier`, `code`, `measurement` or `joined` is
    declared and asked nothing. ``declared`` names every column the run
    was told something about -- a role, a decimal comma, a clock, dates,
    a counting system -- and every column answered `keep`, or left blank
    under a reading that file named (`Answers.identities_kept`): a
    declaration is an answer, and the description it asks for stands.
    Answering restores what that answer describes, byte for byte.

    Guarantees:

    - Inputs: the questions put and not answered, the description they
      were asked of, and the columns declared or answered.
    - Determinism: a fixed function of the arguments, in the table's own
      column order, each column named once.
    - Errors raised: none.
    - Boundary: opens no file, prints nothing, reads no cell.
    """
    blocks = document["columns"]
    if not isinstance(blocks, list):
        return ()
    flagged: "dict[str, bool]" = {}
    for question in asked:
        # THE HOLD FOLLOWS THE OFFER, NOT THE FAMILY (plan P4-D427; the
        # orchestrator's LANE SH ADDENDUM 6 of 2026-10-23): every open
        # question offering `identifier` holds its column -- the
        # date-count question of any width and the point-between-thousands
        # question among them. Measured on 28e5d2f5: five-figure ZIPs
        # without a leading zero beside one `UNKNOWN` cell were put the
        # date-count question alone, read `measurement` meanwhile, and
        # printed 10 real ZIPs.
        if question.name in declared or not offers_identifier(question):
            continue
        if question.role in _READ_AS_DATES_OR_TIMES:
            continue
        if (
            not publishes_its_values(question.role)
            and question.reason != BECAUSE_FIGURES_JOINED_BY_POINTS
            and question.shape[: len(_KEYS_BETWEEN_COMMAS_SHAPE)]
            != _KEYS_BETWEEN_COMMAS_SHAPE
        ):
            # Free text and the like publish no value already; Q-ID holds
            # its free-text column whatever (plan P4-D428).
            continue
        flagged[question.name] = True
    held: "list[str]" = []
    for block in blocks:
        if not isinstance(block, dict):
            continue
        name = f"{block['name']}"
        if name in flagged and name not in held:
            held += [name]
    return tuple(held)


# A LIST OF RECORD NUMBERS IN ONE CELL IS HELD UNTIL ANSWERED (plan
# P4-D424, lane HX4; an amendment of P4-D401's stated limits). Measured
# on 91ee9374 (lane ZR-a's second repair, `probe-where.log`): 600 rows of
# one to three six-figure record numbers a cell, drawn from 40, read as a
# long tail and published `185380` on 12 rows and `928534` on 11, with no
# question put -- whole cells holding `;` are the shape of no identity
# route, so a list hid its register. A record number is never published,
# whatever its count (P4-D401), so such a column is asked ONE question
# about the data -- several codes or labels, or several record numbers? --
# offering `code` and `identifier` beside `keep`, and is held as P4-D401
# holds an identifier column while it is open. The list reading itself
# is lane LISTS'; nothing here changes how a column is read.

# The marks a list's values are separated by, tried in this order: a
# semicolon, a vertical bar, a comma, spaces (any run of them), and last
# ANY of them at once (`_ANY_MARK`). EVERY MARK THAT MAKES A LIST IS
# JUDGED, and the first that reaches is the one said (lane HX4's repair
# 1: skeptic 1's item 1 and Codex's item 1). Measured on 6c566d3c, cells
# whose mark was drawn from `;`, `,` and `|` published 40 of 40 record
# numbers at 20,000 rows -- the first mark, `;`, left `185380,928534` one
# value no arm reads -- and space-separated lists of comma-grouped keys
# (`123,001 123,002`) published `123,001` on 12 rows at 600, the comma
# judged and the spaces never tried.
_ANY_MARK = "any"
_LIST_MARKS = (";", "|", ",", " ", _ANY_MARK)
_LIST_MARKS_SAID = {
    ";": "a semicolon",
    "|": "a vertical bar",
    ",": "a comma",
    " ": "a space",
    _ANY_MARK: "semicolons, vertical bars, commas, spaces, tabs or line breaks",
}
# What `_ANY_MARK` splits on: those four marks, and the characters of
# `_READ_AS_SPACE`, each read as a space.
_ANY_MARK_CHARACTERS = ";|, \t\n\r\u00a0"
# A tab, a line break and a no-break space between two values are read as
# a space (lane HX4's repair 2, item 3 of its verify: six-figure lists on
# a line break or a no-break space read as long tails and published 1 of
# 40 at 600 rows, 13 twin cells holding a real one, on 5cd84df6). A
# column holding any of them is judged on `_ANY_MARK`, as one mixing
# marks is.
_READ_AS_SPACE = "\t\n\r\u00a0"
# A list's own wrapping, taken off before its values are judged (skeptic
# 1's item 6: `[185380, 928534]` and `'185380', '928534'` read as long
# tails and published 1 of 40 at 600 rows on 6c566d3c): one pair of
# square brackets around the cell, and quotes around each value.
_LIST_QUOTES = "'\""
# THE PADDED ROUTE READS A LIST'S VALUES FROM FOUR FIGURES UP. Below
# that, a nought opening a part is a thousands group (`1,034`), the
# figures after a decimal comma (`12,05`) or a short code (`001`): lane
# S4d's battery's `comma_settled_decimal` was reached by the padded route
# on its parts until this line (`census-a235cb8f.log`), and three-figure
# codes are the fixed-width route's price P4-D401 does not carry into a
# list.
_PADDED_LIST_FIGURES = 4
# How many cells must hold two values or more before a column is a list:
# ONE (lane HX4's repair 1, skeptic 1's item 2). At two, one list cell
# undid every hold: measured on 6c566d3c, 40 six-figure keys with ONE
# cell of two read `count`, were asked nothing and published 40 of 40
# (339 twin cells holding one at 600 rows, 19,999 at 20,000), where the
# same column without that cell is held by P4-D401's question.
_LIST_CELLS_AT_LEAST = 1

# ONE ORDINARY WORD DOES NOT UNDO THE HOLD (the orchestrator's addendum to
# lane HX4, 2026-10-22 18:23, from Codex's third round on lane ZR-a's
# page): a list whose values are written as record numbers is held where
# at most one value in `_LIST_NO_KEY_SHARE` is not. Codex's case --
# `R100000` to `R100039` in 40 single cells, 240 pairs and 320 triples,
# the first cell closing `;OTHER` -- failed "every value holds five
# figures", no identity route reached it, and a list reading published
# all 40 record numbers.
#
# ONE VALUE IN TWO (lane HX4's repair 2, item 2 of its verify): at one in
# three (route three's share), a key and a word in every cell undid the
# hold -- measured on 5cd84df6, `185380;pending` read `categorical`, was
# asked nothing and published 33 of 40 record numbers at 600 rows (538
# twin cells holding one) and 40 of 40 at 20,000 (every twin cell).
_LIST_NO_KEY_SHARE = 2
# EVERY OTHER ROUTE SETS ASIDE ONE VALUE IN THREE (the orchestrator's
# addendum 2 to lane HX4, 2026-10-22 21:32, from lane ZR-a's verify 3):
# the padded route and route two were all-or-nothing on a list's values,
# so `;OTHER` in one cell took `R1000` to `R1039`, `AB100` to `AB139` and
# `0100` to `0139` from held to not asked. They now allow the share the
# list's other routes allow (route three's, `_SIGN_PLACEHOLDER_SHARE`).
_LIST_ROUTE_SHARE = _SIGN_PLACEHOLDER_SHARE

# Why a list's values are taken as record numbers, as the question says it.
_LISTED_WIDE = "wide"
_LISTED_PADDED = "padded"
_LISTED_CODES = "codes"
_LISTED_PERSONS = "persons"
_LISTED_KEYS = "keys"
_LISTED_SAID = {
    _LISTED_WIDE: (
        "every part but at most one in two is written in letters, "
        "figures, hyphens and underscores, with a run of five figures or "
        "more"
    ),
    _LISTED_PADDED: (
        "every part but at most one in three is written in figures alone, "
        "some of them four figures or more with a leading zero"
    ),
    _LISTED_CODES: (
        "every part but at most one in three is a code of letters and "
        "figures, each standing in two parts or more on average"
    ),
    _LISTED_PERSONS: (
        "the parts are written as e-mail addresses or as telephone, social "
        "security or other numbers that name one person"
    ),
    _LISTED_KEYS: (
        "the parts are whole numbers repeating, most of the different ones "
        "five figures or more"
    ),
}


def _list_parts(cell: str, mark: str) -> "list[str]":
    """The values of one cell split on `mark`, each trimmed.

    The cell is trimmed and loses one pair of enclosing square brackets,
    and a mark opening or closing it opens or closes no value (skeptic
    1's item 3: `185380;928534;` was no list, and the column published 1
    of 40 at 600 rows on 6c566d3c); each value loses enclosing quotes.
    Spaces split on any run of them, so no part is empty;
    `_ANY_MARK` splits on every character of `_ANY_MARK_CHARACTERS`
    (`_parts_on_any_mark`); every other mark keeps an empty part between
    two marks, which says the cell is no list.
    """
    if not isinstance(cell, str):
        raise TypeError("a cell to ask about must be text")
    if not isinstance(mark, str):
        raise TypeError("a list's mark must be text")
    text = parsing.trimmed(cell)
    if len(text) >= 2 and text[0] == "[" and text[-1] == "]":
        text = parsing.trimmed(text[1:-1])
    if mark == _ANY_MARK:
        return _parts_on_any_mark(text)
    if mark != " ":
        text = parsing.trimmed(text.strip(mark))
    parts: "list[str]" = []
    for piece in text.split(mark):
        one = _unquoted(piece)
        if one or mark != " ":
            parts += [one]
    return parts


def _unquoted(piece: str) -> str:
    """One value of a list, trimmed, without the quotes around it."""
    if not isinstance(piece, str):
        raise TypeError("a cell to ask about must be text")
    one = parsing.trimmed(piece)
    if one and (one[0] in _LIST_QUOTES or one[-1] in _LIST_QUOTES):
        return parsing.trimmed(one.strip(_LIST_QUOTES))
    return one


def _parts_on_any_mark(text: str) -> "list[str]":
    """The values of one trimmed cell split on any mark of `_ANY_MARK_CHARACTERS`.

    `;`, `|` and `,` each stand between two values; spaces and tabs, any
    run of them, too. Two of the first three with no value between them
    leave an empty value, `[""]`, which says the cell is no list, as a
    single mark's empty part says it.
    """
    if not isinstance(text, str):
        raise TypeError("a cell to ask about must be text")
    # Each character of `_READ_AS_SPACE`, one by one.
    flat = (
        text.replace(";", ",")
        .replace("|", ",")
        .replace("\t", " ")
        .replace("\n", " ")
        .replace("\r", " ")
        .replace("\u00a0", " ")
    )
    parts: "list[str]" = []
    for piece in flat.strip(", ").split(","):
        found = False
        for word in _spaced_words(piece):
            if not word:
                continue
            one = _unquoted(word)
            if not one:
                return [""]
            parts += [one]
            found = True
        if not found:
            return [""]
    return parts


def _marks_mixed(present: "list[str]") -> bool:
    """Whether a column holds two kinds of `_ANY_MARK_CHARACTERS` or more, or one of `_READ_AS_SPACE`.

    Where it holds one kind alone, `_ANY_MARK` splits every cell as that
    mark does, and is not judged again (the rule's cost on free text,
    lane HX4's repair 1).
    """
    kinds = 0
    for character in _ANY_MARK_CHARACTERS:
        for cell in present:
            if character in cell:
                if character in _READ_AS_SPACE:
                    return True
                kinds = kinds + 1
                break
        if kinds >= 2:
            return True
    return False


def _names_nobody_at_a_glance(value: str) -> bool:
    """Whether a value holds no figure, `@`, point or colon, so `_names_one_person` is false.

    Every layout route three reads needs one of them: a telephone,
    social security, beneficiary or internet number its figures, an
    e-mail address its `@`, a web address `://` or `www.`. Told by a few
    scans of the value rather than the walk through every layout (the
    rule's cost on free text, lane HX4's repair 1).
    """
    if not isinstance(value, str):
        raise TypeError("a cell to ask about must be text")
    for character in _WHAT_NAMES_A_PERSON_HOLDS:
        if character in value:
            return False
    return True


_WHAT_NAMES_A_PERSON_HOLDS = "0123456789@.:"


def _spaced_words(piece: str) -> "list[str]":
    """A piece of a cell split on each single space, empty words kept."""
    if not isinstance(piece, str):
        raise TypeError("a cell to ask about must be text")
    return piece.split(" ")


def _holds_the_mark(cell: str, mark: str) -> bool:
    """Whether a cell holds `mark` (for `_ANY_MARK`, any of its characters) anywhere."""
    if mark != _ANY_MARK:
        return mark in cell
    for character in _ANY_MARK_CHARACTERS:
        if character in cell:
            return True
    return False


def _a_lettered_word(value: str) -> bool:
    """Whether a value is one word of ASCII letters alone, which names nobody and is no key."""
    if not isinstance(value, str):
        raise TypeError("a cell to ask about must be text")
    # Every character a letter: stripping the letters leaves nothing.
    return value != "" and value.strip(_ASCII_LETTERS) == ""


_ASCII_LETTERS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"


def _a_wide_listed_value(value: str) -> bool:
    """Whether a value is written in the code alphabet with a run of five figures or more.

    `185380`, `0012345` and `R185380` are; `E11.9`, `101`, `2024-01-05`
    (runs of four) and `09:15:30` are not. The width is route four's and
    the data-only route's (`_KEY_FIGURES`, plan P4-D401).
    """
    if not parsing.is_code_text(value):
        return False
    run = 0
    for character in value:
        if "0" <= character <= "9":
            run = run + 1
            if run >= _KEY_FIGURES:
                return True
        else:
            run = 0
    return False


def _wrapped(cell: str) -> bool:
    """Whether a cell opens or closes with a bracket or a quote, which `_list_parts` may take off.

    The cheap first look of `_list_values` at a cell without the mark: a
    cell that neither opens nor closes so is its own one value.
    """
    text = parsing.trimmed(cell)
    return text != "" and (text[0] in _LIST_OPENINGS or text[-1] in _LIST_CLOSINGS)


_LIST_OPENINGS = "['\""
_LIST_CLOSINGS = "]'\""


def _a_list_cell(cell: str, parts: "list[str]") -> bool:
    """Whether a cell, split into ``parts`` (`_list_parts`), is written as a list.

    Two values or more; or ONE value that a mark, a pair of brackets or
    quotes was taken off (lane HX4's repair 2, item 1 of its verify):
    measured on 5cd84df6, a column of `185380;`, `[185380]`, `'185380'` or
    `R185380;` a cell was no list, read `categorical`, was asked nothing
    and published 40 of 40 record numbers, every twin cell a real one, at
    600 and 20,000 rows -- the very wrappings this rule takes off.
    """
    if len(parts) >= 2:
        return True
    return len(parts) == 1 and parts[0] != "" and parts[0] != parsing.trimmed(cell)


def _list_values(present: "list[str]", mark: str) -> int:
    """How many values a column's cells hold as lists on `mark`; 0 where they are no list.

    A list where at least `_LIST_CELLS_AT_LEAST` cells are written as
    lists on `mark` (`_a_list_cell`) and no cell holding the mark leaves
    a value empty. A cell without the mark is one value.
    """
    several = 0
    values = 0
    for cell in present:
        if not _holds_the_mark(cell, mark):
            values = values + 1
            if _wrapped(cell) and _a_list_cell(cell, _list_parts(cell, mark)):
                several = several + 1
            continue
        parts = _list_parts(cell, mark)
        if _a_list_cell(cell, parts):
            several = several + 1
        for part in parts:
            if not part:
                return 0
        values = values + len(parts)
    if several >= _LIST_CELLS_AT_LEAST:
        return values
    return 0


def _listed_record_numbers(present: "list[str]", role: str) -> "tuple[str, str]":
    """The mark and the reason a column of lists is taken as record numbers.

    PLAN P4-D424 (lane HX4). A column whose cells are lists (`_list_values`)
    is taken so where, over every value of every cell:

    * every value but at most one in `_LIST_NO_KEY_SHARE` is written in
      the code alphabet with a run of five figures or more
      (`_a_wide_listed_value`) -- a six-figure record number, one padded
      to seven, `R` and six figures -- so a sparse word beside them
      (`OTHER`) does not undo the hold; or
    * an identity route of P4-D401 reaches the values taken as one
      column: the padded route (figures alone, some of four figures or
      more opening with a nought), route two (codes of letters and figures repeating), route
      three (every value but at most a third names one person) or route
      four (a key of figures repeating beside fewer than half
      placeholders), each read as `_names_people` and `why_worth_asking`
      read them.

    THE FIXED-WIDTH ROUTE BELOW FIVE FIGURES AND ROUTE ONE ARE NOT PUT TO
    A LIST'S VALUES. Three-figure codes all one width (`101` to `106`) and
    the words of free text would be held on every table that lists them;
    five figures is the line P4-D401's data-only route draws, and a list
    of three-figure codes is held only where the person question reaches
    its whole cells, as today.

    No list is read where the column is read as dates or times, or holds
    nothing. Returns ("", "") where the column is not taken so.

    EVERY MARK OF `_LIST_MARKS` THAT MAKES A LIST IS JUDGED, in that
    order, and the first whose values a reason reaches is returned with
    it (lane HX4's repair 1): a column whose cells mix their marks, or
    whose values carry one mark inside them (`123,001 123,002`), is read
    on the mark that splits it into its values.

    Guarantees: accepts the present cells and the column's role; returns
    two words of this module, never a cell. A fixed function of them.
    Raises nothing. No I/O. Each cell is split twice at most per mark,
    and each mark's second walk stops where no reason can hold any more.
    """
    if not present or role in _LISTS_ROLES_EXCLUDED:
        return "", ""
    mixed = _marks_mixed(present)
    for mark in _LIST_MARKS:
        if mark == _ANY_MARK and not mixed:
            # One kind of mark alone splits as that mark does, judged above.
            continue
        values = _list_values(present, mark)
        if not values:
            continue
        why = _listed_on(present, mark, values)
        if why:
            return mark, why
    return "", ""


def _listed_on(present: "list[str]", mark: str, values: int) -> str:
    """The reason a column's values, split on `mark`, are taken as record numbers; "" for none.

    `_listed_record_numbers`' walk on one mark: ``values`` is how many
    values the cells hold on it (`_list_values`).
    """
    wide = True
    unwide = 0
    padded = True
    unpadded = 0
    padding = False
    codes = True
    uncoded = 0
    different: "dict[str, int]" = {}
    persons = True
    misses = 0
    keys = True
    figures_of: "dict[str, int]" = {}
    key_values = 0
    placeholders = 0
    for cell in present:
        for value in _list_parts(cell, mark):
            if wide and not _a_wide_listed_value(value):
                unwide = unwide + 1
                if unwide * _LIST_NO_KEY_SHARE > values:
                    wide = False
            if padded:
                if not _is_plain_whole_number(value):
                    unpadded = unpadded + 1
                    if unpadded * _LIST_ROUTE_SHARE > values:
                        padded = False
                elif len(value) >= _PADDED_LIST_FIGURES and value[0] == "0":
                    padding = True
            if codes:
                if _a_register_of_codes([value]):
                    folded = parsing.folded(value)
                    if folded in different:
                        different[folded] = different[folded] + 1
                    else:
                        different[folded] = 1
                else:
                    uncoded = uncoded + 1
                    if uncoded * _LIST_ROUTE_SHARE > values:
                        codes = False
                        different = {}
            # A word of letters alone names nobody (`_names_one_person`
            # needs a figure, `@`, a point or `://`), and is told so
            # without the walk through every layout: free text is mostly
            # such words.
            lettered = _a_lettered_word(value)
            if persons and (
                lettered
                or _names_nobody_at_a_glance(value)
                or not _names_one_person(value)
            ):
                misses = misses + 1
                if misses * _SIGN_PLACEHOLDER_SHARE > values:
                    persons = False
            if keys:
                # A word of ASCII letters alone is a placeholder and no key,
                # told without `_key_figures`' walk (the same answer).
                figures = None if lettered else _key_figures(value)
                if figures is None:
                    if lettered or _a_key_placeholder(value):
                        placeholders = placeholders + 1
                        if placeholders * 2 >= values:
                            keys = False
                    else:
                        keys = False
                    if not keys:
                        figures_of = {}
                else:
                    key_values = key_values + 1
                    if figures in figures_of:
                        figures_of[figures] = figures_of[figures] + 1
                    else:
                        figures_of[figures] = 1
            if not (wide or padded or codes or persons or keys):
                return ""
    if wide:
        return _LISTED_WIDE
    if padded and padding:
        return _LISTED_PADDED
    if codes and values - uncoded >= PERSON_ROWS_PER_VALUE * len(different):
        return _LISTED_CODES
    if persons:
        return _LISTED_PERSONS
    if (
        keys
        and len(figures_of) >= 2
        and key_values >= PERSON_ROWS_PER_VALUE * len(figures_of)
    ):
        five = 0
        for written in figures_of:
            if _five_figures_or_more(written):
                five = five + 1
        if five * 2 > len(figures_of):
            return _LISTED_KEYS
    return ""


# The readings no list is looked for in: none at all, dates and times.
_LISTS_ROLES_EXCLUDED = (
    taxonomy.ROLE_EMPTY,
    taxonomy.ROLE_DATETIME,
    taxonomy.ROLE_CLOCK,
)


def listed_record_number_questions(
    document: "dict[str, object]",
    table_columns: "list[list[str]]",
    settings: taxonomy.Settings,
    already: "list[str]",
    asked: "list[Question]",
    split: "SplitColumns | None" = None,
    settled: "tuple[str, ...]" = (),
) -> "list[Question]":
    """The question put to a column of lists written as record numbers (plan P4-D424).

    ONE QUESTION ABOUT THE DATA (the owner, 2026-10-22: "we will ask
    about the data, what it is"), worded as lane ZR-a's Q-LIST in its
    record-number form (plan P4-D419): how many cells hold the mark
    between two or more parts, how the parts are written, and whether a
    cell holds several codes or labels or several record numbers. It
    offers `keep`, `code` and `identifier`, `keep` standing, and is put
    only to a column no other question was put to and nothing declares,
    so no column is asked a second question offering `identifier` (the
    person question, the width questions and lane HX3's `code` in route
    four's round one ask first). ``settled`` names the columns declared
    otherwise -- a comma before the decimals (Codex's item 3 of lane
    HX4's review: `--decimal-comma amount` read as measurements was asked
    this question all the same) -- which are asked nothing either.

    Guarantees: accepts what `person_questions` accepts; returns the
    questions in the table's own column order. A fixed function of the
    arguments. Raises nothing. No I/O, and no cell of any column appears
    in what it returns.
    """
    blocks = document["columns"]
    if not isinstance(blocks, list):
        return []
    spoken: "dict[str, bool]" = {}
    for question in asked:
        spoken[question.name] = True
    found: "list[Question]" = []
    position = 0
    for block in blocks:
        place = position
        position = position + 1
        if not isinstance(block, dict) or place >= len(table_columns):
            continue
        name = f"{block['name']}"
        role = f"{block['role']}"
        if name in already or name in spoken or name in settled:
            continue
        if (
            split is not None
            and place in split.present
            and split.cells[place] is table_columns[place]
            and split.settings == settings
        ):
            present = split.present[place]
        else:
            present, _absent = taxonomy.split_missing(
                table_columns[place], settings
            )
        mark, why = _listed_record_numbers(present, role)
        if not mark:
            continue
        several = 0
        single = 0
        for cell in present:
            if not (_holds_the_mark(cell, mark) or _wrapped(cell)):
                continue
            parts = _list_parts(cell, mark)
            if len(parts) >= 2:
                several = several + 1
            elif _a_list_cell(cell, parts):
                single = single + 1
        floor = settings.small_cell_floor
        # How the cells are written as lists: two parts or more on the
        # mark, and (lane HX4's repair 2) one part in brackets or quotes
        # or beside the mark.
        written = ""
        if several:
            written = (
                f"{_sayable(several, len(present), floor)} hold "
                f"{_LIST_MARKS_SAID[mark]} between two or more parts"
            )
        if single:
            if written:
                written = f"{written}, and "
            written = (
                f"{written}{_sayable(single, len(present), floor)} hold one "
                f"part in brackets or quotes or beside {_LIST_MARKS_SAID[mark]}"
            )
        found += [
            Question(
                name,
                role,
                BECAUSE_LISTED_RECORD_NUMBERS,
                f"{len(present)} values, and "
                f"{written}; "
                f"{_LISTED_SAID[why]}, which is how a list of record "
                f"numbers is written and also how a list of codes is. Does "
                f"a cell hold several codes or labels, or several record "
                f"numbers?",
                _listed_choices(role, floor),
                ANSWER_KEEP,
            )
        ]
    return found


def _listed_choices(role: str, floor: int) -> "list[Choice]":
    """The three answers a list of record numbers may take (plan P4-D424).

    `keep` first, as the person question puts it: it is what standing
    still gives, the reading the column already has, and it says what
    that reading publishes -- a column read as numbers publishes its
    numbers' statistics, not its values (Codex's item 3 of lane HX4's
    review: `keep` on a column read as `count` promised values and their
    counts). `code` reads the column as the checklist's `code` does, and
    `identifier` as a record number, which publishes no value.
    """
    kept = _publishes_under(ANSWER_KEEP, role, floor)
    if role in NUMERIC_ROLES:
        kept = f"what it publishes now: {_publishes_under(ANSWER_MEASUREMENT, role, floor)}"
    return [
        Choice(
            ANSWER_KEEP,
            "several codes or labels in a cell, and the reading it has now "
            "is right",
            kept,
        ),
        Choice(
            ANSWER_CODE,
            "several codes of a coding system in a cell, such as diagnoses, "
            "procedures or medicines, where each value stands for a thing "
            "and repeats because that thing is recorded on many rows",
            _publishes_under(ANSWER_CODE, role, floor),
        ),
        Choice(
            ANSWER_IDENTIFIER,
            "several record numbers in a cell -- of people, visits, "
            "samples or documents -- which nothing should publish",
            _publishes_under(ANSWER_IDENTIFIER, role, floor),
        ),
    ]


# THE QUESTION OF A COLUMN OF SENTENCES (lane NOTES, plan P4-D481; the
# orchestrator's LANE NOTES RULINGS 1 (3), (5) and (6)). ONE QUESTION ABOUT
# THE DATA, put to each column the description reads as free text for its
# sentences (`taxonomy.EVIDENCE_SENTENCES_AS_TEXT`) and not answered
# before: is it free text, or record numbers? Unanswered, it stays free
# text -- only how long its values are, how many words they hold and how
# often they repeat -- which is the safe reading and the README's promise
# for a note column. Its words name no value: the counts it says are the
# description's own (the cells, the different values, the words a value
# holds on average). COUNTING THE PHRASES AS LABELS IS NOT OFFERED: the
# screened publication left the lane under the size valve of RULINGS 1 (3)
# for lane NOTES-b, and the question says so. It stands in place of the
# question about levels few people hold, which a column of sentences no
# longer raises (its hold gives way to free text), so a physician answers
# one question for such a column.
_SENTENCES_EVIDENCE = taxonomy.rendered(taxonomy.EVIDENCE_SENTENCES_AS_TEXT, ())


def sentence_questions(
    document: "dict[str, object]", answered: "tuple[str, ...]", floor: int
) -> "list[Question]":
    """The question put to each column the description reads as free text for its sentences (plan P4-D481).

    ``answered`` names the columns whose question was answered `text` here
    or in an earlier round, which are asked nothing; a column answered
    `identifier` is held as record numbers and no longer reads so.
    Guarantees: a fixed function of the arguments, in the description's
    column order. Raises nothing. No I/O, and no cell of any column
    appears in what it returns.
    """
    blocks = document["columns"]
    if not isinstance(blocks, list):
        return []
    found: "list[Question]" = []
    for block in blocks:
        if not isinstance(block, dict):
            continue
        name = f"{block['name']}"
        if name in answered:
            continue
        if "detection_evidence" not in block or block["detection_evidence"] != _SENTENCES_EVIDENCE:
            continue
        role = f"{block['role']}"
        present = block["n_present"] if "n_present" in block else 0
        distinct = block["n_distinct"] if "n_distinct" in block else 0
        words = block["words"] if "words" in block else None
        mean_words = 0
        if isinstance(words, dict) and "mean" in words:
            mean = words["mean"]
            if isinstance(mean, (int, float)):
                mean_words = int(mean + 0.5)
        found += [
            Question(
                name,
                role,
                BECAUSE_SENTENCES,
                f"{present} values, {distinct} of them different, about "
                f"{mean_words} words each on average; half or more of them "
                f"are sentences -- three words or more with a full stop, a "
                f"question or exclamation mark, a colon or a semicolon, or a "
                f"line break -- which is how a note or a comment is written, "
                f"and a note can hold a name, a date or a place. Until this "
                f"question is answered the column is treated as free text: "
                f"only how long its values are, how many words they hold and "
                f"how often they repeat are written, and the twin writes "
                f"made-up text of those lengths. Is it free text, or record "
                f"numbers? (Publishing its phrases that many patients share "
                f"is not offered yet.)",
                _sentence_choices(role, floor),
                ANSWER_TEXT,
            )
        ]
    return found


def _sentence_choices(role: str, floor: int) -> "list[Choice]":
    """The two answers the question of a column of sentences offers (plan P4-D481)."""
    return [
        Choice(
            ANSWER_TEXT,
            "free text: notes, comments or remarks written in sentences, "
            "which nothing should publish word for word",
            _publishes_under(ANSWER_TEXT, role, floor),
        ),
        Choice(
            ANSWER_IDENTIFIER,
            "record numbers: each value names a record -- of a person, a "
            "visit, a sample or a document -- which nothing should publish",
            _publishes_under(ANSWER_IDENTIFIER, role, floor),
        ),
    ]


# THE SAFE HARBOR QUESTION (plan P4-D427; the owner's Z1 sentence of
# 2026-10-16, verbatim in plan-dec/OWNER-ANSWERS.md; lane ZR-b's page,
# ZS.3). ONE question, about the data and never the analysis, put in the
# questions file to a column the Safe Harbor top-code reaches (ages, in
# any role that prints a value) and to a column held for its ZIP-shaped
# numbers, wherever no other question is put to that column (HX3's
# `code` in round one is the model: one entry, which lane CODES-2 extends
# to the other label columns). Its two
# answers are `no` and `yes`; `yes` holds the column as P4-D401 holds one
# whose question is open (its block, its twin's made-up record numbers),
# and never as a declared `--identifier`, which would make a column of
# ages or ZIP codes the table's person column and count the table in
# them (measured: 20,000 ages answered so were 86 "people", and the run
# refused the table); `no` lifts the top-code or the hold. Unanswered, a
# column the top-code reaches reads every value from 90 to 125 as 90, and
# a column of ZIP-shaped numbers is held whole.
BECAUSE_SAFE_HARBOR_AGES = "numbers-from-0-to-125-some-above-89"
BECAUSE_SAFE_HARBOR_ZIPS = "whole-numbers-of-four-or-five-figures"
BECAUSE_SAFE_HARBOR_AGES_HELD = "ages-whose-top-code-is-a-missing-value"
# ...and a few-valued column with a wide gap (lane GG, plan P4-D440; the
# stand-ins page's ZS.4): its own numbers are listed only after `no`.
BECAUSE_SAFE_HARBOR_FEW_VALUES = "few-numbers-with-a-wide-gap-among-them"
# ...and a column of mixed values holding dates in disguise (lane CZ-H,
# plan P4-D446): unanswered or `yes`, those values are read as blank
# cells and the column's other values are described as before; `no`
# describes it as before, those values among them.
BECAUSE_SAFE_HARBOR_DATED_VALUES = "values-that-read-as-dates-beside-other-values"
# What that question says it saw, and what tells its answer from the age or
# ZIP question's in a questions file: `no` to it frees those values alone,
# and `no` to the other frees its top-code or ZIP hold alone (the
# orchestrator's LANE CZ-H RULINGS 6 (1), item 3).
SAFE_HARBOR_DATES_SEEN = "beside its other values, read as dates"
SAFE_HARBOR_DATES_KEPT_SAW = (
    "You gave this answer in an earlier run to the question about the values "
    f"that, {SAFE_HARBOR_DATES_SEEN}; it is kept here."
)
# ...AND WHAT TELLS THE QUESTION ON AGES (plan P4-D772): its `yes` says that the values are ages of people, which stay
# published below the top code; the column's other Safe Harbor questions say `yes: no value of this column is published`.
# A kept `yes` carries the words of its own question into the next round's file, so that it means there what it meant when it
# was given; one kept by an earlier version carries neither.
SAFE_HARBOR_AGES_KEPT_SAW = (
    "You gave this answer in an earlier run to the question whether these are ages of people; it is kept here."
)
SAFE_HARBOR_YES_KEPT_SAW = (
    "You gave this answer in an earlier run to the question whether a value of this column could name a person, a place, a "
    "date or a record; it is kept here."
)
# ...and a label column holding values too few rows hold (lane CODES-2, plan
# P4-D471; the owner's answer Z1 = B, the zoo plan's 2.3 paths (i) and
# (iii)): unanswered it is described as before, `no` names those values
# beside their pooled total, without their counts, and `yes` holds it.
BECAUSE_SAFE_HARBOR_RARE_NAMES = "values-too-few-rows-hold-of-a-column-of-labels"
SAFE_HARBOR_REASONS = (
    BECAUSE_SAFE_HARBOR_AGES, BECAUSE_SAFE_HARBOR_ZIPS,
    BECAUSE_SAFE_HARBOR_AGES_HELD, BECAUSE_SAFE_HARBOR_FEW_VALUES,
    BECAUSE_SAFE_HARBOR_DATED_VALUES, BECAUSE_SAFE_HARBOR_RARE_NAMES,
)
# ...AND LANE SH2'S (plan P4-D434): years of birth top-coded, and the
# columns held whole for years that are also ZIP-shaped, dates so early,
# a name that says it holds places, ZIP codes cut to three figures,
# device numbers and ZIP codes read as counted dates -- each the same one
# question, its own sentence saying what was seen.
BECAUSE_SAFE_HARBOR_YEARS = "four-figure-years-some-showing-an-age-over-89"
BECAUSE_SAFE_HARBOR_YEARS_HELD = "four-figure-numbers-as-years-or-zip-codes"
BECAUSE_SAFE_HARBOR_DATES = "dates-some-showing-an-age-over-89"
BECAUSE_SAFE_HARBOR_PLACES = "a-name-that-says-places"
BECAUSE_SAFE_HARBOR_ZIP3 = "zip-codes-cut-to-three-figures"
BECAUSE_SAFE_HARBOR_DEVICES = "device-identifiers"
BECAUSE_SAFE_HARBOR_ZIP_DATES = "zip-shaped-numbers-read-as-counted-dates"
BECAUSE_SAFE_HARBOR_YEARS_BESIDE = "four-figure-years-beside-other-numbers"
# ...and, from lane SH2's close round, latitudes and longitudes (its
# ADDENDUM 3) and places written beside their states (its RULINGS 2 (3)).
BECAUSE_SAFE_HARBOR_COORDINATES = "latitudes-or-longitudes"
BECAUSE_SAFE_HARBOR_CITY_STATES = "places-beside-their-states"
# ...and a column holding levels few people hold whose shape cannot tell a code
# from an identifier (lane PL, plan P4-D453): `no` pools those levels and keeps
# the others.
BECAUSE_SAFE_HARBOR_FEW_PEOPLE = "levels-few-people-hold-of-an-unclear-column"
# ...and, from lane SH3 (plan P4-D454), a name that says a house,
# apartment, unit or suite number.
BECAUSE_SAFE_HARBOR_ADDRESS_PARTS = "a-name-that-says-parts-of-an-address"
# ...and, from lane CZ-F (plan P4-D478), persons' names: a column whose
# values are mostly names written whole, and one whose name says it holds
# a person's name and whose values are written as names are, each held
# whole and put the same one question, its own sentence saying what was
# seen.
BECAUSE_SAFE_HARBOR_PERSONS_NAMES = "persons-names-written-whole"
BECAUSE_SAFE_HARBOR_NAMED_AS_NAMES = "a-name-that-says-persons-names"
PERSONS_NAMES_REASONS = (
    BECAUSE_SAFE_HARBOR_PERSONS_NAMES, BECAUSE_SAFE_HARBOR_NAMED_AS_NAMES,
)
# ...and the identifier forms (plan P4-D445, lane CZ-A): numbers and codes
# given to one person or one device, each held whole and put the same one
# question, its own sentence saying what was seen.
BECAUSE_SAFE_HARBOR_SOCIAL_SECURITY = "social-security-numbers"
BECAUSE_SAFE_HARBOR_BENEFICIARIES = "beneficiary-identifiers"
BECAUSE_SAFE_HARBOR_NAMES_WITH_NUMBERS = "names-beside-record-numbers"
BECAUSE_SAFE_HARBOR_TOKENS = "opaque-tokens"
BECAUSE_SAFE_HARBOR_DEVICE_NAMES = "a-name-that-says-device-numbers"
BECAUSE_SAFE_HARBOR_ACCESSIONS = "accession-numbers"
BECAUSE_SAFE_HARBOR_UNIT_NUMBERS = "blood-unit-numbers"
BECAUSE_SAFE_HARBOR_LONG_NUMBERS = "numbers-of-fifteen-figures-or-more"
IDENTIFIER_FORM_REASONS = (
    BECAUSE_SAFE_HARBOR_SOCIAL_SECURITY, BECAUSE_SAFE_HARBOR_BENEFICIARIES,
    BECAUSE_SAFE_HARBOR_NAMES_WITH_NUMBERS, BECAUSE_SAFE_HARBOR_TOKENS,
    BECAUSE_SAFE_HARBOR_DEVICE_NAMES, BECAUSE_SAFE_HARBOR_ACCESSIONS,
    BECAUSE_SAFE_HARBOR_UNIT_NUMBERS, BECAUSE_SAFE_HARBOR_LONG_NUMBERS,
)
# ...and the value readers (plan P4-D472, lane CZ-E): a column held by what
# its values are -- levels holding a person's name, a telephone number, a
# date or a record number in their words, area codes, a coordinate pair in
# one cell, network addresses -- each held whole and put the same one
# question, its own sentence saying what was seen.
BECAUSE_SAFE_HARBOR_IDENTIFIER_WORDS = "levels-holding-identifier-words"
BECAUSE_SAFE_HARBOR_AREA_CODES = "area-codes-smaller-than-a-state"
BECAUSE_SAFE_HARBOR_COORDINATE_PAIRS = "coordinate-pairs-in-one-cell"
BECAUSE_SAFE_HARBOR_NETWORK_ADDRESSES = "network-addresses"
BECAUSE_SAFE_HARBOR_DEVICE_SERIALS = "device-serial-numbers"
VALUE_READER_REASONS = (
    BECAUSE_SAFE_HARBOR_IDENTIFIER_WORDS, BECAUSE_SAFE_HARBOR_AREA_CODES,
    BECAUSE_SAFE_HARBOR_COORDINATE_PAIRS, BECAUSE_SAFE_HARBOR_NETWORK_ADDRESSES,
    BECAUSE_SAFE_HARBOR_DEVICE_SERIALS,
)
SH2_SAFE_HARBOR_REASONS = (
    BECAUSE_SAFE_HARBOR_YEARS, BECAUSE_SAFE_HARBOR_YEARS_HELD,
    BECAUSE_SAFE_HARBOR_DATES, BECAUSE_SAFE_HARBOR_PLACES,
    BECAUSE_SAFE_HARBOR_ZIP3, BECAUSE_SAFE_HARBOR_DEVICES,
    BECAUSE_SAFE_HARBOR_ZIP_DATES, BECAUSE_SAFE_HARBOR_YEARS_BESIDE,
    BECAUSE_SAFE_HARBOR_COORDINATES, BECAUSE_SAFE_HARBOR_CITY_STATES,
    BECAUSE_SAFE_HARBOR_FEW_PEOPLE,
    BECAUSE_SAFE_HARBOR_ADDRESS_PARTS,
) + IDENTIFIER_FORM_REASONS + PERSONS_NAMES_REASONS + VALUE_READER_REASONS
# ...of which the reasons that hold a column whole: its question is put
# alone, every other question of the column waiting for `no` (lane SH2's
# repair 1, Codex item 4).
SH2_HELD_REASONS = (
    BECAUSE_SAFE_HARBOR_YEARS_HELD, BECAUSE_SAFE_HARBOR_DATES,
    BECAUSE_SAFE_HARBOR_PLACES, BECAUSE_SAFE_HARBOR_ZIP3,
    BECAUSE_SAFE_HARBOR_DEVICES, BECAUSE_SAFE_HARBOR_ZIP_DATES,
    BECAUSE_SAFE_HARBOR_YEARS_BESIDE, BECAUSE_SAFE_HARBOR_COORDINATES,
    BECAUSE_SAFE_HARBOR_CITY_STATES, BECAUSE_SAFE_HARBOR_FEW_PEOPLE,
    BECAUSE_SAFE_HARBOR_ADDRESS_PARTS,
) + IDENTIFIER_FORM_REASONS + PERSONS_NAMES_REASONS + VALUE_READER_REASONS
# Each of lane SH2's holds (`taxonomy.SAFE_HARBOR_HOLDS`) and the reason
# its question gives.
_HELD_BECAUSE: "dict[str, str]" = {
    taxonomy.HELD_YEARS: BECAUSE_SAFE_HARBOR_YEARS_HELD,
    taxonomy.HELD_YEARS_BESIDE: BECAUSE_SAFE_HARBOR_YEARS_BESIDE,
    taxonomy.HELD_DATES: BECAUSE_SAFE_HARBOR_DATES,
    taxonomy.HELD_PLACES: BECAUSE_SAFE_HARBOR_PLACES,
    taxonomy.HELD_ZIP3: BECAUSE_SAFE_HARBOR_ZIP3,
    taxonomy.HELD_DEVICES: BECAUSE_SAFE_HARBOR_DEVICES,
    taxonomy.HELD_ZIP_DATES: BECAUSE_SAFE_HARBOR_ZIP_DATES,
    taxonomy.HELD_COORDINATES: BECAUSE_SAFE_HARBOR_COORDINATES,
    taxonomy.HELD_CITY_STATES: BECAUSE_SAFE_HARBOR_CITY_STATES,
    taxonomy.HELD_LEVELS_OF_FEW_PEOPLE: BECAUSE_SAFE_HARBOR_FEW_PEOPLE,
    taxonomy.HELD_ADDRESS_PARTS: BECAUSE_SAFE_HARBOR_ADDRESS_PARTS,
    taxonomy.HELD_PERSONS_NAMES: BECAUSE_SAFE_HARBOR_PERSONS_NAMES,
    taxonomy.HELD_NAMED_AS_PERSONS_NAMES: BECAUSE_SAFE_HARBOR_NAMED_AS_NAMES,
    taxonomy.HELD_SOCIAL_SECURITY: BECAUSE_SAFE_HARBOR_SOCIAL_SECURITY,
    taxonomy.HELD_BENEFICIARIES: BECAUSE_SAFE_HARBOR_BENEFICIARIES,
    taxonomy.HELD_NAMES_WITH_NUMBERS: BECAUSE_SAFE_HARBOR_NAMES_WITH_NUMBERS,
    taxonomy.HELD_TOKENS: BECAUSE_SAFE_HARBOR_TOKENS,
    taxonomy.HELD_DEVICE_NAMES: BECAUSE_SAFE_HARBOR_DEVICE_NAMES,
    taxonomy.HELD_ACCESSIONS: BECAUSE_SAFE_HARBOR_ACCESSIONS,
    taxonomy.HELD_UNIT_NUMBERS: BECAUSE_SAFE_HARBOR_UNIT_NUMBERS,
    taxonomy.HELD_LONG_NUMBERS: BECAUSE_SAFE_HARBOR_LONG_NUMBERS,
    taxonomy.HELD_IDENTIFIER_WORDS: BECAUSE_SAFE_HARBOR_IDENTIFIER_WORDS,
    taxonomy.HELD_AREA_CODES: BECAUSE_SAFE_HARBOR_AREA_CODES,
    taxonomy.HELD_COORDINATE_PAIRS: BECAUSE_SAFE_HARBOR_COORDINATE_PAIRS,
    taxonomy.HELD_NETWORK_ADDRESSES: BECAUSE_SAFE_HARBOR_NETWORK_ADDRESSES,
    taxonomy.HELD_DEVICE_SERIALS: BECAUSE_SAFE_HARBOR_DEVICE_SERIALS,
}
ANSWER_SAFE_HARBOR_NO = "no"
ANSWER_SAFE_HARBOR_YES = "yes"
# THE UNIT OF AN AGE, ASKED INSIDE THE SAFE HARBOR QUESTION (lane SH3, plan
# P4-D454; THE OWNER ON QUESTIONS (2) and (4): one short question about the
# data, never a second): a column of ages whose cells and name state no
# unit offers each unit beside `no` and `yes`, and the unit answered is
# its reading, its top-code at that unit's mark.
# ...and, since lane SH3's repair (the orchestrator's LANE SH3 RULINGS 1
# (1) and 2 (1)), `years` among them: a column whose cells and name state
# no unit is read in years until its unit is answered, and a column of
# ages its values alone show is top-coded on a unit answered (`yes`
# alone holds it, as before).
AGE_UNIT_ANSWERS = {"years": 90, "months": 1080, "weeks": 4695, "days": 32871}
# What a column the top-code reaches is read as while its question is open.
SAFE_HARBOR_TOP_CODED = "top-coded"
# What each class of the question covers, in the words of 45 CFR
# 164.514(b)(2)(i) (lane ZR-b's ZS.3). No value of the table is in it.
SAFE_HARBOR_CLASSES = (
    "In the words of the HIPAA Safe Harbor rule (45 CFR 164.514(b)(2)(i)): "
    "a person is a patient or a patient's relative, employer or household "
    "member, by name, initials or any mark; a place smaller than a state is "
    "a street address, city, county, precinct, or a ZIP code, or its first "
    "three figures where that area holds 20,000 people or fewer (a postcode "
    "of another country likewise); a birth date includes any date of a "
    "person other than its year, and an age over 89 years, or any date that "
    "shows one; the numbers include medical record, health-plan, account, "
    "certificate or licence, vehicle, device and serial numbers, telephone, "
    "fax and social security numbers, e-mail, web and internet addresses, "
    "and any other number or code given to one person. A clinician's "
    "provider number names a provider, not the patient."
)
# `no` is true of a measurement too (the orchestrator's LANE SH ADDENDUM
# 1 (4): a pulse of 50 to 120 is neither a code nor a category).
_SAFE_HARBOR_NO_MEANS = (
    "none of these: the values are measurements, counts, codes or "
    "categories that name no person, place, date or record"
)
_SAFE_HARBOR_YES_MEANS = (
    "yes, or not sure: no value of this column is published, and the twin "
    "writes made-up values in its layouts"
)
# ...and for a column of ages the top-code serves (lane SH3, plan P4-D454:
# the Safe Harbor rule asks an age over 89 to be pooled, not the column
# held; held whole, a truthful `yes` lost every other statistic of it).
_SAFE_HARBOR_AGES_YES_MEANS = (
    "yes, or not sure: the values are ages of people, and the top-code stays"
)
# The unit an age is counted in, by its mark (plan P4-D454).
_UNIT_WORD_OF_MARK = {1080: "months", 4695: "weeks", 32871: "days"}


def _mark_of(written: object) -> int:
    """A block's `top_coded` as the mark of its unit (plan P4-D454): 90 where it names none of `taxonomy.TOP_CODE_MARKS`."""
    if isinstance(written, int) and not isinstance(written, bool) and written in taxonomy.TOP_CODE_MARKS:
        return written
    return taxonomy.TOP_CODE


def safe_harbor_sentence(name: str) -> str:
    """The owner's Z1 question about one column, word for word (plan P4-D427)."""
    return (
        f"Could a value of '{name}' name a person, a place smaller than a "
        f"state, a birth date, or a record, account or device number?"
    )


def _coordinates_seen(name: str) -> str:
    """Which of a coordinate's two readings held a column, as its question says it (lane ASKFIX).

    THE QUESTION SAID BOTH (lane PUBDATA, PRIME-CVD): "its name says it
    holds a latitude, a longitude or a geographic coordinate, or its
    values are decimals ..." was put to a column of systolic pressures
    written with fifteen decimals, whose name says no place. It says now
    the one that held it: the name, where it says a coordinate
    (`taxonomy.named_as_a_coordinate`), else the values read beside
    another column's (`taxonomy.coordinates_held`), and that a measurement
    written with many decimals looks the same. Guarantees: a fixed
    function of the name. Raises TypeError for a name that is not text.
    No I/O.
    """
    if taxonomy.named_as_a_coordinate(name):
        return "its name says it holds a latitude, a longitude or a geographic coordinate"
    return (
        "its name says no place, but its values are decimals of three places "
        "or more inside the ranges a latitude (-90 to 90) and a longitude "
        "(-180 to 180) keep, beside another column of such decimals, as a map "
        "position is written -- a measurement written with many decimals "
        "looks the same"
    )


def _sh2_seen(reason: str, cutoff: int, held: str, name: str) -> str:
    """What lane SH2's question says it saw of a column (plan P4-D434), naming no value of it.

    ``cutoff`` is the latest year that shows an age of 90 or more in the
    year the description is made, ``cutoff`` plus 90; ``name``, the
    column's, says which of a coordinate's two readings held it.
    """
    made = cutoff + taxonomy.TOP_CODE
    early = (
        f"some are {cutoff} or earlier, which as years of birth show an age of "
        f"{taxonomy.TOP_CODE} or more in {made}, the year this release of "
        f"synthtwin judges ages by"
    )
    if reason == BECAUSE_SAFE_HARBOR_YEARS:
        return (
            f"its numbers, placeholders and words set aside, are four-figure "
            f"years up to {made}, written alone or beside a word, and {early}; "
            f"until this question is answered "
            f"every year up to {cutoff} is read as {cutoff} (\"{cutoff} or "
            f"earlier\") in the description, its summary and the twin, and "
            f"placeholders and words are kept as written"
        )
    if reason == BECAUSE_SAFE_HARBOR_YEARS_BESIDE:
        return (
            f"its numbers, placeholders and words set aside, are mostly "
            f"four-figure years up to {made} -- written alone or beside a word "
            f"-- and {early}; beside them stand other numbers (years written "
            f"in two figures, say) that pooling the years would leave "
            f"showing them; {held}"
        )
    if reason == BECAUSE_SAFE_HARBOR_YEARS_HELD:
        return (
            f"its numbers, placeholders and words set aside, are four-figure "
            f"whole numbers, as years are written -- {early} -- and as ZIP "
            f"codes that lost their leading zero are written; {held}"
        )
    if reason == BECAUSE_SAFE_HARBOR_DATES:
        return (
            f"it holds dates, some in {cutoff} or earlier, which as dates of "
            f"birth show an age of {taxonomy.TOP_CODE} or more in {made}, the "
            f"year this release of synthtwin judges ages by, and a year of birth "
            f"so early is part of a birth date; {held}"
        )
    if reason == BECAUSE_SAFE_HARBOR_PLACES:
        return (
            f"its name says it may hold places (a city, county, town, street, "
            f"address, precinct or the like), and a place smaller than a state "
            f"names where a person lives or was born; {held}"
        )
    if reason == BECAUSE_SAFE_HARBOR_ADDRESS_PARTS:
        return (
            f"its name says it may hold a part of a street address (a house, "
            f"apartment, unit or suite number), and a street address names "
            f"where a person lives; {held}"
        )
    if reason == BECAUSE_SAFE_HARBOR_ZIP3:
        return (
            f"some of its values are three figures and two marks, as a ZIP "
            f"code cut to its first three figures is written; {held}"
        )
    if reason == BECAUSE_SAFE_HARBOR_COORDINATES:
        return (
            f"{_coordinates_seen(name)}; a coordinate is a place's equivalent "
            f"geocode, and names a place smaller than a state; {held}"
        )
    if reason == BECAUSE_SAFE_HARBOR_CITY_STATES:
        return (
            f"most of its values are a place, a comma and the two-letter code "
            f"of a state (as 'City, ST' is written), and a city or town names "
            f"a place smaller than a state; {held}"
        )
    if reason == BECAUSE_SAFE_HARBOR_FEW_PEOPLE:
        return (
            f"each row belongs to a person, some of its values are shared "
            f"by too few people to show, and neither its name nor its values "
            f"tell whether it is a list of codes or something about a person, "
            f"such as a plan number, an account number or a name; "
            f"{held}"
        )
    if reason in PERSONS_NAMES_REASONS:
        return f"{_persons_names_seen(reason)}; {held}"
    if reason in IDENTIFIER_FORM_REASONS:
        return f"{_identifier_form_seen(reason)}; {held}"
    if reason in VALUE_READER_REASONS:
        return f"{_value_reader_seen(reason)}; {held}"
    if reason == BECAUSE_SAFE_HARBOR_DEVICES:
        return (
            f"some of its values are unique device identifiers -- GS1's mark "
            f"(01) and fourteen figures, or HIBCC's or ICCBBA's forms, with or "
            f"without a lot, an expiry or a serial number after them -- and a "
            f"device number is given to one device a person carries or was "
            f"treated with; {held}"
        )
    return (
        f"it is read as dates counted from a day, and its numbers, "
        f"placeholders and words set aside, are whole numbers of five "
        f"figures, as ZIP codes are written, each count naming one date; "
        f"{held}"
    )


def _value_reader_seen(reason: str) -> str:
    """What the Safe Harbor question says it saw of a column held by the value readers (plan P4-D472), naming no value."""
    if reason == BECAUSE_SAFE_HARBOR_IDENTIFIER_WORDS:
        return (
            "some of its values shared by enough rows to be published are "
            "written in words that hold a name after a title or "
            "after a word (Dr, Mrs, wife), initials, a family name and an "
            "initial, a telephone number, a month and a day, a run of "
            f"{taxonomy.IDENTIFIER_WORD_FIGURES} figures or more, an age of "
            "90 or more written in words (94 yo, aged 97), a network "
            "address, or a latitude and a longitude, as a remark, "
            "a list of names or a label naming a person may be written, and "
            "such a value names a person, a date, a record, a device or a "
            "place wherever it is published"
        )
    if reason == BECAUSE_SAFE_HARBOR_AREA_CODES:
        return (
            "most of its values are whole numbers of ten to twelve figures "
            "that open with a state's two-figure code, its leading nought "
            "kept or lost, as the code of a census tract or block group is "
            "written, and such a code names an area smaller than a state"
        )
    if reason == BECAUSE_SAFE_HARBOR_COORDINATE_PAIRS:
        return (
            "some of its values -- most of them, or one value shared by "
            "enough rows to be published -- are a latitude and a longitude "
            "written in one cell -- two decimals of three places or more "
            "inside the ranges a latitude (-90 to 90) and a longitude (-180 "
            "to 180) keep, parted by a comma or a space -- and a coordinate "
            "is a place's equivalent geocode, naming a place smaller than a "
            "state"
        )
    if reason == BECAUSE_SAFE_HARBOR_DEVICE_SERIALS:
        return (
            "most of its values are written as a device's serial number is -- "
            "one word of capitals and figures, six figures or more, groups "
            "joined by a dash or not -- and many different ones stand in it, "
            "and a serial number is given to one device a person carries or "
            "was treated with"
        )
    return (
        "some of its values -- most of them, or one value shared by enough "
        "rows to be published -- are network addresses -- four numbers from "
        "0 to 255 parted by points, groups of hexadecimal characters parted "
        "by colons, or a device's hardware address -- and an internet "
        "address or a hardware address is given to one device a person uses"
    )


def _identifier_form_seen(reason: str) -> str:
    """What the Safe Harbor question says it saw of a column held for an identifier form (plan P4-D445), naming no value."""
    if reason == BECAUSE_SAFE_HARBOR_SOCIAL_SECURITY:
        return (
            "some of its values are written as social security numbers are "
            "-- three, two and four figures joined by a dash, a space or a "
            "long dash, a letter after them or not -- and a social security "
            "number is given to one person, a patient's relative or "
            "household member among them"
        )
    if reason == BECAUSE_SAFE_HARBOR_BENEFICIARIES:
        return (
            "some of its values are written in the eleven-character layout "
            "of a health plan's beneficiary identifier (a figure, letters "
            "and figures in fixed places), and a beneficiary identifier is "
            "given to one person"
        )
    if reason == BECAUSE_SAFE_HARBOR_NAMES_WITH_NUMBERS:
        # ...EVERY FORM THE RULE HOLDS, IN WORDS THAT FIT IT (lane CZ-A2's
        # repair 2, Codex's item 5): a name joined to a record number by one
        # mark, the number first or last, of five figures or more, was told
        # the words of the bracketed form alone.
        return (
            "some of its values are a person's name beside a record number: "
            "a name written family name first, a comma and a given name, "
            "beside a number of six figures or more in brackets or after a "
            "number sign; or the parts of a name (a family name, given names "
            "or initials) and a record number joined by one mark -- a comma, "
            "a semicolon, a bar, a tab, a caret or an underscore -- the "
            "number written first or last, five figures or more, with a "
            "short label before it or none and a flag of one or two letters "
            "after it or none; and both a person's name and a record number "
            "name one person"
        )
    if reason == BECAUSE_SAFE_HARBOR_TOKENS:
        return (
            "most of its values are opaque tokens -- 32 or 64 hexadecimal "
            "characters, or 22 to 44 base64 characters -- as a system writes "
            "a key it issued, and a key issued to one person or record names "
            "it"
        )
    if reason == BECAUSE_SAFE_HARBOR_DEVICE_NAMES:
        return (
            "its name says it holds a device's lot or serial number, and a "
            "device's serial number names one device a person carries or was "
            "treated with"
        )
    if reason == BECAUSE_SAFE_HARBOR_ACCESSIONS:
        return (
            "most of its values are written as accession numbers are -- one "
            "to three capitals, a two-figure year and a sequence, in one or "
            "more layouts -- and an accession number is given to one "
            "person's specimen"
        )
    if reason == BECAUSE_SAFE_HARBOR_UNIT_NUMBERS:
        return (
            "most of its values are written as blood-unit numbers are in the "
            "ISBT 128 layout -- a facility code, a two-figure year, a "
            "six-figure sequence, then flag figures, a check character or "
            "both -- and a unit number is given to one donation"
        )
    # ...A POSSIBLE IDENTIFIER, NEVER A CERTAIN ONE (lane CZ-A's repair 2,
    # Codex item 5): a duration counted in nanoseconds is a measurement as
    # long, so the words say what such a number may be, and the hold stays.
    return (
        f"some of its values are whole numbers of "
        f"{taxonomy.LONG_NUMBER_FIGURES_ON_ONE_CELL} figures or more -- "
        f"written in figures, or in the exponent form a spreadsheet stores "
        f"a number cell in -- or most of them of "
        f"{taxonomy.LONG_NUMBER_FIGURES} or more; a float keeps about "
        f"fifteen figures, so they are read as text of their own widths, "
        f"never as numbers, and a number so long may be a record, account "
        f"or claim number given to one person, or a measurement counted in "
        f"small units, such as a duration in nanoseconds"
    )


def _persons_names_seen(reason: str) -> str:
    """What the Safe Harbor question says it saw of a column held for persons' names (plan P4-D478), naming no value.

    It says what was LOOKED AT: the different values read, every one or,
    where the column holds more than the reader reads, a sample of them
    drawn by a fixed rule from the values themselves, whatever the order of
    the rows (lane CZ-F's repair 2, Codex's item 3; the sample by rank of
    lane CZ-G-b, plan P4-D494 item 2), and those met in cells spread over
    the whole column, each as often as its rows (lane CZ-F's walk, kept
    beside the sample by lane CZ-G-b's repair 1); the value arm's share,
    half or more (item 1; two in three in the walk), and the heading arm's,
    most; and the shapes read, the name field cut at `^` and the small
    words of a family name among them (Codex's item 5).
    """
    read = (
        f"of its different values read -- every one, or, where it holds more "
        f"than {taxonomy.PERSONS_NAMES_READ_AT_MOST:,}, a sample of "
        f"{taxonomy.PERSONS_NAMES_READ_AT_MOST:,} drawn by a fixed rule from "
        f"the values themselves, whatever the order of the rows, and "
        f"{taxonomy.PERSONS_NAMES_READ_AT_MOST:,} met in cells spread over the "
        f"whole column, each as often as its rows --"
    )
    if reason == BECAUSE_SAFE_HARBOR_PERSONS_NAMES:
        return (
            f"{read} half or more, and {taxonomy.NAMES_AT_LEAST} or more, are written "
            f"as a person's name is written whole: a family name, a comma and "
            f"a given name; a given name and a family name; or a health "
            f"message's name field, its parts cut at ^, the family name first; "
            f"with initials, a suffix or a title or none, every word opening "
            f"with a capital but the small words a family name may hold before "
            f"it, such as de or van, or the whole name in capitals; and a name "
            f"names one person wherever it is published, a patient, a relative "
            f"or a clinician"
        )
    return (
        f"its name says it holds a person's name -- a patient's, a "
        f"relative's or a clinician's, such as a surgeon or an attending -- "
        f"and, {read} most are written as names are, however few they are: "
        f"whole, as a family name and its initials, or as a family name "
        f"alone, each word opening with a capital but the small words a "
        f"family name may hold before it, such as de or van, or in capitals, "
        f"a suffix such as Jr after it or none, or as a health message's "
        f"name field cut at ^; and a name names one person wherever it is "
        f"published"
    )


def _safe_harbor_question(
    name: str, role: str, reason: str, cutoff: int = 0, mark: int = taxonomy.TOP_CODE,
    offer_units: bool = False, established: bool = True, bands: bool = False, kept: bool = False,
) -> Question:
    """The Safe Harbor question put to one column (plan P4-D427; lane SH2's reasons, P4-D434).

    ``mark``: for a column of ages, the mark of the unit they are counted
    in (`taxonomy.AGE_MARKS`, plan P4-D454), 90 for years; ``offer_units``:
    neither its cells nor its name state the unit, so each unit of
    `AGE_UNIT_ANSWERS` is offered as an answer too (lane SH3's repair,
    the orchestrator's LANE SH3 RULINGS 1 (3) and 2 (1)); ``established``:
    something beside its values -- a unit in its cells, its name -- says
    it holds ages, so the answer `yes` keeps its top-code (lane SH3): the
    top-code is what the Safe Harbor rule asks of an age, and holding the
    whole column lost every other statistic of it. Where its values alone
    read as ages, `yes` holds it whole, as before lane SH3 (RULINGS 1
    (1): an answer keeps the meaning it had when it was given), and a
    unit answered top-codes it. ``bands``: the column's values are bands
    of ages (plan P4-D472, `taxonomy.an_age_band`), its bands from 90
    pooled into one, and the sentences say so. ``kept``: those bands are
    kept as the table writes them, only one of them holding the ages of 90
    or more (`taxonomy.age_groups_kept_in_labels`; the owner's rulings of
    2026-12-11), and the sentences say that instead.
    """
    yes_means = _SAFE_HARBOR_YES_MEANS
    yes_publishes = "no value of the column: it is held as a record number is"
    units: "list[Choice]" = []
    ages = (
        f"its numbers, placeholders and words set aside, are between 0 and "
        f"{taxonomy.TOP_CODE_REACH_CEILING}, and some are above "
        f"{taxonomy.TOP_CODE_LAST_AGE} or few people hold one of the youngest or "
        f"oldest of them, as ages are written (a unit word after "
        f"a number, such as years, is read with it), and an age over "
        f"{taxonomy.TOP_CODE_LAST_AGE} is part of a birth date"
    )
    held = (
        "until this question is answered the column is held back: it is "
        "described as record numbers and none of its values is published"
    )
    if reason in SH2_SAFE_HARBOR_REASONS:
        seen = _sh2_seen(reason, cutoff, held, name)
        unanswered = (
            SAFE_HARBOR_TOP_CODED
            if reason == BECAUSE_SAFE_HARBOR_YEARS
            else ANSWER_SAFE_HARBOR_YES
        )
        lifted = (
            f"the column as it is read without the top-code: its points, mode "
            f"and tails, years up to {cutoff} among them"
            if reason == BECAUSE_SAFE_HARBOR_YEARS
            else (
                "the values many people hold, with how many rows hold each; "
                "the values too few people hold are counted together and "
                "never named, and the twin writes made-up values in their place"
            )
            if reason == BECAUSE_SAFE_HARBOR_FEW_PEOPLE
            else (
                "what its reading publishes: for labels, their levels; for "
                "numbers, their points, mode and tails; for dates, their "
                "percentiles and tails"
            )
        )
    elif reason == BECAUSE_SAFE_HARBOR_AGES and kept:
        # ...AGES WRITTEN AS GROUPS, ONE HOLDING THE AGES OF 90 OR MORE (the
        # owner's rulings of 2026-12-11): every group is kept as written. Put
        # before the ages counted in another unit, `kept` being the
        # description's own reading of its groups
        # (`taxonomy.age_groups_kept_in_block`): an `age_in_months` column
        # whose year groups are kept was said capped at 1,080 (Codex's review
        # of release 40g, item 6).
        seen = (
            f"its values are groups of ages (a first and a last age joined by a "
            f"dash or a word, or a first age and over, a unit word after them "
            f"or not), and only one group holds ages over "
            f"{taxonomy.TOP_CODE_LAST_AGE}: your table already writes every age "
            f"of {taxonomy.TOP_CODE} or more in that one group, so every group is "
            f"kept as your table writes it in the description, its summary and "
            f"the twin, whatever the answer"
        )
        unanswered = SAFE_HARBOR_TOP_CODED
        lifted = (
            f"the column as your table writes it: each group, the one holding "
            f"ages over {taxonomy.TOP_CODE_LAST_AGE} among them"
        )
        yes_means = _SAFE_HARBOR_AGES_YES_MEANS
        yes_publishes = lifted
    elif reason == BECAUSE_SAFE_HARBOR_AGES and mark != taxonomy.TOP_CODE:
        # ...AGES COUNTED IN ANOTHER UNIT (plan P4-D454): its name, its
        # cells or its values say so, and its mark stands for 90 years.
        unit = _UNIT_WORD_OF_MARK[mark] if mark in _UNIT_WORD_OF_MARK else "another unit"
        seen = (
            f"its name or its values say it holds ages counted in {unit}, "
            f"some of {mark} {unit} or more, which is {taxonomy.TOP_CODE} years "
            f"or more, or few people hold one of the youngest or oldest of "
            f"them (a unit word after a number, such as years or days, is "
            f"read with it), and an age over {taxonomy.TOP_CODE_LAST_AGE} is part "
            f"of a birth date; unless this question is answered no every value "
            f"from {mark} {unit} is read as {mark} (\"{taxonomy.TOP_CODE} years "
            f"or more\") in the description, its summary and the twin, and "
            f"placeholders and words are kept as written"
        )
        unanswered = SAFE_HARBOR_TOP_CODED
        lifted = (
            f"the column as it is read without the top-code, its numeric "
            f"reading kept: its points, mode and tails, values of {mark} "
            f"{unit} or more among them"
        )
        yes_means = _SAFE_HARBOR_AGES_YES_MEANS
        yes_publishes = (
            f"the column read with the top-code: every value from {mark} "
            f"{unit} read as {mark}, its other values published"
        )
    elif reason == BECAUSE_SAFE_HARBOR_AGES and bands:
        # ...AGES WRITTEN AS BANDS (plan P4-D472): no number is read as 90;
        # the bands from 90 are pooled into one band past 89.
        seen = (
            f"its values are bands of ages (a first and a last age joined by a "
            f"dash or a word, or a first age and over, a unit word after them "
            f"or not), some starting past "
            f"{taxonomy.TOP_CODE_LAST_AGE}, and an age over "
            f"{taxonomy.TOP_CODE_LAST_AGE} is part of a birth date; unless this "
            f"question is answered no every band from {taxonomy.TOP_CODE}, and a "
            f"band holding {taxonomy.TOP_CODE}, is read as one band written from "
            f"{taxonomy.TOP_CODE} (or from the first age of the band holding it) "
            f"in the column's own form (\"{taxonomy.TOP_CODE} and over\") in the "
            f"description, its summary and the twin"
        )
        unanswered = SAFE_HARBOR_TOP_CODED
        lifted = (
            f"the column as it is read without the top-code: each band, those "
            f"past {taxonomy.TOP_CODE_LAST_AGE} among them"
        )
        yes_means = _SAFE_HARBOR_AGES_YES_MEANS
        yes_publishes = (
            f"the column read with the top-code: every band from "
            f"{taxonomy.TOP_CODE} read as one band, its other bands published"
        )
    elif reason == BECAUSE_SAFE_HARBOR_AGES:
        seen = (
            f"{ages}; "
            + ("unless this question is answered no" if established else "until this question is answered")
            + f" every value from "
            f"{taxonomy.TOP_CODE} to {taxonomy.TOP_CODE_REACH_CEILING} is read "
            f"as {taxonomy.TOP_CODE} (\"{taxonomy.TOP_CODE} or more\") in the "
            f"description, its summary and the twin, and placeholders and "
            f"words are kept as written"
        )
        unanswered = SAFE_HARBOR_TOP_CODED
        lifted = (
            f"the column as it is read without the top-code, its numeric "
            f"reading kept: its points, mode and tails, values above "
            f"{taxonomy.TOP_CODE_LAST_AGE} among them"
        )
        if established:
            yes_means = _SAFE_HARBOR_AGES_YES_MEANS
            yes_publishes = (
                f"the column read with the top-code: every value from "
                f"{taxonomy.TOP_CODE} read as {taxonomy.TOP_CODE}, its other values "
                f"published"
            )
        if offer_units:
            # ...NEITHER ITS CELLS NOR ITS NAME STATE THE UNIT (lane SH3's
            # repair, the orchestrator's LANE SH3 RULINGS 2 (1)): read in
            # years until it is answered, the unit is asked here, inside
            # the one question (THE OWNER ON QUESTIONS (2) and (4)).
            seen = seen + (
                "; nothing in its cells or its name states the unit of these "
                "ages, so they are read in years: if they are ages counted in "
                "years, months, weeks or days, answer that unit"
            )
            for word in AGE_UNIT_ANSWERS:
                units += [
                    Choice(
                        word,
                        f"yes: the values are ages counted in {word}",
                        f"the column read in {word}: every value from "
                        f"{AGE_UNIT_ANSWERS[word]} read as {AGE_UNIT_ANSWERS[word]}, "
                        f"its other values published",
                    )
                ]
    elif reason == BECAUSE_SAFE_HARBOR_FEW_VALUES:
        # ...IN WORDS TRUE OF EVERY SUCH COLUMN (Codex's review of lane GG,
        # item 6): a number one cell holds is left off the list, so the
        # words say the list names the numbers two cells or more hold, and
        # what the twin does with the cell of one left off.
        seen = (
            "its numbers are a few values written one way each, with a wide "
            "stretch among them that holds none, as a score beside a code "
            "for a missing answer is written; until this question is "
            "answered the column is described as it is now, and with no the "
            "description also lists the values two cells or more hold, "
            "without how many cells hold each, and the twin writes only "
            "them: a number one cell holds is left off the list, and its "
            "cell is written as one of the listed values"
        )
        unanswered = ANSWER_KEEP
        lifted = (
            "the column as it is described now, and the list of the values "
            "two cells or more hold, without counts, which the twin writes "
            "and nothing else"
        )
    elif reason == BECAUSE_SAFE_HARBOR_RARE_NAMES:
        # ...IN WORDS THAT NAME NO VALUE (lane CODES-2, plan P4-D471): what the
        # floor holds back is said as a fact about the column, and `no` says
        # what it adds; nothing of a value, a count or a row is in it.
        seen = (
            "some of its values are each shared by too few rows to show, so "
            "they are grouped together and never shown; until this question "
            "is answered the "
            "column is described as it is now, and with no the description "
            "also names those values, without how many rows hold each, "
            "beside the rows they cover together, and the twin writes them, "
            "so a list of the values written on the twin also meets the "
            "table's own"
        )
        unanswered = ANSWER_KEEP
        lifted = (
            "the column as it is described now, and the names of the values "
            "too few rows hold, without their counts, which the twin writes "
            "in their rows"
        )
    elif reason == BECAUSE_SAFE_HARBOR_DATED_VALUES:
        seen = (
            f"some of its values, {SAFE_HARBOR_DATES_SEEN}: "
            "numbers of five figures that count days, of nine or ten that "
            "count seconds or of twelve or thirteen milliseconds, or dates "
            "written as text, as an answer or a result kept "
            "under a key may be; nothing in the column says whether they "
            "are dates, so until this question is answered each such value "
            "is read as a blank cell, in the description, its summary and "
            "the twin, and the column's other values are described as they "
            "are now"
        )
        return Question(
            name,
            role,
            reason,
            f"{seen}. {safe_harbor_sentence(name)} {SAFE_HARBOR_CLASSES}",
            [
                Choice(
                    ANSWER_SAFE_HARBOR_NO,
                    _SAFE_HARBOR_NO_MEANS,
                    "the column as its reading publishes it, the values that "
                    "read as dates among them",
                ),
                Choice(
                    ANSWER_SAFE_HARBOR_YES,
                    "yes, or not sure: the values that read as dates stay "
                    "unpublished",
                    "the column's other values as its reading publishes them; "
                    "each value that reads as a date is a blank cell",
                ),
            ],
            ANSWER_SAFE_HARBOR_YES,
        )
    elif reason == BECAUSE_SAFE_HARBOR_AGES_HELD:
        seen = (
            f"{ages}, and {taxonomy.TOP_CODE} is one of its missing values, so "
            f"its ages cannot be read as {taxonomy.TOP_CODE}; {held}"
        )
        unanswered = ANSWER_SAFE_HARBOR_YES
        lifted = "what its reading publishes: for numbers, their points, mode and tails"
    else:
        seen = (
            f"its numbers, placeholders and words set aside, are whole numbers "
            f"of four or five figures, as ZIP codes are written (one that lost "
            f"its leading zero has four); {held}"
        )
        unanswered = ANSWER_SAFE_HARBOR_YES
        lifted = "what its reading publishes: for numbers, their points, mode and tails"
    return Question(
        name,
        role,
        reason,
        f"{seen}. {safe_harbor_sentence(name)} {SAFE_HARBOR_CLASSES}",
        [
            Choice(ANSWER_SAFE_HARBOR_NO, _SAFE_HARBOR_NO_MEANS, lifted),
            Choice(ANSWER_SAFE_HARBOR_YES, yes_means, yes_publishes),
        ] + units,
        unanswered,
    )


def safe_harbor_questions(
    document: "dict[str, object]",
    held: "tuple[str, ...]",
    asked: "list[Question]",
    ages_held: "tuple[str, ...]" = (),
    answered: "tuple[str, ...]" = (),
    few_valued: "tuple[str, ...]" = (),
    reasons: "dict[str, str] | None" = None,
    harbor_year: int = 0,
    ages_established: "dict[str, str] | None" = None,
    dated: "tuple[str, ...]" = (),
    dates_answered: "tuple[str, ...]" = (),
    beside: "tuple[str, ...]" = (),
    rare_named: "tuple[str, ...]" = (),
    keyed_keys: "tuple[str, ...]" = (),
    keyed_values: "tuple[tuple[str, str], ...]" = (),
) -> "list[Question]":
    """The Safe Harbor questions a run puts, in the table's own column order.

    Plan P4-D427. One to each column the description publishes as
    `top_coded`, and to each column held for its numbers in ``held``
    (those in ``ages_held`` as ages, the others as ZIP-shaped numbers),
    WHERE NO QUESTION IN ``asked`` NAMES THE COLUMN: one question a
    column, never a second (an open question offering `identifier` holds
    such a column meanwhile), and none to a column in ``answered`` -- its
    answer is kept, and a column answered `yes` is held from its
    top-coded cells (Codex's review of lane SH, item 8). AND ONE TO EACH
    FEW-VALUED COLUMN WITH A WIDE GAP in ``few_valued`` (lane GG, plan
    P4-D440; the stand-ins page's ZS.4), on the same terms: its numbers
    are listed only after `no`, `yes` holds it, and unanswered it is
    described as before. AND LANE SH2'S (plan P4-D434): to each column
    published as `top_coded_year`, and to each held column ``reasons``
    names with one of lane SH2's holds (`taxonomy.SAFE_HARBOR_HOLDS`),
    its sentence naming the years by ``harbor_year``, the reference year.
    ``ages_established`` (lane SH3's repair, plan P4-D454): what establishes each
    top-coded column as ages beside its values (`profile.build_document`'s
    ``ages_established``); the units are offered where none is stated, and `yes`
    keeps the top-code only where one establishes it.
    AND ONE TO EACH COLUMN OF MIXED VALUES in
    ``dated`` (lane CZ-H, plan P4-D446), on the same terms: its dates in
    disguise are read as blank cells unanswered or after `yes`, and `no`
    describes it as before; THAT QUESTION'S OWN ANSWER is in
    ``dates_answered``, not in ``answered``, and closes that question and no
    other (plan P4-D630): a column answered `no` to its
    age or ZIP question in an earlier round is put it now, one question at
    a time, as SH ADDENDUM 7 orders them (the orchestrator's LANE CZ-H
    RULINGS 6 (1), item 3); and it waits while another question is put to
    the column in this run (``beside``, one question a column, P4-D427):
    a column of dates as text and a few codes is put its codes question,
    or its mostly-dates question, first, its dates held meanwhile.
    AND ONE TO EACH LABEL COLUMN in ``rare_named`` (lane CODES-2, plan
    P4-D471; the owner's answer Z1 = B): values too few rows hold, named
    beside their pooled total only after `no`; on the same terms -- one
    question a column, none to a column answered, none while another
    question is put to the column in this run (``beside``) -- and
    unanswered it is described as before.
    Guarantees: a fixed function of the thirteen. Raises nothing. No I/O.
    """
    held_for: "dict[str, str]" = {} if reasons is None else reasons
    cutoff = taxonomy.year_cutoff(harbor_year) if harbor_year else 0
    named: "dict[str, bool]" = {}
    for question in asked:
        named[question.name] = True
    other_answer: "dict[str, bool]" = {}
    for name in answered:
        other_answer[name] = True
    waiting: "dict[str, bool]" = {}
    # ...THE ANSWER ABOUT VALUES THAT READ AS DATES CLOSES THAT QUESTION
    # ALONE (plan P4-D630): it closed every later one of the column until
    # then, so a column of tablet amounts answered `no` there was held as record
    # numbers for a question nobody was ever put, or its rare values were
    # written made up for good.
    dates_closed: "dict[str, bool]" = {}
    for name in dates_answered:
        dates_closed[name] = True
    for name in beside:
        waiting[name] = True
    blocks = document["columns"]
    found: "list[Question]" = []
    if not isinstance(blocks, list):
        return found
    for block in blocks:
        if not isinstance(block, dict):
            continue
        name = f"{block['name']}"
        if name in named:
            continue
        role = f"{block['role']}"
        if name in other_answer:
            if name in dated and name not in waiting and name not in dates_closed:
                found += [_safe_harbor_question(name, role, BECAUSE_SAFE_HARBOR_DATED_VALUES)]
                named[name] = True
            continue
        if name in held and name in held_for and held_for[name] in _HELD_BECAUSE:
            # ...lane SH2's whole-column holds first: a column named as a
            # place is asked as one, though its held block was read from
            # cells top-coded as ages (lane SH2's repair 1, Codex item 2).
            found += [
                _safe_harbor_question(name, role, _HELD_BECAUSE[held_for[name]], cutoff)
            ]
            named[name] = True
        elif "top_coded" in block:
            mark = _mark_of(block["top_coded"])
            stated = ages_established[name] if ages_established is not None and name in ages_established else ""
            found += [
                _safe_harbor_question(
                    name, role, BECAUSE_SAFE_HARBOR_AGES, 0, mark,
                    stated not in taxonomy.AGE_UNITS_STATED
                    and not taxonomy.age_mark_named(name),
                    bool(stated) or taxonomy.named_as_an_age(name),
                    _bands_published(block) or taxonomy.age_groups_kept_in_block(block),
                    # ...the description's own reading of its groups, however many of its labels are words
                    # (Codex's review of release 40g, item 6: `pending` and `unavailable` beside three groups).
                    taxonomy.age_groups_kept_in_block(block),
                )
            ]
            named[name] = True
        elif "top_coded_year" in block:
            year = block["top_coded_year"]
            found += [
                _safe_harbor_question(
                    name, role, BECAUSE_SAFE_HARBOR_YEARS,
                    year if isinstance(year, int) else cutoff,
                )
            ]
            named[name] = True
        elif name in held:
            found += [
                _safe_harbor_question(
                    name,
                    role,
                    BECAUSE_SAFE_HARBOR_AGES_HELD
                    if name in ages_held
                    else BECAUSE_SAFE_HARBOR_ZIPS,
                )
            ]
            named[name] = True
        elif name in few_valued:
            found += [
                _safe_harbor_question(name, role, BECAUSE_SAFE_HARBOR_FEW_VALUES)
            ]
            named[name] = True
        elif name in dated and name not in waiting and name not in dates_closed:
            found += [_safe_harbor_question(name, role, BECAUSE_SAFE_HARBOR_DATED_VALUES)]
            named[name] = True
        elif name in rare_named and name not in waiting:
            found += [_safe_harbor_question(name, role, BECAUSE_SAFE_HARBOR_RARE_NAMES)]
            named[name] = True
    return [_with_keyed_words(question, keyed_keys, keyed_values) for question in found]


# THE WORDS A KEYED PAIR'S SAFE HARBOR QUESTIONS GAIN (lane KV, plan P4-D487;
# the orchestrator's LANE KV RULINGS 1 (2) K4 and (3) K8 with its condition):
# ONE clause each, no new question.
KEYED_KEY_CLAUSE = (
    " This column says which measurement each row is: with no, the "
    "measurements too few people hold are also named beside the rows they "
    "cover together, never with how many rows or people hold each, and the "
    "twin writes them in their rows."
)


def keyed_value_clause(key: str) -> str:
    """The clause the Safe Harbor question of a value column typed by ``key`` gains (lane KV, plan P4-D487, K8): what `yes` and `no` do, said for a physician."""
    return (
        f" This column holds a different measurement on each row, as the "
        f"column {key} says, and it is described measurement by measurement: "
        f"until this question is answered no, and after a yes to it or to any "
        f"other question put to this column about whether a value could name "
        f"a person, the measurements "
        f"written as words, free text, dates or times of day are held (no "
        f"value of them published, the twin making up values in their "
        f"layouts), the dates also while the question about values that read "
        f"as dates is open or answered yes; a "
        f"measurement whose name or values read as a person's name or "
        f"details is held whatever the answer; the measurements written as "
        f"numbers or as two numbers are described whatever the answer, each "
        f"as a column of its name would be, every "
        f"floor and Safe Harbor rule of such a column applied to it, except "
        f"that one some of whose values fewer people hold than the smallest "
        f"group is held until no and after any such yes, and is otherwise "
        f"described with those values counted together."
    )


def _with_keyed_words(
    question: Question,
    keyed_keys: "tuple[str, ...]",
    keyed_values: "tuple[tuple[str, str], ...]",
) -> Question:
    """A Safe Harbor question with the clause its column's keyed pair adds, or as it is (lane KV, plan P4-D487)."""
    shape = question.shape
    if question.name in keyed_keys:
        shape = shape + KEYED_KEY_CLAUSE
    for value, key in keyed_values:
        if value == question.name:
            shape = shape + keyed_value_clause(key)
    if shape == question.shape:
        return question
    return dataclasses.replace(question, shape=shape)


def _labels_published(block: "dict[str, object]") -> "list[str]":
    """A block's published level labels, in its order; none where it publishes no levels."""
    levels = block["levels"] if "levels" in block else None
    if not isinstance(levels, list):
        return []
    return [f"{level['label']}" for level in levels if isinstance(level, dict) and "label" in level]


def _bands_published(block: "dict[str, object]") -> bool:
    """Whether two in three at least of a block's published levels are bands of ages (plan P4-D472, `taxonomy.a_band_cell`)."""
    levels = block["levels"] if "levels" in block else None
    if not isinstance(levels, list):
        return False
    labels = _labels_published(block)
    bands = [label for label in labels if taxonomy.a_band_cell(label) is not None]
    return bool(bands) and 3 * len(bands) >= 2 * len(labels)


# A REGISTER EVERY CELL OF WHICH NAMES ONE PERSON (plan P4-D401, route
# three of the person rule). An e-mail address, a United States
# telephone number and a social security number name one person
# wherever they stand (Safe Harbor identifiers 4, 6 and 7), so a column
# of them that repeats is a column naming the people the rows are
# about; routes one and two miss it -- it is few enough to be labels,
# and `@`, a space or a bracket is outside the code alphabet. Each
# layout below writes `9` for any figure and keeps every other
# character; a cell matches where its layout is one of these, and no
# blood pressure, ratio, code in parts or date is written so (measured
# over the suite's description batteries: no column but these).
_TELEPHONE_AND_SOCIAL_SECURITY_LAYOUTS = (
    "999-999-9999",
    "(999) 999-9999",
    "(999)999-9999",
    "999.999.9999",
    "999 999 9999",
    "+9-999-999-9999",
    "+9 999 999 9999",
    "+9 (999) 999-9999",
    "+9.999.999.9999",
    "9-999-999-9999",
    "999-99-9999",
    # ...and, after lane HX's tripwire (item 2), a social security
    # number spaced, and an account or card number of sixteen figures in
    # four groups (Safe Harbor identifier 10).
    "999 99 9999",
    "9999 9999 9999 9999",
    "9999-9999-9999-9999",
)


def _layout_of_figures(value: str) -> str:
    """The cell with every figure written `9` and every other character kept."""
    written = ""
    for character in value:
        if "0" <= character <= "9":
            written = written + "9"
        else:
            written = written + character
    return written


def _a_register_naming_one_person_a_cell(present: "list[str]") -> bool:
    """Route three: a register whose cells each name one person.

    A cell names one person where it is an e-mail address (bare, or in
    angle brackets after a name), a telephone number (an extension after
    it set aside) or a social security, card or account number in one of
    `_TELEPHONE_AND_SOCIAL_SECURITY_LAYOUTS`, a beneficiary identifier,
    an internet address (Safe Harbor identifier 15) or a web address
    (identifier 14). JUDGED BY SHARE (lane HX's tripwire, item 2): every
    cell but a minority of at most a third must name one, as the
    placeholders beside a key are set aside -- one `not given` among the
    e-mail addresses of 44 patients silenced the route, and the long
    table published 29 of them.

    Guarantees: accepts the present cells; returns a truth value, false
    for none. A fixed function of them. Raises nothing. No I/O, and no
    cell reaches anything it returns.
    """
    if not present:
        return False
    misses = 0
    for value in present:
        if _names_one_person(value):
            continue
        misses = misses + 1
        if misses * _SIGN_PLACEHOLDER_SHARE > len(present):
            return False
    return True


def _names_one_person(value: str) -> bool:
    """Whether one cell is written as something that names one person."""
    return (
        _is_an_address(value)
        or _is_an_address_after_a_name(value)
        or _layout_of_figures(_without_an_extension(value))
        in _TELEPHONE_AND_SOCIAL_SECURITY_LAYOUTS
        or _is_a_beneficiary_identifier(value)
        or _is_an_internet_address(value)
        or _is_a_web_address(value)
    )


# What follows a telephone number to name its extension (lane HX's
# tripwire, item 2: `319-555-1234 x12`), each after a space.
_EXTENSION_MARKS = (" x", " ext.", " ext", " extension")


def _without_an_extension(value: str) -> str:
    """The cell with an extension after a space set aside, or the cell itself."""
    if not isinstance(value, str):
        raise TypeError("a cell to ask about must be text")
    lowered = value.lower()
    for mark in _EXTENSION_MARKS:
        at = -1
        for place in range(len(lowered) - len(mark) + 1):
            if lowered[place:place + len(mark)] == mark:
                at = place
        if at < 1:
            continue
        figures = lowered[at + len(mark):].strip()
        if 1 <= len(figures) <= 6 and _is_plain_whole_number(figures):
            return value[:at]
    return value


def _is_an_address_after_a_name(value: str) -> bool:
    """Whether a cell is an e-mail address in angle brackets: `Pat <p@host.org>`."""
    if not isinstance(value, str):
        raise TypeError("a cell to ask about must be text")
    if value[-1:] != ">":
        return False
    opening = -1
    for place in range(len(value)):
        if value[place] == "<":
            opening = place
    if opening < 0:
        return False
    return _is_an_address(value[opening + 1:-1])


def _is_an_internet_address(value: str) -> bool:
    """Whether a cell is four numbers of 0 to 255 joined by points."""
    if not isinstance(value, str):
        raise TypeError("a cell to ask about must be text")
    parts = value.split(".")
    if len(parts) != 4:
        return False
    for part in parts:
        if not (1 <= len(part) <= 3) or not _is_plain_whole_number(part):
            return False
        if int(part) > 255:
            return False
    return True


def _is_a_web_address(value: str) -> bool:
    """Whether a cell is a web address: a scheme and `://`, or `www.`, and no space."""
    if not isinstance(value, str):
        raise TypeError("a cell to ask about must be text")
    if " " in value or "\t" in value:
        return False
    marker = value.find("://")
    if marker >= 2 and len(value) > marker + 3:
        for character in value[:marker]:
            if not (("a" <= character <= "z") or ("A" <= character <= "Z")):
                return False
        return True
    return value[:4].lower() == "www." and "." in value[4:]


# A MEDICARE BENEFICIARY IDENTIFIER (plan P4-D401; Safe Harbor
# identifier 9, a health plan beneficiary number): eleven characters, or
# the same written in groups of four, three and four with dashes. Each
# place holds a figure (`9`, the first never 0), a letter (`A`) or
# either (`X`); the letters are never S, L, O, I, B or Z. Measured on
# lane HX's build: a long table of 44 patients, its column of these
# asked the person question, published 26 of them, and with a person
# column declared beside it 102 of 146 -- route two reaches it only
# while nobody has said who the rows are about.
_BENEFICIARY_PLACES = "9AX9AX9AA99"
_BENEFICIARY_LETTERS = "ACDEFGHJKMNPQRTUVWXY"
_BENEFICIARY_LETTERS_EITHER_CASE = _BENEFICIARY_LETTERS + "acdefghjkmnpqrtuvwxy"


def _is_a_beneficiary_identifier(value: str) -> bool:
    """Whether one cell is a beneficiary identifier, plain or dashed 4-3-4."""
    plain = value
    if len(value) == 13 and value[4] == "-" and value[8] == "-":
        plain = value[0:4] + value[5:8] + value[9:13]
    if len(plain) != len(_BENEFICIARY_PLACES):
        return False
    for place, wanted in enumerate(_BENEFICIARY_PLACES):
        character = plain[place]
        figure = "0" <= character <= "9"
        letter = character in _BENEFICIARY_LETTERS_EITHER_CASE
        if wanted == "9" and not figure:
            return False
        if wanted == "A" and not letter:
            return False
        if wanted == "X" and not (figure or letter):
            return False
    return plain[0] != "0"


# What a standing reading's sentence opens with, which is no longer what
# the description publishes once the column is held back.
_PUBLISHES_NOW = "what it publishes now: "


def held_back(
    questions: "list[Question]", withheld: "tuple[str, ...]"
) -> "list[Question]":
    """The questions as the file puts them where their columns are held back.

    Plan P4-D401. A column held back until its question is answered is
    described as record numbers, so leaving its answer blank keeps THAT
    reading: `read_as_now` names `identifier`, and the standing answer's
    sentence no longer says it is what the column "publishes now" -- it
    is what that answer would publish. Every other question is returned
    as it came.

    Guarantees: accepts the questions and the columns held back; returns
    the questions in their own order. A fixed function of the two.
    Raises nothing. No I/O.
    """
    said: "list[Question]" = []
    for question in questions:
        if question.name not in withheld or not offers_identifier(question):
            said += [question]
            continue
        choices: "list[Choice]" = []
        for choice in question.choices:
            words = choice.publishes
            if words[: len(_PUBLISHES_NOW)] == _PUBLISHES_NOW:
                words = words[len(_PUBLISHES_NOW):]
            choices += [dataclasses.replace(choice, publishes=words)]
        said += [
            dataclasses.replace(
                question,
                shape=f"{question.shape}{HELD_BACK_SAID}",
                choices=choices,
                taken=ANSWER_IDENTIFIER,
            )
        ]
    return said


# WHAT A HELD ENTRY SAYS OF ITSELF (plan P4-D401; lane HX's review,
# item 7). Its `read_as_now` names `identifier`, and under the person
# question that answer's own words say "the people the rows are about"
# -- which a blank does not make true: a blank keeps the column held as
# record numbers with the rows still counted as rows, while TYPING the
# answer declares it, and a declared column that repeats counts the
# table in the people it names, under the population floor.
HELD_BACK_SAID = (
    "; until this question is answered the column is held back: it is "
    "described as record numbers, none of its values is published, and "
    "the rows are still counted as rows. The answer `not sure` keeps "
    "it so. Typing `identifier` declares it a record number, and where "
    "its values repeat the table is then counted in the people they "
    "name, which the smallest population synthtwin describes applies to"
)


# HOW FEW, HOW OFTEN AND HOW MUCH (lane R1, plan P4-D381). A column is
# asked about where at most five different spellings read as no date or
# time, each on at least eleven rows -- the default smallest group, and
# never fewer than the run's own -- which together hold at most a tenth
# of its present cells, beside at least three different dates or times.
# Fewer rows is a slip of a keyboard as often as a code, and a spelling
# on fewer rows than the floor is one the description would not name;
# more spellings, or more of the column, is a column of something else
# with some dates in it, which is a different question (the reach
# audit's Q6, not asked here).
_DATE_CODES_MOST = 5
_DATE_CODES_LINE = 11
_DATE_CODES_SHARE = 10
_DATE_CODES_VARIETY = 3


@dataclasses.dataclass(frozen=True)
class DateCodes:
    """A column of dates or times beside a few repeated codes, as the run found it.

    `reading` is the date member or clock form the rest of the column
    reads under at the date rule's own line, and `n_read` how many of
    its `n_present` cells that reading parses -- in a question that is
    put, the reading the classifier gives the column once the codes are
    declared missing, and every present cell that is neither a code nor
    one that run leaves unread, a stand-in date it sets aside counted
    read (`_as_the_classifier_reads`). `codes` holds each code
    once -- one spelling for each declaration a person could type, the
    one most of its cells wore -- with the rows that wore it.

    The spellings are kept HERE, inside one run, and go no further than
    the declaration they become: the question that is put names how many
    codes there are, how each is written and how many rows hold it, and
    no code itself (amendment A-P4-58: the questions file carries no
    value of the table).
    """

    reading: str
    codes: "tuple[tuple[str, int], ...]"
    n_read: int
    n_present: int
    # Lane HX5's words where its rule reaches the column too (plan
    # P4-D436): the codes question then takes its place, and holds.
    each_on_one_row: str = ""


def _declared_identity(
    spelling: str, decimal_comma: bool = False
) -> "tuple[str, object]":
    """What a declaration naming this spelling would match, as a key.

    The rule `taxonomy.Settings.declaration_matching` records, asked
    here of a code rather than of a declaration: a spelling that reads
    as a number this format can hold is that EXACT number, and any other
    is its trimmed, case-folded text. Two spellings with one key are one
    `--missing-value` -- `UNK` and `unk`, `-1` and `-1.0`.

    ``decimal_comma`` asks it of a column declared `--decimal-comma`,
    whose number is read from the swapped spelling, as
    `taxonomy._declarations` reads a declaration and `taxonomy._classify`
    a cell there: in such a column `-1,0` is the number -1, which a
    declaration naming `-1` takes.
    """
    read = spelling
    if decimal_comma:
        read = parsing.written_with_a_decimal_comma(spelling)
    exact = parsing.exact_of_spelling(read)
    if exact is not None:
        return ("number", exact)
    return ("text", parsing.folded(spelling))


def declared_identity(spelling: str) -> "tuple[str, object]":
    """What a declaration naming this spelling would match, as a key.

    `_declared_identity`, for the run that turns answers into
    declarations: two spellings with one key are one declaration, and
    are named once.

    Guarantees: accepts one spelling; returns its key. Determinism: a
    function of the text. Raises TypeError if it is not text. No I/O.
    """
    return _declared_identity(spelling)


def _a_date_or_a_time(spelling: str, last: str) -> str:
    """The member or clock form one spelling reads under, or nothing.

    ``last`` is the member the previous date of the column read under,
    tried first, so a column of dates costs about one parse a spelling.
    """
    if last and last in parsing.DATE_FORMATS:
        if parsing.parse_datetime(spelling, last) is not None:
            return last
    for format_name in parsing.DATE_FORMATS:
        if parsing.parse_datetime(spelling, format_name) is not None:
            return format_name
    form = parsing.clock_form(spelling)
    if form is not None:
        return form
    return ""


def date_codes_of(
    present: "list[str]",
    settings: taxonomy.Settings,
    n_rows: "int | None" = None,
    counting_kept: bool = False,
) -> "DateCodes | None":
    """The few repeated codes a column of dates or times writes, or None.

    THE COLUMN THE DATE RULE MISSES BY A FEW SPELLINGS (lane R1 of stage
    3b, plan P4-D381; the reach audit's Q2). The date rule reads a
    column whose cells parse at its line, 99 in 100, and a column of
    dates that writes `UNK` on 3 in 100 does not: it is read as labels,
    and its twin holds strings no date reader takes. Measured on
    668f276, a thousand cells each: `00/00/0000`, `UNK` beside
    `03/17/2023`, `0000-00-00`, `UNK` beside ISO dates, a warehouse key's `-1`
    and `-2` beside `20221206`, and `99:99` and `UNK` beside `14:05` --
    the twins parse 0 to 59 in 100 under the person's own format, and
    every one parses all of them once the codes are named with
    `--missing-value`, which also writes them back where they were
    counted.

    What is asked of the column, in order, each step cheaper than the
    next:

    1. the spellings standing on at least the line's rows (eleven, or
       the run's floor where that is higher) that read as no date member
       and no clock form are its CODES, grouped as one declaration would
       match them; a spelling the person declared kept with
       `--keep-value` is no code, because that is their answer --
       unless ``counting_kept`` asks for the codes as they stand
       whatever was kept, which is how a column whose codes were
       answered `real-value` is still known for one asked about them
       (an answer of `missing` reaches a code typed kept through
       `date_codes_answered`, which takes that typed word out); and
       each code's rows are every cell its declaration would take, any
       spelling under the line it matches counted in, while a
       declaration that would also take a cell some date member or
       clock form reads is no code (the Codex review of lane R1, item 2);
    2. there are one to five of them;
    3. together they hold at most a tenth of the present cells;
    4. at least three different spellings are left; and
    5. what is left clears the date rule's own line
       (`taxonomy.reading_of_the_rest`, over the table's ``n_rows``,
       which the clock half's categories line is a share of).

    A spelling on fewer rows stays among what is left and counts against
    the line there, as it does in the column itself.

    Guarantees: accepts the present cells, in row order, the settings
    they were split under and the table's rows (the present cells'
    count where none is given); returns what was seen or None.
    Determinism: a function of the arguments. Raises TypeError if a cell is
    not text. No I/O of any kind.
    """
    found = _codes_and_rest(
        _spellings_counted(present),
        len(present),
        settings,
        len(present) if n_rows is None else n_rows,
        counting_kept,
    )
    return None if found is None else found[0]


def _spellings_counted(present: "list[str]") -> "dict[str, int]":
    """Each different spelling of a column once, with the rows that wore it."""
    counted: "dict[str, int]" = {}
    for value in present:
        if value in counted:
            counted[value] = counted[value] + 1
        else:
            counted[value] = 1
    return counted


def _codes_and_rest(
    counted: "dict[str, int]",
    n_present: int,
    settings: taxonomy.Settings,
    n_rows: int,
    counting_kept: bool,
) -> "tuple[DateCodes, dict[str, int]] | None":
    """`date_codes_of` over a column's counted spellings, with what is left.

    The second half is each different spelling of what is left with
    the rows that wore it, which is what the day-or-month question asks
    of the same column (`date_codes_seen`) without counting it again;
    and the count is taken once by the caller, so asking a column twice
    -- once as it stands and once whatever was kept -- counts it once.
    """
    if not counted:
        return None
    line = max(_DATE_CODES_LINE, parsing.census_floor(settings.small_cell_floor))
    kept: "list[tuple[str, object]]" = []
    if not counting_kept:
        for spelling in settings.kept_values:
            kept += [_declared_identity(spelling)]
    keys: "list[tuple[str, object]]" = []
    spelled: "list[str]" = []
    rows: "list[int]" = []
    taken: "dict[str, int]" = {}
    last = ""
    for spelling in counted:
        if counted[spelling] < line:
            continue
        reading = _a_date_or_a_time(spelling, last)
        if reading:
            last = reading
            continue
        key = _declared_identity(spelling)
        if key in kept:
            continue
        taken[spelling] = 1
        place = -1
        for index in range(len(keys)):
            if keys[index] == key:
                place = index
        if place < 0:
            keys += [key]
            spelled += [spelling]
            rows += [counted[spelling]]
            if len(keys) > _DATE_CODES_MOST:
                return None
            continue
        # One declaration, several spellings: the rows add up, and the
        # spelling named is the one most of them wore, the first on a tie.
        if counted[spelling] > counted[spelled[place]]:
            spelled[place] = spelling
        rows[place] = rows[place] + counted[spelling]
    if not keys:
        return None
    # THE WHOLE REACH OF EACH DECLARATION IN THIS COLUMN (the Codex review
    # of lane R1, item 2). `--missing-value` takes every cell it matches,
    # not only the spellings that stood on the line: measured before
    # this, 20 `UNK` beside 5 `unk` were said to be a code on 20 rows and
    # the answer took 25, and 20 cells of `20,230,101` -- the number
    # 20230101 -- were said to be a code on 20 rows while the answer also
    # took the 80 cells of `20230101`, every one a real first of January.
    # So every other spelling a declaration would match is counted in --
    # and a declaration that would take a cell some date member or clock
    # form reads is no code at all, since answering it would take real
    # dates out of the column with it.
    place_of: "dict[tuple[str, object], int]" = {}
    for index in range(len(keys)):
        place_of[keys[index]] = index
    reach: "dict[str, int]" = {}
    poisoned: "dict[int, int]" = {}
    for spelling in counted:
        if spelling in taken:
            continue
        key = _declared_identity(spelling)
        if key not in place_of:
            continue
        if _a_date_or_a_time(spelling, ""):
            poisoned[place_of[key]] = 1
            continue
        reach[spelling] = place_of[key]
    for spelling in reach:
        index = reach[spelling]
        taken[spelling] = 1
        if counted[spelling] > counted[spelled[index]]:
            spelled[index] = spelling
        rows[index] = rows[index] + counted[spelling]
    if poisoned:
        kept_keys: "list[tuple[str, object]]" = []
        kept_spelled: "list[str]" = []
        kept_rows: "list[int]" = []
        for index in range(len(keys)):
            if index not in poisoned:
                kept_keys += [keys[index]]
                kept_spelled += [spelled[index]]
                kept_rows += [rows[index]]
        still: "dict[str, int]" = {}
        for spelling in taken:
            if _declared_identity(spelling) in kept_keys:
                still[spelling] = 1
        taken = still
        keys = kept_keys
        spelled = kept_spelled
        rows = kept_rows
        if not keys:
            return None
    coded = 0
    for held in rows:
        coded = coded + held
    if coded * _DATE_CODES_SHARE > n_present:
        return None
    rest: "dict[str, int]" = {}
    for spelling in counted:
        if spelling not in taken:
            rest[spelling] = counted[spelling]
    if len(rest) < _DATE_CODES_VARIETY:
        return None
    reading_of = taxonomy.reading_of_the_rest(rest, settings, n_rows)
    if reading_of is None:
        return None
    codes: "list[tuple[str, int]]" = []
    for index in range(len(keys)):
        codes += [(spelled[index], rows[index])]
    return (
        DateCodes(reading_of[0], tuple(codes), reading_of[1], n_present),
        rest,
    )


def _code_written(spelling: str) -> str:
    """How one code is written, in words that name no character of it.

    Its length and the kinds of character it holds -- letters, figures,
    a leading minus sign, other marks -- and nothing else, which is what
    the questions file may say of a cell (amendment A-P4-58).
    """
    body = parsing.trimmed(spelling)
    letters = 0
    figures = 0
    marks = 0
    for character in body:
        if "0" <= character <= "9":
            figures = figures + 1
        elif ("a" <= character <= "z") or ("A" <= character <= "Z"):
            letters = letters + 1
        else:
            marks = marks + 1
    if letters and not figures and not marks:
        return f"{letters} letter(s)"
    if figures and not letters and not marks:
        return f"{figures} figure(s)"
    if figures and not letters and marks == 1 and body[:1] == "-":
        return f"a minus sign and {figures} figure(s)"
    if figures and not letters:
        return f"{figures} figure(s) with {marks} mark(s) among them"
    if letters and figures:
        return f"{len(body)} characters, letters and figures among them"
    return f"{len(body)} character(s)"


# The made-up instant every clock form is shown by in a sentence, beside
# `parsing.format_example` for the date members: 14:05:30, written in the
# form itself (`14:05`, `2:05 PM`, `02:05:30pm`), so each of T1's forty
# forms has its example (the Codex review of lane R1, item 4).
_CLOCK_EXAMPLE_SECOND = 14 * 3600 + 5 * 60 + 30


def _reads_as_a_clock(reading: str) -> bool:
    """Whether a reading is a clock form rather than a date member."""
    return reading in parsing.CLOCK_FORMS


def date_codes_reading(found: DateCodes) -> str:
    """What the rest of a column reads as, in the words a person meets.

    Guarantees: accepts what `date_codes_of` saw; returns a phrase that
    names the reading by a made-up example of its own (`03/17/2024`,
    `14:05`, `2:05 PM`) and no cell of the column. Determinism: a
    function of the reading. Raises nothing. No I/O.
    """
    if _reads_as_a_clock(found.reading):
        example = parsing.written_clock(
            _CLOCK_EXAMPLE_SECOND,
            parsing.clock_step(found.reading) == 1,
            parsing.clock_style_of(found.reading),
        )
        return f"times of day written as {example}"
    return f"dates written as {parsing.format_example(found.reading)}"


def _date_codes_shape(
    found: DateCodes, floor: int, elsewhere: "tuple[Elsewhere, ...]" = ()
) -> str:
    """What synthtwin saw in a column of dates beside a few codes.

    EVERY COUNT HERE IS ONE THE DISCLOSURE RULE LETS THROUGH, and by
    construction rather than by a test made here: each code stands on at
    least the line's rows, which is never under `parsing.census_floor`,
    and together they hold at most a tenth of the column, so what each
    leaves over -- and what the date reading leaves over, which holds
    every code -- reaches the line too. A branch that printed words in
    place of these numbers could never be taken, and is not written.
    The counts of OTHER columns are not held to that construction, and
    `_elsewhere_words` asks the rule of each.
    """
    read = f"{found.n_read} of the {found.n_present} values"
    which = date_codes_reading(found)
    also = ""
    if elsewhere:
        also = (
            f". The same spellings stand in other columns of your table: "
            f"{_elsewhere_words(elsewhere, floor)}"
        )
    # THE CELLS THAT ARE NEITHER, SAID (the Codex review of lane R1, item
    # 6). The date rule's line leaves room for one cell in a hundred to
    # read as nothing, so "every other value is" one of the codes was
    # false wherever some did: 975 dates, 20 `UNK` and five `ODD` were
    # said to be dates and one code, and the answer left five cells
    # unread. Their count is said where the disclosure rule lets it
    # through, and "a few" where not.
    others = "every other value"
    unread = _date_codes_unread(found)
    if unread:
        others = f"every other value but {_unread_words(found, floor)}"
    lead = f"{read} read as {which}, and {others} is {_codes_said(found)}"
    if unread:
        lead = (
            f"{lead}; those left read as none of these and as no "
            f"{_read_kind(found)}, and stay unread whatever the answer"
        )
    return f"{lead}{also}"


def _codes_said(found: DateCodes) -> str:
    """The words a question says its codes in: how many, how each is written, on how many rows.

    One sentence's middle, which `_date_codes_shape` puts in the question
    and `date_codes_answered` looks for in a question handed back: the
    same words for the same codes, and different words wherever the
    count of codes, the way one is written or the rows of one differ.
    """
    named = ""
    for spelling, held in found.codes:
        one = f"written in {_code_written(spelling)}, on {held} rows"
        if len(found.codes) > 1:
            one = f"one {one}"
        named = one if not named else f"{named}; {one}"
    if len(found.codes) == 1:
        return (
            f"one spelling, repeated on many rows, that reads as no date "
            f"or time: {named}"
        )
    return (
        f"one of {len(found.codes)} spellings, each repeated on many rows, "
        f"that read as no date or time: {named}"
    )


def _said_in(found: DateCodes, said: str) -> bool:
    """Whether a question's words describe these codes.

    The codes' words (`_codes_said`) stand in it whole: at its end, or
    before the `;` or `.` that follow them in `_date_codes_shape`, so
    "on 30 rows" is not found in "on 300 rows".
    """
    words = _codes_said(found)
    # A slice and `in`, which are operators: no method of the handed-back
    # words is called, for the offline audit's reason (`_joined`).
    return (
        said[len(said) - len(words):] == words
        or f"{words};" in said
        or f"{words}." in said
    )


def date_codes_answered(
    cells: "list[str]",
    settings: taxonomy.Settings,
    said: str,
    missing: bool,
) -> "tuple[DateCodes | None, tuple[str, ...]]":
    """The codes an answered question was about, found again in its column.

    THE CODES THE QUESTION DESCRIBED, AND NO OTHERS (the Codex review of
    lane R1, item 5, and the regression its first repair brought). The
    questions file names the column and never its codes, so the run that
    reads the answer finds them again -- and a word typed after
    `--missing-value` or `--keep-value` decides what it finds. Found
    under the typed declarations, `--missing-value UNK` typed beside an
    answer of `real-value` about `UNK` and `PENDING` kept `PENDING` alone
    and left the thirty `UNK` cells missing without a word; found under
    none, a word typed on BOTH runs, which the question never counted,
    was taken by the answer too: `--missing-value NOTE` beside `UNK`
    answered `real-value` kept NOTE's twenty cells, and an `XX` under
    the line typed missing was put back among the dates, so the column
    read as labels and the answer declared nothing.

    So the codes are found once under the typed declarations, as the
    question is worked out under them, and that reading is taken where
    ``said`` -- the question's own words, handed back in the file --
    describes its codes (`_said_in`): the run that wrote the file was
    typed the same way. Where it does not, they are found once more with
    every typed word a code of this column would match taken out -- a
    spelling on the codes' line of rows that reads as no date or time --
    and that reading is taken where ``said`` describes it, or where the
    first found nothing: the answer then replaces the typed words it
    contradicts, as the newer statement. Where neither is described, the
    table or the options changed since the file was written; the typed
    declarations stand, and the typed words the answer contradicts that
    a code would match are handed back, for the person to be told that
    the answer left them as typed.

    Guarantees: accepts every cell of the column in row order, the
    settings of the run as typed, the question's words (empty where the
    file carries none) and whether the answer was `missing`; returns the
    codes or None, and the typed words left as typed -- each a
    `--keep-value` where ``missing``, a `--missing-value` where not.
    Determinism: a function of the arguments. Raises TypeError if a cell
    is not text. No I/O.
    """
    n_rows = len(cells)
    present, _absent = taxonomy.split_missing(cells, settings)
    typed = date_codes_of(present, settings, n_rows)
    if typed is not None and _said_in(typed, said):
        return typed, ()
    line = max(_DATE_CODES_LINE, parsing.census_floor(settings.small_cell_floor))
    counted = _spellings_counted(cells)
    could: "dict[tuple[str, object], int]" = {}
    for spelling in counted:
        if counted[spelling] >= line and not _a_date_or_a_time(spelling, ""):
            could[_declared_identity(spelling)] = 1
    kept = tuple(
        one for one in settings.kept_values if _declared_identity(one) not in could
    )
    absent = tuple(
        one
        for one in settings.declared_missing_values
        if _declared_identity(one) not in could
    )
    if kept == settings.kept_values and absent == settings.declared_missing_values:
        return typed, ()
    untyped_settings = dataclasses.replace(
        settings, kept_values=kept, declared_missing_values=absent
    )
    present, _absent = taxonomy.split_missing(cells, untyped_settings)
    untyped = date_codes_of(present, untyped_settings, n_rows)
    if untyped is not None and (typed is None or _said_in(untyped, said)):
        return untyped, ()
    contrary = settings.kept_values if missing else settings.declared_missing_values
    left = tuple(one for one in contrary if _declared_identity(one) in could)
    return typed, left


def _date_codes_unread(found: DateCodes) -> int:
    """The present cells that are neither read nor one of the codes."""
    coded = 0
    for _spelling, held in found.codes:
        coded = coded + held
    return max(0, found.n_present - found.n_read - coded)


def _unread_count(found: DateCodes, floor: int) -> str:
    """How many cells read as neither, as the disclosure rule lets it be said.

    The count where it and what it leaves over reach the line
    (`parsing.census_nameable`), and "a few" where not.
    """
    unread = _date_codes_unread(found)
    if parsing.census_nameable([unread], [found.n_present], floor):
        return f"{unread}"
    return "a few"


def _unread_words(found: DateCodes, floor: int) -> str:
    """`_unread_count`, as a part of the column's other values."""
    return f"{_unread_count(found, floor)} of them"


def _read_kind(found: DateCodes) -> str:
    """`date` or `time of day`, as the reading of the column is."""
    return "time of day" if _reads_as_a_clock(found.reading) else "date"


@dataclasses.dataclass(frozen=True)
class Elsewhere:
    """Another column holding a code of a column asked about, as counted.

    `rows` is how many of its cells a declaration naming the codes would
    take, and `n_present` how many cells it holds that are not missing:
    the two the disclosure rule asks before the count is said.
    """

    name: str
    rows: int
    n_present: int


def _elsewhere_words(elsewhere: "tuple[Elsewhere, ...]", floor: int) -> str:
    """Where else a column's codes stand, in words the disclosure rule allows.

    A count is said only where it AND what it leaves over reach the line
    (`parsing.census_nameable`); otherwise the column is named with
    "some rows", which says the answer reaches it without saying how
    few of its rows that is.
    """
    words = ""
    for other in elsewhere:
        rows = (
            f"{other.rows} rows"
            if parsing.census_nameable([other.rows], [other.n_present], floor)
            else "some rows"
        )
        one = f"on {rows} of '{other.name}'"
        words = one if not words else f"{words}, {one}"
    return words


def codes_elsewhere(
    document: "dict[str, object]",
    table_columns: "list[list[str]]",
    asked: "list[tuple[int, DateCodes]]",
    settings: taxonomy.Settings,
    decimal_commas: "tuple[str, ...]" = (),
) -> "dict[int, tuple[Elsewhere, ...]]":
    """Every other column a declaration naming each asked column's codes would reach.

    WHAT AN ANSWER OF `missing` DOES TO THE REST OF THE TABLE (review of
    lane R1, item 1). `--missing-value` reaches every column, and the
    file names no code, so a person answering about a column of dates
    cannot see that `-1` is also a real score of change in another one.
    Measured before this count: a table of 2,000 rows whose date key
    column wrote `-1` and `-2` on 4.5 in 100 rows, beside a column of
    scores holding -1 and -2 legitimately, was asked with neither named;
    answered `missing`, the scores lost 552 rows (27.6 in 100) to
    "missing" and their published mean moved from -0.032 to +0.477.

    A PRESENT cell is counted where the declaration would take it, under
    the rule that declaration applies to ITS column
    (`_declared_identity`, the rule `--missing-value` matches by): `-1.0`
    beside a code `-1`, `unk` beside `UNK`, and -- in a column declared
    `--decimal-comma` -- `-1,0`, which that column reads as -1 (second
    review of lane R1, item 1: a column of volumes lost 112 rows to an
    answer whose question said no other column held its codes).

    ONE PASS OVER THE TABLE FOR EVERY QUESTION (second review, item 2):
    each column's spellings are counted once and each different one
    judged once, and every question's count is summed from that, so
    thirty date-key columns cost one pass and not thirty. Columns
    described as empty are passed over.

    Guarantees: accepts the description, the table's columns, each
    asked column's 0-based place with what was seen in it, the settings
    and the columns declared `--decimal-comma`; returns, for each asked
    place, each other column holding at least one such cell, in the
    table's own column order, with how many and how many cells it holds
    that are not missing. Determinism: a function of the arguments.
    Raises nothing for text. No I/O.
    """
    blocks = document["columns"]
    found: "dict[int, list[Elsewhere]]" = {}
    if not asked or not isinstance(blocks, list):
        return {}
    # Each question's codes as the identities a declaration would match,
    # once as an ordinary column reads them and once as a column
    # declared `--decimal-comma` does -- and each identity with the
    # questions holding it, so a column is matched against the codes it
    # holds and never walked against every question (the Codex review of
    # lane R1, item 9: thirty columns each with a code of its own paid
    # thirty times thirty comparisons for an empty answer).
    holders_of: "dict[bool, dict[tuple[str, object], list[int]]]" = {}
    for comma in (False, True):
        holders: "dict[tuple[str, object], list[int]]" = {}
        for index in range(len(asked)):
            for spelling, _rows in asked[index][1].codes:
                identity = _declared_identity(spelling, comma)
                if identity not in holders:
                    holders[identity] = [index]
                elif holders[identity][len(holders[identity]) - 1] != index:
                    holders[identity] += [index]
        holders_of[comma] = holders
    place_of: "dict[int, int]" = {}
    for index in range(len(asked)):
        place_of[index] = asked[index][0]
    only = place_of[0] if len(asked) == 1 else -1
    place = -1
    for block in blocks:
        place = place + 1
        if place >= len(table_columns) or not isinstance(block, dict):
            continue
        if f"{block['role']}" == taxonomy.ROLE_EMPTY:
            continue
        # A column asked alone is "elsewhere" for no question, and is
        # not counted at all.
        if place == only:
            continue
        name = f"{block['name']}"
        comma = name in decimal_commas
        holders = holders_of[comma]
        counted = _spellings_counted(table_columns[place])
        # Each different spelling judged once; only those a declaration
        # would match are then asked whether they are present at all.
        matched: "list[str]" = []
        identity_of: "dict[str, tuple[str, object]]" = {}
        for spelling in counted:
            identity = _declared_identity(spelling, comma)
            if identity in holders:
                matched += [spelling]
                identity_of[spelling] = identity
        if not matched:
            continue
        present, _absent = taxonomy.split_missing(matched, settings, comma)
        rows_of: "dict[tuple[str, object], int]" = {}
        for spelling in present:
            identity = identity_of[spelling]
            held = rows_of[identity] if identity in rows_of else 0
            rows_of[identity] = held + counted[spelling]
        # The rows each OTHER question's declaration takes here, found
        # from the identities this column holds.
        rows_for: "dict[int, int]" = {}
        for identity in rows_of:
            for index in holders[identity]:
                if place_of[index] == place:
                    continue
                before = rows_for[index] if index in rows_for else 0
                rows_for[index] = before + rows_of[identity]
        if not rows_for:
            continue
        n_present = block["n_present"] if "n_present" in block else None
        if not isinstance(n_present, int):
            every, _gone = taxonomy.split_missing(list(counted), settings, comma)
            n_present = 0
            for spelling in every:
                n_present = n_present + counted[spelling]
        for index in sorted(rows_for):
            position = place_of[index]
            one = Elsewhere(name, rows_for[index], n_present)
            if position in found:
                found[position] += [one]
            else:
                found[position] = [one]
    return {position: tuple(found[position]) for position in found}


def _now_publishes(role: str, floor: int, found: DateCodes) -> str:
    """What a column of dates beside codes publishes while nobody answers."""
    dates = "times of day" if _reads_as_a_clock(found.reading) else "dates"
    if role == taxonomy.ROLE_CLOCK:
        # A CODE IS WRITTEN BACK (landing 3b.5, plan P4-D373): each such
        # spelling at least the floor's rows wrote is published with its
        # count, and the twin writes it as the table does.
        return (
            f"what it publishes now: points along its range and the tails "
            f"beyond them, with the rows holding those spellings counted as "
            f"values that are not {dates}; each spelling at least {floor} "
            f"rows share is written back in the twin as your table writes "
            f"it, and the rarer ones as made-up text"
        )
    if role == taxonomy.ROLE_DATETIME:
        return (
            f"what it publishes now: points along its range and the tails "
            f"beyond them, with the rows holding those spellings counted as "
            f"values that are not {dates}, which the twin writes as made-up "
            f"text"
        )
    if role in _MEASURED_ROLES:
        return (
            f"what it publishes now: an average, a spread and points along "
            f"its range, worked out over these values as plain numbers with "
            f"those spellings among them, so many of the twin's cells will "
            f"not read as {dates}"
        )
    return (
        f"{_publishes_under(ANSWER_KEEP, role, floor)}, so many of the "
        f"twin's cells will not read as {dates}"
    )


def _date_code_choices(
    role: str,
    floor: int,
    found: DateCodes,
    elsewhere: "tuple[Elsewhere, ...]" = (),
) -> "list[Choice]":
    """The three answers a column of dates beside a few codes may take.

    `keep` first, because a question left open keeps it: nobody said what the codes
    mean, so the column keeps the reading it has. `missing` is the one
    that repairs it, and says that `--missing-value` reaches every
    column of the table, which is how that option works -- naming each
    other column that holds the same spellings, and how many of its
    rows, or that none does (`codes_elsewhere`); `real-value` keeps the
    reading and records the answer, so the question is not put again,
    and says the same of the other columns.
    """
    reading = date_codes_reading(found)
    now = _now_publishes(role, floor, found)
    unread_too = ""
    if _date_codes_unread(found):
        many = _unread_count(found, floor)
        many = "few" if many == "a few" else many
        unread_too = f", the {many} cells that read as neither counted unread"
    if elsewhere:
        where = _elsewhere_words(elsewhere, floor)
        missing_too = (
            f": the same spellings stand {where}, which this answer reads "
            f"as missing there too"
        )
        kept_too = (
            f": the same spellings stand {where}, which this answer keeps "
            f"as values there too"
        )
    else:
        missing_too = ", and no other column of your table holds them"
        kept_too = missing_too
    return [
        Choice(
            ANSWER_KEEP,
            "leave it as it is -- synthtwin reads this column the way it "
            "does now",
            now,
        ),
        Choice(
            ANSWER_NO_DATE,
            "those spellings stand for a date or time nobody wrote down -- "
            "unknown, not recorded or not applicable",
            (
                f"the column read as {reading}: points along its range and "
                f"the tails beyond them, but neither end unless at least "
                f"{floor} rows share it, with the rows holding those "
                f"spellings counted as missing{unread_too} and each spelling "
                f"at least {floor} rows share written back in the twin as "
                f"your table writes it. This is --missing-value naming each "
                f"of those spellings, and it reaches every column of your "
                f"table{missing_too}"
            ),
        ),
        Choice(
            ANSWER_REAL_VALUE,
            "those spellings are values of their own, not a missing date "
            "or time",
            (
                f"{now}; and this question is not asked again. This is "
                f"--keep-value naming each of those spellings, which "
                f"reaches every column of your table{kept_too}"
            ),
        ),
    ]


def _a_spelling_can_reach_the_line(
    block: "dict[str, object]",
    present: "list[str]",
    settings: taxonomy.Settings,
) -> bool:
    """Whether some spelling of a column could stand on the codes' line of rows.

    A COLUMN OF A MILLION DIFFERENT VALUES IS NOT COUNTED TO LEARN THAT
    NONE OF THEM REPEATS. The commonest spelling of `n` present cells
    over `d` different ones stands on at most `n - d + 1` rows, and the
    column's block publishes both -- so where that is under the line no
    code can be there, and the column of free text, record numbers or
    all-different moments is passed over without a dictionary of its
    cells. The bound is used only where the block counted the same cells
    this run split, and the column is counted otherwise.

    Guarantees: accepts the column's block, its present cells and the
    settings; returns False only where no spelling can reach the line.
    Determinism: a function of the three. Raises nothing. No I/O.
    """
    held = block["n_present"] if "n_present" in block else None
    different = block["n_distinct"] if "n_distinct" in block else None
    if not isinstance(held, int) or not isinstance(different, int):
        return True
    if held != len(present) or different < 1:
        return True
    line = max(_DATE_CODES_LINE, parsing.census_floor(settings.small_cell_floor))
    return held - different + 1 >= line


@dataclasses.dataclass(frozen=True)
class DateCodesSeen:
    """What one pass over a table's columns found about dates beside codes.

    `questions` are the codes questions to put. `answered` are the
    columns whose codes stand only because the person declared them
    kept -- an answer of `real-value`, or `--keep-value` typed -- each
    as the question it would have been: such a column is asked no
    question of what kind its values are, and gets no checklist line
    calling it codes, as while the question stood (review of lane R1,
    item 2) -- but a column the answer leaves read as a measurement keeps
    its checklist line, owner decision D14's (second review, item 3).
    `day_or_month` are the columns asked about whose other
    cells read both ways under a slashed pair (item 4), for the file's
    day-or-month question; and `century` the names of those whose answer
    `missing` reads them with a two-figure year (the Codex review of
    landing R2a, item 5), for question Q5 in the same file.
    """

    questions: "tuple[Question, ...]" = ()
    answered: "tuple[Question, ...]" = ()
    day_or_month: "tuple[DayOrMonth, ...]" = ()
    century: "tuple[str, ...]" = ()


def date_code_questions(
    document: "dict[str, object]",
    table_columns: "list[list[str]]",
    settings: taxonomy.Settings,
    already: "list[str]",
    split: "SplitColumns | None" = None,
    decimal_commas: "tuple[str, ...]" = (),
    stored_as: "tuple[str, ...]" = (),
) -> "list[Question]":
    """The codes questions `date_codes_seen` finds, as a list."""
    return list(
        date_codes_seen(
            document,
            table_columns,
            settings,
            already,
            split,
            decimal_commas,
            stored_as,
        ).questions
    )


def _as_the_classifier_reads(
    name: str,
    values: "list[str]",
    settings: taxonomy.Settings,
    found: DateCodes,
    decimal_comma: bool,
    stored_as: str,
) -> "DateCodes | None":
    """What was seen, as the classifier reads the column once its codes are missing.

    The question promises a reading -- "read as dates written as ..." --
    and the classifier is asked for it (`taxonomy.role_read`), with each
    code declared missing and any word declared kept that one of them
    would match taken out, which is what the answer `missing` does: the
    question is put only where that run reads the column as dates or
    times, and says the member or clock form that run reads it under
    and the cells that run leaves unread (the Codex review of lane R1,
    item 3, and of landing T1, item 5). None where the answer would give
    any other role.

    THE CELLS LEFT UNREAD ARE THAT RUN'S OWN COUNT OF THEM (the
    verification of the repairs of the Codex review of lane R1, its
    open item 1). The cells that run reads are counted among the cells
    it still holds, and a cell it sets aside as a stand-in date --
    `1900-01-01` beside real days -- is held no more, though the reading
    parses it. Taken as the cells read, that count said of 950 ISO
    dates, thirty `1900-01-01` and twenty `UNK` that 950 of the 1000
    read as dates and that 30 cells besides the code read as neither
    and would "stay unread whatever the answer" -- while the answer
    `missing` left none unread and counted the thirty missing, by their
    spelling. So the cells left unread are those that run holds and does
    not read, and every other present cell that is no code is one the
    reading reads: 980 of the 1000, and every other value is the code,
    as 110cb46 said.
    """
    named: "list[str]" = []
    identities: "list[tuple[str, object]]" = []
    for spelling, _rows in found.codes:
        named += [spelling]
        identities += [_declared_identity(spelling)]
    kept = [
        one
        for one in settings.kept_values
        if _declared_identity(one) not in identities
    ]
    answered = dataclasses.replace(
        settings,
        kept_values=tuple(kept),
        declared_missing_values=settings.declared_missing_values
        + tuple(named),
    )
    try:
        role, reading, n_read, held = taxonomy.role_read(
            name, values, answered, decimal_comma, stored_as
        )
    except ValueError:
        return None
    if role != taxonomy.ROLE_DATETIME and role != taxonomy.ROLE_CLOCK:
        return None
    if not reading:
        return None
    coded = 0
    for _spelling, rows in found.codes:
        coded = coded + rows
    unread = held - n_read
    return DateCodes(
        reading, found.codes, found.n_present - coded - unread, found.n_present
    )


def date_codes_seen(
    document: "dict[str, object]",
    table_columns: "list[list[str]]",
    settings: taxonomy.Settings,
    already: "list[str]",
    split: "SplitColumns | None" = None,
    decimal_commas: "tuple[str, ...]" = (),
    stored_as: "tuple[str, ...]" = (),
) -> DateCodesSeen:
    """Every column of dates or times that writes a few repeated codes.

    Asked of every column nobody declared, whatever it was read as --
    labels, free text, numbers, or dates and times with cells left
    unread -- because the codes are what moved it there; a column of
    dates or times every cell of which its reading parses has no code to
    ask about and is passed over without its cells being read. Each
    column's present cells are taken from ``split`` where
    `questions_and_splits_for` split that very column under these
    settings, and each is counted once.

    A COLUMN ASKED ABOUT HERE IS ASKED NOTHING ELSE: `00/00/0000` beside
    `03/17/2023` is two numbers joined by a mark on every row, and the
    joined question that shape raises would offer a blood pressure
    reading of a column of dates. The caller takes these columns out of
    the others (`without_columns_of`) -- and the `answered` ones too,
    whose codes the person declared kept: the joined question is no
    more the column's after that answer than before it.

    Each question names the other columns its answer would reach
    (`codes_elsewhere`, one pass over the table for every question,
    reading each column declared in ``decimal_commas`` as the
    declaration does), and a column whose dates read either way once
    its codes are out is put in the day-or-month question as well, so
    one file asks both and one answering run reads the column right.

    Guarantees: a fixed function of the arguments, in the table's own
    column order; opens nothing; prints nothing; and no cell of any
    column appears in what it returns.
    """
    blocks = document["columns"]
    if not isinstance(blocks, list):
        return DateCodesSeen()
    pending = date_codes_pending(
        document, table_columns, settings, already, split, decimal_commas,
        stored_as,
    )
    # Where else each column's codes stand, for every question at once.
    elsewhere_of = codes_elsewhere(
        document,
        table_columns,
        [(place, codes) for _name, _role, place, codes in pending.pending],
        settings,
        decimal_commas,
    )
    return date_codes_found(pending, elsewhere_of, settings)


@dataclasses.dataclass(frozen=True)
class DateCodesPending:
    """`date_codes_seen`'s first walk: what every column shows on its own, before the other columns are counted.

    ``pending`` holds each column asked about -- its name, its role, its
    0-based place and the codes seen in it -- for `codes_elsewhere` to
    count in the other columns; ``answered``, ``day_or_month`` and
    ``century`` are `DateCodesSeen`'s own. Split out so a table read one
    group of columns at a time is walked a group at a time, what each
    group shows put together in column order (lane SR, plan P4-D400).
    """

    pending: "tuple[tuple[str, str, int, DateCodes], ...]" = ()
    answered: "tuple[Question, ...]" = ()
    day_or_month: "tuple[DayOrMonth, ...]" = ()
    century: "tuple[str, ...]" = ()


def date_codes_pending(
    document: "dict[str, object]",
    table_columns: "list[list[str]]",
    settings: taxonomy.Settings,
    already: "list[str]",
    split: "SplitColumns | None" = None,
    decimal_commas: "tuple[str, ...]" = (),
    stored_as: "tuple[str, ...]" = (),
) -> DateCodesPending:
    """`date_codes_seen`'s walk of each column on its own (`DateCodesPending`).

    Guarantees: a fixed function of the arguments, in the order of the
    document's columns; opens nothing; prints nothing.
    """
    pending = date_codes_pending_in_a_walk(
        document, table_columns, settings, already, split, decimal_commas,
        stored_as, True,
    )
    if pending is None:
        raise ValueError("synthtwin internal check: the codes question refused to describe")
    return pending


def date_codes_pending_in_a_walk(
    document: "dict[str, object]",
    table_columns: "list[list[str]]",
    settings: taxonomy.Settings,
    already: "list[str]",
    split: "SplitColumns | None",
    decimal_commas: "tuple[str, ...]",
    stored_as: "tuple[str, ...]",
    describes: bool,
) -> "DateCodesPending | None":
    """`date_codes_pending`, or None where ``describes`` is False and a column would be described.

    The codes question's reading of a column once its codes are missing
    (`_as_the_classifier_reads`) is a describe, and is made beside the
    column's own group, never beside a walk, as Q6's is
    (`date_columns_seen_in_a_walk`; lane H3's second repair, plan
    P4-D423). Guarantees: otherwise `date_codes_pending`'s.
    """
    blocks = document["columns"]
    if not isinstance(blocks, list):
        return DateCodesPending()
    answered: "list[Question]" = []
    order: "list[DayOrMonth]" = []
    centuries: "list[str]" = []
    pending: "list[tuple[str, str, int, DateCodes]]" = []
    position = 0
    for block in blocks:
        position = position + 1
        if not isinstance(block, dict) or position > len(table_columns):
            continue
        name = f"{block['name']}"
        role = f"{block['role']}"
        if name in already or role == taxonomy.ROLE_EMPTY:
            continue
        if role == taxonomy.ROLE_DATETIME or role == taxonomy.ROLE_CLOCK:
            unread = block["n_unparsed"] if "n_unparsed" in block else 0
            if not isinstance(unread, int) or unread < 1:
                continue
        if (
            split is not None
            and position - 1 in split.present
            and split.cells[position - 1] is table_columns[position - 1]
            and split.settings == settings
        ):
            present = split.present[position - 1]
        else:
            present, _absent = taxonomy.split_missing(
                table_columns[position - 1], settings
            )
        if not _a_spelling_can_reach_the_line(block, present, settings):
            continue
        counted = _spellings_counted(present)
        n_rows = len(table_columns[position - 1])
        comma = name in decimal_commas
        storage = (
            stored_as[position - 1] if position - 1 < len(stored_as) else ""
        )
        seen = _codes_and_rest(counted, len(present), settings, n_rows, False)
        if seen is None:
            if not settings.kept_values:
                continue
            # WHAT WAS DECLARED KEPT, COUNTED AS IT STANDS: where the
            # codes are back once nothing is kept, the person kept them,
            # and the column is one asked about and answered -- where the
            # question would have been put, which the classifier says.
            stood = _codes_and_rest(counted, len(present), settings, n_rows, True)
            if stood is not None and not describes:
                return None
            if stood is not None and _as_the_classifier_reads(
                name,
                table_columns[position - 1],
                settings,
                stood[0],
                comma,
                storage,
            ) is not None:
                answered += [
                    Question(
                        name, role, BECAUSE_DATE_CODES, "", [], ANSWER_REAL_VALUE
                    )
                ]
            continue
        rest = seen[1]
        if not describes:
            return None
        confirmed = _as_the_classifier_reads(
            name, table_columns[position - 1], settings, seen[0], comma, storage
        )
        if confirmed is None:
            continue
        codes = confirmed
        # ...and lane HX5's shape, where its rule reaches the column too
        # (plan P4-D436; Codex's review, item 3): one question, the codes
        # question, offering `identifier` and holding until answered.
        if _whole_numbers_each_on_one_row(present, role, comma, name):
            codes = dataclasses.replace(
                codes, each_on_one_row=_each_on_one_row_said(present, comma, name, role)
            )
        pending += [(name, role, position - 1, codes)]
        if codes.reading in _MONTH_FIRST_MEMBERS or _month_first_layout(
            codes.reading
        ):
            either = day_or_month_seen(list(rest), codes.reading)
            if either is not None:
                order += [DayOrMonth(name, either.months, either.days)]
        # ...and its century, where that reading's year is two figures
        # (the Codex review of landing R2a, item 5), for the same reason.
        if reads_two_figure_years(codes.reading):
            centuries += [name]
    return DateCodesPending(
        tuple(pending), tuple(answered), tuple(order), tuple(centuries)
    )


def date_codes_found(
    pending: DateCodesPending,
    elsewhere_of: "dict[int, tuple[Elsewhere, ...]]",
    settings: taxonomy.Settings,
) -> DateCodesSeen:
    """`date_codes_seen`'s questions, from its walk and `codes_elsewhere`'s count.

    Guarantees: a fixed function of the arguments; opens nothing.
    """
    found: "list[Question]" = []
    for name, role, place, codes in pending.pending:
        elsewhere = elsewhere_of[place] if place in elsewhere_of else ()
        coded_said = _date_codes_shape(codes, settings.small_cell_floor, elsewhere)
        coded_choices = _date_code_choices(
            role, settings.small_cell_floor, codes, elsewhere
        )
        if codes.each_on_one_row:
            coded_said = f"{codes.each_on_one_row}; and {coded_said}"
            coded_choices += [
                _each_on_one_row_identifier_choice(role, settings.small_cell_floor)
            ]
        found += [
            Question(
                name, role, BECAUSE_DATE_CODES, coded_said, coded_choices, ANSWER_KEEP
            )
        ]
    return DateCodesSeen(
        tuple(found), pending.answered, pending.day_or_month, pending.century
    )


# THE QUESTIONS A COLUMN OF DATES BESIDE CODES IS NOT ASKED (plan
# P4-D381): the ones about what KIND of value its cells hold -- numbers
# joined by a mark, a code register written in figures, a point between
# thousands -- which the codes question answers in their place. A
# question of another kind about the same column, such as which clock
# its hours are written on, still stands beside it.
_ANSWERED_BY_THE_CODES_QUESTION = (
    BECAUSE_JOINED,
    BECAUSE_PADDED,
    BECAUSE_FIXED_WIDTH,
    BECAUSE_GROUPED_FIXED_WIDTH,
    BECAUSE_POINT_THOUSANDS,
    # ...and lane HX5's (plan P4-D436), whose shape and `identifier` the
    # codes question then carries, holding the column as HX5's would.
    BECAUSE_EACH_ON_ONE_ROW,
)


def without_columns_of(
    questions: "list[Question]", asked: "list[Question]"
) -> "list[Question]":
    """``questions`` less those about what kind of values a column ``asked`` names holds.

    Guarantees: accepts two lists of questions; returns the first's in
    its own order, less each one whose column the second names and
    whose reason is one the codes question answers in its place
    (`_ANSWERED_BY_THE_CODES_QUESTION`). Determinism: a function of the
    two. Raises nothing. No I/O.
    """
    named: "list[str]" = []
    for question in asked:
        named += [question.name]
    return [
        question
        for question in questions
        if question.name not in named
        or question.reason not in _ANSWERED_BY_THE_CODES_QUESTION
    ]


# The one question the checklist puts, in the words every surface uses.
CHECKLIST_QUESTION = (
    "Which of these columns hold codes or ID numbers rather than "
    "measurements?"
)
# The same question as a screen heading. Written out rather than
# upper-cased at the call site: the offline audit reads a single
# named attribute of a module and no deeper, so `CHECKLIST_QUESTION
# .upper()` is two steps past `asking` and is refused (plan D6.2).
CHECKLIST_HEADING = (
    "WHICH OF THESE COLUMNS HOLD CODES OR ID NUMBERS RATHER "
    "THAN MEASUREMENTS?"
)
# What the file is, said on its own face. It is real-derived material
# like the other five files a full run leaves behind: it names columns,
# it counts cells, and it says what each column's shape is. It carries
# no value of the table, and that is a narrower promise than being
# anonymous (amendment A-P4-58).
FILE_CARRIES = (
    "This file was written from your real table. It names your columns, "
    "counts their cells and describes the shape of what they hold. It "
    "carries no value of your table. Keep it under the same rules your "
    "institution applies to the table itself."
)
# EVERY QUESTION ABOUT A COLUMN NEEDS AN ANSWER (lane FIXD1; the owner's
# ruling of 2026-12-14, final: "No question about a COLUMN may be answered by
# the tool on its own. People must read the column and choose."). Until it,
# this said "Columns you leave blank keep the reading named in
# 'read_as_now'": a blank answers nothing now, and a run with nobody at the
# keyboard refuses a file that leaves one.
HOW_TO_ANSWER = (
    "Every question about a column in this file needs an answer: write one "
    "of the answers offered beside 'your_answer' -- under 'asked', under "
    "the checklist for each of its columns, and under the question who each "
    "row is about where this file holds it -- save the file, and run "
    "synthtwin again on the same table naming this file after --answers. "
    "Where a question keeps a column hidden, capped or as it stands while "
    "it is open, it offers 'not sure', which keeps it so until you answer "
    "otherwise. A blank answers nothing: synthtwin answers no question about "
    "a column for you, so a run with nobody at the keyboard writes nothing "
    "but this file while one is left blank. "
    "Or leave this file as it is and write your answers in a plain text "
    "file instead, one line each, 'column = answer', and name that file "
    "after --answers. Write each column's name exactly as this file "
    "writes it, capitals included; the numbers the screen prints beside "
    "the questions are not read there, but a number alone answers a "
    "question about the file. Where two questions about one column take "
    "the same answer, answer them here or at the keyboard, or, once the "
    "first is answered, write its line twice, one line for each question. At "
    "a keyboard synthtwin also puts these questions on the screen. A question "
    "about the file itself (under 'about_your_file') left blank keeps the "
    "reading named in 'read_as_now'."
)


# The chain's one entry in the questions file (lane CHa, plan P4-D418),
# written only behind its switch.
BETWEEN_COLUMNS = "between_columns"
BETWEEN_COLUMNS_QUESTION = (
    "These pairs of columns share a family table, so the twin carries each "
    "of them exactly at its published bands. To ask for a pair to be tried "
    "together, write it under 'add'; to ask for one to be left apart, write "
    "it under 'drop'. Nothing waits for an answer: the description is "
    "written either way."
)


# THE SUBJECT QUESTION (lane GRa, plan P4-D449; plan P4-D418 limit (3):
# "owed before stage 6 ships"), beside the person question of
# `person_questions`, written only behind the chain's switch, in the
# chain's one entry of the file. The table layer's proof holds for one
# row per person (ruling R4), and whether one person may stand on several
# rows is a fact about the DATA that no rule reads reliably from the
# cells: a table may hold several rows a person with no column naming the
# person at all. So where no person column is declared or answered and two
# eligible columns could draw a chain, the question is put, and until it is
# answered no chain is drawn.
ROWS_PER_PERSON = "rows_per_person"
ROWS_PER_PERSON_QUESTION = (
    "Can one person (a patient, a participant or another subject) stand on "
    "more than one row of this table? Write 'one row each' if every row "
    "describes a different person. If one person may have several rows, "
    "write the name of the column that identifies the person; if no column "
    "identifies the person, write 'several rows, no column names the "
    "person'; if you are not sure, write 'not sure'."
)
ROWS_PER_PERSON_SEEN = (
    "No column is declared or answered as the column that identifies the "
    "person each row is about."
)
ROWS_PER_PERSON_SEEN_KEYS = (
    "These columns hold record numbers that repeat, and nothing says whether "
    "each identifies the person or a record of the person (an encounter, an "
    "order, an account): "
)
ROWS_PER_PERSON_STANDING = (
    "Until this is answered, no relationship between columns is published "
    "for this table."
)
ANSWER_ONE_ROW_EACH = "one row each"
ANSWER_NO_PERSON_COLUMN = "several rows, no column names the person"
# THE PERSON QUESTION'S `identifier` ANSWER, SPLIT IN TWO BEHIND THE SWITCH
# (lane GRa, RULINGS 1 (1)): one question, two readings of the same key. The
# patient layer counts in patients, so a count over an encounter key would be
# a count of encounters called patients (MEASURED on the invented lines of
# the statistics skeptic: 5,663 "patients" for 1,566 people). `identifier`
# then says the person; `record` a record of the person. Both hold the values.
ANSWER_RECORD = "record"
PERSON_ANSWER_MEANS = (
    "identifies the person -- rows sharing a value of it are one person "
    "(a patient, a participant or another subject), and it is a key nothing "
    "should publish"
)
RECORD_ANSWER_MEANS = (
    "identifies a record of the person -- a stay, a visit, an operation, an "
    "order, an account -- so rows sharing a value of it are one record and "
    "one person may hold several; it is a key nothing should publish"
)
# THE STAY OF THE PATIENT, NAMED AT ITS OWN QUESTION (lane FIXH1, STATDIAG-1's
# class 2). A repeating column of ID numbers asked what it holds offered no
# answer saying "a stay of the patient": on the public intensive-care orders
# table the stay was answered an ID number, the patient was named, and the twin
# kept no stay's rows together (the stays made-up blocks of 40 or 41 orders, a
# stay's rows disagreeing on its outcome). Such a question now offers `record`
# beside `identifier` (`with_the_record_answer`), in these words; the
# description holds the column exactly as `identifier` does, and the inside
# record reads its rows a stay at a time inside the patient.
RECORD_STAY_MEANS = (
    "the number of a stay, a visit or an operation of the patient -- rows "
    "sharing a value of it are one stay of one patient, and a patient may "
    "hold several; its numbers are never shown"
)
# The key under the chain's entry that carries both readings between rounds:
# the kept answers of `answered_before` read `identifier` for either.
COLUMNS_SAID = "columns_said"
# A NAME THAT SAYS THE PERSON SKIPS THE ASKING (the same ruling, optional): a
# closed list of words read whole, each a word of the column's name split at
# its marks and at a small letter before a capital. Every word of the name is a
# person word or a word for a key, or a figure, and one is a person word: so
# `patient_visit_id` and `patient_name` are asked (a name is shared; a visit is
# a record). Its false alarms are counted in P4-D449.
PERSON_WORDS = frozenset((
    "beneficiary", "client", "enrollee", "individual", "member", "participant",
    "pat", "patid", "patient", "patientid", "person", "personid", "pid",
    "ptid", "resident", "subject", "subjectid", "subjid", "usubjid",
))
# ...under a name of its own (batch 4p's fix round, the orchestrator's LANE
# I4p RULINGS 5 (1)): this list was named `KEY_WORDS`, as lane HB's list of
# words that name a key is (`named_as_a_key`); the merge kept both, the later
# won at import, and `CSN`, `EMPI` and `uuid` named no key there.
PERSON_KEY_WORDS = frozenset((
    "code", "guid", "id", "ident", "identifier", "key", "nbr", "no", "nr",
    "num", "number", "pseudo", "ref", "reference", "sk", "surrogate", "uid",
))


def _name_words(name: str) -> "list[str]":
    """A column name's words, lower case, split at every mark and at a small letter or figure before a capital."""
    if not isinstance(name, str):
        raise TypeError("a column name is text")
    words: "list[str]" = []
    word = ""
    small_before = False
    for at in range(len(name)):
        letter = name[at]
        cased = letter.lower() != letter.upper()
        if not cased and not letter.isdigit():
            if word:
                words += [word]
            word = ""
            small_before = False
            continue
        capital = cased and letter != letter.lower()
        if capital and small_before:
            words += [word]
            word = ""
        word = word + letter.lower()
        small_before = not capital
    if word:
        words += [word]
    return words


def _all_figures(word: str) -> bool:
    """Whether a word of a name is written in figures alone."""
    if not isinstance(word, str):
        raise TypeError("a word is text")
    return word.isdigit()


def names_a_person(name: str) -> bool:
    """Whether a column's name, read whole, says the person and no record of the person.

    Guarantees: a fixed function of the name; reads no cell. Boundary: the
    words decide only whether a repeating key declared as record numbers is
    asked about; the key's values stay held either way.
    """
    words = _name_words(name)
    return any(word in PERSON_WORDS for word in words) and all(word in PERSON_WORDS or word in PERSON_KEY_WORDS or _all_figures(word) for word in words)


def patients_columns(names: "list[str]", keyed: "list[list[str]]") -> "list[int]":
    """Of the columns answered to name the person, the places of those whose keys say which rows are one person's (plans P4-D764 and P4-D768): the ONE rule of the description, the private record and the last check.

    ``keyed`` holds each column's cells as the persons they name (`profile.subject_keys`), '' for nobody. A column counts where two rows
    share a key and it holds the table floor of people, a blank cell one of them; of these, those named as a patient's where one
    is (`numbers_a_patient`). Read on the KEYS, never on the spellings: one number written with a nought more on every row repeats.
    A fixed function of its arguments; raises nothing."""
    held: "list[int]" = []
    for at in range(len(names)):
        filled = [key for key in keyed[at] if key]
        different = len(set(filled))
        if different < len(filled) and different + len(keyed[at]) - len(filled) >= parsing.TABLE_PEOPLE_FLOOR:
            held += [at]
    named = [at for at in held if numbers_a_patient(names[at])]
    if not named:
        return held
    # ...A PATIENT'S NUMBER LEFT OUT NEARLY EVERYWHERE JOINS ROWS, AND SAYS NOTHING OF THE OTHERS: beside a whole key of
    # another name it does not put that key aside (`record_id` on every row, `patient_id` on ten of 20,000).
    if any(_people_named(keyed[at]) >= parsing.TABLE_PEOPLE_FLOOR for at in named):
        return named
    return [at for at in held if at in named or _people_named(keyed[at]) >= parsing.TABLE_PEOPLE_FLOOR]


def _people_named(keys: "list[str]") -> int:
    """How many people a column of keys tells apart, all its rows that name nobody one of them."""
    return len(set(keys))


def one_key_a_person(keyed: "list[list[str]]", at: int, every: bool = False) -> "list[str] | None":
    """The keys of column ``at`` of a patient's columns (`patients_columns`), those of one person made one key, the first the
    table holds; None where each key already is one person's, which leaves the column as it was. A row that names nobody there
    names nobody, and the keys are merged alone: a value can only look held by fewer people than before (plan P4-D768).

    ``every``: all of the columns are named as the patient's, so a key of ANY of them names the patient, as `people_joined`
    has it (plan P4-D770), and a row left empty here is the person another of the columns names on it, under a key no cell
    gives; unknown is only the row no column names. Two record systems in one table, 1,200 patients each under its own
    number: each half was ONE unknown person under the other's number, so its wards and codes, some 300 patients each,
    were published nowhere and both columns of numbers stood empty (plan P4-D772, part 8). A value is then held by as many
    people as the joined rows have, never by more. Beside a column of another name the keys are merged alone: it may number
    the stays, and thirteen stays of one patient whose own number is left empty must never pass for thirteen people."""
    own = keyed[at]
    people = joined_people(own, [keyed[place] for place in range(len(keyed)) if place != at], every)
    key_of: "dict[int, str]" = {}
    merged = False
    out: "list[str]" = []
    for row in range(len(own)):
        if not own[row] and (not every or people[row] == len(own)):
            out += [""]
            continue
        if people[row] not in key_of:
            key_of[people[row]] = own[row] or f"\x00{people[row]}"
            merged = merged or not own[row]
        elif key_of[people[row]] != own[row]:
            merged = True
        out += [key_of[people[row]]]
    return out if merged else None


def all_number_a_patient(names: "list[str]") -> bool:
    """Whether every one of the joined columns is named as the patient's (`numbers_a_patient`), so that a key of any of them
    names the patient: asked by the description, the private record and the last check alike (plan P4-D772)."""
    return bool(names) and all(numbers_a_patient(name) for name in names)


def people_joined(names: "list[str]", keyed: "list[list[str]]", held: "list[int]") -> "list[int]":
    """Each row's person as a number, by the columns ``held`` of a patient's columns (`patients_columns`): the one rule of
    the private record and the last check (`joined_people`).

    WHO IS KNOWN (plans P4-D770 and P4-D772). Where the columns held are ALL named as the patient's, a key of any of them names
    the patient: 1,000 patients by one number and 1,000 others by a second are 2,000. Else one of them may be a stay's: a
    row is known by the column that joins the most rows alone, and the stays that no key of it reaches are one unknown
    person's, since thirteen stays of one patient must never pass for thirteen people. A fixed function of its arguments;
    raises nothing."""
    first = the_widest(keyed, held)
    others = [at for at in held if at != first]
    every = all_number_a_patient([names[at] for at in held])
    return joined_people(keyed[first], [keyed[at] for at in others], every)


def the_widest(keyed: "list[list[str]]", held: "list[int]") -> int:
    """Of the columns ``held``, the one that joins the most rows, each row that names nobody counted alone; the first of the table among equals."""
    found, fewest = held[0], -1
    for at in held:
        filled = [key for key in keyed[at] if key]
        people = len(set(filled)) + len(keyed[at]) - len(filled)
        if fewest < 0 or people < fewest:
            found, fewest = at, people
    return found


def joined_people(keys: "list[str]", others: "list[list[str]]", every: bool = False) -> "list[int]":
    """Each row's person as a number, rows sharing a key of ``keys`` or of any of ``others`` (`profile.subject_keys`),
    or joined through other rows, being one person. An empty key joins nobody -- a second number of the patient is often
    left out -- and every row that no key of ``keys`` reaches (with ``every``: no key of any) is ONE unknown person,
    numbered past all rows."""
    parent: "list[int]" = []
    met: "dict[tuple[int, str], int]" = {}

    def top(at: int) -> int:
        while parent[at] != at:
            parent[at] = parent[parent[at]]
            at = parent[at]
        return at

    columns = [keys, *others]
    out: "list[int]" = []
    for row in range(len(keys)):
        mine = len(parent)
        parent += [mine]
        for at in range(len(columns)):
            key = columns[at][row]
            if not key:
                continue
            if (at, key) in met:
                theirs = top(met[(at, key)])
                parent[max(mine, theirs)] = min(mine, theirs)
                mine = min(mine, theirs)
            else:
                met[(at, key)] = mine
        out += [mine]
    named = {top(out[row]) for row in range(len(keys)) if keys[row] or (every and any(other[row] for other in others))}
    return [each if each in named else len(keys) for each in (top(at) for at in out)]


# The words that say a hospital's number of the patient before a word for a key, and the two that do side by side (plan P4-D772).
_PATIENTS_CHART = frozenset(("chart", "medrec", "nhs", "pt"))
_PATIENTS_RECORD = frozenset((("medical", "record"), ("health", "record"), ("med", "rec")))


def numbers_a_patient(name: str) -> bool:
    """Whether a column's name, read whole, says the person or a hospital's number for the person (plan P4-D764).

    Read only to tell, of several columns the person answered an identifier, the patient's from a stay's or a
    clinician's; it skips no question. A hospital's number is `empi`, or three letters ending in RN whatever letter
    opens them, as `names_a_persons_number` reads them, but for PRN; or `medical_record_number`, `chart_no`, `hospital_no`,
    `nhs_number`, `pt_id` (plan P4-D772), never `hospital_id`, a hospital, nor `account_no`, often a stay's. Guarantees: a
    fixed function of the name; reads no cell. Raises TypeError for a name that is not text. No I/O."""
    words = _name_words(name)
    numbers = [word == "empi" or (len(word) == 3 and word[-2:] == "rn" and word != "prn") for word in words]
    for at in range(len(words) - 1):
        after = words[at + 1]
        if (words[at] in _PATIENTS_CHART and after in PERSON_KEY_WORDS) or (words[at] == "hospital" and after in _NUMBER_SAID):
            numbers[at] = True
        elif (words[at], after) in _PATIENTS_RECORD and at + 2 < len(words) and words[at + 2] in PERSON_KEY_WORDS:
            numbers[at] = numbers[at + 1] = True
    return any(numbers[at] or words[at] in PERSON_WORDS for at in range(len(words))) and all(
        numbers[at] or words[at] in PERSON_WORDS or words[at] in PERSON_KEY_WORDS or _all_figures(words[at])
        for at in range(len(words)))


# The answers a question of ID numbers may offer beside the stay of the patient (lane FIXH1): a question offering any
# other -- a unit, a decimal comma -- reads a column that may be amounts, never a stay's number, and is left as it
# stands. ...BUT THE NUMBERS THAT COULD BE DAYS OR SECONDS (plan P4-D636): visits numbered in five figures, or in the
# ten a hospital's encounter numbers often have, lie where such dates are counted, so their one question asks about
# dates; it offers the stay too, unless the column's name says a date or a time (`_may_number_stays`).
_BESIDE_THE_STAY = frozenset(("keep", "joined", "measurement", "code", "identifier", "not sure"))
# ...and only where the question reads ONE key a cell, by its shape (a padded, fixed-width or grouped number, two
# numbers joined, numbers joined by points): a cell holding several record numbers (`BECAUSE_LISTED_RECORD_NUMBERS`)
# is a list of records, never one stay.
_STAY_SHAPES = frozenset(("padded", "fixed-width", "two-numbers", "grouped-fixed-width",
                          "whole-numbers-joined-by-points", "whole-numbers-each-on-one-row-or-in-sequence"))


def with_the_stay(question: Question) -> Question:
    """One question with the stay of the patient offered after `identifier` (lane FIXH1): `record`, in
    `RECORD_STAY_MEANS`'s words, publishing what `identifier` publishes; as it stands where it offers `record` already
    or no `identifier`. A fixed function of the question; no value of the table; raises nothing."""
    if offers_record(question):
        return question
    choices: "list[Choice]" = []
    for choice in question.choices:
        choices += [choice]
        if choice.answer == ANSWER_IDENTIFIER:
            choices += [dataclasses.replace(choice, answer=ANSWER_RECORD, means=RECORD_STAY_MEANS)]
    return dataclasses.replace(question, choices=choices)


def _may_number_stays(question: Question) -> bool:
    """Whether a question's column, one key a cell, may hold the numbers of a stay: by its shape and its other answers
    (`_STAY_SHAPES`, `_BESIDE_THE_STAY`), or numbers that could be dates kept as a count (`BECAUSE_DATE_COUNTS`) in a
    column whose name says no date and no time (`taxonomy.DATE_NAME_WORDS`; plan P4-D636). Raises nothing."""
    offered = [choice.answer for choice in question.choices]
    if question.reason == BECAUSE_DATE_COUNTS:
        return not any(word in taxonomy.DATE_NAME_WORDS for word in taxonomy.name_words(question.name)) and all(
            answer in _BESIDE_THE_STAY or answer in date_counts.MEMBERS for answer in offered)
    return question.reason in _STAY_SHAPES and all(answer in _BESIDE_THE_STAY for answer in offered)


def with_the_stay_answer(asked: "list[Question]", repeating: "frozenset[str] | set[str]") -> "list[Question]":
    """THE STAY OF THE PATIENT (lane FIXH1): a question of ID numbers that offers `identifier` about a column whose
    values repeat (``repeating``: the description's columns holding more cells than different values), read as one
    key a cell that may number stays (`_may_number_stays`), offers `record` after it (`with_the_stay`); every other
    question as it stands (the person question among them). Put at the keyboard's list of ID numbers as the word
    `stay`, and in the questions file. Guarantees: a fixed function of its arguments; the same questions in the same
    order; no value of the table."""
    return [
        with_the_stay(question)
        if question.reason != BECAUSE_REPEATS_AND_MANY and question.name in repeating and _may_number_stays(question)
        else question
        for question in asked
    ]


# THE ID NUMBER THAT LIES INSIDE THE NAMED PATIENT, ASKED (plan P4-D636). A repeating column written with letters and
# figures was read as an ID number and asked nothing once the patient was named -- on the command, or by a column
# standing before it -- so nobody could say it numbers the patient's stays, and the twin kept no stay's rows together;
# the same column in plain figures, or standing before the patient's, was asked and offered the stay. With the patient
# named, each such column whose values stand each on one patient's rows, many patients holding several
# (`cli._ids_inside_the_patient`), is asked this one question, whatever its place in the table and however it is
# written. A column of numbers written so (`Visit 101`, `2019/10001`) is asked what it holds, and is described as
# record numbers until answered, as every question offering `identifier` holds it (`unanswered_identities`).
BECAUSE_INSIDE_THE_PATIENT = "each-value-inside-one-patient-and-several-a-patient"


@dataclasses.dataclass(frozen=True)
class InsideThePatient:
    """A column whose values each stand on one patient's rows (plan P4-D636).

    ``name`` and ``role`` as the description reads it; ``different`` its
    different values; ``several`` the patients holding two or more of them;
    ``every`` whether no value stands under two patients (else a few do).
    Counts only.
    """

    name: str
    role: str
    different: int
    several: int
    every: bool


def inside_the_patient_questions(found: "list[InsideThePatient]", floor: int) -> "list[Question]":
    """One question to each column of ``found`` (plan P4-D636): an ID number, or the number of a stay of the patient; a
    column read as numbers also measurements or codes. Guarantees: a fixed function of its arguments, in their order;
    counts of values and of patients in the words, no value of the table; raises nothing."""
    asked: "list[Question]" = []
    for one in found:
        numbered = one.role not in (taxonomy.ROLE_IDENTIFIER, taxonomy.ROLE_TEXT)
        choices = _numeric_choices(ANSWER_MEASUREMENT, one.role, floor) if numbered else [
            Choice(
                ANSWER_IDENTIFIER,
                "ID numbers -- a number given to one order, sample or test, never shown",
                _publishes_under(ANSWER_IDENTIFIER, one.role, floor),
            )
        ]
        asked += [
            with_the_stay(
                Question(
                    one.name,
                    one.role,
                    BECAUSE_INSIDE_THE_PATIENT,
                    f"{'each' if one.every else 'nearly each'} of its {one.different:,} different values stands on "
                    f"the rows of one patient only, and {one.several:,} patients hold two or more of them, as the "
                    f"numbers of a patient's stays, visits, operations or orders do",
                    choices,
                    ANSWER_MEASUREMENT if numbered else ANSWER_IDENTIFIER,
                )
            )
        ]
    return asked


def with_the_record_answer(asked: "list[Question]", repeating: "frozenset[str] | set[str]" = frozenset()) -> "list[Question]":
    """The person questions of a switched run, their `identifier` answer split in two; every other question as it stands.

    ...AND THE STAY OF THE PATIENT (lane FIXH1, `with_the_stay_answer`).
    Guarantees: a fixed function of the list; the same questions in the
    same order; no value of the table. Only a switched run calls it: every
    shipped run since plan P4-D464, so every shipped file offers `record`
    where the person question is put.
    """
    out: "list[Question]" = []
    for question in with_the_stay_answer(asked, repeating):
        if question.reason != BECAUSE_REPEATS_AND_MANY or not offers_identifier(question):
            out += [question]
            continue
        choices: "list[Choice]" = []
        for choice in question.choices:
            if choice.answer == ANSWER_IDENTIFIER:
                choices += [
                    dataclasses.replace(choice, means=PERSON_ANSWER_MEANS),
                    dataclasses.replace(choice, answer=ANSWER_RECORD, means=RECORD_ANSWER_MEANS),
                ]
            else:
                choices += [choice]
        out += [dataclasses.replace(question, choices=choices)]
    return out
ROWS_PER_PERSON_ANSWERS = (
    (
        ANSWER_ONE_ROW_EACH,
        "every row describes a different person",
        "the chain between columns, counted in rows",
    ),
    (
        "the name of a column",
        "that column identifies the person each row is about; its values are held as record numbers",
        "the patient layer, counted in patients, where the column repeats",
    ),
    (
        ANSWER_NO_PERSON_COLUMN,
        "one person may have several rows, and no column says whose rows they are",
        "no relationship between columns",
    ),
    # ...AND `not sure`, written (lane FIXD1; the owner's ruling of 2026-12-14):
    # the question stays as a blank left it until then, answered.
    (
        ANSWER_NOT_SURE,
        "you are not sure: no person's rows are kept together until you give another answer here",
        "no relationship between columns",
    ),
)


def _name_listed(listed: str, name: str) -> str:
    """A list of column names written out, one more name after a comma."""
    if not isinstance(name, str):
        raise TypeError("a column name is text")
    return name if not listed else listed + ", " + name


def rows_per_person_entry(kept: str, keys: "tuple[str, ...]" = ()) -> "dict[str, object]":
    """The subject question's entry of the file's chain entry, with the answer an earlier run kept.

    `keys` are the repeating columns declared as record numbers that no
    answer yet reads as the person or a record of the person (a typed
    `--identifier`, or `identifier` answered to another question): they
    are named in what the run saw, so a typed key is asked once, here.
    Guarantees: a fixed function of the two; no value of the table
    appears in it (the question names only columns).
    """
    seen = ROWS_PER_PERSON_SEEN
    if keys:
        listed = ""
        for key in keys:
            listed = _name_listed(listed, key)
        seen = ROWS_PER_PERSON_SEEN_KEYS + listed + "."
    return {
        "answers_you_can_give": [
            {"answer": answer, "means": means, "publishes": publishes}
            for answer, means, publishes in ROWS_PER_PERSON_ANSWERS
        ],
        "question": ROWS_PER_PERSON_QUESTION,
        "read_as_now": ROWS_PER_PERSON_STANDING,
        "seen": seen,
        "your_answer": kept,
    }


def _trimmed(text: str) -> str:
    """A written answer without its outer spaces."""
    if not isinstance(text, str):
        raise TypeError("an answer is text")
    return text.strip()


def rows_per_person_answer(document: object) -> "tuple[str, str]":
    """The subject question's answer in a handed-back file: the answer as written and the column it names, if any.

    Returns `("", "")` where the question was not answered, `(answer, "")`
    for 'one row each', for 'several rows, no column names the
    person' and for 'not sure' (lane FIXD1: no column, whatever its
    capitals), and `(answer, answer)` where the answer names a column (the
    command checks that the column exists, as it checks every declared
    identifier). Raises nothing.
    """
    if not isinstance(document, dict) or BETWEEN_COLUMNS not in document:
        return "", ""
    entry = document[BETWEEN_COLUMNS]
    question = entry[ROWS_PER_PERSON] if isinstance(entry, dict) and ROWS_PER_PERSON in entry else None
    answer = question["your_answer"] if isinstance(question, dict) and "your_answer" in question else ""
    if not isinstance(answer, str) or not _trimmed(answer):
        return "", ""
    written = _trimmed(answer)
    if written in (ANSWER_ONE_ROW_EACH, ANSWER_NO_PERSON_COLUMN):
        return written, ""
    if parsing.folded(written) == ANSWER_NOT_SURE:
        return ANSWER_NOT_SURE, ""
    return written, written


def columns_said(document: object) -> "tuple[tuple[str, ...], tuple[str, ...]]":
    """The person question's two readings an earlier switched run kept: the persons, and the records.

    Raises nothing; `((), ())` where the file holds none.
    """
    if not isinstance(document, dict) or BETWEEN_COLUMNS not in document:
        return (), ()
    entry = document[BETWEEN_COLUMNS]
    said = entry[COLUMNS_SAID] if isinstance(entry, dict) and COLUMNS_SAID in entry else None
    if not isinstance(said, dict):
        return (), ()
    found: "list[tuple[str, ...]]" = []
    for key in ("person", ANSWER_RECORD):
        listed = said[key] if key in said else ()
        found += [tuple(one for one in listed if isinstance(one, str)) if isinstance(listed, list) else ()]
    return found[0], found[1]


def patients_and_stays_said(document: object) -> "tuple[tuple[str, ...], tuple[str, ...]]":
    """The columns a handed-back questions file says are the patient, and those it says number a stay of the patient, each answer read by its meaning (plan P4-D636).

    What an earlier run kept (`columns_said`), and over it the answer now
    written at the column's own question: `identifier` says the patient
    where the question asks who the person is, and an ID number, neither of
    the two, where it asks about ID numbers (`_says_the_patient`); `record`
    says a stay; any other answer takes back what was kept. Read from
    `columns_said` alone, the answer just written was missed: `--stay
    visit` stood beside "visit is the patient", both were taken for the
    patient, and the twin kept the rows of a visit together and no
    patient's. The subject question's own answer is
    `rows_per_person_answer`'s. Raises nothing.
    """
    said: "dict[str, str]" = {}
    for names, meaning in zip(columns_said(document), (ANSWER_IDENTIFIER, ANSWER_RECORD), strict=True):
        for name in names:
            said[name] = meaning
    for entry in _entries_in_place(document):
        for name, given, offered, _family in _answer_set_against(entry, False):
            if ANSWER_IDENTIFIER not in offered:
                continue
            if given == ANSWER_RECORD or (given == ANSWER_IDENTIFIER and _says_the_patient(entry, offered)):
                said[name] = given
            elif name in said:
                del said[name]
    return (
        tuple(name for name in said if said[name] == ANSWER_IDENTIFIER),
        tuple(name for name in said if said[name] == ANSWER_RECORD),
    )


def between_columns_requests(
    document: object,
) -> "tuple[tuple[tuple[str, str], ...], tuple[tuple[str, str], ...], tuple[str, ...]]":
    """The pairs a handed-back questions file asks the chain to add and to drop, and what it could not read.

    Read from the file's `between_columns` entry (lane CHa, plan P4-D418;
    repair 2, Codex's item 6: the requests were read by nothing and the
    next file wrote them back empty). A request is a list of two column
    names; anything else is returned, as written, among the unread, for
    the screen to name. Nothing where the entry is absent.
    """
    if not isinstance(document, dict) or BETWEEN_COLUMNS not in document:
        return (), (), ()
    entry = document[BETWEEN_COLUMNS]
    if not isinstance(entry, dict):
        return (), (), (f"{entry}",)
    found: "list[tuple[tuple[str, str], ...]]" = []
    unread: "list[str]" = []
    for word in ("add", "drop"):
        asked = entry[word] if word in entry else []
        pairs: "list[tuple[str, str]]" = []
        if not isinstance(asked, list):
            unread += [f"{word}: {asked}"]
            asked = []
        for one in asked:
            if isinstance(one, list) and len(one) == 2 and all(isinstance(name, str) for name in one):
                if (one[0], one[1]) not in pairs:
                    pairs += [(one[0], one[1])]
            else:
                unread += [f"{word}: {one}"]
        found += [tuple(pairs)]
    return found[0], found[1], tuple(unread)


def question_records(
    asked: "list[Question]",
    listed: "list[Question]",
    about_file: "list[Question] | None" = None,
    held_dates: "list[tuple[str, str]] | None" = None,
    put: "tuple[tuple[str, str, str], ...]" = (),
) -> "tuple[results.Asked, ...]":
    """Every entry the questions file holds, as records, in the file's order (lane S5b, plan P4-D441).

    Guarantees:

    - One record for each question about the file (plan P4-D81), each
      column asked, each column of the checklist and each column
      declared as counted dates that did not read so (plan P4-D406), in
      that order, each numbered from 1 within its section. ``put`` names
      the questions put at a prompt in this run, each by its column, role
      and reason (`question_put`); a record of the `asked` section that
      is one of them says so, and another question on the same column
      does not (Codex's review of lane S5b, item 1).
    - A record's ``column`` is the description's column, empty for a
      question about the file, whose ``subject`` -- what the file writes
      under its `column` key -- names what it asks about and no column
      (Codex's review of lane S5b, item 3); a column's record has its
      name in both.
    - The words are the ones the file writes: a question's shape, its
      standing reading and each answer it offers with what the
      description then publishes, all composed here once (A-P4-58); a
      held entry's `saw` is the sentence the file writes for it.
    - Boundary: no value of the table appears in any record. Every
      question carries a shape -- a count, a width or a separator --
      and never a cell; a held entry names the column and the counting
      system the person declared.
    - Determinism: a fixed function of the arguments. Raises nothing.
    """
    found: "list[results.Asked]" = []
    for section, questions in (
        (results.SECTION_ABOUT_FILE, about_file if about_file else []),
        (results.SECTION_ASKED, asked),
        (results.SECTION_CHECKLIST, listed),
    ):
        order = 0
        for question in questions:
            order = order + 1
            offers: "list[results.Offer]" = []
            for choice in question.choices:
                offers += [results.Offer(choice.answer, choice.means, choice.publishes)]
            found += [
                results.Asked(
                    section,
                    order,
                    "" if section == results.SECTION_ABOUT_FILE else question.name,
                    question.role,
                    question.reason,
                    question.shape,
                    question.taken,
                    tuple(offers),
                    section == results.SECTION_ASKED and question_put(question) in put,
                    question.name,
                )
            ]
    order = 0
    for name, member in held_dates if held_dates else []:
        order = order + 1
        found += [
            results.Asked(
                results.SECTION_HELD,
                order,
                name,
                "",
                BECAUSE_HELD_COUNTED_DATES,
                f"you said this column writes its dates as counts "
                f"({member}), and its cells did not read as such dates",
                "",
                subject=name,
            )
        ]
    return tuple(found)


def question_put(question: Question) -> "tuple[str, str, str]":
    """What tells one question put at a prompt from another: its column, role and reason (lane S5b).

    Two questions may stand on one column -- `two-numbers` and the days
    of the year on `2024-001` -- and only the one put at the prompt was
    put (Codex's review of lane S5b, item 1).
    """
    return (question.name, question.role, question.reason)


# WHY A HELD ENTRY STANDS IN THE FILE (plan P4-D406): a column declared as
# counted dates whose cells did not read so, held on every table.
BECAUSE_HELD_COUNTED_DATES = "declared-counted-dates-not-read"


# "NOT SURE", A WRITTEN ANSWER OF THE QUESTIONS FILE (lane FIXD1; the owner's
# ruling of 2026-12-14, final: "No question about a COLUMN may be answered by
# the tool on its own. People must read the column and choose."). A question
# about a column left blank is no answer any more: with nobody at the
# keyboard the run is refused (`cli._column_questions_open`). Where a
# question keeps something of its column hidden while it is open -- a column
# held as ID numbers, the age cap, any Safe Harbor question, the subject
# question -- a person who does not know may say so: `not sure` keeps exactly
# the reading the question stands on while open (what a blank kept until this
# ruling, and what "not sure" typed at the keyboard keeps), and counts as an
# answer. Never offered where the open reading shows the values (a number
# column read as a measurement): there a reading is typed, which answers it.
# (`ANSWER_NOT_SURE` itself stands with the other answers, at the top of this module.)
NOT_SURE_MEANS = (
    "you are not sure: the column stays as 'read_as_now' says -- hidden, "
    "capped or kept as it stands -- until you give another answer here"
)
NOT_SURE_PUBLISHES = (
    "nothing more than it publishes now: what 'read_as_now' keeps hidden "
    "stays hidden"
)


def not_sure_offered(section: str, read_as_now: str, reason: str) -> bool:
    """Whether a question of the questions file offers the written answer `not sure` (lane FIXD1).

    Exactly where it keeps something of its column hidden while it is open:
    a question about a column (the `asked` section or the checklist) read as
    `identifier` (held as ID numbers, P4-D401) or under the Safe Harbor cap
    (`SAFE_HARBOR_TOP_CODED`), and every Safe Harbor question
    (`SAFE_HARBOR_REASONS`, `SH2_SAFE_HARBOR_REASONS`), whose open reading
    holds, caps, blanks or pools. The subject question offers it too
    (`ROWS_PER_PERSON_ANSWERS`). A fixed function of the three; raises
    nothing; no value of the table is read.
    """
    if section not in (results.SECTION_ASKED, results.SECTION_CHECKLIST):
        return False
    if read_as_now in (ANSWER_IDENTIFIER, SAFE_HARBOR_TOP_CODED):
        return True
    return reason in SAFE_HARBOR_REASONS + SH2_SAFE_HARBOR_REASONS


def offered_key(
    column: str, offered: "tuple[str, ...] | list[str]", saw: object = ""
) -> "tuple[str, tuple[str, ...]]":
    """What tells one question about a column from another across two files (lane FIXD1): its column, and the answers it offers but `not sure`, sorted -- and, of the question about values that read as dates, that it is that one (plan P4-D630).

    ``saw`` is the entry's `what_synthtwin_saw`. That question's `no` and
    `yes` are the words of the column's other Safe Harbor questions too, so
    a `no` given to one was shown beside the next one put, of another kind,
    and answered it: nobody had been asked. Raises nothing.
    """
    dates = (_SAFE_HARBOR_DATES_MARK,) if isinstance(saw, str) and SAFE_HARBOR_DATES_SEEN in saw else ()
    return (column, tuple(sorted(word for word in offered if word != ANSWER_NOT_SURE)) + dates)


def _record_entry(
    record: results.Asked,
    not_sure: "tuple[str, ...]" = (),
    echoed: "tuple[tuple[str, tuple[str, ...], str], ...]" = (),
    kept: "tuple[tuple[str, str, str], ...]" = (),
) -> "dict[str, object]":
    """One record as the plain data the file shows: a question's, or a held column's.

    A question that keeps something hidden while it is open offers `not sure`
    after its own answers (`not_sure_offered`, lane FIXD1), and shows it
    answered where its column is named in ``not_sure`` (the person's own
    answer, read back from the file or typed at the keyboard). AND EVERY
    ANSWER STAYS WHERE IT WAS GIVEN (lane FIXD1; the owner's ruling of
    2026-12-14): a question put again in the file the run writes -- the
    same column, the same answers offered (``echoed``: `offered_key`, and
    the answer the file handed back gave it) -- shows that answer beside
    `your_answer`, so a file answered whole stays answered whole, round
    after round, whatever the answer's family (an answer that declares
    nothing, such as `keep` to a clock's question, is kept nowhere else).
    """
    if record.section == results.SECTION_HELD:
        return {
            "column": record.subject,
            "what_synthtwin_saw": record.saw,
            "what_this_run_did": HELD_DATES_SAID,
        }
    offered: list[dict[str, str]] = []
    for offer in record.offers:
        offered += [
            {
                "answer": offer.answer,
                "means": offer.means,
                "then_the_description_publishes": offer.publishes,
            }
        ]
    unsure = not_sure_offered(record.section, record.read_as_now, record.reason)
    if unsure:
        offered += [
            {
                "answer": ANSWER_NOT_SURE,
                "means": NOT_SURE_MEANS,
                "then_the_description_publishes": NOT_SURE_PUBLISHES,
            }
        ]
    answer = ANSWER_NOT_SURE if unsure and record.subject in not_sure else ""
    words = [offer.answer for offer in record.offers] + ([ANSWER_NOT_SURE] if unsure else [])
    key = offered_key(record.subject, words, record.saw)
    for column, offers, given in echoed:
        if (column, offers) == key and given in words and not answer:
            answer = given
    # ...AND THE ANSWER THE RUN KEEPS FOR THE SAME QUESTION UNDER `answered_before`, where the question is put again
    # under the reading it gave (a `keep` typed at the keyboard; `kept`: column, answer and its family): shown beside
    # it, of the same family only, so no kept answer of another question answers a new one.
    marked = tuple(words) + ((_SAFE_HARBOR_DATES_MARK,) if SAFE_HARBOR_DATES_SEEN in record.saw else ())
    for column, given, family in kept:
        if column == record.subject and given in words and not answer and _family_of(given, marked) == family:
            answer = given
    return {
        "column": record.subject,
        "what_synthtwin_saw": record.saw,
        "read_as_now": record.read_as_now,
        "answers_you_can_give": offered,
        "your_answer": answer,
    }


def questions_document(
    table_name: str,
    asked: "list[Question]",
    listed: "list[Question]",
    about_file: "list[Question] | None" = None,
    about_table: "list[str] | None" = None,
    answered: "list[dict[str, object]] | None" = None,
    answered_columns: "list[str] | None" = None,
    held_dates: "list[tuple[str, str]] | None" = None,
    chain_pairs: "list[list[str]] | None" = None,
    chain_requests: "tuple[tuple[tuple[str, str], ...], tuple[tuple[str, str], ...]]" = ((), ()),
    chain_subject: "dict[str, object] | None" = None,
    chain_said: "tuple[tuple[str, ...], tuple[str, ...]]" = ((), ()),
) -> "dict[str, object]":
    """The questions file's whole content, as plain data, from the questions themselves.

    `question_records` of the questions, rendered by
    `questions_document_of`: the one route, so the file a run writes
    from its result's records and the file written from the questions
    are one text (lane S5b, plan P4-D441).
    """
    return questions_document_of(
        table_name,
        question_records(asked, listed, about_file, held_dates),
        about_table,
        answered,
        answered_columns,
        chain_pairs,
        chain_requests,
        chain_subject,
        chain_said,
    )


def questions_document_of(
    table_name: str,
    records: "tuple[results.Asked, ...]",
    about_table: "list[str] | None" = None,
    answered: "list[dict[str, object]] | None" = None,
    answered_columns: "list[str] | None" = None,
    chain_pairs: "list[list[str]] | None" = None,
    chain_requests: "tuple[tuple[tuple[str, str], ...], tuple[tuple[str, str], ...]]" = ((), ()),
    chain_subject: "dict[str, object] | None" = None,
    chain_said: "tuple[tuple[str, ...], tuple[str, ...]]" = ((), ()),
    measurements_asked: "dict[str, object] | None" = None,
    not_sure: "tuple[str, ...]" = (),
    echoed: "tuple[tuple[str, tuple[str, ...], str], ...]" = (),
) -> "dict[str, object]":
    """The questions file's whole content, as plain data, rendered from its records.

    ...AND `not sure`, WHERE A QUESTION OFFERS IT (lane FIXD1,
    `not_sure_offered`), WRITTEN BACK beside the column of each question the
    person answered so (``not_sure``: read back from the file handed in, or
    typed at the keyboard), so the file stays answered from round to round.

    ...AND, WHERE A LONG TABLE'S KEY BLOCK IS PUT ITS OWN QUESTION OR ONE
    WAS ANSWERED (lane IN-4c, plan P4-D514), the `MEASUREMENTS_ASKED`
    section (`measurement_section`); absent otherwise, so every other file
    is written as before, byte for byte.

    TWO SECTIONS, AND THE ORDER IS THE POINT (amendment A-P4-58; owner
    ruling 2026-09-10). `asked` holds the columns synthtwin could read
    more than one way and did not guess about -- a real question, one
    per column, each with what was seen and what each answer would
    publish. `checklist` holds every column read as a number that
    raised no question at all, under ONE question, because nothing in
    their values can single them out: a register of concept
    identifiers, a set of month codes and a column of ages are written
    identically, and the rule that tried to tell them apart was deleted
    for guessing.

    The asked section comes first because it is the shorter one and the
    one with a real question in it. The checklist is longer and is read
    the way a person reads a list of their own columns.

    Guarantees:

    - Inputs: the table's name and the file's entries as records
      (`question_records`, which a run's result carries: lane S5b, plan
      P4-D441), each placed in its section in its records' order; the
      sentences about the table as a whole (the population notice, from
      the description); the answers the run acted on, written back for
      the file handed back (plans P4-D401 and P4-D408); and the chain's
      entry behind its switch. A record of the `held` section names a
      column declared as counted dates whose cells did not read as such
      dates (plan P4-D406, contract NF127): held on every table, each is
      written in a section of its own, `held`, which no answer in the
      file changes. Absent where there is none, so every other file is
      written as before, byte for byte.
    - Determinism: a fixed function of the arguments, in the table's
      own column order.
    - Errors raised: none.
    - Boundary: **no value of the table appears anywhere in the
      result.** Every question carries a shape, which is a count, a
      width or a separator, and never a cell.
    """
    file_entries: list[dict[str, object]] = []
    asked_entries: list[dict[str, object]] = []
    listed_entries: list[dict[str, object]] = []
    held_entries: "list[dict[str, object]]" = []
    # ...each answer kept under `answered_before`, with its family, for a question put again under it (lane FIXD1).
    kept_in_place: "list[tuple[str, str, str]]" = []
    for entry in answered if answered else []:
        if "column" not in entry or "your_answer" not in entry:
            continue
        given = f"{entry['your_answer']}"
        kept_offers: "list[str]" = []
        choices = entry["answers_you_can_give"] if "answers_you_can_give" in entry else []
        for choice in choices if isinstance(choices, list) else []:
            if isinstance(choice, dict) and "answer" in choice:
                kept_offers += [f"{choice['answer']}"]
        saw = entry["what_synthtwin_saw"] if "what_synthtwin_saw" in entry else ""
        marks = (_SAFE_HARBOR_DATES_MARK,) if isinstance(saw, str) and SAFE_HARBOR_DATES_SEEN in saw else ()
        kept_in_place += [(f"{entry['column']}", given, _family_of(given, tuple(kept_offers) + marks))]
    for record in records:
        if record.section == results.SECTION_ABOUT_FILE:
            file_entries += [_record_entry(record)]
        elif record.section == results.SECTION_ASKED:
            asked_entries += [_record_entry(record, not_sure, echoed, tuple(kept_in_place))]
        elif record.section == results.SECTION_CHECKLIST:
            listed_entries += [_record_entry(record, not_sure, echoed, tuple(kept_in_place))]
        elif record.section == results.SECTION_HELD:
            held_entries += [_record_entry(record)]
    said: list[str] = []
    for sentence in about_table if about_table else []:
        said += [f"{sentence}"]
    written: "dict[str, object]" = {
        "what_this_is": (
            "synthtwin could not settle these columns from their values "
            "alone, so it is asking you rather than guessing."
        ),
        # WHAT THIS RUN SAID ABOUT THE TABLE AS A WHOLE, not about any
        # column (plan P4-D341). Empty on almost every table: it holds
        # the population notice, which the description carries as a
        # note of its own and every page of the run repeats. It is
        # HERE as well because this file travels on its own -- a person
        # hands it to a colleague or opens it on another machine -- and
        # a page that names the columns of a small table without saying
        # it is a small table says less than the other four do.
        "about_your_table": said,
        "what_this_file_carries": FILE_CARRIES,
        "how_to_answer": HOW_TO_ANSWER,
        "table": table_name,
        # QUESTIONS ABOUT THE FILE ITSELF, not about one column (plan
        # P4-D81). Empty for almost every table: it is filled only
        # where synthtwin saw a shape it must not act on unasked.
        "about_your_file": file_entries,
        "asked": asked_entries,
        "checklist": {
            "question": CHECKLIST_QUESTION,
            "why": (
                "Nothing in these columns' values can tell a coding "
                "system from a measurement -- a code register and a "
                "column of counts are written identically -- so they "
                "raised no question of their own. Only you know which "
                "is which."
            ),
            "columns": listed_entries,
        },
    }
    # ...AND EVERY ENTRY A FILE ANSWERED WITH A DECLARATION, written back
    # answered in a section of its own (plan P4-D401, `answered_again`),
    # so the file handed back keeps the answer while `asked` holds only
    # what this run asks. Absent where there is none, so a file no
    # answer was carried into is written as before, byte for byte.
    if answered:
        written[ANSWERED_BEFORE_SAYS] = ANSWERED_BEFORE_MEANS
        # ...WITH THE COLUMN NAMES THE ANSWERS USE (plan P4-D408), the
        # names the run writing the file read the table with, in the
        # table's order: a later run reading other names refuses to act
        # on an answer made by name (`columns_answered_under`).
        if answered_columns is not None:
            written[ANSWERED_BEFORE_COLUMNS] = list(answered_columns)
        written[ANSWERED_BEFORE] = answered
    # ...AND EVERY COLUMN DECLARED AS COUNTED DATES THAT DID NOT READ SO,
    # HELD (the orchestrator's LANE HX2 ADDENDUM 2: "name it in the
    # questions"). The column's name and the system the person gave are
    # theirs already; no cell of the column is.
    if held_entries:
        written["held"] = held_entries
    # ...AND, BEHIND THE CHAIN'S SWITCH (lane CHa, plan P4-D418; contract
    # 4.6b, on for every shipped run since plan P4-D464), ONE ENTRY ON THE
    # CHAIN: the pairs it carries exactly, and room to name a pair to add or
    # drop. Nothing waits for it. Absent on a run of the internal unswitched
    # setting (`chain_pairs` None), whose file is written as before.
    if chain_pairs is not None:
        # The requests the handed-back file made are written back as they
        # were read, never emptied (repair 2, Codex's item 6).
        chain_entry: "dict[str, object]" = {
            "add": [list(pair) for pair in chain_requests[0]],
            "drop": [list(pair) for pair in chain_requests[1]],
            "pairs_carried_exactly": [list(pair) for pair in chain_pairs],
            "question": BETWEEN_COLUMNS_QUESTION,
        }
        # ...AND THE SUBJECT QUESTION, where no person column is declared
        # or answered (lane GRa, plan P4-D449), its kept answer written back.
        if chain_subject is not None:
            chain_entry[ROWS_PER_PERSON] = chain_subject
        # ...and the person question's two readings an answer gave, kept.
        if chain_said[0] or chain_said[1]:
            chain_entry[COLUMNS_SAID] = {"person": list(chain_said[0]), ANSWER_RECORD: list(chain_said[1])}
        written[BETWEEN_COLUMNS] = chain_entry
    if measurements_asked is not None:
        written[MEASUREMENTS_ASKED] = measurements_asked
    return written


# WHAT THE `held` SECTION SAYS OF EACH OF ITS COLUMNS (plan P4-D406,
# contract NF127), the same for every one of them.
HELD_DATES_SAID = (
    "Held: a count that names a date is that date all the same, so none of "
    "its values is published, the description treats the column as record "
    "numbers, and the twin writes made-up values there. No answer in this "
    "file gives them back. Write every date in the column the same way -- "
    "all as counts in one spelling, or all as text -- and describe the "
    "table again with the same declaration."
)


@dataclasses.dataclass(frozen=True)
class Answers:
    """What a person wrote in a questions file, as three lists of names.

    THE SAME THREE LISTS THE INTERVIEW PRODUCES (amendment A-P4-58).
    Answering on the screen and answering in the file are the same act,
    so they end in the same shape and the command cannot tell them
    apart afterwards -- which is what stops the two paths drifting into
    two behaviours.
    """

    codes: "tuple[str, ...]"
    identifiers: "tuple[str, ...]"
    measurements: "tuple[str, ...]"
    # ...and the fourth list (landing 2b.2): the columns answered as
    # writing a point between thousands, which is `--decimal-comma`.
    decimal_commas: "tuple[str, ...]" = ()
    # ...and the fifth answer, which is not a list of columns at all
    # (plan P4-D81): how many rows under the column names the person
    # said describe those columns. Nought where they did not answer,
    # which leaves those rows in the table.
    metadata_rows: int = 0
    # ...and the sixth (plan P4-D110): the delimiter the person said
    # their file is written with, as the character, or empty.
    delimiter: str = ""
    # WHETHER THE FIFTH WAS ANSWERED AT ALL (plan P4-D172). `data` is an
    # answer of nought rows, and nought is also what an unanswered file
    # carries -- so the command line could not tell "leave these rows in
    # my table" from silence, dropped the answer, and let a typed
    # `--metadata-rows 2` take a person's record out of the table and
    # publish it. This says which it was.
    metadata_rows_answered: bool = False
    # ...and the seventh (the owner's ruling of 2026-09-17, item 8;
    # plan P4-D232): which row the person says their column names are
    # in, as the word they answered, or empty where they did not
    # answer. `names` is `--first-row names`; `first-record` is the
    # reading that already stands and changes nothing, and it is
    # carried all the same, because an answer that is dropped is an
    # answer a person was told had been heard.
    first_row: str = ""
    # ...and the columns answered `twelve-hour` (landing T1), which is
    # `--twelve-hour`.
    twelve_hours: "tuple[str, ...]" = ()
    # ...and the eighth (plan P4-D381): whether the person said the day
    # comes first in their file's dates, which is `--day-first`. False
    # where they said the month does, which is the reading that stands,
    # and where they said nothing.
    day_first: bool = False
    # WHETHER THEY SAID THE MONTH DOES. It declares nothing -- month
    # first is the reading that stands, and no option records it -- but
    # it is an answer, and the questions file the same run writes again
    # may not put the question back to a person who has just answered
    # it.
    month_first: bool = False
    # ...and the columns whose dates the person said are written as counts
    # (landing R4, question Q3): `(column, member)` for each, which is
    # `--date-count COLUMN MEMBER`.
    date_counts: "tuple[tuple[str, str], ...]" = ()
    # ...and the ninth (plan P4-D381): the columns whose few repeated
    # codes the person said stand for a missing date or time, and those
    # whose codes they said are values of their own. NAMES, not codes:
    # the questions file carries no value of the table, so the run that
    # reads the answer finds each column's codes again in the table it
    # opens and declares those (`date_codes_of`).
    missing_date_columns: "tuple[str, ...]" = ()
    real_value_columns: "tuple[str, ...]" = ()
    # ...and what each of those questions said it saw, as the file holds
    # it, column by column: the words that tell the run reading the
    # answer which codes it was about (`date_codes_answered`). Empty
    # words where an edited file carries none.
    date_code_shapes: "tuple[tuple[str, str], ...]" = ()
    # ...and the tenth (landing R2a, question Q5): the columns whose
    # two-figure years the person placed in a century of their own, each
    # with its first year, which is `--century COLUMN=YEAR`; and those
    # answered with the window that stands, which declare nothing and are
    # carried so the file the same run writes does not ask them again.
    century_windows: "tuple[tuple[str, int], ...]" = ()
    centuries_kept: "tuple[str, ...]" = ()
    # -- 3b.R2c (P4-D383): ...and the eleventh (question Q6): the columns
    # the person said hold dates, which is `--date-column`.
    date_columns: "tuple[str, ...]" = ()
    # ...and those answered `keep`, which declare nothing and are carried
    # so the run reading the answer does not put Q6 again (the R2c
    # verifier's carried item, fixed after the fifth push's critic).
    date_columns_kept: "tuple[str, ...]" = ()
    # ...and the columns answered `keep` to a question that offered
    # `identifier` (plan P4-D401): nothing is declared, and the column
    # publishes what its reading publishes, which it does not while
    # that question is open.
    identities_kept: "tuple[str, ...]" = ()
    # ...and of those, the ones a person WROTE `keep` for, here or in an
    # earlier round (plan P4-D408): the file the run writes keeps these.
    # A blank entry keeping its reading is not among them -- the file the
    # run writes asks that question again, under that reading, so the
    # blank answers it again -- and a checklist of forty columns left
    # blank is not forty answers to keep.
    identities_kept_answered: "tuple[str, ...]" = ()
    # ...and the columns whose entry offering `identifier` was left blank
    # under the reading `identifier` (plan P4-D445): held as record numbers
    # until answered where no person column counts the table -- a
    # checklist entry among them, which no open question holds, written
    # so where its column was held whole in people (`held_back`).
    identities_held: "tuple[str, ...]" = ()
    # ...and the columns answered `keep` to question Q-UNIT (plan P4-D438;
    # the orchestrator's LANE UN-1a RULINGS 1 (2)): nothing is declared,
    # and Q-UNIT is not put to them again, as Q6's `keep` is kept.
    units_kept: "tuple[str, ...]" = ()
    # ...and the columns answered `keep` to question Q-COMMA (plan P4-D443):
    # nothing is declared, and Q-COMMA is not put to them again.
    commas_kept: "tuple[str, ...]" = ()
    # THE ANSWERS AN EARLIER RUN CARRIED THAT STILL STAND (plan P4-D408):
    # each `(column, answer, family)` read from the file's
    # `answered_before` section that no later answer -- one in this file
    # or one typed on this command line -- changed. The run checks that
    # every one reaches the file it writes (`answers_not_kept`) and
    # refuses where one would be dropped. The column is a file
    # question's subject where the answer is about the whole file.
    carried: "tuple[tuple[str, str, str], ...]" = ()
    # ...AND THE COLUMNS OF `decimal_commas` WHOSE ANSWER SAYS ONLY HOW
    # THEIR NUMBERS ARE WRITTEN (plan P4-D408, third round): the kept
    # entry of that family, whose question offers nothing about what the
    # column holds. A typed `--measurement`, `--code` or `--identifier`
    # for such a column is not replaced by it, as it is by an answer to
    # the question of a point between thousands, which decides both.
    decimal_commas_alone: "tuple[str, ...]" = ()
    # ...AND THE COLUMNS ANSWERED `no` TO THE SAFE HARBOR QUESTION (plan
    # P4-D427): read without the top-code, or no longer held for their
    # five figures; and those answered `yes`, held as P4-D401 holds a
    # column whose question is open.
    safe_harbor_no: "tuple[str, ...]" = ()
    safe_harbor_yes: "tuple[str, ...]" = ()
    # ...and `(column, unit)` for an age column answered with its unit
    # (plan P4-D454), each also among those answered `yes`.
    ages_counted_in: "tuple[tuple[str, str], ...]" = ()
    # ...and, of those answered `yes`, the columns whose question was the one on ages, and those whose `yes`, kept by an
    # earlier version, does not say which question it answered (`_yes_answers`; plan P4-D772).
    ages_said: "tuple[str, ...]" = ()
    ages_unsaid: "tuple[str, ...]" = ()
    # ...and those answered `no` and `yes` to the Safe Harbor question
    # about values that read as dates (plan P4-D446): `no` there frees
    # those values alone, and `no` above frees the top-code or the ZIP
    # hold alone (the orchestrator's LANE CZ-H RULINGS 6 (1), item 3).
    safe_harbor_dates_no: "tuple[str, ...]" = ()
    safe_harbor_dates_yes: "tuple[str, ...]" = ()
    # ...AND, BEHIND THE CHAIN'S SWITCH ALONE (lane GRa, plan P4-D449), the
    # person question's two `identifier` readings: the columns answered as
    # identifying the person, and as identifying a record of the person.
    # Each also stands in `identifiers`; a file no switched run wrote
    # offers neither reading, so both stay empty on every shipped path.
    persons_said: "tuple[str, ...]" = ()
    records_said: "tuple[str, ...]" = ()
    # ...AND THE COLUMNS WHOSE OWN QUESTION OF A KEY BESIDE A PERSON WAS
    # ANSWERED `keep` (lane ID-ROOM4, plan P4-D489; the orchestrator's LANE
    # ID-ROOM4 RULINGS 4, item 1), here or in an earlier round
    # (`on_one_persons_rows`): only such a `keep` releases that column,
    # never one given to the person question, to Q2 or to Q6. Each also
    # stands in `identities_kept`.
    people_keys_kept: "tuple[str, ...]" = ()
    # -- lane TR (P4-D473): the columns answered `clock-figures` (rule 5c).
    clock_figures: "tuple[str, ...]" = ()
    # -- lane NOTES (P4-D481): the columns of sentences answered `text`,
    # which declare nothing (free text is what the column is unanswered)
    # and are carried so their question is not put again.
    sentences_text: "tuple[str, ...]" = ()
    # -- lane KV (P4-D487): the value columns answered `keyed` and `keep` to
    # question Q-KEYED; `keep` describes the column as one column.
    values_keyed: "tuple[str, ...]" = ()
    values_kept_whole: "tuple[str, ...]" = ()
    # -- lane FIXD1 (the owner's ruling of 2026-12-14): the columns whose
    # question the person answered `not sure` (`not_sure_offered`), each
    # read exactly as its blank was read until that ruling -- the question
    # stays open, its cautious reading kept -- and answered all the same.
    left_open: "tuple[str, ...]" = ()


def _entry_answer(
    entry: object, place: str, carried: bool = False
) -> "tuple[str, str, tuple[str, ...]] | None":
    """One entry read back: its column, the answer given, what was offered.

    None where the entry carries no answer at all, which is what a
    blank `your_answer` means and is the commonest case by far: a
    person answers two columns of forty and leaves the rest alone.

    Raises ValueError, with a message written for a person, where the
    entry is not shaped like one this module wrote.

    `carried` (plan P4-D408): the entry is one of `answered_before`, an
    answer an earlier run kept, and a blank `your_answer` there keeps the
    answer named in `read_as_now` -- the answer stands until another
    answer replaces it, and clearing the line is not that.
    """
    if not isinstance(entry, dict):
        raise ValueError(errors.answers_entry_is_not_a_question(place))
    # READ BY INDEX AND NEVER BY `.get`, which is the offline policy
    # and not a style (plan D6.2): a method call on a value this
    # module did not build is a call the audit cannot trace, and this
    # value came out of a file somebody edited. Membership is asked
    # with `in`, which is an operator, and the key is then indexed.
    if "column" not in entry:
        raise ValueError(errors.answers_entry_names_no_column(place))
    name = entry["column"]
    if not isinstance(name, str) or not name:
        raise ValueError(errors.answers_entry_names_no_column(place))
    given: object = ""
    if "your_answer" in entry:
        given = entry["your_answer"]
    if not isinstance(given, str):
        raise ValueError(errors.answers_entry_is_not_a_question(place))
    written = parsing.trimmed(given)
    if not written and carried and "read_as_now" in entry:
        standing = entry["read_as_now"]
        if isinstance(standing, str):
            written = parsing.trimmed(standing)
    if not written:
        return None
    # A MALFORMED CHOICE LIST MAY NOT TURN THE CHECK OFF (review item
    # L17b-R1-5). This gathered what it could and handed back whatever
    # it found, and the caller checked membership only when the tuple
    # was non-empty -- so an entry whose `answers_you_can_give` was a
    # mapping, or an empty list, or a list of the wrong shape, accepted
    # ANY word as an answer. A question that offers nothing cannot be
    # answered, and the person is told that rather than obeyed.
    offered: list[str] = []
    if "answers_you_can_give" not in entry:
        raise ValueError(errors.answers_entry_offers_nothing(place, name))
    choices = entry["answers_you_can_give"]
    if not isinstance(choices, list):
        raise ValueError(errors.answers_entry_offers_nothing(place, name))
    for choice in choices:
        if not isinstance(choice, dict) or "answer" not in choice:
            raise ValueError(
                errors.answers_entry_offers_nothing(place, name)
            )
        one = choice["answer"]
        if not isinstance(one, str) or not one:
            raise ValueError(
                errors.answers_entry_offers_nothing(place, name)
            )
        offered += [one]
    if not offered:
        raise ValueError(errors.answers_entry_offers_nothing(place, name))
    return name, written, _marked(entry, tuple(offered))


# THE QUESTION ABOUT VALUES THAT READ AS DATES offers what the Safe Harbor
# question offers, `no` and `yes`, and its entry says what it saw: the
# offers are read with this word beside them, which no file writes and no
# answer may be, so its answer is kept apart from the age or ZIP
# question's (the orchestrator's LANE CZ-H RULINGS 6 (1), item 3).
_SAFE_HARBOR_DATES_MARK = "(the values that read as dates)"


def _marked(entry: object, offered: "tuple[str, ...]") -> "tuple[str, ...]":
    """An entry's offers, with `_SAFE_HARBOR_DATES_MARK` beside them where it is the question about values that read as dates.

    `not sure` among them (lane FIXD1, `not_sure_offered`) tells no question
    from another: the question about values that read as dates offers it
    beside `no` and `yes` in every file written since, and its `no` must
    stay that question's (measured on the lane's first build: a money
    column's `no` there was read as its age question's, and its values that
    read as dates were left blank).
    """
    told = [word for word in offered if word != ANSWER_NOT_SURE]
    if not isinstance(entry, dict) or sorted(told) != [ANSWER_SAFE_HARBOR_NO, ANSWER_SAFE_HARBOR_YES]:
        return offered
    saw = entry["what_synthtwin_saw"] if "what_synthtwin_saw" in entry else ""
    if not isinstance(saw, str) or SAFE_HARBOR_DATES_SEEN not in saw:
        return offered
    return offered + (_SAFE_HARBOR_DATES_MARK,)


# Which question a `yes` answers (`_yes_answers`): the one on ages, another, or one its file does not say.
_YES_TO_AGES = "ages"
_YES_TO_ANOTHER = "another"
_YES_TO_ONE_UNSAID = "unsaid"


def _yes_answers(entry: object, from_before: bool) -> str:
    """Which Safe Harbor question an entry answered `yes` is (plan P4-D772): by what its own `yes` means, or, of an answer kept from an earlier round, by the words it carries. Raises nothing."""
    if not isinstance(entry, dict):
        return _YES_TO_ONE_UNSAID
    saw = entry["what_synthtwin_saw"] if "what_synthtwin_saw" in entry else ""
    if from_before:
        if saw == SAFE_HARBOR_AGES_KEPT_SAW:
            return _YES_TO_AGES
        return _YES_TO_ANOTHER if saw == SAFE_HARBOR_YES_KEPT_SAW else _YES_TO_ONE_UNSAID
    choices = entry["answers_you_can_give"] if "answers_you_can_give" in entry else []
    for choice in choices if isinstance(choices, list) else []:
        if (
            isinstance(choice, dict) and "answer" in choice and "means" in choice
            and choice["answer"] == ANSWER_SAFE_HARBOR_YES and choice["means"] == _SAFE_HARBOR_AGES_YES_MEANS
        ):
            return _YES_TO_AGES
    return _YES_TO_ANOTHER


def _shown_offers(offered: "tuple[str, ...]") -> "tuple[str, ...]":
    """The offers as the file writes them: the mark of the question about dates taken out."""
    return tuple(word for word in offered if word != _SAFE_HARBOR_DATES_MARK)


def _left_under_a_reading(entry: object) -> str:
    """The column a blank entry leaves under a reading other than `identifier`.

    Plan P4-D401. The empty text where the entry is anything else: an
    answer given, no reading named, `identifier` named, or a question
    that does not offer `identifier`. Read by index and never by `.get`,
    as `_entry_answer` reads (plan D6.2). Raises nothing. No I/O.
    """
    if not isinstance(entry, dict):
        return ""
    if "column" not in entry or "read_as_now" not in entry:
        return ""
    name = entry["column"]
    standing = entry["read_as_now"]
    if not isinstance(name, str) or not isinstance(standing, str):
        return ""
    if not parsing.trimmed(standing) or standing == ANSWER_IDENTIFIER:
        return ""
    if "answers_you_can_give" not in entry:
        return ""
    choices = entry["answers_you_can_give"]
    if not isinstance(choices, list):
        return ""
    for choice in choices:
        if (
            isinstance(choice, dict)
            and "answer" in choice
            and choice["answer"] == ANSWER_IDENTIFIER
        ):
            return name
    return ""


def _left_held(entry: object) -> str:
    """The column a blank entry leaves under the reading `identifier`, on a question offering it (plan P4-D445).

    The empty text where the entry is anything else. Read by index and
    never by `.get`, as `_left_under_a_reading` reads. Raises nothing. No
    I/O.
    """
    if not isinstance(entry, dict):
        return ""
    if "column" not in entry or "read_as_now" not in entry or "answers_you_can_give" not in entry:
        return ""
    name = entry["column"]
    standing = entry["read_as_now"]
    choices = entry["answers_you_can_give"]
    if not isinstance(name, str) or not name or standing != ANSWER_IDENTIFIER or not isinstance(choices, list):
        return ""
    for choice in choices:
        if isinstance(choice, dict) and "answer" in choice and choice["answer"] == ANSWER_IDENTIFIER:
            return name
    return ""


def _entries_of(
    document: object, shown: str
) -> "list[tuple[object, str, bool]]":
    """Every entry of a questions file, each with the place to name it by.

    Both sections, in the order the file writes them, because a person
    may answer in either: the checklist is where a code register that
    raised no question of its own is corrected, and it is the longer
    of the two.
    """
    if not isinstance(document, dict):
        raise ValueError(errors.answers_file_is_not_one(shown))
    if "asked" not in document or "checklist" not in document:
        raise ValueError(errors.answers_file_is_not_one(shown))
    asked = document["asked"]
    checklist = document["checklist"]
    if not isinstance(asked, list) or not isinstance(checklist, dict):
        raise ValueError(errors.answers_file_is_not_one(shown))
    if "columns" not in checklist:
        raise ValueError(errors.answers_file_is_not_one(shown))
    listed = checklist["columns"]
    if not isinstance(listed, list):
        raise ValueError(errors.answers_file_is_not_one(shown))
    found: list[tuple[object, str, bool]] = []
    # THE FILE'S OWN SECTION FIRST, and tolerated absent: a questions
    # file written before plan P4-D81 carries no such section, and
    # refusing a person's older file for a question it could not have
    # been asked would be this tool telling them their answers were
    # wrong when they were only early.
    if "about_your_file" in document:
        about = document["about_your_file"]
        if not isinstance(about, list):
            raise ValueError(errors.answers_file_is_not_one(shown))
        place = 0
        for entry in about:
            place += 1
            found += [(entry, f"about_your_file[{place}]", False)]
    place = 0
    for entry in asked:
        place += 1
        found += [(entry, f"asked[{place}]", False)]
    place = 0
    for entry in listed:
        place += 1
        found += [(entry, f"checklist[{place}]", False)]
    # ...AND THE ANSWERS EARLIER RUNS GAVE, carried (plans P4-D401 and
    # P4-D408), tolerated absent: a file carries them only where it was
    # written by a run that was given answers.
    if ANSWERED_BEFORE in document:
        before = document[ANSWERED_BEFORE]
        if not isinstance(before, list):
            raise ValueError(errors.answers_file_is_not_one(shown))
        place = 0
        for entry in before:
            place += 1
            found += [(entry, f"{ANSWERED_BEFORE}[{place}]", True)]
    return found


def answers_in(document: object, shown: str) -> Answers:
    """Read a questions file back as the declarations it stands for.

    Guarantees:

    - Inputs: the parsed content of a questions file, and the path to
      name in a refusal.
    - Determinism: a fixed function of the two. The names come back in
      the file's own order, which is the table's.
    - Errors raised: ValueError, carrying one plain-language message,
      where the file is not a questions file, where an entry is not
      shaped like a question, or where an answer is not one of the
      answers that entry offered.
    - Boundary: opens nothing, prints nothing, and reads no table. It
      turns text into three lists of column names and does not check
      that any of them is a column: naming a column that is not in the
      table is refused later, by the same check that covers `--code`
      typed on the command line, so a person meets one message for
      that mistake and not two.

    AN ANSWER THAT IS NOT OFFERED IS REFUSED, never ignored. A person
    who writes `codes` where the file offers `code`, or who answers a
    column in a language of their own, has said something; taking the
    file, dropping that word and describing their table the old way
    would tell them their answer had been heard when it had not.

    `keep` and `measurement` on a column already read as a measurement
    add no declaration, because there is nothing to change. Every other
    answer becomes the declaration that makes it true.

    EVERY ANSWER OF AN EARLIER ROUND STANDS UNTIL A LATER ONE REPLACES IT
    (plan P4-D408). The `answered_before` section holds what earlier runs
    were told; each of its answers is read like any other, unless this
    file answers the same column again in a way that replaces it: the
    later answer wins where its question decides the kept answer's
    family, or where the column cannot hold the two at once
    (`_answered_again`, narrowed in plan P4-D408's third round from any
    two questions offering a common answer). A declaration typed on this
    command line is later too, and `typed_over_kept` takes the answers it
    replaces out of the file before this reads it.
    """
    codes: list[str] = []
    identifiers: list[str] = []
    measurements: list[str] = []
    decimal_commas: list[str] = []
    metadata_rows = 0
    metadata_rows_answered = False
    delimiter = ""
    first_row = ""
    twelve_hours: list[str] = []
    clock_figures: list[str] = []
    sentences_text: list[str] = []
    day_first = False
    month_first = False
    # -- 3b.R4 (P4-D384): the columns answered with a counting system.
    counted: "list[tuple[str, str]]" = []
    missing_dates: "list[str]" = []
    real_values: "list[str]" = []
    code_shapes: "list[tuple[str, str]]" = []
    centuries: "list[tuple[str, int]]" = []
    centuries_kept: "list[str]" = []
    date_columns: "list[str]" = []
    date_columns_kept: "list[str]" = []
    identities_kept: "list[str]" = []
    identities_kept_answered: "list[str]" = []
    identities_held: "list[str]" = []
    units_kept: "list[str]" = []
    commas_kept: "list[str]" = []
    carried: "list[tuple[str, str, str]]" = []
    decimal_commas_alone: "list[str]" = []
    safe_harbor_no: "list[str]" = []
    safe_harbor_yes: "list[str]" = []
    ages_counted_in: "list[tuple[str, str]]" = []
    safe_harbor_dates_no: "list[str]" = []
    safe_harbor_dates_yes: "list[str]" = []
    ages_said: "list[str]" = []
    ages_unsaid: "list[str]" = []
    # Behind the chain's switch, the person question's two `identifier`
    # readings (lane GRa, plan P4-D449).
    persons_said: "list[str]" = []
    records_said: "list[str]" = []
    people_keys_kept: "list[str]" = []
    # -- lane KV (P4-D487): question Q-KEYED's answers.
    values_keyed: "list[str]" = []
    values_kept_whole: "list[str]" = []
    # -- lane FIXD1: the columns answered `not sure`.
    left_open: "list[str]" = []
    # EVERY ENTRY READ FIRST, so an earlier round's answer can be set
    # against every later one before any is acted on (plan P4-D408).
    entries: "list[tuple[object, str, bool, tuple[str, str, tuple[str, ...]] | None]]" = []
    later: "list[tuple[str, str, tuple[str, ...]]]" = []
    for entry, place, from_before in _entries_of(document, shown):
        read = _entry_answer(entry, place, from_before)
        entries += [(entry, place, from_before, read)]
        if read is not None and not from_before:
            later += [(read[0], read[1], _decided_by(read[1], read[2]))]
    for entry, place, from_before, read in entries:
        if read is not None and from_before:
            kept_as = read[1] if read[1] in read[2] else ""
            if _answered_again(
                read[0], kept_as, _kept_family(kept_as, read[2]), later
            ):
                continue
        # `NOT SURE` IS READ AS ITS BLANK WAS READ, AND IS AN ANSWER (lane
        # FIXD1; the owner's ruling of 2026-12-14): the question stays open,
        # its column under the cautious reading the file names, and the column
        # is named in `left_open` so the run takes the question as answered and
        # writes `not sure` back beside it. Only where the entry offers it
        # (`not_sure_offered`, rendered into the file): elsewhere the word is
        # refused below as an answer not offered.
        if read is not None and read[1] == ANSWER_NOT_SURE and ANSWER_NOT_SURE in read[2] and not from_before:
            if read[0] not in left_open:
                left_open += [read[0]]
            read = None
        if read is None:
            # A BLANK ANSWER KEEPS THE READING THE FILE NAMED (review item
            # L17b-R1-3), and where that reading is not `identifier` on a
            # question offering it, the column is not held back for want
            # of an answer (plan P4-D401): a file synthtwin wrote names
            # another reading there only after an answer or for a column
            # it did not hold -- a column held whole in people among the
            # held ones since plan P4-D445 (`held_back`). Measured on lane
            # HX's build: `keep` answered, the next file asked again under
            # `read_as_now: keep`, and handing that file back blank held
            # the column once more.
            kept_blank = _left_under_a_reading(entry)
            if kept_blank:
                identities_kept += [kept_blank]
            else:
                held_blank = _left_held(entry)
                if held_blank and held_blank not in identities_held:
                    identities_held += [held_blank]
            continue
        name, written, offered = read
        if from_before and written in offered:
            family = _family_of(written, offered)
            carried += [(name, written, family)]
        # UNCONDITIONALLY (review item L17b-R1-5). `_entry_answer`
        # refuses an entry that offers nothing, so `offered` is a
        # non-empty tuple by the time it arrives here and this check
        # can no longer be skipped by editing the choices away.
        if written not in offered or written == _SAFE_HARBOR_DATES_MARK:
            raise ValueError(
                errors.answers_answer_is_not_offered(
                    shown, name, written, list(_shown_offers(offered))
                )
            )
        if written == ANSWER_CODE:
            codes += [name]
        elif written == ANSWER_IDENTIFIER:
            identifiers += [name]
            if _says_the_patient(entry, offered):
                persons_said += [name]
        elif written == ANSWER_RECORD:
            identifiers += [name]
            records_said += [name]
        elif written == ANSWER_MEASUREMENT or written == ANSWER_JOINED:
            measurements += [name]
        elif written == ANSWER_DECIMAL_COMMA:
            decimal_commas += [name]
            # ...and where the question it answers does not decide what
            # the column holds -- the kept entry of how its numbers are
            # written -- a typed `--measurement` stands beside it (plan
            # P4-D408, third round).
            if _FAMILY_KIND not in _decided_by(written, offered):
                decimal_commas_alone += [name]
        elif written == ANSWER_METADATA_ROWS:
            # The one answer that names no column (plan P4-D81).
            metadata_rows = METADATA_ROWS_DECLARED
            metadata_rows_answered = True
        elif written == ANSWER_UNITS_ROW:
            # ...and the units row's (lane ZOO-Y, plan P4-D517).
            metadata_rows = METADATA_ROWS_UNITS
            metadata_rows_answered = True
        elif written == ANSWER_DATA:
            # The reading that already stands: the rows are records. It
            # is an ANSWER all the same, and it overrides a typed
            # declaration (plan P4-D172).
            metadata_rows = 0
            metadata_rows_answered = True
        elif written == ANSWER_TWELVE_HOUR:
            twelve_hours += [name]
        elif written == ANSWER_CLOCK_FIGURES:
            # -- lane TR (P4-D473): rule 5c's reading, by the answer alone.
            clock_figures += [name]
        elif written == ANSWER_TEXT:
            # -- lane NOTES (P4-D481): free text, carried, declaring nothing.
            sentences_text += [name]
        elif written in date_counts.MEMBERS:
            # Question Q3 (landing R4): `--date-count COLUMN MEMBER`.
            counted += [(name, written)]
        elif written == ANSWER_FIRST_ROW_NAMES:
            first_row = ANSWER_FIRST_ROW_NAMES
        elif written == ANSWER_FIRST_ROW_DATA:
            first_row = ANSWER_FIRST_ROW_DATA
        elif written == ANSWER_DAY_FIRST:
            # The one answer about the dates of the whole file (plan
            # P4-D381), which is `--day-first`.
            day_first = True
        elif written == ANSWER_MONTH_FIRST:
            # The reading that already stands; nothing to declare, and
            # the answer is carried so that it is not asked again.
            month_first = True
        elif written == ANSWER_NO_DATE or written == ANSWER_REAL_VALUE:
            if written == ANSWER_NO_DATE:
                missing_dates += [name]
            else:
                real_values += [name]
            # Read by index, for the offline policy above.
            saw = (
                entry["what_synthtwin_saw"]
                if isinstance(entry, dict) and "what_synthtwin_saw" in entry
                else ""
            )
            code_shapes += [(name, saw if isinstance(saw, str) else "")]
        elif written in ANSWER_DELIMITERS:
            # The one answer that decides how the file is SPLIT (plan
            # P4-D110), which is `--delimiter`.
            delimiter = ANSWER_DELIMITERS[written]
        elif written in CENTURY_ANSWERS:
            # Question Q5 (landing R2a): `--century COLUMN=YEAR`.
            centuries += [(name, CENTURY_ANSWERS[written])]
        elif written == ANSWER_CENTURY_POSIX:
            centuries_kept += [name]
        elif written == ANSWER_DATES:
            # Question Q6 (landing R2c): `--date-column NAME`.
            date_columns += [name]
        elif written == ANSWER_KEEP and ANSWER_DATES in offered:
            # ...and Q6 answered `keep`: nothing declared, and the column
            # carried so the question is not put again. Measured on
            # 45191fa: the run reading that answer asked Q6 once more.
            date_columns_kept += [name]
            # ...carrying lane HX5's `identifier` too (plan P4-D436): the
            # column is no longer held back for want of an answer.
            if ANSWER_IDENTIFIER in offered:
                identities_kept += [name]
                identities_kept_answered += [name]
        elif written == ANSWER_SAFE_HARBOR_YES and _SAFE_HARBOR_DATES_MARK in offered:
            # The question about values that read as dates (plan P4-D446),
            # answered apart from the column's age or ZIP question (the
            # orchestrator's LANE CZ-H RULINGS 6 (1), item 3).
            safe_harbor_dates_yes += [name]
        elif written == ANSWER_SAFE_HARBOR_NO and _SAFE_HARBOR_DATES_MARK in offered:
            safe_harbor_dates_no += [name]
        elif written == ANSWER_SAFE_HARBOR_YES:
            # The Safe Harbor question answered `yes` (plan P4-D427): the
            # column is held, P4-D401's held block -- or, a column of ages,
            # keeps its top-code (plan P4-D454).
            safe_harbor_yes += [name]
            to_what = _yes_answers(entry, from_before)
            if to_what == _YES_TO_AGES:
                ages_said += [name]
            elif to_what == _YES_TO_ONE_UNSAID:
                ages_unsaid += [name]
        elif written in AGE_UNIT_ANSWERS and ANSWER_SAFE_HARBOR_NO in offered:
            # ...answered with the unit of its ages (plan P4-D454): `yes`,
            # read in that unit.
            safe_harbor_yes += [name]
            ages_counted_in += [(name, written)]
        elif written == ANSWER_SAFE_HARBOR_NO:
            safe_harbor_no += [name]
        elif written == ANSWER_KEEP and ANSWER_IDENTIFIER in offered:
            # ...and a question offering `identifier` answered `keep`
            # (plan P4-D401): nothing declared, and the column's values
            # are no longer held back for want of an answer.
            identities_kept += [name]
            identities_kept_answered += [name]
            # ...and the people's own question of a key beside a person
            # (plan P4-D489) answered so, here or kept from a round before.
            if _on_one_persons_rows_entry(entry) and name not in people_keys_kept:
                people_keys_kept += [name]
        elif written == ANSWER_KEEP and _unit_offer(offered):
            # ...and question Q-UNIT answered `keep` (plan P4-D438): nothing
            # declared, and the column carried so Q-UNIT is not put again.
            units_kept += [name]
        elif written == ANSWER_KEEP and _comma_offer(offered):
            # ...and question Q-COMMA answered `keep` (plan P4-D443): the
            # comma is not read as the decimal point, and the column is
            # carried so Q-COMMA is not put again.
            commas_kept += [name]
        elif written == ANSWER_KEYED:
            # ...and question Q-KEYED answered `keyed` (lane KV, plan
            # P4-D487): the reading that stands, carried so it is not put
            # again.
            values_keyed += [name]
        elif written == ANSWER_KEEP and ANSWER_KEYED in offered:
            # ...or `keep`: the column described as one column.
            values_kept_whole += [name]
        elif written != ANSWER_KEEP:
            # Offered by the file but not a word this module acts on,
            # which a questions file synthtwin wrote cannot contain and
            # an edited one can.
            raise ValueError(
                errors.answers_answer_is_not_offered(
                    shown, name, written, list(offered)
                )
            )
    # ONE COLUMN'S CODES ANSWERED BOTH WAYS IS REFUSED (the Codex review
    # of lane R1, item 8). An edited file can hold two entries for one
    # column; both answers were kept, and the run read the column under
    # `missing` alone without a word about the other.
    kept_columns = {name: 1 for name in real_values}
    for name in missing_dates:
        if name in kept_columns:
            raise ValueError(errors.one_column_answered_both_ways(shown, name))
    return Answers(
        tuple(codes),
        tuple(identifiers),
        tuple(measurements),
        tuple(decimal_commas),
        metadata_rows,
        delimiter,
        metadata_rows_answered,
        first_row,
        tuple(twelve_hours),
        day_first=day_first,
        month_first=month_first,
        date_counts=tuple(counted),
        missing_date_columns=tuple(missing_dates),
        real_value_columns=tuple(real_values),
        date_code_shapes=tuple(code_shapes),
        century_windows=tuple(centuries),
        centuries_kept=tuple(centuries_kept),
        date_columns_kept=tuple(date_columns_kept),
        date_columns=tuple(date_columns),
        identities_kept=tuple(identities_kept),
        identities_kept_answered=tuple(identities_kept_answered),
        people_keys_kept=tuple(people_keys_kept),
        identities_held=tuple(identities_held),
        units_kept=tuple(units_kept),
        commas_kept=tuple(commas_kept),
        carried=tuple(carried),
        decimal_commas_alone=tuple(decimal_commas_alone),
        safe_harbor_no=tuple(safe_harbor_no),
        safe_harbor_yes=tuple(safe_harbor_yes),
        ages_counted_in=tuple(ages_counted_in),
        ages_said=tuple(ages_said),
        ages_unsaid=tuple(ages_unsaid),
        safe_harbor_dates_no=tuple(safe_harbor_dates_no),
        safe_harbor_dates_yes=tuple(safe_harbor_dates_yes),
        persons_said=tuple(persons_said),
        records_said=tuple(records_said),
        clock_figures=tuple(clock_figures),
        sentences_text=tuple(sentences_text),
        values_keyed=tuple(values_keyed),
        values_kept_whole=tuple(values_kept_whole),
        left_open=tuple(left_open),
    )


# -- every answer kept across rounds (plan P4-D408) ----------------------
#
# A person answers the questions file, runs again, and answers the file
# that run wrote. Until this landing that second file carried only the
# questions still open -- and from lane HX's P4-D401 on, the answers to
# questions offering `identifier` -- so every other answer of the first
# round was gone after the second: measured by lane E0a on 68dae22f, a
# table of vitals whose person column was answered in round one read
# that column as an affixed number after round two, and a table of
# diagnoses lost its encounter key and a SNOMED code answer. So the file
# a run writes carries EVERY answer that run acted on, from a questions
# file or from the command line, in one section of its own, written from
# the declarations themselves and not from the question each answered:
# the same answers given in one round or in several write the same bytes.

# The section, and the sentence that says what it is. Both are written
# only where the run was given an answer, so a file no answer reached is
# written as before, byte for byte.
ANSWERED_BEFORE = "answered_before"
ANSWERED_BEFORE_SAYS = "what_answered_before_is"
ANSWERED_BEFORE_COLUMNS = "column_names_these_answers_use"
ANSWERED_BEFORE_MEANS = (
    "Every answer this run was given -- in a questions file or on the "
    "command line -- kept so that the next run is given it too. Leave "
    "these as they are to keep them. To change one, write another of the "
    "answers it offers beside 'your_answer'; answering the same question "
    "again above, or on the command line, changes it as well. The column "
    "names they use are listed under 'column_names_these_answers_use': a "
    "run that reads your table under other names does not act on them."
)
# What each kept answer says it saw. A kept answer names no shape, since
# it may have been typed rather than asked; the shape a question about
# codes in a column of dates described is the one exception, because the
# run reading the answer finds those codes again by it.
ANSWERED_BEFORE_SAW = (
    "You gave this answer in an earlier run; it is kept here."
)
ANSWERED_BEFORE_PUBLISHES = (
    "what the description written under this answer publishes for this "
    "column, as the question that first asked it said"
)

# THE FAMILIES OF QUESTIONS AN ANSWER BELONGS TO, each with the answers
# a kept entry of it offers. A family is ONE THING a declaration says
# about a column -- what the column holds, how its numbers are written,
# which system counts its dates, its clock, its century, ... -- so two
# answers of different families stand side by side, unless the product
# refuses or ignores the pair (`_CANNOT_STAND_TOGETHER`). Plan P4-D408,
# third round.
_FAMILY_KIND = "kind"
# HOW THE NUMBERS ARE WRITTEN is a family of its own (plan P4-D408, third
# round; Codex's review of lane AQ, item 1). `--measurement dose
# --decimal-comma dose` is the pair plan P4-D26 made the comma
# declaration for; kept in one slot with what the column holds, it lost
# the comma: 200 cells `1.200` to `1.399` had a mean of 1299.5 typed and
# 1.2995 once the file was handed back unchanged.
_FAMILY_GRAMMAR = "grammar"
_FAMILY_CLOCK = "clock"
_FAMILY_COUNTED = "counted"
_FAMILY_DATE_CODES = "date-codes"
_FAMILY_CENTURY = "century"
_FAMILY_DATES = "dates"
_FAMILY_FIRST_ROW = "first-row"
_FAMILY_METADATA = "metadata"
_FAMILY_DELIMITER = "delimiter"
_FAMILY_DAY_ORDER = "day-order"
# The Safe Harbor question (plan P4-D427), a family of its own: whether a
# value of the column could name a person, beside what the column holds.
_FAMILY_SAFE_HARBOR = "safe-harbor"
# ...and its question about values that read as dates (plan P4-D446), whose
# answer stands beside the age or ZIP question's on one column.
_FAMILY_SAFE_HARBOR_DATES = "safe-harbor-dates"
# QUESTION Q-UNIT's `keep` (plan P4-D438): the labels kept, carried so the
# question is not put again. Its `measurement` and `code` are the kind's.
_FAMILY_UNIT = "unit"
# Q-CLOCK's answer (lane TR, plan P4-D473): a family of its own, so a kept
# answer of what a column holds lists no clock beside it, and its question
# decides both families.
_FAMILY_FIGURES = "clock-figures"
# The question of a column of sentences (lane NOTES, plan P4-D481): its
# answer `text`, a family of its own; its `identifier` is the kind's.
_FAMILY_SENTENCES = "sentences"
# -- lane KV (P4-D487): question Q-KEYED's answers, its `keep` its own.
_FAMILY_KEYED = "keyed"
_FAMILY_WORDS: "dict[str, tuple[str, ...]]" = {
    _FAMILY_KIND: (
        ANSWER_KEEP, ANSWER_CODE, ANSWER_IDENTIFIER, ANSWER_MEASUREMENT,
    ),
    # `keep` here takes the comma back: the point is the decimal point.
    _FAMILY_GRAMMAR: (ANSWER_KEEP, ANSWER_DECIMAL_COMMA),
    _FAMILY_CLOCK: (ANSWER_KEEP, ANSWER_TWELVE_HOUR, ANSWER_CODE),
    _FAMILY_COUNTED: (
        (ANSWER_MEASUREMENT,) + date_counts.MEMBERS
        + (ANSWER_CODE, ANSWER_IDENTIFIER)
    ),
    _FAMILY_DATE_CODES: (ANSWER_KEEP, ANSWER_NO_DATE, ANSWER_REAL_VALUE),
    _FAMILY_CENTURY: (
        ANSWER_CENTURY_POSIX, ANSWER_CENTURY_1930, ANSWER_CENTURY_1940,
        ANSWER_CENTURY_1900,
    ),
    _FAMILY_DATES: (ANSWER_KEEP, ANSWER_DATES),
    _FAMILY_FIRST_ROW: (ANSWER_FIRST_ROW_DATA, ANSWER_FIRST_ROW_NAMES),
    _FAMILY_METADATA: (ANSWER_DATA, ANSWER_METADATA_ROWS, ANSWER_UNITS_ROW),
    _FAMILY_DELIMITER: ("comma", "semicolon", "tab", "vertical-bar"),
    _FAMILY_DAY_ORDER: (ANSWER_MONTH_FIRST, ANSWER_DAY_FIRST),
    _FAMILY_SAFE_HARBOR: (ANSWER_SAFE_HARBOR_NO, ANSWER_SAFE_HARBOR_YES) + tuple(AGE_UNIT_ANSWERS),
    _FAMILY_SAFE_HARBOR_DATES: (ANSWER_SAFE_HARBOR_NO, ANSWER_SAFE_HARBOR_YES),
    _FAMILY_UNIT: (ANSWER_KEEP, ANSWER_MEASUREMENT, ANSWER_CODE),
    _FAMILY_FIGURES: (ANSWER_KEEP, ANSWER_CLOCK_FIGURES),
    _FAMILY_SENTENCES: (ANSWER_TEXT,),
    _FAMILY_KEYED: (ANSWER_KEYED, ANSWER_KEEP),
}
# The subject a question about the whole file is filed under, which is
# the `column` its entry names.
_FAMILY_SUBJECTS: "dict[str, str]" = {
    _FAMILY_FIRST_ROW: FIRST_ROW_SUBJECT,
    _FAMILY_METADATA: METADATA_SUBJECT,
    _FAMILY_DELIMITER: DELIMITER_SUBJECT,
    _FAMILY_DAY_ORDER: DAY_FIRST_SUBJECT,
}
# The families whose answers are about the whole file and not a column.
FILE_FAMILIES = (
    _FAMILY_FIRST_ROW, _FAMILY_METADATA, _FAMILY_DELIMITER, _FAMILY_DAY_ORDER,
)
# What each kept answer means, in a few words: the question that first
# asked it said it in full, and the description written under it shows it.
_KEPT_MEANS: "dict[str, str]" = {
    ANSWER_KEEP: "nothing declared: the column keeps the reading it has",
    ANSWER_CODE: "codes or labels",
    ANSWER_IDENTIFIER: "record numbers: no value of the column is published",
    ANSWER_MEASUREMENT: "measurements",
    ANSWER_DECIMAL_COMMA: "numbers written with a comma before the decimals",
    ANSWER_TWELVE_HOUR: "a 12-hour clock written without AM or PM",
    ANSWER_CLOCK_FIGURES: "clock times written as figures alone",
    ANSWER_TEXT: (
        "free text: only how long its values are, how many words they hold "
        "and how often they repeat are published"
    ),
    ANSWER_KEYED: "each row's value a measurement of the kind its key column names",
    ANSWER_NO_DATE: "its few repeated codes stand for a missing date or time",
    ANSWER_REAL_VALUE: "its few repeated codes are values of their own",
    ANSWER_DATES: "dates, with the values written another way left unread",
    ANSWER_FIRST_ROW_DATA: "the first row is a record of the table",
    ANSWER_FIRST_ROW_NAMES: "the first row holds the column names",
    ANSWER_DATA: "the rows under the column names are records",
    ANSWER_METADATA_ROWS: "the two rows under the column names describe them",
    ANSWER_UNITS_ROW: "the row under the column names names their units",
    ANSWER_MONTH_FIRST: "the month comes first in the dates",
    ANSWER_DAY_FIRST: "the day comes first in the dates",
    ANSWER_SAFE_HARBOR_NO: "no value of the column could name a person (the Safe Harbor question)",
    ANSWER_SAFE_HARBOR_YES: (
        "a value of the column could name a person: no value of it is "
        "published, or, for ages, every age over 89 is read as 90"
    ),
    "months": "ages counted in months: every value from 1080 is read as 1080",
    "weeks": "ages counted in weeks: every value from 4695 is read as 4695",
    "days": "ages counted in days: every value from 32871 is read as 32871",
    "years": "ages counted in years: every value from 90 is read as 90",
}
# ...and `keep` where it takes a declaration of how numbers are written
# back, which is not the reading a column keeps.
_KEPT_GRAMMAR_KEEP_MEANS = (
    "nothing declared: the point is read as the decimal point"
)
# `--first-row auto` typed (Codex's review of lane AQ, item 3): not an
# answer any question offers, and nothing the file keeps, but a typed
# statement about the first row all the same, so it replaces a kept one.
TYPED_FIRST_ROW_AUTOMATIC = "auto"

# THE PAIRS ONE COLUMN CANNOT HOLD TOGETHER, by answer (plan P4-D408,
# third round): a later answer of one replaces a kept answer of the other
# although they are of different families, because the product refuses
# the two typed at once or acts on one alone. A column whose dates are
# counted is not also codes, record numbers, measurements or a 12-hour
# clock (rule S8d, `errors.column_declared_twice`); a comma before the
# decimals is ignored beside codes or record numbers
# (`errors.comma_declaration_would_be_ignored`); and a 12-hour clock
# reaches nothing on a column of codes, the alternative its own question
# offers. Every other pair of families stands side by side: a comma
# beside a measurement, and a comma beside a counted date (Codex's review
# of lane AQ, item 2: `--decimal-comma visit` handed back over a kept
# `excel-1900` deleted the dates and published the 600 day counts as a
# number column).
_CANNOT_STAND_TOGETHER: "tuple[tuple[tuple[str, ...], tuple[str, ...]], ...]" = (
    (
        date_counts.MEMBERS,
        (
            ANSWER_CODE, ANSWER_IDENTIFIER, ANSWER_MEASUREMENT, ANSWER_JOINED,
            ANSWER_TWELVE_HOUR,
        ),
    ),
    ((ANSWER_DECIMAL_COMMA,), (ANSWER_CODE, ANSWER_IDENTIFIER)),
    ((ANSWER_TWELVE_HOUR,), (ANSWER_CODE,)),
    # -- lane TR (P4-D473): clock figures are not codes, record numbers or
    # measurements, so a later answer of either kind replaces the other --
    # nor counted dates (Codex's review of lane TR, item 4: a kept
    # `clock-figures` beside a later `--date-count chart_time
    # seconds-since-1970` was kept too, and its declined check held as
    # record numbers 20,000 cells the date count alone reads as dates), so
    # the newer of the two replaces the other, either way round.
    (
        (ANSWER_CLOCK_FIGURES,),
        (ANSWER_CODE, ANSWER_IDENTIFIER, ANSWER_MEASUREMENT) + tuple(date_counts.MEMBERS),
    ),
    # -- lane NOTES (P4-D481): free text is not codes, record numbers or
    # measurements, so the newer of the two replaces the other.
    ((ANSWER_TEXT,), (ANSWER_CODE, ANSWER_IDENTIFIER, ANSWER_MEASUREMENT)),
)


def _family_of(answer: str, offered: "tuple[str, ...]") -> str:
    """The family of questions `answer` answers; empty for none this module keeps.

    `keep` belongs to whichever question offered it, so `offered` tells
    them apart; every other answer names its family alone. Plan P4-D408.
    A fixed function of the two. Raises nothing. No I/O.
    """
    if answer == ANSWER_KEEP:
        if ANSWER_KEYED in offered:
            return _FAMILY_KEYED
        if ANSWER_IDENTIFIER in offered:
            return _FAMILY_KIND
        if ANSWER_DATES in offered:
            return _FAMILY_DATES
        if _unit_offer(offered):
            return _FAMILY_UNIT
        if _comma_offer(offered):
            return _FAMILY_GRAMMAR
        return ""
    if answer == ANSWER_JOINED or answer == ANSWER_RECORD:
        return _FAMILY_KIND
    if answer == TYPED_FIRST_ROW_AUTOMATIC:
        return _FAMILY_FIRST_ROW
    if _SAFE_HARBOR_DATES_MARK in offered:
        if answer in _FAMILY_WORDS[_FAMILY_SAFE_HARBOR_DATES]:
            return _FAMILY_SAFE_HARBOR_DATES
        return ""
    for family in (
        _FAMILY_KIND, _FAMILY_GRAMMAR, _FAMILY_CLOCK, _FAMILY_COUNTED,
        _FAMILY_DATE_CODES, _FAMILY_CENTURY, _FAMILY_DATES, _FAMILY_FIRST_ROW,
        _FAMILY_METADATA, _FAMILY_DELIMITER, _FAMILY_DAY_ORDER,
        _FAMILY_SAFE_HARBOR, _FAMILY_FIGURES, _FAMILY_SENTENCES, _FAMILY_KEYED,
    ):
        if answer in _FAMILY_WORDS[family]:
            return family
    return ""


def _unit_offer(offered: "tuple[str, ...] | list[str]") -> bool:
    """Whether a question's answers are question Q-UNIT's, and only those (plan P4-D438).

    `keep`, `measurement` and `code`: another question that offers them
    beside answers of its own (`with_unit_answers`) keeps the family of
    those. A fixed function of the answers. Raises nothing. No I/O.
    """
    words = _FAMILY_WORDS[_FAMILY_UNIT]
    if len(offered) != len(words):
        return False
    for word in words:
        if word not in offered:
            return False
    return True


def _comma_offer(offered: "tuple[str, ...] | list[str]") -> bool:
    """Whether a question's answers are `keep` and `decimal_comma`, and only those (plan P4-D443).

    Question Q-COMMA's, and the kept entry of a comma answered before:
    either one's `keep` says the comma is not read as the decimal point
    and is carried so Q-COMMA is not put again. A fixed function of the
    answers. Raises nothing. No I/O.
    """
    words = _FAMILY_WORDS[_FAMILY_GRAMMAR]
    if len(offered) != len(words):
        return False
    for word in words:
        if word not in offered:
            return False
    return True


def _family_words(family: str) -> "tuple[str, ...]":
    """The answers a kept entry of `family` offers; none for no family."""
    if family in _FAMILY_WORDS:
        return _FAMILY_WORDS[family]
    return ()


def _decided_by(answer: str, offered: "tuple[str, ...]") -> "tuple[str, ...]":
    """The families a later answer decides about its column (plan P4-D408, third round).

    An answer in the file decides every family its question offers an
    answer of other than `keep` -- the question of a point between
    thousands decides what the column holds and how its numbers are
    written, so its `measurement` takes a kept comma back -- and its own
    answer's family. A typed declaration is passed with nothing offered
    and decides its own family alone: `--measurement` says what the
    column holds and nothing about the comma. `keep` decides nothing by
    being offered, since every question offers it. A fixed function of
    the two. Raises nothing. No I/O.

    `not sure` (lane FIXD1) decides nothing: it keeps the reading the
    question stands on, so it replaces no kept answer and no typed one.
    """
    if answer == ANSWER_NOT_SURE:
        return ()
    found: "list[str]" = []
    own = _family_of(answer, offered)
    if own:
        found += [own]
    for word in offered:
        if word == ANSWER_KEEP:
            continue
        family = _family_of(word, offered)
        if family and family not in found:
            found += [family]
    # ...and what the column holds decides Q-UNIT's kept `keep` too (plan
    # P4-D438): `--measurement` typed later reads the column as amounts.
    if _FAMILY_KIND in found and _FAMILY_UNIT not in found:
        found += [_FAMILY_UNIT]
    return tuple(found)


def _offered_words(entry: "dict[object, object]") -> "tuple[str, ...]":
    """The answers an entry lists, read by index (plan D6.2); none where it lists none."""
    offered: "list[str]" = []
    choices = entry["answers_you_can_give"] if "answers_you_can_give" in entry else []
    if isinstance(choices, list):
        for choice in choices:
            if isinstance(choice, dict) and "answer" in choice:
                offered += [f"{choice['answer']}"]
    return _marked(entry, tuple(offered))


def _kept_word(entry: "dict[object, object]") -> str:
    """A kept entry's answer as `_entry_answer` reads it: blank keeps `read_as_now`."""
    written = ""
    if "your_answer" in entry and isinstance(entry["your_answer"], str):
        written = parsing.trimmed(entry["your_answer"])
    if not written and "read_as_now" in entry and isinstance(entry["read_as_now"], str):
        written = parsing.trimmed(entry["read_as_now"])
    return written


def _kept_family(answer: str, offered: "tuple[str, ...]") -> str:
    """The family a kept entry belongs to: its answer's, else its first offered answer's.

    Plan P4-D408, third round. A kept `keep` that takes a comma back
    belongs to the comma's family, and an entry whose answer is no
    offered word to the family its offered answers name, so a later
    answer of that family still replaces it. A fixed function of the
    two. Raises nothing. No I/O.
    """
    own = _family_of(answer, offered) if answer else ""
    if own:
        return own
    for word in offered:
        if word != ANSWER_KEEP:
            family = _family_of(word, offered)
            if family:
                return family
    return ""


def _cannot_stand_together(one: str, other: str) -> bool:
    """Whether one column cannot hold the two answers at once (`_CANNOT_STAND_TOGETHER`)."""
    for first, second in _CANNOT_STAND_TOGETHER:
        if (one in first and other in second) or (one in second and other in first):
            return True
    return False


def _answered_again(
    name: str,
    answer: str,
    family: str,
    later: "list[tuple[str, str, tuple[str, ...]]]",
) -> bool:
    """Whether a later answer replaces the kept `answer` of `family` about `name`.

    Plan P4-D408, third round. `later` holds `(column, answer, families
    it decides)` for each later answer; one about the same column
    replaces the kept answer where it decides the kept answer's family,
    or where the column cannot hold the two at once. A fixed function of
    the four. Raises nothing. No I/O.
    """
    for later_name, later_answer, decided in later:
        if later_name != name:
            continue
        if family and family in decided:
            return True
        if _cannot_stand_together(answer, later_answer):
            return True
    return False


def typed_over_kept(
    document: object, typed: "tuple[tuple[str, str], ...]"
) -> object:
    """The questions file less each kept answer a typed declaration replaces.

    Plan P4-D408. `typed` is this command line's declarations as
    `(column, answer)`, a question about the whole file named by its
    subject, and `--first-row auto` typed as `TYPED_FIRST_ROW_AUTOMATIC`;
    each is later than any answer an earlier run kept, so a kept answer
    it replaces about the same column (`_answered_again`: the same family,
    or a pair the column cannot hold) is left out of the `answered_before`
    section `answers_in` reads. A typed declaration decides its own family
    alone, so `--decimal-comma` leaves a kept `measurement` or a kept date
    count standing. The file itself is not changed: a new mapping is
    returned where anything is left out, and the same object otherwise.
    An entry not shaped like one this module writes is kept, for
    `answers_in` to refuse. Read by index and never by `.get`, as
    `_entry_answer` reads (plan D6.2). Raises nothing. No I/O.
    """
    if not typed or not isinstance(document, dict):
        return document
    if ANSWERED_BEFORE not in document:
        return document
    before = document[ANSWERED_BEFORE]
    if not isinstance(before, list):
        return document
    later: "list[tuple[str, str, tuple[str, ...]]]" = []
    for name, answer in typed:
        later += [(name, answer, _decided_by(answer, ()))]
    kept: "list[object]" = []
    for entry in before:
        offered: "tuple[str, ...]" = ()
        name = ""
        answer = ""
        if isinstance(entry, dict) and "column" in entry:
            name = f"{entry['column']}"
            offered = _offered_words(entry)
            given = _kept_word(entry)
            answer = given if given in offered else ""
        family = _kept_family(answer, offered)
        if name and _answered_again(name, answer, family, later):
            continue
        kept += [entry]
    if len(kept) == len(before):
        return document
    narrowed: "dict[object, object]" = {}
    for key in document:
        narrowed[key] = document[key]
    narrowed[ANSWERED_BEFORE] = kept
    return narrowed


def typed_answered_over(
    document: object, typed: "tuple[tuple[str, str], ...]"
) -> "tuple[tuple[str, str], ...]":
    """The typed declarations a LATER answer in the questions file replaces: `typed_over_kept` the other way round.

    Lane EZ-a's second repair (the orchestrator's LANE EZ RULINGS 7, Codex's
    item 1). Where the questions file is newer than the command line -- a
    round after the files, described again in the same command with the
    answers typed at the keyboard in any round, or the command a run teaches
    to answer what stays open -- every answer the file holds, kept under
    `answered_before` or written beside `your_answer`, is later than every
    declaration typed: it replaces a typed declaration about the same column
    where it decides the typed one's family or the column cannot hold the
    two (`_answered_again`), and is another answer than the typed one.
    Measured before this at 20,000 rows: `--decimal-comma patient_no`
    typed, `identifier` answered at the first prompt, `measurement` at a
    checklist question in the round after the files: that round's
    description took the comma back over the newer `identifier`
    (`typed_over_kept`), read the seven-figure patient numbers as counts and
    published them. Returns those `(column, answer)` of ``typed``, in its
    order, for the caller to leave off the command line it hands on. Read by
    index and never by `.get` (plan D6.2). A fixed function of the two.
    Raises nothing. No I/O.
    """
    if not typed or not isinstance(document, dict):
        return ()
    later: "list[tuple[str, str, tuple[str, ...]]]" = []
    for section in ("about_your_file", "asked", ANSWERED_BEFORE):
        entries = document[section] if section in document else []
        for entry in entries if isinstance(entries, list) else []:
            later += _answer_held(entry, section == ANSWERED_BEFORE)
    checklist = document["checklist"] if "checklist" in document else None
    listed = checklist["columns"] if isinstance(checklist, dict) and "columns" in checklist else []
    for entry in listed if isinstance(listed, list) else []:
        later += _answer_held(entry, False)
    replaced: "list[tuple[str, str]]" = []
    for name, answer in typed:
        others = [one for one in later if one[0] == name and one[1] != answer]
        if others and _answered_again(name, answer, _kept_family(answer, ()), others):
            replaced += [(name, answer)]
    return tuple(replaced)


def _answer_held(entry: object, kept: bool) -> "list[tuple[str, str, tuple[str, ...]]]":
    """`(column, answer, families it decides)` of one entry that holds an answer, as `typed_answered_over` sets it against a typed one; none where it holds none."""
    if not isinstance(entry, dict) or "column" not in entry or "answers_you_can_give" not in entry:
        return []
    offered = _offered_words(entry)
    given = _kept_word(entry) if kept else ""
    if not kept and "your_answer" in entry and isinstance(entry["your_answer"], str):
        given = parsing.trimmed(entry["your_answer"])
    if not given or given not in offered:
        return []
    return [(f"{entry['column']}", given, _decided_by(given, offered))]


# The word `typed_against_answered` gives a column typed `--person` where it sets it against the subject question's
# answer or the person question's kept reading (Codex's review of landing 40l, item 3): no answer of any question,
# only the option's own name, for the refusal's words.
TYPED_PERSON = "--person"
# ...and a column typed `--stay`, set against an answer that it is the patient (plan P4-D636).
TYPED_STAY = "--stay"


def patient_and_a_stay(one: "tuple[str, str, str]") -> bool:
    """Whether a disagreement of `typed_against_answered` is over a column said to be the patient and a stay of the patient, two answers no column takes together (plan P4-D636). Raises nothing."""
    name, said, given = one
    if said == TYPED_STAY:
        return given in (ANSWER_IDENTIFIER, name)
    return said in (TYPED_PERSON, ROWS_PER_PERSON) and given == ANSWER_RECORD


def _entries_in_place(document: object) -> "list[object]":
    """Every entry of a questions file that takes an answer in place: `asked`'s and the checklist's. Read by index, never by `.get` (plan D6.2). Raises nothing."""
    if not isinstance(document, dict):
        return []
    asked = document["asked"] if "asked" in document else None
    checklist = document["checklist"] if "checklist" in document else None
    listed = checklist["columns"] if isinstance(checklist, dict) and "columns" in checklist else None
    return (list(asked) if isinstance(asked, list) else []) + (list(listed) if isinstance(listed, list) else [])


def typed_against_answered(
    document: object, typed: "tuple[tuple[str, str], ...]", persons: "tuple[str, ...]" = (),
    stays: "tuple[str, ...]" = ()
) -> "tuple[tuple[str, str, str], ...]":
    """Each typed declaration that says otherwise than an answer the questions file handed back holds, as `(column, typed answer, the file's answer)`.

    Landing 40l (plan P4-D606; the owner's approval of 2026-12-15, on lane
    FIXD1's finding): until this, a declaration typed on the command line
    was read as later than every answer an earlier run kept
    (`typed_over_kept`, plan P4-D408), so the kept answer was dropped
    without a word. Measured on release 40k and on lane FIXD1: `identifier`
    answered at the keyboard for a patient number, then the first command
    line run again as the up-arrow repeats it, `--decimal-comma patient_no`
    and `--replace` -- the comma came back over `identifier`, the patient
    number was read as a count, nobody was named the patient, and 4 real
    patient numbers were written into the description and the questions
    file. A typed option is not always the newer statement: the file is
    where the person's latest answers stand. So the two are set against
    each other here, and the caller refuses the run where they disagree
    (HIPAA first: neither is applied, nothing is written).

    They DISAGREE about one column (or one question about the whole file,
    named by its subject) where the file holds an answer about it other
    than the typed one -- kept under `answered_before`, or written beside
    `your_answer` in the sections `about_your_file`, `asked` or the
    checklist, `not sure` included (the person's written choice to keep the
    cautious reading) -- and either replaces the other: one decides the
    other's family of questions, or the column cannot hold the two at once
    (`_answered_again`). The same answer typed and kept is no disagreement;
    neither is an answer about another family (`--decimal-comma` beside a
    kept `measurement`, a century beside a kept `code`). An entry not shaped
    like one this module writes is passed over, for `answers_in` to refuse.

    A TYPED ANSWER THE SAME QUESTION OFFERS DISAGREES WITH ITS ANSWER TOO
    (Codex's review of landing 40l, item 2): one question may offer answers
    of several families -- a column of ten-figure numbers is asked whether
    they are measurements, seconds counted from 1960 or 1970, codes or ID
    numbers -- and its `not sure`, the person's written choice to keep the
    numbers held, decides no family, so a typed `--date-count patient_no
    seconds-since-1970` was set against a family the question's `not sure`
    did not name and passed as no disagreement: the column was read as
    dates and its numbers published as such. Any other answer of the
    question's own offers, typed, now disagrees with the answer it holds.

    ``persons`` (Codex's item 3): the columns typed `--person`, each set
    against the subject question's answer (who is each row about?,
    `rows_per_person_answer`) where that answer names another column or
    none -- `one row each`, `several rows, no column names the person`,
    `not sure` -- and against the person question's kept reading that the
    column is a record number (`columns_said`), each given as
    `(column, TYPED_PERSON, the file's answer)`. `--person pid` beside `one
    row each` was taken over the answer (`cli._persons_settled` reads the
    typed person first). ``stays``: the columns typed `--stay`.

    THE PATIENT, OR A STAY OF THE PATIENT, NEVER BOTH (plan P4-D636): every
    answer that says either is read by its meaning, the ones just written
    too (`patients_and_stays_said`), and a column said to be both is a
    disagreement (`patient_and_a_stay`) wherever the two were said:
    `--stay` against the patient, `--person` against a stay, and the
    subject question's answer against a stay the file itself holds, given
    as `(column, ROWS_PER_PERSON, ANSWER_RECORD)`. `--stay` beside the
    answer `record` says one thing twice and disagrees with nothing; and
    two different columns said to be patients stand (plan P4-D479).

    Guarantees: each column said to be both first, then each `(column,
    typed answer)` once, in the order `typed` gives them, with the first
    answer of the file that disagrees -- a column typed `--person` or
    `--stay` with that word --, then each person beside another subject.
    Read by index and never by `.get` (plan D6.2). A fixed function of its
    arguments. Raises nothing. No I/O.
    """
    if not isinstance(document, dict):
        return ()
    both: "list[tuple[str, str, str]]" = []
    found: "list[tuple[str, str, str]]" = []
    subject_answer, subject_named = rows_per_person_answer(document)
    persons_said, records_said = patients_and_stays_said(document)
    for stay in stays:
        if stay in persons_said or subject_named == stay:
            both += [(stay, TYPED_STAY, ANSWER_IDENTIFIER if stay in persons_said else subject_answer)]
    if subject_named in records_said and subject_named not in stays:
        both += [(subject_named, ROWS_PER_PERSON, ANSWER_RECORD)]
    for person in persons:
        if person in records_said:
            both += [(person, TYPED_PERSON, ANSWER_RECORD)]
        elif subject_answer and subject_named != person:
            found += [(person, TYPED_PERSON, subject_answer)]
    if not typed:
        return tuple(both + found)
    held: "list[tuple[str, str, tuple[str, ...], str]]" = []
    for section in ("about_your_file", "asked", ANSWERED_BEFORE):
        entries = document[section] if section in document else []
        for entry in entries if isinstance(entries, list) else []:
            held += _answer_set_against(entry, section == ANSWERED_BEFORE)
    checklist = document["checklist"] if "checklist" in document else None
    listed = checklist["columns"] if isinstance(checklist, dict) and "columns" in checklist else []
    for entry in listed if isinstance(listed, list) else []:
        held += _answer_set_against(entry, False)
    against: "list[tuple[str, str, str]]" = []
    for name, answer in typed:
        # ...typed as the patient or as a stay: held as an ID number is, and named by its own option.
        option = TYPED_STAY if name in stays else TYPED_PERSON if name in persons else ""
        for column, given, offered, family in held:
            if column != name or given == answer:
                continue
            if option and answer == ANSWER_IDENTIFIER and given == ANSWER_RECORD:
                # ...a stay: what `--stay` says, or set against `--person` above.
                continue
            # ...another answer the same question offers (item 2), checked before the families.
            offered_here = answer in offered
            typed_wins = _answered_again(
                column, given, family, [(name, answer, _decided_by(answer, ()))]
            )
            file_wins = _answered_again(
                name, answer, _kept_family(answer, ()), [(column, given, _decided_by(given, offered))]
            )
            if offered_here or typed_wins or file_wins:
                against += [(name, option if option and answer == ANSWER_IDENTIFIER else answer, given)]
                break
    return tuple(both + against + found)


def _answer_set_against(entry: object, kept: bool) -> "list[tuple[str, str, tuple[str, ...], str]]":
    """`(column, answer, the answers its question offers, its family)` of one entry that holds an answer, as `typed_against_answered` sets it against a typed one; none where it holds none.

    A kept entry's answer is `_kept_word`'s (its `read_as_now` where
    `your_answer` is blank); an entry in place holds one only where
    `your_answer` is written. `not sure` counts as an answer wherever the
    question offers it (lane FIXD1). Raises nothing. No I/O.
    """
    if not isinstance(entry, dict) or "column" not in entry or "answers_you_can_give" not in entry:
        return []
    offered = _offered_words(entry)
    given = _kept_word(entry) if kept else ""
    if not kept and "your_answer" in entry and isinstance(entry["your_answer"], str):
        given = parsing.trimmed(entry["your_answer"])
    if not given or given not in offered:
        return []
    return [(f"{entry['column']}", given, offered, _kept_family(given, offered))]


def kept_reading(document: object) -> "tuple[tuple[str, str], ...]":
    """How the run that wrote a questions file read the table (plan P4-D408).

    `(subject, answer)` for each kept answer about HOW THE FILE IS READ
    -- the row holding the column names and the character between the
    columns -- in the `answered_before` section of `document` as that run
    wrote it: its `read_as_now`, which is the answer the run acted on
    whatever the person has since written beside `your_answer`. Read
    from the file before `typed_over_kept` takes anything out of it, so
    an answer typed now is set against the reading that named the file's
    columns. The answer is empty where the entry no longer says which
    reading it was (`read_as_now` edited away): the run cannot tell, and
    the caller counts that as a change. Read by index and never by
    `.get` (plan D6.2). A fixed function of `document`. Raises nothing.
    No I/O.
    """
    found: "list[tuple[str, str]]" = []
    if not isinstance(document, dict) or ANSWERED_BEFORE not in document:
        return ()
    before = document[ANSWERED_BEFORE]
    if not isinstance(before, list):
        return ()
    for entry in before:
        if not isinstance(entry, dict) or "column" not in entry:
            continue
        subject = entry["column"]
        if subject != FIRST_ROW_SUBJECT and subject != DELIMITER_SUBJECT:
            continue
        family = (
            _FAMILY_FIRST_ROW if subject == FIRST_ROW_SUBJECT else _FAMILY_DELIMITER
        )
        # ...AND BY ITS FAMILY AS WELL AS ITS SUBJECT (Codex's review of
        # lane AQ, item 4): a column may be named exactly like a file
        # question's subject, and its kept `identifier` read as an answer
        # about the first row refused every unchanged hand-back. An entry
        # is about how the file is read only where what it offers is that
        # question's answers; one whose answers were edited away is still
        # counted, as the caller counts an entry it cannot read.
        offered = _offered_words(entry)
        if offered and not all(word in _FAMILY_WORDS[family] for word in offered):
            continue
        word = ""
        if "read_as_now" in entry and isinstance(entry["read_as_now"], str):
            word = parsing.trimmed(entry["read_as_now"])
        if word not in _FAMILY_WORDS[family]:
            word = ""
        found += [(subject, word)]
    return tuple(found)


def columns_answered_under(document: object) -> "tuple[str, ...] | None":
    """The column names a questions file's answers use (plan P4-D408).

    The `column_names_these_answers_use` list the run writing the file
    wrote beside its `answered_before` section: the names it read the
    table with. None where the file has no such list (one written before
    plan P4-D408, or by a run given no answer), so nothing is checked
    there; an empty tuple where the list is not one of names, which no
    reading matches. Read by index and never by `.get` (plan D6.2). A
    fixed function of `document`. Raises nothing. No I/O.

    WHY (measured in lane AQ's repair): the kept answer about which row
    holds the names, deleted from the file, left the run reading the
    table the way a run given no answer reads it, and the kept
    `identifier` and `keep` answers -- made under the other reading --
    reached the other columns: 200 of 200 real subject codes published.
    A deleted answer leaves nothing to read, but the names it moved do.
    """
    if not isinstance(document, dict) or ANSWERED_BEFORE_COLUMNS not in document:
        return None
    listed = document[ANSWERED_BEFORE_COLUMNS]
    if not isinstance(listed, list):
        return ()
    names: "list[str]" = []
    for one in listed:
        if not isinstance(one, str):
            return ()
        names += [one]
    return tuple(names)


@dataclasses.dataclass(frozen=True)
class Given:
    """Every answer a run acted on, as the declarations it made of them.

    Plan P4-D408. Whatever route each arrived by -- a questions file, a
    section of one an earlier run kept, the command line or the screen --
    it is here as its declaration, so the section written from it is the
    same for the same answers given in one round or in several.
    `columns` is the table's own order, which the section follows.
    """

    columns: "tuple[str, ...]" = ()
    codes: "tuple[str, ...]" = ()
    identifiers: "tuple[str, ...]" = ()
    measurements: "tuple[str, ...]" = ()
    decimal_commas: "tuple[str, ...]" = ()
    twelve_hours: "tuple[str, ...]" = ()
    date_counts: "tuple[tuple[str, str], ...]" = ()
    centuries: "tuple[tuple[str, int], ...]" = ()
    centuries_kept: "tuple[str, ...]" = ()
    date_columns: "tuple[str, ...]" = ()
    date_columns_kept: "tuple[str, ...]" = ()
    identities_kept: "tuple[str, ...]" = ()
    # ...and of those, the columns whose own question of a key beside a
    # person was answered `keep` (plan P4-D489): kept with that question's
    # words, so the next round reads it as an answer to that question.
    people_keys_kept: "tuple[str, ...]" = ()
    # -- lane TR (P4-D473): the columns answered `clock-figures`.
    clock_figures: "tuple[str, ...]" = ()
    # -- lane NOTES (P4-D481): the columns of sentences answered `text`.
    sentences_text: "tuple[str, ...]" = ()
    # -- lane KV (P4-D487): question Q-KEYED answered `keyed` and `keep`.
    values_keyed: "tuple[str, ...]" = ()
    values_kept_whole: "tuple[str, ...]" = ()
    # Question Q-UNIT answered `keep` (plan P4-D438).
    units_kept: "tuple[str, ...]" = ()
    # Question Q-COMMA answered `keep` (plan P4-D443).
    commas_kept: "tuple[str, ...]" = ()
    # The columns answered `no` and `yes` to the Safe Harbor question
    # (plan P4-D427), and to its question about values that read as dates
    # (plan P4-D446), each kept apart.
    safe_harbor_no: "tuple[str, ...]" = ()
    safe_harbor_yes: "tuple[str, ...]" = ()
    # ...and the unit an age column was answered with (plan P4-D454).
    ages_counted_in: "tuple[tuple[str, str], ...]" = ()
    # ...and the columns whose `yes` answers the question on ages (plan P4-D772).
    ages_said: "tuple[str, ...]" = ()
    safe_harbor_dates_no: "tuple[str, ...]" = ()
    safe_harbor_dates_yes: "tuple[str, ...]" = ()
    # `(column, what the question saw)`: the run reading the answer
    # finds the codes again by those words.
    missing_dates: "tuple[tuple[str, str], ...]" = ()
    real_values: "tuple[tuple[str, str], ...]" = ()
    # The answers about the whole file, each as its answer word, or empty.
    first_row: str = ""
    metadata: str = ""
    delimiter: str = ""
    day_order: str = ""


def kept_codes_saw(found: DateCodes) -> str:
    """What a kept answer about codes in a column of dates says it saw (plan P4-D408).

    The codes' own words (`_codes_said`), which `date_codes_answered`
    finds them again by, after the sentence every kept answer opens
    with; and not the question's other counts, which the reading of the
    round that asked it decides. A fixed function of `found`. No I/O.
    """
    return f"{ANSWERED_BEFORE_SAW} It is about every value that is {_codes_said(found)}"


def delimiter_answer(character: str) -> str:
    """The answer word a delimiter is written as; empty for one no answer names."""
    for word in ANSWER_DELIMITERS:
        if ANSWER_DELIMITERS[word] == character:
            return word
    return ""


def century_answer(first_year: int) -> str:
    """The answer word a century window is written as; empty for none."""
    for word in CENTURY_ANSWERS:
        if CENTURY_ANSWERS[word] == first_year:
            return word
    return ""


def _kept_entry(
    column: str, answer: str, family: str, saw: str
) -> "dict[str, object]":
    """One kept answer, as an entry `answers_in` reads back as that answer."""
    offered: "list[dict[str, str]]" = []
    for word in _family_words(family):
        means = _KEPT_MEANS[word] if word in _KEPT_MEANS else ""
        if family == _FAMILY_GRAMMAR and word == ANSWER_KEEP:
            means = _KEPT_GRAMMAR_KEEP_MEANS
        if not means and family == _FAMILY_COUNTED:
            means = f"dates, kept as {date_counts.TABLE[word].means}"
        if not means and family == _FAMILY_CENTURY:
            means = f"two-figure years read as the years {word}"
        if not means and family == _FAMILY_DELIMITER:
            means = f"the columns are separated by a {word}"
        offered += [
            {
                "answer": word,
                "means": means,
                "then_the_description_publishes": ANSWERED_BEFORE_PUBLISHES,
            }
        ]
    return {
        "column": column,
        "what_synthtwin_saw": saw if saw else ANSWERED_BEFORE_SAW,
        "read_as_now": answer,
        "answers_you_can_give": offered,
        "your_answer": answer,
    }


def answered_before(given: Given) -> "list[dict[str, object]]":
    """The `answered_before` section a run writes: every answer it acted on.

    Plan P4-D408. The answers about the whole file first, in the order
    the file is read; then each column in the table's own order (a name
    the table does not hold after them, in the order of its text), and
    for each its answers in a fixed order of families. A column declared
    by any answer of the first family keeps no `keep` beside it. How a
    column's numbers are written is kept in an entry of its own beside
    what the column holds (plan P4-D408, third round), so `measurement`
    and `decimal_comma` for one column are both kept.

    Guarantees: a fixed function of `given`, so the same answers given in
    one round or in several write the same entries. Carries no value of
    the table: names, answer words and, for codes in a column of dates,
    the shape their question described. Raises nothing. No I/O.
    """
    found: "list[dict[str, object]]" = []
    for family, word in (
        (_FAMILY_FIRST_ROW, given.first_row),
        (_FAMILY_METADATA, given.metadata),
        (_FAMILY_DELIMITER, given.delimiter),
        (_FAMILY_DAY_ORDER, given.day_order),
    ):
        if word:
            found += [_kept_entry(_FAMILY_SUBJECTS[family], word, family, "")]
    kinds: "dict[str, str]" = {}
    for answer, names in (
        (ANSWER_CODE, given.codes),
        (ANSWER_IDENTIFIER, given.identifiers),
        (ANSWER_MEASUREMENT, given.measurements),
    ):
        for name in names:
            if name not in kinds:
                kinds[name] = answer
    commas = {name: True for name in given.decimal_commas}
    kept_commas = {name: True for name in given.commas_kept}
    kept_identity = {name: True for name in given.identities_kept}
    people_kept = {name: True for name in given.people_keys_kept}
    kept_units = {name: True for name in given.units_kept}
    clocks = {name: True for name in given.twelve_hours}
    # -- lane TR (P4-D473): Q-CLOCK's answer, kept in its own family.
    figured = {name: True for name in given.clock_figures}
    # -- lane NOTES (P4-D481): a column of sentences answered `text`, kept in
    # its own family, but where an answer of the kind declares it otherwise.
    texted = {name: True for name in given.sentences_text if name not in kinds}
    # -- lane KV (P4-D487): Q-KEYED's answer, kept in its own family.
    keyed_answers: "dict[str, str]" = {name: ANSWER_KEYED for name in given.values_keyed}
    for name in given.values_kept_whole:
        keyed_answers[name] = ANSWER_KEEP
    counted = {name: member for name, member in given.date_counts}
    coded: "dict[str, tuple[str, str]]" = {}
    for name, saw in given.missing_dates:
        if name not in coded:
            coded[name] = (ANSWER_NO_DATE, saw)
    for name, saw in given.real_values:
        if name not in coded:
            coded[name] = (ANSWER_REAL_VALUE, saw)
    centuries: "dict[str, str]" = {}
    for name, first_year in given.centuries:
        word = century_answer(first_year)
        if word:
            centuries[name] = word
    for name in given.centuries_kept:
        if name not in centuries:
            centuries[name] = ANSWER_CENTURY_POSIX
    harbored: "dict[str, str]" = {
        name: ANSWER_SAFE_HARBOR_NO for name in given.safe_harbor_no
    }
    for name in given.safe_harbor_yes:
        harbored[name] = ANSWER_SAFE_HARBOR_YES
    for name, unit in given.ages_counted_in:
        harbored[name] = unit
    harbored_dates: "dict[str, str]" = {
        name: ANSWER_SAFE_HARBOR_NO for name in given.safe_harbor_dates_no
    }
    for name in given.safe_harbor_dates_yes:
        harbored_dates[name] = ANSWER_SAFE_HARBOR_YES
    dated: "dict[str, str]" = {name: ANSWER_DATES for name in given.date_columns}
    for name in given.date_columns_kept:
        if name not in dated:
            dated[name] = ANSWER_KEEP
    named: "dict[str, bool]" = {}
    order: "list[str]" = []
    for name in given.columns:
        if name not in named:
            named[name] = True
            order += [name]
    others: "dict[str, bool]" = {}
    for table in (
        kinds, commas, kept_commas, kept_identity, kept_units, clocks,
        counted, coded, centuries, dated, harbored, harbored_dates, figured,
        texted,
        keyed_answers,
    ):
        for name in table:
            if name not in named:
                others[name] = True
    order += sorted(others)
    for name in order:
        if name in kinds:
            found += [_kept_entry(name, kinds[name], _FAMILY_KIND, "")]
        elif name in kept_identity and name in people_kept:
            found += [_kept_entry(name, ANSWER_KEEP, _FAMILY_KIND, PEOPLE_KEY_KEPT_SAW)]
        elif name in kept_identity:
            found += [_kept_entry(name, ANSWER_KEEP, _FAMILY_KIND, "")]
        elif name in kept_units:
            found += [_kept_entry(name, ANSWER_KEEP, _FAMILY_UNIT, "")]
        if name in commas:
            found += [
                _kept_entry(name, ANSWER_DECIMAL_COMMA, _FAMILY_GRAMMAR, "")
            ]
        elif name in kept_commas:
            found += [_kept_entry(name, ANSWER_KEEP, _FAMILY_GRAMMAR, "")]
        if name in clocks:
            found += [
                _kept_entry(name, ANSWER_TWELVE_HOUR, _FAMILY_CLOCK, "")
            ]
        if name in figured:
            found += [
                _kept_entry(name, ANSWER_CLOCK_FIGURES, _FAMILY_FIGURES, "")
            ]
        if name in texted:
            found += [_kept_entry(name, ANSWER_TEXT, _FAMILY_SENTENCES, "")]
        if name in counted:
            found += [_kept_entry(name, counted[name], _FAMILY_COUNTED, "")]
        if name in coded:
            answer, saw = coded[name]
            found += [_kept_entry(name, answer, _FAMILY_DATE_CODES, saw)]
        if name in centuries:
            found += [
                _kept_entry(name, centuries[name], _FAMILY_CENTURY, "")
            ]
        if name in dated:
            found += [_kept_entry(name, dated[name], _FAMILY_DATES, "")]
        if name in harbored:
            harbor_saw = ""
            if harbored[name] == ANSWER_SAFE_HARBOR_YES:
                harbor_saw = SAFE_HARBOR_AGES_KEPT_SAW if name in given.ages_said else SAFE_HARBOR_YES_KEPT_SAW
            found += [
                _kept_entry(name, harbored[name], _FAMILY_SAFE_HARBOR, harbor_saw)
            ]
        if name in harbored_dates:
            found += [
                _kept_entry(
                    name, harbored_dates[name], _FAMILY_SAFE_HARBOR_DATES,
                    SAFE_HARBOR_DATES_KEPT_SAW,
                )
            ]
        if name in keyed_answers:
            found += [_kept_entry(name, keyed_answers[name], _FAMILY_KEYED, "")]
    return found


def answers_not_kept(
    carried: "tuple[tuple[str, str, str], ...]",
    section: "list[dict[str, object]]",
) -> "list[str]":
    """The columns whose earlier answer the section a run writes would drop.

    Plan P4-D408. `carried` is `Answers.carried`, the earlier answers no
    later one replaced; `section` is what `answered_before` writes. An
    answer is kept where the section holds the same answer to the same
    family of question about the same column; a kept `keep` of a column
    the section declares otherwise is kept by that declaration, since a
    declared column is not held. Each column or file subject once, in
    the order `carried` names them. A fixed function of the two. Raises
    nothing. No I/O.
    """
    written: "dict[tuple[str, str, str], bool]" = {}
    declared: "dict[str, bool]" = {}
    for entry in section:
        name = f"{entry['column']}"
        answer = f"{entry['your_answer']}"
        offered: "list[str]" = []
        choices = entry["answers_you_can_give"]
        if isinstance(choices, list):
            for choice in choices:
                if isinstance(choice, dict) and "answer" in choice:
                    offered += [f"{choice['answer']}"]
        family = _family_of(answer, _marked(entry, tuple(offered)))
        written[(name, family, answer)] = True
        if family == _FAMILY_KIND and answer != ANSWER_KEEP:
            declared[name] = True
    dropped: "list[str]" = []
    for name, answer, family in carried:
        said = ANSWER_MEASUREMENT if answer == ANSWER_JOINED else answer
        if not family or (name, family, said) in written:
            continue
        if (
            said == ANSWER_KEEP
            and family in (_FAMILY_KIND, _FAMILY_UNIT)
            and name in declared
        ):
            continue
        if name not in dropped:
            dropped += [name]
    return dropped
