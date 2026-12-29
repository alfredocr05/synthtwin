"""Text-level parsing: what a cell of a CSV file means (plan P1-D4).

Everything here works on the text exactly as it appeared in the file.
No value is ever guessed at: each rule is written out, tested character
by character, and refuses anything it does not recognize. There is no
regular expression and no locale-dependent parser in this module, so
the same text yields the same reading on every computer.

Three rules are worth stating up front because they decide what the
twin will look like:

* Only ASCII digits count as digits. Other numbering systems exist in
  Unicode and Python's own int() accepts several of them; a table that
  mixes them would silently become numbers whose text nobody can round
  trip, so they are read as text instead.
* "nan", "inf" and their spellings are NOT numbers here, even though
  Python's float() accepts them. A not-a-number value that entered the
  statistics would poison every summary computed from the column.
* Dates are matched against an explicit, ordered table of formats. A
  guessing parser would be unauditable, so a format that is not in the
  table is simply not a date.

Imports here stay within the allowlist (plan D6.2): this module imports
nothing at all.

Functions in this module gate their text parameters with an explicit
isinstance check. The values arrive from the CSV readers, which always
produce text, so the check never fires in practice; it is the shape
the offline scanner recognizes before it accepts a text method call
(plan P1-D10, extension E4), and it is a real invariant check besides.
"""

_NOT_TEXT = (
    "synthtwin internal check: a cell value reached the parser as "
    "something other than text. Both readers produce text for every "
    "cell, so this means a bug in synthtwin; please report it."
)

# Spellings that mean "no value", compared after trimming and case
# folding (plan P1-D4). Every one of them is reported per column, by
# spelling, so a reader can see exactly where the missing values came
# from.
#
# THE MEMBER IS WRITTEN IN THE VOCABULARY'S OWN SPELLING, which for the
# first ten is lower case and for the seven spreadsheet literals is the
# form a spreadsheet writes (contract 14.4 lists all eighteen). BOTH
# sides of a folded comparison are folded, so the member's own capitals
# cost nothing at the comparison and are what a document records --
# which is what a producer written from the contract emits and what
# this loader must accept.
MISSING_TEXTS = (
    "",
    "-",
    "--",
    ".",
    "?",
    "n/a",
    "na",
    "nan",
    "none",
    "null",
    # THE SEVEN SPREADSHEET ERROR LITERALS (plan P4-D6.2). Each is a
    # machine artifact whose folded form collides with no human word,
    # which is the criterion that keeps `unknown` and `missing` OUT: a
    # human word carries meaning somewhere, and a column where it does
    # would be hollowed by reading it as absence. What these buy is
    # stated plainly in the decision: a column of numbers with a few
    # artifact cells stops losing its whole distribution to the parse
    # line, so the twin of it is a column of numbers rather than free
    # text.
    "#DIV/0!",
    "#N/A",
    "#NAME?",
    "#NULL!",
    "#NUM!",
    "#REF!",
    "#VALUE!",
)

# ...and the ONE member matched byte for byte instead.
#
# WHY IT IS NOT IN THE LIST ABOVE, which is the whole of the owner
# ruling of 2026-08-19 that admitted it. The list is compared after
# trimming and case folding, and this literal's folded form is a
# person's name -- so a folded member would read a name column's cells
# as absence and hollow it in silence. Compared raw, the collision
# cannot arise: a cell reads as absent here only if it is exactly these
# three characters, with no spaces around them and the capitals as
# written.
#
# ONE OPERATION, APPLIED IDENTICALLY WHEREVER THE VOCABULARY IS
# CONSULTED. `is_missing_text` below is that operation, and everything
# that asks the vocabulary a question asks it through
# `missing_text_matches` beside it -- recognition, the recording of a
# declaration, the published-vocabulary guards and the validator's
# reconstruction alike. A second reading of this rule anywhere is how
# the exception becomes a hole.
MISSING_TEXTS_EXACT = ("NaT",)

# Numbers that are conventionally used to mean "no value". They count
# as missing only when they are also distribution outliers; the rule is
# in taxonomy.py, and every candidate's fate is reported either way.
NUMERIC_SENTINELS = (-9999.0, -999.0, 9999.0)

# THE FIGURES A FILLER NUMBER IS WRITTEN IN (lane FIXI1), read by the
# inside record's number zones and never by the description, whose
# stand-in numbers stay the three above (its contract's): a source writes
# "no value" as a run of one of these figures (`9999999`, `88888`) or as
# nines ending in one of them, a survey's reserve codes (`9997` refused,
# `99998` not ascertained, `9999` don't know).
FILLER_FIGURES = "789"
FILLER_FIGURES_LEAST = 4


def filler_figures(text: str) -> bool:
    """Whether a cell is written as a filler number's figures: its sign,
    surrounding spaces and a fraction of noughts aside, at least
    `FILLER_FIGURES_LEAST` figures, all one of `FILLER_FIGURES` repeated
    or nines ending in one of them (`7777`, `9999999`, `-99999`, `9998`,
    `99997.0`). Whether such a number is a filler in its column is the
    caller's question (it must stand far outside the column's other
    numbers). Guarantees: a fixed function of the text; raises TypeError
    for anything but text. No I/O of any kind."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    body = text.strip()
    if body[:1] in ("-", "+"):
        body = body[1:]
    point = body.find(".")
    if point >= 0:
        fraction = body[point + 1:]
        if fraction and (not is_digit_text(fraction) or fraction.strip("0")):
            return False
        body = body[:point]
    if len(body) < FILLER_FIGURES_LEAST or not is_digit_text(body):
        return False
    last = body[len(body) - 1]
    if last not in FILLER_FIGURES:
        return False
    head = body[:len(body) - 1]
    return head == last * len(head) or head == "9" * len(head)

# Dates conventionally used to mean "no value" -- the placeholder a
# person types into an open-ended row. They count as missing only when
# they are also distribution outliers, by the same rule the numbers
# above are judged under, transposed to day ordinals; the rule is in
# taxonomy.py and every candidate's fate is reported either way.
#
# THEIR IDENTITY IS THE WRITTEN CALENDAR DAY (plan amendment A-P4-1
# item 3). A cell matches a placeholder when its own written fields,
# under the column's own format, denote that day: no shared-clock
# normalization and no offset arithmetic enters the question, because
# the placeholder is a writing convention and the writer typed that
# day.
CALENDAR_PLACEHOLDERS = ("1900-01-01", "9999-12-31")


def calendar_placeholders() -> "tuple[str, ...]":
    """The built-in placeholder days, as canonical ISO spellings.

    Guarantees: returns the same tuple on every call, of this package's
    own constants. Raises nothing. No I/O of any kind.
    """
    return CALENDAR_PLACEHOLDERS


def placeholder_day_of(text: str, format_name: str) -> "str | None":
    """The placeholder day a cell denotes under one format, or None.

    THE WRITTEN DAY AND NOTHING ELSE. The cell is read under the
    column's own format and its DATE part is compared with the
    placeholder; any time of day and any offset the cell carries are
    not consulted, because a placeholder is a writing convention rather
    than an instant and the person typed a day.

    Guarantees: accepts a cell's text and a format member; returns the
    placeholder it denotes or None; raises TypeError if handed anything
    that is not a string instance. No I/O of any kind.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    if not isinstance(format_name, str):
        raise TypeError(_NOT_TEXT)
    found = parse_datetime(text, format_name)
    if found is None:
        return None
    written = found[0][0:10]
    for candidate in CALENDAR_PLACEHOLDERS:
        if written == candidate:
            return candidate
    return None

# The date and time formats, in the order they are tried. The first
# format that parses at least the required share of a column's values
# wins, and the profile records which one it was.
DATE_FORMATS = (
    "iso-date",
    "iso-datetime",
    "slashed-iso-date",
    "iso-month",
    "compact-date",
    "month-first-date",
    "day-first-date",
    "textual-day-first-date",
    "textual-month-first-date",
    "dotted-month-first-date",
    "dotted-day-first-date",
    "two-digit-month-first-date",
    "two-digit-day-first-date",
    # THE SAME TWO-FIGURE YEAR WRITTEN WITH DOTS (residual R-P4-4,
    # landing L18). `19.08.24` is how a great many European exports
    # write a date, and it was the one shape of that family no member
    # read: the four-figure dotted pair above needs `19.08.2024`, and
    # the two-figure pair needs slashes. Measured before this landing,
    # a 300-row column of them took the AFFIXED role -- read as the
    # number 19.08 wearing the text `.24` -- and published a ladder
    # from 1.01 to 28.12 over day-and-month numbers, with 151 of its
    # 300 twin cells holding months like 74 and 85.
    #
    # AFTER the slashed two-figure pair, so no spelling that already
    # reads keeps its reading only by luck of the order.
    "dotted-two-digit-month-first-date",
    "dotted-two-digit-day-first-date",
    "month-first-datetime",
    "day-first-datetime",
    # THE YEAR-FIRST SLASHED STAMP (landing 2b.3). `2024/03/17 14:05` is
    # how a great many exports write a moment, and no member read it: the
    # date-only `slashed-iso-date` needs exactly ten characters and the
    # two slashed stamps above need the year last. A column of them was
    # read as free text and its twin wrote made-up strings. The year
    # leads, so the reading is as unambiguous as `slashed-iso-date`'s,
    # and its clock is read as the two slashed stamps' is, by the
    # time-of-day role's own reader -- in its forty forms since landing
    # T1 (contract C6-10a). AFTER every member a column already read under,
    # so no spelling that reads today changes its reading.
    "slashed-iso-datetime",
    "year-quarter",
    # LAST, AND THAT IS THE RULE RATHER THAN A PLACE IN A LIST. The
    # single-format pass runs first and its verdict stands wherever it
    # clears -- a column of ninety-nine ISO dates and one datetime cell
    # is a date column with one unparsed cell, as it is today. Only
    # where NO single format clears does the joint reading get a turn,
    # which is what putting it after every other member means.
    "iso-mixed",
)

# The three readings whose clock stands after ONE space and is read by
# the time-of-day role's own reader -- its forty forms since landing T1
# (contract C6-10a) -- with no fraction and no offset (plan amendment
# A-P4-1 item 2; the year-first stamp since landing 2b.3).
SLASHED_STAMPS = (
    "month-first-datetime",
    "day-first-datetime",
    "slashed-iso-datetime",
)

_FORMAT_EXAMPLES = {
    "iso-date": "2024-03-17",
    "iso-datetime": "2024-03-17 14:05:00",
    "slashed-iso-date": "2024/03/17",
    "iso-month": "2024-03",
    "iso-mixed": "2024-03-17 and 2024-03-17 14:05:00 together",
    "compact-date": "20240317",
    "month-first-date": "03/17/2024 (month first)",
    "day-first-date": "17/03/2024 (day first)",
    "textual-day-first-date": "17 Mar 2024",
    "textual-month-first-date": "Mar 17, 2024",
    "dotted-month-first-date": "03.17.2024 (month first)",
    "dotted-day-first-date": "17.03.2024 (day first)",
    "two-digit-month-first-date": "03/17/24 (month first)",
    "two-digit-day-first-date": "17/03/24 (day first)",
    "dotted-two-digit-month-first-date": "03.17.24 (month first)",
    "dotted-two-digit-day-first-date": "17.03.24 (day first)",
    "month-first-datetime": "03/17/2024 14:05 (month first)",
    "day-first-datetime": "17/03/2024 14:05 (day first)",
    "slashed-iso-datetime": "2024/03/17 14:05",
    "year-quarter": "2024-Q1",
}

_DAYS_IN_MONTH = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)


def format_example(name: str) -> str:
    """Return a human-readable example of one date format name.

    Guarantees: accepts any string; returns a short example for a name
    in DATE_FORMATS and the name itself for anything else. Raises
    nothing. No I/O of any kind.
    """
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    if is_layout_name(name):
        # A LAYOUT IS SHOWN AS A DATE WRITTEN IN IT (landing R2a; the R2
        # design skeptic, m6), at the instant every example here names.
        written = layout_example(name)
        return written if written else name
    if name not in _FORMAT_EXAMPLES:
        return name
    return _FORMAT_EXAMPLES[name]


# Every character that instructs a display instead of showing something
# of its own, defined by the Unicode general category it belongs to
# rather than by a list of the characters somebody happened to notice.
# The earlier list named thirteen characters by hand and was extended
# twice by review; each extension left the next hole open (review items
# P1-R3-F9, P1-R4-F4 and P1-R6-F11). The categories below are the whole
# of what "instructs a display" means:
#
#   Cc  the C0 and C1 control ranges and DEL -- escape, carriage
#       return, backspace, and the rest of the sequences a terminal
#       obeys rather than prints;
#   Cf  the format and bidirectional controls, which reorder, join or
#       hide the text around them while occupying no space of their
#       own. U+061C, U+200B, U+2060 and U+206A-U+206F live here and
#       were all absent from the hand-written list;
#   Zl  the line separator U+2028, and
#   Zp  the paragraph separator U+2029, either of which can break a
#       message into what look like two messages;
#   Cs  the surrogate range. This is not text at all: it is what a byte
#       the computer could not read as text becomes. It can never be
#       shown and cannot be written back out, so leaving one in place
#       turns a refusal into a crash with no message.
#
# Positions still reserved inside the blocks Unicode set aside for
# format controls are covered too -- U+2065, the rest of the shorthand
# and Egyptian-hieroglyph format blocks, and the reserved part of the
# tag block -- so a character assigned there by a later Unicode version
# is already handled here.
#
# Nothing else is touched. Letters, marks, digits, punctuation and
# symbols of every script -- accented Latin, Greek, Cyrillic, CJK,
# Arabic, Hebrew -- fall outside all five categories, and so does every
# space separator, the no-break space included. Over-escaping would be
# its own defect: a researcher whose column names are not English must
# read them as they wrote them.
#
# The table is checked character by character against Python's own
# Unicode database by tests/test_p1r6f11_display_boundary.py, over the
# whole code space, in both directions. A category that grows in a
# later Unicode version turns a test red instead of quietly leaving a
# character unescaped.
_DISPLAY_CONTROL_RANGES = (
    (0x0000, 0x001F),  # Cc: the C0 controls
    (0x007F, 0x009F),  # Cc: DEL and the C1 controls
    (0x00AD, 0x00AD),  # Cf: soft hyphen
    (0x0600, 0x0605),  # Cf: Arabic number signs
    (0x061C, 0x061C),  # Cf: Arabic letter mark
    (0x06DD, 0x06DD),  # Cf: Arabic end of ayah
    (0x070F, 0x070F),  # Cf: Syriac abbreviation mark
    (0x0890, 0x0891),  # Cf: Arabic pound and piastre marks
    (0x08E2, 0x08E2),  # Cf: Arabic disputed end of ayah
    (0x180E, 0x180E),  # Cf: Mongolian vowel separator
    (0x200B, 0x200F),  # Cf: zero-width marks, left/right-to-left marks
    (0x2028, 0x202E),  # Zl, Zp, Cf: separators and the bidi overrides
    (0x2060, 0x206F),  # Cf: word joiner, the isolates, deprecated marks
    (0xD800, 0xDFFF),  # Cs: surrogates -- bytes that are not text
    (0xFEFF, 0xFEFF),  # Cf: zero-width no-break space (byte-order mark)
    (0xFFF9, 0xFFFB),  # Cf: interlinear annotation marks
    (0x110BD, 0x110BD),  # Cf: Kaithi number sign
    (0x110CD, 0x110CD),  # Cf: Kaithi number sign above
    (0x13430, 0x1343F),  # Cf: Egyptian hieroglyph format controls
    (0x1BCA0, 0x1BCAF),  # Cf: shorthand format controls
    (0x1D173, 0x1D17A),  # Cf: musical beam and slur controls
    (0xE0000, 0xE00FF),  # Cf: language tag and the tag characters
)

# The one display control a composed document is allowed to keep. A
# line feed is how synthtwin writes its own layout; escaping it would
# reduce every message and the whole summary to a single line. It is
# escaped in a VALUE, where it is not layout but a way of forging a
# line that looks like one synthtwin wrote.
_LINE_FEED = 10


def _commands_a_display(code: int) -> bool:
    """True when the character numbered ``code`` instructs a display.

    The two leading tests are the ASCII shortcut, not a separate rule:
    they answer for the characters nearly every message is made of
    without walking the table, and they agree with it exactly.
    """
    if code < 32:
        return True
    if code < 127:
        return False
    for start, end in _DISPLAY_CONTROL_RANGES:
        if code < start:
            return False
        if code <= end:
            return True
    return False


def _written_out(code: int) -> str:
    """One display control written as text that shows itself.

    The spelling is Python's own: two hex digits for a byte, four for a
    character inside the first plane, eight beyond it. A reader who
    pastes it into a search engine finds out what it was.
    """
    if code < 256:
        return "\\x" + format(code, "02x")
    if code < 65536:
        return "\\u" + format(code, "04x")
    return "\\U" + format(code, "08x")


# The three widths `_written_out` writes a display control at, and the
# mark each one starts with. Read back here so that the question "could
# this text have come OUT of the boundary?" is answered from the same
# two functions that put text through it, and cannot drift from them.
_ESCAPE_FORMS = (("\\x", 2), ("\\u", 4), ("\\U", 8))


def _lower_hex(text: str) -> bool:
    """True when ``text`` is one or more lower-case ASCII hex digits."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    if not text:
        return False
    for character in text:
        if "0" <= character <= "9":
            continue
        if "a" <= character <= "f":
            continue
        return False
    return True


def _boundary_wrote_this_at(text: str, index: int) -> bool:
    """True when a display control's own written form starts at ``index``."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    for mark, digits in _ESCAPE_FORMS:
        head = text[index : index + len(mark)]
        if head != mark:
            continue
        body = text[index + len(mark) : index + len(mark) + digits]
        if len(body) != digits:
            continue
        if not _lower_hex(body):
            continue
        code = int(body, 16)
        if not _commands_a_display(code):
            continue
        if _written_out(code) == mark + body:
            return True
    return False


def shows_only_itself(text: str) -> bool:
    """True when ``text`` is the ONLY text the boundary shows as ``text``.

    The display boundary is not reversible, and a caller that reads a
    published spelling back out of a report field has to know where it
    may and may not do so (review item P3-V7-F1). `visible` replaces
    each display control with its own written form, so two different
    texts can leave it identical: the three characters ``X``, U+0001,
    ``Y`` and the six printable characters ``X\\x01Y`` both come out
    ``X\\x01Y``, and no reading of that result can tell which one it
    was.

    THIS IS THE DECIDABLE HALF, and the proof is short. Every character
    `visible` does not pass through is replaced by `_written_out`'s form
    for it. So if no such form STARTS anywhere in ``text``, no text
    holding a display control can show as ``text``, which leaves
    ``text`` itself -- which the boundary passes through unchanged -- as
    the only text that does. Where such a form does start, at least two
    texts show as ``text`` and this returns False; it never claims the
    two are distinguishable.

    It is deliberately conservative in one direction and exact in the
    other: a form the boundary could not have written, such as
    ``\\x41`` for an ordinary letter or ``\\u0001`` for a character
    written ``\\x01``, is not treated as ambiguous, because
    `_written_out` would not have produced it.

    Guarantees: accepts text; returns a truth value; raises TypeError if
    handed anything that is not a string instance. No I/O of any kind.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    for index in range(len(text)):
        if _boundary_wrote_this_at(text, index):
            return False
    return True


def _made_visible(text: str, keep_line_feed: bool) -> str:
    """Show every display control in ``text``; the shared implementation."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    out = ""
    for character in text:
        code = ord(character)
        if code == _LINE_FEED and keep_line_feed:
            out = out + character
        elif _commands_a_display(code):
            out = out + _written_out(code)
        else:
            out = out + character
    return out


def visible(text: str) -> str:
    """Return one VALUE with everything that commands a display shown.

    A value in the user's table, or a path they typed, can contain an
    escape sequence. Printed as it stands it instructs the terminal --
    one header cleared the screen immediately after the disclosure that
    must be read before any file is written, another reordered the text
    around it, and a path cleared the screen from a refusal message
    (review items P1-R2-F14, P1-R3-F9, P1-R4-F4 and P1-R6-F11).

    Use this for anything synthtwin did not write itself: a cell, a
    column name, a path, a detail quoted from a library, a message
    built by another module. NOTHING survives -- the line feed included,
    because a value is not layout, and a line feed inside one forges a
    line that reads as though synthtwin wrote it.

    Applying this twice changes nothing: what it puts in place of a
    display control is ordinary printable ASCII, which a second pass
    leaves alone. That is what lets the emitter apply the boundary again
    without spoiling text that already crossed it.

    Guarantees: accepts text; returns text; raises TypeError if handed
    anything that is not a string instance. Ordinary printable text of
    every script is returned unchanged. No I/O of any kind.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    return _made_visible(text, False)


def visible_lines(text: str) -> str:
    """Return one composed DOCUMENT with display controls shown.

    The same boundary as `visible`, with one exception: the line feed
    is kept, because it is the layout synthtwin itself wrote. Use this
    for a whole message or the whole summary, where the line breaks
    belong to synthtwin and the values inside have already been through
    `visible`. It is the net under every human-facing sink: a value
    that reached a screen without being shown safely still cannot
    instruct the display.

    Guarantees: accepts text; returns text; raises TypeError if handed
    anything that is not a string instance. Every character except the
    line feed is treated exactly as `visible` treats it. No I/O.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    return _made_visible(text, True)


def spelled_out(text: str) -> str:
    """Return ``text`` with EVERY character written out as itself.

    The display boundary above shows the characters that command a
    display and leaves every other one alone, which is right for a value
    a person reads. It is not enough for a value whose whole content is
    space: a description may publish `" "`, `"  "` or a no-break space
    among the spellings a column's absent cells wore (5.4.3), and a
    report printing those keys as they stand shows a count beside
    nothing at all -- so a reader cannot tell one space from two, or a
    space from a no-break space, in the one place the report exists to
    tell them.

    The spelling is the boundary's own, read back from the same
    function, so the two cannot drift: two hex digits for a byte, four
    for a character inside the first plane, eight beyond it.

    Guarantees: accepts text; returns text made only of printable ASCII;
    raises TypeError if handed anything that is not a string instance.
    Determinism: a fixed function of the text. No I/O of any kind.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    shown = ""
    for character in text:
        shown = shown + _written_out(ord(character))
    return shown


# HOW MANY DIFFERENT TEXTS A MEMO OF ONE ANSWER PER SPELLING HOLDS BEFORE
# IT MUST PAY FOR ITSELF (lane S4d, plan P4-D390). A pass that answers a
# fixed function of each cell's text once per spelling, and hands the
# rows that write one spelling the same answer, holds a map of the
# different texts while it walks the column. Past this many it keeps
# taking new texts only while it has answered at least as many rows as
# it holds, and a text it refuses goes into its NOTE OF TEXTS MET ONCE
# (`SPELLING_MEMO_NOTED`): a text met again while the note still holds
# it is taken then, on its second sighting, whatever the memo holds, and
# that row is answered from the note. So a column whose values never
# repeat stops taking new texts at this bound, its later new texts
# answered per row exactly as before, while a text that recurs past the
# bound -- 65,536 different numbers and then one number written on
# every later row, Codex's case -- is shared from its second sighting.
# Measured, a register of 997,770 rows over 94,000 codes holds 94,001
# records, where the bound alone held 103,823.
# The answers are the same either way; only how many objects hold them
# moves.
SPELLING_MEMO_TEXTS = 65536


# HOW MANY TEXTS A MEMO'S NOTE OF TEXTS MET ONCE HOLDS BEFORE IT TURNS
# OVER (lane S4d, after Codex's review; plan P4-D390). The note is two
# maps of the texts the memo refused, each with its answer: the newer
# takes them while it holds fewer than this many, and when it is full it
# becomes the older and a new, empty one starts (the text that found it
# full is not noted; it is where it is met again). A noted text stays in
# one of the two for at least this many later notes, so a text met
# again before this many other new texts is shared from its second
# sighting, one turned over at its first from its third; a text whose
# sightings are always further apart is answered per row, as before the
# lane. The note holds at most twice this many texts in each column a
# pass walks: two maps of 8,192 texts are about 0.4 MB (measured), held
# only while the pass walks the column.
SPELLING_MEMO_NOTED = 8192


def memo_takes(held: int, answered: int) -> bool:
    """Whether a memo of one answer per spelling takes one more text.

    `held` is how many texts the memo holds and `answered` how many rows
    it has answered from them (`SPELLING_MEMO_TEXTS` says why).
    Guarantees: a function of the two. Raises nothing. No I/O.
    """
    return held < SPELLING_MEMO_TEXTS or answered >= held


def memo_notes(noted: int) -> bool:
    """Whether a memo's newer note of texts met once takes one more text.

    `noted` is how many texts the newer note holds; where this is False
    the note turns over (`SPELLING_MEMO_NOTED` says how and why).
    Guarantees: a function of `noted`. Raises nothing. No I/O.
    """
    return noted < SPELLING_MEMO_NOTED


def trimmed(text: str) -> str:
    """Return ``text`` without surrounding whitespace.

    Guarantees: accepts text; returns text; raises TypeError if handed
    anything that is not a string instance. No I/O of any kind.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    return text.strip()


def folded(text: str) -> str:
    """Return ``text`` trimmed and case-folded, for comparing labels.

    Case folding is Unicode-aware, so 'YES', 'Yes' and 'yes' compare
    equal, and so do letters outside English.

    Guarantees: accepts text; returns text; raises TypeError if handed
    anything that is not a string instance. No I/O of any kind.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    return text.strip().casefold()


def subject_key(cell: str) -> str:
    """One subject cell's merged form: `profile.subject_keys`' reading of one spelling.

    `merged_key`, the one rule (lane ID-ROOM's exclusions read it too,
    plan P4-D432): `REC-0007`, `rec7` and `Rec 7` are all `rec7`. It can
    only MERGE spellings, never split one. Here so that
    `profile.subject_keys` (what HX2 publishes by) and the table floor's
    people count (`taxonomy.population_and_rows_census`, plan P4-D425)
    read a person the same way.

    Guarantees: accepts text; returns text; raises TypeError if handed
    anything that is not a string instance. No I/O of any kind.
    """
    return merged_key(cell)


# THE VOCABULARY FOLDED ONCE (lane PRT-a, plan P4-D468): each member of
# `MISSING_TEXTS` trimmed and case-folded, made when this module loads and
# never changed. `is_missing_text` folded all seventeen again for every
# cell it was asked about, which was 80 to 88 per cent of the describe's
# 125 to 159 calls a cell to `folded` (lane PRT-0, at 200,000 rows). A
# text equal to some member's folded form is exactly a text this set
# holds, so the answer is the loop's own. `NaT`, the one member matched
# byte for byte, is not in it (`MISSING_TEXTS_EXACT`).
_FOLDED_MISSING_TEXTS = frozenset(folded(member) for member in MISSING_TEXTS)


def is_missing_text(text: str) -> bool:
    """True when ``text`` is one of the documented spellings of "no value".

    Guarantees: accepts text; returns a truth value; raises TypeError
    if handed anything that is not a string instance. The comparison is
    against MISSING_TEXTS after trimming and case folding (their folded
    forms made once, `_FOLDED_MISSING_TEXTS`), and against
    MISSING_TEXTS_EXACT byte for byte. No I/O.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    if text in MISSING_TEXTS_EXACT:
        return True
    return folded(text) in _FOLDED_MISSING_TEXTS


def cells_that_name(cells: "list[str]", absent: "tuple[str, ...]" = ()) -> "list[str]":
    """The cells of a column of numbers of people, each that says there is no number read as an empty one (plan P4-D772).

    WHY. `NA`, the word a statistical program writes for an empty cell, stood for the patient's number on 3,000 rows of an
    invented table of 24,000. The private record read it as nobody and the generator as one patient of 3,000 rows, so the
    twin's rows were dealt again: patients of 17, 8 and 7 visits where every real one has ten, and `NA` on 17 rows.

    A cell names nobody by the one vocabulary the people are counted by (`is_missing_text`, `profile.subject_keys`), or as
    a word of ``absent``, folded (`--missing-value`). Guarantees: the same list where every cell names somebody or is
    empty; else a new one of the same length. A fixed function of its arguments; raises TypeError for a cell that is not
    text. No I/O.
    """
    words = {folded(word) for word in absent}
    nobody = {cell for cell in set(cells) if cell and (is_missing_text(cell) or folded(cell) in words)}
    return ["" if cell in nobody else cell for cell in cells] if nobody else cells


def missing_text_matches(spelling: str, member: str) -> bool:
    """Whether one spelling names one member of the built-in vocabulary.

    THE ONE OPERATION (plan P4-D6.2, owner ruling 2026-08-19). Every
    side that has to agree about what a member names asks this: the
    recording of a declaration, the guards over the published
    vocabulary, and the validator's reconstruction of what a
    description was written under. The rule is the member's own -- a
    folded member matches after trimming and case folding, and the
    exact member matches byte for byte -- so the exception cannot come
    apart from the rule it excepts by living in two places.

    Guarantees: accepts two strings; returns a truth value; raises
    TypeError if handed anything that is not a string instance. No I/O
    of any kind.
    """
    if not isinstance(spelling, str):
        raise TypeError(_NOT_TEXT)
    if not isinstance(member, str):
        raise TypeError(_NOT_TEXT)
    if member in MISSING_TEXTS_EXACT:
        return spelling == member
    return folded(spelling) == folded(member)


def built_in_missing_texts() -> "tuple[str, ...]":
    """Every built-in spelling of "no value", both matching rules over.

    Sorted, and the empty spelling is in it: a caller that wants the
    NAMEABLE half filters it out, as the ones that publish do.

    Guarantees: returns the same tuple on every call, of this package's
    own constants. Raises nothing. No I/O of any kind.
    """
    return tuple(sorted(MISSING_TEXTS + MISSING_TEXTS_EXACT))


def names_a_published_word(spelling: str) -> bool:
    """Whether one absent-cell spelling names a member of the vocabulary.

    THE QUESTION A COLUMN THAT PUBLISHES NO VALUE HAS TO ASK (plan
    P4-D85). Such a column may say that some of its absent cells were
    spelled `NA` -- because `NA` is not a value of anybody's table, it
    is a word this package ships, the same in every installation, and
    the published vocabulary "contains no text from any table". What it
    may not say is anything else. Both sides of that rule ask HERE: the
    producer, deciding which keys survive its publication class, and the
    loader, refusing a document whose key names no member. A second
    reading of it in either module is how the two would come apart.

    THE COMPARISON IS `missing_text_matches` AND NOT A LOOKUP, so the
    folded members match after trimming and case folding while the
    exact-spelling member matches byte for byte -- the same operation
    the producer read the cell by in the first place.

    A SPELLING OF NOTHING BUT SPACE NAMES THE EMPTY MEMBER, stated
    rather than left to fall out of the folding: the empty spelling is a
    member and folding trims, so ` `, two spaces and a tab each name it.
    That is what admits a whitespace key on a column publishing no
    value -- the same key landing 2b.8 admitted on every column that
    publishes one -- so the two rules cannot part.

    Guarantees: accepts one spelling; returns a truth value.
    Determinism: a function of the spelling and of this package's own
    constants; no table, no clock and no random source is consulted.
    Raises TypeError if handed anything that is not a string instance.
    No I/O of any kind.
    """
    if not isinstance(spelling, str):
        raise TypeError(_NOT_TEXT)
    for member in built_in_missing_texts():
        if missing_text_matches(spelling, member):
            return True
    return False


def _all_ascii_digits(text: str) -> bool:
    """True when ``text`` is one or more ASCII digits and nothing else."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    if not text:
        return False
    for character in text:
        if not ("0" <= character <= "9"):
            return False
    return True


def _digits_at(text: str, start: int, length: int) -> "str | None":
    """Return the ASCII digits of a fixed-width field, or None."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    piece = text[start : start + length]
    if len(piece) != length:
        return None
    if not _all_ascii_digits(piece):
        return None
    return piece


def _plain_number_shape(text: str) -> bool:
    """True when ``text`` is a plain decimal number written in ASCII.

    Accepted: an optional sign, digits with at most one decimal point
    and at least one digit, and an optional exponent (``e`` or ``E``,
    optional sign, at least one digit). Everything else -- including
    the words Python's float() would accept for not-a-number and
    infinity, hexadecimal forms, and digits from other numbering
    systems -- is refused.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    if not text:
        return False
    index = 0
    if text[0] == "+" or text[0] == "-":
        index = 1
    mantissa_digits = 0
    dots = 0
    while index < len(text):
        character = text[index]
        if "0" <= character <= "9":
            mantissa_digits = mantissa_digits + 1
        elif character == ".":
            dots = dots + 1
            if dots > 1:
                return False
        elif character == "e" or character == "E":
            break
        else:
            return False
        index = index + 1
    if mantissa_digits == 0:
        return False
    if index >= len(text):
        return True
    # An exponent: the character at index is 'e' or 'E'.
    index = index + 1
    if index < len(text) and (text[index] == "+" or text[index] == "-"):
        index = index + 1
    return _all_ascii_digits(text[index:])


def _mantissa_has_nonzero_digit(text: str) -> bool:
    """True when the part before any exponent holds a digit from 1 to 9.

    The scan stops at the exponent on purpose: '0e5' is a zero written
    with an exponent, and refusing it would be wrong.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    for character in text:
        if character == "e" or character == "E":
            return False
        if "1" <= character <= "9":
            return True
    return False


# THE MARKS A CELL MAY WRITE BETWEEN ITS THOUSANDS, as the file spells
# them (landing 2b.2, 2026-09-15). The comma was the only one until this
# landing, and a charge written `2 198.92`, `2'198.92` or with a
# no-break space between its groups was read as free text: the column's
# numbers vanished from the description and the twin wrote stand-ins
# where they stood. The right single quotation mark is here because
# typographic exports write `1\u2019234` where a keyboard writes
# `1'234`; the no-break space, the narrow no-break space and the thin
# space U+2009 because a word processor puts them where a person typed a
# space. The thin space arrived with the verification of this landing,
# which measured a salary column grouped with it still read as free
# text with nothing said.
#
# A POINT IS NOT ON THIS LIST, and that is not an omission: a cell
# written `12.345` is read with the point as its decimal point, and a
# point between thousands is read only on a column declared
# `--decimal-comma`, whose cells are translated before any rule reads
# them. The asking stage names the column where the reading could be
# the other one (`asking.why_worth_asking`).
#
# THE GROUPS ARE THREE FIGURES EACH, after a first group of one to
# three, and ONE KIND OF MARK stands in a cell. That is what keeps a
# postcode `123 45`, a telephone number `01 23 45 67 89` and a cell
# mixing two marks out of the numbers. It also keeps out the Indian
# grouping `12,34,567`, whose later groups are two figures: such a
# column is read as text, and that is a stated limit rather than an
# oversight.
#
# A FIRST GROUP MAY BEGIN WITH A ZERO, for every mark alike, because the
# comma always allowed it (`012,345` has read as 12345 since Phase 1).
# Such a cell is written in the padded form and a padded form is never
# grouped, so it withholds the mark from its column.
GROUP_MARKS = (",", " ", "'", "\u2019", "\u00a0", "\u202f", "\u2009")

# EVERY MARK A DESCRIPTION MAY PUBLISH BETWEEN THOUSANDS: none, the seven
# above, and the point a declared decimal comma writes (contract GS1).
PUBLISHED_GROUP_MARKS = (
    "", ",", ".", " ", "'", "\u2019", "\u00a0", "\u202f", "\u2009"
)

# EACH PUBLISHED MARK IN THE WORDS A PAGE USES FOR IT, because four of
# them cannot be seen when printed. One list, read by the summary and by
# the quality report alike, so the two name a mark one way.
GROUP_MARK_WORDS = (
    ("", "no mark"),
    (",", "a comma"),
    (".", "a point"),
    (" ", "a space"),
    ("'", "an apostrophe"),
    ("\u2019", "a right single quotation mark"),
    ("\u00a0", "a no-break space"),
    ("\u202f", "a narrow no-break space"),
    ("\u2009", "a thin space"),
)

# THE MINUS SIGN of the character tables, which typeset exports write
# where a keyboard writes the hyphen-minus. Read as a minus (landing
# 2b.2): before, `\u22126.09` was an affixed number wearing the sign as
# its prefix, and its column published no negative value at all.
MINUS_SIGN = "\u2212"

# HOW A NEGATIVE NUMBER IS WRITTEN, one name per notation the reader
# accepts (landing 2b.2). The hyphen-minus in front; accounting brackets
# around the figures; the minus sign of the character tables in front;
# and the hyphen-minus AFTER the figures, which accounting systems write
# as `1,483.65-`. The first is the default a description publishes.
NEGATIVE_MINUS = "minus"
NEGATIVE_BRACKETS = "brackets"
NEGATIVE_MINUS_SIGN = "minus_sign"
NEGATIVE_TRAILING = "trailing_minus"
NEGATIVE_FORMS = (
    NEGATIVE_MINUS,
    NEGATIVE_BRACKETS,
    NEGATIVE_MINUS_SIGN,
    NEGATIVE_TRAILING,
)

# WHETHER A COLUMN'S WIDE RUNS OF FIGURES ARE THEIR OWN VALUES' TEXT
# (landing 2b.13, plan P4-D90, closing the canonical residual of
# P4-D66.2). Past 2**53 more than one run of figures reads back as one
# binary64, so "a spelling of its own value" stops picking out a single
# text and the canonical question has to be asked of the column rather
# than derived from the number. These three words are the answer, and a
# description carries exactly one of them:
#
# * `none` -- the column wrote no point-free cell at or past 2**53, so
#   there is no such run to ask about;
# * `canonical` -- it wrote some, and FEWER of them than the census
#   floor are anything but the text their own values write;
# * `respelled` -- it wrote some, and at least the census floor of them
#   are not.
#
# The word is a fact about the column's WRITER and never about a cell:
# it names no count, no position and no figure. AND NO ONE CELL MOVES
# IT (plan P4-D140, the final Codex review's first BLOCKER). The first
# version put the line between nought and one, so 800 canonical keys
# published `canonical` and the same column with ONE key respelled
# published `respelled`: a reader who knew the other 799 cells read off
# the last one's spelling from the word alone. The line now stands at
# `census_floor`, where a word moves only when a group moves it.
WIDE_NONE = "none"
WIDE_CANONICAL = "canonical"
WIDE_RESPELLED = "respelled"
WIDE_RUNS = (
    WIDE_NONE,
    WIDE_CANONICAL,
    WIDE_RESPELLED,
)

# THE SMALLEST GROUP A RUN USES WHEN NOBODY ASKS FOR ANOTHER, and the one
# place the number is written (owner, 2026-09-22; plan P4-D316). It is 11,
# the value it held before amendment A-P4-37 and the same number as the
# notice line (`contract.SMALL_GROUP_NOTICE_LINE`), so a run nobody
# lowered names no group of fewer than eleven rows. It lives in this
# module because every module that needs it -- the taxonomy's settings,
# the loader, the reader, the file's written form and the command line
# -- already imports this one and this one imports nothing, so no module
# gains an edge in the import graph by reading it. `--smallest-group`
# below it stays legal and keeps its lowered-floor alarm.
DEFAULT_SMALL_CELL_FLOOR = 11

# THE POPULATION FLOOR, AND THE LINE A NOTICE IS GIVEN UNDER (plan
# P4-D341). A table whose population is under `POPULATION_FLOOR` is
# refused by `synthtwin profile` and nothing is written; one from there
# up to `POPULATION_NOTICE_LINE` less one is described, with a notice
# on the screen and on every page the run writes. The population is
# counted in ROWS THAT HOLD A VALUE where no declared identifier
# repeats, and in PEOPLE where one does (`taxonomy.people_in`). A row
# every cell of which the run reads as "no value" is counted nowhere:
# the rows a reader returns are a property of the file, and what a
# description's counts are counts over is the rows that hold something.
# WHAT THE RUN READS AS "no value" is every pass that decides it, not
# the spellings alone (review of stage 3, floor item 3).
#
# THE TWO NUMBERS ARE A COMMAND'S RULE AND NOT A DOCUMENT'S. Nothing
# in a description carries them, `build_document` never asks them, and
# the loader and `validate` never apply them: a library caller still
# describes five rows and the validator still re-describes a fifty-row
# file it was pointed at. THAT IS THE WHOLE OF WHAT SURVIVES, and a
# description written by an EARLIER BUILD does not: the settings block
# gained a required key on this landing (`person_columns`, contract
# rule C6-20, all twenty-three keys required), so the loader refuses a
# v6 description made before it and says which entry is missing. That
# break is sanctioned by amendment A-P4-41, which extends version 6 in
# place until the first release; the description has to be made again.
# They live in this module for the reason the floor above does --
# every module that names them already imports this one, and this one
# imports nothing.
POPULATION_FLOOR = 100
POPULATION_NOTICE_LINE = 1000

# THE TABLE FLOOR (the owner, 2026-10-22: "we don't make twins of small
# tables"; plan P4-D425, a dated amendment of P4-D341). `synthtwin
# profile` refuses, writing nothing, a table with fewer than
# `TABLE_ROW_FLOOR` rows that hold a value, and a table in which a
# declared or answered person column REPEATS (one person, several rows)
# but fewer than `TABLE_PEOPLE_FLOOR` people appear. Rows are counted
# as the population above is (`taxonomy.people_in`), and people as it
# counts them with one person's spellings merged (`subject_key`, as the
# description counts people; `taxonomy.population_and_rows_census`).
#
# THE REASON, the owner's policy: a count is published only when it
# covers at least the run's smallest group (`DEFAULT_SMALL_CELL_FLOOR`,
# 11, or more if raised with --smallest-group), in people where a
# column names the person and in rows where none does; the fewer rows
# or people a table has, the more of its counts fall under that and are
# pooled or withheld, so an analysis run on the twin stands less well on
# the real table, and small groups are where a published fact can point
# to one person. The owner chose the two numbers: the work goes to twins whose
# code runs on the original and whose statistics stand.
#
# AND WHAT BECOMES OF THE TWO NUMBERS ABOVE. They stay, byte for byte,
# and a run applies them only where the table floor is off -- which no
# command line can ask for: `cli.main`'s internal `small_tables_refused`
# parameter, used by the suite's helpers and the measurement drivers so
# the small-table checks keep running. On the command a person types,
# every table the notice line would mark is refused instead, because
# the notice line is not above either floor (`POPULATION_NOTICE_LINE <=
# TABLE_PEOPLE_FLOOR <= TABLE_ROW_FLOOR`, asserted by
# tests/test_table_floor.py): no table the floor accepts gets the notice.
TABLE_ROW_FLOOR = 20000
TABLE_PEOPLE_FLOOR = 1000


def census_floor(floor: int) -> int:
    """The smallest count a spelling census publishes: two, or the floor.

    NEVER ONE, WHATEVER THE SETTINGS FLOOR (owner twin definition,
    clause 3; plan P4-D65.1). A published count of one names an
    individual outright, and the settings floor may still be one where
    the library is called directly or through the internal setting the
    tests use; `--smallest-group` never lowers it (plan P4-D426).

    ONE STATEMENT OF THE RULE, read by the producer, the loader and the
    checker alike (plan P4-D140). It lives in this module because it is
    the one all three import.

    Guarantees: accepts the settings floor; returns two or the floor,
    whichever is larger. Determinism: a fixed function of the floor.
    Raises nothing. No I/O of any kind.
    """
    if floor > 2:
        return floor
    return 2


def census_nameable(
    counts: "list[int]", populations: "list[int]", floor: int
) -> bool:
    """Whether a census may print these counts: THE DISCLOSURE RULE, once.

    Written once for every spelling census landings 2b.2 and 2b.7 added
    (plan P4-D140, closing the final Codex review's grouping BLOCKER),
    so no census states its own version and drifts from the others. The
    four censuses of how a column's dates were written ask it too (plan
    P4-D131, through `disclosed_census` and the loader's D17 to D20),
    and so does the letter-case and layout census of the label roles
    wherever it asks whether a reading names one row.
    It says two things, and a census that fails either prints no count:

    1. EVERY COUNT NAMES A GROUP. Each count it would print -- a named
       convention and a pooled remainder alike -- reaches
       `census_floor`, so none of them is one.
    2. SO DOES EVERY COMPLEMENT A READER CAN TAKE. For each population
       handed in -- the cells a reader can subtract the printed total
       from, such as the cells written with a point, the cells that
       could be grouped, or every number of the column -- what is left
       once the printed counts are taken off is either nought or
       reaches `census_floor` too. Measured without this clause: 1,200
       grouped prices at a floor of eleven, one of them rewritten bare,
       published `{",": 1199}` beside a row count of 1,200, and the one
       ungrouped cell was read off by subtraction.

    NOUGHT LEFT OVER IS ALLOWED, and that is a decision rather than an
    oversight: it says every such cell was written one way, which is a
    fact about the column's writer. What a census that cannot speak
    publishes instead is the census's own decision, and each one states
    it; none of them may publish a state a reader can tell from the
    state nought reaches, where the category is implied.

    Guarantees: accepts the counts that would be printed, the
    populations a reader can subtract them from and the settings floor;
    returns a bool. Determinism: a fixed function of the three. Raises
    nothing. No I/O of any kind.
    """
    least = census_floor(floor)
    total = 0
    for count in counts:
        if count < least:
            return False
        total = total + count
    for population in populations:
        rest = population - total
        if rest != 0 and rest < least:
            return False
    return True


def width_census_breaches(
    styles: "dict[str, int]",
    padded: "dict[str, int]",
    fields: "dict[str, int]",
    floor: int,
) -> "tuple[bool, list[str]]":
    """Where the width censuses let a reader subtract a count too small to name.

    THE DISCLOSURE RULE OF `census_nameable`, ASKED OF THE SIBLING
    CENSUSES A READER SUBTRACTS FROM EACH OTHER (plan P4-D148, the repair
    pass of the final Codex review). Each width census floors its own
    counts, and that is not enough: two published counts can each be a
    group while their difference is one person. Measured at a floor of
    eleven, both on the tool as the review found it and after P4-D145:

    1. THE PLUS ROUTE. `pad_widths` counts every `leading_zero` cell and
       every plus-signed padded one, and `numeric_styles` names the
       `leading_zero` count, so the census's total less that count is
       the number of plus-signed padded cells, and the `leading_plus`
       count less THAT is the plus-signed cells with no pad. 800 padded
       keys, fifty `+k` and one `+00123` published `pad_widths {"5":
       801}` beside `leading_zero: 800`.
    2. THE WIDTH ROUTE. At a width both censuses name, `field_widths`
       less `pad_widths` is the number of cells written at that width
       with no pad. 800 padded five-figure codes beside one `12345`
       published `field_widths {"5": 801}` beside `pad_widths {"5":
       800}`. Where `pad_widths` pools and `field_widths` does not, and
       exactly one field width of two figures or more is left that the
       padded census does not name, the pool is at that width and is
       subtracted there too.

    Each difference is nought or reaches `census_floor`. A pooled
    remainder of a width census is a mixture of widths no reader can
    take apart, and is not a count this rule asks about.

    AT EVERY FLOOR, A FLOOR OF ONE INCLUDED (plan P4-D221; stage 2
    closed by the owner rulings of 2026-09-17). This rule was not asked at
    a settings floor of one, where the width censuses named counts of one
    outright and invariant S13 forbade the pool its remedy needs. The
    censuses now name no count below `census_floor`, whose line is two
    there, and their pools stand at a floor of one
    (`canonical.POOLED_AT_ANY_FLOOR`), so a difference of one is refused
    at every floor. The plus route also subtracts from the forms map's
    pool where `leading_plus` is held back in it.

    Guarantees: accepts the forms map, the two width censuses and the
    settings floor, as published; returns whether the plus route breaks
    the rule and the field widths, in ascending key order, at which the
    width route does. Determinism: a fixed function of the four. Raises
    nothing. No I/O of any kind.
    """
    least = census_floor(floor)
    pool = MISSING_WITHHELD
    total = 0
    for width in padded:
        total = total + padded[width]
    plus_broken = False
    plus_cells = -1
    if STYLE_LEADING_ZERO in styles:
        plus_cells = total - styles[STYLE_LEADING_ZERO]
    elif pool not in styles:
        plus_cells = total
    if plus_cells > 0:
        rest: "list[int]" = []
        if STYLE_LEADING_PLUS in styles:
            rest = [styles[STYLE_LEADING_PLUS]]
        elif pool in styles:
            rest = [styles[pool]]
        plus_broken = not census_nameable([plus_cells], rest, floor)
    named: "list[int]" = []
    for width in fields:
        if width != pool:
            named += [int(width)]
    unnamed: "list[str]" = []
    for figures in sorted(named):
        width = f"{figures}"
        if width not in padded and figures >= 2:
            unnamed += [width]
    broken: "list[str]" = []
    for figures in sorted(named):
        width = f"{figures}"
        known = padded[width] if width in padded else 0
        if pool in padded and pool not in fields and unnamed == [width]:
            known = known + padded[pool]
        if known < 1:
            continue
        rest_cells = fields[width] - known
        if rest_cells != 0 and rest_cells < least:
            broken += [width]
    return plus_broken, broken



# THE FIRST WHOLE NUMBER BINARY64 CANNOT KEEP EVERY FIGURE OF. Below it
# a whole number is held exactly and one run of figures reads back as
# it; at it and past it the spacing reaches two and neighbouring runs
# collapse onto one value. Written out rather than computed so that the
# reader, the loader and the checker all read one number.
WIDE_RUN_FLOOR = 9007199254740992.0


def is_a_wide_run(text: str, value: float) -> bool:
    """Whether one cell is a bare run of figures past what binary64 keeps.

    The class the canonical question is asked of, and the same class
    `validation._wears_a_whole_number_text` admits: a point-free run of
    base-ten figures, with or without a leading sign, whose value is at
    or past `WIDE_RUN_FLOOR` in either direction.

    ASKED OF THE CORE, for the reason `fraction_width` and `pad_width`
    are (landing 2b.13's repair pass, plan P4-D91). This rule read the
    RAW text when it arrived, while the form it is filed beside came off
    `number_core` and the checker's own class test came off the trimmed,
    minus-first cell -- so a cell wearing accounting brackets, the minus
    sign of the character tables, a surrounding space or a thousands
    mark was one class to the producer and another to the checker. Two
    defects came out of that one split, both measured through the real
    command line at 800 rows and floor eleven, on two seeds each:

    * ONE cell of eight hundred given a leading space and respelled made
      a REAL table fail its own description at exit 3 on
      `styles.canonical.wide`, while its twin passed -- the very false
      accusation plan P4-D66.2 exists to end. A column of bracketed
      negatives respelled on the bracketed half did the same, 388 and
      392 cells moved;
    * a column of 800 wide runs written with thousands marks, or with a
      leading space on every cell, published `none` -- a false statement
      about the file -- and the respelling this fact exists to catch
      went unseen on all 800.

    One core for every reader of a cell's form is the rule those two
    broke, and it is the rule `number_core`'s own docstring states.

    Guarantees: accepts a written cell and the value it read back as;
    returns whether it is one of that class. Determinism: a fixed
    function of the two. Raises TypeError if handed anything that is not
    a string instance, through `number_core`. No I/O of any kind.
    """
    digits = number_core(text)
    if digits[:1] == "-" or digits[:1] == "+":
        digits = digits[1:]
    if not digits:
        return False
    for character in digits:
        if character < "0" or character > "9":
            return False
    return value <= -WIDE_RUN_FLOOR or value >= WIDE_RUN_FLOOR


def wide_run_figures(value: float) -> str:
    """The figures the value itself writes, without its sign.

    The canonical point-free text of method G6.2 read for one value:
    past `WIDE_RUN_FLOOR` every binary64 is a whole number, so the exact
    integer is the value and `int` loses nothing taking it.
    """
    whole = int(value)
    if whole < 0:
        whole = -whole
    return f"{whole}"


def _minus_written_first(body: str) -> str:
    """The text with a minus sign or a trailing minus written in front.

    Two notations for "negative" are rewritten as the hyphen-minus in
    front, which is the only one every rule below reads: `\u22125` and
    `5-` both become `-5`. A trailing minus is taken only where nothing
    else signs the text, so `-5-` and `+5-` stay what they were -- text
    this reader refuses -- and a lone `-` is not a sign of anything.
    Everything else comes back unchanged.
    """
    if not isinstance(body, str):
        raise TypeError(_NOT_TEXT)
    if body[:1] == MINUS_SIGN:
        return "-" + body[1:]
    if (
        len(body) > 1
        and body[len(body) - 1 : len(body)] == "-"
        and body[:1] != "-"
        and body[:1] != "+"
        and _written_as_an_amount(body)
    ):
        return "-" + body[: len(body) - 1]
    return body


def _written_as_an_amount(body: str) -> bool:
    """Whether figures carry a decimal point.

    THE TRAILING MINUS IS READ ONLY ON AN AMOUNT (landing 2b.2).
    Accounting systems write `1,483.65-` and `12.50-`; a grade or a code
    writes `3-`, and nothing in one such cell tells the two apart. So a
    hyphen-minus after the figures is read as a minus only where the
    figures carry a decimal point, and `3-` stays text.

    NOT A THOUSANDS MARK, and it was one until the verification of this
    landing. A ledger of whole amounts writes `1,234-` beside `500-`:
    read on a mark, the first was a negative number and the second text,
    so one column split into two classes by the size of each value, and
    its twin wrote a different count of numbers on 1 seed of 6. A point
    is a fact of the column's form -- a column of amounts written with
    cents writes one on every cell -- while a mark is a fact of a value's
    size. A whole amount's minus after its figures is kept as text in
    every cell alike, and contract NF57 names it.
    """
    for character in body:
        if character == ".":
            return True
    return False


def _groups_marked(head: str) -> str:
    """The one mark grouping ``head``'s figures, or "" where none is valid.

    ``head`` is a whole part with no sign, no point and no exponent. The
    answer is a mark of `GROUP_MARKS` only where exactly one kind of mark
    stands in it and the figures read as thousands groups around it.
    """
    seen = ""
    for character in head:
        if character in GROUP_MARKS and character not in seen:
            seen = seen + character
    if len(seen) != 1:
        return ""
    if not _groups_by_threes(head, seen):
        return ""
    return seen


def _without_group_separators(text: str) -> "str | None":
    """Remove valid thousands separators, or return None if they are not.

    A mark of `GROUP_MARKS` is accepted only where a thousands separator
    can appear: the part before the decimal point must read as groups of
    exactly three digits after a first group of one to three digits,
    with ONE kind of mark between them. '1,234,567.89' and '1 234 567.89'
    become '1234567.89'; '1,23', '12,3456', '123 45' and '1,234 567' are
    refused, because accepting them would turn a mistyped value, a
    postcode or a mixed spelling into a plausible number. A mark after
    the point is refused the same way.

    AN EXPONENT IS TAKEN OFF FIRST, and it was not until 2026-08-26
    (residual R-P4-32). `1,001e2` is admitted by the documented grammar
    -- valid group separators, an optional exponent -- and `1,001` and
    `1001e2` are both read as numbers, but the pair together was not:
    with no point, everything after the last comma was taken as a
    group, `001e2` is not three figures, and the cell was not a number
    at all. The affix rule could then claim the column and publish a
    mean over the mantissas. The exponent is split off before the
    groups are counted and put back after.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    marked = False
    for character in text:
        if character in GROUP_MARKS:
            marked = True
    if not marked:
        return text
    sign = ""
    body = text
    if text[0] == "+" or text[0] == "-":
        sign = text[0]
        body = text[1:]
    # The exponent, if this cell carries one, kept aside while the
    # groups are counted. Only a well-formed one is taken: figures,
    # after an optional sign, after a single `e` or `E`. Anything else
    # stays in the body and is refused by the group rule as before.
    exponent = ""
    for marker in ("e", "E"):
        # The LAST place the marker stands, found by walking rather than
        # by `rfind`: the offline audit clears an enumerated set of
        # string methods and `rfind` is not in it.
        at = -1
        seat = 0
        while seat < len(body):
            if body[seat] == marker:
                at = seat
            seat = seat + 1
        if at <= 0:
            continue
        after = body[at + 1 :]
        digits = after
        if digits and (digits[0] == "+" or digits[0] == "-"):
            digits = digits[1:]
        if digits and _all_ascii_digits(digits):
            exponent = body[at:]
            body = body[:at]
        break
    point = body.find(".")
    if point < 0:
        head = body
        tail = ""
    else:
        head = body[:point]
        tail = body[point:]
    for character in tail:
        if character in GROUP_MARKS:
            return None
    mark = _groups_marked(head)
    if not mark:
        return None
    joined = ""
    for character in head:
        if character != mark:
            joined = joined + character
    return sign + joined + tail + exponent


def number_core(text: str) -> str:
    """One numeric cell reduced to the figures every form rule reads.

    Surrounding spaces come off; a matching pair of accounting brackets
    is unwrapped and trimmed again and read as a minus in front; a minus
    sign or a trailing minus is written as the hyphen-minus in front;
    and every mark of `GROUP_MARKS` is dropped. `(1,234.50)`,
    `1 234.50-` and `\u22121'234.50` all come back `-1234.50`, and
    `+1 234.5` comes back `+1234.5`.

    ONE CORE FOR EVERY READER OF A CELL'S FORM (landing 2b.2). The form
    ladder, the fraction and padding widths and the whole-figure count
    each stripped the comma and the brackets for themselves; a reader
    that learned the new marks or the new signs while its neighbour did
    not would count one cell in two forms, which is the defect class
    `fraction_width`'s docstring names.

    Guarantees: accepts any text; returns text. Sensible only for a cell
    that reads as a number; any other text comes back with the same
    rewriting applied and means nothing. Determinism: a fixed function
    of the text. Raises TypeError if handed anything that is not a
    string instance, through `trimmed`. No I/O of any kind.
    """
    body = trimmed(text)
    bracketed = False
    if body[:1] == "(" and body[len(body) - 1 : len(body)] == ")":
        bracketed = True
        body = trimmed(body[1 : len(body) - 1])
    body = _minus_written_first(body)
    core = ""
    for character in body:
        if character not in GROUP_MARKS:
            core = core + character
    if bracketed and core[:1] != "-" and core[:1] != "+":
        core = "-" + core
    return core


def thousands_mark(text: str) -> str:
    """The mark this cell writes between its thousands, or "" for none.

    A mark of `GROUP_MARKS`, answered only where the cell's whole part
    reads as thousands groups around ONE kind of mark -- the same rule
    `_without_group_separators` reads a number by, asked of a cell that
    may carry brackets, any accepted sign and an exponent. `2 198.92`
    answers a space, `(1,234.50)` a comma, `1234.50` and `123 45` the
    empty string.

    Guarantees: accepts any text; returns "" or one mark of
    `GROUP_MARKS`. Determinism: a fixed function of the text. Raises
    TypeError if handed anything that is not a string instance. Boundary:
    no figure of the cell travels out through it. No I/O of any kind.
    """
    body = trimmed(text)
    if body[:1] == "(" and body[len(body) - 1 : len(body)] == ")":
        body = trimmed(body[1 : len(body) - 1])
    body = _minus_written_first(body)
    if body[:1] == "+" or body[:1] == "-":
        body = body[1:]
    cut = len(body)
    for place in range(len(body)):
        if body[place] == "." or body[place] == "e" or body[place] == "E":
            cut = place
            break
    for character in body[cut:]:
        if character in GROUP_MARKS:
            return ""
    return _groups_marked(body[:cut])


def negative_notation(text: str) -> str:
    """How one cell that reads as a negative number wrote its sign.

    One of `NEGATIVE_FORMS`: brackets around the figures, the minus sign
    of the character tables in front, a hyphen-minus after the figures,
    or the hyphen-minus in front. Asked only of a cell the reader has
    classified as a negative number; a cell written any other way
    answers `NEGATIVE_MINUS`, which is what a reader who learned none of
    the other three would have taken it for.

    Guarantees: accepts any text; returns one of the four names.
    Determinism: a fixed function of the text. Raises TypeError if
    handed anything that is not a string instance. Boundary: the answer
    is a word of this module's own vocabulary. No I/O of any kind.
    """
    body = trimmed(text)
    if body[:1] == "(" and body[len(body) - 1 : len(body)] == ")":
        return NEGATIVE_BRACKETS
    if body[:1] == MINUS_SIGN:
        return NEGATIVE_MINUS_SIGN
    if _minus_written_first(body) != body:
        return NEGATIVE_TRAILING
    return NEGATIVE_MINUS


def with_negative_notation(text: str, form: str) -> str:
    """A number written with a hyphen-minus in front, in ``form`` instead.

    A TRAILING MINUS IS WRITTEN ONLY WHERE IT READS BACK AS ONE: a figure
    field carrying no point keeps its hyphen-minus in front, because
    `12-` and `1,234-` are not read as numbers (`_written_as_an_amount`)
    and writing either would change the cell's class.

    The write rule of `negative_form`: `-1,234.50` becomes `(1,234.50)`,
    `\u22121,234.50` or `1,234.50-`. Text that does not begin with a
    hyphen-minus -- a positive value, a zero, a stand-in -- comes back
    unchanged, and so does every text under `NEGATIVE_MINUS`. Brackets
    never hold a sign, so a written negative can never be mistaken for
    the contradictory-notation stand-in `(-5)`.

    Guarantees: accepts a written number and one of `NEGATIVE_FORMS`;
    returns text. Determinism: a fixed function of the two. Raises
    TypeError if handed anything that is not a string instance. No I/O.
    """
    if not isinstance(text, str) or not isinstance(form, str):
        raise TypeError(_NOT_TEXT)
    if text[:1] != "-":
        return text
    body = text[1:]
    if form == NEGATIVE_BRACKETS:
        return "(" + body + ")"
    if form == NEGATIVE_MINUS_SIGN:
        return MINUS_SIGN + body
    if form == NEGATIVE_TRAILING:
        if not _written_as_an_amount(body):
            return text
        return body + "-"
    return text


# The longest cell a shape form is taken of. A form is a fact about the
# WRITING of a value, and on a short cell it is a fact about a code; on
# a long one it would start to be a fact about a sentence -- word
# lengths, where the commas fall -- which is a different thing to
# publish and is not what the form is for.
SHAPE_FORM_LIMIT = 24

# THE ONLY CHARACTERS A FORM MAY CARRY BESIDE THE TWO PLACEHOLDERS,
# and the list
# is CLOSED and belongs to this tool (plan P4-D18, review round 1). A
# cell holding a character the list omits has no form: a space, or a
# mark no coding scheme uses.
#
# WHY A CLOSED LIST RATHER THAN "EVERY OTHER CHARACTER STANDS". Because
# the guarantee this census rests on is that a key carries no fragment
# of anybody's value, and "replace the ASCII letters and figures" does
# not give it: a column of Japanese clinical text published a key still
# holding the words themselves, since no ASCII rule reached them. That
# is a leak in the one field these roles have for saying what their
# values look like. A closed list is checkable -- a key holds `9`, `A`
# and marks from this string, or it is refused -- and what it costs is
# a form for cells nobody was going to read as codes anyway.
#
# THE SPACE IS EXCLUDED ON ITS OWN GROUND, not as an oversight. Two
# hundred and forty different short sentences written to one template
# all share the form `AAAAA, AAAA!`, and that names every word's
# length, where the spaces fall and where the punctuation falls -- a
# fact about a sentence, which is what the length limit was already
# there to keep out. Without a space, the cells that share a form are
# the cells written to a scheme.
# ...AND `=` SINCE LANE CODES-1 (plan P4-D439, the stand-ins page ZS.2):
# a Gleason score `3+4=7` wears a form, where before a held-back one was
# written `group-N`. THE PAGE'S OTHER FOUR, `|`, `;`, `^` and `~`, WAIT FOR
# LANE LISTS, as the lane's spec makes them wait for a reading of lists
# that is safe beside them: until a column of lists is read as lists, a
# column of record numbers listed with one of them, held by its open
# question (plan P4-D424), wore forms its twin filled with made-up keys,
# and at 600 rows one came out equal to a real key, `R100000`, with each
# of the four (the comma, a mark from the start, does the same).
SHAPE_MARKS = "-./_:#*()[]+,="

# THE MARK LANE CODES-1 ADDED (plan P4-D439): a description written before
# it carries no form for a spelling holding it (`level_unshaped_before_gaps`),
# and no cell OPENING with it has a form, since no made-up value may open
# with a formula's leader (method G9.1; Codex's review of the lane's first
# repair, items 5 and 7).
SHAPE_MARK_SINCE_CODES = "="

# THE TWO PLACEHOLDERS, AND WHY THEY ARE NOT `9` AND `A` (review round
# 2 finding 1). They were, and they read beautifully, and they were
# wrong: a form built from `9`, `A` and marks is a string a CELL can
# also be spelled with, so a form could BE a value. Every form of
# length one to three over that alphabet -- all 1230 of them -- was its
# own form. `A99` is a real diagnosis code, so a column holding three
# patients coded `A99` had that code held back by the floor and
# published straight back as a census key.
#
# THE PROPERTY THESE TWO BUY, and it holds without looking at any data.
# A form carries at least one placeholder, because a form needs two of
# the three kinds and two of the three ARE the placeholders. A cell
# that HAS a form carries only letters, digits and marks. Neither
# placeholder is any of those. So NO CELL THAT HAS A FORM CAN BE
# SPELLED THE SAME AS ANY FORM -- in any column, in any table.
#
# Both are already outside `SHAPE_MARKS`, so no cell loses a form it
# had before: the only thing that changes is how a key is spelled.
# `%` and `@` are what a number-format language calls a digit and a
# text placeholder, so the pair is not invented here. The cost is
# read-ability -- `@%%.%` is not `A99.9` -- and it is paid in prose,
# in the sentence the report prints beside every form it names.
SHAPE_DIGIT = "%"
SHAPE_LETTER = "@"
# THE THIRD PLACEHOLDER, AND IT IS A CENSUS KEY'S ALONE (landing 2b.18
# part 2, plan P4-D121, audit LTM-6). `shape_form` never writes it: the
# form of a cell stays blind to case, so no level, no variant and no
# per-level count moves. What writes it is the census, and only for the
# cells of one form whose every letter was lower case, where enough of
# them share that form to be named on their own (C6-31a). A column of
# `e9z-1i1` published `@%@-%@%` and its twin came back `Y6O-7P3` on
# every row, so a case-sensitive pattern matched 800 real cells and 0
# twin cells while both files passed. `&` is outside the letters, the
# figures and `SHAPE_MARKS`, so no cell that has a form can be spelled
# like a key carrying it, which is the property the other two buy.
SHAPE_LOWER = "&"

# THE ONE GAP A FORM MAY HOLD, AND ONLY BEFORE A CLOCK'S MARKER (lane L2,
# plan P4-D392, contract C6-31a). The space stays excluded on its own
# ground (above), with one exception that is no sentence: a clock time
# written with ONE space or ONE narrow no-break space U+202F between its
# figures and a meridiem marker -- `9:15 AM`, `08:15:30.123 AM`, and
# `9:15\u202fAM` as Excel's and macOS's exports write it. Before this, such
# a cell had no form, so a column of them beside rare words published
# none and its twin wrote 0 of its 969 clock cells in their shape where
# `9:15AM` kept 969. The gap stands as itself in the form (`%:%% @@`,
# `%:%%\u202f@@`), because the twin writes every value as the source
# wrote it. Admitted only where the cell holds no other space, the text
# after the gap is one of the eight marker words, and the text before it
# is a clock: an hour of one or two figures, a colon and two figures,
# optionally a colon and two more and then optionally a point and a
# fraction of the second: so every form holding a gap is a clock's form,
# which G8.3's clock supply fills with times (method G9.5). A key of such
# a form carries the marker as `@@` or `@.@.` -- or, lower case, `&&` or
# `&.&.` -- and so names no marker word.
SHAPE_GAPS = (" ", "\u202f")
_SHAPE_MERIDIEM_WORDS = ("AM", "PM", "am", "pm", "A.M.", "P.M.", "a.m.", "p.m.")
_SHAPE_MERIDIEM_KEYS = ("@@", "&&", "@.@.", "&.&.")

# A STAMP'S ONE SPACE BETWEEN ITS DATE AND ITS CLOCK (lane L3, plan
# P4-D393, contract C6-31a). An EHR export writes a date and a time of
# day in one cell -- `2024-01-05 9:15 AM`, `01/05/2024 09:15`,
# `1/5/2024 9:15:30\u202fPM` -- and a column of them beside a few words
# (`pending`, `unknown`) is read as text. Each such cell holds the space
# between its date and its clock, which no form took, so the column
# published no form and its twin wrote 0 of its 969 stamps in their
# shape. A form now holds that one plain space where the text before it
# is a date written in figures (below) and the text after it a clock
# (`_is_a_clock_body_form`), followed by nothing, by a marker written
# straight on (two letters, or two letters each before a point:
# `9:15AM`, `9:15a.m.`), or by the one gap before a marker word lane L2
# admitted. The date and the clock may instead be parted by one letter
# (`T`, as ISO writes it), which a form already took; there only the gap
# before the marker and the longer limit are new. A date written in
# figures is three runs of figures parted twice by one mark, a hyphen, a
# slash or a point: a year of four first and then a month and a day of
# one or two figures each (ISO `2024-01-05`, `2024/01/05`), or a month
# and a day of one or two figures each first and a year of four or two
# last (`01/05/2024`, `1/5/2024`, REDCap's `05-01-2024`, `05.01.2024`,
# `1/5/24`). Measured on lane L2's battery of 220 tables (P4-D393), the
# year-first hyphen and the year-last slash alone moved 15 tables and
# this rule 20, every one of them stamps beside rare words. A stamp may
# run to `STAMP_FORM_LIMIT` characters, so seconds, a fraction and a
# marker fit (`01/05/2024 09:15:30.1234567 a.m.` is 32).
_STAMP_DATE_FORMS = tuple(
    first + mark + second + mark + third
    for mark in ("-", "/", ".")
    for first, second, third in (
        ("%%%%", "%", "%"),
        ("%%%%", "%", "%%"),
        ("%%%%", "%%", "%"),
        ("%%%%", "%%", "%%"),
        ("%", "%", "%%%%"),
        ("%", "%%", "%%%%"),
        ("%%", "%", "%%%%"),
        ("%%", "%%", "%%%%"),
        ("%", "%", "%%"),
        ("%", "%%", "%%"),
        ("%%", "%", "%%"),
        ("%%", "%%", "%%"),
    )
)
STAMP_FORM_LIMIT = 32
# What parts a stamp's date from its clock in its form: one plain space,
# or one letter (`T`) written as either letter placeholder.
_STAMP_PARTINGS = (" ", SHAPE_LETTER, SHAPE_LOWER)
# A ZONE WRITTEN STRAIGHT ON AFTER A YEAR-FIRST STAMP'S CLOCK (skeptic 2 of
# lane L3, item 2): FHIR's `instant` and `dateTime` and JavaScript's
# `toISOString` write `2024-01-05T09:15:30Z` and `2024-01-05T09:15:30.123Z`,
# PostgreSQL's text output writes `2024-01-05 09:15:30+00`, and RFC 3339
# writes `2024-01-05T09:15-05:00`. After the clock of a stamp whose date is
# a year of four first, one letter placeholder (`Z`) or a sign and an
# offset of two figures, four figures, or two, a colon and two may stand;
# a stamp of a year-last date takes neither, as no export writes one so.
_STAMP_OFFSET_FORMS = tuple(
    sign + body for sign in ("+", "-") for body in ("%%", "%%%%", "%%:%%")
)


def _is_a_digit(character: str) -> bool:
    """Whether one character is a figure `0` to `9`.

    THE RANGE IS FIXED HERE AND NOT ASKED OF THE INTERPRETER (review
    round 2 finding 14). It was `str.isdigit`, which answers out of the
    Unicode database the running Python carries -- and this package
    supports five of them. U+16AC0 TANGSA DIGIT ZERO is a digit on
    3.11 and not on 3.10; U+1E4D0 NAG MUNDARI LETTER O is a letter on
    3.12 and not on 3.11; U+10D50 GARAY CAPITAL A is a letter on 3.14
    and not on 3.13. So the same table produced a different census, a
    different profile and a different twin on two supported
    interpreters -- and, measured, a twin built on one and validated on
    another was reported as MISSING two exact counts it in fact held.

    A cell holding any character outside these ranges has no form at
    all, which is the `else` branch of `shape_form`. That costs a
    column of non-ASCII codes its census -- and it was going to lose it
    anyway, because a twin can only write the alphabets G9.1 gives it
    and none of them holds a letter outside ASCII, so the band check
    refuses every spelling of such a form. What is bought is a census
    that says the same thing on every interpreter this package runs on.
    """
    if not isinstance(character, str):
        raise TypeError(_NOT_TEXT)
    return "0" <= character <= "9"


def _is_a_letter(character: str) -> bool:
    """Whether one character is a letter `a` to `z` or `A` to `Z`.

    The range is fixed here for the reason `_is_a_digit` gives: a
    census that asks the interpreter what a letter is answers
    differently on different supported interpreters.
    """
    if not isinstance(character, str):
        raise TypeError(_NOT_TEXT)
    return ("a" <= character <= "z") or ("A" <= character <= "Z")


def _is_a_clock_body_form(head: str) -> bool:
    """Whether a run of `%`, `:` and `.` is a clock's figures (P4-D392).

    `%:%%` or `%%:%%`, optionally `:%%` after, and after the seconds
    optionally a point and one figure or more: the bodies G8.3's clock
    supply writes (`generation._clock_shape`). Raises nothing.
    """
    digit = SHAPE_DIGIT
    body = head
    cut = len(body)
    while cut > 0 and body[cut - 1 : cut] == digit:
        cut = cut - 1
    places = 0
    if cut < len(body) and body[cut - 1 : cut] == ".":
        places = len(body) - cut
        body = body[: cut - 1]
    minutes = (digit + ":" + digit + digit, digit + digit + ":" + digit + digit)
    seconds = (
        digit + ":" + digit + digit + ":" + digit + digit,
        digit + digit + ":" + digit + digit + ":" + digit + digit,
    )
    if body in seconds:
        return True
    return body in minutes and not places


def _clock_head_form(head: str) -> str:
    """The figures and marks of a clock written before its gap, or "".

    Every figure becomes `SHAPE_DIGIT` and a colon or a point stands;
    anything else -- a letter, another mark, a placeholder -- answers "".
    """
    built = ""
    for character in head:
        if _is_a_digit(character):
            built = built + SHAPE_DIGIT
        elif character == ":" or character == ".":
            built = built + character
        else:
            return ""
    return built


def meridiem_gap_at(text: str) -> int:
    """Where the one gap a form may hold sits in a cell, or -1 (P4-D392).

    The place of the one space or U+202F (`SHAPE_GAPS`) of a cell that is
    a clock's figures, that gap and a meridiem marker word -- `9:15 AM`,
    `08:15:30.123 p.m.` -- and -1 for every other cell, a cell with no
    gap and a cell with two among them. Four searches of the cell and
    one read of its clock, at most `SHAPE_FORM_LIMIT` characters each, so
    a census of a million cells costs a million such scans.

    AND THE SAME GAP AFTER A STAMP'S CLOCK (lane L3, plan P4-D393): where
    the cell is a stamp (`stamp_gap_at`), its date and its clock parted
    by one space or one letter, the place of the gap before its marker
    word -- `2024-01-05 9:15 AM` answers 15 -- read in one more pass of
    at most `STAMP_FORM_LIMIT` characters. Raises TypeError if handed
    anything that is not a string instance. No I/O of any kind.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    place = _clock_meridiem_gap_at(text)
    if place >= 0:
        return place
    stamp = _stamp_cell_gaps(text)
    return -1 if stamp is None else stamp[1]


def _clock_meridiem_gap_at(text: str) -> int:
    """`meridiem_gap_at` of a clock alone, as lane L2 wrote it (P4-D392).

    Raises TypeError if handed anything that is not a string instance.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    space = text.find(" ")
    narrow = text.find("\u202f")
    if space >= 0 and narrow >= 0:
        return -1
    if space >= 0 and text.count(" ") != 1:
        return -1
    if narrow >= 0 and text.count("\u202f") != 1:
        return -1
    place = space if space >= 0 else narrow
    if place < 0:
        return -1
    if text[place + 1 :] not in _SHAPE_MERIDIEM_WORDS:
        return -1
    head = _clock_head_form(text[:place])
    if not head or not _is_a_clock_body_form(head):
        return -1
    return place


def _key_gap_at(name: str) -> int:
    """Where the one gap of a census key sits, or -1 (P4-D392).

    The key twin of `meridiem_gap_at`: a clock body of `%`, `:` and `.`,
    one gap, and a marker key `@@`, `&&`, `@.@.` or `&.&.`.
    """
    place = _clock_key_gap_at(name)
    if place >= 0:
        return place
    # The gap after a stamp's clock (lane L3, plan P4-D393).
    stamp = _stamp_gaps_in(name)
    return -1 if stamp is None else stamp[1]


def whole_number_grain(values: "list[int]", held_back: int = 0) -> int:
    """The power of ten, ten or more, every one of some whole numbers is a multiple of; 1 otherwise (P4-D439).

    UB-04 REVENUE CODES END IN NOUGHT, and so does every one a column of
    them publishes. Where two or more DIFFERENT whole numbers are given,
    the largest power of ten from ten up dividing every one of them; 1
    where there are fewer or none divides them all. The generator walks
    and places its made-up numbers on this grain and the validator draws
    the pooled mean's window on it (lane CODES-1's rule A3). Raises
    nothing.

    ...AND ONLY WHERE THE GRID HAS ROOM FOR THE HELD-BACK LEVELS: with
    ``held_back`` given, the multiples of the grain between the smallest
    and the largest of the numbers that none of them holds must number at
    least twice ``held_back``, or the answer is 1. Measured without it: a
    long tail of 900 revenue codes at 20,000 rows held 662 back beside 205
    published, 794 free multiples of ten between them, and placed on
    them the pool's mean came out 25.6 off its published value, past the
    window of 20 the grid allows; the numbers then keep the mean, as
    before this rule.
    """
    distinct: "dict[int, int]" = {}
    for value in values:
        distinct[value] = 1
    if len(distinct) < 2:
        return 1
    grain = 1
    while grain < 10**18:
        wider = grain * 10
        if any([value % wider for value in distinct]):
            break
        grain = wider
    if grain > 1 and held_back > 0:
        lowest = min(list(distinct))
        highest = max(list(distinct))
        free = (highest - lowest) // grain + 1 - len(distinct)
        if free < 2 * held_back:
            return 1
    return grain


def form_reads_as_words(form: str, decimal_comma: bool = False) -> bool:
    """Whether a form's spellings are words to the number reader (P4-D439).

    The question `generation._form_reading` asks of a form no clock or
    stamp wears, asked here once for the producer of rule A2's census and
    the twin's stepping plan alike: the form filled with `0` at every
    figure, `A` (`a` in a lower-case key) at every letter, reads as no
    number, and filled with `E` (`e`) at every letter as no number either.
    A form one of whose fillings is a number -- `%%@%%%` with its exponent
    -- is the number classes' to share, and keeps the fill it had.
    Raises nothing.
    """
    if not isinstance(form, str) or not form:
        return False
    plain = ""
    exponent = ""
    for character in form:
        if character == SHAPE_DIGIT:
            plain = plain + "0"
            exponent = exponent + "0"
        elif character == SHAPE_LETTER:
            plain = plain + "A"
            exponent = exponent + "E"
        elif character == SHAPE_LOWER:
            plain = plain + "a"
            exponent = exponent + "e"
        else:
            plain = plain + character
            exponent = exponent + character
    if decimal_comma:
        plain = written_with_a_decimal_comma(plain)
        exponent = written_with_a_decimal_comma(exponent)
    if classify_number(plain) != NOT_A_NUMBER:
        return False
    return classify_number(exponent) != NUMBER


# THE STAND-IN OF A POOL COUNTED IN PEOPLE (lane PL, plan P4-D453): where its
# walk starts, in each kind of place. Not nine: a run of nines reads as a
# placeholder in the rules that set placeholders aside.
STAND_IN_FIGURE = "8"
STAND_IN_LETTER = "Z"
STAND_IN_LOWER = "z"
# THE WALKS THAT KEEP A PUBLISHED FORM'S MEANING (lane PL's repair 1, the
# orchestrator's LANE PL RULINGS 2 (2) and (3)). A two-valued column that
# publishes one member of a pair takes the other, in the published member's
# own case: `0` and `1`, and the yes-no pairs below.
YES_NO_PAIRS = (("y", "n"), ("yes", "no"), ("t", "f"), ("true", "false"))
ZERO_ONE = ("0", "1")
# ...a column whose published levels are written in a closed alphabet of one
# letter a place takes unpublished members of it, top first: the bases.
CLOSED_ALPHABETS = ("TGCA", "tgca")
# ...and clock and date labels take valid clocks and dates, counting down
# from the last minute of the day and from this day.
STAND_IN_DATE = (1999, 12, 31)
# The walks, as `stand_ins_from` reads them off a start.
WALK_COUNTDOWN = "countdown"
WALK_MEMBER = "member"
WALK_ALPHABET = "alphabet"
WALK_CLOCK = "clock"
WALK_DATE = "date"


def _is_figure(character: str) -> bool:
    return "0" <= character <= "9"


def _is_letter(character: str) -> bool:
    """An ASCII letter, or any character past ASCII, as the walk's start reads one (`z`)."""
    return "A" <= character <= "Z" or "a" <= character <= "z" or character > "~"


def _holds_a_figure(text: str) -> bool:
    for character in text:
        if _is_figure(character):
            return True
    return False


def stand_in_places(text: str) -> "list[bool]":
    """Which places of a countdown's spelling walk (lane PL, plan P4-D453).

    In a spelling holding a figure, its figures walk, and a letter walks
    only where it is a code letter: alone, with no letter beside it, and
    touching a figure (`J` of `J45.9`); every other letter is a word or a
    unit and stands as written (`mo` of `6 mo`, `d` of `3 d`). In a
    spelling holding no figure, every letter walks. Marks never walk. A
    fixed function of the text.
    """
    figures = _holds_a_figure(text)
    places: "list[bool]" = []
    for at in range(len(text)):
        character = text[at]
        if _is_figure(character):
            places += [True]
        elif _is_letter(character):
            before = text[at - 1] if at > 0 else " "
            after = text[at + 1] if at + 1 < len(text) else " "
            lone = not _is_letter(before) and not _is_letter(after)
            touching = _is_figure(before) or _is_figure(after)
            places += [not figures or (lone and touching)]
        else:
            places += [False]
    return places


def stand_in_start(written: str) -> str:
    """The form of one published spelling, as a countdown starts from it (P4-D453).

    Each figure is written `8`, each walking capital `Z` and every other
    walking letter `z` (`stand_in_places`); a word or a unit beside figures
    and every mark stand as written; the spelling is trimmed: `J45.9` gives
    `Z88.8`, `No` gives `Zz`, `05` gives `88`, `6 mo` gives `8 mo`. A spelling
    with no place to walk opens with `Z`. A fixed function of the text.
    """
    if not isinstance(written, str):
        raise TypeError("a stand-in's start is read off text")
    text = written.strip()
    walking = stand_in_places(text)
    found = ""
    held = False
    for at in range(len(text)):
        character = text[at]
        if _is_figure(character):
            found += STAND_IN_FIGURE
            held = True
        elif walking[at]:
            found += STAND_IN_LETTER if "A" <= character <= "Z" else STAND_IN_LOWER
            held = True
        else:
            found += character
    return found if held else STAND_IN_LETTER + found


def stand_in_wider(start: str) -> str:
    """The same start one place wider: at its first figure where it holds one, else at its first letter."""
    walking = stand_in_places(start)
    figures = _holds_a_figure(start)
    for place in range(len(start)):
        if walking[place] and (not figures or _is_figure(start[place])):
            return start[: place + 1] + start[place:]
    return start + STAND_IN_FIGURE


def _spelled(places: "list[str]") -> str:
    found = ""
    for character in places:
        found += character
    return found


def stand_in_next(written: str) -> "str | None":
    """The spelling after one in a countdown, or None where its room ends (P4-D453).

    The countdown steps its last walking place (`stand_in_places`) down
    one, and at the bottom of its kind (`0`, `A`, `a`) goes back to the top
    (`9`, `Z`, `z`) and borrows from the walking place before it. A first
    walking place that is a figure never reaches `0`, so a whole number
    keeps its width and its figures read as that number. A fixed function
    of the text.
    """
    walking = stand_in_places(written)
    places = [character for character in written]
    first = -1
    for place in range(len(places)):
        if walking[place]:
            first = place
            break
    place = len(places) - 1
    while place >= 0 and first >= 0:
        character = places[place]
        if not walking[place]:
            place = place - 1
            continue
        if _is_figure(character):
            lowest = "1" if place == first else "0"
            if character > lowest:
                places[place] = chr(ord(character) - 1)
                return _spelled(places)
            places[place] = "9"
        elif "A" <= character <= "Z":
            if character > "A":
                places[place] = chr(ord(character) - 1)
                return _spelled(places)
            places[place] = "Z"
        elif "a" <= character <= "z":
            if character > "a":
                places[place] = chr(ord(character) - 1)
                return _spelled(places)
            places[place] = "z"
        else:
            return None
        place = place - 1
    return None


def _pieces(text: str, mark: str) -> "list[str]":
    """A text cut at each ``mark``, every piece text (the offline audit reads each as such)."""
    if not isinstance(text, str):
        raise TypeError("a stand-in's spelling is text")
    found: "list[str]" = []
    piece = ""
    for character in text:
        if character == mark:
            found += [piece]
            piece = ""
        else:
            piece += character
    return found + [piece]


def _all_figures(text: str) -> bool:
    if not text:
        return False
    for character in text:
        if not _is_figure(character):
            return False
    return True


def stand_in_clock(text: str) -> "tuple[int, ...] | None":
    """A clock `H:MM`, `HH:MM` or `HH:MM:SS` as its hours, minutes and seconds, or None (P4-D453).

    `24:00` and `24:00:00`, the end of a day, read as clocks too.
    """
    parts = _pieces(text, ":")
    if len(parts) not in (2, 3) or not 1 <= len(parts[0]) <= 2:
        return None
    read: "list[int]" = []
    for place in range(len(parts)):
        if not _all_figures(parts[place]) or (place and len(parts[place]) != 2):
            return None
        read += [int(parts[place])]
    found = tuple(read)
    later = found[1:]
    if found[0] == 24 and max(later) == 0:
        return found
    if found[0] > 23 or max(later) > 59:
        return None
    return found


def stand_in_hour_width(text: str) -> int:
    """How many figures a clock's hour is written in (P4-D453)."""
    return len(_pieces(text, ":")[0])


def _clock_spelled(parts: "tuple[int, ...]", hour_width: int) -> str:
    found = f"{parts[0]:0{hour_width}d}"
    for part in parts[1:]:
        found += f":{part:02d}"
    return found


def _days_in(year: int, month: int) -> int:
    if month == 2:
        leap = year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
        return 29 if leap else 28
    return 30 if month in (4, 6, 9, 11) else 31


def date_parts(text: str) -> "tuple[str, int, int, int] | None":
    """A date `YYYY-MM-DD`, `YYYY/MM/DD`, `MM/DD/YYYY` or `MM-DD-YYYY`: its layout, year, month and day, or None (P4-D453)."""
    for mark in ("-", "/"):
        parts = _pieces(text, mark)
        if len(parts) != 3 or not all(_all_figures(part) for part in parts):
            continue
        widths = (len(parts[0]), len(parts[1]), len(parts[2]))
        if widths == (4, 2, 2):
            layout, year, month, day = "ymd" + mark, int(parts[0]), int(parts[1]), int(parts[2])
        elif widths == (2, 2, 4):
            layout, year, month, day = "mdy" + mark, int(parts[2]), int(parts[0]), int(parts[1])
        else:
            return None
        if year < 1000 or not 1 <= month <= 12 or not 1 <= day <= _days_in(year, month):
            return None
        return layout, year, month, day
    return None


def _date_spelled(layout: str, year: int, month: int, day: int) -> str:
    mark = layout[3]
    if layout[:3] == "ymd":
        return f"{year:04d}{mark}{month:02d}{mark}{day:02d}"
    return f"{month:02d}{mark}{day:02d}{mark}{year:04d}"


def clock_stand_in_start(form: str) -> str:
    """The last clock of a day in the form of a published clock: `23:59`, `9:59`, `23:59:59` (P4-D453)."""
    parts = stand_in_clock(form)
    if parts is None:
        raise ValueError("a clock's stand-in starts from a clock")
    hour_width = stand_in_hour_width(form)
    top: "list[int]" = [23 if hour_width == 2 else 9]
    for _part in parts[1:]:
        top += [59]
    return _clock_spelled(tuple(top), hour_width)


def date_stand_in_start(form: str) -> str:
    """`STAND_IN_DATE` in the layout of a published date (P4-D453)."""
    found = date_parts(form)
    if found is None:
        raise ValueError("a date's stand-in starts from a date")
    return _date_spelled(found[0], STAND_IN_DATE[0], STAND_IN_DATE[1], STAND_IN_DATE[2])


def pair_member(written: str) -> "str | None":
    """The other member of a pair one published spelling belongs to, in its own case, or None (P4-D453).

    `0` gives `1` and `1` gives `0`; `N` gives `Y`, `No` gives `Yes`, `NO`
    gives `YES`, `false` gives `true`, and the reverse of each.
    """
    if not isinstance(written, str):
        raise TypeError("a pair's member is text")
    text = written.strip()
    if text in ZERO_ONE:
        return ZERO_ONE[1] if text == ZERO_ONE[0] else ZERO_ONE[0]
    lowered = text.casefold()
    other = ""
    for one, two in YES_NO_PAIRS:
        if lowered == one:
            other = two
        elif lowered == two:
            other = one
    if not other:
        return None
    if text == text.upper() and text != text.lower():
        return _in_capitals(other)
    if len(text) > 1 and text[:1] == text[:1].upper() and text[1:] == text[1:].lower():
        return _in_capitals(other[:1]) + other[1:]
    return other


def _in_capitals(text: str) -> str:
    if not isinstance(text, str):
        raise TypeError("a pair's member is text")
    return text.upper()


def _is_a_member(text: str) -> bool:
    return pair_member(text) is not None


def closed_alphabet(text: str) -> str:
    """The closed alphabet a spelling is written in, top first, or nothing (P4-D453)."""
    for alphabet in CLOSED_ALPHABETS:
        if text and all(character in alphabet for character in text):
            return alphabet
    return ""


def stand_in_walk(start: str) -> str:
    """Which walk a start begins (P4-D453): a clock, a date, a closed alphabet, a pair's member, or the countdown."""
    if stand_in_clock(start) is not None:
        return WALK_CLOCK
    if date_parts(start) is not None:
        return WALK_DATE
    if closed_alphabet(start):
        return WALK_ALPHABET
    if _is_a_member(start):
        return WALK_MEMBER
    return WALK_COUNTDOWN


def _clock_before(written: str) -> "str | None":
    parts = stand_in_clock(written)
    if parts is None:
        return None
    hour_width = stand_in_hour_width(written)
    stepped = [part for part in parts]
    place = len(stepped) - 1
    while place >= 0:
        if stepped[place] > 0:
            stepped[place] = stepped[place] - 1
            return _clock_spelled(tuple(stepped), hour_width)
        if place == 0:
            return None
        stepped[place] = 59
        place = place - 1
    return None


def _date_before(written: str) -> "str | None":
    found = date_parts(written)
    if found is None:
        return None
    layout, year, month, day = found
    if day > 1:
        return _date_spelled(layout, year, month, day - 1)
    if month > 1:
        return _date_spelled(layout, year, month - 1, _days_in(year, month - 1))
    if year > 1000:
        return _date_spelled(layout, year - 1, 12, 31)
    return None


def _alphabet_before(written: str, alphabet: str) -> "str | None":
    places = [character for character in written]
    place = len(places) - 1
    while place >= 0:
        rank = 0
        while alphabet[rank] != places[place]:
            rank = rank + 1
        if rank + 1 < len(alphabet):
            places[place] = alphabet[rank + 1]
            return _spelled(places)
        places[place] = alphabet[0]
        place = place - 1
    return None


def _after_in_its_walk(written: str, walk: str, alphabet: str) -> "str | None":
    if walk == WALK_CLOCK:
        return _clock_before(written)
    if walk == WALK_DATE:
        return _date_before(written)
    if walk == WALK_ALPHABET:
        return _alphabet_before(written, alphabet)
    if walk == WALK_MEMBER:
        return None
    return stand_in_next(written)


def stand_ins_from(
    start: str,
    wanted: int,
    published: "frozenset[str] | set[str]",
    skips: "dict[tuple[str, str, str], str] | None" = None,
) -> "list[str]":
    """The first ``wanted`` spellings of a stand-in's walk that fold onto no published level (P4-D453).

    The product's one statement of the walks: the profiler reads it to
    choose a start, and the generator writes it. The start names its walk
    (`stand_in_walk`): a clock counts down a minute (or a second) at a
    time in its own form, a date a day at a time in its layout, a closed
    alphabet's spelling through the alphabet at its width, top first, a
    pair's member is that member alone, and every other start counts down
    (`stand_in_next`). Fewer come back where the room ends first. A fixed
    function of the three.

    ``skips`` (landing 40l, the outside review's item 13 on lane FIXG1's
    stand-ins): a caller that walks many starts against ONE set of folded
    spellings that only grows between the walks (``published``, the
    spellings taken so far) hands the same mapping to every walk. Each run
    of taken spellings a walk steps over is remembered as a jump to the
    first spelling after it that was not taken, so a later walk meeting
    the run steps over it at once; a jump only ever passes spellings that
    were taken and still are, so the spellings returned are exactly those
    of the walk without it, in its order. Measured: the stand-ins of a
    named pool of 200, 400 and 800 consecutive six-figure codes cost 33,637,
    107,337 and 374,737 folds walked from the start each time, 13,737,
    27,537 and 55,137 with the jumps (the rest each level's own count up
    and endings, a bounded number a level). Guarantees: as above;
    ``skips`` gains jumps and loses none. Raises nothing of its own; no
    I/O.
    """
    walk = stand_in_walk(start)
    alphabet = closed_alphabet(start) if walk == WALK_ALPHABET else ""
    found: "list[str]" = []
    written: "str | None" = start
    passed: "list[tuple[str, str, str]]" = []
    while written is not None and len(found) < wanted:
        place = (walk, alphabet, written)
        if skips is not None and place in skips:
            passed += [place]
            target = skips[place]
            written = None if target == _ROOM_ENDS else target
            continue
        if folded(written) not in published:
            found += [written]
            if skips is not None:
                for each in passed:
                    skips[each] = written
            passed = []
        elif skips is not None:
            passed += [place]
        written = _after_in_its_walk(written, walk, alphabet)
    # ...a run of taken spellings that reaches the end of the walk's room is remembered as reaching it.
    if written is None and skips is not None:
        for each in passed:
            skips[each] = _ROOM_ENDS
    return found


# The jump `stand_ins_from` remembers for a run of taken spellings that reaches the end of its walk's room: no
# spelling of any walk (every step keeps its start's width, and no start is empty).
_ROOM_ENDS = ""


def pool_levels_split(levels: int, rows: int, numbers_owed: int) -> "tuple[int, int]":
    """How many of a pool's levels its numbers and its words take (method G8.3d, P4-D453).

    The pool owes `numbers_owed` of its rows as numbers (at most its rows,
    at least none) and the rest as words; its levels split between the two
    in proportion to their cells, at least one a class owing any and all
    but one at most where both owe. A fixed function of the three.
    """
    numbers = min(max(numbers_owed, 0), rows)
    words = rows - numbers
    number_levels = 0
    if numbers and words:
        number_levels = max(1, min(levels - 1, (levels * numbers) // rows))
    elif numbers:
        number_levels = levels
    return number_levels, levels - number_levels


def pool_straggler_split(
    levels: int, rows: int, numbers_owed: int, out_of_range_owed: int, contradictory_owed: int
) -> "tuple[int, int, int, int, int, int] | None":
    """How a pool counted in people splits where some of its cells read as numbers out of range or contradictory (lane FIXF1).

    THE STRAGGLERS PAID (class G3 of the third public-data round): a code
    column whose rare tail held a few cells that read as numbers too large to
    hold -- an ICD-10-PCS code of a figure, `E` and five figures -- had its
    pool refused, so every code of the column was made up, its common codes
    too. Each such class now takes one level of the pool and its own rows,
    paid by method G10.3's spellings (`1e999`, `(-1)`), and what is left
    splits as `pool_levels_split` splits it. Returns the levels of the
    numbers, the words, the out-of-range class and the contradictory class,
    then the rows of the numbers and of the words; None where the classes owe
    more rows than the pool holds, or the levels cannot give each class that
    owes a row a level of its own. A fixed function of the five.

    EVERY LEVEL HOLDS A ROW (release 40l's outside review, item 8). A
    straggler class's one level stood for every different value of the class,
    so where they were many the levels it left outnumbered the rows it left:
    99 codes too large to hold on 1,980 of a pool's 1,981 rows took one level,
    the pool's other 99 levels fell on its one word's row, and the twin wrote
    4 different values of the 102 the description published (on lane FIXF1's
    own tables of procedure codes, nearly every rare code once, 167 to 172 of
    a pool's 7,920 to 8,106 levels were never written, at three seeds). The
    levels the numbers and the words
    cannot hold -- more than their rows -- now go to the straggler classes,
    the out-of-range class first, each up to its own rows, so each class
    holds no more levels than rows and the twin writes every level the
    description publishes; None where even so they cannot (more levels than
    rows: no pool the profiler writes). A pool whose numbers and words hold
    their levels splits exactly as before.
    """
    out_of_range = max(out_of_range_owed, 0)
    contradictory = max(contradictory_owed, 0)
    straggling = (1 if out_of_range else 0) + (1 if contradictory else 0)
    left = rows - out_of_range - contradictory
    numbers = min(max(numbers_owed, 0), max(left, 0))
    words = left - numbers
    if left < 0 or levels - straggling < (1 if numbers else 0) + (1 if words else 0):
        return None
    out_levels = 1 if out_of_range else 0
    contradictory_levels = 1 if contradictory else 0
    excess = max(0, levels - straggling - left)
    more = min(excess, max(out_of_range - 1, 0))
    out_levels, excess = out_levels + more, excess - more
    more = min(excess, max(contradictory - 1, 0))
    contradictory_levels, excess = contradictory_levels + more, excess - more
    if excess:
        return None
    rest = levels - out_levels - contradictory_levels
    number_levels, word_levels = pool_levels_split(rest, left, numbers) if left else (0, 0)
    return number_levels, word_levels, out_levels, contradictory_levels, numbers, words


# How many of method G10.3's spellings of a straggler class a pool tries, past its published levels.
STRAGGLER_TRIES = 4096


def pool_straggler_spellings(out_of_range: bool, published: "frozenset[str]", count: int) -> "list[str]":
    """The spellings a pool counted in people writes the ``count`` levels of one straggler class in (lane FIXF1;
    release 40l's outside review, item 8): method G10.3's, `1e999`, `2e999` and so on for a number out of range,
    `(-1)`, `(-2)` and so on for a contradictory one, the first ``count`` whose folded spelling is no published level
    (``published``, folded), of `STRAGGLER_TRIES` tried. A function of published facts alone, read alike by the
    profiler (which holds the column instead where one is one of its real cells), the loader and the generator.
    FEWER THAN ``count`` WHERE NOT SO MANY ARE FREE (release 40l's outside review, item 9: the empty spelling had been
    written in the twin's cells): the profiler then holds the column and the loader refuses the pool (B4e)."""
    found: "list[str]" = []
    for order in range(1, STRAGGLER_TRIES + 1):
        if len(found) >= count:
            break
        candidate = f"{order}e999" if out_of_range else f"(-{order})"
        if folded(candidate) not in published:
            found += [candidate]
    return found


def pool_straggler_spelling(out_of_range: bool, published: "frozenset[str]") -> str:
    """The first spelling of a straggler class (`pool_straggler_spellings`); '' where none of `STRAGGLER_TRIES` is
    free."""
    found = pool_straggler_spellings(out_of_range, published, 1)
    return found[0] if found else ""


def is_whole_figures(text: str) -> bool:
    """Whether a text is figures alone, a sign before them allowed."""
    body = text[1:] if text[:1] == "-" else text
    if not body:
        return False
    for character in body:
        if not "0" <= character <= "9":
            return False
    return True


def number_as_declared(
    text: str, decimal_comma: bool = False
) -> "tuple[str, float | None, bool]":
    """A spelling's numeric reading under its column's declared grammar (P4-D453, lane PL's repair 2).

    THE ONE READING A POOL COUNTED IN PEOPLE ASKS OF A SPELLING (the
    orchestrator's LANE PL RULINGS 4 (1), Codex's items 1 and 3 on lane
    PL's repair 1): its class (`classify_number`), its value
    (`parse_number`, None where it is no number) and whether it is written
    as a whole number -- a sign and figures alone, as a reader of the file
    takes an integer (`+1`, `-3`, `05`) -- each read as the column's own
    grammar reads it. On a column declared to write its decimals with a
    comma, `8,0` is eight written with a decimal mark and `2,5` two and a
    half (`written_with_a_decimal_comma`); read without the declaration
    the first is no number at all, and a stand-in `8` once passed as no
    published number beside a published `8,0`. The pool's numeric debt,
    its stand-ins' start, their check against the published numbers and
    the hold of a fraction among whole numbers all ask this one function,
    so a pool never changes how the published spellings read.

    Guarantees: a fixed function of the two. Raises TypeError where
    ``text`` is no string, as `classify_number` does. No I/O.
    """
    read = written_with_a_decimal_comma(text) if decimal_comma else text
    found = classify_number(read)
    if found != NUMBER:
        return found, None, False
    body = trimmed(read)
    if body[:1] == "+" or body[:1] == "-":
        body = body[1:]
    whole = bool(body)
    for character in body:
        if not "0" <= character <= "9":
            whole = False
    return found, parse_number(read), whole


def figures_in(text: str) -> int:
    """How many ASCII figures a text holds (P4-D453: a stand-in's width as a number)."""
    found = 0
    for character in text:
        if "0" <= character <= "9":
            found = found + 1
    return found


def is_a_stand_in_start(text: str) -> bool:
    """Whether a text can start a stand-in's walk (P4-D453, contract B4e).

    A countdown's start is its own form (`stand_in_start` gives it back)
    with a place to walk; a clock, a date, a spelling of a closed alphabet
    or a pair's member starts its own walk. AND A NUMBER'S COUNTDOWN ON A
    FREE OPENING (lane HB2's repair 1, contract B4e): figures,
    `FIGURE_RUN_KEY_WIDTH` wide at least before any point, whose first one
    to `FIGURE_OPENING_DEPTH` - 1 figures are an opening (the first no
    nought) and the rest its own form -- `9888`, the start a pool after the
    person's `no` takes where its block's `figure_openings` keep `8888`
    back; since lane HB2's repair 2 a sign before them or a point and
    figures after them too (`+9888`, `9888.8`); `1234` is none.
    """
    if not isinstance(text, str):
        raise TypeError("a stand-in's start is text")
    if not text or text != text.strip():
        return False
    if stand_in_walk(text) != WALK_COUNTDOWN:
        return True
    if stand_in_start(text) == text and any(stand_in_places(text)):
        return True
    # ...a sign before it or a point among its figures (lane HB2's repair 2):
    # `+9888`, `9888.8`, the run before the point on the free opening.
    body = text[1:] if text[:1] in ("+", "-") else text
    whole = 0
    while whole < len(body) and "0" <= body[whole] <= "9":
        whole += 1
    rest = body[whole:]
    if whole < FIGURE_RUN_KEY_WIDTH or body[:1] == "0" or (
        rest and not (rest[:1] in (".", ",") and len(rest) > 1 and is_whole_figures(rest[1:]) and rest[1:2] != "-")
    ):
        return False
    for opening in range(1, min(FIGURE_OPENING_DEPTH, whole)):
        if stand_in_start(body[opening:]) == body[opening:]:
            return True
    return False


def is_a_place_list(text: str) -> bool:
    """Whether a text is one place of rule A2's census (P4-D439, C6-31h).

    Nothing, or different characters of ONE kind -- ASCII figures, ASCII
    capitals or ASCII small letters -- in ascending order: what a place
    of `shape_form_places` may list. Raises nothing.
    """
    if not isinstance(text, str):
        return False
    for alphabet in (
        "0123456789",
        "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
        "abcdefghijklmnopqrstuvwxyz",
    ):
        if all([mark in alphabet for mark in text]):
            ordered = ""
            for mark in alphabet:
                if mark in text:
                    ordered = ordered + mark
            return ordered == text
    return False


def is_a_time_key(name: str) -> bool:
    """Whether a census key is a form a clock time or a stamp can wear (P4-D439).

    A clock's figures (`_is_a_clock_body_form`), with or without one of
    the four marker keys after them, straight on or behind its one gap;
    or a stamp's key (`stamp_key_parts`). These are the forms G8.3 fills
    with times (plans P4-D373, P4-D392 and P4-D393), so lane CODES-1's
    rules keep away from every column naming or pooling one: their
    stand-ins keep their bytes. Errs toward True. Raises nothing.
    """
    if not isinstance(name, str) or not name:
        return False
    if stamp_key_parts(name) is not None or _clock_key_gap_at(name) >= 0:
        return True
    body = name
    for mark in _SHAPE_MERIDIEM_KEYS:
        if len(body) > len(mark) and body[len(body) - len(mark) :] == mark:
            body = body[: len(body) - len(mark)]
            if body[len(body) - 1 :] in SHAPE_GAPS:
                body = body[: len(body) - 1]
            break
    return _is_a_clock_body_form(body)


def _clock_key_gap_at(name: str) -> int:
    """`_key_gap_at` of a clock alone, as lane L2 wrote it (P4-D392)."""
    place = -1
    for index in range(len(name)):
        if name[index] in SHAPE_GAPS:
            if place >= 0:
                return -1
            place = index
    if place < 0:
        return -1
    if name[place + 1 :] not in _SHAPE_MERIDIEM_KEYS:
        return -1
    if not _is_a_clock_body_form(name[:place]):
        return -1
    return place


def _stamp_gaps_in(form: str) -> "tuple[int, int, int, int] | None":
    """The parts of a stamp's form, or None for any other (P4-D393).

    A stamp's form is one of `_STAMP_DATE_FORMS`, then one space or one
    letter placeholder (`@` or `&`, the `T` of ISO), then a clock's body
    (`_is_a_clock_body_form`), then nothing, a marker key written straight
    on (`@@`, `&&`, `@.@.`, `&.&.`), or one gap (`SHAPE_GAPS`) and a marker
    key -- or, where the date is a year of four first, a zone written
    straight on, one letter placeholder (`Z`) or an offset
    (`_STAMP_OFFSET_FORMS`; skeptic 2 of L3, item 2);
    `STAMP_FORM_LIMIT` characters at most. Answers four places, each
    -1 where the stamp holds no such part: the space between the date and
    the clock, the gap before the marker, the letter between the date and
    the clock, and the marker's first character. One pass of the form.
    Raises nothing. No I/O of any kind.
    """
    if len(form) > STAMP_FORM_LIMIT:
        return None
    # The date is the run of figures and date marks the form opens with,
    # read once and asked of the closed list once.
    start = 0
    while start < len(form) and form[start] in (SHAPE_DIGIT, "-", "/", "."):
        start = start + 1
    if form[:start] not in _STAMP_DATE_FORMS:
        return None
    if form[start : start + 1] not in _STAMP_PARTINGS:
        return None
    end = start + 1
    while end < len(form) and form[end] in (SHAPE_DIGIT, ":", "."):
        end = end + 1
    if not _is_a_clock_body_form(form[start + 1 : end]):
        return None
    tail = form[end:]
    parted = start if form[start] == " " else -1
    letter = -1 if parted >= 0 else start
    if not tail:
        return parted, -1, letter, -1
    if tail in _SHAPE_MERIDIEM_KEYS:
        return parted, -1, letter, end
    if tail[:1] in SHAPE_GAPS and tail[1:] in _SHAPE_MERIDIEM_KEYS:
        return parted, end, letter, end + 1
    # A zone after a year-first stamp's clock (`_STAMP_OFFSET_FORMS`; its
    # letter's place is `stamp_key_zone_at`'s answer, not one of these four).
    if form[:4] == SHAPE_DIGIT * 4 and (
        tail == SHAPE_LETTER or tail == SHAPE_LOWER or tail in _STAMP_OFFSET_FORMS
    ):
        return parted, -1, letter, -1
    return None


def _stamp_cell_gaps(text: str) -> "tuple[int, int, int, int] | None":
    """The parts of a cell that is a stamp, or None (P4-D393).

    The cell read as a form -- each figure `SHAPE_DIGIT`, each ASCII
    letter `SHAPE_LETTER`, a hyphen, a slash, a colon, a point, a plus
    sign and a gap standing as themselves, anything else no stamp -- and asked of
    `_stamp_gaps_in`; a gap before the marker stands only before one of
    the eight marker words, as lane L2's does. Eleven characters at the
    fewest (`1/5/24 9:15`), `STAMP_FORM_LIMIT` at the most, so a cell
    outside those lengths is no stamp unread. Raises nothing.
    """
    if len(text) < 11 or len(text) > STAMP_FORM_LIMIT:
        return None
    # The figure and letter ranges are `_is_a_digit`'s and `_is_a_letter`'s,
    # compared here in line: this read runs on every cell holding a space
    # or ending in a marker's last character, twice per `shape_form`. A
    # plus sign stands too, an offset's (`_STAMP_OFFSET_FORMS`).
    form = ""
    for character in text:
        if "0" <= character <= "9":
            form = form + SHAPE_DIGIT
        elif ("a" <= character <= "z") or ("A" <= character <= "Z"):
            form = form + SHAPE_LETTER
        elif character in SHAPE_GAPS or character in ("-", "/", ":", ".", "+"):
            form = form + character
        else:
            return None
    gaps = _stamp_gaps_in(form)
    if gaps is None:
        return None
    if gaps[1] >= 0 and text[gaps[1] + 1 :] not in _SHAPE_MERIDIEM_WORDS:
        return None
    return gaps


def _stamp_form(text: str) -> str:
    """The form of a cell that is a stamp, both its gaps kept, or "" (P4-D393)."""
    if _stamp_cell_gaps(text) is None:
        return ""
    form = ""
    for character in text:
        if "0" <= character <= "9":
            form = form + SHAPE_DIGIT
        elif ("a" <= character <= "z") or ("A" <= character <= "Z"):
            form = form + SHAPE_LETTER
        else:
            form = form + character
    return form


def stamp_gap_at(text: str) -> int:
    """Where the space between a stamp's date and its clock sits, or -1 (P4-D393).

    The place of the one plain space of a cell that is a date spelling
    (`_STAMP_DATE_FORMS`), that space and a clock -- `2024-01-05 09:15`,
    `1/5/2024 9:15 AM`, `01/05/2024 9:15AM` -- and -1 for every other
    cell, a stamp whose date and clock a letter parts among them. One
    read of at most `STAMP_FORM_LIMIT` characters. Raises TypeError if
    handed anything that is not a string instance. No I/O of any kind.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    stamp = _stamp_cell_gaps(text)
    return -1 if stamp is None else stamp[0]


def stamp_key_gap_at(name: str) -> int:
    """Where the space between a stamp's date and clock sits in a key, or -1 (P4-D393).

    The key twin of `stamp_gap_at` (`_stamp_gaps_in`). Raises TypeError if
    handed anything that is not a string instance. No I/O of any kind.
    """
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    stamp = _stamp_gaps_in(name)
    return -1 if stamp is None else stamp[0]


def stamp_key_parts(name: str) -> "tuple[int, int, int, int] | None":
    """The parts of a stamp's census key, or None for any other key (P4-D393).

    Four places, each -1 where the stamp holds no such part: the space
    between its date and its clock, the gap before its marker key, the
    letter placeholder between its date and its clock (`T`), and its
    marker key's first character -- what the generator's figure fill
    writes as the letter `T` and as a marker word (method G8.3); a zone
    letter after the clock is `stamp_key_zone_at`'s, written `Z`. Raises
    TypeError if handed anything that is not a string instance. No I/O
    of any kind.
    """
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    return _stamp_gaps_in(name)


def stamp_key_zone_at(name: str) -> int:
    """Where the zone letter of a stamp's census key sits, or -1 (skeptic 2 of L3, item 2).

    The place of the one letter placeholder written straight on after the
    clock of a stamp whose date is a year of four first -- the `Z` of
    `2024-01-05T09:15:30Z`, keyed `%%%%-%%-%%@%%:%%:%%@` -- which the
    generator's figure fill writes `Z` (`z` in a lower-case key), as it
    writes the letter between the date and the clock `T` (method G8.3);
    -1 for every other key, an offset's included. A marker key ends in two
    letter placeholders or a point, so a letter after a figure at the end
    of a stamp's key is its zone. Raises TypeError if handed anything that
    is not a string instance. No I/O of any kind.
    """
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    if name[-1:] not in (SHAPE_LETTER, SHAPE_LOWER) or name[-2:-1] != SHAPE_DIGIT:
        return -1
    return -1 if _stamp_gaps_in(name) is None else len(name) - 1


def _shaped_since_stamps(text: str) -> bool:
    """Whether a cell has a form only since lane L3 (P4-D393).

    A stamp holding the space between its date and its clock, or the gap
    before its marker after a date, or longer than `SHAPE_FORM_LIMIT`:
    each had no form before L3. Raises nothing.
    """
    stamp = _stamp_cell_gaps(text)
    if stamp is None:
        return False
    return stamp[0] >= 0 or stamp[1] >= 0 or len(text) > SHAPE_FORM_LIMIT


def key_gap_at(name: str) -> int:
    """Where the one gap of a census key sits, or -1 (P4-D392).

    The public face of `_key_gap_at`, for the generator's figure fill
    (lane L2's repair round, method G8.3): a gapped form filled figure by
    figure keeps its gap and writes its marker key as a word. Raises
    TypeError if handed anything that is not a string instance. No I/O
    of any kind.
    """
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    return _key_gap_at(name)


def level_unshaped_before_gaps(label: str, shape_form_cells: int) -> bool:
    """Whether a published level reads as written before lane L2 (P4-D392).

    A DESCRIPTION WRITTEN BEFORE L2 STILL LOADS AND GENERATES THE SAME
    TWIN (Codex's review of lane L2, item 2). Before L2 a label holding
    the one gap -- `9:15 am`, its space before the marker -- had no form,
    so every level of such a label carries `shape_form_cells` 0 whatever
    its named spellings wear: 100 rows of `9:15 AM` beside 100 of
    `10:30 PM` were refused under W8 once each spelling wore `%:%% @@`.
    Such a level -- its label holding the gap, its count in form 0 -- is
    read as it was written: its label wears no form, so none of its
    spellings counts in one, in the loader's W8, the generator's G8.2a
    walk and the recount (validation's `shape_form_cells`). A producer
    since L2 writes 0 there only where no row of the level wore the
    label's form, so the reading moves none of its levels' counts.

    A STAMP'S LABEL READS SO TOO (lane L3, plan P4-D393): before L3 a
    label holding the space between a date and a clock, or longer than
    `SHAPE_FORM_LIMIT`, had no form either (`_shaped_since_stamps`), so a
    level of one carrying 0 is read as it was written, on the same ground.

    AND A LABEL HOLDING `=` READS SO TOO (lane CODES-1, plan P4-D439;
    Codex's review of its first repair, item 5): before the lane `=` was no
    mark, so a Gleason score `3+4=7` had no form and a description written
    then -- 10,000 cells of `3+4=7` beside 10,000 of `4+4=8`, its census
    `{}` -- carries 0 on each level, which W8 refused once the spellings
    wore `%+%=%`. A producer since writes 0 there only where no row of the
    level wore its label's form, so the reading moves none of its counts.

    Guarantees: a function of the two. Raises TypeError if the label is
    not a string instance. No I/O of any kind.
    """
    if shape_form_cells:
        return False
    return (
        meridiem_gap_at(label) >= 0
        or _shaped_since_stamps(label)
        or SHAPE_MARK_SINCE_CODES in label
    )


def shape_form(text: str) -> str:
    """The shape of one cell: its figures and letters, its marks kept.

    Every FIGURE `0`-`9` becomes `SHAPE_DIGIT`, every LETTER `a`-`z`
    or `A`-`Z` becomes `SHAPE_LETTER`, and every other character must
    be one of `SHAPE_MARKS` and stands as itself, because the marks are
    the STRUCTURE and the letters and figures are the content. A
    diagnosis code `E11.9` has the form `@%%.%`; a laboratory code
    `4548-4` has `%%%%-%`; a blood pressure `120/80` has `%%%/%%`; a
    dispensed-drug code `0002-8215-01` has `%%%%-%%%%-%%`.

    A CELL HOLDING ANYTHING ELSE HAS NO FORM -- a letter of another
    alphabet, a space, a mark this list leaves out, a placeholder. The
    two rules that narrow it were each learned from a defect. Letting
    an unreplaced character STAND let a column of Japanese clinical
    text publish a key holding the words (review round 1 finding 1);
    asking the INTERPRETER what a letter is made the census depend on
    which Unicode database it carries, and five supported versions
    disagree (round 2 finding 14).

    AND A FORM CARRIES TWO OF THE THREE KINDS, or it is not a form.
    `@@@@@` says five letters, which `length` and the two alphabet
    counts already say between them; what a form is FOR is the ORDER
    of the kinds and where the marks fall between them.

    WHAT THIS IS FOR. A column whose values the disclosure floor holds
    back publishes nothing about them today, so its twin holds
    `group-14` -- which is not a code, is not the right length, and on
    a column of hyphenated codes even splits into two parts and reads
    as one. A form lets the twin hold something of the right shape
    without holding anything of the value: `@%%.%` says a letter, two
    figures, a point and a figure, and says nothing about WHICH.

    WHAT IT DELIBERATELY WILL NOT DO. A cell has NO FORM when it is
    empty, when it is longer than `SHAPE_FORM_LIMIT`, or when it holds
    any character that is neither a letter, nor a digit, nor one of
    `SHAPE_MARKS` -- a space among them, save the one gap a clock's
    marker stands behind (`meridiem_gap_at`, plan P4-D392): `9:15 AM`
    has the form `%:%% @@`, its space kept, and `9:15\u202fAM` the form
    with U+202F kept. On a note or an address a form
    would carry where the spaces and the commas fall and how long each
    word is, which is a fact about a sentence rather than about a code,
    and this census is not the place to decide whether that may be
    published. Such a cell answers the empty string.

    Guarantees: accepts any string; returns a form built only from the
    two placeholders and `SHAPE_MARKS`, or "" for a cell this census does not
    describe. Determinism: the answer depends only on the text. Raises
    TypeError if handed anything that is not a string instance.
    Boundary: no figure and no letter of the cell survives into the
    answer -- only how many there were, and where the marks between
    them fell. No I/O of any kind.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    if not text:
        return ""
    if text[0] == SHAPE_MARK_SINCE_CODES:
        # A CELL OPENING WITH `=` HAS NO FORM, AS BEFORE THE MARK (Codex's
        # review of lane CODES-1's first repair, item 7): a made-up value
        # may not open with a formula's leader (method G9.1), so every
        # held-back cell of a form opening with `=` came back `group-N` and
        # missed the form census the mark made -- `=999` on 19,800 rows
        # beside `=100` to `=119` on ten each published `=%%%` on 20,000
        # cells and its twin wrote 19,800.
        return ""
    if len(text) > SHAPE_FORM_LIMIT:
        # A stamp may run longer (lane L3, plan P4-D393); nothing else may.
        return _stamp_form(text)
    form = ""
    kinds = 0
    figures = 0
    letters = 0
    marks = 0
    # The one gap a clock's marker may stand behind (P4-D392): looked for
    # only where the cell ends in a letter or a point, as every marker
    # word does, so a cell ending in a figure costs nothing more.
    gap = -1
    if text[len(text) - 1] in "Mm.":
        gap = meridiem_gap_at(text)
    place = -1
    for character in text:
        place = place + 1
        if place == gap:
            form = form + character
            marks = 1
            continue
        if character == SHAPE_DIGIT or character == SHAPE_LETTER:
            # A CELL CARRYING A PLACEHOLDER HAS NO FORM. This is what
            # makes the disjointness above a property and not a hope:
            # without it a cell spelled `@%%` would have the form
            # `@%%` and be its own form again.
            return ""
        if _is_a_digit(character):
            form = form + SHAPE_DIGIT
            figures = 1
        elif _is_a_letter(character):
            form = form + SHAPE_LETTER
            letters = 1
        elif character in SHAPE_MARKS:
            form = form + character
            marks = 1
        elif character in SHAPE_GAPS:
            # A space or U+202F the clock's marker does not stand behind:
            # a stamp's form holds it (lane L3, plan P4-D393), and no
            # other cell's does.
            return _stamp_form(text)
        else:
            return ""
    kinds = figures + letters + marks
    if kinds < 2:
        # A FORM OF ONE KIND OF SYMBOL SAYS NOTHING NEW, so it is not a
        # form. `AAAAA` says five letters and `99999` says five
        # figures -- and `length` already publishes the five exactly,
        # while `n_all_digits` and `n_code_alphabet` already publish
        # which alphabet the cell was drawn from. Naming those adds a
        # published fact that carries no information and costs a
        # disclosure line, and it made a column of four region names
        # publish a census nobody could use.
        #
        # WHAT A FORM IS FOR is the ORDER of the kinds and where the
        # marks fall between them: `A9999` says a letter and then four
        # figures, which no other published fact says; `9999-9` says
        # where the hyphen is. Two kinds is exactly the line between
        # the two.
        return ""
    return form


def form_room(name: str) -> int:
    """How many different cells could have worn this form.

    Every `SHAPE_DIGIT` of it stands for one of ten figures, every
    `SHAPE_LETTER` for one of fifty-two letters and every `SHAPE_LOWER`
    for one of twenty-six lower-case ones; the marks stand for
    themselves. So a form is a COUNT of the cells it could have come
    from, and that count is what says whether naming it tells a reader
    anything they did not already have.

    Raises TypeError if handed anything that is not a string instance.
    No I/O of any kind.
    """
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    room = 1
    for character in name:
        if character == SHAPE_DIGIT:
            room = room * 10
        elif character == SHAPE_LETTER:
            room = room * 52
        elif character == SHAPE_LOWER:
            # A LOWER-CASE LETTER IS ONE OF TWENTY-SIX, not fifty-two,
            # so the small-supply rule asks a lower-case key for its own
            # room and never for the case-blind form's (P4-D121).
            room = room * 26
    return room


def is_a_written_form(name: str) -> bool:
    """Whether ``name`` is a written form: THE one definition of it.

    The producer builds a form (`shape_form`), the loader admits a
    census key, and the publication guard refuses one -- and those three
    were three separate readings of the same rule, which is how the
    loader and the guard came to accept `AAAA`, `9999` and `----`,
    keys the producer can never write and every recount then misses
    (review round 2 finding 2). There is one definition now and the
    other two call it.

    A form is one to `SHAPE_FORM_LIMIT` characters, every one of them a
    placeholder or a mark from the closed list, carrying at least TWO
    of the three kinds -- figure, letter, mark. Two kinds, because a
    key of one kind says nothing `length` and the two alphabet counts
    do not already say. A letter is written `@` or, in a key the census
    names for lower-case cells, `&` -- one or the other throughout, and
    never both in one key (plan P4-D121).

    Guarantees: accepts any string; answers only from the characters.
    Raises TypeError if handed anything that is not a string instance.
    No I/O of any kind.
    """
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    if not name or name[0] == SHAPE_MARK_SINCE_CODES:
        # No cell opening with `=` has a form (`shape_form`), so no key may.
        return False
    # A stamp's key may hold the space between its date and its clock, and
    # may run to `STAMP_FORM_LIMIT` characters (lane L3, plan P4-D393).
    stamp = None
    if len(name) > SHAPE_FORM_LIMIT or " " in name:
        stamp = _stamp_gaps_in(name)
        if stamp is None and len(name) > SHAPE_FORM_LIMIT:
            return False
    parted = -1 if stamp is None else stamp[0]
    figures = 0
    letters = 0
    lower = 0
    marks = 0
    # A key may hold the one gap a clock's marker stands behind (P4-D392).
    gap = _key_gap_at(name)
    place = -1
    for character in name:
        place = place + 1
        if place == gap or place == parted:
            marks = 1
            continue
        if character == SHAPE_DIGIT:
            figures = 1
        elif character == SHAPE_LETTER:
            letters = 1
        elif character == SHAPE_LOWER:
            lower = 1
        elif character in SHAPE_MARKS:
            marks = 1
        else:
            return False
    if letters and lower:
        # A KEY IS WRITTEN IN ONE CONVENTION OR THE OTHER (P4-D121).
        # The census writes `&` for EVERY letter of a form whose cells
        # were all lower case and `@` for every letter otherwise, so a
        # key mixing the two is one no producer writes and no recount
        # can ever meet.
        return False
    return figures + max(letters, lower) + marks >= 2


def is_lower_case_text(text: str) -> bool:
    """Whether a cell holds a letter and every letter it holds is lower case.

    The letters are `a`-`z` and `A`-`Z` and nothing else, for the reason
    `_is_a_letter` gives. A cell with no letter at all is not lower
    case: it has no case to keep, and its form has no letter to mark.

    Raises TypeError if handed anything that is not a string instance.
    No I/O of any kind.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    seen = False
    for character in text:
        if "A" <= character <= "Z":
            return False
        if "a" <= character <= "z":
            seen = True
    return seen


def lower_case_form(form: str) -> str:
    """The census key a form takes for its lower-case cells (P4-D121).

    Every `SHAPE_LETTER` becomes `SHAPE_LOWER` and every other character
    stands. A form with no letter has no lower-case key and answers "".

    Raises TypeError if handed anything that is not a string instance.
    No I/O of any kind.
    """
    if not isinstance(form, str):
        raise TypeError(_NOT_TEXT)
    if SHAPE_LETTER not in form:
        return ""
    built = ""
    for character in form:
        if character == SHAPE_LETTER:
            built = built + SHAPE_LOWER
            continue
        built = built + character
    return built


def census_form(text: str, census: "dict[str, int]") -> str:
    """The key of a form census one cell is counted under (C6-31a).

    THE ONE READING A GENERATOR AND A RECOUNT BOTH USE, so what the twin
    is written to and what it is measured by cannot part. A cell's form
    is `shape_form`, blind to case. Where every letter of the cell is
    lower case AND the census names that form's lower-case key, the cell
    is counted there; every other cell is counted under its form as
    `shape_form` writes it. So a census naming `&&%` beside `@@%` counts
    `ab1` under the first and `AB1` or `Ab1` under the second, and a
    census naming only `@@%` counts all three under it, exactly as
    before the lower-case key existed.

    Guarantees: accepts a string and a census; returns a key or "" for a
    cell with no form. Determinism: a function of the two arguments
    alone. Raises TypeError if handed a cell that is not a string. No
    I/O of any kind.
    """
    form = shape_form(text)
    if not form or SHAPE_LETTER not in form:
        return form
    if not is_lower_case_text(text):
        return form
    lower = lower_case_form(form)
    if lower in census:
        return lower
    return form


# -- the disclosure rule, asked by the label roles (plan P4-D150) -----


def census_names_one_row(
    counts: "dict[str, int]",
    totals: "list[tuple[int, int]]",
    floor: int = 1,
) -> int:
    """Which reading of a census names one row of the table, or -1.

    THE ONE DISCLOSURE RULE, `census_nameable`, ASKED AT ITS LINE OF TWO
    (plan P4-D150), so that the producer that writes a label role's form
    or layout census and the loader that reads one ask ONE question and
    cannot part. The line is two and not the settings floor because these
    censuses pool what falls below the floor by design (invariant S13):
    their named counts already reach the floor, and what this asks is
    whether any reading is ONE. This is not a second statement of the
    rule: at the merge of the labels repair into the integration, where
    the numbers repair had already written the rule once, this function
    was re-expressed as `census_nameable` at a floor of one, whose line is
    two, over each reading in turn, so that it can say WHICH reading
    failed. A census names one row in two ways, and both are refused:

    - a count it publishes is one, the pool included;
    - a total the reader holds beside it, less the cells the census
      covers inside that total, is one. ``totals`` is those pairs, each
      ``(total, covered)``. A pair is read only where the census covers
      at least one cell of that total, because a census that says
      NOTHING about a total -- the empty census above all -- leaves the
      reader nothing to subtract: an absent census is absent, and the
      total beside it is a fact published on its own terms.

    The answer is ``-2`` for a count of one, the place in ``totals`` of
    the first pair whose difference is one, and ``-1`` where the census
    names no row, so a producer can repair the reading that failed.

    ``floor`` NAMES THE LINE, AND IT DEFAULTS TO THE LINE OF TWO (round
    2 of the review, the disclosure pass, item 2; the repair pass of
    this landing). Every caller written before this argument leaves it
    out and asks exactly what it asked, because `census_floor(1)` is
    two. It is here for the reading whose S13 reasoning does NOT hold:
    a census's own pooled remainder is published beside it, so what the
    reader gets back by subtracting it is already a fact the description
    states, and the question is only whether any reading is ONE. A
    judged stand-in number's `n_occurrences` less its named spellings
    is not like that -- the cells it counts wear spellings the
    description never names and publishes no total for -- so that
    reading is asked at the settings floor, and `taxonomy._missing_maps`
    and the loader's V5 both pass it.

    Guarantees: reads only its arguments; returns an int. Determinism:
    a function of the arguments; the keys are read in sorted order.
    Raises nothing. No I/O of any kind.
    """
    for key in sorted(counts):
        # A count of nought names nobody, and it is no reading to refuse.
        if counts[key] >= 1 and not census_nameable([counts[key]], [], floor):
            return -2
    place = 0
    for total, covered in totals:
        rest = total - covered
        if (
            covered >= 1
            and rest >= 1
            and not census_nameable([], [rest], floor)
        ):
            return place
        place = place + 1
    return -1


# The characters a form key of a cell read as a number can hold: figures,
# the point and the comma, a sign, accounting brackets, and the one
# letter an exponent is written with, in either case (plan P4-D175).
_NUMBER_FORM_MARKS = SHAPE_DIGIT + SHAPE_LETTER + SHAPE_LOWER + ".,+-()"


def form_never_a_number(key: str) -> bool:
    """Whether no cell written in this form can be read as a number.

    THE THIRD TOTAL A READER HOLDS BESIDE THE FORM CENSUS (plan P4-D175,
    closing the final skeptic's BLOCKER). Every role that carries
    `shape_forms` publishes `n_not_numeric`, and a named form no number
    can wear counts cells inside that total, so a census naming 399
    `&&&-%%%` codes beside `n_not_numeric` 400 said that exactly one cell
    of the column was text of some other shape -- measured on 400
    five-figure numbers, 399 codes and one `hello` at a floor of eleven.
    The answer is read off the KEY alone, so the producer and the loader
    ask one question and a reader can ask it too: a number as
    `parse_number` reads it is written in figures, points and commas, a
    sign, accounting brackets and at most one exponent letter, which
    stands after a figure or a point and before a figure or a sign. So a
    key with no figure, any other mark, a second letter, or a letter
    anywhere else is never one. The answer errs toward False (a key that
    might be a number), which only ever leaves a total out of the
    question -- the direction that publishes less.

    Guarantees: accepts a form key; returns a bool. Determinism: a
    function of the key alone. Raises nothing. No I/O of any kind.
    """
    figures = 0
    letters = 0
    before = ""
    place = 0
    for character in key:
        if character not in _NUMBER_FORM_MARKS:
            return True
        if character == SHAPE_DIGIT:
            figures = figures + 1
        elif character == SHAPE_LETTER or character == SHAPE_LOWER:
            letters = letters + 1
            after = key[place + 1 : place + 2]
            if before not in (SHAPE_DIGIT, ".") or after not in (
                SHAPE_DIGIT, "+", "-"
            ):
                return True
        before = character
        place = place + 1
    return figures == 0 or letters > 1


# -- the LAYOUT of a record number (contract 7.12) --------------------
#
# WHY THIS IS NOT `shape_form` WITH A LARGER LIMIT, stated here because
# reusing that census was the obvious move and it is the wrong one.
# `SHAPE_FORM_LIMIT` is 24 and a UUID is 36, so every UUID has no form
# at all; but raising that limit would change the census the five label
# roles publish, on columns this landing does not touch, and the limit
# is not a performance bound -- it is C6-31a's judgement about where a
# fact stops being about a code and starts being about a sentence. That
# judgement is right for those roles and does not reach this one: a
# DECLARED record number is a record number because its owner said so,
# and no run of prose arrives here. So the identifier role gets a
# census of its own, and the form census is left exactly as it was.
#
# The limit is sixty-four because the widest identifier scheme in
# ordinary use is a braced GUID at thirty-eight characters.
LAYOUT_FORM_LIMIT = 64

# The one refusal this census raises on its own account: a convention
# no member of `LAYOUT_CONVENTIONS` names. It is a mistake in a CALLER
# and never in a document, so it is a plain ValueError and carries no
# spelling of anybody's table.
_NOT_A_LAYOUT_CONVENTION = (
    "a layout convention must be one of the three this module names: "
    "plain, lower-hexadecimal or upper-hexadecimal"
)

# THE MARKS A LAYOUT MAY CARRY: the thirteen C6-31a names, and the two
# BRACES. A braced GUID -- `{B8B6D8FE-...-E52DB2221A58}`, which is how
# SQL Server and many .NET exports write one -- wears braces, and a
# closed list that omitted them would give that column no layout at
# all while appearing to describe it.
LAYOUT_MARKS = "-./_:#*()[]+,{}"

# ...AND ONE SPACE BETWEEN TWO OTHER CHARACTERS (plan P4-D127). A
# national number is written in groups -- `657 240 7282` -- and a census
# that refused the space gave that column no layout at all: measured,
# 800 real cells matched `\d{3} \d{3} \d{4}` and 0 twin cells did, both
# files at exit 0. What the space was kept out for is prose, and a run
# of prose is kept out by the rest of this rule: a space may not open or
# close a cell and may not stand beside another space, so a sentence's
# own spacing is never what a layout reads. The column is declared a
# record number by its owner, and nothing here admits a tab, a line
# break or any other space character.
LAYOUT_SPACE = " "

# THE SIX PLACEHOLDERS, and each one says a KIND of character and never
# which character it was.
LAYOUT_DIGIT = "%"
LAYOUT_UPPER = "@"
LAYOUT_LOWER = "&"
LAYOUT_LOWER_HEX = "~"
LAYOUT_UPPER_HEX = "^"
# ...with ONE exception, which is stated rather than hidden: this mark
# says a figure of a cell written in FIGURES ALONE was a nought of its
# ZERO FILL -- a nought standing before every other figure and not the
# last character of the cell. It is the writer's field width, the
# `%08d` of NC-9, and it is the fact a reader loses when pandas or R
# reads `01586982` as 1586982 and silently drops the zero.
#
# EVERY NOUGHT OF THE FILL IS MARKED, NOT ONLY THE FIRST (plan
# P4-D126). Marking only the first said a cell was zero-filled and not
# how far: measured on 800 cells of `%08d` over 1 to 499,999, the real
# column opened `00` on 800 cells and the twin on 78, and
# `len(x.lstrip('0')) <= 5` counted 158 real cells against 1 -- so code
# stripping a fill and testing the number's width met a different column.
# The count of noughts in the fill is how many decades short of the
# width the number was, which is a coarse census of magnitudes under the
# floor and never a value. `0` alone and `000` are written by a fill of
# nought and one of two, so the LAST character is never marked: `0` is
# `%` and `000` is `!!%`.
#
# It can name no text anybody chose, because it stands only where the
# whole cell is figures, and it is never written in a hexadecimal
# column, where a figure is one character of sixteen and a leading
# nought is not a fill anybody wrote (plan P4-D125). A literal RUN of
# letters -- a hospital's own record prefix, or `ABC-` in front of a
# study number -- is a different thing, is a fragment of every value in
# its column, and is NOT built here: it waits for the owner's ruling on
# clause 3 (landing 2b.15).
LAYOUT_LEADING_ZERO = "!"

_LAYOUT_PLACEHOLDERS = "%@&~^!"

# The three conventions a COLUMN of record numbers is written in. The
# choice is the COLUMN's and never one cell's, and that is the whole of
# why this census works where a per-character rule does not: measured
# on eight hundred braced GUIDs, a hex mark decided character by
# character gives 800 different layouts and not one of them reaches two
# cells, because a figure is ambiguous between the two cases; and on a
# column of site codes `BOS-1234` it gives three, because `B` is a
# hexadecimal letter and `O` is not. Decided once for the column, the
# same two columns give exactly one layout each.
LAYOUT_PLAIN = "plain"
LAYOUT_HEX_LOWER = "lower-hexadecimal"
LAYOUT_HEX_UPPER = "upper-hexadecimal"
LAYOUT_CONVENTIONS = (LAYOUT_PLAIN, LAYOUT_HEX_LOWER, LAYOUT_HEX_UPPER)

_HEX_LOWER_LETTERS = "abcdef"
_HEX_UPPER_LETTERS = "ABCDEF"


def _could_carry_a_layout(text: str) -> bool:
    """Whether one cell is one this census describes at all.

    A cell is described where it is not empty, is no longer than
    `LAYOUT_FORM_LIMIT`, holds at least one figure or letter, and holds
    nothing but figures, ASCII letters, `LAYOUT_MARKS` and single
    spaces, none of which opens or closes the cell (plan P4-D127).

    THE TWO EDGES ARE EACH A PROPERTY AND NOT A PREFERENCE. A cell
    carrying a PLACEHOLDER is refused, and a cell of marks ALONE is
    refused: between them they are what makes "no cell that has a
    layout can be spelled the same as any layout" true. Without the
    second, a cell spelled `----` would have the layout `----` and be
    its own key again, which is the collision `SHAPE_DIGIT` and
    `SHAPE_LETTER` were chosen to rule out for the form census.
    """
    if not text or len(text) > LAYOUT_FORM_LIMIT:
        return False
    content = 0
    before = ""
    for character in text:
        if character in _LAYOUT_PLACEHOLDERS:
            return False
        if _is_a_digit(character) or _is_a_letter(character):
            content = content + 1
            before = character
            continue
        if character in LAYOUT_MARKS:
            before = character
            continue
        if character == LAYOUT_SPACE and before not in ("", LAYOUT_SPACE):
            before = character
            continue
        return False
    return content >= 1 and before != LAYOUT_SPACE


def layout_convention(values: "list[str]") -> str:
    """Which alphabet convention a whole column of record numbers uses.

    HEXADECIMAL exactly where every letter of every described cell is
    one of `abcdef` in EITHER case and at least one letter appears
    anywhere. The case the column is written in is the case MOST of
    those letters wear -- lower where the two are as many -- and a cell
    written in the other case wears the same layout (plan P4-D125).
    Everything else is `LAYOUT_PLAIN`, where a letter is marked by its
    CASE instead.

    WHY THE CASE IS NOT ALL OR NOTHING ANY MORE. It was, and one
    upper-case UUID among 799 lower-case ones turned the whole column
    PLAIN: every UUID then wore its own mask of figures and letters, 800
    layouts of one cell each, and at a floor of eleven the census was
    nothing but its pool and the twin wrote `A----...J` on every row.
    A letter's case is not what makes a character hexadecimal, so it
    does not decide the convention; it decides only which case the
    column's marks say, and a cell in the minority case -- one cell, or
    too few to name -- is never counted apart, so nothing about it is
    published at all.

    The letter test itself stays all-or-nothing. A column one of whose
    letters is not a hexadecimal one is not a hexadecimal column, so a
    site code `BOS-1234` keeps `@@@-%%%%` and does not shatter into one
    layout per site.

    AND A LETTER THAT NEVER TRADES PLACES WITH A FIGURE IS A LETTER
    (plan P4-D154). Letters inside `a` to `f` do not make a column
    hexadecimal on their own: `A1000000`, `B1000001` ... `F1000799` hold
    no other letter, and read as hexadecimal the column published
    `^^^^^^^^` and its twin wrote 786 of 800 cells with a figure where
    every real cell has its letter -- `[A-Z][0-9]{7}` matched 800 real
    cells and 14 twin cells, and both files passed. What a hexadecimal
    encoding shows that a letter-then-figures scheme does not is a
    POSITION holding a letter in one cell and a figure in another, so
    the column is hexadecimal only where, among its described cells of
    one length, some position holds both.

    Guarantees: accepts a list of strings; reads only them; returns one
    member of `LAYOUT_CONVENTIONS`. Determinism: the answer depends
    only on the values. Raises TypeError if handed anything that is not
    a list of string instances. No I/O of any kind.
    """
    if not isinstance(values, list):
        raise TypeError(_NOT_TEXT)
    lower = 0
    upper = 0
    # What each (length, position) has held: 1 a figure, 2 a letter.
    held: "dict[tuple[int, int], int]" = {}
    traded = False
    for value in values:
        if not isinstance(value, str):
            raise TypeError(_NOT_TEXT)
        if not _could_carry_a_layout(value):
            continue
        place = 0
        for character in value:
            place = place + 1
            kind = 0
            if _is_a_digit(character):
                kind = 1
            if _is_a_letter(character):
                kind = 2
                if character in _HEX_LOWER_LETTERS:
                    lower = lower + 1
                elif character in _HEX_UPPER_LETTERS:
                    upper = upper + 1
                else:
                    return LAYOUT_PLAIN
            if not kind:
                continue
            spot = (len(value), place)
            seen = held[spot] if spot in held else 0
            held[spot] = seen | kind
            if held[spot] == 3:
                traded = True
    if lower + upper < 1 or not traded:
        return LAYOUT_PLAIN
    if upper > lower:
        return LAYOUT_HEX_UPPER
    return LAYOUT_HEX_LOWER


def _layout_mark(character: str, convention: str, filling: bool) -> str:
    """The one mark that stands for one character of a cell.

    ``filling`` says the character is a nought of the cell's zero fill,
    which `layout_form` settles for the whole cell.
    """
    if _is_a_digit(character):
        if filling:
            return LAYOUT_LEADING_ZERO
        if convention == LAYOUT_HEX_LOWER:
            return LAYOUT_LOWER_HEX
        if convention == LAYOUT_HEX_UPPER:
            return LAYOUT_UPPER_HEX
        return LAYOUT_DIGIT
    if _is_a_letter(character):
        if convention == LAYOUT_HEX_LOWER:
            return LAYOUT_LOWER_HEX
        if convention == LAYOUT_HEX_UPPER:
            return LAYOUT_UPPER_HEX
        if "a" <= character <= "z":
            return LAYOUT_LOWER
        return LAYOUT_UPPER
    return character


def layout_form(text: str, convention: str) -> str:
    """The LAYOUT of one record number: its kinds, position by position.

    Every character becomes one mark saying what KIND of character stood
    there -- a figure, an upper-case letter, a lower-case letter, a
    hexadecimal character -- and every mark of `LAYOUT_MARKS`, and every
    single interior space, stands as itself. A UUID
    `a46d6753-ec14-8cb4-8e73-ca47ea90a8f0` in a lower-hexadecimal column
    has the layout `~~~~~~~~-~~~~-~~~~-~~~~-~~~~~~~~~~~~`; a site code
    `NYC-7480` has `@@@-%%%%`; a record number `REC4972605` has
    `@@@%%%%%%%`; a national number `657 240 7282` has `%%% %%% %%%%`;
    and `00282669`, being figures alone with a fill of two noughts, has
    `!!%%%%%%`.

    ONE MARK PER CHARACTER, WHICH IS WHY THE LENGTH RIDES IN THE KEY.
    A layout is exactly as long as the cell it came from, so the census
    of layouts IS the census of lengths, and the length mix NC-9 found
    collapsing -- `{10: 573, 7: 227}` written back as `{7: 799, 10: 1}`
    -- is carried by the same key that carries the shape. Nothing
    separate has to be published for it, and nothing separate can drift
    out of step with it.

    THE ZERO FILL is every nought before the first other figure of a
    cell written in figures alone, the last character excepted, and is
    marked only in a PLAIN column (see `LAYOUT_LEADING_ZERO`).

    A CELL `_could_carry_a_layout` REFUSES HAS NO LAYOUT AT ALL and
    answers the empty string, exactly as a formless cell does in the
    form census, and it is counted nowhere rather than pooled.

    Guarantees: accepts any string; returns a layout built only from
    the six placeholders, `LAYOUT_MARKS` and single interior spaces, or
    "" for a cell this census does not describe. Determinism: the
    answer depends only on the text and the convention. Raises
    TypeError if handed anything that is not a string instance, and
    ValueError for a convention this module does not name. Boundary: no
    figure and no letter of the cell survives into the answer -- only
    what KIND stood at each position, and where the marks between them
    fell. No I/O of any kind.
    """
    if not isinstance(text, str) or not isinstance(convention, str):
        raise TypeError(_NOT_TEXT)
    if convention not in LAYOUT_CONVENTIONS:
        raise ValueError(_NOT_A_LAYOUT_CONVENTION)
    if not _could_carry_a_layout(text):
        return ""
    fill = 0
    if convention == LAYOUT_PLAIN and _all_ascii_digits(text):
        while fill < len(text) - 1 and text[fill] == "0":
            fill = fill + 1
    built = ""
    place = 0
    for character in text:
        built = built + _layout_mark(character, convention, place < fill)
        place = place + 1
    return built


def is_a_layout_form(name: str) -> bool:
    """Whether one census key is a layout: THE one definition of it.

    The producer builds a layout, the loader admits a key and the
    publication guard refuses one, and the form census learned at cost
    what happens when those are three readings of one rule rather than
    three callers of one predicate (review round 2 finding 2). There is
    one definition here and the others call it.

    A layout is one to `LAYOUT_FORM_LIMIT` characters, every one of them
    a placeholder, a mark from the closed list or a single space that
    neither opens nor closes the key, carrying AT LEAST ONE placeholder.
    The last clause is what keeps a key of marks alone out, and with it
    the property that no cell wearing a layout is spelled like any
    layout. AND A ZERO FILL IS A KEY OF FIGURES ALONE: a key holding `!`
    is a run of `!` followed by at least one `%` and nothing else, which
    is the only thing `layout_form` ever writes it as (plan P4-D126).

    THERE IS NO TWO-KINDS RULE HERE, and that is a difference from the
    form census rather than an oversight. `@@@@@` is refused there
    because `length` and the two alphabet counts already say five
    letters. On this role they do not: `min_length` and `max_length`
    give only the two ends, so `%%%%%%%` and `%%%%%%%%%%` on one column
    say how many cells are seven characters and how many are ten --
    the very fact NC-9 found lost -- and `!%%%%%%%` says the zero fill
    besides. A key of one kind carries information here.

    Guarantees: accepts any string; answers only from the characters.
    Raises TypeError if handed anything that is not a string instance.
    No I/O of any kind.
    """
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    if not name or len(name) > LAYOUT_FORM_LIMIT:
        return False
    placeholders = 0
    before = ""
    for character in name:
        if character in _LAYOUT_PLACEHOLDERS:
            placeholders = placeholders + 1
            before = character
            continue
        if character in LAYOUT_MARKS:
            before = character
            continue
        if character == LAYOUT_SPACE and before not in ("", LAYOUT_SPACE):
            before = character
            continue
        return False
    if placeholders < 1 or before == LAYOUT_SPACE:
        return False
    if LAYOUT_LEADING_ZERO not in name:
        return True
    return _is_a_fill_key(name)


def _is_a_fill_key(name: str) -> bool:
    """Whether a key holding `!` is a run of `!` then at least one `%`."""
    place = 0
    while place < len(name) and name[place] == LAYOUT_LEADING_ZERO:
        place = place + 1
    if place < 1 or place >= len(name):
        return False
    while place < len(name):
        if name[place] != LAYOUT_DIGIT:
            return False
        place = place + 1
    return True


def layout_fill(name: str) -> int:
    """How many noughts of zero fill one layout says, 0 for none.

    Raises TypeError if handed anything that is not a string instance.
    No I/O of any kind.
    """
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    fill = 0
    while fill < len(name) and name[fill] == LAYOUT_LEADING_ZERO:
        fill = fill + 1
    return fill


def layout_shallower(name: str) -> str:
    """The layout one nought SHALLOWER than a zero-filled one, or "".

    A key of two or more fill noughts gives up its last `!` for a `%`:
    `!!!%%%%%` gives `!!%%%%%%`. It is the ONE step the census takes
    when a fill depth is too rare to name (contract C6-130, plan
    P4-D126): the rare depth's cells are counted under the next
    shallower depth, which is a true statement about them -- a cell
    filled with three noughts was filled with at least two -- and the
    step stops at one nought, below which a cell is not zero-filled at
    all and nothing shallower is true of it. "" for any key with fewer
    than two fill noughts.

    Raises TypeError if handed anything that is not a string instance.
    No I/O of any kind.
    """
    depth = layout_fill(name)
    if depth < 2:
        return ""
    return name[: depth - 1] + LAYOUT_DIGIT + name[depth:]


def layout_room(name: str) -> int:
    """How many different cells could have worn this layout.

    Each placeholder stands for its own alphabet -- ten figures,
    twenty-six letters of one case, sixteen hexadecimal characters --
    and `LAYOUT_LEADING_ZERO` stands for exactly one character, the
    nought, which is what it says. The marks and the space stand for
    themselves. So a layout is a COUNT of the cells it could have come
    from, and that count is what tells a generator whether it can spell
    as many different values as the layout is asked for.

    Raises TypeError if handed anything that is not a string instance.
    No I/O of any kind.
    """
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    room = 1
    for character in name:
        if character == LAYOUT_DIGIT:
            room = room * 10
        elif character == LAYOUT_UPPER or character == LAYOUT_LOWER:
            room = room * 26
        elif character == LAYOUT_LOWER_HEX or character == LAYOUT_UPPER_HEX:
            room = room * 16
    return room


def layout_supply(name: str) -> int:
    """How many different cells could have been COUNTED under this layout.

    THE CAPACITY THE DISCLOSURE RULE ASKS, which is not the enumeration
    capacity `layout_room` gives (Codex blocker 1 of the extra round,
    2026-09-18; plan P4-D260). `layout_room` counts the spellings a
    generator can build from the marks; this counts the cells
    `layout_form` would put UNDER the key, and on a key of figures alone
    the two differ, because the zero fill takes the leading noughts away
    into a key of their own.

    A key of figures alone -- `!` and `%` and nothing else -- is written
    only under `LAYOUT_PLAIN`, where `layout_form` marks every nought
    before the first other figure, the last character excepted. So the
    first `%` of such a key stands for a figure that is NOT a nought
    whenever another `%` follows it: `%%%` is worn by `100` to `999` and
    never by `012`, which wears `!%%`. Its supply is 900 and not a
    thousand, and `!%%` is 90 and not a hundred. Where the key holds one
    `%` alone that figure is the last character, which the fill rule
    excepts, so every figure stands and the supply is ten.

    MEASURED, AND IT IS WHY THIS EXISTS: 900 record numbers `100` to
    `999` at a floor of eleven published `layout_forms={"%%%": 900}`
    beside `n_distinct` 900, because 1,000 clears 900 plus the floor.
    The census named every one of the 900 cells that wear the layout, so
    the layout's own supply WAS the source's value set, the twin
    generated all 900, and both files validated at exit 0. With the
    supply counted here the layout is refused and its cells are pooled.

    Every other key answers exactly `layout_room`: a mark or a space
    anywhere stops `_all_ascii_digits`, so no fill is marked, and a
    letter or a hexadecimal place is never a nought of a fill.

    Guarantees: accepts a string; returns a whole number of one or more.
    Determinism: a function of the argument. Raises TypeError if handed
    anything that is not a string instance. No I/O of any kind.
    """
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    room = layout_room(name)
    figures = 0
    for character in name:
        if character == LAYOUT_DIGIT:
            figures = figures + 1
        elif character != LAYOUT_LEADING_ZERO:
            return room
    if figures < 2:
        return room
    return room - room // 10


# -- the literal PREFIX of a record number (owner ruling 2026-09-17) ---
#
# THE ONE FRAGMENT A LAYOUT CENSUS MAY CARRY, AND ONLY BY RULING. A
# layout replaces every letter of a cell with a mark saying its case,
# so `P00123`, `REC1234567` and `ABC-1234` came back as `X17879`,
# `FPQ7317879` and `JOD-7879`: measured at 800 rows (landing 2b.15),
# `^P\d{5}$` matched 800 real cells and 30 twin cells, `^REC\d{7}$` 800
# and 0, `^ABC-\d{4}$` 800 and 0, and both files validated at exit 0.
# The owner's ruling of 2026-09-17, item 1, settles clause 3 for this
# case: where every present cell of a declared record number opens with
# the SAME literal text and the column clears the smallest group size,
# that text is published and the twin writes it. It amends contract
# invariants I3 and F3 for this case and no other.

# The key of `layout_prefixes` that says EVERY present cell of the
# column opens with the prefix. It holds lower-case letters, which no
# layout ever holds, so it can never be mistaken for a layout key.
PREFIX_OF_THE_COLUMN = "(column)"


# -- the ROOT of a column of DICOM UIDs (lane CODES-3, plan P4-D428) ---
#
# A DICOM unique identifier is whole numbers joined by points, its first
# arc 0, 1 or 2 and no arc but `0` led by a nought: the grammar
# `[012](\.(0|[1-9]\d*))+` (DICOM PS3.5, section 9.1). Every UID an
# organisation makes opens with the root it was registered under --
# `1.2.840.113619.` is one vendor's -- and a column of them shares it.
# Ruling 1 of the owner (2026-09-17) keeps a literal prefix every cell
# shares; rule 1 of `literal_prefix` stops a prefix before its first
# figure, which no UID root survives (row 19 of the zoo plan: the twin
# lost the root on 600 of 600 cells). So a column EVERY present cell of
# which is a UID with two points or more publishes the organisation's
# root its cells share (`uid_root`) as its `(column)` prefix -- read over
# the WHOLE column only, never over the cells of one layout (Codex's
# review, item 2) -- and nothing else changes: a column holding one cell
# that is not such a UID publishes what it published before.


def _arc_unled(arc: str) -> bool:
    """Whether one arc of a UID is `0` or figures not led by a nought."""
    if not _all_ascii_digits(arc):
        return False
    return arc == "0" or arc[0] != "0"


def _uid_arcs(text: str) -> "list[str] | None":
    """The arcs of a text written as a DICOM UID, or None where it is not one.

    The grammar `[012](\\.(0|[1-9]\\d*))+`: two arcs or more, every one
    figures, the first `0`, `1` or `2`, and no arc but `0` led by a
    nought. A fixed function of the text; no I/O.
    """
    arcs: "list[str]" = []
    current = ""
    for character in text:
        if character == ".":
            arcs += [current]
            current = ""
            continue
        current = current + character
    arcs += [current]
    if len(arcs) < 2 or arcs[0] not in ("0", "1", "2"):
        return None
    for arc in arcs:
        if not _arc_unled(arc):
            return None
    return arcs


def is_a_uid(text: str) -> bool:
    """Whether one cell is a DICOM UID with at least two points (plan P4-D428).

    Raises TypeError for anything that is not a string. No I/O.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    arcs = _uid_arcs(text)
    return arcs is not None and len(arcs) >= 3


def is_a_uid_root(text: str) -> bool:
    """Whether a prefix is a UID's root: two arcs or more of the grammar and a closing point.

    The one prefix of figures `is_a_literal_prefix` admits (plan
    P4-D428). Raises TypeError for anything that is not a string. No
    I/O.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    if len(text) < 2 or text[len(text) - 1] != ".":
        return False
    return _uid_arcs(text[: len(text) - 1]) is not None


def uid_root(values: "list[str]") -> str:
    """The root every one of ``values`` opens with, where every one is a UID; else "".

    THE ORGANISATION'S ROOT THE CELLS SHARE (plan P4-D428). The longest
    opening every value shares is cut back to its last point, so no arc is
    ever published in part -- `literal_prefix`'s rule 3, no half a run,
    read for figures -- and then before its first arc that could be a
    serial number, a timestamp or a random number
    (`_root_of_the_organisation`), so no study, series or device is named.
    Where every value is a UID (`is_a_uid`) and what is left is a root of
    two arcs or more (`is_a_uid_root`), it is the answer; otherwise "".

    Guarantees: a fixed function of the list. Raises TypeError for
    anything that is not a list of strings. No I/O.
    """
    if not isinstance(values, list):
        raise TypeError(_NOT_TEXT)
    if not values:
        return ""
    common = ""
    first = True
    for value in values:
        if not isinstance(value, str):
            raise TypeError(_NOT_TEXT)
        if not is_a_uid(value):
            return ""
        if first:
            common = value
            first = False
            continue
        place = 0
        while (
            place < len(common)
            and place < len(value)
            and common[place] == value[place]
        ):
            place = place + 1
        common = common[:place]
    cut = -1
    for place in range(len(common)):
        if common[place] == ".":
            cut = place
    if cut < 0:
        return ""
    common = _root_of_the_organisation(common[: cut + 1])
    if not is_a_uid_root(common) or len(common) >= LAYOUT_FORM_LIMIT:
        return ""
    return common


# THE ROOT ENDS BEFORE THE FIRST ARC THAT COULD NAME A STUDY, A SERIES, A
# DEVICE OR A MOMENT (skeptic 1 of lane CODES-3, item 1, a HIPAA blocker;
# the orchestrator's ruling of 2026-10-23 16:56). The arcs every cell
# shares are the root only while one organisation made them: SOP UIDs of
# one series share the series UID, and published whole it named the series
# and the twin then wrote 278 of 600 real SOP UIDs. A registered root and
# its product arcs are short; a serial number, a timestamp or a random
# number is five figures or more. So the root is cut at the last point
# before the first arc of FIVE figures or more, except the one
# organisation arc that directly follows the ANSI branch `1.2.840.` (GE's
# 113619, the DICOM standard's 10008): GE's `1.2.840.113619.2.55.3.` and
# dcmtk's `1.2.276.0.` stand, and Siemens' `1.3.12.2.1107.5.2.32.35162.`
# is cut to `1.3.12.2.1107.5.2.32.` (35162 is a scanner serial).
#
# ...AND AT MOST THREE ARCS AFTER THE ORGANISATION ARC (the verify of lane
# CODES-3's repair 1, finding 1, a HIPAA case; an amendment of the
# ruling's cut, stated in P4-D428): a serial, a date or a time may be
# written in four figures or fewer -- `...2.55.3.4021.1015.1230.`, a site
# arc, then month-day and hour-minute, is one study's UID -- and the
# five-figure cut cannot see it (measured: 332 of 600 real instance UIDs
# in the twin). The organisation arc is the arc after `1.2.840.`,
# otherwise the first arc of four figures or more; a vendor's product
# arcs after it are three at most (GE's `2.55.3`, Siemens' `5.2.32`), so
# every root named above stands as it is.
#
# ...AND, AFTER THE ORGANISATION ARC, ONLY ARCS OF AT MOST THREE FIGURES;
# AND NO MORE THAN FIVE ARCS WHERE NO ORGANISATION ARC IS FOUND (the
# verify of lane CODES-3's repair 2, finding 1, a HIPAA case; the
# orchestrator's LANE CODES-3 ADDENDUM 3 of 2026-10-24 13:00, a second
# amendment stated in P4-D428). A vendor writing one product arc lets the
# three-arc cap keep two study arcs: `1.2.840.113619.2.4021.1015.1230.<k>`
# published `1.2.840.113619.2.4021.1015.`, a site arc and a month-day; so
# the first arc of four figures or more after the organisation arc ends
# the root, giving `1.2.840.113619.2.`. A root whose arcs are all short
# finds no organisation arc and was never cut: `1.2.276.0.12.34.56.<k>`
# published `1.2.276.0.12.34.56.`, the study UID, and the twin wrote 332
# of 600 real UIDs; so where no organisation arc has come by the fifth arc
# the root ends there, giving `1.2.276.0.12.`. GE's `1.2.840.113619.2.55.3.`,
# Siemens' `1.3.12.2.1107.5.2.32.`, dcmtk's `1.2.276.0.` and pydicom's
# `1.2.826.0.1.` stand as they are.
#
# The joint ISO-ITU branch for United States organisations, `2.16.840.1.`,
# is read as the ANSI branch is: its next arc is an organisation's (HL7's
# 113883), so `2.16.840.1.113883.6.96`, a code system's identifier, keeps
# its root whole and leaves nothing after it.
_ROOT_ARC_FIGURES_AT_MOST = 4
_ANSI_BRANCH = ("1", "2", "840")
_ORGANISATION_BRANCHES = (_ANSI_BRANCH, ("2", "16", "840", "1"))
_ORGANISATION_ARC_FIGURES_AT_LEAST = 4
_ARCS_AFTER_THE_ORGANISATION_AT_MOST = 3
_FIGURES_AFTER_THE_ORGANISATION_AT_MOST = 3
_ARCS_WITHOUT_AN_ORGANISATION_AT_MOST = 5


def _root_of_the_organisation(root: str) -> str:
    """A UID root cut before its first arc that could be a serial (P4-D428)."""
    if not isinstance(root, str):
        raise TypeError(_NOT_TEXT)
    arcs = root[: len(root) - 1].split(".") if root.endswith(".") else []
    kept = ""
    organisation_at = -1
    for place, arc in enumerate(arcs):
        ansi = False
        for branch in _ORGANISATION_BRANCHES:
            ansi = ansi or (place == len(branch) and tuple(arcs[:place]) == branch)
        if len(arc) > _ROOT_ARC_FIGURES_AT_MOST and not ansi:
            break
        if organisation_at >= 0 and (
            place - organisation_at > _ARCS_AFTER_THE_ORGANISATION_AT_MOST
            or len(arc) > _FIGURES_AFTER_THE_ORGANISATION_AT_MOST
        ):
            break
        if organisation_at < 0 and place >= _ARCS_WITHOUT_AN_ORGANISATION_AT_MOST:
            break
        if organisation_at < 0 and (
            ansi or len(arc) >= _ORGANISATION_ARC_FIGURES_AT_LEAST
        ):
            organisation_at = place
        kept = kept + arc + "."
    return kept


def uid_after_the_organisation(uid: str) -> "list[str]":
    """The arcs of a UID after its organisation's root (`_root_of_the_organisation`).

    What could name a study, a series, an image or a moment (plan
    P4-D428). Raises TypeError for a non-string. No I/O.
    """
    if not isinstance(uid, str):
        raise TypeError(_NOT_TEXT)
    root = _root_of_the_organisation(uid + ".")
    rest = uid[len(root):]
    return rest.split(".") if rest else []


def uid_room(tail: str) -> int:
    """How many tails a UID's layout after its root can spell, no arc led by a nought.

    THE ROOM THE TWIN HAS (Codex's review of lane CODES-3, item 1). Under
    a published UID root the twin refuses every filling with an arc led
    by a nought (`uid_unled`), so `%%%` spells 900 arcs and not a
    thousand: an arc of one figure ten, of w figures nine times ten to
    the w - 1. A tail holding a mark other than figures and points
    answers `layout_room`. Raises TypeError for a non-string. No I/O.
    """
    if not isinstance(tail, str):
        raise TypeError(_NOT_TEXT)
    room = 1
    width = 0
    for mark in tail + ".":
        if mark == ".":
            room = room * (10 if width <= 1 else 9 * 10 ** (width - 1))
            width = 0
            continue
        if mark != LAYOUT_DIGIT:
            return layout_room(tail)
        width = width + 1
    return room


# A RECORD NUMBER WRITTEN AS A DECIMAL (lane CODES-3, plan P4-D428): a
# layout of figures, marks between thousands, one point and figures --
# Cerner's `%%%%%%%%.%%`, `%%,%%%,%%%.%%` grouped -- whose cells are all
# whole is written with `0` at every place after the point, so it spells
# only as many cells as the figures before the point.
_GROUP_MARKS = ","


def whole_places_layout(layout: str) -> str:
    """A layout of figures, one point and figures, with `0` after the point (P4-D428).

    Only the figure marks `%`, the zero fill `!` and a mark between
    thousands may stand before the point, and only `%` after it; every
    other layout is returned as it is. Raises TypeError for a non-string.
    No I/O.
    """
    if not isinstance(layout, str):
        raise TypeError(_NOT_TEXT)
    point = -1
    for place in range(len(layout)):
        mark = layout[place]
        if mark == ".":
            if point >= 0:
                return layout
            point = place
        elif mark == LAYOUT_LEADING_ZERO or mark in _GROUP_MARKS:
            if point >= 0:
                return layout
        elif mark != LAYOUT_DIGIT:
            return layout
    if point < 1 or point == len(layout) - 1 or layout[point - 1] != LAYOUT_DIGIT:
        return layout
    return layout[: point + 1] + "0" * (len(layout) - point - 1)


def noughts_after_the_point(text: str) -> bool:
    """Whether a text holds one point or more and only noughts after its last one (P4-D428).

    `31000000.00` and `100.0` do; `31000000`, `12.50` and `12.` do not.
    Raises TypeError for a non-string. No I/O.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    point = -1
    for place in range(len(text)):
        if text[place] == ".":
            point = place
    if point < 0 or point == len(text) - 1:
        return False
    for character in text[point + 1:]:
        if character != "0":
            return False
    return True


def whole_places_room(layout: str) -> int:
    """How many cells a whole-places layout spells: the room before its point."""
    if not isinstance(layout, str):
        raise TypeError(_NOT_TEXT)
    if whole_places_layout(layout) == layout:
        return layout_room(layout)
    return layout_room(layout[: layout.find(".")])


def uid_unled(text: str) -> bool:
    """Whether no arc of a text written in points is led by a nought, `0` aside.

    What the twin of a column publishing a UID root asks of every cell it
    writes (plan P4-D428): a filled layout steps its figures freely, and
    `%%%` filled at a step whose first figure is nought spells `012`, an
    arc the grammar forbids. Raises TypeError for a non-string. No I/O.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    current = ""
    for character in text + ".":
        if character == ".":
            if len(current) > 1 and current[0] == "0":
                return False
            current = ""
            continue
        current = current + character
    return True


# -- THE EXCLUSION OF A RECORD NUMBER'S LAYOUT (lane ID-ROOM, plan P4-D432)
#
# NO TWIN IDENTIFIER CELL NAMES A REAL ONE, BY CONSTRUCTION. The twin of a
# declared or answered identifier draws its free figures and letters in
# its column's own layouts and reads no real value, so where the real
# values fill a layout densely a twin cell equalled a real one by chance:
# measured on CODES-3's final head at 20,000 rows, `1.2.752.24.7.1.<k>`
# wrote 1,022 real UIDs, Cerner record numbers of three widths 214, rsIDs
# 15, and the count grew with the rows. The profile, which reads the real
# column, therefore publishes beside each named layout an EXCLUSION: the
# layout with one placeholder (or, on a layout too densely filled for one,
# several spellings of a block) written as a character no real cell holds
# there, READ ON THE MERGED KEY (`merged_key`): the one form the product
# itself counts a person by (plan P4-D406), so `P0013736` and `P13736`,
# `009297784` and `9297784`, `P-1` and `p1` are one key. And beside every
# identifier block it publishes the SPILL: the column's prefix and figures,
# one character longer than the published longest value, which no real
# cell's merged key reaches. Every twin cell either wears an excluded
# template with its merged key read place for place, or is at least as
# long, merged, as the spill, so its merged key is no real cell's.

# THE MOST EXCLUSIONS ONE LAYOUT CARRIES (lane ID-ROOM, plan P4-D432). A
# layout whose real values leave no one spelling of a block room enough
# for the twin's values carries several spellings of one block, each no
# real cell holds; past this many it carries none, and its values are
# written wider. The description stays short and the number of spellings
# a reader is told some real cell holds stays small.
EXCLUSIONS_AT_MOST = 32

# The key of `layout_exclusions` naming the spill layout. It holds
# lower-case letters, which no layout holds, as `(column)` does.
EXCLUSION_SPILL = "(spill)"

_EXCLUSION_ALPHABETS = {
    LAYOUT_DIGIT: "0123456789",
    LAYOUT_UPPER: "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
    LAYOUT_LOWER: "abcdefghijklmnopqrstuvwxyz",
    LAYOUT_LOWER_HEX: "0123456789abcdef",
    LAYOUT_UPPER_HEX: "0123456789ABCDEF",
}


def exclusion_alphabet(mark: str) -> str:
    """The characters one placeholder of a layout stands for, "" for any other mark.

    `%` ten figures, `@` and `&` the letters of one case, `~` and `^`
    the sixteen hexadecimal characters of one case; the zero fill `!`
    stands for the nought alone and is never excluded (plan P4-D432).
    Raises TypeError for a non-string. No I/O.
    """
    if not isinstance(mark, str):
        raise TypeError(_NOT_TEXT)
    return _EXCLUSION_ALPHABETS[mark] if mark in _EXCLUSION_ALPHABETS else ""


# THE OPENINGS NO REAL RUN OF FIGURES OPENS WITH (plan P4-D442; lane HB's
# verify, finding 1): a free-text block's `figure_openings` maps each merged
# width of a run of figures, `FIGURE_RUN_KEY_WIDTH` figures or more, written in
# base ten, to one to `FIGURE_OPENING_DEPTH` figures no real run of that width
# opens with, the first never a nought and fewer than the width, or to nothing
# where none was found. The producer, the loader and the twin share these.
# FOUR FIGURES SINCE LANE HB'S CLOSE ROUND (LANE HB RULINGS 6, item 4): a
# register of keys 1000 to 4999 between marks was written back whole.
FIGURE_RUN_KEY_WIDTH = 4
FIGURE_OPENING_DEPTH = 4
# THE ONE KEY UNDER THAT WIDTH: `3`, beside nothing, says a run of four figures
# or more whose merged figures are fewer than four is real (`0000123`), so a
# made-up run led by noughts could equal one and none is written.
FIGURE_RUN_PADDED_NARROW = 3
# The widest run of figures a width of `figure_openings` may name.
FIGURE_RUN_WIDEST = 4096


def is_a_figure_width(text: str) -> bool:
    """Whether a text is a key of `figure_openings`: a merged width written in base ten, three to 4,096 (P4-D442).

    Raises TypeError for a non-string. No I/O.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    if not text or len(text) > 4 or text[0] == "0":
        return False
    for character in text:
        if not _is_a_digit(character):
            return False
    return FIGURE_RUN_PADDED_NARROW <= int(text) <= FIGURE_RUN_WIDEST


def is_a_figure_opening(width: int, text: str) -> bool:
    """Whether a text is the opening `figure_openings` may name beside ``width`` (P4-D442).

    Nothing, or one to `FIGURE_OPENING_DEPTH` ASCII figures, fewer than
    ``width``, the first never a nought, or several single figures so joined
    by `|`, each at most once (so nine at most: Codex's review of lane HB's
    close round, item 6, a description of one opening of 100,000 `9`s
    loaded and made the walk ask each copy in turn). Raises TypeError for a
    non-string. No I/O.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    if not text:
        return True
    if width == FIGURE_RUN_PADDED_NARROW:
        return False
    choices = figure_opening_choices(text)
    seen: "dict[str, bool]" = {}
    for choice in choices:
        if (
            not choice
            or len(choice) > FIGURE_OPENING_DEPTH
            or len(choice) >= width
            or choice[0] == "0"
            or (len(choices) > 1 and len(choice) > 1)
            or choice in seen
        ):
            return False
        seen[choice] = True
        for character in choice:
            if not _is_a_digit(character):
                return False
    return True


def figure_opening_choices(opening: str) -> "list[str]":
    """The openings one value of `figure_openings` names (P4-D442): one, or several single figures joined by `|`.

    Raises TypeError for a non-string. No I/O.
    """
    if not isinstance(opening, str):
        raise TypeError(_NOT_TEXT)
    choices: "list[str]" = []
    start = 0
    for place in range(len(opening) + 1):
        if place == len(opening) or opening[place] == "|":
            choices += [opening[start:place]]
            start = place + 1
    return choices


def is_a_layout_exclusion(text: str) -> bool:
    """Whether a text could be an exclusion: a layout with some placeholders written out.

    One to `LAYOUT_FORM_LIMIT` characters, each a placeholder, a mark of
    `LAYOUT_MARKS`, a single interior space, an ASCII figure or an ASCII
    letter, with at least one figure or letter (plan P4-D432). Every
    place written out is one NO real cell of its layout holds there, so
    an exclusion with no placeholder left -- a layout of one value, `-3`
    on every cell, excluded as `-9` -- is spelled as no real cell is.
    Which layout it excludes is asked by `excludes_the_layout`. Raises
    TypeError for a non-string. No I/O.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    if not text or len(text) > LAYOUT_FORM_LIMIT:
        return False
    written = 0
    before = ""
    for character in text:
        if _is_a_digit(character) or _is_a_letter(character):
            written = written + 1
        elif character == LAYOUT_SPACE:
            if before in ("", LAYOUT_SPACE):
                return False
        elif character not in _LAYOUT_PLACEHOLDERS and character not in LAYOUT_MARKS:
            return False
        before = character
    return written > 0 and before != LAYOUT_SPACE


def excludes_the_layout(layout: str, exclusion: str) -> bool:
    """Whether ``exclusion`` is ``layout`` with one placeholder or more written out (P4-D432).

    As long as the layout; at every place either the layout's own
    character, or, where the layout holds a placeholder other than the
    zero fill, one character of that placeholder's alphabet; and at
    least one place written out. Raises TypeError for a non-string. No
    I/O.
    """
    if not isinstance(layout, str) or not isinstance(exclusion, str):
        raise TypeError(_NOT_TEXT)
    if len(layout) != len(exclusion) or not is_a_layout_form(layout):
        return False
    if not is_a_layout_exclusion(exclusion):
        return False
    written = 0
    for place in range(len(layout)):
        mark = layout[place]
        character = exclusion[place]
        if character == mark:
            continue
        if character not in exclusion_alphabet(mark):
            return False
        written = written + 1
    return written > 0


def layout_template(layout: str, prefix: str, whole_places: bool) -> str:
    """The TEMPLATE the twin fills for one layout (method G9.6a, plan P4-D432).

    The layout with its opening marks written as ``prefix`` (owner ruling
    of 2026-09-17, item 1), and, where ``whole_places``, a layout of
    figures, one point and figures written with `0` after the point
    (`whole_places_layout`, plan P4-D428): the one reading the generator
    and the profile both ask, so an exclusion is chosen among the places
    the twin really fills. Raises TypeError for a non-string. No I/O.
    """
    if not isinstance(layout, str) or not isinstance(prefix, str):
        raise TypeError(_NOT_TEXT)
    written = prefix + layout[len(prefix):] if prefix else layout
    if whole_places:
        written = whole_places_layout(written)
    return written


def folded_layout(layout: str) -> str:
    """A layout with every letter mark in its lower case: the layout of a folded cell (P4-D432).

    `@` reads `&` and `^` reads `~`, so a cell and its case flip share it.
    Raises TypeError for a non-string. No I/O.
    """
    if not isinstance(layout, str):
        raise TypeError(_NOT_TEXT)
    return layout.replace(LAYOUT_UPPER, LAYOUT_LOWER).replace(
        LAYOUT_UPPER_HEX, LAYOUT_LOWER_HEX
    )


def written_excluded(template: str, exclusion: str) -> str:
    """A template with an exclusion's written characters standing in it (P4-D432).

    At every place where ``exclusion`` holds a figure or a letter and
    ``template`` a placeholder, the character; every other place keeps
    the template's own. A template and an exclusion of different lengths
    leave the template as it is. Raises TypeError for a non-string. No
    I/O.
    """
    if not isinstance(template, str) or not isinstance(exclusion, str):
        raise TypeError(_NOT_TEXT)
    if len(template) != len(exclusion):
        return template
    written = ""
    for place in range(len(template)):
        mark = template[place]
        character = exclusion[place]
        if exclusion_alphabet(mark) and character in exclusion_alphabet(mark):
            written = written + character
        else:
            written = written + mark
    return written


def widened_layout(
    layout: str, opening: int, wanted: int, limit: int, at_the_end: bool = False
) -> str:
    """``layout`` with ``wanted`` placeholders more, or "" past ``limit`` characters (P4-D432).

    THE LAYOUT A VALUE IS WRITTEN WIDER IN. Copies of `%` are inserted
    before the first `%` at or after place ``opening`` (the end of a
    published prefix or UID root): a record number gains leading figures,
    a UID's first drawn arc more figures. A layout of figures and points
    alone with two points or more that opens with a one-figure arc and
    has no opening -- a UID with no published root -- is widened in its
    SECOND arc, so its first arc keeps the grammar's one figure (skeptic
    1 of lane ID-ROOM, item 4). A layout holding no `%` there takes copies
    of its first placeholder after the opening instead. With
    ``at_the_end`` (`is_a_decimal_layout`, a number that is not whole) the
    figures go after its last figure, so the value's magnitude, and that
    it is no whole number, stay. "" where the widened layout would pass
    ``limit`` characters, where ``wanted`` is under one, or where the
    layout has no placeholder after the opening. Raises TypeError for a
    non-string or a non-whole number. No I/O.
    """
    if not isinstance(layout, str):
        raise TypeError(_NOT_TEXT)
    if (
        not isinstance(opening, int)
        or not isinstance(wanted, int)
        or not isinstance(limit, int)
    ):
        raise TypeError(_NOT_TEXT)
    if wanted < 1 or len(layout) + wanted > limit:
        return ""
    if at_the_end and is_a_decimal_layout(layout):
        return layout + LAYOUT_DIGIT * wanted
    start = max(opening, 0)
    if start == 0 and _reads_as_a_rootless_uid(layout):
        start = layout.find(".") + 1
    at = -1
    for place in range(start, len(layout)):
        if layout[place] == LAYOUT_DIGIT:
            at = place
            break
    mark = LAYOUT_DIGIT
    if at < 0:
        for place in range(start, len(layout)):
            if exclusion_alphabet(layout[place]):
                at = place
                mark = layout[place]
                break
    if at < 0:
        return ""
    return layout[:at] + mark * wanted + layout[at:]


def is_a_decimal_layout(layout: str) -> bool:
    """Whether a layout is a decimal number's: an optional sign, figures, one point, figures (P4-D432)."""
    if not isinstance(layout, str):
        raise TypeError(_NOT_TEXT)
    body = layout[1:] if layout[:1] in ("-", "+") else layout
    point = body.find(".")
    if point < 1 or point == len(body) - 1:
        return False
    for place in range(len(body)):
        if place != point and body[place] != LAYOUT_DIGIT:
            return False
    return True


def _reads_as_a_rootless_uid(layout: str) -> bool:
    """Whether a layout is figures and points alone, two points or more, opening `%.` (P4-D432)."""
    points = 0
    for character in layout:
        if character == ".":
            points = points + 1
        elif character != LAYOUT_DIGIT:
            return False
    return points >= 2 and layout[:2] == LAYOUT_DIGIT + "."


def first_arc_places(template: str) -> int:
    """How many opening places of a template are a rootless UID's first arc, else 0 (P4-D432).

    A UID's first arc is `0`, `1` or `2` (the grammar
    `[012](\\.(0|[1-9]\\d*))+`), so an exclusion never writes it and no
    widening reaches it (skeptic 1 of lane ID-ROOM, item 4).
    """
    if not isinstance(template, str):
        raise TypeError(_NOT_TEXT)
    if _reads_as_a_rootless_uid(template):
        return template.find(".")
    return 0


def merged_key(text: str) -> str:
    """One cell's MERGED KEY: the form the product counts a subject by (plan P4-D406).

    The cell folded (`folded`), every character of the ASCII range that
    is neither a letter nor a figure dropped (one outside it is kept),
    and every zero that opens a run of figures dropped (a run of zeros
    alone stays one zero): `REC-0007`, `rec7` and `Rec 7` are all `rec7`.
    `profile.subject_keys` counts people by it, and lane ID-ROOM's
    exclusions are read on it, so a twin key names no real person written
    another way (skeptic 1 of lane ID-ROOM, item 3). A fixed function of
    the text. Raises TypeError for a non-string. No I/O.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    kept = ""
    zeros = False
    started = False
    for character in folded(text):
        if "0" <= character <= "9":
            if started or character != "0":
                kept = kept + character
                started = True
            else:
                zeros = True
            continue
        if zeros and not started:
            kept = kept + "0"
        zeros = False
        started = False
        if "a" <= character <= "z" or character > "\x7f":
            kept = kept + character
    if zeros and not started:
        kept = kept + "0"
    return kept


def merged_places(template: str) -> "tuple[int, ...]":
    """Where each place of a template stands in its fillings' merged key, -1 where nowhere (P4-D432).

    Read off the template as `merged_key` reads a cell, every placeholder
    a figure other than a nought or a letter, the zero fill a nought and
    every other character itself: a placeholder always stands in the key,
    a mark never, a zero fill only where it is a run of noughts alone. A
    FILLING whose merged key is `projected` -- the characters at the
    places that stand, in order -- holds at each such place the character
    its key holds there: one that drops a nought the template does not
    (a nought opening a run of figures) is not one. Raises TypeError for a
    non-string. No I/O.
    """
    if not isinstance(template, str):
        raise TypeError(_NOT_TEXT)
    stands = _merged_stands(template)
    found: "list[int]" = []
    for _place in range(len(template)):
        found += [-1]
    for index in range(len(stands)):
        if found[stands[index]] < 0:
            found[stands[index]] = index
    return tuple(found)


def _merged_stands(template: str) -> "list[int]":
    """The place each character of a template's fillings' merged key comes from, in order."""
    stands: "list[int]" = []
    zeros = False
    started = False
    lone = -1
    for place in range(len(template)):
        mark = template[place]
        written = folded(mark)
        if mark in (LAYOUT_DIGIT, LAYOUT_LOWER_HEX, LAYOUT_UPPER_HEX):
            written = "1"
        elif mark in (LAYOUT_UPPER, LAYOUT_LOWER):
            written = "a"
        elif mark == LAYOUT_LEADING_ZERO:
            written = "0"
        for character in written:
            if "0" <= character <= "9":
                if started or character != "0":
                    stands += [place]
                    started = True
                elif not zeros:
                    zeros = True
                    lone = place
                continue
            if zeros and not started:
                stands += [lone]
            zeros = False
            started = False
            if "a" <= character <= "z" or character > "\x7f":
                stands += [place]
    if zeros and not started:
        stands += [lone]
    return stands


def merged_length(template: str) -> int:
    """How long the merged key of every filling `projected` reads is (P4-D432).

    Read as `merged_places` reads the template. Raises TypeError for a
    non-string. No I/O.
    """
    if not isinstance(template, str):
        raise TypeError(_NOT_TEXT)
    return len(_merged_stands(template))


def projected(text: str, places: "tuple[int, ...]") -> str:
    """The characters of a filling at the places `merged_places` stands, folded, in order (P4-D432).

    Equal to the filling's `merged_key` exactly where the filling drops no
    nought the template does not, so each place written stands where its
    key holds it. "" for a text of another length. Raises TypeError for a
    non-string. No I/O.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    if len(text) != len(places):
        return ""
    order: "list[tuple[int, int]]" = []
    for place in range(len(places)):
        if places[place] >= 0:
            order += [(places[place], place)]
    written = ""
    for _index, place in sorted(order):
        written = written + text[place].casefold()
    return written


def is_a_spill_layout(text: str) -> bool:
    """Whether a text could be a spill: an opening of a prefix's marks and then figures (P4-D432).

    Any length: the spill is one character longer than the column's
    published longest value, which may pass `LAYOUT_FORM_LIMIT`. Raises
    TypeError for a non-string. No I/O.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    if not text or text[len(text) - 1] != LAYOUT_DIGIT:
        return False
    for character in text:
        if not (
            character in _LAYOUT_PLACEHOLDERS
            or character in LAYOUT_MARKS
            or character == LAYOUT_SPACE
            or _is_a_digit(character)
            or _is_a_letter(character)
        ):
            return False
    return True


def literal_prefix(values: "list[str]", convention: str) -> str:
    """The literal text every one of ``values`` opens with, or "".

    THE ONE DEFINITION (owner ruling 2026-09-17, item 1; contract 7.12a).
    The producer asks it of a column's present cells and of the cells of
    each named layout, and nothing else restates it. The prefix is the
    longest opening every value shares, cut back by four rules, each of
    which keeps what is published a label the column's writer put in
    front of the number rather than part of anybody's number:

    1. NO FIGURE. It stops before the first figure, so `P00123` beside
       `P00456` publishes `P` and not `P00`: the noughts are part of
       the number, and saying every number is below a thousand is a fact
       about values.
    2. A FIGURE OR A LETTER OF EVERY VALUE STANDS AFTER IT, so no value
       is ever published whole -- not even as a prefix and the marks its
       layout already names: `no#` in front of every `no##` would be.
    3. NO HALF A RUN OF LETTERS. Where it ends in a letter and some value
       goes on with another letter, it is cut back to the last character
       that is not a letter: `REC` beside `REX` publishes nothing, and
       `ST-A123` beside `ST-B456` publishes `ST-`.
    4. ONLY CHARACTERS A LAYOUT CARRIES AS THEY ARE: ASCII letters, the
       marks of `LAYOUT_MARKS`, and a single space that does not open the
       prefix or stand beside another. An opening holding anything else
       publishes nothing, and so does one holding no letter at all,
       because marks alone are already in the layout.

    A HEXADECIMAL COLUMN IS READ UNDER RULE 3 AND NOT BARRED (plan
    P4-D233, closing the limit P4-D202 put to the owner). Every letter
    of such a column is one of `abcdef` in either case, so every letter
    is a figure of base sixteen and rule 3 -- no half a run of figures
    -- cuts the opening back to the last character that is NOT one. A
    prefix there therefore always ends in a mark: 800 cells of `DE-`
    and six hexadecimal figures publish `DE-`, where `ab12` beside
    `ab34` still publishes nothing, because `ab` is half a number.
    Nothing else about the rules changes, and `is_a_literal_prefix`
    admits the same text whatever the column.

    Guarantees: accepts a list of strings and a member of
    `LAYOUT_CONVENTIONS`; returns "" or a string satisfying
    `is_a_literal_prefix`. Determinism: a function of the arguments.
    Raises TypeError for anything that is not a list of strings. No I/O
    of any kind.
    """
    if not isinstance(values, list):
        raise TypeError(_NOT_TEXT)
    if convention not in LAYOUT_CONVENTIONS or not values:
        return ""
    common = ""
    shortest = -1
    first = True
    for value in values:
        if not isinstance(value, str):
            raise TypeError(_NOT_TEXT)
        # Where this value's last figure or letter stands: the prefix
        # must end before it (rule 2).
        last = -1
        place = 0
        for character in value:
            if _is_a_digit(character) or _is_a_letter(character):
                last = place
            place = place + 1
        if first:
            common = value
            shortest = last
            first = False
            continue
        shortest = min(shortest, last)
        place = 0
        while (
            place < len(common)
            and place < len(value)
            and common[place] == value[place]
        ):
            place = place + 1
        common = common[:place]
    place = 0
    while place < len(common) and not _is_a_digit(common[place]):
        place = place + 1
    common = common[: min(place, max(shortest, 0))]
    while common and _is_a_letter(common[len(common) - 1]):
        goes_on = False
        for value in values:
            if _is_a_letter(value[len(common)]):
                goes_on = True
        if not goes_on:
            break
        common = common[: len(common) - 1]
    # RULE 3 IN A HEXADECIMAL COLUMN. There a letter is a figure of base
    # sixteen, so a prefix ending in one ends inside a number and is cut
    # back to the last character that is not a figure of the base.
    if convention != LAYOUT_PLAIN:
        while common and _is_a_hex_figure(common[len(common) - 1]):
            common = common[: len(common) - 1]
    if not is_a_literal_prefix(common):
        return ""
    return common


def _is_a_hex_figure(character: str) -> bool:
    """Whether one character is a figure of base sixteen, in either case.

    A hexadecimal column's letters are all inside `abcdef`
    (`layout_convention`), so this asks the same question of a letter
    whichever case the column's marks say.
    """
    return (
        _is_a_digit(character)
        or character in _HEX_LOWER_LETTERS
        or character in _HEX_UPPER_LETTERS
    )


def is_a_literal_prefix(text: str) -> bool:
    """Whether one published prefix is text `literal_prefix` can write.

    One to `LAYOUT_FORM_LIMIT` less one characters, every one an ASCII
    letter, a mark of `LAYOUT_MARKS` or a single space that does not open
    it and does not follow another space, with at least one letter and no
    figure. The producer, the loader and the publication guard ask this
    one predicate. A key carrying a placeholder is refused here, so no
    prefix can be read as a layout.

    Raises TypeError if handed anything that is not a string instance.
    No I/O of any kind.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    if not text or len(text) >= LAYOUT_FORM_LIMIT:
        return False
    # ...AND A DICOM UID'S ROOT, figures and points, which `uid_root`
    # writes only over a column every cell of which is a UID (lane
    # CODES-3, plan P4-D428). Everywhere else a prefix still holds a
    # letter and no figure.
    if is_a_uid_root(text):
        return True
    letters = 0
    before = ""
    for character in text:
        if _is_a_letter(character):
            letters = letters + 1
        elif character == LAYOUT_SPACE:
            if before in ("", LAYOUT_SPACE):
                return False
        elif character not in LAYOUT_MARKS:
            return False
        before = character
    return letters >= 1


def prefix_layout(text: str, convention: str) -> str:
    """The layout a column gives a literal prefix, mark by mark.

    Every letter takes the mark its own column's convention gives it --
    `LAYOUT_UPPER` or `LAYOUT_LOWER` by its case in a plain column, the
    column's hexadecimal mark in a hexadecimal one (plan P4-D233) --
    and every other character stands as itself, so a prefix belongs to
    a layout exactly where the layout opens with this. It is
    `layout_form`'s own reader, asked character by character, so the
    two can never drift: `REC` under a plain column is `@@@` and `DE-`
    under a lower-hexadecimal one is `~~-`.

    Raises TypeError if handed anything that is not a string instance,
    and ValueError for a convention this module does not name. No I/O
    of any kind.
    """
    if not isinstance(text, str) or not isinstance(convention, str):
        raise TypeError(_NOT_TEXT)
    if convention not in LAYOUT_CONVENTIONS:
        raise ValueError(_NOT_A_LAYOUT_CONVENTION)
    built = ""
    for character in text:
        built = built + _layout_mark(character, convention, False)
    return built


def template_layout(template: str, convention: str) -> str:
    """The layout a template's fillings wear: `prefix_layout`, its opening noughts the zero fill where it is figures alone (P4-D442).

    `layout_form` marks a zero fill only in a cell of figures alone in a
    plain column, so a one-key template a list column's key is kept off the
    real by (`09%%%%%`, lane HB's verify, finding 2) wears `!%%%%%%`, not
    the layout it was published for. Every other template is `prefix_layout`'s
    answer. A fixed function of the two. Raises as `prefix_layout` does. No
    I/O.
    """
    built = prefix_layout(template, convention)
    fill = 0
    if convention == LAYOUT_PLAIN:
        for character in template:
            if character != LAYOUT_DIGIT and not _is_a_digit(character):
                return built
        while fill < len(template) - 1 and template[fill] == "0":
            fill = fill + 1
    return LAYOUT_LEADING_ZERO * fill + built[fill:]


def noughts_dropped(template: str) -> str:
    """A template with every nought that opens a run of figures dropped, as `merged_key` drops them (P4-D442).

    Two list templates `@09%%%` and `@009%%%` fill to one merged key at one
    step, so they spend one room. A fixed function of the text. Raises
    TypeError for a non-string. No I/O.
    """
    if not isinstance(template, str):
        raise TypeError(_NOT_TEXT)
    kept = ""
    started = False
    for character in template:
        if character == "0" and not started:
            continue
        started = character == LAYOUT_DIGIT or _is_a_digit(character)
        kept = kept + character
    return kept


def leaves_its_layout(layout: str, exclusion: str) -> bool:
    """Whether a layout's exclusion writes its fillings in the zero-fill layout, not its own (P4-D442).

    A layout of figures alone with no zero fill, its exclusion opening with
    a nought (`template_layout`). Its census entry is then one the twin
    gives up by construction (validation method V4.1-A1). A fixed function
    of the two. Raises TypeError for a non-string. No I/O.
    """
    if not isinstance(layout, str) or not isinstance(exclusion, str):
        raise TypeError(_NOT_TEXT)
    return exclusion[:1] == "0" and layout != "" and layout == LAYOUT_DIGIT * len(layout)


def prefix_nameable(carrying: int, present: int, floor: int) -> bool:
    """Whether a prefix ``carrying`` of ``present`` cells open with may print.

    THE DISCLOSURE RULE, asked once and not restated: `census_nameable`
    with the cells opening with the prefix as the count and the column's
    present cells as the population a reader subtracts it from. So the
    cells carrying it reach the line, and the cells NOT carrying it are
    nought -- the whole column -- or reach the line too. A prefix that
    every cell of one layout wears, and all but one cell of the column,
    would otherwise say that one row of the table is written otherwise.

    Guarantees: a fixed function of the three. Raises nothing. No I/O.
    """
    return census_nameable([carrying], [present], floor)


def absorbed_total(count: int, population: int, floor: int) -> int:
    """One scalar count of a published population, as the disclosure rule allows.

    THE SHARED RULE ASKED OF A SCALAR AND NOT OF A CENSUS (plan P4-D277).
    A block that publishes no value of the table still publishes counts
    that SPLIT its cells: how many read as a number, how many are figures
    alone, how many lie inside the code alphabet. Each is a census of two
    groups written as one number, and `census_nameable` governs it as it
    governs a census of ten: the count names a group, and so does what it
    leaves of the population.

    **Measured** at a floor of eleven, on 999 declared record numbers of
    `REC` and seven figures beside one `42`: the block published
    `n_numeric 1`, `n_all_digits 1` and `n_not_numeric 999` against
    `n_present 1000`, each of them naming that one record; with `X Y` in
    its place, `n_code_alphabet 999` beside `n_present 1000` named the
    one identifier outside the alphabet. Layouts were withheld for
    exactly this reason and these counts were not.

    WHERE THE PAIR CANNOT SPEAK, THE SMALLER SIDE IS COUNTED INTO THE
    LARGER, which is ruling 6 of 2026-09-17 again: the description is the
    description of the table with those cells written the way most of its
    cells were, and describing the table again says the same thing, so
    the table passes its own description. A population too small for
    either side to reach the line is counted wholly to the larger side,
    ties to the population.

    Guarantees: accepts the count, the population it is taken from and
    the settings floor; returns the count, nought, or the population.
    Determinism: a fixed function of the three. Raises nothing. No I/O.
    """
    if census_nameable([count], [population], floor):
        return count
    if count * 2 >= population:
        return population
    return 0


def counts_absorbed_to(published: int, population: int, floor: int) -> "list[int]":
    """Every measured count `absorbed_total` publishes as ``published``.

    A PUBLISHED ABSORBED COUNT NAMES A SET OF TABLES, NOT ONE COUNT (plan
    P4-D298). Where the pair cannot speak, `absorbed_total` publishes
    nought or the whole population, and a column whose measured count is
    one below either end publishes the same number as a column holding
    it exactly. A twin meets the published count wherever describing it
    again publishes that number -- which is how the validator reads it,
    since it describes the twin with this module's own producer -- and
    the table itself does so only in that sense: 999 figures beside one
    `ab` publish `n_all_digits 1000`, and the table's own count is 999.

    So this is the reading the generator packs against. **Measured** on
    the free-text battery of review item P2-C4-F2 at e53d5f4: 158 of
    3,186 producer columns published an absorbed alphabet count that no
    assignment of whole groups meets EXACTLY beside the four class
    counts, the length ends and the word ends the same block publishes --
    a column of eleven figures and one `ab` publishes `n_all_digits 12`
    beside `n_numeric 11` -- and every one of them fell to the fallback
    packing, although its own values meet the published description.

    Guarantees: accepts the published count, the population it was taken
    from and the settings floor; returns every count from nought to the
    population that `absorbed_total` publishes as ``published``, the
    published count first where it is one of them, then in ascending
    distance from it, ties to the smaller. Empty where no count is. A
    count the rule can move lies within the census line of an end, so at
    most `2 * census_floor(floor) + 1` counts are asked. Determinism: a
    fixed function of the three. Raises nothing. No I/O of any kind.
    """
    line = census_floor(floor)
    offered: dict[int, int] = {}
    if 0 <= published <= population:
        offered[published] = 1
    for count in range(0, min(line, population + 1)):
        offered[count] = 1
    for count in range(max(population - line + 1, 0), population + 1):
        offered[count] = 1
    ranked = sorted(
        [(abs(count - published), count) for count in sorted(offered)]
    )
    found: list[int] = []
    for pair in ranked:
        if absorbed_total(pair[1], population, floor) == published:
            found += [pair[1]]
    return found


def count_as_published(
    count: int, population: int, published: int, floor: int
) -> int:
    """A recounted count as the description it is held to would print it.

    THE ONE READING A RECOUNT OF AN ABSORBED COUNT MAKES (plan P4-D298).
    A count equal to the published one is met as it stands; any other is
    read through `absorbed_total`, which is what describing the cells
    again would publish. The first clause is what keeps a description
    written before plan P4-D277 -- or by hand -- held to the count it
    prints: its twin holds that count exactly and is never named for it.

    Guarantees: accepts the recounted count, the population it was taken
    from, the published count and the settings floor; returns the count
    itself or its absorbed reading. Determinism: a fixed function of the
    four. Raises nothing. No I/O of any kind.
    """
    if count == published:
        return count
    return absorbed_total(count, population, floor)


def parts_as_published(
    parts: "list[int]", published: "list[int]", floor: int
) -> "list[int]":
    """A recounted partition as the description it is held to would print it.

    `count_as_published` for the four-way partition of invariant X2 (plan
    P4-D298): a partition equal to the published one stands, and any
    other is read through `absorbed_parts`. Guarantees: returns four
    counts. Determinism: a fixed function of the three. Raises nothing.
    No I/O of any kind.
    """
    if parts == published:
        return [part for part in parts]
    return absorbed_parts(parts, floor)


def absorbed_parts(parts: "list[int]", floor: int) -> "list[int]":
    """A declared record number's four-way partition, as X2 publishes it.

    THE RULE OF CONTRACT INVARIANT X2 (plan P4-D277), stated once so the
    producer that publishes the four counts and the generator that owes
    them read one partition the same way (plan P4-D298). ``parts`` is
    what the cells read as -- numbers, numerals out of range, numerals
    contradicting themselves, text -- in the contract's own order. A part
    below `census_floor(floor)` is counted into the LARGEST part, ties to
    the first of the four, which is ruling 6 of 2026-09-17 again; the
    sum is unchanged.

    Guarantees: accepts the four measured counts and the settings floor;
    returns the four published counts, summing to the same total.
    Determinism: a fixed function of the two. Raises nothing. No I/O.
    """
    line = census_floor(floor)
    largest = 0
    place = 0
    for part in parts:
        if part > parts[largest]:
            largest = place
        place = place + 1
    taken = 0
    kept = [0 for _each in parts]
    place = 0
    for part in parts:
        if place != largest and 0 < part < line:
            taken = taken + part
        else:
            kept[place] = part
        place = place + 1
    kept[largest] = kept[largest] + taken
    return kept


def parts_absorbed_to(
    published: "list[int]", floor: int
) -> "list[list[int]]":
    """Every measured partition `absorbed_parts` publishes as ``published``.

    The partition's reading of `counts_absorbed_to` (plan P4-D298): a
    declared record number publishing `n_numeric 25` and nothing else
    describes a column of 25 numbers, and equally one of 23 numbers, one
    cell of text and one numeral out of range, since both are published
    alike. The published largest part is the measured largest part --
    the rule only adds to it -- so every other part published as nought
    may have measured anything below the census line, and the largest
    gives up what they take.

    Guarantees: accepts the four published counts and the settings
    floor; returns every partition of the same total that
    `absorbed_parts` publishes as ``published``, the published one first
    where it is one of them, then by the number of cells moved, ties in
    ascending order of the four counts. At most `census_floor(floor)`
    cubed partitions are asked. Determinism: a fixed function of the
    two. Raises nothing. No I/O of any kind.
    """
    line = census_floor(floor)
    largest = 0
    place = 0
    for part in published:
        if part > published[largest]:
            largest = place
        place = place + 1
    free: list[int] = []
    place = 0
    for part in published:
        if place != largest and part == 0:
            free += [place]
        place = place + 1
    ranked: list[tuple[int, tuple[int, ...]]] = []
    wheel = [0 for _each in free]
    while True:
        moved = 0
        for value in wheel:
            moved = moved + value
        measured = [part for part in published]
        for step in range(len(free)):
            measured[free[step]] = wheel[step]
        measured[largest] = published[largest] - moved
        if measured[largest] >= 0 and absorbed_parts(measured, floor) == (
            published
        ):
            ranked += [(moved, tuple(measured))]
        turned = len(free) - 1
        while turned >= 0 and wheel[turned] == line - 1:
            wheel[turned] = 0
            turned = turned - 1
        if turned < 0:
            break
        wheel[turned] = wheel[turned] + 1
    found: list[list[int]] = []
    for pair in sorted(ranked):
        found += [[part for part in pair[1]]]
    return found


def prefix_room(layout: str, prefix: str, convention: str) -> int:
    """How many different cells a layout still spells once a prefix is fixed.

    THE ROOM RULE, ASKED OF THE PREFIX (plan P4-D270). `layout_room`
    counts the cells a layout could have come from while every one of
    its positions is free. A published prefix fixes some of them: a
    reader who holds `@@@%%%` beside the prefix `REC` does not hold
    17,576,000 possible cells, they hold a THOUSAND, because the three
    letters are spelt out for them. So the count that has to clear the
    census's own room is this one, and it is the only count that ever
    was -- the prefix simply did not exist when `layout_census` wrote
    the rule.

    The prefix is read into its own layout by `prefix_layout`, which is
    `layout_form`'s reader, so a prefix belongs to a layout exactly
    where the layout opens with it. Where it does not, the layout's room
    is untouched and this answers `layout_room`.

    Raises TypeError if handed anything that is not a string instance,
    and ValueError for a convention this module does not name. No I/O of
    any kind.
    """
    opening = prefix_layout(prefix, convention)
    if layout[: len(opening)] != opening:
        return layout_room(layout)
    if is_a_uid_root(prefix):
        # ...and under a UID root, no arc led by a nought (P4-D428).
        return uid_room(layout[len(opening):])
    return layout_room(layout[len(opening):])


def prefix_leaves_room(
    layout: str, prefix: str, convention: str, distinct: int, floor: int
) -> bool:
    """Whether a prefix may stand beside a layout without spelling the column.

    THE OWNER'S RULING OF 2026-09-17, ITEM 1, HELD TO THE GUARD THAT WAS
    ALREADY THERE (plan P4-D270, contract invariant LP3). `layout_census`
    names a layout only where it could have come from at least
    `n_distinct + floor` different cells, so that the named shape never
    spells out the column's own value set. Publishing the prefix is the
    ruling's own amendment of invariants I3 and F3, and it does not
    amend that guard: it feeds it.

    MEASURED, on the shape the final review of 2026-09-18 built. 1,000
    record numbers `REC000` to `REC999` at a floor of eleven, declared,
    beside a constant second column, published `layout_forms
    {"@@@%%%": 1000}`, `layout_prefixes {"(column)": "REC"}` and
    `n_distinct 1000`. Those three facts have exactly one solution, and
    at seed 4 the twin held all 1,000 of the table's own record numbers,
    every one of its rows a row of the table, with both files at exit 0.
    `layout_room("@@@%%%")` is 17,576,000 and clears 1,011 easily;
    `prefix_room` is 1,000 and does not.

    WHAT GIVES WAY IS THE PREFIX AND NOT THE CENSUS, because the census
    is what the twin's shape is built from and the prefix may only stand
    beside a named layout at all (invariant LP1): taking the census back
    would leave the prefix nothing to stand on, and taking the prefix
    back leaves a column whose layout still clears the room rule on its
    own. So the coarser fact is published and the sharper one is not.
    The ruling is unmoved everywhere it can be kept -- `REC` and seven
    figures over 800 rows leaves 10,000,000 cells for 811 and is
    published exactly as before.

    Guarantees: accepts a layout, a prefix, the census's convention, the
    column's different values and the settings floor; returns a bool.
    Determinism: a fixed function of the five. Raises TypeError for a
    non-string, and ValueError for an unnamed convention. No I/O.
    """
    return prefix_room(layout, prefix, convention) >= distinct + floor


# What one cell says about the comma inside it.
COMMA_NONE = "no-comma"
COMMA_GROUPED = "proves-a-thousands-separator"
COMMA_DECIMAL = "proves-a-decimal-comma"
COMMA_EITHER = "reads-either-way"


def _groups_by_threes(body: str, mark: str) -> bool:
    """Whether the fields ``mark`` separates read as thousands groups.

    The first field is one to three figures and every later one is
    exactly three, which is what tells `1.234.567,89` -- a million and
    a bit, written the German way -- from `1.2.3,4`, which is a version
    identifier and no number at all.
    """
    fields: "list[str]" = []
    current = ""
    for character in body:
        if character == mark:
            fields += [current]
            current = ""
            continue
        current = current + character
    fields += [current]
    head = fields[0]
    if not head or len(head) > 3 or not _all_ascii_digits(head):
        return False
    for field in fields[1:]:
        if len(field) != 3 or not _all_ascii_digits(field):
            return False
    return True


def groups_thousands(text: str) -> bool:
    """Whether this cell PROVES its comma separates thousands.

    The gate `group_separator` is published through, and it is
    deliberately narrow. A cell proves a thousands separator only where
    `comma_reading` says so: a point somewhere after the comma
    (`1,234.56`), or a second comma (`1,234,567`). A lone `1,795`
    settles nothing -- it reads either way -- and contributes no
    evidence at all, so a decimal-comma column is never mistaken for a
    grouped one and the ambiguity costs no new judgement here. That
    reasoning, and the four constants it turns on, are `comma_reading`'s
    and this only asks the question.

    Guarantees: accepts text; answers True only where the cell itself
    settles the reading as grouping. Determinism: the answer depends
    only on the text. Raises TypeError if handed anything that is not a
    string instance. Boundary: no figure of the cell travels out
    through it. No I/O of any kind.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    return comma_reading(text) == COMMA_GROUPED


def with_group_separator(figures: str, mark: str) -> str:
    """`figures` with `mark` between each group of three whole figures.

    THE WRITE RULE FOR A GROUPED COLUMN, and the reason the twin can
    hold one at all. What used to stand here was the ruling that a
    thousands separator can never be written because "the comma breaks
    the CSV row itself". That is FALSE and it is the whole reason the
    defect existed: `rendering.twin_csv` already quotes any cell
    holding a comma, so `"$2,198.92"` is written, quoted, and read back
    by this module's own reader unchanged.

    Only the whole part is grouped, and only from four figures up. A
    sign, a decimal point, anything after the point and any exponent
    are left exactly as they were: an exponent's mantissa never reaches
    four whole figures, and a padded field is a code whose width a
    separator would corrupt, so neither is ever handed here.

    Guarantees: accepts a written number and one separator character;
    returns the same number with the separator between each group of
    three whole figures, or the number unchanged where its whole part
    is shorter than four figures or where `mark` is empty. Determinism:
    a fixed function of the two. Raises TypeError if handed anything
    that is not a string instance. No I/O of any kind.
    """
    if not isinstance(figures, str):
        raise TypeError(_NOT_TEXT)
    if not isinstance(mark, str):
        raise TypeError(_NOT_TEXT)
    if mark == "":
        return figures
    sign = ""
    body = figures.strip()
    if body[:1] == "+" or body[:1] == "-":
        sign = body[:1]
        body = body[1:]
    point = body.find(".")
    whole = body if point < 0 else body[:point]
    rest = "" if point < 0 else body[point:]
    if len(whole) < 4 or not _all_ascii_digits(whole):
        return figures
    lead = len(whole) % 3
    if lead == 0:
        lead = 3
    grouped = whole[:lead]
    place = lead
    while place < len(whole):
        grouped = grouped + mark + whole[place : place + 3]
        place += 3
    return sign + grouped + rest


def comma_reading(text: str) -> str:
    """What one cell settles about the comma it carries, if anything.

    `1,795` is one thousand seven hundred and ninety-five where a comma
    groups thousands, and 1.795 where a comma is the decimal point --
    and most of the world writes the second. THAT ONE CELL SETTLES
    NOTHING. But many cells do, and an earlier revision of this package
    said flatly that none could, which was wrong in both directions:

    - A POINT AFTER THE COMMA settles it as a thousands separator, and
      so does a SECOND COMMA. `1,234.56` and `1,234,567` are not
      ambiguous at all, and a column of them was being told it might be
      a thousand times out when it was not.
    - A GROUP THAT IS NOT THREE FIGURES settles it as a decimal comma
      -- `12,5`, `1,23` -- and so does a FIRST GROUP OF MORE THAN THREE
      figures, because `1000,000` cannot be thousands-grouped at all.
      A point BEFORE a comma settles it the same way: `22.008,28` is
      grouped with points.

    So a three-decimal European column DOES carry evidence as soon as
    one of its values reaches a thousand, and a column that reaches
    none is the one that settles nothing. The difference is the whole
    of what NF44 has to say to a person.

    Guarantees: accepts text; answers one of the four constants above.
    Determinism: the answer depends only on the text. Raises TypeError
    if handed anything that is not a string instance. Boundary: no
    figure of the cell travels out through it. No I/O of any kind.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    body = text.strip()
    if body[:1] == "(" and body[len(body) - 1 : len(body)] == ")":
        body = body[1 : len(body) - 1].strip()
    if body[:1] == "+" or body[:1] == "-":
        body = body[1:]
    # NOTHING BUT FIGURES, POINTS AND COMMAS MAY SPEAK HERE, and this
    # guard is the whole reason the second count is safe to publish. A
    # cell is evidence about how NUMBERS are written only if it is
    # trying to be a number: without this, `Hello.World,Foo` -- a point
    # before a comma -- was read as proof of a decimal comma, and a
    # column of names or addresses would have been told in capital
    # letters that this file writes the decimal point as a comma. A
    # false alarm in a loud sentence is worse than no sentence, which
    # is the same lesson the first read taught about `1,234.56`.
    # AN EXPONENT IS PART OF THE NUMBER AND NOT PART OF THE QUESTION.
    # `1,001e2` is a spelling the documented grammar admits, and
    # reading the exponent as ordinary characters made the whole cell
    # answer "no comma" -- so a column of them was neither read as
    # numbers nor warned about. The mantissa is what the comma sits in,
    # so the mantissa is what is classified.
    # The two marks are written out rather than walked: this audit
    # accepts a data method only where what it is handed is a literal
    # or a value it watched being built, and a loop variable is
    # neither.
    at_mark = body.find("e")
    if at_mark < 0:
        at_mark = body.find("E")
    if at_mark >= 0:
        exponent = body[at_mark + 1 :]
        if exponent[:1] == "+" or exponent[:1] == "-":
            exponent = exponent[1:]
        if exponent and _all_ascii_digits(exponent):
            body = body[:at_mark]
    commas = 0
    points = 0
    figures = 0
    for character in body:
        if character == ",":
            commas = commas + 1
            continue
        if character == ".":
            points = points + 1
            continue
        if not ("0" <= character <= "9"):
            return COMMA_NONE
        figures = figures + 1
    # AT LEAST ONE FIGURE, and where there is more than one point they
    # must GROUP. A software version `1.2.3,4` carries only figures,
    # points and commas, and its point before a comma read as PROOF of
    # a decimal comma -- so a column of versions would have been told
    # in capital letters that this file writes decimals with commas.
    # But `1.234.567,89` is how German writes a million and a bit, and
    # refusing every second point would have silenced exactly the
    # convention this note exists for. What tells them apart is the
    # grouping: a thousands group is three figures, so `234` and `567`
    # are one and `2` and `3` are not.
    if not figures:
        return COMMA_NONE
    if points > 1:
        # The grouping is asked of the part BEFORE the comma, which is
        # where the points sit in `1.234.567,89`; the figures after it
        # are the fraction and group nothing.
        before = body[: body.find(",")]
        if not _groups_by_threes(before, "."):
            return COMMA_NONE
    if not commas:
        return COMMA_NONE
    if commas > 1:
        return COMMA_GROUPED
    at = body.find(",")
    point = body.find(".")
    if point >= 0:
        return COMMA_GROUPED if point > at else COMMA_DECIMAL
    head = body[:at]
    tail = body[at + 1 :]
    if not _all_ascii_digits(head) or not _all_ascii_digits(tail):
        return COMMA_NONE
    if len(tail) != 3 or len(head) > 3 or not head:
        return COMMA_DECIMAL
    return COMMA_EITHER


def carries_a_group_comma(text: str) -> bool:
    """Whether this cell reads as a number and settles nothing about it.

    The cells NF44 counts: a number this package read by treating a
    comma as a thousands separator, where the cell itself did not
    settle that the comma was one. A cell that settles it either way is
    not a choice and is not counted.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    if comma_reading(text) != COMMA_EITHER:
        return False
    return classify_number(text.strip()) == NUMBER


# WHAT A COLUMN'S COMMAS SETTLE ABOUT ITS DECIMALS, undeclared (lane
# UN-1b, plan P4-D443; the zoo-fix plan's 2.1b (c) v2.1). The verdicts of
# `decimal_comma_inferred`: read the column under the comma, put the one
# question of how its numbers are written, or neither.
COMMA_INFERRED = "decimal-comma-inferred"
COMMA_ONE_FIGURE_EACH_SIDE = "one-figure-either-side-of-the-comma"
COMMA_TWO_PICKS = "two-whole-numbers-either-side-of-the-comma"
COMMA_THREE_FIGURES = "three-figures-after-the-comma"
# ...and record numbers with a check digit (`1002345,7`): every comma
# cell five figures or more before its comma, which the cells alone never
# read as decimals (repair 2 of lane UN-1b). P4-D401's question is put
# first; a column answered `keep` to it is read with the comma.
COMMA_RECORD_NUMBERS = "five-figures-or-more-before-every-comma"
# The marks around a number a decimal comma is inferred inside: a
# comparison in front (`<0,5`), and behind, a unit holding no figure.
_COMMA_COMPARISONS = ("<=", ">=", "<", ">")
_LIST_MARKS = ",;|"


def _comma_core(text: str) -> "tuple[str, str] | None":
    """The figures before and after the one comma of a cell's number, or None.

    The number is the whole cell, or the core inside a comparison in
    front (`<`, `>`, `<=`, `>=`) and a suffix behind holding no figure
    and no list mark (`98,5 %`, `36,9 °C`), spaces either side allowed;
    a minus in front of the figures is the number's. None where the
    cell is not such a number with one comma in it.
    """
    rest = trimmed(text)
    for mark in _COMMA_COMPARISONS:
        if rest[: len(mark)] == mark:
            rest = trimmed(rest[len(mark) :])
            break
    if rest[:1] == "-":
        rest = rest[1:]
    place = 0
    while place < len(rest) and "0" <= rest[place] <= "9":
        place = place + 1
    before = rest[:place]
    if not before or place >= len(rest) or rest[place] != ",":
        return None
    place = place + 1
    start = place
    while place < len(rest) and "0" <= rest[place] <= "9":
        place = place + 1
    after = rest[start:place]
    if not after:
        return None
    for mark in rest[place:]:
        if "0" <= mark <= "9" or mark in _LIST_MARKS:
            return None
    return before, after


def number_beside_a_unit(text: str) -> str:
    """A cell's number without a comparison in front or a unit behind: `800 mg` is `800` (plan P4-D443).

    The comparison is `<`, `>`, `<=` or `>=`; the unit is whatever
    follows the last figure, provided it holds no list mark. A cell with
    neither, or whose tail holds a list mark, comes back trimmed and
    otherwise whole. Asked by the mirror question of a column read as
    numbers beside a unit (repair 1 of lane UN-1b, Codex item 6).

    Guarantees: accepts text; returns text. A fixed function of it.
    Raises TypeError on anything that is not text. No I/O.
    """
    rest = trimmed(text)
    for mark in _COMMA_COMPARISONS:
        if rest[: len(mark)] == mark:
            rest = trimmed(rest[len(mark) :])
            break
    end = len(rest)
    while end > 0 and not "0" <= rest[end - 1] <= "9":
        end = end - 1
    for mark in rest[end:]:
        if mark in _LIST_MARKS:
            return trimmed(text)
    return rest[:end] if end > 0 else trimmed(text)


def _whole_figures(text: str) -> bool:
    if not text:
        return False
    for mark in text:
        if not "0" <= mark <= "9":
            return False
    return True


def decimal_comma_inferred(present: "list[str]") -> str:
    """Whether an undeclared column writes a decimal comma, by its cells alone (plan P4-D443).

    LANE UN-1b OF THE ZOO-FIX TRACK (2.1b (c), v2.1). A European export
    writes `72,5 kg`, `36,9 °C` and `25,5`, which no reader of this
    package read undeclared: the column fell to labels or free text, and
    its twin wrote made-up characters. The comma is READ AS THE DECIMAL
    POINT (`COMMA_INFERRED`) only where every one of these holds:

    - no cell holds two or more of one list mark -- `,`, `;` or `|`
      (THE VETO: `1,2,5` is a list, and so is the column beside it);
    - every cell holding a comma holds ONE, and its number -- the whole
      cell, or the core inside `<`/`>` in front and a unit behind (no
      figure, no list mark) -- reads as one number with the comma for
      its point (`_comma_core`);
    - every such number has 1, 2, or 4 or more figures after the comma,
      which no group of thousands has;
    - no cell holds a point anywhere.

    And it is NOT inferred, but the one question of how the column's
    numbers are written is put instead, where:

    - every comma cell is one figure, a comma and one figure (`2,5`):
      a two-choice multi-select of codes 1 to 9 writes exactly that
      (`COMMA_ONE_FIGURE_EACH_SIDE`);
    - every comma cell is two whole numbers `a,b` and either the picks
      are SORTED (a < b in every cell) or they share ONE VOCABULARY (no
      figures after a comma start with a nought unless they are the
      lone 0, and every number after a comma also stands before one or
      alone in a cell without one): picks of 10 or more codes, in sorted
      or in click order (`COMMA_TWO_PICKS`);
    - every number has exactly three figures after its comma, which a
      group of thousands also has: the mirror of the question a point
      with three figures after it raises (`COMMA_THREE_FIGURES`; read as
      today until answered).

    Never inferred either (repair 1, skeptic 1 items 4, 5 and 8;
    Codex items 3 and 7):

    - where a comma cell's figures before the comma are two or more and
      open with a nought (`05,12`, `0101,0134`): no decimal is written
      so, and a pick list of padded codes is; the question where every
      comma cell is such a pair, else "";
    - where every comma cell's figures before the comma are five or
      more, however few different numbers they write: a record number
      with a check digit (`1002345,7`), which P4-D401's question reaches
      first (`COMMA_RECORD_NUMBERS` where every other condition holds;
      repair 2 of lane UN-1b: under repair 1's categories ceiling, 500
      keys of 40 rows at 20,000 rows were read as decimals with no
      question and 13 real keys published). A measurement of five
      figures or more before a decimal comma costs that one question;
      answered `keep`, it is read with the comma (`profile.build_document`).

    And the two-pick signatures do not hold where every comma cell's
    figures before the comma are the lone 0 (`0,42`, a hematocrit in
    L/L): no list picks code 0 first in every cell, and a decimal below
    one is written so. Every cell is read trimmed, so one padding space
    changes no verdict, and figures are compared as text, never turned
    into an integer, so a cell of thousands of figures reads in linear
    time without Python's integer-string limit.

    Otherwise "" -- the column is read as before. Measured on the zoo's
    columns and the plan's added shapes (the zoo-fix plan's
    `sim_comma_guard2` at 600 and 20,000 rows): the vitals' `temp`,
    `weight` and `mass_index`, `98,5 %` and `<0,5` beside `1,2` are
    inferred; the critic's multi-select and the notes are vetoed; two
    picks of 12 or 15 codes go to the question, in sorted and in click
    order.

    Guarantees: accepts a column's present cells as text; returns one of
    the five verdicts or "". A fixed function of the cells. Raises
    TypeError on a cell that is not text. No I/O, and no cell reaches
    what it returns.
    """
    commas: "list[tuple[str, str]]" = []
    one_figure = True
    pairs = True
    alone: "dict[str, int]" = {}
    pointed = False
    padded = False
    for raw in present:
        if not isinstance(raw, str):
            raise TypeError(_NOT_TEXT)
        cell = trimmed(raw)
        if cell == "":
            continue
        if _a_list_mark_twice(cell):
            return ""
        if "." in cell:
            pointed = True
        if "," not in cell:
            if _whole_figures(cell):
                alone[_unpadded(cell)] = 1
            continue
        core = _comma_core(cell)
        if core is None:
            return ""
        commas += [core]
        if len(core[0]) > 1 and core[0][:1] == "0":
            padded = True
        if not (len(core[0]) == 1 and len(core[1]) == 1 and cell == core[0] + "," + core[1]):
            one_figure = False
        if not _comma_pair(cell):
            pairs = False
    if not commas or pointed:
        return ""
    if padded:
        return COMMA_TWO_PICKS if pairs else ""
    three = 0
    for _before, after in commas:
        if len(after) == 3:
            three = three + 1
    if three == len(commas):
        return COMMA_THREE_FIGURES
    if three > 0:
        return ""
    if one_figure:
        return COMMA_ONE_FIGURE_EACH_SIDE
    if (
        pairs
        and not _below_one_everywhere(commas)
        and (_sorted_picks(commas) or _one_vocabulary(commas, alone))
    ):
        return COMMA_TWO_PICKS
    if _like_record_numbers(commas):
        return COMMA_RECORD_NUMBERS
    return COMMA_INFERRED


def _unpadded(figures: str) -> str:
    """A run of figures without its leading noughts, the lone 0 kept: `007` is `7`."""
    if not isinstance(figures, str):
        raise TypeError(_NOT_TEXT)
    kept = figures.lstrip("0")
    return kept if kept else "0"


def _figures_below(smaller: str, larger: str) -> bool:
    """Whether one run of figures is a smaller whole number than another, compared as text."""
    left = _unpadded(smaller)
    right = _unpadded(larger)
    if len(left) != len(right):
        return len(left) < len(right)
    return left < right


def _below_one_everywhere(commas: "list[tuple[str, str]]") -> bool:
    """Whether every comma cell writes the lone 0 before its comma: `0,42` (plan P4-D443)."""
    for before, _after in commas:
        if before != "0":
            return False
    return True


def _like_record_numbers(commas: "list[tuple[str, str]]") -> bool:
    """Whether every comma cell writes five figures or more before its comma: `1002345,7` (plan P4-D443).

    P4-D401's reach, read at the comma: a record number and its check
    digit, not a decimal, at any count of different numbers (repair 1,
    skeptic 1 item 8; repair 2 dropped the categories ceiling, under
    which 60 keys at 600 rows and 500 or 1,000 at 20,000 were read as
    decimals and their keys published).
    """
    for before, _after in commas:
        if len(before) < 5:
            return False
    return True


def _a_list_mark_twice(cell: str) -> bool:
    """Whether a cell holds one of the list marks twice or more: `a;b;c` (plan P4-D443)."""
    if not isinstance(cell, str):
        raise TypeError(_NOT_TEXT)
    # The marks of `_LIST_MARKS`, each written out so every count reads a constant.
    return cell.count(",") >= 2 or cell.count(";") >= 2 or cell.count("|") >= 2


def _comma_pair(cell: str) -> bool:
    """Whether a cell is exactly two whole numbers with a comma between: `11,3`."""
    if not isinstance(cell, str):
        raise TypeError(_NOT_TEXT)
    place = cell.find(",")
    return place > 0 and _whole_figures(cell[:place]) and _whole_figures(cell[place + 1 :])


def _sorted_picks(commas: "list[tuple[str, str]]") -> bool:
    """Two picks in every cell, the smaller first: `3,11`, `2,7` (plan P4-D443)."""
    for before, after in commas:
        if not _figures_below(before, after):
            return False
    return True


def _one_vocabulary(commas: "list[tuple[str, str]]", alone: "dict[str, int]") -> bool:
    """Picks in click order: every second pick stands as a first pick or alone (plan P4-D443).

    No figures after a comma start with a nought unless they are the
    lone 0 -- a decimal writes `7,05`, a pick never does -- and every
    number after a comma is one written before a comma, or alone in a
    cell without one.
    """
    first: "dict[str, int]" = {}
    for before, after in commas:
        if len(after) > 1 and after[:1] == "0":
            return False
        first[_unpadded(before)] = 1
    for _before, after in commas:
        number = _unpadded(after)
        if number not in first and number not in alone:
            return False
    return True


def written_with_a_decimal_comma(text: str) -> str:
    """One cell of a decimal-comma column, written the way this reads.

    A person whose file writes `1,5` for one and a half is telling this
    tool two things at once: the COMMA is their decimal point, and the
    POINT is their thousands separator. Both roles swap, so the
    transform is one pass -- drop every point, then read every comma as
    a point -- and `1.234,56` becomes `1234.56`.

    WHY THIS EXISTS AT ALL (plan P4-D26, residual R-P4-31). Without a
    declaration such a file is not merely unread, it is read WRONG:
    `1,5` is not a number to this reader at all, so the value is lost,
    and `1,234` IS one -- a valid thousands group -- so it reads as one
    thousand two hundred thirty-four where the person meant one and a
    quarter. The second is the dangerous one, because nothing about it
    looks like a failure.

    THIS IS A TEXT TRANSFORM AND NOT A READING. It says what the cell
    would have looked like written the way this tool reads, so every
    rule downstream is the rule it always was. It is applied only to
    columns a person NAMED, because a comma inside an address or a
    note is not a decimal point and no rule here can tell the
    difference -- which is exactly why the declaration exists.

    Guarantees: accepts any string; returns a string; raises TypeError
    if handed anything that is not a string instance. Determinism: a
    function of the text. No I/O of any kind.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    out = ""
    for character in text:
        if character == ".":
            continue
        if character == ",":
            out = out + "."
            continue
        out = out + character
    return out


# EVERY CHARACTER A NUMBER THIS READER ACCEPTS CAN BE WRITTEN WITH, but
# the spaces `str.strip` trims (lane H3, plan P4-D423): the figures, the
# point, the signs and the minus sign, the exponent's letters, the
# accounting brackets and the marks between thousands. Every reading
# below ends in `_plain_number_shape`, which takes figures, points,
# signs and exponents alone, after taking off the spaces at the ends,
# the brackets, the minus sign written first and the group marks; so a
# text holding any other character is no number of any kind, and is
# answered so without the reading, which walked a 60-word note a
# character at a time several times over.
_NUMBER_ALPHABET = frozenset("0123456789.+-eE()" + MINUS_SIGN) | frozenset(GROUP_MARKS)


def _outside_number_alphabet(body: str) -> bool:
    """Whether `body` holds a character no accepted number can be written with.

    Guarantees: True only where `classify_number` answers NOT_A_NUMBER,
    `parse_number` None and `number_out_of_range` False for the same
    text; a space of any kind (what `trimmed` takes off) is never
    counted against it. Raises TypeError if handed anything that is not
    a string instance. No I/O of any kind.
    """
    if not isinstance(body, str):
        raise TypeError(_NOT_TEXT)
    for character in set(body) - _NUMBER_ALPHABET:
        if trimmed(character) != "":
            return True
    return False


# THE READINGS KEPT (lane SCALE). A column of 2,000,000 numbers written to
# one decimal holds about a thousand different cells, and the twin's writer
# and the validator read each of its cells as a number some twenty times
# over (measured on the invented dense table: `parse_number` about a sixth
# of `synthtwin generate`'s time at 100,000 rows). Each reading below is a
# fixed function of the text alone, so its answer is kept by the text it
# was read from, the same answer every time (a text compares and hashes
# by its characters: the one subclass of `str` in this package,
# `taxonomy.Note`, changes neither), and at most `_KEPT_MOST` texts a
# reading, the kept answers let go all at once when that is reached, so a
# column of all-different values costs one look and one entry a cell and
# never more memory than the bound; a text longer than `_KEPT_LONGEST`
# characters (a note, never a number a column repeats) is read afresh and
# never kept, so the bound holds in bytes too. No answer, and so no byte of
# any output, depends on what is kept.
_KEPT_MOST = 65_536
_KEPT_LONGEST = 64


class _Kept:
    """The readings kept by their texts: `parse_number`'s and `classify_number`'s (one holder for the process)."""

    numbers: "dict[str, float | None]" = {}
    classes: "dict[str, str]" = {}


def parse_number(text: str) -> "float | None":
    """`number_read` of ``text``, kept by the text (`_Kept`; lane SCALE): the same answer, read once a text.

    Guarantees: those of `number_read`, whose answer this returns for
    every text; raises TypeError if handed anything that is not a string
    instance. No I/O of any kind.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    if len(text) > _KEPT_LONGEST:
        return number_read(text)
    kept = _Kept.numbers
    if text in kept:
        return kept[text]
    found = number_read(text)
    if len(kept) >= _KEPT_MOST:
        kept = {}
        _Kept.numbers = kept
    kept[text] = found
    return found


def number_read(text: str) -> "float | None":
    """Read ``text`` as a number, or return None if it is not one.

    Accepted forms (plan P1-D4): a plain decimal number, optionally
    signed, optionally with an exponent; surrounding whitespace; valid
    thousands separators of `GROUP_MARKS`; accounting parentheses for
    negatives, so '(1,234.50)' reads as -1234.5; and, since landing
    2b.2, the minus sign of the character tables in front and a
    hyphen-minus after the figures, so '\u22121234.5' and '1,234.50-'
    read as -1234.5 too.

    Guarantees: accepts text; returns a finite float or None; raises
    TypeError if handed anything that is not a string instance. The
    reading is exact and platform-independent: the same text always
    yields the same number. No I/O of any kind.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    body = text.strip()
    if not body:
        return None
    if _outside_number_alphabet(body):
        return None
    negative_parentheses = False
    if body[0] == "(" and body[len(body) - 1] == ")":
        negative_parentheses = True
        body = _minus_written_first(trimmed(body[1 : len(body) - 1]))
        # Parentheses mean "negative" in accounting. A sign inside them
        # is a contradiction -- '(-1)' says negative twice and '(+5)'
        # says both -- and guessing which the writer meant is how a
        # column of debts came out positive (review item P1-R2-F6). It
        # is not a number this reader will interpret. A minus sign or a
        # trailing minus inside them is the same contradiction.
        if body and (body[0] == "+" or body[0] == "-"):
            return None
    else:
        # A MINUS SIGN IN FRONT OR A HYPHEN-MINUS BEHIND is read as the
        # minus it is (landing 2b.2): `\u22126.09` and `1,483.65-` were
        # text, and a column of them published its negatives as
        # positive magnitudes under an affix.
        body = _minus_written_first(body)
    ungrouped = _without_group_separators(body)
    if ungrouped is None:
        return None
    if not _plain_number_shape(ungrouped):
        return None
    value = float(ungrouped)
    # Both ends of the representable range are refused, and for the same
    # reason: the file holds a number this format cannot hold, so any
    # value we put in its place would be one the table does not contain.
    # A huge exponent becomes infinity; a tiny one collapses to zero,
    # which is far more dangerous because zero is a plausible reading.
    # `number_out_of_range` below reports this as its own outcome, so
    # such a value is not mistaken for ordinary text.
    # Not-a-number cannot arise here: the only text that produces it is
    # the word "nan", which the shape check above has already refused.
    if value == float("inf") or value == float("-inf"):
        return None
    if value == 0.0 and _mantissa_has_nonzero_digit(ungrouped):
        return None
    if negative_parentheses:
        return -value
    return value


# What one cell turns out to be, numerically. Every cell gets exactly one
# of these, and the answer is carried through every later gate rather
# than recomputed (review items P1-R3-F3 and P1-R3-F4).
NUMBER = "number"
NUMBER_OUT_OF_RANGE = "out_of_range"
NUMBER_CONTRADICTORY = "contradictory"
NOT_A_NUMBER = "text"

# HOW a numeric cell was written, as opposed to what it is worth. The
# six forms of owner decision 10, and the first-match ladder that reads
# one off a finished cell.
#
# IT LIVES HERE, and not beside the describing code, because BOTH sides
# of the profile/generator boundary have to answer this question with
# one rule: the describer counts the forms of the real column, and the
# generator recounts the forms of the twin it just wrote to check that
# it met the published counts. The generator may not import the
# describing module, so a ladder kept there would have had to be copied
# to be used -- and two copies of a normative ladder drift, which is the
# defect class review item P2-C1-F8 is about. One rule, in the module
# both sides already depend on.
STYLE_PLAIN = "plain"
STYLE_LEADING_ZERO = "leading_zero"
STYLE_LEADING_PLUS = "leading_plus"
STYLE_DECIMAL = "decimal"
STYLE_EXPONENT_LOWER = "exponent_lower"
STYLE_EXPONENT_UPPER = "exponent_upper"


def numeric_style(text: str) -> str:
    """Which of the six forms one numeric cell was written in.

    THE LADDER IS FIRST-MATCH-WINS AND ITS ORDER IS PART OF THE
    CONTRACT (section 7.5.4), because a producer and a consumer that
    test the marks in different orders disagree about a cell carrying
    more than one:

    0. surrounding spaces come off; a value wrapped in a matching pair
       of accounting brackets is unwrapped and trimmed again; thousands
       separators are dropped. What is left is the CORE;
    1. `exponent_upper` -- the core holds an `E`;
    2. `exponent_lower` -- the core holds an `e`;
    3. `decimal` -- the core holds a `.`;
    4. `leading_plus` -- the core begins with `+`;
    5. `leading_zero` -- after any leading `-`, the core begins with `0`
       and is longer than that single `0`;
    6. `plain` -- everything else.

    WHY THE TYPE-BEARING FORMS ARE TESTED FIRST. A reader infers a
    decimal column from a decimal point or an exponent anywhere in it,
    so the mark that decides the inferred type is the one that must be
    counted when a cell carries two. `+0.5` is therefore counted as
    `decimal` and its leading plus is lost for that cell; the totals
    still close, and that is the trade this order makes deliberately.

    TWO SOURCE FORMS ARE NOT FORMS HERE, and the consequence is
    recorded rather than left to be discovered: accounting brackets and
    thousands separators are classified by the digits inside them.
    Brackets are outside the spellings a twin may write, so they are
    not reproduced. A thousands separator IS reproduced, but not as a
    seventh form: a grouped cell is also a `plain` or `decimal` cell,
    and the styles map is a partition that must close on the numeric
    count, so grouping is published beside it as `group_separator`.

    THIS DOCSTRING USED TO GIVE ANOTHER REASON, AND IT WAS FALSE. It
    said a comma would break a CSV row. The CSV writer quotes any cell
    holding a comma and this module's own reader reads it back
    unchanged; the false reason was the whole cause of a grouped charge
    column coming back ungrouped.

    Guarantees:

    - Inputs: the text of one cell, exactly as the file spells it.
      Sensible only for a cell that reads as a number this format can
      hold; every other cell is counted elsewhere.
    - Determinism: the answer depends only on the text.
    - Errors raised: TypeError if handed anything that is not a string
      instance, through `trimmed`.
    - Boundary: the answer is one of six words of this module's own
      vocabulary, so no spelling and no magnitude of the cell can
      travel out through it. No I/O of any kind.
    """
    core = number_core(text)
    if "E" in core:
        return STYLE_EXPONENT_UPPER
    if "e" in core:
        return STYLE_EXPONENT_LOWER
    if "." in core:
        return STYLE_DECIMAL
    if core[:1] == "+":
        return STYLE_LEADING_PLUS
    digits = core
    if digits[:1] == "-":
        digits = digits[1:]
    if digits[:1] == "0" and len(digits) > 1:
        return STYLE_LEADING_ZERO
    return STYLE_PLAIN


def fraction_width(text: str) -> int:
    """How many figures one `decimal`-styled cell writes after its point.

    THE CORE IS THE ONE `numeric_style` READS, and that is the whole
    reason this lives beside it rather than anywhere else. A width taken
    off the raw text and a form taken off the unwrapped core are two
    readings of the same cell, and the census would then name a width
    for a cell the styles map counted under another form -- so the
    brackets come off here exactly as they come off there, and the
    thousands separators with them.

    A point with nothing after it is a width of ZERO, not no width:
    `12.` is a decimal-styled cell and the census must be able to say
    how many figures it wrote, which is none.

    Guarantees:

    - Inputs: the text of one cell, exactly as the file spells it.
      Sensible only for a cell `numeric_style` calls `decimal`; a cell
      of any other form has no point to read and answers 0.
    - Determinism: the answer depends only on the text.
    - Errors raised: TypeError if handed anything that is not a string
      instance, through `trimmed`.
    - Boundary: the answer is a COUNT of characters. No figure of the
      cell, and no magnitude, travels out through it. No I/O of any
      kind.
    """
    core = number_core(text)
    seen = False
    width = 0
    for character in core:
        if seen:
            width = width + 1
        elif character == ".":
            seen = True
    return width


def pad_width(text: str) -> int:
    """How wide the figure field of one zero-padded cell is written.

    THE FACT A FORMS MAP CANNOT SAY, and the reason a census of it has
    to exist at all. `numeric_styles` counts how many cells began with
    a redundant zero; it cannot say whether they were written five
    figures wide or nine. A code column of five-figure cells and a
    record number nine figures wide are both "leading_zero" to that
    map, so a twin honouring the map exactly can still write a field of
    another width -- and a person whose code reads a fixed-width code,
    slices it, or joins on it is holding a twin their code cannot run
    against.

    THE CORE IS THE ONE `numeric_style` READS, for the reason it is in
    `fraction_width`: a width taken off the raw text and a form taken
    off the unwrapped core are two readings of the same cell.

    THE SIGN IS NOT A FIGURE. `-000123` writes six figures, as
    `000123` does, because the width a person sees in a code column is
    the field, not the character count.

    Guarantees:

    - Inputs: the text of one cell, exactly as the file spells it.
      Sensible only for a cell whose value is whole; a cell carrying a
      point answers the figures BEFORE it, which is what padding is
      written into.
    - Determinism: the answer depends only on the text.
    - Errors raised: TypeError if handed anything that is not a string
      instance, through `trimmed`.
    - Boundary: the answer is a COUNT of characters. No figure of the
      cell, and no magnitude, travels out through it. No I/O of any
      kind.
    """
    core = number_core(text)
    if core[:1] == "-" or core[:1] == "+":
        core = core[1:]
    width = 0
    for character in core:
        if character == ".":
            return width
        width = width + 1
    return width


def is_padded(text: str) -> bool:
    """Whether one numeric cell wrote its figure field with a redundant zero.

    THE PAD IS NOT A FORM, AND A PLUS DOES NOT HIDE IT (plan P4-D145, the
    final Codex review's item 6). The ladder of `numeric_style` files a
    cell under ONE form, and a leading plus is tested before a leading
    zero, so `+00100000000000000000` is `leading_plus` and its two zeros
    were counted by no census: 800 such cells at a floor of eleven
    published `field_widths {"20": 800}` beside `pad_widths {}`, and the
    twin wrote every one of them two figures narrower. A cell is padded
    where its form is `leading_zero`, or where it is `leading_plus` and
    the figures after the plus begin with a zero and are more than that
    zero alone; every such cell is counted by the padding census, and a
    twin pads it back.

    Guarantees: accepts the text of one cell that reads as a number this
    format holds; returns a bool. Determinism: a fixed function of the
    text. Raises TypeError if handed anything that is not a string
    instance, through `trimmed`. Boundary: the answer is a truth value.
    No I/O of any kind.
    """
    style = numeric_style(text)
    if style == STYLE_LEADING_ZERO:
        return True
    if style != STYLE_LEADING_PLUS:
        return False
    core = number_core(text)
    return core[1:2] == "0" and pad_width(text) > 1


def classify_number(text: str) -> str:
    """`number_class` of ``text``, kept by the text (`_Kept`; lane SCALE): the same answer, read once a text.

    Guarantees: those of `number_class`, whose answer this returns for
    every text; raises TypeError if handed anything that is not a string
    instance. No I/O of any kind.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    if len(text) > _KEPT_LONGEST:
        return number_class(text)
    kept = _Kept.classes
    if text in kept:
        return kept[text]
    found = number_class(text)
    if len(kept) >= _KEPT_MOST:
        kept = {}
        _Kept.classes = kept
    kept[text] = found
    return found


def number_class(text: str) -> str:
    """Say, once, what a cell is numerically.

    Returns NUMBER for a value this format can hold;
    NUMBER_OUT_OF_RANGE for a well-formed number too large or too small
    to hold; NUMBER_CONTRADICTORY for numeric notation whose meaning
    conflicts with itself, which today means a sign inside accounting
    parentheses -- '(-5)' says negative twice and '(+5)' says both, and
    guessing either way once published a column of debts as positive;
    and NOT_A_NUMBER for everything else.

    The first three are all NUMERIC-LOOKING: the writer meant a number.
    A column of them is described as numbers rather than being pushed
    into another role by a spent straggler budget, and the counts of
    the two unusable kinds are published so nothing is silent.

    Guarantees: accepts text; returns one of the four names above;
    raises TypeError if handed anything that is not a string instance.
    No I/O of any kind.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    body = text.strip()
    if not body:
        return NOT_A_NUMBER
    if _outside_number_alphabet(body):
        return NOT_A_NUMBER
    if body[0] == "(" and body[len(body) - 1] == ")":
        inner = _minus_written_first(trimmed(body[1 : len(body) - 1]))
        if inner and (inner[0] == "+" or inner[0] == "-"):
            # Only contradictory if the rest really is a number; '(-a)'
            # is just text.
            rest = _without_group_separators(inner[1:])
            if rest is not None and _plain_number_shape(rest):
                return NUMBER_CONTRADICTORY
            return NOT_A_NUMBER
    if parse_number(body) is not None:
        return NUMBER
    if number_out_of_range(body):
        return NUMBER_OUT_OF_RANGE
    return NOT_A_NUMBER


def number_out_of_range(text: str) -> bool:
    """True when ``text`` is a number this format cannot hold.

    A well-formed number whose magnitude is too large or too small for a
    64-bit floating-point value. Such a value is NOT ordinary text: it
    is a number the profile cannot carry, and the column is still
    described as numbers with these values counted separately.

    Guarantees: accepts text; returns a truth value; raises TypeError if
    handed anything that is not a string instance. No I/O of any kind.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    body = text.strip()
    if not body:
        return False
    if _outside_number_alphabet(body):
        return False
    if body[0] == "(" and body[len(body) - 1] == ")":
        body = _minus_written_first(trimmed(body[1 : len(body) - 1]))
        if body and (body[0] == "+" or body[0] == "-"):
            return False
    else:
        body = _minus_written_first(body)
    ungrouped = _without_group_separators(body)
    if ungrouped is None:
        return False
    if not _plain_number_shape(ungrouped):
        return False
    value = float(ungrouped)
    if value == float("inf") or value == float("-inf"):
        return True
    return value == 0.0 and _mantissa_has_nonzero_digit(ungrouped)


def is_whole_number(value: float) -> bool:
    """True when ``value`` is a whole number (5.0 is, 5.5 is not).

    Guarantees: accepts a finite float; returns a truth value; raises
    nothing for finite input. No I/O of any kind.
    """
    return value == float(int(value))


def valid_date(year: int, month: int, day: int) -> bool:
    """True when the year, month and day name a real calendar date.

    The leap-year rule is the Gregorian one: a year divisible by four
    is a leap year, except a century that is not divisible by four
    hundred.

    It is PUBLIC because the twin's WORKBOOK writer asks the same
    question of the cells it is about to store as dates
    (`dialect.sheet_date_is_real`), and a calendar stated twice is a
    calendar that can be repaired once (plan P4-D291).

    Guarantees: accepts three whole numbers; returns a truth value;
    raises nothing for whole-number input. No I/O of any kind.
    """
    if year < 1 or month < 1 or month > 12 or day < 1:
        return False
    limit = _DAYS_IN_MONTH[month - 1]
    if month == 2 and (year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)):
        limit = 29
    return day <= limit


def _canonical_date(year: str, month: str, day: str) -> "str | None":
    """Return 'YYYY-MM-DD' when the three digit fields name a real date."""
    if not isinstance(year, str):
        raise TypeError(_NOT_TEXT)
    if not isinstance(month, str):
        raise TypeError(_NOT_TEXT)
    if not isinstance(day, str):
        raise TypeError(_NOT_TEXT)
    if not valid_date(int(year), int(month), int(day)):
        return None
    return f"{year}-{month}-{day}"


def _padded_field(field: str) -> "str | None":
    """One or two ASCII digits, written as two, or None.

    THE FIELD IS PADDED RATHER THAN REFUSED (plan amendment A-P4-1
    item 1). A table that writes `3/5/2024` is writing the same day as
    one that writes `03/05/2024`, and the earlier reader refused the
    first over a leading zero nobody typed. What is published is the
    canonical day either way, so the two spell one date and not two.
    """
    if not isinstance(field, str):
        raise TypeError(_NOT_TEXT)
    if len(field) < 1 or len(field) > 2:
        return None
    if not _all_ascii_digits(field):
        return None
    if len(field) == 1:
        return f"0{field}"
    return field


def _slashed_fields(body: str) -> "tuple[str, str, str] | None":
    """The three fields of a year-last slashed date, each at its width.

    The year is FOUR figures and comes last; the two fields before it
    are one or two figures each. That grammar is what keeps the four
    families apart: `slashed-iso-date` leads with a four-figure year,
    the compact family is eight figures and no delimiter, and no
    spelling can satisfy two of the three.

    Guarantees: accepts a string; returns the month-or-day field, the
    day-or-month field and the year, padded to two, two and four
    figures, or None where the text is not this grammar. Raises
    TypeError if handed anything that is not a string instance. No I/O.
    """
    if not isinstance(body, str):
        raise TypeError(_NOT_TEXT)
    return _delimited_fields(body, "/", 4)


# The month names this package reads, in calendar order, each as the
# three-letter abbreviation and the full word. ENGLISH ONLY, and that
# is a limit rather than an oversight: a name read in one language and
# not another would give one table its dates and the next table beside
# it free text, which is worse than reading neither. Matched with the
# folding rule the rest of this module uses, so `MAR`, `Mar` and `mar`
# are one name.
_MONTH_NAMES = (
    ("jan", "january"),
    ("feb", "february"),
    ("mar", "march"),
    ("apr", "april"),
    ("may", "may"),
    ("jun", "june"),
    ("jul", "july"),
    ("aug", "august"),
    ("sep", "september"),
    ("oct", "october"),
    ("nov", "november"),
    ("dec", "december"),
)


def month_of_name(word: str) -> "str | None":
    """The month a written name stands for, as two figures, or None.

    Guarantees: accepts any string; answers `01` through `12` for a
    name in this package's English vocabulary, abbreviated or written
    in full, whatever its case; answers None for everything else.
    Raises TypeError if handed anything that is not a string instance.
    No I/O of any kind.
    """
    if not isinstance(word, str):
        raise TypeError(_NOT_TEXT)
    # THE PACKAGE HAS ONE FOLDING OPERATION AND THIS IS IT. An earlier
    # revision reached for `.lower()`, which is not the same rule:
    # Unicode case folding maps the long s to `s`, so `ſep` folds to
    # `sep` and lower-casing leaves it alone. The contract says CASE
    # FOLDING, and a second spelling of "the same word" living in one
    # function is how an exception comes apart from the rule it excepts
    # -- this repository has paid for that four times over.
    name = folded(word)
    if not name:
        return None
    place = 0
    for short, whole in _MONTH_NAMES:
        place = place + 1
        if name == short or name == whole:
            if place < 10:
                return f"0{place}"
            return f"{place}"
    return None


def _carries_space(field: str) -> bool:
    """Whether one field of a textual date carries space of its own.

    Written as a function of its own, with the type gate at the top,
    because the offline audit traces a value it can read as a string
    and refuses a method call on anything else -- and a field sliced
    out of a body inside a loop is not something it can follow.
    """
    if not isinstance(field, str):
        raise TypeError(_NOT_TEXT)
    return field != field.strip()


def _textual_fields(
    body: str, comma_after_middle: bool
) -> "tuple[str, str, str] | None":
    """The three fields of a date written with a month NAME.

    THE SEPARATOR IS ONE CHARACTER AND THE SAME ONE BOTH TIMES -- a
    space or a hyphen -- because `17 Mar-2024` is not a shape anybody
    writes, and admitting it would let this member reach for spellings
    the next member is meant to have.

    THE COMMA BELONGS TO ONE SHAPE AND NOT THE OTHER, which is what
    ``comma_after_middle`` decides. `Mar 17, 2024` is written with one
    because the comma follows a DAY; `17 Mar, 2024` puts a comma after
    a month name, which no writer does and no member of this contract
    owns. Stripping it before either member was consulted let the
    day-first member accept a spelling the contract does not describe,
    so a column of them became a date column under a grammar nobody
    had written down.

    Guarantees: accepts a string; returns the first field, the middle
    field and the last field exactly as written, or None where the text
    is not this grammar. Raises TypeError if handed anything that is
    not a string instance. No I/O of any kind.
    """
    if not isinstance(body, str):
        raise TypeError(_NOT_TEXT)
    for mark in (" ", "-"):
        marks: list[int] = []
        place = 0
        for character in body:
            if character == mark:
                marks += [place]
            place = place + 1
        if len(marks) != 2:
            continue
        first = body[0 : marks[0]]
        middle = body[marks[0] + 1 : marks[1]]
        last = body[marks[1] + 1 :]
        if middle[len(middle) - 1 : len(middle)] == ",":
            if not comma_after_middle:
                continue
            middle = middle[0 : len(middle) - 1]
        if not first or not middle or not last:
            continue
        # NO FIELD CARRIES SPACE OF ITS OWN, which is what makes "one
        # separator character, the same one both times" true rather
        # than nearly true. `month_of_name` trims before it matches, so
        # a middle field of ` Mar` answered `03` and `17- Mar-2024` was
        # read as a date under a grammar that permits no such spelling.
        # The day and year fields were never exposed to this -- both
        # ask for ASCII digits and a space is not one -- so the guard
        # is written over all three rather than over the one that
        # happened to need it.
        if _carries_space(first):
            continue
        if _carries_space(middle):
            continue
        if _carries_space(last):
            continue
        return first, middle, last
    return None


def _delimited_fields(
    body: str, mark: str, year_width: int, padded_only: bool = False
) -> "tuple[str, str, str] | None":
    """Three year-last fields split on one delimiter, each at its width.

    The generalization of `_slashed_fields` over the delimiter and the
    width of the year, which is what keeps the dotted and two-digit
    families reading by the same rule as the slashed one rather than by
    a second copy of it. The year comes LAST and is exactly
    ``year_width`` figures; the two fields before it are one or two
    figures each.

    THAT GRAMMAR IS WHAT KEEPS THE FAMILIES APART. A four-figure year
    after slashes is the `month-first-date` pair; a two-figure year
    after slashes is the two-digit pair; a four-figure year after dots
    is the dotted pair; and no spelling satisfies two of them.

    ``padded_only`` REFUSES A ONE-FIGURE FIELD, and it exists for the
    dotted family alone. `1.2.2024` is how a version identifier is
    written, and it is also, character for character, how an unpadded
    dotted date is written -- so a column of versions cleared the date
    line, became a `datetime` column, published endpoints and a ladder
    it had no business publishing, and handed back a twin of ISO days
    where the real column held version numbers. Nothing about the cell
    settles which it is. What does settle it, well enough to be worth a
    rule, is the PADDING: a dotted date is written `17.03.2024` in the
    places that write dotted dates, and a version is not written
    `01.02.2024` anywhere. The unpadded dotted date is therefore read
    as text, which is what it was before this family existed, and the
    version column keeps its own values.

    Guarantees: accepts strings and a positive width; returns the
    first field, the second field and the year, the first two padded to
    two figures and the year exactly as written, or None where the text
    is not this grammar. Raises TypeError if handed anything that is
    not a string instance. No I/O of any kind.
    """
    if not isinstance(body, str):
        raise TypeError(_NOT_TEXT)
    if not isinstance(mark, str):
        raise TypeError(_NOT_TEXT)
    marks: list[int] = []
    place = 0
    for character in body:
        if character == mark:
            marks += [place]
        place = place + 1
    if len(marks) != 2:
        return None
    year = body[marks[1] + 1 :]
    if len(year) != year_width or not _all_ascii_digits(year):
        return None
    written_first = body[0 : marks[0]]
    written_second = body[marks[0] + 1 : marks[1]]
    if padded_only and (
        len(written_first) != 2 or len(written_second) != 2
    ):
        return None
    first = _padded_field(written_first)
    second = _padded_field(written_second)
    if first is None or second is None:
        return None
    return first, second, year


# The year a two-figure year stands for, split at the POSIX pivot: 00
# to 68 are this century, 69 to 99 the last one.
TWO_DIGIT_YEAR_PIVOT = 68


def names_a_zero_field(text: str) -> bool:
    """Whether a padded dotted triple carries a zero where a date cannot.

    THE EVIDENCE THAT A DOTTED TRIPLE IS A VERSION AND NOT A DATE
    (review round 1 of landing L18, item 2). The padding rule separates
    `1.2.24` from `17.03.24` and is silent about `01.00.24`, which is
    padded, is shaped exactly like a date, and is not one: no month is
    the zeroth month and no day is the zeroth day. A firmware column of
    `01.02.24`, `01.03.24`, `01.04.24` and one `01.00.24` therefore had
    299 of its 300 cells read as dates, cleared the parse line with the
    odd one counted as a stray, and became a date column -- where
    before this family existed it kept its versions as a set of
    categories.

    A STRAY IS NOT THE SAME AS A CONTRADICTION, which is why this asks
    about the SHAPE and not about parsing. A cell that is no dotted
    triple at all -- a blank, a marker, a word -- is a stray and the
    parse line exists to tolerate it. A cell that IS a dotted triple
    and names a zero field is the column telling you what it holds, and
    tolerating it reads the column against its own evidence.

    Guarantees: accepts one cell as text; returns whether it is a
    padded dotted triple with a two-figure last field naming a zero.
    Determinism: a function of that text. Raises nothing. No I/O.
    """
    fields = _delimited_fields(text, ".", 2, True)
    if fields is None:
        return False
    first, second, _year = fields
    return first == "00" or second == "00"


def year_of_two_figures(year: str) -> str:
    """The four-figure year a two-figure year is read as.

    THIS IS A GUESS AND THE PACKAGE SAYS SO WHEREVER IT MAKES ONE. A
    two-figure year does not carry its century: `24` is 2024 in most
    tables and 1924 in a table of birth dates, and nothing in the cell
    settles which. The pivot is the POSIX one because it is the
    convention the tools around this one already use, so a person who
    knows any of them knows this. The column's remarks name the rule
    wherever this family is read, so nobody meets it by surprise.

    Guarantees: accepts a string of exactly two ASCII digits; returns
    four figures. Raises TypeError if handed anything that is not a
    string instance. No I/O of any kind.
    """
    if not isinstance(year, str):
        raise TypeError(_NOT_TEXT)
    figures = int(year)
    if figures <= TWO_DIGIT_YEAR_PIVOT:
        return f"20{year}"
    return f"19{year}"


def _parse_clock(text: str) -> "str | None":
    """Return 'HH:MM:SS' for a time of day, or None.

    Accepts HH:MM and HH:MM:SS, with an optional fractional part that
    is read and discarded (the profile records whole seconds).
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    hours = _digits_at(text, 0, 2)
    if hours is None or len(text) < 5 or text[2] != ":":
        return None
    minutes = _digits_at(text, 3, 2)
    if minutes is None:
        return None
    seconds = "00"
    rest = text[5:]
    if rest:
        if rest[0] != ":":
            return None
        found = _digits_at(rest, 1, 2)
        if found is None:
            return None
        seconds = found
        fraction = rest[3:]
        if fraction:
            if fraction[0] != ".":
                return None
            if not _all_ascii_digits(fraction[1:]):
                return None
    if int(hours) > 23 or int(minutes) > 59 or int(seconds) > 60:
        return None
    return f"{hours}:{minutes}:{seconds}"


# THE WRITTEN CLOCK (landing T1, plan P4-D370). A time of day is written
# with its hour in two figures or, below ten, in one; on the 24-hour
# face, or on the 12-hour face with a marker after one space or after
# none -- `14:05`, `2:05`, `2:05 PM`, `2:05pm`, `2:05 p.m.` -- or, where
# the person DECLARED the column a 12-hour clock written without a marker
# (`--twelve-hour`), on that face with none. A column keeps ONE way, its
# STYLE: the hour's width and the face. It is published as a VALUE of
# `clock_form` on the clock role and of the one `datetime_separators`
# word of a slashed stamp, so no key is added. These are this package's
# own words: naming one says how the column's cells were written and
# nothing about what any cell said. The faces stand in tie-break order,
# the 24-hour clock first.
CLOCK_HOUR_WIDTHS = ("hh", "h")
CLOCK_TWELVE_HOUR = " twelve-hour"
_MERIDIEM_PAIRS = (
    ("AM-PM", "AM", "PM"),
    ("am-pm", "am", "pm"),
    ("A.M.-P.M.", "A.M.", "P.M."),
    ("a.m.-p.m.", "a.m.", "p.m."),
)
CLOCK_FACES = (
    "",
    CLOCK_TWELVE_HOUR,
    " AM-PM",
    "AM-PM",
    " am-pm",
    "am-pm",
    " A.M.-P.M.",
    "A.M.-P.M.",
    " a.m.-p.m.",
    "a.m.-p.m.",
)
CLOCK_STYLES = tuple(
    width + face for face in CLOCK_FACES for width in CLOCK_HOUR_WIDTHS
)
DEFAULT_CLOCK_STYLE = "hh"

# THE FORMS A COLUMN OF CLOCK VALUES CAN WEAR: a style at the minute or
# at the second. `hh-mm` and `hh-mm-ss` stand first and are spelled as
# they always were.
CLOCK_HH_MM = "hh-mm"
CLOCK_HH_MM_SS = "hh-mm-ss"

# THE CLOCK WRITTEN AS FIGURES (lane TR, plan P4-D473; rule 5c of the
# zoo-fix reading page, plan P4-D419's ZR.1). A military time `0742`, a
# compact `074512`, and a time with a fraction of a second after a point,
# `074512.123456`, as a monitor or an imaging header writes it: two
# figures of hour, two of minute, two of second where written, and one to
# six figures of fraction. Each is a form of its own, on its own face,
# whose word is this package's: `hh-mm figures`, `hh-mm-ss figures` and
# `hh-mm-ss figures.N` for N figures of fraction. They come AFTER the
# forty forms, so every earlier form keeps its place. NO CELL IS READ IN
# THEM BY INFERENCE: `clock_form` never answers one, so a column of four
# figures is never taken for clock times from its values (four-figure
# codes and keys are written the same way); a column is read in them only
# where the person answered `clock-figures` or declared `--clock-figures`
# (`taxonomy.clock_figures_declared`). The fraction is read and not kept
# (a whole second is the unit, as every clock form's), and the twin writes
# it as noughts at its published width.
CLOCK_FIGURES = " figures"
CLOCK_FIGURE_FRACTIONS_MOST = 6
_FIGURE_FACES = (CLOCK_FIGURES,) + tuple(
    f"{CLOCK_FIGURES}.{figures}" for figures in range(1, CLOCK_FIGURE_FRACTIONS_MOST + 1)
)
CLOCK_FIGURE_FORMS = (
    CLOCK_HH_MM + CLOCK_FIGURES,
    CLOCK_HH_MM_SS + CLOCK_FIGURES,
) + tuple(CLOCK_HH_MM_SS + face for face in _FIGURE_FACES[1:])
CLOCK_FORMS = tuple(
    width + fields + face
    for face in CLOCK_FACES
    for width in CLOCK_HOUR_WIDTHS
    for fields in ("-mm", "-mm-ss")
) + CLOCK_FIGURE_FORMS

# Each form's style and whether it writes seconds, and each style's two
# halves, read off the tables above once. A clock written as figures has
# two figures of hour, so its one style is `hh` on its face.
_FORM_STYLE = {
    **{
        width + fields + face: (width + face, fields == "-mm-ss")
        for face in CLOCK_FACES
        for width in CLOCK_HOUR_WIDTHS
        for fields in ("-mm", "-mm-ss")
    },
    CLOCK_HH_MM + CLOCK_FIGURES: ("hh" + CLOCK_FIGURES, False),
    **{CLOCK_HH_MM_SS + face: ("hh" + face, True) for face in _FIGURE_FACES},
}
_STYLE_PARTS = {
    **{
        width + face: (width, face)
        for face in CLOCK_FACES
        for width in CLOCK_HOUR_WIDTHS
    },
    **{"hh" + face: ("hh", face) for face in _FIGURE_FACES},
}
# How many figures of fraction each form of figures writes after its point.
_FIGURE_FORM_FRACTION = {
    CLOCK_HH_MM + CLOCK_FIGURES: 0,
    **{
        CLOCK_HH_MM_SS + _FIGURE_FACES[figures]: figures
        for figures in range(CLOCK_FIGURE_FRACTIONS_MOST + 1)
    },
}


def clock_figure_fraction(form: str) -> "int | None":
    """How many figures of fraction a clock written as figures writes, or None for any other form (plan P4-D473)."""
    if not isinstance(form, str):
        raise TypeError(_NOT_TEXT)
    if form in _FIGURE_FORM_FRACTION:
        return _FIGURE_FORM_FRACTION[form]
    return None


def clock_figure_form(text: str) -> "str | None":
    """The form of figures one cell's SHAPE writes, or None (plan P4-D473).

    Four figures; six; or six, a point and one to six figures. The shape
    only: whether the cell lies on the clock's grid is `clock_ordinal`'s
    question. Asked of a column the person said holds clock times written
    as figures, never of any other (rule 5c). Raises TypeError for
    anything that is not text. No I/O of any kind.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    size = len(text)
    if size == 4 and _all_ascii_digits(text):
        return CLOCK_FIGURE_FORMS[0]
    if size < 6 or not _all_ascii_digits(text[0:6]):
        return None
    if size == 6:
        return CLOCK_FIGURE_FORMS[1]
    figures = size - 7
    if text[6] != "." or figures < 1 or figures > CLOCK_FIGURE_FRACTIONS_MOST:
        return None
    if not _all_ascii_digits(text[7:]):
        return None
    return CLOCK_HH_MM_SS + f"{CLOCK_FIGURES}.{figures}"


def _figure_clock_second(text: str, form: str) -> "int | None":
    """The second of the day one cell names in a form of figures, or None where it is not that shape or off the grid."""
    if clock_figure_form(text) != form:
        return None
    hours = int(text[0:2])
    minutes = int(text[2:4])
    seconds = int(text[4:6]) if len(text) >= 6 else 0
    if hours > 23 or minutes > 59 or seconds > 59:
        return None
    return hours * 3600 + minutes * 60 + seconds

# How many different values each form can spell, which is the whole of
# what a column of that form can hold: a day has 1,440 minutes and
# 86,400 seconds, and the declared 12-hour face, which shows no marker,
# half of each. The generator needs it to know whether a published count
# of different values is reachable at all.
CLOCK_CAPACITY = {
    form: (60 if _FORM_STYLE[form][1] else 1)
    * (720 if CLOCK_TWELVE_HOUR in form else 1440)
    for form in CLOCK_FORMS
}


def clock_step(form: str) -> int:
    """Seconds per step of one form: 60 at the minute, 1 at the second.

    Raises ValueError for a form this module does not know. No I/O.
    """
    if form not in _FORM_STYLE:
        raise ValueError(_NOT_TEXT)
    return 1 if _FORM_STYLE[form][1] else 60


def clock_style_of(form: str) -> str:
    """The style one form writes in. Raises ValueError for an unknown form."""
    if form not in _FORM_STYLE:
        raise ValueError(_NOT_TEXT)
    return _FORM_STYLE[form][0]


def clock_form_of(style: str, with_seconds: bool) -> str:
    """The form of one style at the minute or at the second.

    Raises ValueError for an unknown style. No I/O of any kind.
    """
    if style not in _STYLE_PARTS:
        raise ValueError(_NOT_TEXT)
    width, face = _STYLE_PARTS[style]
    form = width + ("-mm-ss" if with_seconds else "-mm") + face
    # A fraction is written only beside seconds (plan P4-D473).
    if form not in _FORM_STYLE:
        raise ValueError(_NOT_TEXT)
    return form


def clock_face(style: str) -> str:
    """The face one style writes on. Raises ValueError for an unknown one."""
    if style not in _STYLE_PARTS:
        raise ValueError(_NOT_TEXT)
    return _STYLE_PARTS[style][1]


def clock_hour_width(style: str) -> str:
    """`hh` or `h`. Raises ValueError for an unknown style."""
    if style not in _STYLE_PARTS:
        raise ValueError(_NOT_TEXT)
    return _STYLE_PARTS[style][0]


def clock_parts(
    text: str,
) -> "tuple[int, int, int, bool, int, str, bool] | None":
    """One written clock read whole, or None: the ONE clock reader.

    THE CLOCK ROLE'S READER AND THE SLASHED STAMPS' CLOCK HALF, kept one
    reader as plan amendment A-P4-1 item 2 asks. `H:MM` or `HH:MM`, an
    optional `:SS`, and an optional marker -- `AM PM am pm A.M. P.M. a.m.
    p.m.` -- after ONE space or none. Unmarked, the hour is 0 to 23; marked,
    1 to 12. Minutes and seconds are two figures, 00 to 59.

    REFUSED, each on purpose: a fraction or a leap second (no faithful
    point in the ordinal space), `24:00` (Python's `%H` refuses it), a
    marked hour of 0 or past 12 (`%I` refuses both), `Am`, a one-letter
    marker, a marker after two spaces or a no-break space, a one-figure
    minute and a three-figure hour. NOTHING COMES OFF FIRST: what the
    clock role publishes are the cells themselves, so ` 09:30 ` is not
    read (`clock_form` gives the reason).

    Returns `(hour as written, minute, second, seconds written, figures
    of the hour, face, after noon)`: the face is `""` unmarked, and
    otherwise the space or nothing before the marker pair's own word.
    Determinism: a function of the text. Raises TypeError for anything
    that is not a string instance. No I/O of any kind.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    body = text
    face = ""
    afternoon = False
    size = len(body)
    # A clock ending in a figure carries no marker, which is most of them.
    for pair, morning, evening in (
        () if "0" <= body[size - 1 : size] <= "9" else _MERIDIEM_PAIRS
    ):
        for word, late in ((morning, False), (evening, True)):
            length = len(word)
            if size > length and body[size - length :] == word:
                face = pair
                afternoon = late
                body = body[: size - length]
                if body[len(body) - 1 : len(body)] == " ":
                    face = " " + pair
                    body = body[: len(body) - 1]
                break
        if face:
            break
    colon = 1 if body[1:2] == ":" else 2
    if body[colon : colon + 1] != ":":
        return None
    hours = body[0:colon]
    if not _all_ascii_digits(hours):
        return None
    rest = body[colon + 1 :]
    if len(rest) == 2:
        written = False
        seconds = 0
    elif len(rest) == 5 and rest[2] == ":":
        found = _digits_at(rest, 3, 2)
        if found is None:
            return None
        written = True
        seconds = int(found)
    else:
        return None
    minutes = _digits_at(rest, 0, 2)
    if minutes is None:
        return None
    hour = int(hours)
    minute = int(minutes)
    if minute > 59 or seconds > 59:
        return None
    if face:
        if hour < 1 or hour > 12:
            return None
    elif hour > 23:
        return None
    return hour, minute, seconds, written, colon, face, afternoon


def clock_second(
    parts: "tuple[int, int, int, bool, int, str, bool]", face: str
) -> "int | None":
    """The second of the day one read clock names on a column's face.

    A marked cell names its own instant: `12:30 AM` is 00:30, `12:00 PM`
    noon. An unmarked cell is read on the 24-hour face, or -- on a column
    declared a 12-hour clock -- on that face, where 12 is the top of the
    dial (`12:15` is 00:15, as Python's `%I` reads it with no `%p`) and an
    hour of 0 or past 12 names nothing. None where the cell does not read
    on that face. Determinism: a function of the two. Raises nothing.
    """
    hour, minute, second, _written, _figures, written_face, late = parts
    if written_face:
        if written_face != face:
            return None
        hour = (hour % 12) + (12 if late else 0)
    elif face == CLOCK_TWELVE_HOUR:
        if hour < 1 or hour > 12:
            return None
        hour = hour % 12
    elif face:
        return None
    return hour * 3600 + minute * 60 + second


def clock_shown_width(
    parts: "tuple[int, int, int, bool, int, str, bool]",
) -> str:
    """The hour width one read clock SHOWS: `h`, `hh`, or "" for none.

    Only an hour below ten shows a width; `10` to `23` are the same in
    both. Determinism: a function of the parts. Raises nothing. No I/O.
    """
    if parts[0] >= 10:
        return ""
    return "h" if parts[4] == 1 else "hh"


def clock_fits(
    parts: "tuple[int, int, int, bool, int, str, bool]", style: str
) -> bool:
    """Whether one read clock is written exactly in one style.

    Its face reads on the style's face, and its hour shows the style's
    width or none (V5 form checks by fit, plan P4-D370). Raises
    ValueError for an unknown style. No I/O of any kind.
    """
    if style not in _STYLE_PARTS:
        raise ValueError(_NOT_TEXT)
    width, face = _STYLE_PARTS[style]
    if clock_second(parts, face) is None:
        return False
    shown = clock_shown_width(parts)
    return shown == "" or shown == width


def clock_style_of_cells(
    read: "list[tuple[int, int, int, bool, int, str, bool]]",
    twelve_hour: bool,
) -> str:
    """The ONE style a column of read clocks keeps (plan P4-D370).

    THE FACE MOST CELLS WROTE, ties to the 24-hour clock and then in
    `CLOCK_FACES` order; a column DECLARED a 12-hour clock reads its
    unmarked cells on that face. THE WIDTH MOST OF ITS CELLS SHOWED,
    ties to two figures, so a column showing no width keeps today's
    `hh`. The cells of another face are counted unread by the caller;
    the cells of another WIDTH are read and counted into the column's,
    as a spelling below the floor is counted into the commonest (owner
    ruling 6 of 2026-09-17), and their twin writes them the column's way.

    Guarantees: accepts the parts of every read cell and whether the
    column is declared; returns a member of `CLOCK_STYLES`.
    Determinism: a function of the two. Raises nothing. No I/O.
    """
    tally: "dict[str, int]" = {}
    for parts in read:
        face = parts[5]
        tally[face] = (tally[face] if face in tally else 0) + 1
    chosen = ""
    best = -1
    for face in CLOCK_FACES:
        if face in tally and tally[face] > best:
            chosen = face
            best = tally[face]
    if twelve_hour and chosen == "":
        chosen = CLOCK_TWELVE_HOUR
    ones = 0
    twos = 0
    for parts in read:
        if clock_second(parts, chosen) is None:
            continue
        shown = clock_shown_width(parts)
        if shown == "h":
            ones = ones + 1
        elif shown == "hh":
            twos = twos + 1
    return ("h" if ones > twos else "hh") + chosen


def written_clock(second: int, with_seconds: bool, style: str) -> str:
    """One second of the day written in one style: the ONE clock writer.

    The inverse of `clock_parts` read by `clock_second` on the style's
    face, so a producer, a generator and an oracle cannot write one
    instant two ways. Midnight on a 12-hour face is `12:00 AM`, or `12:00`
    where no marker is written. On the declared unmarked face an instant
    after noon is written on the dial it shows, an hour less twelve,
    which is how such a clock writes it.

    Guarantees: accepts a whole second of the day, whether to write the
    seconds, and a member of `CLOCK_STYLES`; returns the text. Raises
    ValueError for a second outside the day or an unknown style. No I/O.
    """
    if isinstance(second, bool) or not isinstance(second, int):
        raise ValueError(_NOT_TEXT)
    if second < 0 or second >= 86400 or style not in _STYLE_PARTS:
        raise ValueError(_NOT_TEXT)
    width, face = _STYLE_PARTS[style]
    hours = second // 3600
    minutes = (second % 3600) // 60
    # -- lane TR (P4-D473): figures alone, the fraction as noughts.
    if face in _FIGURE_FACES:
        figures = f"{hours:02d}{minutes:02d}"
        if not with_seconds:
            return figures
        fraction = int(face[len(CLOCK_FIGURES) + 1 :]) if face != CLOCK_FIGURES else 0
        return f"{figures}{second % 60:02d}" + ("." + "0" * fraction if fraction else "")
    marker = ""
    shown = hours
    if face:
        shown = (hours % 12) if hours % 12 else 12
    if face and face != CLOCK_TWELVE_HOUR:
        join = " " if face[0] == " " else ""
        for pair, morning, evening in _MERIDIEM_PAIRS:
            if face == join + pair:
                marker = join + (morning if hours < 12 else evening)
    hour_text = f"{shown:02d}" if width == "hh" else f"{shown}"
    text = f"{hour_text}:{minutes:02d}"
    if with_seconds:
        text = f"{text}:{second % 60:02d}"
    return text + marker


def clock_form(text: str) -> "str | None":
    """Which form one cell SHOWS, or None where it is no clock at all.

    Its precision, its face as written, and its hour's width -- two
    figures where the hour shows none (`10` to `23`). A cell never shows
    the declared 12-hour face, which is a column's, not a cell's.

    THE READER IS `clock_parts`, and its refusals are this one's: a
    fraction, a leap second, `24:00`, a marked hour of 0 or past 12, and
    ANYTHING AROUND THE CLOCK -- nothing comes off first, because what
    the clock role publishes are the CELLS THEMSELVES, and trimming would
    let a column of ` 09:30 ` cells publish `09:30`, a string no row of
    that table holds.

    Guarantees: the answer is one of `CLOCK_FORMS` or nothing, a word of
    this module's own vocabulary, so no spelling travels out through it.
    Determinism: a function of the text. Raises TypeError for anything
    that is not a string instance. No I/O of any kind.
    """
    parts = clock_parts(text)
    if parts is None:
        return None
    width = clock_shown_width(parts) or "hh"
    return width + ("-mm-ss" if parts[3] else "-mm") + parts[5]


def clock_ordinal(text: str, form: str) -> "int | None":
    """Where one cell stands in its own form's unit, or None.

    Minutes of day at the minute, seconds of day at the second -- the
    unit the form itself sets, on the form's face -- so every ordinal has
    a spelling in that form and no value the generator interpolates is
    ever truncated or widened to fit a cell.

    None where the cell does not read in the form: another precision or
    another face, which is how such a cell is counted unparsed rather
    than silently re-read. A cell of the other hour WIDTH reads, because
    a column counts it into its own (`clock_style_of_cells`).

    Guarantees: accepts one cell's text and one of `CLOCK_FORMS`;
    returns a whole number below that form's capacity, or nothing.
    Determinism: a function of the two. Errors raised: TypeError through
    `clock_parts`; ValueError for a form this module does not know.
    Boundary: the answer is a COUNT. No I/O of any kind.
    """
    if form not in _FORM_STYLE:
        raise ValueError(_NOT_TEXT)
    # -- lane TR (P4-D473): a form of figures reads its own shape alone.
    if form in _FIGURE_FORM_FRACTION:
        if not isinstance(text, str):
            raise TypeError(_NOT_TEXT)
        at = _figure_clock_second(text, form)
        if at is None:
            return None
        return at if _FORM_STYLE[form][1] else at // 60
    parts = clock_parts(text)
    if parts is None:
        return None
    style, with_seconds = _FORM_STYLE[form]
    if parts[3] != with_seconds:
        return None
    second = clock_second(parts, _STYLE_PARTS[style][1])
    if second is None:
        return None
    return second if with_seconds else second // 60


def clock_spelling(ordinal: int, form: str) -> str:
    """The one spelling of one ordinal in one form.

    The inverse of `clock_ordinal`, written by `written_clock`, so a
    producer and a generator cannot spell the same moment two ways.

    Guarantees: accepts a whole number below the form's capacity and
    one of `CLOCK_FORMS`; returns the text. Determinism: a function of
    the two. Errors raised: ValueError for an unknown form or an ordinal
    outside the form's space. No I/O of any kind.
    """
    if form not in _FORM_STYLE:
        raise ValueError(_NOT_TEXT)
    if isinstance(ordinal, bool) or not isinstance(ordinal, int):
        raise ValueError(_NOT_TEXT)
    if ordinal < 0 or ordinal >= CLOCK_CAPACITY[form]:
        raise ValueError(_NOT_TEXT)
    style, with_seconds = _FORM_STYLE[form]
    return written_clock(
        ordinal if with_seconds else ordinal * 60, with_seconds, style
    )


def clock_held_by_fit(
    published: str, measured: str, cells: "list[str]", stamps: bool
) -> bool:
    """Whether a file's written clock HOLDS a published style (V5, P4-D370).

    THE STYLE IS HELD BY FIT, not by equality. A faithful twin that drew
    no hour below ten shows no width, and is described again as `hh`; it
    holds a published `h`, because every one of its cells fits it. So:
    the same style holds; another FACE never does; and another width
    holds exactly where no cell that reads on the face shows a width
    other than the published one. `stamps` says the cells are slashed
    stamps, whose clock is the half after the first space.

    Guarantees: accepts two members of `CLOCK_STYLES` and the file's
    cells; returns a bool. Determinism: a function of the four. Raises
    ValueError for an unknown style. No I/O of any kind.
    """
    if published not in _STYLE_PARTS or measured not in _STYLE_PARTS:
        raise ValueError(_NOT_TEXT)
    if published == measured:
        return True
    width, face = _STYLE_PARTS[published]
    if _STYLE_PARTS[measured][1] != face:
        return False
    for cell in cells:
        parts = clock_parts(stamp_halves(cell)[1] if stamps else cell)
        if parts is None or clock_second(parts, face) is None:
            continue
        shown = clock_shown_width(parts)
        if shown and shown != width:
            return False
    return True


def clock_style_said(style: str) -> str:
    """One written clock in the words a summary uses (contract NF109).

    Words of this package's own: the hour's width and the face, never a
    cell. Raises ValueError for an unknown style. No I/O of any kind.
    """
    if style not in _STYLE_PARTS:
        raise ValueError(_NOT_TEXT)
    width, face = _STYLE_PARTS[style]
    hour = "the hour in two figures"
    if width == "h":
        hour = "the hour in one figure below ten"
    if not face:
        return f"{hour}, on a 24-hour clock"
    if face == CLOCK_TWELVE_HOUR:
        return f"{hour}, on a 12-hour clock with no AM or PM"
    join = " " if face[0] == " " else ""
    for pair, morning, evening in _MERIDIEM_PAIRS:
        if face == join + pair:
            where = "after a space" if join else "straight after the time"
            return f"{hour}, on a 12-hour clock with {morning} or {evening} {where}"
    return hour


def stamp_word(style: str) -> str:
    """The one `datetime_separators` word of a slashed stamp in one style.

    `space` for today's two-figure 24-hour clock, so a column that reads
    today keeps every byte, and `space <style>` otherwise. Raises
    ValueError for an unknown style. No I/O of any kind.
    """
    if style not in _STYLE_PARTS:
        raise ValueError(_NOT_TEXT)
    if style == DEFAULT_CLOCK_STYLE:
        return "space"
    return "space " + style


def stamp_style(word: str) -> "str | None":
    """The style one stamp word names, or None for a word that names none."""
    if not isinstance(word, str):
        raise TypeError(_NOT_TEXT)
    if word == "space":
        return DEFAULT_CLOCK_STYLE
    # A clock written as figures is a column's form, never a stamp's (plan P4-D473).
    if word[0:6] == "space " and word[6:] in CLOCK_STYLES:
        if word[6:] != DEFAULT_CLOCK_STYLE:
            return word[6:]
    return None


# Every word a slashed stamp's one `datetime_separators` key can be
# (contract D12a), `space` first.
STAMP_SEPARATORS = tuple(
    "space" if style == DEFAULT_CLOCK_STYLE else "space " + style
    for style in CLOCK_STYLES
)


def _split_offset(text: str) -> "tuple[str, str] | None":
    """Split a time from its UTC offset. Returns (time, offset marker).

    The offset marker is '' when there is none, 'Z' for a trailing Z,
    and the signed offset text otherwise. Returns None when a trailing
    offset is present but malformed.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    if not text:
        return None
    last = text[len(text) - 1]
    if last == "Z" or last == "z":
        return text[: len(text) - 1], "Z"
    if len(text) >= 6:
        marker = text[len(text) - 6]
        if marker == "+" or marker == "-":
            offset = text[len(text) - 6 :]
            hours = _digits_at(offset, 1, 2)
            if hours is None or offset[3] != ":":
                return None
            minutes = _digits_at(offset, 4, 2)
            if minutes is None:
                return None
            # A UTC offset has real bounds: no zone is further than 14
            # hours from UTC and no zone's minute field reaches 60.
            # '+99:99' and '+24:60' used to be accepted and published as
            # though they named a place (review item P1-R1-F9).
            if int(hours) > 14 or int(minutes) > 59:
                return None
            if int(hours) == 14 and int(minutes) != 0:
                return None
            return text[: len(text) - 6], offset
    return text, ""


def _stamp_clock(text: str) -> "str | None":
    """A slashed stamp's clock half as canonical `HH:MM:SS`, or None.

    Read by `clock_parts`; an unmarked hour on the 24-hour face, which is
    the reading a column keeps unless it is declared a 12-hour clock
    (`stamp_canonical` then moves its top of the dial). No I/O.
    """
    parts = clock_parts(text)
    if parts is None:
        return None
    second = clock_second(parts, parts[5])
    if second is None:
        return None
    return (
        f"{second // 3600:02d}:{(second % 3600) // 60:02d}:{second % 60:02d}"
    )


def stamp_halves(text: str) -> "tuple[str, str]":
    """A slashed stamp's date half with its one space, and its clock half.

    Split at the FIRST space, as the stamp members split it (landing T1).
    Raises TypeError for anything that is not a string instance. No I/O.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    body = text.strip()
    mark = body.find(" ")
    return body[0 : mark + 1], body[mark + 1 :]


def stamp_canonical(canonical: str, style: str) -> str:
    """A slashed stamp's canonical text on its column's face (landing T1).

    The reader gives an unmarked hour on the 24-hour face; on a column
    declared a 12-hour clock written without a marker, `12` is the top
    of the dial, so `... 12:15:00` is `... 00:15:00` -- Python's `%I`
    with no `%p` reads it so. Every other style returns the text as it
    is. Asked only of cells that read on that face, whose hour is 1 to
    12. Raises nothing. No I/O of any kind.
    """
    if style == DEFAULT_CLOCK_STYLE or style not in _STYLE_PARTS:
        return canonical
    if _STYLE_PARTS[style][1] != CLOCK_TWELVE_HOUR:
        return canonical
    if canonical[11:13] != "12":
        return canonical
    return f"{canonical[0:11]}00{canonical[13:]}"


def parse_datetime(text: str, format_name: str) -> "tuple[str, str] | None":
    """Read ``text`` under one named format; return (canonical, offset).

    The canonical form is 'YYYY-MM-DD' for a date, 'YYYY-MM-DD HH:MM:SS'
    for a date and time, and 'YYYY-Qn' for a quarter -- all of which
    sort correctly as plain text, which is how the profile compares
    them. The second element records the UTC offset that was present:
    '' for none, 'Z', or the signed offset exactly as written.

    Guarantees: accepts text and a name from DATE_FORMATS; returns the
    pair or None; raises TypeError if handed anything that is not a
    string instance, and never raises for unparseable text. A date that
    does not exist in the calendar (a 31st of February, a 13th month)
    is not parsed. No I/O of any kind.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    if not isinstance(format_name, str):
        raise TypeError(_NOT_TEXT)
    if format_name[0:7] == LAYOUT_PREFIX:
        # THE LAYOUT MEMBER (landing R2a, plan P4-D383), read whole: a
        # layout trims nothing, so a cell is its own text or no date --
        # but for one standing in for a two-figure member in a declared
        # century, which reads as that member does (`layout_reading`).
        items = layout_items(format_name)
        if items is None:
            return None
        read_whole = layout_reading(text, items)
        if read_whole is None:
            return None
        return read_whole[0], read_whole[1]
    body = text.strip()
    if not body:
        return None
    if format_name == "iso-date":
        if len(body) != 10 or body[4] != "-" or body[7] != "-":
            return None
        year = _digits_at(body, 0, 4)
        month = _digits_at(body, 5, 2)
        day = _digits_at(body, 8, 2)
        if year is None or month is None or day is None:
            return None
        canonical = _canonical_date(year, month, day)
        if canonical is None:
            return None
        return canonical, ""
    if format_name == "iso-datetime":
        if len(body) < 16 or body[4] != "-" or body[7] != "-":
            return None
        separator = body[10]
        if separator != "T" and separator != " " and separator != "t":
            return None
        year = _digits_at(body, 0, 4)
        month = _digits_at(body, 5, 2)
        day = _digits_at(body, 8, 2)
        if year is None or month is None or day is None:
            return None
        date_part = _canonical_date(year, month, day)
        if date_part is None:
            return None
        split = _split_offset(body[11:])
        if split is None:
            return None
        clock = _parse_clock(split[0])
        if clock is None:
            return None
        return f"{date_part} {clock}", split[1]
    if format_name == "iso-mixed":
        # THE JOINT ISO READING. A cell conforms when EITHER ISO member
        # reads it, and a whole date is read at the family's finest
        # resolution -- midnight of that day -- because the column is
        # described at that resolution and a date-form cell has no
        # other place in it.
        found = parse_datetime(text, "iso-datetime")
        if found is not None:
            return found
        whole = parse_datetime(text, "iso-date")
        if whole is None:
            return None
        return f"{whole[0]} 00:00:00", whole[1]
    if format_name == "slashed-iso-date":
        # THE YEAR LEADS, WHICH IS WHAT MAKES IT UNAMBIGUOUS. A slashed
        # date whose first field is four figures cannot be read the
        # other way round -- there is no calendar in which the day or
        # the month is a four-figure number -- so this form joins the
        # table without the day-first question the two-figure slashed
        # forms carry (plan P4-D4.3 item 1).
        if len(body) != 10 or body[4] != "/" or body[7] != "/":
            return None
        year = _digits_at(body, 0, 4)
        month = _digits_at(body, 5, 2)
        day = _digits_at(body, 8, 2)
        if year is None or month is None or day is None:
            return None
        canonical = _canonical_date(year, month, day)
        if canonical is None:
            return None
        return canonical, ""
    if format_name == "compact-date":
        if len(body) != 8 or not _all_ascii_digits(body):
            return None
        canonical = _canonical_date(body[0:4], body[4:6], body[6:8])
        if canonical is None:
            return None
        return canonical, ""
    if (
        format_name == "textual-day-first-date"
        or format_name == "textual-month-first-date"
    ):
        # A DAY, A MONTH NAME AND A FOUR-FIGURE YEAR, in the order the
        # member names (plan P4-D15). The name is what makes this pair
        # unambiguous where the slashed pair is not: no evidence and no
        # setting is consulted, because `Mar` cannot be a day.
        fields = _textual_fields(
            body, format_name == "textual-month-first-date"
        )
        if fields is None:
            return None
        first, middle, last = fields
        if len(last) != 4 or not _all_ascii_digits(last):
            return None
        if format_name == "textual-day-first-date":
            day = _padded_field(first)
            month = month_of_name(middle)
        else:
            month = month_of_name(first)
            day = _padded_field(middle)
        if day is None or month is None:
            return None
        canonical = _canonical_date(last, month, day)
        if canonical is None:
            return None
        return canonical, ""
    if (
        format_name == "two-digit-month-first-date"
        or format_name == "two-digit-day-first-date"
        or format_name == "dotted-two-digit-month-first-date"
        or format_name == "dotted-two-digit-day-first-date"
    ):
        # A DATE WHOSE YEAR IS TWO FIGURES (plan P4-D15; the dotted
        # half is residual R-P4-4, landing L18). The century is not in
        # the cell, so it is decided by the pivot `year_of_two_figures`
        # fixes and named in the column's remarks.
        #
        # ONE BRANCH FOR BOTH PUNCTUATIONS, because they are one
        # grammar: three year-last fields on one mark, the year two
        # figures. Writing the dotted half as a second copy is how the
        # families come to disagree, which is the reason
        # `_delimited_fields` exists at all.
        dotted = format_name.startswith("dotted-")
        # PADDED ONLY WHERE THE MARK IS A DOT, and for the reason the
        # four-figure dotted family gives: `1.2.24` is how a version
        # identifier is written and, character for character, how an
        # unpadded dotted date is written. Nothing in the cell settles
        # it; the padding does, well enough to be worth a rule. A
        # slashed `1/2/24` carries no such rival and keeps its reading.
        fields = _delimited_fields(
            body, "." if dotted else "/", 2, dotted
        )
        if fields is None:
            return None
        first, second, short = fields
        year = year_of_two_figures(short)
        if format_name.endswith("month-first-date"):
            canonical = _canonical_date(year, first, second)
        else:
            canonical = _canonical_date(year, second, first)
        if canonical is None:
            return None
        return canonical, ""
    if (
        format_name == "dotted-month-first-date"
        or format_name == "dotted-day-first-date"
    ):
        # THE SAME GRAMMAR WRITTEN WITH DOTS (plan P4-D15). Two dots and
        # a four-figure year last, which no decimal number satisfies:
        # `17.03` carries one dot and is a number, `17.03.2024` carries
        # two and is not.
        fields = _delimited_fields(body, ".", 4, True)
        if fields is None:
            return None
        first, second, year = fields
        if format_name == "dotted-month-first-date":
            canonical = _canonical_date(year, first, second)
        else:
            canonical = _canonical_date(year, second, first)
        if canonical is None:
            return None
        return canonical, ""
    if format_name == "month-first-date" or format_name == "day-first-date":
        # PADDED OR NOT, AND THE FAMILIES STILL DO NOT OVERLAP (plan
        # amendment A-P4-1 item 1). The ten-character rule retired here
        # and here only: the year still has to be four figures and
        # still has to come last, which is what keeps `3/5/2024` out of
        # every other member's reach.
        fields = _slashed_fields(body)
        if fields is None:
            return None
        first, second, year = fields
        if format_name == "month-first-date":
            canonical = _canonical_date(year, first, second)
        else:
            canonical = _canonical_date(year, second, first)
        if canonical is None:
            return None
        return canonical, ""
    if (
        format_name == "month-first-datetime"
        or format_name == "day-first-datetime"
    ):
        # A SLASHED DATE, ONE SPACE, THEN A CLOCK (plan amendment
        # A-P4-1 item 2). The date half is the same grammar the two
        # date-only slashed members read, padded or not; the clock half
        # is the time-of-day role's own reader, `clock_parts`, so a stamp
        # this reads is one whose two halves are each already read
        # somewhere in this module. SPLIT AT THE FIRST SPACE (landing T1):
        # the date half holds none, and a clock may carry its marker after
        # one (`3/17/2024 2:05 PM`).
        mark = body.find(" ")
        if mark < 1:
            return None
        fields = _slashed_fields(body[0:mark])
        if fields is None:
            return None
        first, second, year = fields
        if format_name == "month-first-datetime":
            date_part = _canonical_date(year, first, second)
        else:
            date_part = _canonical_date(year, second, first)
        if date_part is None:
            return None
        # THE CLOCK HALF IS THE TIME-OF-DAY ROLE'S OWN READER AND
        # NOTHING WIDER, which is what the amendment fixes and what
        # keeps these two members from quietly accepting a fractional
        # second the contract's row for them does not mention.
        clock = _stamp_clock(body[mark + 1 :])
        if clock is None:
            return None
        return f"{date_part} {clock}", ""
    if format_name == "slashed-iso-datetime":
        # A `slashed-iso-date`, ONE space, then a clock in one of the
        # time-of-day role's forms (landing 2b.3; forty of them since
        # landing T1, contract C6-10a). Both halves are read by readers
        # this module already has, exactly as the two slashed stamps
        # above are built, so a stamp this accepts is one whose date half
        # `slashed-iso-date` accepts and whose clock half `clock_form`
        # does; a fraction, an offset or a second space is refused.
        mark = body.find(" ")
        if mark != 10:
            return None
        whole = parse_datetime(body[0:mark], "slashed-iso-date")
        if whole is None:
            return None
        clock = _stamp_clock(body[mark + 1 :])
        if clock is None:
            return None
        return f"{whole[0]} {clock}", ""
    if format_name == "iso-month":
        # A MONTH NAMES A SPAN, WHICH IS WHY IT HAS A SPACE OF ITS OWN
        # (plan P4-D4.3 item 2). `2024-03` is not a day and turning it
        # into one would put a value in the column that no cell holds,
        # so the canonical form IS the text and it sorts as text.
        if len(body) != 7 or body[4] != "-":
            return None
        year = _digits_at(body, 0, 4)
        month = _digits_at(body, 5, 2)
        if year is None or month is None:
            return None
        if int(month) < 1 or int(month) > 12:
            return None
        # THE YEAR IS ONE THE CALENDAR HAS. `valid_date` refuses year
        # zero for every reader that names a day, and the two SPAN
        # readers have to refuse it for the same reason: the contract's
        # canonical form runs from `0001` up, and a producer that
        # published `0000-01` would write a description its own loader
        # is meant to refuse (review item P4-DATE3-F4).
        if int(year) < 1:
            return None
        return f"{year}-{month}", ""
    if format_name == "year-quarter":
        if len(body) != 7 or body[4] != "-":
            return None
        marker = body[5]
        if marker != "Q" and marker != "q":
            return None
        year = _digits_at(body, 0, 4)
        quarter = body[6]
        if year is None or quarter < "1" or quarter > "4":
            return None
        # The same year rule, and it was missing here before the month
        # made it visible (review item P4-DATE3-F4).
        if int(year) < 1:
            return None
        return f"{year}-Q{quarter}", ""
    return None


# -- how a date was WRITTEN, beside what it was read as (landing 2b.6) --
#
# THE REVERSAL OF OWNER DECISION 5 (owner ruling of 2026-09-15: the twin
# writes anything as the original source wrote it). Everything above this
# line READS a cell and answers which instant it names, and a reading is
# deliberately lossy about spelling: `03/17/2024`, `3/17/2024`,
# `17.03.2024` and `17-MAR-2024` all answer `2024-03-17`. Decision 5 then
# had the twin write that answer back in ISO, so a month-first table got
# ISO twin dates and every parsing call a person had written against
# their own export failed on every cell of the twin.
#
# What follows is the other direction: the vocabulary of the conventions
# one member admits, a reader per convention so that the describing step
# can COUNT them, and one writer that is the inverse of `parse_datetime`
# under a member and a style. Every census here counts FORMS -- how cells
# were written -- and never a value of anybody's table.

# The members whose month and day fields may be written with one figure
# or with two. Everything else fixes both widths, so nothing is left for
# a census to say: the dotted families are padded by C6-22, and the ISO,
# slashed-ISO and compact families are fixed width by their own readers.
VARIABLE_WIDTH_MEMBERS = (
    "month-first-date",
    "day-first-date",
    "two-digit-month-first-date",
    "two-digit-day-first-date",
    "month-first-datetime",
    "day-first-datetime",
)

# The two members that write the month as an English NAME.
TEXTUAL_MEMBERS = (
    "textual-day-first-date",
    "textual-month-first-date",
)

# The members whose year is written with TWO figures.
TWO_FIGURE_MEMBERS = (
    "two-digit-month-first-date",
    "two-digit-day-first-date",
    "dotted-two-digit-month-first-date",
    "dotted-two-digit-day-first-date",
)

# The members written with dots, which are padded on both fields.
DOTTED_MEMBERS = (
    "dotted-month-first-date",
    "dotted-day-first-date",
    "dotted-two-digit-month-first-date",
    "dotted-two-digit-day-first-date",
)

# Which of the two numeric fields comes first, written out rather than
# worked out from the member's name: `month-first-datetime` does not end
# in `-date`, and a rule that read the name got that one member wrong.
MONTH_FIRST_MEMBERS = (
    "month-first-date",
    "dotted-month-first-date",
    "two-digit-month-first-date",
    "dotted-two-digit-month-first-date",
    "month-first-datetime",
    "textual-month-first-date",
)
DAY_FIRST_MEMBERS = (
    "day-first-date",
    "dotted-day-first-date",
    "two-digit-day-first-date",
    "dotted-two-digit-day-first-date",
    "day-first-datetime",
    "textual-day-first-date",
)

# HOW WIDE A CELL WROTE THE FIELDS THAT COULD SHOW IT, as ONE word per
# cell rather than one per field. The skeptic of the spelling audit
# measured why: on a column half written `%m/%d/%Y` and half `m/d/yyyy`,
# not one real cell mixed the two, and two independent rotations would
# have written about half the cells that could show it in a style no row
# used -- `03/5/2024`. So the census is JOINT, over the cell.
#
# A field SHOWS its width only where its value is below ten. `17` is two
# figures under either convention, so a cell whose month and day are both
# above nine is counted under no key at all, and this census's total is
# the cells that could show something.
#
# AND A CELL WHERE ONLY ONE FIELD SHOWS says WHICH field it was (plan
# P4-D132). The four joint words are about a cell whose two fields are
# both below ten; a cell with one such field is counted under the field
# that showed it. Counted under the bare `padded` or `unpadded` instead,
# as the first revision did, a column written `m/dd/yyyy` published
# `unpadded` for every January-to-September date past the ninth and
# `padded` for every October-to-December date before the tenth, and its
# twin spent those words on cells whose OTHER field showed: measured on
# 400 dates, 106 twin cells were written `5/4/2024` or `08/28/2022`,
# conventions no real cell used.
WIDTH_PADDED = "padded"
WIDTH_UNPADDED = "unpadded"
WIDTH_FIRST_PADDED = "first-padded"
WIDTH_SECOND_PADDED = "second-padded"
WIDTH_FIRST_FIELD_PADDED = "first-field-padded"
WIDTH_FIRST_FIELD_UNPADDED = "first-field-unpadded"
WIDTH_SECOND_FIELD_PADDED = "second-field-padded"
WIDTH_SECOND_FIELD_UNPADDED = "second-field-unpadded"
# The four words for a cell whose two fields both show a width.
FIELD_WIDTH_STYLES_BOTH = (
    WIDTH_PADDED,
    WIDTH_UNPADDED,
    WIDTH_FIRST_PADDED,
    WIDTH_SECOND_PADDED,
)
# The two words for a cell whose FIRST field alone shows one, and the two
# for its SECOND field alone.
FIELD_WIDTH_STYLES_FIRST = (WIDTH_FIRST_FIELD_PADDED, WIDTH_FIRST_FIELD_UNPADDED)
FIELD_WIDTH_STYLES_SECOND = (
    WIDTH_SECOND_FIELD_PADDED,
    WIDTH_SECOND_FIELD_UNPADDED,
)
FIELD_WIDTH_STYLES = (
    FIELD_WIDTH_STYLES_BOTH
    + FIELD_WIDTH_STYLES_FIRST
    + FIELD_WIDTH_STYLES_SECOND
)

# HOW A MONTH NAME WAS WRITTEN, again as one joint word: the case, the
# length, the mark between the fields and whether a comma followed the
# day. Joint for the reason the widths are: a hand-entered column mixing
# `17-MAR-2024` with `17 Mar 2024` carries the case and the mark
# together, and independent rotations would invent `17 MAR 2024`.
NAME_CASES = ("upper", "title", "lower")
NAME_LENGTHS = ("abbreviated", "full")
NAME_MARKS = ("space", "hyphen")
NAME_COMMAS = ("comma", "no-comma")
# THE LENGTH A NAME OF MAY SHOWS, which is neither (plan P4-D133). `May`
# is its own abbreviation, so a cell of May says nothing about length --
# but it says everything else: its case, its mark and its comma. The
# first revision counted such a cell under no key at all, so a column of
# `17-MAY-2024` published an empty census and its twin was written
# `17 May 2024`: `%d-%b-%Y` read 240 real cells of 240 and no twin cell.
NAME_LENGTH_EITHER = "either"


def _name_styles() -> "tuple[str, ...]":
    """Every joint month-name style, built from the four vocabularies."""
    built: "list[str]" = []
    for case in NAME_CASES:
        for length in NAME_LENGTHS:
            for mark in NAME_MARKS:
                for comma in NAME_COMMAS:
                    built += [f"{case}-{length}-{mark}-{comma}"]
    return tuple(built)


MONTH_NAME_STYLES_RESOLVED = _name_styles()


def _either_styles(no_comma: bool) -> "tuple[str, ...]":
    """Every joint style a cell of MAY can show, its length `either`."""
    built: "list[str]" = []
    for case in NAME_CASES:
        for mark in NAME_MARKS:
            for comma in NAME_COMMAS:
                if no_comma and comma == "comma":
                    continue
                built += [f"{case}-{NAME_LENGTH_EITHER}-{mark}-{comma}"]
    return tuple(built)


MONTH_NAME_STYLES_EITHER = _either_styles(False)
MONTH_NAME_STYLES = MONTH_NAME_STYLES_RESOLVED + MONTH_NAME_STYLES_EITHER


def _no_comma_styles() -> "tuple[str, ...]":
    """The styles a DAY-FIRST textual column can wear.

    `17 Mar, 2024` puts a comma after a month name, which no writer does
    and which `_textual_fields` refuses, so half the joint vocabulary is
    unreachable for that member and the contract says so rather than
    leaving a loader to accept a count no producer can write.
    """
    built: "list[str]" = []
    for case in NAME_CASES:
        for length in NAME_LENGTHS:
            for mark in NAME_MARKS:
                built += [f"{case}-{length}-{mark}-no-comma"]
    return tuple(built)


MONTH_NAME_STYLES_NO_COMMA_RESOLVED = _no_comma_styles()
MONTH_NAME_STYLES_NO_COMMA_EITHER = _either_styles(True)
MONTH_NAME_STYLES_NO_COMMA = (
    MONTH_NAME_STYLES_NO_COMMA_RESOLVED + MONTH_NAME_STYLES_NO_COMMA_EITHER
)


def name_styles_of(format_name: str) -> "tuple[str, ...]":
    """The styles naming a LENGTH that one textual member's cells can show."""
    if format_name == "textual-day-first-date":
        return MONTH_NAME_STYLES_NO_COMMA_RESOLVED
    return MONTH_NAME_STYLES_RESOLVED


def name_styles_either_of(format_name: str) -> "tuple[str, ...]":
    """The `either` styles one textual member's cells of MAY can show."""
    if format_name == "textual-day-first-date":
        return MONTH_NAME_STYLES_NO_COMMA_EITHER
    return MONTH_NAME_STYLES_EITHER


def name_style_at_length(style: str, to_either: bool) -> str:
    """One joint style with its length set aside or set (plan P4-D133).

    `to_either` true gives the `either` word a cell of May writes;
    false gives the abbreviated word, which is the length a rank that must
    show one takes where the census names no length at all -- the same
    length `DEFAULT_NAME_STYLE` has always carried.

    Guarantees: accepts a joint style word; returns a joint style word.
    Determinism: a function of the two. Raises TypeError for a style that
    is not text. No I/O of any kind.
    """
    case, _length, mark, comma = _name_parts(style)
    length = NAME_LENGTH_EITHER if to_either else "abbreviated"
    return f"{case}-{length}-{mark}-{comma}"

# The two width words a member with ONE numeric field can show: the
# textual members write the month as a name, so there is no second field
# for `first-padded` or `second-padded` to be about.
FIELD_WIDTH_STYLES_ONE_FIELD = (WIDTH_PADDED, WIDTH_UNPADDED)

# What a cell the census cannot reach is written in where the census
# names nothing at all: the commonest export spelling, `17 Mar 2024`.
DEFAULT_NAME_STYLE = "title-abbreviated-space-no-comma"
DEFAULT_FIELD_WIDTH = WIDTH_PADDED

# The case of the letter Q in a quarter, and of a zulu offset marker.
# Each is its own census rather than a second key of the map beside it:
# `z` as a second `utc_offsets` key would count as a second OFFSET and
# trip D5 and the shared-clock reading, when it is one offset written
# two ways.
QUARTER_MARKER_CASES = ("upper", "lower")
ZULU_CASES = ("upper", "lower")


def _upper_text(text: str) -> str:
    """Upper case, behind a gate, so the audit can follow the value."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    return text.upper()


def _lower_text(text: str) -> str:
    """Lower case, behind a gate, for the reason above."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    return text.lower()


def _titled(text: str) -> str:
    """One capital and the rest in lower case, built rather than called.

    There is no `title` among the string methods this package's offline
    audit admits, and there should not be: `title` capitalises after
    every non-letter, which is not what a month name wants.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    return f"{_upper_text(text[0:1])}{_lower_text(text[1:])}"


def _name_case(name: str) -> "str | None":
    """Which of the three cases one written month name wears, or None.

    None for a spelling outside the three -- `mAr` -- which is counted
    under no key rather than forced into one.
    """
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    if name == _upper_text(name):
        return "upper"
    if name == _lower_text(name):
        return "lower"
    if name == _titled(name):
        return "title"
    return None


def _one_field_style(written: str) -> "str | None":
    """Whether one written numeric field shows a width, and which.

    `05` is padded, `5` is unpadded, and `17` shows nothing: it is two
    figures under either convention.
    """
    if not isinstance(written, str):
        raise TypeError(_NOT_TEXT)
    if len(written) == 1:
        return WIDTH_UNPADDED
    if len(written) == 2 and written[0] == "0":
        return WIDTH_PADDED
    return None


def day_shows_width(word: str, format_name: str, month: int, day: int) -> bool:
    """Whether a date on this day is counted under THIS width word (P4-D256).

    `date_field_style` read from the other side: it gives the word one
    written cell shows, and this says which days can show a given word.
    The two are one rule, and this is the one a producer needs -- the
    census names a convention, and a twin that puts its dates on days
    which show ANOTHER convention publishes that other one however
    carefully it writes each cell.

    A one-field word needs its OWN field below ten and the other at ten
    or more, which is the whole of what that word says: a cell whose two
    fields both show is counted under a joint word, and a census naming
    the joint word beside it is a second key the single-key census does
    not have. A JOINT word is met by either -- a cell showing one field
    is folded into the joint word its column's own cells wrote
    (`folded_width_tally`), so it is counted under that word in the end.
    A textual member writes its month as a name, so its day is the one
    field that can show anything and only the joint words are reachable.

    Guarantees: accepts a member of `FIELD_WIDTH_STYLES`, the member the
    column is read under and a calendar month and day; returns a bool,
    and False for a member that fixes both widths. Determinism: a fixed
    function of the four. Raises nothing. No I/O of any kind.
    """
    if format_name[0:7] == LAYOUT_PREFIX:
        # A LAYOUT'S FLEXIBLE FIELDS, in layout order (landing R2a, rule
        # LY5): one of them is read as a textual member's day is, two as a
        # slashed member's month and day are.
        values = layout_flexible_values(format_name, month, day)
        if len(values) == 1:
            return values[0] < 10 and word in FIELD_WIDTH_STYLES_BOTH
        if len(values) != 2:
            return False
        first = values[0]
        second = values[1]
    elif format_name in TEXTUAL_MEMBERS:
        return day < 10 and word in FIELD_WIDTH_STYLES_BOTH
    elif format_name not in VARIABLE_WIDTH_MEMBERS:
        return False
    else:
        first = month
        second = day
        if format_name in DAY_FIRST_MEMBERS:
            first = day
            second = month
    if word in FIELD_WIDTH_STYLES_FIRST:
        return first < 10 and second >= 10
    if word in FIELD_WIDTH_STYLES_SECOND:
        return second < 10 and first >= 10
    if word in FIELD_WIDTH_STYLES_BOTH:
        return first < 10 or second < 10
    return False


def pair_widths(width: str) -> "tuple[bool, bool]":
    """One width word as a padding decision per field (plan P4-D132).

    A joint word decides both fields. A one-field word decides its own
    field and leaves the other at the padded default, which is never
    seen on the cells that word is counted over: the other field is ten
    or more there.

    Guarantees: accepts a member of `FIELD_WIDTH_STYLES` (anything else
    reads as padded on both); returns (first padded, second padded).
    Determinism: a function of the word. Raises nothing. No I/O.
    """
    if width == WIDTH_UNPADDED:
        return False, False
    if width == WIDTH_FIRST_PADDED:
        return True, False
    if width == WIDTH_SECOND_PADDED:
        return False, True
    if width == WIDTH_FIRST_FIELD_UNPADDED:
        return False, True
    if width == WIDTH_SECOND_FIELD_UNPADDED:
        return True, False
    return True, True


def joint_width(first_padded: bool, second_padded: bool) -> str:
    """The joint word for a padding decision per field: `pair_widths` reversed."""
    if first_padded and second_padded:
        return WIDTH_PADDED
    if first_padded:
        return WIDTH_FIRST_PADDED
    if second_padded:
        return WIDTH_SECOND_PADDED
    return WIDTH_UNPADDED


def field_width_word(which: int, padded: bool) -> str:
    """The one-field word for field 1 or 2, padded or not (plan P4-D132)."""
    if which == 2:
        return WIDTH_SECOND_FIELD_PADDED if padded else WIDTH_SECOND_FIELD_UNPADDED
    return WIDTH_FIRST_FIELD_PADDED if padded else WIDTH_FIRST_FIELD_UNPADDED


def width_of_field_word(word: str) -> str:
    """The joint word a rank counted under a one-field word is written with.

    `padded` for a padded field and `unpadded` for an unpadded one: the
    other field is ten or more on every such rank, so it is written in
    two figures either way and only this field's decision shows.
    """
    if word == WIDTH_FIRST_FIELD_UNPADDED or word == WIDTH_SECOND_FIELD_UNPADDED:
        return WIDTH_UNPADDED
    if word == WIDTH_FIRST_FIELD_PADDED or word == WIDTH_SECOND_FIELD_PADDED:
        return WIDTH_PADDED
    return word


def _raw_pair(body: str, mark: str) -> "tuple[str, str] | None":
    """The two fields before the year, exactly as they were written.

    `_delimited_fields` pads what it returns, because what it answers is
    the DATE; this answers the writing, so nothing is padded here.
    """
    if not isinstance(body, str):
        raise TypeError(_NOT_TEXT)
    if not isinstance(mark, str):
        raise TypeError(_NOT_TEXT)
    marks: "list[int]" = []
    place = 0
    for character in body:
        if character == mark:
            marks += [place]
        place = place + 1
    if len(marks) != 2:
        return None
    return body[0 : marks[0]], body[marks[0] + 1 : marks[1]]


def _date_half(body: str, format_name: str) -> str:
    """The date part of a slashed stamp, or the whole of a date cell."""
    if not isinstance(body, str):
        raise TypeError(_NOT_TEXT)
    if format_name not in SLASHED_STAMPS:
        return body
    mark = body.find(" ")
    return body[0 : max(mark, 0)]


def _textual_written(
    body: str, month_first: bool
) -> "tuple[str, str, str, bool] | None":
    """A textual date's day field, month name, mark and comma, as written.

    `_textual_fields` answers what the cell MEANS and strips the comma
    on the way; this answers how it was written, so the comma comes back
    as a fact of its own. The grammar is the same one, character for
    character, because two readings of one shape is how the families
    come apart.
    """
    if not isinstance(body, str):
        raise TypeError(_NOT_TEXT)
    for mark in (" ", "-"):
        marks: "list[int]" = []
        place = 0
        for character in body:
            if character == mark:
                marks += [place]
            place = place + 1
        if len(marks) != 2:
            continue
        first = body[0 : marks[0]]
        middle = body[marks[0] + 1 : marks[1]]
        last = body[marks[1] + 1 :]
        comma = False
        if middle[len(middle) - 1 : len(middle)] == ",":
            if not month_first:
                continue
            middle = middle[0 : len(middle) - 1]
            comma = True
        if not first or not middle or not last:
            continue
        if _carries_space(first):
            continue
        if _carries_space(middle):
            continue
        if _carries_space(last):
            continue
        name_mark = "space" if mark == " " else "hyphen"
        if month_first:
            return middle, first, name_mark, comma
        return first, middle, name_mark, comma
    return None


def _name_parts(style: str) -> "tuple[str, str, str, str]":
    """One joint month-name style word, taken back apart."""
    if not isinstance(style, str):
        raise TypeError(_NOT_TEXT)
    parts = style.split("-")
    if len(parts) < 4:
        return "title", "abbreviated", "space", "no-comma"
    comma = "comma"
    if parts[3] == "no":
        comma = "no-comma"
    return parts[0], parts[1], parts[2], comma


def name_style_agrees(published: str, written: str) -> bool:
    """Whether a written month-name style meets a published one (P4-D257).

    THE PERMITTED READING OF `either`, STATED ONCE so the generator and
    the checker cannot hold two (the extra review of c5d09d5, item 8).
    `May` is its own abbreviation, so a column every cell of which falls
    in May says nothing about length and publishes `either`: 240 cells
    written `01-MAY-2020` publish `upper-either-hyphen-no-comma`. A twin
    of it writes other months, each of which must resolve that length
    one way -- the generator writes the abbreviated name -- and the
    checker counted every one of those 240 spellings as a style nobody
    published, so the file failed `names.unnamed` while its generation
    report named no deviation at all.

    A published `either` is met by the same case, mark and comma at
    EITHER length, and by nothing else: the three parts the source did
    settle are still exact. A published length is met by itself alone.

    Guarantees: accepts a published style and a written one; returns a
    bool, and True only for styles agreeing in case, mark and comma.
    Determinism: a fixed function of the two. Raises TypeError if either
    is not a string instance. No I/O of any kind.
    """
    if published == written:
        return True
    first = _name_parts(published)
    second = _name_parts(written)
    if first[1] != NAME_LENGTH_EITHER:
        return False
    return (
        first[0] == second[0]
        and first[2] == second[2]
        and first[3] == second[3]
    )


def date_field_style(text: str, format_name: str) -> "str | None":
    """The width convention one written cell shows, or None.

    One of the four joint words where both numeric fields are below ten,
    and the word of the field that showed where only one is (plan
    P4-D132). None where the member fixes both widths, where the cell
    does not read under the member, or where no field of it could show a
    width at all -- which is what makes this census's total the cells
    that could show something rather than every parsed cell.

    Guarantees: accepts one cell and the member it parsed under; returns
    a member of `FIELD_WIDTH_STYLES` or nothing. Determinism: a function
    of the two. Raises TypeError if either is not a string instance. No
    I/O of any kind.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    if not isinstance(format_name, str):
        raise TypeError(_NOT_TEXT)
    if format_name[0:7] == LAYOUT_PREFIX:
        return _layout_width_style(text, format_name)
    numeric = format_name in VARIABLE_WIDTH_MEMBERS
    if not numeric and format_name not in TEXTUAL_MEMBERS:
        return None
    if parse_datetime(text, format_name) is None:
        return None
    body = text.strip()
    if not numeric:
        found = _textual_written(
            body, format_name == "textual-month-first-date"
        )
        if found is None:
            return None
        return _one_field_style(found[0])
    pair = _raw_pair(_date_half(body, format_name), "/")
    if pair is None:
        return None
    first = _one_field_style(pair[0])
    second = _one_field_style(pair[1])
    if first is None and second is None:
        return None
    if first is None:
        # Only the second field showed, and the word says so (P4-D132).
        if second == WIDTH_PADDED:
            return WIDTH_SECOND_FIELD_PADDED
        return WIDTH_SECOND_FIELD_UNPADDED
    if second is None:
        if first == WIDTH_PADDED:
            return WIDTH_FIRST_FIELD_PADDED
        return WIDTH_FIRST_FIELD_UNPADDED
    if first == second:
        return first
    if first == WIDTH_PADDED:
        return WIDTH_FIRST_PADDED
    return WIDTH_SECOND_PADDED


def month_name_style(text: str, format_name: str) -> "str | None":
    """The joint month-name style one written cell shows, or None.

    A cell whose month is MAY, whose two written forms are one word,
    shows no length: nothing in `May` says whether the column abbreviates.
    It still shows its case, its mark and its comma, so it is counted
    under the `either` word that carries those (plan P4-D133) rather than
    under no key -- which is what left a column of `17-MAY-2024` with an
    empty census and a twin written `17 May 2024`. None for a spelling
    outside the three cases.

    Guarantees: accepts one cell and the member it parsed under; returns
    a member of `MONTH_NAME_STYLES` or nothing. Determinism: a function
    of the two. Raises TypeError if either is not a string instance. No
    I/O of any kind.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    if not isinstance(format_name, str):
        raise TypeError(_NOT_TEXT)
    if format_name not in TEXTUAL_MEMBERS:
        return None
    if parse_datetime(text, format_name) is None:
        return None
    body = text.strip()
    found = _textual_written(body, format_name == "textual-month-first-date")
    if found is None:
        return None
    name = found[1]
    case = _name_case(name)
    if case is None:
        return None
    length = "abbreviated" if len(name) == 3 else "full"
    if folded(name) == "may":
        # ITS LENGTH SHOWS NOTHING, AND THE REST DOES (plan P4-D133).
        length = NAME_LENGTH_EITHER
    comma = "comma" if found[3] else "no-comma"
    return f"{case}-{length}-{found[2]}-{comma}"


def quarter_marker_case(text: str, format_name: str) -> "str | None":
    """Whether a quarter cell wrote its marker upper or lower case."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    if not isinstance(format_name, str):
        raise TypeError(_NOT_TEXT)
    if format_name != "year-quarter":
        return None
    if parse_datetime(text, format_name) is None:
        return None
    body = text.strip()
    if body[5] == "Q":
        return "upper"
    if body[5] == "q":
        return "lower"
    return None


def zulu_case(text: str, format_name: str) -> "str | None":
    """Whether a cell carrying a zulu offset wrote it upper or lower case."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    if not isinstance(format_name, str):
        raise TypeError(_NOT_TEXT)
    if format_name != "iso-datetime" and format_name != "iso-mixed":
        return None
    found = parse_datetime(text, format_name)
    if found is None or found[1] != "Z":
        return None
    body = text.strip()
    last = body[len(body) - 1]
    if last == "Z":
        return "upper"
    if last == "z":
        return "lower"
    return None


def month_spelling(month: int, length: str, case: str) -> str:
    """One month written as a name: the inverse of `month_of_name`.

    The one place a month NAME is built, as `clock_spelling` is the one
    place a clock is, so a producer counting names and a generator
    writing them cannot spell the same month two ways.

    Guarantees: accepts a month from 1 to 12, one of `NAME_LENGTHS` and
    one of `NAME_CASES`; returns the name. Determinism: a function of the
    three. Raises ValueError for a month outside the calendar. No I/O.
    """
    if isinstance(month, bool) or not isinstance(month, int):
        raise ValueError(_NOT_TEXT)
    if month < 1 or month > 12:
        raise ValueError(_NOT_TEXT)
    pair = _MONTH_NAMES[month - 1]
    name = pair[1] if length == "full" else pair[0]
    if case == "upper":
        return _upper_text(name)
    if case == "lower":
        return _lower_text(name)
    return _titled(name)


def _field_text(value: int, padded: bool) -> str:
    """One numeric field at the width its style asks for."""
    if padded or value >= 10:
        return f"{value:02d}"
    return f"{value}"


def written_date(
    year: int,
    month: int,
    day: int,
    format_name: str,
    width: str = DEFAULT_FIELD_WIDTH,
    name_style: str = DEFAULT_NAME_STYLE,
) -> str:
    """One day written the way this member's own source wrote it.

    THE INVERSE OF `parse_datetime` for every member that names a day,
    and the whole of what reversing owner decision 5 means for the date
    half of a cell: field order, delimiter, the width of each field, the
    two-figure year, the month name's case and length, the mark between
    a textual date's fields and the comma after its day.

    Guarantees: accepts a calendar date, one member of `DATE_FORMATS`
    that names a day, one of `FIELD_WIDTH_STYLES` and one of
    `MONTH_NAME_STYLES`; returns the cell's date half, which
    `parse_datetime` reads back under the same member as the same day.
    Determinism: a function of its arguments. Raises ValueError through
    `month_spelling` for a month outside the calendar. No I/O of any kind.
    """
    if format_name[0:7] == LAYOUT_PREFIX:
        # A LAYOUT WRITES THE DAY IN ITS OWN FIELDS (landing R2a), a clock
        # it writes at midnight and an offset field some cells omit with
        # nothing: the spelling a day of the column is written in.
        return written_layout_date(
            format_name, f"{year:04d}-{month:02d}-{day:02d}", "", width
        )
    if format_name == "compact-date":
        return f"{year:04d}{month:02d}{day:02d}"
    if format_name == "slashed-iso-date" or format_name == "slashed-iso-datetime":
        return f"{year:04d}/{month:02d}/{day:02d}"
    if format_name in TEXTUAL_MEMBERS:
        case, length, mark, comma = _name_parts(name_style)
        name = month_spelling(month, length, case)
        between = " " if mark == "space" else "-"
        day_text = _field_text(day, width != WIDTH_UNPADDED)
        if format_name == "textual-day-first-date":
            return f"{day_text}{between}{name}{between}{year:04d}"
        tail = "," if comma == "comma" else ""
        return f"{name}{between}{day_text}{tail}{between}{year:04d}"
    if format_name not in MONTH_FIRST_MEMBERS and (
        format_name not in DAY_FIRST_MEMBERS
    ):
        # Every ISO member, and anything a later landing adds without
        # saying how it is written: the form that has always been safe.
        return f"{year:04d}-{month:02d}-{day:02d}"
    dotted = format_name in DOTTED_MEMBERS
    between = "." if dotted else "/"
    first_padded, second_padded = pair_widths(width)
    if dotted:
        # C6-22: the dotted families are read padded and only padded,
        # because `1.2.2024` is how a version identifier is written.
        first_padded = True
        second_padded = True
    first_value = month
    second_value = day
    if format_name in DAY_FIRST_MEMBERS:
        first_value = day
        second_value = month
    year_text = f"{year:04d}"
    if format_name in TWO_FIGURE_MEMBERS:
        year_text = f"{year % 100:02d}"
    first_text = _field_text(first_value, first_padded)
    second_text = _field_text(second_value, second_padded)
    return f"{first_text}{between}{second_text}{between}{year_text}"


def written_quarter(year: int, quarter: int, marker: str) -> str:
    """One quarter written with the marker case its source wrote."""
    letter = "Q" if marker != "lower" else "q"
    return f"{year:04d}-{letter}{quarter}"


def written_offset(offset: str, case: str) -> str:
    """One offset written as its source wrote it: `Z` or `z`."""
    if not isinstance(offset, str):
        raise TypeError(_NOT_TEXT)
    if offset == "Z" and case == "lower":
        return "z"
    return offset


EXACTLY_ZERO: "tuple[int, tuple[str, ...], int]" = (0, (), 0)

_ASCII_ZERO = ord("0")


def _exact_digits(text: str) -> "tuple[int, tuple[str, ...], int]":
    """The canonical triple of a spelling ALREADY READ AS A NUMBER.

    Asked only about text the reader of record has classified as a
    number this format can hold -- or, through `exact_of_a_number`, as a
    well-formed number too large or too small to hold, whose characters
    the same arithmetic reads -- which is what lets the scan below be
    arithmetic over the characters rather than a second opinion about
    what the cell is: nothing here decides whether a spelling is a
    number, so nothing here can disagree with the answer already given.

    Guarantees: accepts text the reader has accepted; returns the
    canonical triple denoting exactly that number; raises TypeError if
    handed anything that is not a string instance. No I/O of any kind.
    """
    body = trimmed(text)
    negative = False
    if body[:1] == "(" and body[len(body) - 1 : len(body)] == ")":
        # Accounting parentheses mean negative, and the reader has
        # already refused a sign inside them, so nothing can say
        # "negative" twice here.
        negative = True
        body = trimmed(body[1 : len(body) - 1])
    body = _minus_written_first(body)
    if body[:1] == "-":
        negative = True
        body = body[1:]
    elif body[:1] == "+":
        body = body[1:]
    # One pass over the characters. The digits are collected in order
    # with the leading zeros left out, the decimal places are counted,
    # and the exponent is added up after the `e`. A thousands separator
    # is none of those things and contributes nothing to the value, so
    # it falls through every branch, which is exactly right.
    digits: list[str] = []
    places = 0
    after_point = False
    in_exponent = False
    exponent_negative = False
    magnitude = 0
    for character in body:
        if in_exponent:
            if character == "-":
                exponent_negative = True
            elif "0" <= character <= "9" and len(digits):
                # The exponent is added up only while a digit that is
                # not a leading zero has been seen. That keeps `0e`
                # followed by a thousand nines cheap -- such a spelling
                # is zero whatever its exponent says -- and it is why
                # the magnitude below stays small: a spelling this
                # format can hold, whose digits are not all zeros, has
                # an exponent within a few hundred of the number of
                # digits written.
                magnitude = magnitude * 10 + (ord(character) - _ASCII_ZERO)
        elif "0" <= character <= "9":
            if after_point:
                places = places + 1
            if character != "0" or len(digits):
                digits += [character]
        elif character == ".":
            after_point = True
        elif character == "e" or character == "E":
            in_exponent = True
    if not len(digits):
        return EXACTLY_ZERO
    if exponent_negative:
        power = -places - magnitude
    else:
        power = -places + magnitude
    kept = len(digits)
    while kept > 0 and digits[kept - 1] == "0":
        kept = kept - 1
        power = power + 1
    return (-1 if negative else 1, tuple(digits[:kept]), power)


def exact_of_accepted_number(
    text: str,
) -> "tuple[int, tuple[str, ...], int]":
    """The same triple, for text the reader has ALREADY accepted.

    The entry point below classifies first, which is right for a caller
    holding an arbitrary spelling. A caller that has just asked
    `classify_number` itself and got NUMBER would be paying for that
    answer twice, and one such caller reads every cell of every
    column -- so the two doors are both here rather than one of them
    being a private name somebody reaches around.

    Guarantees: accepts text the reader has accepted; returns the
    canonical triple denoting exactly that number; raises TypeError if
    handed anything that is not a string instance. No I/O of any kind.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    return _exact_digits(text)


def exact_of_spelling(text: str) -> "tuple[int, tuple[str, ...], int] | None":
    """The exact number a spelling denotes, or None when it denotes none.

    THE RULE OF RECORD FOR "ARE THESE TWO SPELLINGS ONE NUMBER", and it
    lives here because every module imports this one. It decides FIRST,
    through `classify_number`, whether the text is a number this format
    can hold: nothing is exact about a spelling the rest of the tool
    refuses, and asking that question a second way is how two parts of
    one program come to disagree about what a value is.

    Two texts give equal triples exactly when they denote the same
    number, and unequal triples exactly when they denote different
    numbers, HOWEVER CLOSE the binary64 values they round to. That is
    the whole point: `-999` and `-999.00000000000001` are two numbers a
    person can tell apart, and a comparison made after rounding calls
    them one.

    Guarantees: accepts any text; returns the canonical triple or None;
    raises TypeError if handed anything that is not a string instance.
    No I/O of any kind.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    if classify_number(text) != NUMBER:
        return None
    return _exact_digits(text)


def exact_of_a_number(text: str) -> "tuple[int, tuple[str, ...], int] | None":
    """The exact number a spelling writes, whether this format holds it or not, or None when it writes none.

    `exact_of_spelling`'s triple for every text the reader of record reads
    as a well-formed number (`classify_number`: a number this format holds,
    or one too large or too small to hold), so `30e404`, `3.0E+405` and
    `3e405` give one triple although no binary64 value holds any of them;
    None for contradictory notation and for every other text. The scan is
    `_exact_digits`' arithmetic over the characters, which reads the
    figures, the point and the exponent of a well-formed number of any
    size. Asked where a made-up spelling is read against a column's real
    cells by value (batch 4t's last code round, item 1; the orchestrator's
    LANE I4t RULINGS 2 (1)). Guarantees: accepts any text; returns the
    canonical triple or None; raises TypeError if handed anything that is
    not a string instance. No I/O of any kind.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    kind = classify_number(text)
    if kind != NUMBER and kind != NUMBER_OUT_OF_RANGE:
        return None
    return _exact_digits(text)


def token_count(text: str) -> int:
    """Count whitespace-separated words in ``text``.

    Guarantees: accepts text; returns a count of zero or more; raises
    TypeError if handed anything that is not a string instance. No I/O.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    return len(text.split())


# What a cell's sign is, when the text alone settles it. A value too
# large or too small for this format to hold still has a visible sign,
# and that sign is enough to rule out a column of counts (review items
# P1-R4-F2 and P1-R5-F2). "unknown" is a real answer, never guessed at.
SIGN_NEGATIVE = "negative"
SIGN_ZERO = "zero"
SIGN_POSITIVE = "positive"
SIGN_UNKNOWN = "unknown"

# Whether a cell is a whole number, when the text alone settles it. A
# number too LARGE to hold is whole -- its decimal point sits beyond
# every digit it has. A number too SMALL to hold lies strictly between
# zero and one, so it is a fraction. Neither fact needs the value.
WHOLE_YES = "whole"
WHOLE_NO = "fraction"
WHOLE_UNKNOWN = "unknown"

# The named classes a missing cell is counted under. They are
# synthtwin's own words: not one of them carries anything from the
# user's table, which is what lets them appear on a column whose values
# are never published (review items P1-R1-F10 and P1-R1-F17).
MISSING_BLANK = "(blank)"
MISSING_TEXT_CODE = "(text-code)"
MISSING_NUMERIC_SENTINEL = "(numeric-sentinel)"
MISSING_DATE_SENTINEL = "(date-sentinel)"
MISSING_DECLARED = "(declared-missing)"
MISSING_WITHHELD = "(withheld)"

# In code-point order, which is the order the contract enumerates them
# in and the order every total walk over them takes.
MISSING_CLASSES = (
    MISSING_BLANK,
    MISSING_DATE_SENTINEL,
    MISSING_DECLARED,
    MISSING_NUMERIC_SENTINEL,
    MISSING_TEXT_CODE,
    MISSING_WITHHELD,
)

# THE SMALLEST GROUP A COUNT OF VALUES AT MIDNIGHT MAY NAME, on either
# side of itself, whatever the run's own smallest group size is
# (landing 2b.6; the owner's twin definition, clause 3).
#
# One is not a group. A count of one names the one person who holds the
# value, and a count leaving exactly one off midnight names the one
# person who does not -- and at the then default smallest group size of one
# both used to be published. Measured on 400 moments a day apart at
# noon, described once as they stood and once with a single row moved to
# midnight: the two descriptions differed in `n_at_midnight: 0 -> 1` and
# in nothing else anywhere, so a reader holding the other 399 values
# read that row's time of day off the difference.
#
# It lives here because the producer, the loader and the document guard
# each hold the rule to the same number, and a floor written out three
# times is a floor that disagrees with itself. The counts stage 3 raises
# for the older facts raise past this one; this is the floor below which
# no run may go.
MIDNIGHT_DISCLOSURE_FLOOR = 2


def _tally_add(tally: "dict[str, int]", name: str, count: int) -> None:
    """Add a count under a name, opening the name where it is new."""
    if name in tally:
        tally[name] = tally[name] + count
    else:
        tally[name] = count


def width_is_value_bound(name: str) -> bool:
    """Whether a width word is one only a cell's VALUE lets it show (P4-D139).

    The four one-field words: a date is counted under one only where its
    other field is ten or more, so how many a column holds is a fact
    about its dates rather than about how it wrote them.
    """
    return name in FIELD_WIDTH_STYLES_FIRST or name in FIELD_WIDTH_STYLES_SECOND


def name_is_value_bound(name: str) -> bool:
    """Whether a month-name style is one only a name of May shows (P4-D139)."""
    return _name_parts(name)[1] == NAME_LENGTH_EITHER


def folded_width_tally(tally: "dict[str, int]") -> "dict[str, int]":
    """A tally of widths with each one-field count joined to a joint word.

    A CELL THAT SHOWS ONE FIELD IS CONSISTENT WITH TWO JOINT WORDS, and
    it goes to whichever of them the column's own cells showing both
    fields wrote more often -- vocabulary order on a tie -- so that a
    column writing `m/dd/yyyy` counts `5/17/2024` and `12/05/2024` under
    the `second-padded` its `5/04/2024` cells wrote. A one-field count
    with no joint word agreeing with it stays under its own word.

    WHY (plan P4-D139; skeptic of the review of 158c811, items 2 and
    3). Counted apart, the one-field classes put a floor on how many of a
    twin's dates happen to fall past the ninth of a month or in October
    to December: 150 dates written `m/d/yyyy` at a smallest group of
    eleven published `second-field-unpadded` at 14, and the twin whose
    dates held fewer than eleven such cells failed its own check.

    Guarantees: accepts a raw tally of width words; returns a tally over
    the same total with keys in sorted order. Determinism: a function of
    the tally. Raises nothing. No I/O of any kind.
    """
    folded: "dict[str, int]" = {}
    for name in sorted(tally):
        if not width_is_value_bound(name):
            _tally_add(folded, name, tally[name])
    for name in sorted(tally):
        if not width_is_value_bound(name):
            continue
        which = 1 if name in FIELD_WIDTH_STYLES_FIRST else 2
        padded = name == WIDTH_FIRST_FIELD_PADDED or name == WIDTH_SECOND_FIELD_PADDED
        best = ""
        for joint in FIELD_WIDTH_STYLES_BOTH:
            if joint not in tally:
                continue
            if pair_widths(joint)[which - 1] != padded:
                continue
            if not best or tally[joint] > tally[best]:
                best = joint
        _tally_add(folded, best if best else name, tally[name])
    return {name: folded[name] for name in sorted(folded)}


def folded_name_tally(tally: "dict[str, int]") -> "dict[str, int]":
    """A tally of month-name styles with each name of May joined to a length.

    A NAME OF MAY IS WRITTEN THE SAME AT EITHER LENGTH, so a cell of May
    goes to the style of the same case, mark and comma that the column's
    other cells wrote more often -- the abbreviated one on a tie -- and
    stays under its `either` word only where no other cell wrote that
    case, mark and comma at all (plan P4-D139).

    WHY (skeptic of the review of 158c811, finding 2). Counted apart, one
    `15-MAY-2023` among 269 `DD-MON-YYYY` dates was a count of one, the
    disclosure rule withheld the whole census for it, and the twin was
    written `20 Jan 2022`: `%d-%b-%Y` read 269 of 269 twin cells on
    158c811 and none after it.

    Guarantees: accepts a raw tally of style words; returns a tally over
    the same total with keys in sorted order. Determinism: a function of
    the tally. Raises nothing. No I/O of any kind.
    """
    folded: "dict[str, int]" = {}
    for name in sorted(tally):
        if not name_is_value_bound(name):
            _tally_add(folded, name, tally[name])
    for name in sorted(tally):
        if not name_is_value_bound(name):
            continue
        case, _length, mark, comma = _name_parts(name)
        best = ""
        for length in NAME_LENGTHS:
            sibling = f"{case}-{length}-{mark}-{comma}"
            if sibling not in tally:
                continue
            if not best or tally[sibling] > tally[best]:
                best = sibling
        _tally_add(folded, best if best else name, tally[name])
    return {name: folded[name] for name in sorted(folded)}


def disclosed_census(
    counts: "dict[str, int]", population: int, floor: int
) -> "dict[str, int]":
    """A tally of written forms, cut to what the disclosure rule allows.

    THE CENSUSES OF HOW A COLUMN'S DATES WERE WRITTEN (plan P4-D131) ask
    the ONE disclosure rule, `census_nameable`, with its line
    `census_floor`, and add one thing of their own: NOTHING IS POOLED. A
    census names a handful of forms, and a pool beside them is the count
    of whichever forms are left: where one form is left the pool IS that
    form's count. Measured on 400 moments at noon with one lower-case
    `z`: at a floor of eleven the census read `{"upper": 399,
    "(withheld)": 1}`, which names the one row as plainly as `{"lower":
    1, "upper": 399}` did. `population` is the total the document already
    publishes for the cells the census counts over, so what the named
    counts leave of it is a count a reader can subtract.

    (Written once at the merge of the date and number repairs: the date
    repair had stated the same rule a second time, as `census_discloses`
    and `disclosure_line`, and two statements of one rule are two things
    that can part.)

    Every form counted at the line or above is named, a form below it is
    left out with no pool, and the whole census is withheld -- published
    `{}` -- where what is left would not disclose. `{}` is also what a
    column whose dates cannot show the convention publishes, so no reader
    can tell a withheld census from an empty one by its form.

    Guarantees: accepts the full tally, the published total it counts
    over and the run's smallest group size; returns a census with no
    `(withheld)` key for which `census_nameable` over that total holds,
    keys in sorted order. Determinism: a function of the three. Raises
    nothing. No I/O of any kind.
    """
    line = census_floor(floor)
    named: "dict[str, int]" = {}
    printed: "list[int]" = []
    for name in sorted(counts):
        if name != MISSING_WITHHELD and counts[name] >= line:
            named[name] = counts[name]
            printed += [counts[name]]
    if not census_nameable(printed, [population], floor):
        return {}
    return named


def census_pools(
    population: int,
    floor: int,
    names: int,
    room: int = -1,
    capacities: "list[int] | None" = None,
    groups: "tuple[tuple[int, int, tuple[int, ...]], ...]" = (),
    unfinished: bool = False,
    shown: bool = False,
) -> bool:
    """Whether a census none of whose names reaches the line may be one pool.

    THE ONE STATEMENT, read by the producer through `absorbed_census`, by
    the loader (contract D3, D12, P5, P5b, P6, P6b, P6c) and by the checker, of
    where a spelling census holds its whole count back (plan P4-D222;
    stage 2 closed by the owner rulings of 2026-09-17), asked since the
    second review of follow-up B (plan P4-D356) as `mixture_pool_holds`
    asks the two mixture censuses: of what the block lets a reader bound.

    A POOL SAYS EVERY NAME WAS WRITTEN BY FEWER CELLS THAN THE LINE. On a
    CLOSED vocabulary -- three marks between day and clock, one on a
    slashed stamp, six forms of a number -- a pool over more cells than
    ``names - 1`` names can hold below the line tells a reader that EVERY
    name was written: 7, +8, 09, 1.5e3 and 2.5E3 among 995 prices at a
    floor of one published a pool of five beside the decimals, each form
    exactly one cell. And the pooled cells' own count of different
    spellings bounds how many names they wrote, open vocabulary or
    closed: ten `007`, ten `+7` and ten `7e0` at a floor of eleven
    published `{"(withheld)": 30}` beside three spellings, three forms at
    most under eleven each, so each form exactly ten.

    So ``room`` is the most names a reader can see among the pooled
    cells (their different spellings for the producer, the column's for
    the loader; below nought where the caller bounds nothing), the
    vocabulary is ``names`` -- or one more than the room on an open one,
    ``names`` nought -- each holding at most ``capacities`` of the cells
    where one is given, and ``groups`` are the values whose rows the
    block publishes, each a (rows, spellings, capacity per name). A
    population below the line is always a pool; an open census with no
    room bounds nothing and pools.

    Guarantees: accepts the population, the settings floor, the size of
    the closed vocabulary (nought for an open one), the room, the
    capacities, the groups, the answer where the walk stops short and
    whether a name a value stands on alone is shown by the block
    (`mixture_pool_holds`); returns a bool. Determinism: a fixed function
    of the eight. Raises nothing. No I/O of any kind.
    """
    if population < census_floor(floor):
        return True
    size = names
    if size < 1:
        if room < 0:
            return True
        size = room + 1
    held = [population] * size if capacities is None else capacities
    seen = size if room < 0 else room
    return mixture_pool_holds(population, floor, held, seen, groups, unfinished, shown)


def lone_pool_stands(population: int, floor: int, conventions: int, room: int) -> bool:
    """Whether a pool over names of one capacity, with no value placed, may stand: answered at any floor.

    The question the loader asks of a closed census's lone pool
    (`contract._census_may_speak`: D12, P6, NS2 and TM1) and the twin asks
    of its own pooled marks (`generation._pool_mark_count`,
    `generation._pool_alone_places`): `mixture_pool_holds` over
    ``conventions`` names, each able to hold the whole pool, at most
    ``room`` of them written, and no value placed.

    TWO SUMS ARE ASKED BEFORE THE WALK (the Codex review of 3b-R0, its
    verifier's open item), and every reading meets both:

    1. a reading leaving a name absent writes no more of the others than
       the room, each at most one less than the line, so a pool past
       that says every name was written (clause 1);
    2. a reading in which no name stands at one less than the line holds
       at most two less than the line on each name it writes, so a pool
       past that many on as many names as the room lets be written has
       a name at one less than the line in every reading (clause 2).

    Past either the walk answers False, so the sums never refuse a pool
    a finished walk lets stand. Within both, on a line past three, every
    count under the line has a reading without it and every name a
    reading without it, so the walk answers True: the sums are its whole
    answer there, 240,445 pools at 40 floors from four to 150, every
    vocabulary of one to seven names and every room to nine, against the
    walk that always finished (110cb46). Where the walk stops short this
    answers True, as the loader's other call sites answer, so it refuses
    only what the sums or a finished walk show pinned.

    Why it is needed: since a leaf of the walk stops at its two ceilings
    (the review's item 1), a walk over a line of hundreds of thousands
    stops short at the shipped budget. Asked with False there, the
    loader refused pools the walk lets stand -- 400,000 under a line of
    300,001, which six marks hold -- and the twin, asking how many
    groupable cells its marks may hold, lowered its count one cell a walk
    stopped short: from 350,000 cells under that line, about three CPU
    seconds a walk for 50,000 walks, where 110cb46 took one walk of
    4.8 s. Asked with True and no sums, the loader took a pool past what
    all but one name can hold below the line: 2,100,000 under that line.

    Guarantees: accepts the population, the settings floor, the number
    of names (one or more) and the room; returns a bool, True for a
    population below the line. Determinism: a fixed function of the four.
    Raises nothing. No I/O of any kind.
    """
    line = census_floor(floor)
    if population < line:
        return True
    seen = min(room, conventions)
    if population > min(seen, conventions - 1) * (line - 1):
        return False
    if population > seen * (line - 2):
        return False
    return mixture_pool_holds(population, floor, [population] * conventions, room, (), True)


# HOW FAR `mixture_pool_holds` WALKS before it answers without finishing
# (the final fix of follow-up B): every step placing a value's rows and
# every reading of the free cells it asks counts one, about a second for
# the million; the work each step does is counted besides, against
# `POOL_WORK_STEPS` (plan P4-D380). Where the walk stops short on either
# the producer counts the census under one convention -- a band holds no
# count back -- and the loader refuses only what it has shown, so no
# description the producer writes is refused. Measured: fifteen values of
# four rows on two spellings over seven marks settle in 153,000 steps;
# twenty of ten rows at a floor of 31 did not in fifty million.
POOL_SEARCH_STEPS = 1000000

# WHAT A STEP'S WORK IS WORTH (plan P4-D380), counted against
# `POOL_WORK_STEPS`, so the walk's time is bounded and not only its steps:
# a reading of the free cells one, and one more for every
# `POOL_WORDS_A_STEP` 64-bit words its big-number steps may move -- each
# step charged the population's width, the most a set of totals spans --
# and a table the walk builds over the conventions one for every
# `POOL_CELLS_A_STEP` cells it holds: the conventions by the values before
# the walk starts, a value's placements, each state written out. Each
# step was counted one and nothing more before, and on a census of about
# ten thousand widths -- a column of computed numbers written to full
# precision -- one reading cost five to twelve seconds. Measured after: a
# million steps in about 0.7 s on such a census at 10,000 rows, at a load
# average of 35.
POOL_WORDS_A_STEP = 256
POOL_CELLS_A_STEP = 8

# THE WORK CHARGES ARE A SECOND CEILING, NOT THE ANSWER'S BUDGET (plan
# P4-D380, its review's first item). The walk answers by
# `POOL_SEARCH_STEPS` counted one a step, as it always did, and the charges
# above are spent against this ceiling only, so a walk that took its
# steps before takes the same steps now and answers as it did, unless its
# work passes four times the budget. Charging them against the answer's
# own budget changed one description 668f276 gave without crashing: a
# column of 1,000 whole numbers and quotients written in full (`mixed`,
# seed 8101) finished in 849,564 steps and published its widths as one
# pool, and charged it reached 1,525,694 and was counted at one width.
# Measured: among 623 walks that finished, the most work against plain
# steps was 1.84 times, so four times the budget stops none of them early
# and still bounds the time a walk can take. ONE CHARGE IS TAKEN BEFORE
# A STEP (`pool_table_too_large`), and it counts every group handed in,
# the ones the walk would then drop as bounding nothing among them --
# dropping them costs a look per convention each, the table's own size.
# So a caller handing in thousands of such groups over thousands of
# conventions is answered as stopped short where 668f276 walked on and
# finished (3,000 values of two rows over 3,000 widths: True there in 8.6
# CPU s, ``unfinished`` here at once). The producer's census of widths
# hands in only the values that bound something (`taxonomy._width_bounds`,
# the review's second round, item 1).
POOL_WORK_STEPS = 4 * POOL_SEARCH_STEPS


def pool_table_too_large(conventions: int, groups: int) -> bool:
    """Whether a table of ``conventions`` by ``groups`` values and one more is past the walk's budget before a step.

    The charge `mixture_pool_holds` takes for the table it builds over the
    conventions (plan P4-D380), asked by itself, so a caller that would
    build that table only to be told the walk stops short can ask first
    (`taxonomy._width_band`, `taxonomy._end_pool_band`): one cell per
    convention for each value and one more, `POOL_CELLS_A_STEP` cells to
    a step, against `POOL_SEARCH_STEPS`. Raises nothing. No I/O.
    """
    return conventions * (groups + 1) // POOL_CELLS_A_STEP >= POOL_SEARCH_STEPS


def mixture_pool_holds(
    population: int,
    floor: int,
    capacities: "list[int]",
    room: int,
    groups: "tuple[tuple[int, int, tuple[int, ...]], ...]" = (),
    unfinished: bool = False,
    shown: bool = False,
) -> bool:
    """Whether a census none of whose conventions reaches the line may pool.

    ASKED OF WHAT THE BLOCK LETS A READER BOUND, NOT OF THE VOCABULARY'S
    SIZE (plan P4-D356, the two reviews of follow-up B). A pool says every
    convention it holds stood under the line, and the rest of the block
    bounds more than the vocabulary does. Measured at a floor of eleven:
    ten `1,234`, ten `1 234` and eighty `12` published `{"(withheld)":
    20}` beside three different spellings, two marks at most and both at
    exactly ten; and ten `-12.00`, ten `(12.00)` and 55 negatives and
    positives of one spelling each published `{"(withheld)": 30}` beside
    `mode -12`, `mode_count 20`, 57 spellings and 56 values -- so -12 had
    two spellings at most, its twenty rows sat on two notations of ten.

    So each convention holds at most one less than the line or its own
    ``capacities`` entry, whichever is smaller (a trailing minus stands
    only on a figure with a point), at most ``room`` conventions are
    written (no reader counts them higher than the pool's own count of
    different spellings), and each of ``groups`` -- a value whose rows
    the block counts or bounds, as (its rows among the pooled cells, the
    most conventions its spellings let it wear, what each convention can
    hold of it) -- sits on no more conventions than its spellings. TWO
    VALUES MAY SHARE A CONVENTION (the final fix of follow-up B): kept
    apart, twenty values of two rows and one spelling each could not sit
    on seven marks at all, and a pool no reader can pin was refused. A
    value of one row, or one free to wear every convention a reading
    writes and open to every convention, bounds nothing a free cell does not. Over the counts that
    allows -- the readings of the pool -- it stands only where:

    1. EVERY CONVENTION COULD BE ABSENT, so none is shown written; and
    2. NO COUNT IS IN EVERY READING, so no reader can say a convention was
       written by exactly that many rows even without saying which: at a
       floor of three a pool of three over three notations reads two and
       one, or three ones, and one row wrote a notation alone in both.

    HOW MANY CONVENTIONS WERE WRITTEN IS NOT ASKED (the second review,
    finding 3): it names none and counts none. And where ``shown`` is
    set, clause 1 is not asked of a convention some value can stand on
    alone: the block's placement of that value shows it written, not the
    pool -- an unpadded whole number is exactly as wide as its figures,
    so a placed `123` shows width 3 whatever the census says.

    On a vocabulary of ``n`` equal capacities with a full room and no
    group this is the rule `census_pools` asked of the vocabulary alone
    wherever the line is more than ``n``, as it is at the default floor
    of eleven for every closed census; under it the second clause
    refuses more.

    THE WALK IS BOUNDED (`POOL_SEARCH_STEPS`, and its work by
    `POOL_WORK_STEPS`), and where it stops short
    the answer is ``unfinished``: False for the producer, which then
    counts the census under one convention, True for the loader, which
    refuses only a pool it has shown pinned. The producer's readings are
    never more than the loader's, so it never pools what the loader
    refuses. The loader's closed censuses and the twin's own pooled
    marks ask one kind with no value through `lone_pool_stands`, True
    where the walk stops short and two sums asked first.

    One statement, read by the producer (`taxonomy._mixture_band` and
    `absorbed_census`, with the pooled cells' true spellings and every
    value's true rows) and by the loader (with the most a published block
    admits).

    Guarantees: accepts the pooled count, the settings floor, one capacity
    per convention of the vocabulary (the pooled count or more where
    nothing bounds it), the most conventions a reader can see, the groups
    the answer where the walk stops short and whether a convention a
    value stands on alone is exempt from clause 1; returns a bool, True
    for a population below the line. Determinism: a fixed function of
    the seven. Raises nothing. No I/O of any kind.
    """
    line = census_floor(floor)
    if population < line:
        return True
    held: "list[int]" = []
    for capacity in capacities:
        held += [min(line - 1, max(0, capacity))]
    seen = min(room, len(held))
    if seen < 1:
        return False
    # THE TABLE OF CONVENTIONS AND VALUES IS CHARGED BEFORE IT IS BUILT
    # (plan P4-D380): one cell per convention for each value and one more,
    # `POOL_CELLS_A_STEP` cells to a step. A column of computed numbers at
    # 100,000 rows asked about 83,000 widths beside 364 values, thirty
    # million cells before the first step was taken.
    spent = len(held) * (len(groups) + 1) // POOL_CELLS_A_STEP
    if pool_table_too_large(len(held), len(groups)):
        return unfinished
    kept: "list[tuple[int, int, tuple[int, ...]]]" = []
    for rows, spellings, reach in groups:
        worn = min(spellings, seen)
        if rows > 0 and not _bounds_nothing(rows, worn, reach, held, seen):
            kept += [(rows, worn, reach)]
    ordered: "list[tuple[int, int, int]]" = []
    for index in range(len(kept)):
        ordered += [(-kept[index][0], kept[index][1], index)]
    heaviest: "list[tuple[int, int, tuple[int, ...]]]" = []
    for _rows, _worn, index in sorted(ordered):
        heaviest += [kept[index]]
    answer = _pool_readings(population, held, seen, heaviest, line, shown, spent)
    if answer is None:
        return unfinished
    return answer


def _bounds_nothing(
    rows: int, worn: int, reach: "tuple[int, ...]", held: "list[int]", seen: int
) -> bool:
    """Whether a value's rows could be any free cells: as many spellings as it can use, every convention open to all of them."""
    if worn < min(rows, seen):
        return False
    for place in range(len(held)):
        if min(held[place], reach[place]) < min(held[place], rows):
            return False
    return True


def _pool_readings(
    population: int,
    held: "list[int]",
    seen: int,
    groups: "list[tuple[int, int, tuple[int, ...]]]",
    line: int,
    shown: bool = False,
    spent: int = 0,
) -> "bool | None":
    """Whether readings meet both clauses of `mixture_pool_holds`; None where the walk stops short.

    The conventions are gathered into kinds a reading cannot tell apart
    -- the same capacity, and the same share of every value -- and a
    state is the load the values put on each convention, sorted within
    its kind. The values are placed one at a time, each over no more
    conventions than its spellings, and every state that places them all
    is topped up with the free cells (`_topped_up`) once per clause still
    open: a reading holding no count ``k`` for each ``k`` under the line,
    and one leaving a convention of each kind empty -- where ``shown``,
    not of a kind of one convention some value can stand on alone.

    The walk keeps two counts and stops short where either runs out
    (plan P4-D380). `POOL_SEARCH_STEPS` is spent one a step -- a reading
    of the free cells one, a call of `_placements`' walk one -- as the
    walk always spent it, so within the work's ceiling it finishes, and
    answers, wherever it did.
    `POOL_WORK_STEPS`, less the ``spent`` its caller already charged, is
    spent one a step and the work each step does besides: one more for
    every `POOL_WORDS_A_STEP` words a reading's big-number steps may move
    (the population's width each, `_topped_up`), and one for every
    `POOL_CELLS_A_STEP` cells of a table of the conventions -- each
    value's placements, each state it reaches (`_placements`).

    BOTH COUNTS ARE ASKED AFTER EVERY READING, before the next one and
    before a True is taken (the Codex review of 3b-R0, item 1). A state
    that places every value asks one reading for each count under the
    line, and they were asked only after all of them: at a floor raised
    with the rows -- 1,000,001 cells of `i.5` and `i.50` at
    `--smallest-group 500001` -- one leaf took a reading after 4,000,061
    of the work, and its CPU seconds grew with the square of the rows. A
    leaf that runs either count out now stops short there, so the most
    the walk takes past its ceiling is one reading.
    """
    kinds: "list[tuple[int, ...]]" = []
    sizes: "list[int]" = []
    index_of: "dict[tuple[int, ...], int]" = {}
    for place in range(len(held)):
        if held[place] < 1:
            continue
        shares: "list[int]" = [held[place]]
        for group in groups:
            shares += [min(held[place], group[2][place])]
        kind = tuple(shares)
        if kind in index_of:
            sizes[index_of[kind]] += 1
        else:
            index_of[kind] = len(kinds)
            kinds += [kind]
            sizes += [1]
    if not kinds:
        return False
    avoided: "list[int]" = list(range(1, line))
    emptied: "list[int]" = []
    for index in range(len(kinds)):
        if not shown or sizes[index] > 1 or not _stood_on_alone(kinds, index, len(groups)):
            emptied += [index]
    empty: "list[tuple[int, ...]]" = []
    for size in sizes:
        empty += [(0,) * size]
    start = tuple(empty)
    budget = [POOL_SEARCH_STEPS, POOL_WORK_STEPS - spent]
    visited: "dict[tuple[int, tuple[tuple[int, ...], ...]], bool]" = {(0, start): True}
    stack: "list[tuple[int, tuple[tuple[int, ...], ...]]]" = [(0, start)]
    depth = 1
    while depth > 0:
        depth = depth - 1
        level, state = stack[depth]
        if level == len(groups):
            still: "list[int]" = []
            for barred in avoided:
                work = [0]
                if not _topped_up(population, kinds, state, seen, barred, -1, work):
                    still += [barred]
                budget[0] = budget[0] - 1
                budget[1] = budget[1] - 1 - work[0] // POOL_WORDS_A_STEP
                if budget[0] < 1 or budget[1] < 1:
                    return None
            avoided = still
            still = []
            for index in emptied:
                work = [0]
                if state[index][len(state[index]) - 1] != 0 or not _topped_up(
                    population, kinds, state, seen, -1, index, work
                ):
                    still += [index]
                budget[0] = budget[0] - 1
                budget[1] = budget[1] - 1 - work[0] // POOL_WORDS_A_STEP
                if budget[0] < 1 or budget[1] < 1:
                    return None
            emptied = still
            if not avoided and not emptied:
                return True
        else:
            rows, spellings, _reach = groups[level]
            for grown in _placements(state, kinds, level, rows, spellings, budget):
                if (level + 1, grown) in visited:
                    continue
                visited[(level + 1, grown)] = True
                if depth < len(stack):
                    stack[depth] = (level + 1, grown)
                else:
                    stack += [(level + 1, grown)]
                depth = depth + 1
        if budget[0] < 1 or budget[1] < 1:
            return None
    return False


def _stood_on_alone(kinds: "list[tuple[int, ...]]", index: int, groups: int) -> bool:
    """Whether some value can stand on this kind's conventions and on no other kind's."""
    for group in range(groups):
        if kinds[index][1 + group] < 1:
            continue
        alone = True
        for other in range(len(kinds)):
            if other != index and kinds[other][1 + group] > 0:
                alone = False
        if alone:
            return True
    return False


def _placements(
    state: "tuple[tuple[int, ...], ...]",
    kinds: "list[tuple[int, ...]]",
    index: int,
    rows: int,
    spellings: int,
    budget: "list[int]",
) -> "list[tuple[tuple[int, ...], ...]]":
    """Every state one value's rows reach from ``state``, over no more than ``spellings`` conventions.

    Two conventions of one kind under one load are one convention to a
    reading, so the amounts given them are taken in falling order and each
    resulting state is met once. ``budget`` is the walk's steps and, where
    it holds two counts, its work after them (plan P4-D380): every step
    spends one of each, and at nought on either it stops; the table of
    the conventions this builds, and every state the walk writes out,
    spend one of the last count besides for every `POOL_CELLS_A_STEP`
    conventions they hold, never of the steps.
    """
    slots: "list[tuple[int, int, int]]" = []
    for kind in range(len(kinds)):
        loads = state[kind]
        for position in range(len(loads)):
            share = min(kinds[kind][0] - loads[position], kinds[kind][1 + index])
            slots += [(kind, position, max(0, share))]
    after = [0] * (len(slots) + 1)
    for slot in range(len(slots) - 1, -1, -1):
        after[slot] = after[slot + 1] + slots[slot][2]
    last = len(budget) - 1
    budget[last] = budget[last] - len(slots) // POOL_CELLS_A_STEP
    found: "dict[tuple[tuple[int, ...], ...], bool]" = {}
    _fill(state, slots, after, [0] * len(slots), 0, rows, spellings, found, budget)
    return sorted(found)


def _fill(
    state: "tuple[tuple[int, ...], ...]",
    slots: "list[tuple[int, int, int]]",
    after: "list[int]",
    amounts: "list[int]",
    slot: int,
    left: int,
    parts: int,
    found: "dict[tuple[tuple[int, ...], ...], bool]",
    budget: "list[int]",
) -> None:
    """`_placements`' walk from ``slot`` on, ``left`` rows still to place over at most ``parts`` conventions.

    IT CARRIES ITS OWN STACK (plan P4-D380). It called itself once per
    slot, so a census of about a thousand conventions -- the widths of a
    column of computed numbers written to full precision, the hours
    between two times as seconds over 3,600 -- nested past the
    interpreter's limit and `synthtwin profile` stopped on a bare
    `RecursionError`, writing nothing. A frame here is a slot whose
    amounts are being tried, and the slots on the path are consecutive,
    so a frame is kept at its own slot's place: entering is a call,
    leaving a frame is a return. The order of the amounts and the states
    found are the recursion's own, and so is the budget's accounting --
    one step per call, so a walk spends its steps where it spent them
    before -- but for the one charge the same landing added, on the
    budget's last count only (the work, where it holds two): a state
    written out spends one more for every `POOL_CELLS_A_STEP`
    conventions it holds.
    """
    last = len(budget) - 1
    rows_at = [0] * (len(slots) + 1)
    room_at = [0] * (len(slots) + 1)
    next_at = [0] * (len(slots) + 1)
    deepest = slot - 1
    here = slot
    rows = left
    room = parts
    while True:
        budget[0] = budget[0] - 1
        if last > 0:
            budget[last] = budget[last] - 1
        if budget[0] >= 1 and budget[last] >= 1:
            if rows == 0:
                grown: "list[tuple[int, ...]]" = []
                start = 0
                for kind in range(len(state)):
                    loads: "list[int]" = []
                    for position in range(len(state[kind])):
                        loads += [state[kind][position] + amounts[start + position]]
                    start = start + len(state[kind])
                    grown += [tuple(sorted(loads, reverse=True))]
                found[tuple(grown)] = True
                budget[last] = budget[last] - len(amounts) // POOL_CELLS_A_STEP
            elif here < len(slots) and room >= 1 and after[here] >= rows:
                kind, position, share = slots[here]
                top = min(share, rows)
                if position > 0 and state[kind][position - 1] == state[kind][position]:
                    top = min(top, amounts[here - 1])
                rows_at[here] = rows
                room_at[here] = room
                next_at[here] = top
                deepest = here
        while deepest >= slot and next_at[deepest] < 0:
            amounts[deepest] = 0
            deepest = deepest - 1
        if deepest < slot:
            return
        amount = next_at[deepest]
        amounts[deepest] = amount
        next_at[deepest] = amount - 1
        here = deepest + 1
        rows = rows_at[deepest] - amount
        room = room_at[deepest] - (1 if amount > 0 else 0)


def _topped_up(
    population: int,
    kinds: "list[tuple[int, ...]]",
    state: "tuple[tuple[int, ...], ...]",
    seen: int,
    barred: int,
    empty: int,
    work: "list[int] | None" = None,
) -> bool:
    """Whether the free cells can fill ``state`` to ``population``: no count ``barred``, one convention of kind ``empty`` left empty.

    Every convention holds its load or more, up to its capacity; at most
    ``seen`` are written. A convention the values left empty is free:
    written or not, and written it holds from one up to its capacity.

    IT IS A SUM, AND IT IS WORKED OUT AS ONE (plan P4-D380). It used to
    write the free conventions of each kind one at a time, over every
    count of written conventions up to ``seen``, so a census of about
    ten thousand widths -- a column of computed numbers written to full
    precision, the hours between two times as seconds over 3,600 --
    spent five to twelve seconds on ONE reading, about ``seen`` times
    the free conventions in big-number steps, while the walk charged it
    one step of its budget. The answer is the same question asked in an
    order that costs nothing:

    - the order the conventions are taken in changes no total, and a
      total and a count of written conventions only grow, so the loaded
      conventions are summed first, into one set of totals, and every
      one of them is written;
    - free conventions of one capacity cannot be told apart, so they
      are one pool, and the totals ``t`` or fewer of them hold are a few
      runs worked out from the capacity, the barred count and ``t``
      (`_free_totals`), never a walk over them;
    - where the room left after the loaded conventions holds every free
      one, or every free convention has one capacity, each pool is read
      from its runs; where pools of two capacities share a room too
      small for both, the smaller pools are written one convention at a
      time, as before, and the largest is read from its runs.

    ``work``, where given, gains for every big-number step the call takes
    the 64-bit words its population spans -- the most a set of totals can
    -- so its caller can charge the budget for the work done
    (`_pool_readings`). Checked against the walk it replaced on seeded
    readings of every road, and on every walk of the reach audit's
    batteries (`tests/test_stage3b_full_precision.py`).
    """
    within = (1 << (population + 1)) - 1
    words = population // 64 + 1
    sums = 1
    written = 0
    pools: "dict[int, int]" = {}
    for kind in range(len(kinds)):
        most = kinds[kind][0]
        loads = state[kind]
        loaded = 0
        while loaded < len(loads) and loads[loaded] > 0:
            loaded += 1
        idle = len(loads) - loaded
        if kind == empty:
            idle = idle - 1
        for position in range(loaded):
            written += 1
            if written > seen:
                return False
            sums = _spread(sums, loads[position], most, barred) & within
            _charged(work, words)
            if not sums:
                return False
        if idle > 0:
            pools[most] = (pools[most] if most in pools else 0) + idle
    room = seen - written
    if not pools or room < 1:
        return (sums >> population) & 1 == 1
    capacities = sorted(pools)
    free = 0
    largest = capacities[0]
    for most in capacities:
        free = free + pools[most]
        if pools[most] > pools[largest]:
            largest = most
    layers: "dict[int, int]" = {0: sums}
    if free <= room:
        for most in capacities:
            if most == largest:
                continue
            runs, stride = _free_totals(most, barred, pools[most])
            sums = _spread_over(sums, runs, stride, within)
            _charged(work, words * len(runs))
            if not sums:
                return False
        layers = {0: sums}
    else:
        for most in capacities:
            if most == largest:
                continue
            reach = layers
            batch: "dict[int, int]" = {}
            for count in layers:
                batch[count] = layers[count]
            for _ in range(min(pools[most], room)):
                step: "dict[int, int]" = {}
                for count in sorted(reach):
                    if count + 1 > room:
                        continue
                    moved = _spread(reach[count], 1, most, barred) & within
                    _charged(work, words)
                    if moved:
                        step[count + 1] = moved
                if not step:
                    break
                for count in step:
                    batch[count] = batch[count] | step[count] if count in batch else step[count]
                reach = step
            layers = batch
    for count in sorted(layers):
        runs, stride = _free_totals(largest, barred, min(pools[largest], room - count))
        _charged(work, words * len(runs))
        if _total_among(layers[count], population, runs, stride):
            return True
    return False


def _charged(work: "list[int] | None", words: int) -> None:
    """Add ``words`` to the work tally where one is kept."""
    if work is not None:
        work[0] = work[0] + words


def _free_totals(most: int, barred: int, count: int) -> "tuple[list[tuple[int, int]], int]":
    """Every total ``count`` or fewer free conventions of capacity ``most`` hold between them, as runs.

    Each holds nothing, or one to ``most`` but ``barred``. Returns runs
    of totals, lowest first, and a stride: one where every total in
    each run is held; more than one where the counts open are that one
    number, and the totals are every multiple of it up to the single
    run's end. The counts open run from ``low`` to ``high`` (the barred
    count taken off an end), so ``t`` conventions hold every total from
    ``t * low`` to ``t * high``, and consecutive ``t`` meet:

    - nothing open (a capacity of one, barred): nought alone;
    - one count open: its multiples;
    - an unbroken run from one: every total up to ``count * high``;
    - from two (one barred): nought, then every total from two;
    - one barred inside the run: one convention holds the run without
      it; two or more hold every total two others can make up, so all
      but one -- and that one only where the barred count is
      ``most - 1``: ``count * most - 1`` needs every convention at the
      top but one, a step below it, which is the barred count.

    Checked against every set of totals the conventions can hold, for
    every capacity to fifteen, every barred count and every ``count``
    to thirty-nine (tests/test_stage3b_full_precision.py).
    """
    if count < 1:
        return ([(0, 0)], 1)
    low = 2 if barred == 1 else 1
    high = most - 1 if barred == most else most
    if high < low:
        return ([(0, 0)], 1)
    if high == low:
        if low == 1:
            return ([(0, count)], 1)
        return ([(0, count * low)], low)
    if not low < barred < high:
        if low == 1:
            return ([(0, count * high)], 1)
        return ([(0, 0), (2, count * high)], 1)
    if count == 1:
        return ([(0, barred - 1), (barred + 1, most)], 1)
    if barred == most - 1:
        return ([(0, count * most - 2), (count * most, count * most)], 1)
    return ([(0, count * most)], 1)


def _spread_over(sums: int, runs: "list[tuple[int, int]]", stride: int, within: int) -> int:
    """The totals ``sums`` reaches, each moved up by every total of the runs."""
    if stride == 1:
        out = 0
        for low, high in runs:
            out = out | _spread(sums, low, high, -1)
        return out & within
    return _strided(sums, runs[0][1] // stride + 1, stride) & within


def _strided(sums: int, copies: int, stride: int) -> int:
    """The totals ``sums`` reaches, each moved up by nought, ``stride``, and so on, ``copies`` of them."""
    out = 0
    step = sums
    span = 1
    offset = 0
    while copies:
        if copies & 1:
            out = out | (step << (offset * stride))
            offset = offset + span
        step = step | (step << (span * stride))
        span = span * 2
        copies = copies >> 1
    return out


def _total_among(sums: int, population: int, runs: "list[tuple[int, int]]", stride: int) -> bool:
    """Whether a total of ``sums`` and a total of the runs make ``population`` exactly."""
    if stride == 1:
        for low, high in runs:
            top = population - low
            if top < 0:
                continue
            bottom = population - high
            if bottom < 0:
                bottom = 0
            if (sums >> bottom) & ((1 << (top - bottom + 1)) - 1):
                return True
        return False
    copies = runs[0][1] // stride
    if copies > population // stride:
        copies = population // stride
    return (sums & (_strided(1, copies + 1, stride) << (population - copies * stride))) != 0


def _spread(sums: int, low: int, high: int, barred: int) -> int:
    """The sums ``sums`` reaches, each moved up by every count from ``low`` to ``high`` but ``barred``."""
    if high < low:
        return 0
    if low <= barred <= high:
        return _spread(sums, low, barred - 1, -1) | _spread(sums, barred + 1, high, -1)
    out = 0
    step = sums
    span = 1
    offset = low
    width = high - low + 1
    while width:
        if width & 1:
            out = out | (step << offset)
            offset = offset + span
        step = step | (step << span)
        span = span * 2
        width = width >> 1
    return out


def with_thousands_mark(text: str, mark: str) -> str:
    """The cell written with ``mark`` between its thousands in place of its own.

    Every mark of the cell that `thousands_mark` reads between two figures
    of its whole part is replaced; a cell grouping no thousands comes back
    unchanged. The producer asks it of a census that counts every grouped
    cell under one mark, to read what that one mark would have written.

    Guarantees: accepts any text and one mark; returns text. Determinism:
    a fixed function of the two. Raises TypeError if handed anything that
    is not a string instance. No I/O of any kind.
    """
    if not isinstance(text, str) or not isinstance(mark, str):
        raise TypeError(_NOT_TEXT)
    own = thousands_mark(text)
    if not own:
        return text
    out = ""
    for place in range(len(text)):
        character = text[place]
        if (
            character == own
            and 0 < place < len(text) - 1
            and text[place - 1] in "0123456789"
            and text[place + 1] in "0123456789"
        ):
            out = out + mark
        else:
            out = out + character
    return out


def absorbed_census(
    counts: "dict[str, int]",
    population: int,
    floor: int,
    names: int,
    default: str = "",
    room: int = -1,
    capacities: "list[int] | None" = None,
    groups: "tuple[tuple[int, int, tuple[int, ...]], ...]" = (),
) -> "dict[str, int]":
    """A tally of marks, offsets, forms or widths, as the disclosure rule allows.

    THE OLDER SPELLING CENSUSES -- `utc_offsets`, `datetime_separators`,
    `numeric_styles`, `fraction_widths`, `pad_widths` and `field_widths`
    -- ask the ONE disclosure rule, `census_nameable` with its line
    `census_floor` (plans P4-D220, P4-D221 and P4-D222; stage 2 closed by
    the owner rulings of 2026-09-17). Until P4-D220 each named a count
    where it reached the settings floor and pooled the rest under
    `(withheld)`, so at the then default floor of one 400 moments with one `t`
    published `{"lower_t": 1, "upper_t": 399}` and at a floor of eleven
    `{"upper_t": 399, "(withheld)": 1}`: both name the row.

    A COUNT BELOW THE LINE IS COUNTED INTO THE COMMONEST NAMED COUNT
    (plan P4-D222), as ruling 4 of 2026-09-17 counts missing-value words
    below a raised floor as absent: the description is the description
    of the table with its rare spellings written the way most of its
    cells were, so the table passes its own description and its twin
    writes the column's own spelling. The pool this replaces (P4-D220,
    P4-D221) could not stand beside a named count without naming the
    rows it held, so a pool below the line took in the commonest named
    count as well -- and one `T` among 5,000 space-separated moments, one
    `Z` among offsets, or one `120` among 999 prices pooled the whole
    census, and the twin wrote `T` on 4,998 rows, no offset on half the
    column and prices at fifteen places. Nothing is pooled beside a named
    count now, so no printed count and no count left by subtraction from
    the population is below the line, and a name below the line is never
    told apart from a name no cell wrote.

    WHERE NO NAME REACHES THE LINE the census is one pool of the
    population the block already prints -- except where `census_pools`
    refuses the pool, asked with the caller's ``room``, ``capacities``
    and ``groups`` (the second review of follow-up B), and there the whole population
    is counted under the COMMONEST NAME THE CELLS WROTE, ties to the
    first in sorted order, exactly as a rare count is counted into the
    commonest named one above. ``default``, the name the caller gives
    for the vocabulary, is written only where no cell wrote any name at
    all, which a population above nought cannot reach.

    IT WAS ``default`` OUTRIGHT UNTIL PLAN P4-D242, and that published a
    name no cell of the column wore: twenty-four moments written twelve
    with a space and twelve with a lower-case `t`, at a floor of eleven,
    published `{"upper_t": 24}`, and the twin wrote twenty-four `T`. The
    fidelity that is lost where no spelling clears the line is ruling
    6's own cost and stands; naming a spelling the column never used is
    not, because the description is the description of the table with
    its rare spellings written the way most of its cells were, and
    `upper_t` was not one of them.

    Ties for the commonest count go to the first name in sorted order,
    and the name that took the rest in is always the largest printed
    count: nothing else can grow.

    Guarantees: accepts the full tally (no `(withheld)` key), the
    published total it covers, the settings floor, the size of the
    closed vocabulary (nought for an open one), its default name and
    what `census_pools` reads beside them;
    returns `{}` for no population, a single `(withheld)` pool or the
    single commonest name the cells wrote where no count reaches the
    line, and otherwise the names at the line or above, keys in sorted
    order, summing to the population. Determinism: a function of the
    eight. Raises nothing. No I/O of any kind.
    """
    if population <= 0:
        return {}
    line = census_floor(floor)
    named: "dict[str, int]" = {}
    commonest = ""
    total = 0
    for name in sorted(counts):
        if name == MISSING_WITHHELD or counts[name] < line:
            continue
        named[name] = counts[name]
        total = total + counts[name]
        if not commonest or counts[name] > named[commonest]:
            commonest = name
    if not commonest:
        if not census_pools(population, floor, names, room, capacities, groups):
            # ...AND THE NAME IT TAKES IS ONE THE CELLS WROTE (plan
            # P4-D242). The vocabulary's own default name stood here and
            # published a name NO CELL of the column wore: twenty-four
            # moments written twelve with a space and twelve with a
            # lower-case `t`, at a floor of eleven, published
            # `{"upper_t": 24}`. Ruling 6 counts a rare spelling into
            # the column's COMMONEST spelling, and where no spelling
            # reaches the line the commonest is still one of them.
            written = ""
            for name in sorted(counts):
                if name == MISSING_WITHHELD:
                    continue
                if not written or counts[name] > counts[written]:
                    written = name
            if written:
                return {written: population}
            if default:
                return {default: population}
        return {MISSING_WITHHELD: population}
    named[commonest] = named[commonest] + population - total
    return named


def absorbed_room(census: "dict[str, int]", floor: int) -> "tuple[str, int]":
    """Which name of a published census took rare counts in, and how many at most.

    `absorbed_census` read from the other side (plan P4-D222), so that the
    producer reads a value at the offset its rare one was counted into,
    the checker bounds the cells a width census counts at a width it does
    not name, and the generator knows which form a cell no named form can
    write is owed from (plan P4-D235), without a second statement of the
    rule. The name is the largest count, the first in sorted order on a
    tie. What it took in is at most its count less the line -- it was
    named before it took anything -- and less the next largest count,
    which it was no smaller than.

    IT IS ASKED OF A CLOSED VOCABULARY TOO. It was written for the open
    ones, the offsets and the widths; the six forms of a number are
    closed, and the bound holds there unchanged, because a name below
    the line is counted into the commonest whichever kind of vocabulary
    it belongs to. Where the census is the vocabulary's DEFAULT name over
    the whole population -- the band `census_pools` refuses a pool in --
    that name is the commonest and the bound is its count less the line,
    which is what it can take in there as well.

    Guarantees: accepts a published census and the settings floor; returns
    `("", 0)` for an empty census or a pool, and otherwise the name and a
    whole number of at least nought. Determinism: a fixed function of the
    two. Raises nothing. No I/O of any kind.
    """
    line = census_floor(floor)
    commonest = ""
    for name in sorted(census):
        if name == MISSING_WITHHELD:
            return "", 0
        if not commonest or census[name] > census[commonest]:
            commonest = name
    if not commonest:
        return "", 0
    room = census[commonest] - line
    for name in sorted(census):
        if name != commonest:
            room = min(room, census[commonest] - census[name])
    return commonest, max(room, 0)


# How finely a datetime column states its time of day.
PRECISION_QUARTER = "quarter"
PRECISION_MONTH = "month"
PRECISION_DATE = "date"
PRECISION_MINUTE = "minute"
PRECISION_SECOND = "second"
PRECISION_SUBSECOND = "subsecond"

# Finest first: a column is described by the finest precision any of its
# values carries, because that is the precision the twin must be able to
# write.
PRECISION_ORDER = (
    PRECISION_SUBSECOND,
    PRECISION_SECOND,
    PRECISION_MINUTE,
    PRECISION_DATE,
    # A MONTH IS COARSER THAN A DAY AND FINER THAN A QUARTER, so it
    # sits between them: three months make a quarter and a month holds
    # twenty-eight days or more (plan P4-D4.3 item 2).
    PRECISION_MONTH,
    PRECISION_QUARTER,
)


# THE UNIT A DATE OR CLOCK TAIL IS MEASURED IN (stage 3, plan P4-D328).
# A column of dates publishes how far its outer values stand beyond each
# tail boundary, and it says in which unit rather than leaving a reader
# to combine the resolution, the precision and the midnight flag: a day
# for dates and for moments that all stand at midnight, a month or a
# quarter for those two resolutions, and a minute or a second for every
# other moment. The words are this package's own and form a closed list.
TAIL_UNIT_DAY = "day"
TAIL_UNIT_MONTH = "month"
TAIL_UNIT_QUARTER = "quarter"
TAIL_UNIT_MINUTE = "minute"
TAIL_UNIT_SECOND = "second"
TAIL_UNITS = (
    TAIL_UNIT_DAY,
    TAIL_UNIT_MONTH,
    TAIL_UNIT_QUARTER,
    TAIL_UNIT_MINUTE,
    TAIL_UNIT_SECOND,
)

# The keys of one published tail object, in the order a document writes
# them (contract DT1): the boundary, how many cells lie beyond it, their
# mean and root-mean-square distance from it, and -- where the tail holds
# few values -- which values those are.
TAIL_KEYS = ("boundary", "rows", "mean_distance", "rms_distance", "values")

# THE DAYS A COLUMN'S OWN SPELLING CAN READ BACK (stage 3, plan P4-D331).
# A twin that writes a date its own member reads as another century, or a
# workbook cell its date system cannot store, writes a value the twin's own
# description does not hold: a two-figure year of 1968 is read back as
# 2068, and a workbook day before the system's first day is stored as
# text. So a tail's outer values are placed only inside these days.
_TWO_FIGURE_FIRST_YEAR = 1969
_TWO_FIGURE_LAST_YEAR = 2068
_SHEET_FIRST_YEAR = {"1900": 1900, "1904": 1904}


def readable_days(format_name: str, date_system: str = "") -> "tuple[int, int]":
    """The first and last day a column of this member can write and read.

    The years 0001 to 9999 for every member; 1969 to 2068 for a member
    that writes a two-figure year, whose century the reader settles with
    `TWO_DIGIT_YEAR_PIVOT`; and from the first day of the date system
    for a workbook column whose cells store days (`date_system` names
    that system, "1900" or "1904", and is empty for a column of text).

    Guarantees: accepts a member name and the date system; returns two
    day numbers of `days_from_civil`, the first not after the last.
    Determinism: a fixed function of the two. Raises nothing. No I/O.
    """
    first_year = 1
    last_year = 9999
    if format_name in TWO_FIGURE_MEMBERS:
        first_year = _TWO_FIGURE_FIRST_YEAR
        last_year = _TWO_FIGURE_LAST_YEAR
    if is_layout_name(format_name):
        # A LAYOUT READS ITS OWN BAND (landing R2a): a four-figure year in
        # 1800 to 2299, a two-figure one in its column's window.
        first_year = LAYOUT_FIRST_YEAR
        last_year = LAYOUT_LAST_YEAR
        window = layout_two_figure_year(format_name)
        if window:
            first_year = window
            last_year = window + 99
    if date_system in _SHEET_FIRST_YEAR:
        first_year = max(first_year, _SHEET_FIRST_YEAR[date_system])
    return (
        days_from_civil(first_year, 1, 1),
        days_from_civil(last_year, 12, 31),
    )


def is_digit_text(text: str) -> bool:
    """True when ``text`` is one or more ASCII digits and nothing else.

    Guarantees: accepts text; returns a truth value; raises TypeError if
    handed anything that is not a string instance. No I/O of any kind.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    return _all_ascii_digits(text)


def is_code_text(text: str) -> bool:
    """True when every character of ``text`` belongs to the code alphabet.

    The code alphabet is ASCII letters, ASCII digits, the hyphen and the
    underscore -- and nothing else. It is the positive evidence the
    identifier rule needs: a currency amount carries a currency sign and
    a decimal point, a percentage carries a percent sign, a time of day
    carries a colon, and none of those is a record number. Values
    outside ASCII are refused here on purpose; such a column becomes
    free text, which withholds its values just as an identifier does
    (review item P1-R1-F8).

    Guarantees: accepts text; returns a truth value; raises TypeError if
    handed anything that is not a string instance. No I/O of any kind.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    if not text:
        return False
    for character in text:
        if "0" <= character <= "9":
            continue
        if "a" <= character <= "z":
            continue
        if "A" <= character <= "Z":
            continue
        if character == "-" or character == "_":
            continue
        return False
    return True


def overflowed(text: str) -> bool:
    """True when ``text`` is a number too LARGE for this format to hold.

    Distinguishes the two ways `number_out_of_range` can be true. A huge
    magnitude is a whole number; a tiny one is a fraction between zero
    and one. Telling them apart is what stops `1e-999` being published
    as a whole-number count (review item P1-R5-F2).

    Guarantees: accepts text; returns a truth value; raises TypeError if
    handed anything that is not a string instance. No I/O of any kind.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    body = text.strip()
    if not body:
        return False
    if body[0] == "(" and body[len(body) - 1] == ")":
        body = _minus_written_first(trimmed(body[1 : len(body) - 1]))
        if body and (body[0] == "+" or body[0] == "-"):
            return False
    else:
        body = _minus_written_first(body)
    ungrouped = _without_group_separators(body)
    if ungrouped is None:
        return False
    if not _plain_number_shape(ungrouped):
        return False
    value = float(ungrouped)
    return value == float("inf") or value == float("-inf")


def numeric_sign(text: str) -> str:
    """The sign of a numeric-looking cell, from the text alone.

    Returns SIGN_NEGATIVE, SIGN_ZERO, SIGN_POSITIVE, or SIGN_UNKNOWN.
    An out-of-range value keeps its sign: `-1e999` and `(1e999)` are
    both visibly negative even though neither can be held, and that is
    enough to rule out a column of counts. Contradictory notation and
    ordinary text are SIGN_UNKNOWN, never guessed at.

    Guarantees: accepts text; returns one of the four names above;
    raises TypeError if handed anything that is not a string instance.
    No I/O of any kind.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    kind = classify_number(text)
    if kind == NOT_A_NUMBER or kind == NUMBER_CONTRADICTORY:
        return SIGN_UNKNOWN
    body = text.strip()
    negative = False
    if body[0] == "(" and body[len(body) - 1] == ")":
        negative = True
        body = trimmed(body[1 : len(body) - 1])
    body = _minus_written_first(body)
    if body and body[0] == "-":
        negative = True
        body = body[1:]
    elif body and body[0] == "+":
        body = body[1:]
    ungrouped = _without_group_separators(body)
    if ungrouped is None:
        return SIGN_UNKNOWN
    if not _mantissa_has_nonzero_digit(ungrouped):
        return SIGN_ZERO
    if negative:
        return SIGN_NEGATIVE
    return SIGN_POSITIVE


def numeric_whole(text: str) -> str:
    """Whether a numeric-looking cell is a whole number, from the text.

    Returns WHOLE_YES, WHOLE_NO, or WHOLE_UNKNOWN. A value this format
    can hold is decided by the value; a value too large to hold is
    whole; a value too small to hold is a fraction strictly between zero
    and one; contradictory notation and ordinary text are unknown.

    Guarantees: accepts text; returns one of the three names above;
    raises TypeError if handed anything that is not a string instance.
    No I/O of any kind.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    kind = classify_number(text)
    if kind == NUMBER:
        value = parse_number(text)
        if value is None:
            return WHOLE_UNKNOWN
        if is_whole_number(value):
            return WHOLE_YES
        return WHOLE_NO
    if kind == NUMBER_OUT_OF_RANGE:
        if overflowed(text):
            return WHOLE_YES
        return WHOLE_NO
    return WHOLE_UNKNOWN


def days_from_civil(year: int, month: int, day: int) -> int:
    """Days from a fixed epoch to a proleptic-Gregorian calendar date.

    Whole-number arithmetic only, so the answer is exact and identical
    on every machine. This is what lets two datetimes written in
    different UTC offsets be compared as the instants they name rather
    than as the wall-clock text they happen to carry. The leap rule is
    the Gregorian one: a year divisible by four is a leap year, except a
    century that is not divisible by four hundred.

    Guarantees: accepts three whole numbers naming a calendar date;
    returns a whole number of days, which is negative before the epoch;
    raises nothing for whole-number input, and does not check that the
    date exists in the calendar -- `valid_date` is where that is asked.
    No I/O of any kind.

    It is PUBLIC because the generation method requires exactly this
    function and its inverse below, and names them: the twin's dates are
    built in the same ordinal space the profile's were read in, so the
    two halves of the product cannot drift apart on a calendar rule.
    """
    shifted = year
    if month <= 2:
        shifted = year - 1
    era = shifted // 400
    year_of_era = shifted - era * 400
    if month > 2:
        day_of_year = (153 * (month - 3) + 2) // 5 + day - 1
    else:
        day_of_year = (153 * (month + 9) + 2) // 5 + day - 1
    day_of_era = (
        year_of_era * 365 + year_of_era // 4 - year_of_era // 100 + day_of_year
    )
    return era * 146097 + day_of_era - 719468


def civil_from_days(days: int) -> "tuple[int, int, int]":
    """The calendar date a whole number of days from the epoch names.

    Guarantees: accepts a whole number of days, before or after the
    epoch; returns the year, month and day it names; raises nothing for
    whole-number input. No I/O of any kind. It is public for the reason
    `days_from_civil` above is.

    The exact inverse of `days_from_civil`, in whole-number arithmetic
    only. It exists so that a column mixing UTC offsets can PUBLISH the
    same quantity it was ORDERED by: without it the profile sorted by
    the instant and then wrote out the local wall clock, so `earliest`
    could read later than `latest` and the eleven date rungs could run
    backwards.
    """
    shifted = days + 719468
    era = shifted // 146097
    day_of_era = shifted - era * 146097
    year_of_era = (
        day_of_era
        - day_of_era // 1460
        + day_of_era // 36524
        - day_of_era // 146096
    ) // 365
    year = year_of_era + era * 400
    day_of_year = day_of_era - (
        365 * year_of_era + year_of_era // 4 - year_of_era // 100
    )
    month_index = (5 * day_of_year + 2) // 153
    day = day_of_year - (153 * month_index + 2) // 5 + 1
    month = month_index + 3
    if month_index >= 10:
        month = month_index - 9
    if month <= 2:
        year = year + 1
    return year, month, day


def utc_canonical(canonical: str, offset: str) -> "str | None":
    """``canonical`` rewritten as the same instant read at UTC.

    Returns None when the value names no instant (a quarter) or when the
    instant would fall outside the four-digit years the canonical form
    can spell.

    Guarantees: accepts two strings; returns text or None; raises
    TypeError if handed anything that is not a string instance. Whole-
    number arithmetic throughout, so the answer is identical on every
    machine. No I/O of any kind.
    """
    if not isinstance(canonical, str):
        raise TypeError(_NOT_TEXT)
    if not isinstance(offset, str):
        raise TypeError(_NOT_TEXT)
    seconds = instant_key(canonical, offset)
    if seconds is None:
        return None
    days = seconds // 86400
    rest = seconds - days * 86400
    year, month, day = civil_from_days(days)
    if year < 1 or year > 9999:
        return None
    if len(canonical) < 19:
        return f"{year:04d}-{month:02d}-{day:02d}"
    hours = rest // 3600
    minutes = (rest - hours * 3600) // 60
    return (
        f"{year:04d}-{month:02d}-{day:02d} "
        f"{hours:02d}:{minutes:02d}:{rest - hours * 3600 - minutes * 60:02d}"
    )


def utc_moment(canonical: str, offset: str) -> "str | None":
    """``canonical`` on the shared clock, KEPT INSIDE THE CALENDAR IT CAN SPELL.

    `utc_canonical` where the converted instant falls inside the years
    `0001` to `9999`, and otherwise the nearest instant that form can
    spell: the calendar's own first moment below it, its last above.
    None only where the value names no instant at all, which is a
    quarter.

    WHY THE CLAMP IS THE ANSWER AND NOT THE LOCAL TEXT (the dates pass of
    the stage-3 review, item 7). A column published on the shared clock
    publishes every value as the instant it names, and those texts are
    compared as plain text -- the ordering, the ladder and both tails are
    read off them. A conversion that cannot be spelled left the LOCAL
    text standing in the ordered sequence while the sort used the
    instant, so the two disagreed: twelve
    `0001-01-01T01:00:00+14:00` beside twenty `0001-01-01T00:00:00Z` and
    sixty-eight `0001-01-02T12:00:00Z` published a low tail whose mean
    distance was MINUS 3,600 and whose listed value stood above its own
    boundary, and `synthtwin`'s own loader then told the person their
    description had been changed since it was written.

    The clamp is an approximation of hours at the very edge of a calendar
    this format cannot write past, and it says so; the fallback was an
    approximation of the offset's whole width AND an ordering that
    contradicted itself. Clamping keeps the sequence non-decreasing in
    the instant, because it is a non-decreasing function of it.

    Guarantees: accepts two strings; returns text or None; raises
    TypeError if handed anything that is not a string instance. Whole-
    number arithmetic throughout. No I/O of any kind.
    """
    found = utc_canonical(canonical, offset)
    if found is not None:
        return found
    seconds = instant_key(canonical, offset)
    if seconds is None:
        return None
    first = 86400 * days_from_civil(1, 1, 1)
    if len(canonical) < 19:
        return "0001-01-01" if seconds < first else "9999-12-31"
    if seconds < first:
        return "0001-01-01 00:00:00"
    return "9999-12-31 23:59:59"


def moment_on_its_clock(parsed: "tuple[str, str]", read_at: object, resolution: object) -> "str | None":
    """A cell `parse_datetime` read, as (canonical, offset), on the clock its column's rungs are published on.

    Contract 4.6b.2 cuts a `datetime` column's `L0` bands at the rungs of
    its `date_percentiles`, and a column of date-times read at UTC
    (``read_at`` "utc", ``resolution`` "datetime") publishes those rungs as
    UTC instants (`utc_moment`, as the profile reads them). So wherever a
    cell is cut at a rung -- the chain's describing and validating reader
    (`chain.reading_of`) and the generator's (`generation.reader_reading`)
    -- it is read at UTC too, and every other column keeps its canonical
    text. Before batch 4u's checks both readers took the local wall clock,
    so the bands of a column of stamps wearing two offsets were counted on
    one clock and cut on the other: the twin, laid on the rungs, missed
    the totals its own description published.

    Guarantees: accepts a parsed pair and the column's two published
    settings; returns the text compared with the rungs, or None where the
    pair names no instant. Determinism: a function of the three. Raises
    TypeError where the pair holds anything but text. No I/O of any kind.
    """
    if read_at == "utc" and resolution == "datetime":
        return utc_moment(parsed[0], parsed[1])
    if not isinstance(parsed[0], str):
        raise TypeError(_NOT_TEXT)
    return parsed[0]


def instant_key(canonical: str, offset: str) -> "int | None":
    """The instant a canonical datetime names, in whole seconds.

    The UTC offset is subtracted, so `2024-01-01 00:30:00+14:00` sorts
    BEFORE `2023-12-31 23:45:00-12:00`, which is the order in which the
    two moments actually happened. Sorting the local wall-clock text
    reported the opposite (review item P1-R1-F9).

    Returns None for a canonical form that names no instant -- a
    quarter, above all.

    Guarantees: accepts two strings; returns a whole number or None;
    raises TypeError if handed anything that is not a string instance.
    No I/O of any kind.
    """
    if not isinstance(canonical, str):
        raise TypeError(_NOT_TEXT)
    if not isinstance(offset, str):
        raise TypeError(_NOT_TEXT)
    if len(canonical) < 10:
        return None
    year = _digits_at(canonical, 0, 4)
    month = _digits_at(canonical, 5, 2)
    day = _digits_at(canonical, 8, 2)
    if year is None or month is None or day is None:
        return None
    seconds = days_from_civil(int(year), int(month), int(day)) * 86400
    if len(canonical) >= 19:
        hours = _digits_at(canonical, 11, 2)
        minutes = _digits_at(canonical, 14, 2)
        rest = _digits_at(canonical, 17, 2)
        if hours is None or minutes is None or rest is None:
            return None
        seconds = seconds + int(hours) * 3600 + int(minutes) * 60 + int(rest)
    if not offset or offset == "Z":
        return seconds
    if len(offset) != 6:
        return None
    hours = _digits_at(offset, 1, 2)
    minutes = _digits_at(offset, 4, 2)
    if hours is None or minutes is None:
        return None
    shift = int(hours) * 3600 + int(minutes) * 60
    if offset[0] == "-":
        return seconds + shift
    return seconds - shift


def _clock_of(
    text: str, format_name: str, style: str = DEFAULT_CLOCK_STYLE
) -> "str | None":
    """The time-of-day part of an iso-datetime cell, offset removed.

    THE JOINT READING IS ANSWERED CELL BY CELL. Under `iso-mixed` some
    cells carry a time of day and some are whole dates, so the question
    is asked of the cell rather than of the column: a whole date is
    shorter than the guard below and answers None, which is the same
    answer it gives under any date-only form.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    if not isinstance(format_name, str):
        raise TypeError(_NOT_TEXT)
    if format_name[0:7] == LAYOUT_PREFIX:
        # A LAYOUT ANSWERS FROM ITS READING (landing R2a): the clock it
        # read, at the precision the layout writes, and the fraction as
        # the cell wrote it.
        items = layout_items(format_name)
        if items is None:
            return None
        whole = layout_reading(text, items)
        if whole is None or len(whole[0]) < 19:
            return None
        precision = layout_precision(format_name)
        if precision == PRECISION_MINUTE:
            return whole[0][11:16]
        if whole[3]:
            return f"{whole[0][11:19]}.{whole[3]}"
        return whole[0][11:19]
    body = text.strip()
    if format_name in SLASHED_STAMPS:
        # THE SLASHED STAMPS ANSWER FROM THEIR CANONICAL TEXT (landing
        # T1). The reader has already read the clock, in any style, so
        # it is taken from what it returned rather than read again --
        # this is asked of every cell several times over -- at the
        # precision the cell wrote: two colons where it wrote seconds,
        # since the date half holds none. A column declared a 12-hour
        # clock reads its top of the dial as the first hour of the day.
        found = parse_datetime(text, format_name)
        if found is None:
            return None
        clock = stamp_canonical(found[0], style)[11:]
        if body.count(":") < 2:
            return clock[0:5]
        return clock
    if format_name != "iso-datetime" and format_name != "iso-mixed":
        return None
    if len(body) < 16:
        return None
    split = _split_offset(body[11:])
    if split is None:
        return None
    return split[0]


def datetime_precision(text: str, format_name: str) -> str:
    """How finely one datetime cell states its time of day.

    A profile that says only "datetime" cannot tell a twin whether to
    write whole minutes or thousandths of a second, and the earlier
    revision threw the fractional part away entirely (review item
    P1-R1-F9).

    Guarantees: accepts two strings; returns one of the PRECISION_
    names; raises TypeError if handed anything that is not a string
    instance. No I/O of any kind.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    if not isinstance(format_name, str):
        raise TypeError(_NOT_TEXT)
    if format_name == "year-quarter":
        return PRECISION_QUARTER
    if format_name == "iso-month":
        return PRECISION_MONTH
    clock = _clock_of(text, format_name)
    if clock is None:
        return PRECISION_DATE
    if len(clock) < 8 or clock[5] != ":":
        return PRECISION_MINUTE
    if len(clock) > 9 and clock[8] == ".":
        return PRECISION_SUBSECOND
    return PRECISION_SECOND


def subsecond_digits(text: str, format_name: str) -> int:
    """How many digits of a second one datetime cell writes.

    Guarantees: accepts two strings; returns zero or more; raises
    TypeError if handed anything that is not a string instance. No I/O.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    if not isinstance(format_name, str):
        raise TypeError(_NOT_TEXT)
    clock = _clock_of(text, format_name)
    if clock is None:
        return 0
    if len(clock) <= 9 or clock[8] != ".":
        return 0
    return len(clock) - 9


# THE MARK BETWEEN A MOMENT'S DAY AND ITS CLOCK (stage 2, plan P4-D39).
# `parse_datetime` accepts three and returns the canonical form, which
# discards which one the cell wore; these are the names the description
# publishes them under. Names and not the characters, as `numeric_styles`
# names its styles: a key that is a single space is a key nobody can see.
# In sorted order, which is the order the generator's rotation breaks a
# tie in.
SEPARATOR_LOWER_T = "lower_t"
SEPARATOR_SPACE = "space"
SEPARATOR_UPPER_T = "upper_t"
DATETIME_SEPARATORS = (SEPARATOR_LOWER_T, SEPARATOR_SPACE, SEPARATOR_UPPER_T)
SEPARATOR_MARKS = {
    SEPARATOR_LOWER_T: "t",
    SEPARATOR_SPACE: " ",
    SEPARATOR_UPPER_T: "T",
    # ...and every word of a slashed stamp names its clock's style after
    # the same one space (landing T1, contract D12a).
    **{word: " " for word in STAMP_SEPARATORS},
}


def separator_names(format_name: str) -> int:
    """How many marks between day and clock a reading can write (P4-D222).

    Three, and one -- a space -- on the slashed stamps, whose clock stands
    after one space. The size of the closed vocabulary
    `census_pools` reads for the census of marks; the loader asks it
    with the same answer. Raises nothing. No I/O of any kind.
    """
    if format_name in SLASHED_STAMPS:
        return 1
    return len(DATETIME_SEPARATORS)


def datetime_separator(text: str, format_name: str) -> "str | None":
    """The name of the mark between a moment's day and its clock, or None.

    Only a cell that writes a clock has one. A whole-date cell of an
    `iso-mixed` column writes none, and is decided by the same reading
    `taxonomy._resolution_mix` counts it by. The two slashed members
    split their halves on exactly one space, so their mark is always
    `space`.

    Guarantees: accepts one cell and the format member it parsed under;
    returns a member of `DATETIME_SEPARATORS`, or None for a cell that
    writes no clock or does not parse. Determinism: a function of the
    two. Raises TypeError if either is not a string instance. No I/O.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    if not isinstance(format_name, str):
        raise TypeError(_NOT_TEXT)
    if format_name[0:7] == LAYOUT_PREFIX:
        # A LAYOUT FIXES ITS OWN JOINT (rule LY4), so it counts no mark.
        return None
    if _clock_of(text, format_name) is None:
        return None
    if format_name in SLASHED_STAMPS:
        return SEPARATOR_SPACE
    if parse_datetime(text, "iso-datetime") is None:
        return None
    body = text.strip()
    mark = body[10]
    if mark == "T":
        return SEPARATOR_UPPER_T
    if mark == "t":
        return SEPARATOR_LOWER_T
    if mark == " ":
        return SEPARATOR_SPACE
    return None


def clock_at_midnight(
    text: str, format_name: str, style: str = DEFAULT_CLOCK_STYLE
) -> bool:
    """Whether a parsed cell names exactly the first instant of its day.

    A cell that writes no clock names midnight of its day: that is how
    the joint ISO reading reads a whole date, and it is what a whole
    date means. The describing step asks this only of columns published
    at `datetime` resolution, so a column of dates cannot claim the
    fact through this answer. A cell that writes a clock names midnight
    only where every figure of it is a zero -- hours, minutes, any
    seconds and every fractional digit -- so `00:00:00.001` does not.

    Guarantees: accepts one cell and its format member; returns False
    for a cell that does not parse under that member. Determinism: a
    function of the two. Raises TypeError if either is not a string
    instance. No I/O of any kind.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    if not isinstance(format_name, str):
        raise TypeError(_NOT_TEXT)
    if format_name in SLASHED_STAMPS:
        # ONE READING (landing T1): a stamp writes no fraction, so its
        # canonical clock is the whole of the question.
        found = parse_datetime(text, format_name)
        if found is None:
            return False
        return stamp_canonical(found[0], style)[11:19] == "00:00:00"
    if parse_datetime(text, format_name) is None:
        return False
    clock = _clock_of(text, format_name, style)
    if clock is None:
        return True
    if len(clock) < 5 or clock[0:5] != "00:00":
        return False
    rest = clock[5:]
    if len(rest) == 0:
        return True
    if len(rest) < 3 or rest[0:3] != ":00":
        return False
    fraction = rest[3:]
    place = 1
    while place < len(fraction):
        if fraction[place] != "0":
            return False
        place += 1
    return True


def looks_like_a_column_name(text: str) -> bool:
    """True when ``text`` could be a column name rather than a value.

    Used only to catch a file whose first row is data (plan P1-D3). A
    name that reads as a number is the tell-tale sign; an empty name is
    handled separately, with its own message.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    return parse_number(text) is None


def _average_ranks(values: "list[float]") -> "list[float]":
    """The rank of each value, ties sharing the average of their ranks."""
    # PAIRS SORTED PLAINLY, not a sort with a key of its own: the
    # offline audit accepts no function handed to a callee it did not
    # scan, and a tuple sorts on its first member anyway.
    pairs: "list[tuple[float, int]]" = []
    for seat in range(len(values)):
        pairs += [(values[seat], seat)]
    pairs = sorted(pairs)
    ranks = [0.0 for _each in values]
    at = 0
    while at < len(pairs):
        last = at
        while last + 1 < len(pairs) and pairs[last + 1][0] == pairs[at][0]:
            last = last + 1
        shared = (at + last) / 2.0
        for seat in range(at, last + 1):
            ranks[pairs[seat][1]] = shared
        at = last + 1
    return ranks


def rank_agreement(first: "list[float]", second: "list[float]") -> float:
    """How strongly two positions of a cell move together, -1 to 1.

    Guarantees:

    - Inputs: two equally long lists of the numbers one position held,
      in row order.
    - Determinism: a fixed function of them. Nothing here reads a clock
      or a random source.
    - Errors raised: none. A position whose values are all the same has
      no ranks to agree on and answers 0.0.
    - Boundary: returns ONE number about the whole column. No value of
      any cell reaches it or leaves it.

    THE RANKS AND NOT THE VALUES, and that is the point rather than a
    convenience. What each position holds is already published exactly,
    down to the last cell, so nothing about the values is left to say.
    What is NOT published is which of them met in a row -- and rank
    agreement is exactly that and nothing else: it does not move when a
    position's own numbers change, only when the PAIRING does. So it
    adds the one fact the description was missing and repeats none it
    already carries.
    """
    if len(first) != len(second) or len(first) < 2:
        return 0.0
    left = _average_ranks(first)
    right = _average_ranks(second)
    middle = (len(left) - 1) / 2.0
    top = 0.0
    spread_left = 0.0
    spread_right = 0.0
    for seat in range(len(left)):
        away_left = left[seat] - middle
        away_right = right[seat] - middle
        top = top + away_left * away_right
        spread_left = spread_left + away_left * away_left
        spread_right = spread_right + away_right * away_right
    if spread_left <= 0.0 or spread_right <= 0.0:
        return 0.0
    return float(top / ((spread_left * spread_right) ** 0.5))



def reads_as_two_numbers(text: str) -> bool:
    """Whether this spelling denotes a DIFFERENT number under the two
    numeric grammars this tool can read a column with.

    THE ONE PLACE A PER-COLUMN READING AND A TABLE-WIDE DECLARATION
    COLLIDE (plan amendment for P4-D26; review items P4-G3-R6-F1, F2
    and F5). `--decimal-comma` names COLUMNS; `--keep-value` and
    `--missing-value` name VALUES and reach the whole table. A spelling
    whose number depends on which grammar reads it therefore means one
    thing on a declared column and another everywhere else, and the
    description has one settings block in which to record it. That is
    not a bug in any one function -- it is a fact about the two
    declarations, and it cannot be recorded truthfully.

    Most spellings are safe: `NA`, `unknown` and `-999` read the same
    way under both, because neither carries a mark the two grammars
    disagree about. `-9.99`, `1,234` and `-999,0` do not.

    Guarantees: accepts one spelling; returns whether its number
    differs between the two readings, counting "no number at all" as a
    reading of its own. Determinism: a fixed function of the text.
    Errors raised: TypeError if handed anything that is not a string.
    No I/O of any kind.
    """
    if not isinstance(text, str):
        raise TypeError("reads_as_two_numbers needs text")
    swapped = written_with_a_decimal_comma(text)
    if swapped == text:
        return False
    return exact_of_spelling(text) != exact_of_spelling(swapped)

# HOW CLOSE A TWIN'S RANK AGREEMENT HAS TO COME, method G12.9, kept
# HERE rather than beside either reader of it.
#
# Two places hold a twin to this number and they must never drift: the
# generation report, which measures the twin it just wrote, and the
# validator, which re-describes a file and checks it. If the report
# promised one reach while the check used another, one of them would
# call a twin sound and the other would call a file of the very same
# numbers missed -- and which of the two a person believed would depend
# on which command they happened to run.
#
# It cannot live in `generation`: the validator may not import the
# generator, so that its verdicts cannot inherit the planner's own
# defects. It cannot live in `validation` for the mirror reason. This
# module is imported by both and already owns `rank_agreement`, the
# function that computes the very quantity the window bounds, so the
# number and its meaning stay in one place.
RANK_AGREEMENT_WINDOW = 0.02

# The places a published rank agreement is written to, so the number a
# report prints and the number a re-description would find are the same
# number. `profile` rounds the published value here; anything measuring
# a twin against it has to round the same way or the two disagree at
# the edge of the window -- 0.020018 is outside a reach of 0.02 raw and
# inside it once rounded, and a fact cannot be both.
RANK_AGREEMENT_PLACES = 4


# HOW MANY BINS A HISTOGRAM OF NUMBERS HAS, and it is a fixed count on
# purpose (plan P4-D4.7, owner instruction 2026-08-26). The generator
# holds only the description, so whatever picks the bin edges has to be
# reproducible from the description alone; a rule that consulted the
# values would be a rule the generator cannot run. Thirty-two equal
# bins between the published minimum and maximum need no fact the
# description does not already carry, and a column with fewer values
# than bins simply writes fewer keys, because an empty bin has no key.
#
# WHY A HISTOGRAM AND NOT MORE RUNGS. Moments and percentiles cannot
# show two peaks: a column of two populations -- treated and untreated
# -- has the same mean, spread, skew and ladder as one smooth
# population at eleven rungs, so a twin built from those facts is
# smooth where the real column is not, and anybody plotting a
# distribution or fitting a mixture gets a different answer on the
# twin. Nothing else in the numeric block fixes that.
HISTOGRAM_BINS = 32


def histogram_bin(value: float, lowest: float, highest: float) -> int:
    """Which of the `HISTOGRAM_BINS` bins one value falls in.

    The bins are equal in width and half-open at the top -- a value on
    a shared edge belongs to the UPPER bin, the one that STARTS there
    -- except the last, which is closed so the published maximum has
    somewhere to go. A column whose values are all one number has no
    width to divide and everything falls in the first bin.

    THIS SENTENCE SAID "LOWER" UNTIL 2026-09-04 and the arithmetic
    below never did: `int(share * HISTOGRAM_BINS)` puts a value whose
    share is exactly `k / 32` in bin `k`, which is the bin that starts
    at that edge. Contract C6-31f now states the rule normatively, in
    the arithmetic's own terms, so a producer written to the document
    and this module place a boundary value in the same bin.

    THE RULE LIVES HERE because three modules must agree on it: the
    producer that counts the bins, the loader that checks the count,
    and the generator that has to land its values in them. A rule
    two of them shared and the third re-derived is a rule that comes
    apart.

    Guarantees: accepts a value and the two published ends; returns a
    bin number from zero to `HISTOGRAM_BINS - 1`. Raises nothing. No
    I/O of any kind.
    """
    # A NUMBER THIS FORMAT CANNOT HOLD HAS NO PLACE ON A SCALE. An
    # infinite end makes every division by the range a NaN, and a NaN
    # is not a bin number; a column reaching that state publishes no
    # histogram at all, and this returns the first bin so the rule is
    # TOTAL rather than raising into a caller with no answer.
    #
    # `x - x` IS THE TEST, and it is written that way because this
    # module imports nothing -- not even `math` -- and is the one place
    # the producer, the loader and the generator all read this rule
    # from. It is zero for every finite number, and NaN for an infinity
    # and for a NaN, and NaN is equal to nothing including itself.
    if value - value != 0.0:
        return 0
    if lowest - lowest != 0.0 or highest - highest != 0.0:
        return 0
    if not highest > lowest:
        return 0
    # AND THE SUBTRACTION ITSELF CAN LEAVE THE FORMAT even where both
    # ends are inside it: a column running from about -1e308 to about
    # 1e308 has finite ends and an infinite WIDTH, and dividing one
    # overflow by another gives a NaN. Every derived quantity is
    # therefore tested the same way the inputs were.
    reach = highest - lowest
    if reach - reach != 0.0 or not reach > 0.0:
        return 0
    # A VALUE OUTSIDE THE SCALE IS ANSWERED BEFORE ANY SUBTRACTION.
    # The subtraction can leave the format even where the reach does
    # not: on a scale of -1e308 to 0, a value of 1e308 makes
    # `value - lowest` an infinity, the share a NaN, and the guard
    # below answered bin ZERO for a value above the MAXIMUM. Comparing
    # against the two ends first answers those values by the same
    # clamp the arithmetic would have reached, and reaches the
    # subtraction only with a value the scale contains.
    if value <= lowest:
        return 0
    if value >= highest:
        return HISTOGRAM_BINS - 1
    share = (value - lowest) / reach
    if share - share != 0.0:
        return 0
    # THE CLAMP COMES BEFORE THE MULTIPLICATION, and it has to. A value
    # far outside a narrow scale gives a finite share that overflows
    # when it is multiplied -- `histogram_bin(1e308, -1.0, 1.0)` made
    # `share` 5e307, `share * 32` an infinity, and `int` of an infinity
    # raises, which is a crash inside a function whose contract says it
    # raises nothing. Clamping first answers the same bin the clamp
    # below would have answered and reaches the multiplication only
    # with a share this format can hold.
    if share <= 0.0:
        return 0
    if share >= 1.0:
        return HISTOGRAM_BINS - 1
    place = int(share * HISTOGRAM_BINS)
    if place < 0:
        return 0
    if place >= HISTOGRAM_BINS:
        return HISTOGRAM_BINS - 1
    return place


def scale_bin(value: float, lowest: float, highest: float) -> int:
    """The bin of a value on a TAIL block's scale, or -1 outside it.

    A tail block's bins divide the stretch between its two boundary rungs
    (contract C6-31f as amended by stage 3, plan P4-D325), and the rows
    beyond those rungs are described by the tail facts and stand in NO
    bin. The clamp of `histogram_bin` would read a tail value below the
    low boundary as bin nought, and method G6.7 would then walk it onto
    the scale: measured on a 40-value block whose bin nought was empty,
    twelve of its low ranks were dragged just above the boundary. Inside
    the scale this is `histogram_bin` exactly.

    Guarantees: accepts a value and the two boundary rungs; returns a bin
    number, or -1 for a value outside `[lowest, highest]` or a scale with
    no width. Raises nothing. No I/O of any kind.
    """
    if value - value != 0.0:
        return -1
    if lowest - lowest != 0.0 or highest - highest != 0.0:
        return -1
    if not highest > lowest:
        return -1
    if value < lowest or value > highest:
        return -1
    return histogram_bin(value, lowest, highest)


# THE FEWEST UNITS A TAIL SPANS WHATEVER THE FLOOR (stage 3, plan
# P4-D344). Two published moments over one or two cells solve for those
# cells exactly, so a tail never holds fewer than three units. Here,
# beside the bins, because the producer, the loader and the validator's
# re-description all ask it and each already imports this module.
TAIL_MINIMUM = 3


def tail_units(floor: int) -> int:
    """The fewest units each tail spans: the floor, and never below three."""
    return max(floor, TAIL_MINIMUM)


# HOW MANY CELLS SHARE A VALUE BEFORE IT IS NOBODY'S OWN (plan P4-D342).
# Two, read twice: no value a tail lists is held by fewer than this many
# of that tail's cells, and the column's own values are shared by at
# least this many cells apiece on average. One cell is one person, and
# the owner's ruling does not reach it.
TAIL_SHARED_CELLS = 2

# THE LARGEST VOCABULARY A COLUMN MAY HAVE for its tails to publish
# values rather than a shape (plan P4-D342): a bounded scale a reader
# could enumerate -- quarters over sixty-four years, months over
# twenty-one, a pain score, a stage, a grade -- and not a fine grid. A
# column of days over three years holds about eleven hundred different
# values and publishes its shape; one of days over eight months holds
# about two hundred and forty, and many rows stand on each of them.
TAIL_SET_VALUES = 256

# HOW WIDE A TAIL THE PUBLISHED PAIR ALREADY SETTLES (plan P4-D346). Two
# different distances stand under two counts that add to `rows`, so the
# rows, the mean and the root-mean-square leave one arithmetic.
#
# IT NO LONGER LICENSES A LISTING (plan P4-D349). P4-D346 let a tail this
# narrow name its values on a column the owner's ruling does NOT reach, on
# the reading that the pair names them anyway. That road is withdrawn: it
# named values ONE CELL HOLDS -- `[1089, 1100]` where one row holds 1100,
# `06:59` beside ten cells at `06:58` -- which is outside the premise of
# the ruling it borrowed. And its premise went with the fail-closed rule,
# because a tail whose pair settles it now publishes NO pair, so the
# alternative to listing is silence and silence says less.
#
# What the number is still for is `contract._listed_counts`: a tail WIDER
# than this was listed under the ruling's own premise, so each of its
# values stands on at least `TAIL_SHARED_CELLS` cells and the solver may
# start counting from there.
TAIL_SETTLED_VALUES = 2


def tail_may_list(
    held: "list[int]", floor: int, distinct: int, cells: int
) -> bool:
    """Whether the owner's ruling of 2026-09-22 reaches this tail (P4-D346).

    THE ONE LISTING RULE, AND IT IS ASKED BY BOTH ROLES. A column of
    dates or clock times asks it of the cells beyond each boundary, a
    numeric column of the rows beyond each boundary rung, and there is
    no second statement of it anywhere: the two roads were written
    apart, drifted apart, and the numeric one published a continuous
    column's maximum -- held by ONE row -- in the same block that
    withheld `percentiles.max`.

    ``held`` is how many of the TAIL's own cells stand on each value it
    would list; ``distinct`` and ``cells`` are the COLUMN's own count of
    different values and of cells, which is a fact about the column and
    not about either of its ends.

    THE RULING'S PREMISE IS PART OF THE RULING. The owner ruled on
    BOUNDED SCALES WITH FEW VALUES -- "many people will be there and
    there is no big deal in knowing that it's there" -- so a tail may
    list only where that premise holds of the column in front of it:

    * every value it would list is held by at least `TAIL_SHARED_CELLS`
      of its cells, so that no listed value is one person's own; AND
    * the column's values come from a SMALL FIXED SET -- at most
      `TAIL_SET_VALUES` different ones, standing under at least
      `TAIL_SHARED_CELLS` cells apiece on average -- OR the tail is a
      HEAP, every listed value held by at least the FLOOR's own number
      of cells, which is "many people are there" by the project's own
      measure of many and needs no grid to say so.

    Where the premise fails the tail says its SHAPE instead. That costs
    the twin something on a bounded scale whose own extreme stands on
    one cell, and the cost is measured rather than argued away (plan
    P4-D346): the twin then writes a handful of cells the scale does
    not have, against naming the one person who holds that extreme.

    Guarantees: accepts the per-value cell counts, the floor and the
    column's two counts; returns a bool. Determinism: a function of the
    four. Raises nothing. No I/O of any kind.
    """
    if not held:
        return False
    # AND THE FLOOR IS THE CEILING ON "NOBODY'S OWN". One cell is one
    # person and the owner's ruling does not reach it -- unless the
    # FLOOR is one, where the description names every value the column
    # holds anyway (contract invariant C5-S13, and the owner's own
    # reading of it: a floor lowered to one still names what it always
    # named, which is what lowering it asks for). Reading two there
    # would hold back what nothing else holds back, and it did: at a
    # floor of one the two-valued tails of two realistic shapes and one
    # coding system stopped listing and their twins missed an obligation
    # (`K-2B-40`, `K-P4-11`).
    line = TAIL_SHARED_CELLS if floor >= TAIL_SHARED_CELLS else floor
    shared = True
    heaped = True
    for count in held:
        if count < line:
            shared = False
        if count < floor:
            heaped = False
    coarse = (
        distinct <= TAIL_SET_VALUES and distinct * TAIL_SHARED_CELLS <= cells
    )
    return shared and (coarse or heaped)


# THE MOST FIGURES ONE SPELLING OF A VALUE LIST HOLDS (lane GG, plan
# P4-D440), the bound `number_spellings` keeps: every spelling a whole
# number of units this format holds exactly.
FEW_VALUE_FIGURES = 15


def is_few_value_spelling(text: str) -> bool:
    """Whether ``text`` is a number a value list may name (lane GG, P4-D440).

    THE PLAIN DECIMAL FAMILY AND NOTHING ELSE: an optional minus, one
    figure or more with no leading nought (nought itself aside), and
    optionally a point followed by one figure or more; fifteen figures at
    most; never a nought written with a minus. A column whose numbers are
    written any other way -- grouped, padded, signed with a plus, in an
    exponent, with a decimal comma -- publishes no value list, and its
    twin is written as before.

    Guarantees: accepts text; returns a bool. Determinism: a function of
    the text. Raises TypeError for a value that is not text. No I/O.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    body = text[1:] if text.startswith("-") else text
    whole, point, fraction = _split_at_point(body)
    if not _all_ascii_digits(whole):
        return False
    if len(whole) > 1 and whole[0] == "0":
        return False
    if point and not _all_ascii_digits(fraction):
        return False
    if len(whole) + len(fraction) > FEW_VALUE_FIGURES:
        return False
    if body != text and _all_noughts(whole + fraction):
        return False
    return True


def _split_at_point(text: str) -> "tuple[str, str, str]":
    """``text`` split at its first point: the figures before, the point, the figures after.

    `str.partition` at the point, written with the string methods the
    offline scan has cleared. Raises TypeError for a value that is not
    text.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    point = text.find(".")
    if point < 0:
        return text, "", ""
    return text[:point], ".", text[point + 1:]


def _all_noughts(figures: str) -> bool:
    """True where every character of ``figures`` is the figure nought."""
    for character in figures:
        if character != "0":
            return False
    return True


def few_values_figures(spellings: "tuple[str, ...] | list[str]") -> int:
    """The most figures after the point any of these spellings writes."""
    most = 0
    for text in spellings:
        fraction = _split_at_point(text)[2]
        if len(fraction) > most:
            most = len(fraction)
    return most


def few_value_units(text: str, figures: int) -> int:
    """A value list spelling as a whole number of units of ``figures`` places.

    `-99` at two places is -9900 and `4.5` is 450: exact, because the
    spelling's own figures are read and no binary64 is. ``figures`` is at
    least the spelling's own count after the point
    (`few_values_figures`).
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    negative = text.startswith("-")
    body = text[1:] if negative else text
    whole, _point, fraction = _split_at_point(body)
    units = int(whole + fraction + "0" * (figures - len(fraction)))
    return -units if negative else units


def tail_percent(count: int, units: int) -> "int | None":
    """The boundary percent of one side of a tail block (contract L4).

    The smallest whole percent `p` from 1 to 50 whose type-7 reading
    `floor((count - 1) p / 100)` leaves at least ``units`` order
    statistics strictly outside it -- so no published rung reads any of
    the outermost ``units`` values. None where no percent does, which is
    a block of fewer than `2 units + 1` values. The high side's percent
    is a hundred less the same answer.

    Guarantees: accepts the count of used values and the units the tail
    must span; returns a percent or None. Determinism: a fixed function
    of the two. Raises nothing. No I/O of any kind.
    """
    for percent in range(1, 51):
        if ((count - 1) * percent) // 100 >= units:
            return percent
    return None


def tail_rows(count: int, percent: int, side: str) -> int:
    """How many rows one tail holds (contract T3).

    Low: the positions below `h = (count - 1) percent / 100`, which are
    `ceil(h)` of them. High: the positions above it, `count - 1 -
    floor(h)`. A rung at `h` reads `floor(h)` and `ceil(h)`, and neither
    is a tail row.
    """
    steps = (count - 1) * percent
    if side == "low":
        return -((-steps) // 100)
    return count - 1 - steps // 100


# -- the closed-grammar LAYOUT member (landing R2a of stage 3b, plan P4-D383)
#
# ONE MEMBER FOR EVERY SPELLING THE NAMED MEMBERS DO NOT READ, and it is a
# grammar rather than a list. A layout is a short text of FIELDS in braces
# and LITERALS from a closed set -- `{DD}{MON}{YYYY}:{HH}:{MI}:{SS}` is SAS
# DATETIME20., `{YYYY}{MM}{DD}{HH}{MI}{SS}.{F}{+HHMM}` an HL7 timestamp
# with a fraction and an offset -- and a column read under one is published
# as `format: "layout <text>"`. Every field and every literal comes from the
# tables below and nothing else, a layout is at most `LAYOUT_TEXT_LIMIT`
# characters, and `is_layout_format` is the one predicate every reader of a
# format asks: the producer, the sentence guard, the publication guard and
# the loader (rule LY1).
#
# THE MEMBER STANDS LAST IN THE FORMAT WALK, after `iso-mixed`, so a column
# a named member reads keeps that reading byte for byte; it is asked only of
# a column no member reads (`taxonomy._matching_layout`). One cell under one
# layout gives the instant in ISO's own canonical form and the offset in
# ISO's own spelling, so every published fact of a layout column is the fact
# an ISO column of the same instants publishes; only how the cells are
# WRITTEN differs, and the writer below is the exact inverse of the reader:
# the twin writes every cell in its source's own spelling.
#
# THE DATE HALF IS BUILT (R2a): year, month (figures or an English name in
# three cases, with the CLDR en-GB and en-AU short sets), day (padded, one
# or two figures, or padded with a space), an optional weekday lead, a
# two-figure 24-hour clock on `:` or `.`, a fraction of 1 to 9 figures, and
# an offset that may be absent from some cells. THE CLOCK HALF IS BUILT
# (R2b): an hour in one figure below ten or padded with a space, the
# 12-hour face with its markers -- `AM`, `am`, `A.M.`, `a.m.` and their
# afternoon pairs, after no gap, a space or a narrow no-break space -- and
# T1's declared 12-hour face with no marker. Partial dates with their
# question are R2c's; each widens the field table and the productions
# below and nothing else.

LAYOUT_PREFIX = "layout "
LAYOUT_TEXT_LIMIT = 80

# THE YEARS A LAYOUT READS (the R2 design, measured): a four-figure field
# outside them is unread, which is what keeps a lot number or a serial whose
# last part happens to be four figures from reading as a date.
LAYOUT_FIRST_YEAR = 1800
LAYOUT_LAST_YEAR = 2299

# THE MOST FIGURES A LAYOUT'S FRACTION `{F}` READS: nanoseconds, the finest
# any export of the reach audit wrote. Contract LY3 holds a description's
# `subsecond_digits` to it (the Codex review of landing R2a, item 7).
LAYOUT_FRACTION_FIGURES = 9

# THE CENTURY OF A TWO-FIGURE YEAR (question Q5). `{YY}` reads 69 to 99 as
# the 1900s and 00 to 68 as the 2000s, the POSIX window every two-figure
# member reads; a column the person answered about reads in the window
# whose first year they chose, written `{YY1930}` and so on. The default is
# no declaration at all, so it has no field of its own beyond `{YY}`.
CENTURY_DEFAULT_FIRST_YEAR = 1969
CENTURY_WINDOW_YEARS = (1900, 1930, 1940)
_LAYOUT_YEAR_WINDOWS = {
    "YY": CENTURY_DEFAULT_FIRST_YEAR,
    "YY1900": 1900,
    "YY1930": 1930,
    "YY1940": 1940,
}

# THE MONTH NAMES, BY SET AND CASE. The standard abbreviations and the full
# names are the ones `month_of_name` reads; the CLDR sets are what Java and
# JavaScript write for English locales -- en-GB abbreviates
# September as `Sept`, en-AU writes `June`, `July` and `Sept` -- and a
# column written in one of them reads under that set's own field, written
# back word for word.
_LAYOUT_MONTH_SETS = (
    ("", ("jan", "feb", "mar", "apr", "may", "jun",
          "jul", "aug", "sep", "oct", "nov", "dec")),
    ("TH", ("january", "february", "march", "april", "may", "june",
            "july", "august", "september", "october", "november",
            "december")),
    ("GB", ("jan", "feb", "mar", "apr", "may", "jun",
            "jul", "aug", "sept", "oct", "nov", "dec")),
    ("AU", ("jan", "feb", "mar", "apr", "may", "june",
            "july", "aug", "sept", "oct", "nov", "dec")),
)
_LAYOUT_WEEKDAY_SETS = (
    ("", ("mon", "tue", "wed", "thu", "fri", "sat", "sun")),
    ("TH", ("monday", "tuesday", "wednesday", "thursday", "friday",
            "saturday", "sunday")),
)


def _layout_cased(word: str, case: str) -> str:
    """One lower-case word in one of the three cases a field fixes."""
    if not isinstance(word, str):
        raise TypeError(_NOT_TEXT)
    if case == "upper":
        return word.upper()
    if case == "title":
        return f"{word[0:1].upper()}{word[1:]}"
    return word


def _layout_name_fields(
    sets: "tuple[tuple[str, tuple[str, ...]], ...]",
    stems: "dict[str, tuple[str, str, str]]",
) -> "dict[str, dict[str, int]]":
    """Every name field of one family, with the words each reads (built once).

    A field is named by its set and its case: for months `MON`, `Mon` and
    `mon` are the standard abbreviations in upper, title and lower case,
    `MONTH`, `Month` and `month` the full names, and `MONGB` and `MONAU`
    with their cases the CLDR sets; for weekdays `DY` and `DAY` likewise.
    ``stems`` gives each set's three names, upper, title and lower.
    """
    fields: "dict[str, dict[str, int]]" = {}
    for suffix, words in sets:
        names = stems[suffix]
        position = 0
        for case in ("upper", "title", "lower"):
            table: "dict[str, int]" = {}
            place = 0
            for word in words:
                place = place + 1
                table[_layout_cased(word, case)] = place
            fields[names[position]] = table
            position = position + 1
    return fields


_LAYOUT_MONTH_STEMS = {
    "": ("MON", "Mon", "mon"),
    "TH": ("MONTH", "Month", "month"),
    "GB": ("MONGB", "MonGB", "monGB"),
    "AU": ("MONAU", "MonAU", "monAU"),
}
_LAYOUT_WEEKDAY_STEMS = {
    "": ("DY", "Dy", "dy"),
    "TH": ("DAY", "Day", "day"),
}


_LAYOUT_MONTH_FIELDS = _layout_name_fields(_LAYOUT_MONTH_SETS, _LAYOUT_MONTH_STEMS)
_LAYOUT_WEEKDAY_FIELDS = _layout_name_fields(_LAYOUT_WEEKDAY_SETS, _LAYOUT_WEEKDAY_STEMS)
# The rank a month field's set takes on a tie (`layout_order_key`): the
# standard words first, then the CLDR sets, so a column whose months are
# written alike in every set keeps the commonest spelling.
_LAYOUT_SET_RANK = {"": 0, "GB": 1, "AU": 2}

# THE OFFSET FIELDS. A zulu field reads only `Z` (written as the field
# names it); `+HH` reads whole hours only. A trailing `?` makes the offset
# one some cells omit (the R2 design skeptic, M2): such a cell reads with no
# offset, counted under `utc_offsets`' own `(none)` member.
_LAYOUT_ZULU_FIELDS = ("Z", "z", "UTC", "GMT")
_LAYOUT_SIGNED_FIELDS = ("+HH:MM", "+HHMM", "+HH")
# THE ZONE WORDS (lane TR, plan P4-D473). A stamp followed by one space and
# a zone word of this closed list is read with the offset the word names --
# `2024-10-29 09:28:34 EDT` as `-04:00` -- and its twin writes the word for
# the offset it writes, so a column's EDT and EST are its two offsets. Each
# field is one family, its standard word first: the word follows the offset
# within the family, and a column mixing families reads under none. Only
# words with one meaning in North American and European exports are here;
# `IST` and `BST` (two meanings each) are never read, and `UTC` and `GMT`
# keep their own fields. No zone database: the words and offsets are this
# table.
_LAYOUT_ZONE_FIELDS: "dict[str, tuple[tuple[str, str], ...]]" = {
    "EST/EDT": (("EST", "-05:00"), ("EDT", "-04:00")),
    "CST/CDT": (("CST", "-06:00"), ("CDT", "-05:00")),
    "MST/MDT": (("MST", "-07:00"), ("MDT", "-06:00")),
    "PST/PDT": (("PST", "-08:00"), ("PDT", "-07:00")),
    "AKST/AKDT": (("AKST", "-09:00"), ("AKDT", "-08:00")),
    "HST": (("HST", "-10:00"),),
    "WET/WEST": (("WET", "+00:00"), ("WEST", "+01:00")),
    "CET/CEST": (("CET", "+01:00"), ("CEST", "+02:00")),
    "EET/EEST": (("EET", "+02:00"), ("EEST", "+03:00")),
}
_LAYOUT_ZONE_WORDS = {
    word: family
    for family in _LAYOUT_ZONE_FIELDS
    for word, _offset in _LAYOUT_ZONE_FIELDS[family]
}
_LAYOUT_OFFSET_FIELDS = (
    _LAYOUT_ZULU_FIELDS + _LAYOUT_SIGNED_FIELDS + tuple(_LAYOUT_ZONE_FIELDS)
)


def _zone_offset(family: str, word: str) -> str:
    """The offset one zone word of a family names, or `''` where the family names no such word."""
    for named, offset in _LAYOUT_ZONE_FIELDS[family]:
        if named == word:
            return offset
    return ""


def _zone_word(family: str, offset: str) -> str:
    """The word a family writes for one offset, or `''` where it names none."""
    for word, named in _LAYOUT_ZONE_FIELDS[family]:
        if named == offset:
            return word
    return ""


def zone_words() -> "tuple[str, ...]":
    """Every zone word a layout reads after a stamp (plan P4-D473), in table order."""
    return tuple(_LAYOUT_ZONE_WORDS)


def _layout_sample_offset(field: str) -> str:
    """The offset a layout's sample cell wears: `Z` on a zulu field, a zone field's standard word's, else `+01:00`."""
    if field in _LAYOUT_ZULU_FIELDS:
        return "Z"
    if field in _LAYOUT_ZONE_FIELDS:
        return _LAYOUT_ZONE_FIELDS[field][0][1]
    return "+01:00"


def zone_family_of(word: str) -> str:
    """The family of the closed list a zone word belongs to (`EST/EDT` for `EDT`), or `''` (plan P4-D473)."""
    if not isinstance(word, str):
        raise TypeError(_NOT_TEXT)
    if word in _LAYOUT_ZONE_WORDS:
        return _LAYOUT_ZONE_WORDS[word]
    return ""


def zone_family_offsets(field: str) -> "tuple[str, ...]":
    """Each offset a zone family's words name, its standard word's first, or `()` for any other field (plan P4-D473)."""
    if not isinstance(field, str):
        raise TypeError(_NOT_TEXT)
    if field in _LAYOUT_ZONE_FIELDS:
        return tuple(offset for _word, offset in _LAYOUT_ZONE_FIELDS[field])
    return ()


def zone_family_word(field: str, offset: str) -> str:
    """The word a zone family writes for one offset (`EDT` for `-04:00` in `EST/EDT`), or `''` where the field is no zone family or names no word for it (plan P4-D473)."""
    if not isinstance(field, str) or not isinstance(offset, str):
        raise TypeError(_NOT_TEXT)
    if field in _LAYOUT_ZONE_FIELDS:
        return _zone_word(field, offset)
    return ""

# The fixed-width numeric fields, by width, and the flexible ones.
_LAYOUT_FIXED_FIELDS = {
    "YYYY": 4, "YY": 2, "YY1900": 2, "YY1930": 2, "YY1940": 2,
    "MM": 2, "DD": 2, "HH": 2, "hh": 2, "MI": 2, "SS": 2,
    # -- 3b.R2c (P4-D383): the day of the year, an ask-first field.
    "DDD": 3,
}
_LAYOUT_FLEXIBLE_FIELDS = ("M", "D")
_LAYOUT_SPACED_FIELDS = ("_D", "_H", "_h")
_LAYOUT_CLOCK_FIELDS = ("HH", "MI", "SS", "F")

# THE HOURS OF THE CLOCK HALF (landing R2b), on T1's semantics (plan
# P4-D370). `HH` is two figures on the 24-hour clock; `H` is one figure
# below ten and two from ten, never a padded `09`, so a cell read under
# it is written back exactly; `_H` pads one figure with a space, as SQL
# Server's style 100 does. `hh`, `h` and `_h` are the same three widths
# on the 12-hour dial, 1 to 12: with a marker they read the marker's half
# of the day (`12:30 AM` is 00:30, `12:30 PM` 12:30), and with none they
# are T1's DECLARED face (`--twelve-hour`), where 12 is the top of the
# dial and `12:15` is 00:15. The producer makes the unmarked 12-hour
# fields only for a column the person declared, as it makes `{YY1930}`
# only for a century they chose.
_LAYOUT_TWENTY_FOUR_HOURS = ("HH", "H", "_H")
_LAYOUT_TWELVE_HOURS = ("hh", "h", "_h")
_LAYOUT_HOUR_FIELDS = _LAYOUT_TWENTY_FOUR_HOURS + _LAYOUT_TWELVE_HOURS
# Each 24-hour field's 12-hour twin, the same width on the dial.
_LAYOUT_ON_THE_DIAL = {"HH": "hh", "H": "h", "_H": "_h"}

# THE MARKERS OF THE HALF OF THE DAY (landing R2b): each field reads its
# morning word and its afternoon word, in its own case and points, and
# writes the one its instant's half takes -- T1's four pairs.
_LAYOUT_MERIDIEMS = {
    "AM": ("AM", "PM"),
    "am": ("am", "pm"),
    "A.M.": ("A.M.", "P.M."),
    "a.m.": ("a.m.", "p.m."),
}

# THE NARROW NO-BREAK SPACE, a literal only directly before a marker: what
# JavaScript's `toLocaleString` writes in its recent releases between `2:05:00` and
# `PM`, and nowhere else in a date.
LAYOUT_NARROW_SPACE = " "

# THE LITERALS, a closed set: the marks a date or a clock is written with,
# the space, the ISO joint letter in either case, and the narrow no-break
# space before a marker.
_LAYOUT_LITERALS = ("-", "/", ".", ",", ":", " ", "T", "t", LAYOUT_NARROW_SPACE)

# The joints between a date and its clock, in the order they are tried.
_LAYOUT_JOINTS = (" ", "T", "t", ":", "-", ", ", "  ")


def _layout_field_known(name: str) -> bool:
    """Whether one field name is in the closed field table."""
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    bare = name
    if name[len(name) - 1 : len(name)] == "?":
        bare = name[0 : len(name) - 1]
        return bare in _LAYOUT_OFFSET_FIELDS
    return (
        bare in _LAYOUT_FIXED_FIELDS
        or bare in _LAYOUT_FLEXIBLE_FIELDS
        or bare in _LAYOUT_SPACED_FIELDS
        or bare == "F"
        or bare in _LAYOUT_HOUR_FIELDS
        or bare in _LAYOUT_MERIDIEMS
        or bare in _LAYOUT_MONTH_FIELDS
        or bare in _LAYOUT_WEEKDAY_FIELDS
        or bare in _LAYOUT_OFFSET_FIELDS
    )


def compiled_layout(text: str) -> "tuple[tuple[str, str], ...] | None":
    """One layout text as its items, `("f", field)` or `("l", literal)`, or None.

    None for a text over `LAYOUT_TEXT_LIMIT` characters, an unbalanced or
    empty brace, a field outside the closed table, a literal outside the
    closed set, two fields of one kind (a second year, month, day, weekday
    or offset), a clock field before any date field, an optional offset
    that is not the last item, a marker with no 12-hour hour beside it, and
    a narrow no-break space anywhere but directly before a marker (landing
    R2b). This is the shape half of rule LY1;
    `is_layout_format` adds the other half, that the grammar's own
    productions make it.

    Guarantees: accepts text; returns the items or None. Determinism: a
    function of the text. Raises TypeError for anything that is not text.
    No I/O of any kind.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    if not text or len(text) > LAYOUT_TEXT_LIMIT:
        return None
    items: "list[tuple[str, str]]" = []
    kinds: "dict[str, int]" = {}
    place = 0
    size = len(text)
    while place < size:
        character = text[place]
        if character == "{":
            end = place + 1
            while end < size and text[end] != "}":
                end = end + 1
            if end >= size:
                return None
            name = text[place + 1 : end]
            if not name or "{" in name:
                return None
            if not _layout_field_known(name):
                return None
            kind = _layout_field_kind(name)
            if kind in kinds:
                return None
            kinds[kind] = 1
            items += [("f", name)]
            place = end + 1
            continue
        if character not in _LAYOUT_LITERALS:
            return None
        items += [("l", character)]
        place = place + 1
    # -- 3b.R2c (P4-D383): a day of the year stands for both month and day.
    if "yearday" in kinds and ("month" in kinds or "day" in kinds):
        return None
    if "yearday" in kinds and ("hour" in kinds or "weekday" in kinds):
        return None
    if "year" not in kinds or (
        ("month" not in kinds or "day" not in kinds) and "yearday" not in kinds
    ):
        return None
    if "minute" in kinds and "hour" not in kinds:
        return None
    if "second" in kinds and "minute" not in kinds:
        return None
    if "fraction" in kinds and "second" not in kinds:
        return None
    # -- 3b.R2b (P4-D383): a marker stands only beside a 12-hour hour, and
    # the narrow no-break space only directly before a marker.
    if "meridiem" in kinds:
        twelve = False
        for kind_of, name in items:
            if kind_of == "f" and name in _LAYOUT_TWELVE_HOURS:
                twelve = True
        if not twelve:
            return None
    place = 0
    for kind_of, name in items:
        if kind_of == "l" and name == LAYOUT_NARROW_SPACE:
            following = items[place + 1] if place + 1 < len(items) else ("", "")
            if following[0] != "f" or following[1] not in _LAYOUT_MERIDIEMS:
                return None
        place = place + 1
    last = len(items) - 1
    index = 0
    for kind_of, name in items:
        if kind_of == "f" and name[len(name) - 1 : len(name)] == "?":
            if index != last:
                return None
        index = index + 1
    return tuple(items)


def _layout_field_kind(name: str) -> str:
    """Which part of an instant one field names: year, month, day, ..."""
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    bare = name
    if name[len(name) - 1 : len(name)] == "?":
        bare = name[0 : len(name) - 1]
    if bare in _LAYOUT_YEAR_WINDOWS or bare == "YYYY":
        return "year"
    if bare in ("MM", "M") or bare in _LAYOUT_MONTH_FIELDS:
        return "month"
    if bare in ("DD", "D", "_D"):
        return "day"
    # -- 3b.R2c (P4-D383)
    if bare == "DDD":
        return "yearday"
    if bare in _LAYOUT_WEEKDAY_FIELDS:
        return "weekday"
    if bare in _LAYOUT_HOUR_FIELDS:
        return "hour"
    if bare in _LAYOUT_MERIDIEMS:
        return "meridiem"
    if bare == "MI":
        return "minute"
    if bare == "SS":
        return "second"
    if bare == "F":
        return "fraction"
    return "offset"


def _layout_digits(text: str, start: int, least: int, most: int) -> int:
    """Where a run of ``least`` to ``most`` ASCII digits from ``start`` ends, or -1."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    end = start
    size = len(text)
    while end < size and end - start < most and "0" <= text[end] <= "9":
        end = end + 1
    if end - start < least:
        return -1
    return end


def _layout_letters(text: str, start: int) -> int:
    """Where a run of ASCII letters from ``start`` ends."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    end = start
    size = len(text)
    while end < size and (
        "a" <= text[end] <= "z" or "A" <= text[end] <= "Z"
    ):
        end = end + 1
    return end


def _layout_tail(items: "tuple[tuple[str, str], ...]") -> int:
    """Where a layout's optional offset begins, with the literals before it.

    The length of the items where the last field is not optional, so a cell
    may end there only where an optional offset follows.
    """
    size = len(items)
    if not size:
        return size
    kind, name = items[size - 1]
    if kind != "f" or name[len(name) - 1 : len(name)] != "?":
        return size
    start = size - 1
    while start > 0 and items[start - 1][0] == "l":
        start = start - 1
    return start


# THE LAYOUTS THAT STAND IN FOR A TWO-FIGURE MEMBER, AND SET SPACES ASIDE
# AS IT DOES (skeptic 1 of landing R2a, item 1). A column whose century the
# person declared (question Q5, `--century`) is read by the layout alone,
# in that window, since the four two-figure members read the POSIX window
# only; and every member reads a cell with its surrounding whitespace set
# aside (`parse_datetime`'s `text.strip()`). So where the layout stands in
# for one -- three fields on `/`, or padded on `.`, the year last and read
# in a declared window -- it sets that whitespace aside too, and the answer
# reads every cell the member read: 1,000 `MM/DD/YY` births, 3 per cent with
# a trailing space, answered 1930, fell to 970 read, under the line, and the
# column became free text. Nowhere else: a layout no member reads trims
# nothing under every answer, so an answer changes the century and nothing
# else. Each shape is written here up to its year, which every declared
# window then completes (`{YY1900}`, `{YY1930}`, `{YY1940}`).
_LAYOUT_MEMBER_DATES = (
    "{M}/{D}/",
    "{D}/{M}/",
    "{MM}/{DD}/",
    "{DD}/{MM}/",
    "{MM}.{DD}.",
    "{DD}.{MM}.",
)


def _layouts_read_as_members() -> "dict[tuple[tuple[str, str], ...], int]":
    """The compiled items of every layout that reads a cell as a two-figure member does (built once)."""
    found: "dict[tuple[tuple[str, str], ...], int]" = {}
    for date in _LAYOUT_MEMBER_DATES:
        for first_year in CENTURY_WINDOW_YEARS:
            items = compiled_layout(f"{date}{{YY{first_year}}}")
            if items is not None:
                found[items] = 1
    return found


_LAYOUTS_READ_AS_MEMBERS = _layouts_read_as_members()


def layout_sets_spaces_aside(name: str) -> bool:
    """Whether a layout reads its cells with their surrounding whitespace set aside.

    True only for a layout standing in for a two-figure member in a
    declared century (`_LAYOUTS_READ_AS_MEMBERS`); every other layout reads
    a cell whole. Guarantees: accepts a format name or a bare layout text;
    returns a bool. Raises TypeError for anything that is not text. No I/O
    of any kind.
    """
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    items = layout_items(name)
    return items is not None and items in _LAYOUTS_READ_AS_MEMBERS


def layout_reading(
    text: str, items: "tuple[tuple[str, str], ...]"
) -> "tuple[str, str, tuple[str, ...], str] | None":
    """One cell read under one compiled layout, or None.

    Returns the canonical instant -- `YYYY-MM-DD`, or `YYYY-MM-DD HH:MM:SS`
    where the layout writes a clock -- the offset in ISO's own spelling
    (`''`, `Z` or a signed `+HH:MM`), what each FLEXIBLE field showed in
    layout order (`p` written padded, `u` written in one figure, `''` two
    figures either way), and the fraction's figures as written. NOTHING IS
    TRIMMED: a cell is read whole or not at all -- but by a layout standing
    in for a two-figure member in a declared century, which sets the
    cell's surrounding whitespace aside as that member does
    (`_LAYOUTS_READ_AS_MEMBERS`). The calendar is checked, a
    four-figure year outside `LAYOUT_FIRST_YEAR` to `LAYOUT_LAST_YEAR` is
    unread, a weekday must be the date's own, an hour runs 0 to 23 -- 1 to
    12 on the dial, where a marker names its half of the day and no marker
    is T1's declared face, 12 the hour before one (landing R2b) -- a minute
    or second 0 to 59, and an offset is at most 14 hours.

    Guarantees: accepts a cell and the items `compiled_layout` made;
    returns the reading or None. Determinism: a function of the two. Raises
    TypeError for a cell that is not text. No I/O of any kind.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    if len(items) == 5 and items in _LAYOUTS_READ_AS_MEMBERS:
        text = text.strip()
    size = len(text)
    tail = _layout_tail(items)
    at = 0
    year = -1
    month = -1
    day = -1
    weekday = -1
    hour = -1
    minute = -1
    second = 0
    fraction = ""
    offset = ""
    yearday = -1
    shows: "list[str]" = []
    # -- 3b.R2b (P4-D383): the hour's dial and the half of the day its
    # marker names, `''` where no marker is written.
    twelve = False
    half = ""
    index = 0
    for kind, name in items:
        if index == tail and at == size:
            break
        index = index + 1
        if kind == "l":
            if at >= size or text[at] != name:
                return None
            at = at + 1
            continue
        if name in _LAYOUT_FIXED_FIELDS:
            width = _LAYOUT_FIXED_FIELDS[name]
            end = at + width
            if end > size:
                return None
            value = 0
            while at < end:
                figure = text[at]
                if figure < "0" or figure > "9":
                    return None
                value = value * 10 + (ord(figure) - 48)
                at = at + 1
            if name == "YYYY":
                year = value
            elif name in _LAYOUT_YEAR_WINDOWS:
                first = _LAYOUT_YEAR_WINDOWS[name]
                year = (first // 100) * 100 + value
                if year < first:
                    year = year + 100
            elif name == "MM":
                month = value
            elif name == "DD":
                day = value
            elif name == "DDD":
                # -- 3b.R2c (P4-D383): the day of the year, 001 to 366.
                yearday = value
            elif name == "HH":
                hour = value
            elif name == "hh":
                hour = value
                twelve = True
            elif name == "MI":
                minute = value
            else:
                second = value
            continue
        if name == "M" or name == "D":
            end = _layout_digits(text, at, 1, 2)
            if end < 0:
                return None
            written = text[at:end]
            value = int(written)
            if len(written) == 1:
                shows += ["u"]
            elif written[0] == "0":
                shows += ["p"]
            else:
                shows += [""]
            at = end
            if name == "M":
                month = value
            else:
                day = value
            continue
        if name == "H" or name == "h":
            # -- 3b.R2b: one figure below ten, two from ten, never `09`.
            end = _layout_digits(text, at, 1, 2)
            if end < 0 or (end - at == 2 and text[at] == "0"):
                return None
            hour = int(text[at:end])
            twelve = name == "h"
            at = end
            continue
        if name == "_H" or name == "_h":
            # -- 3b.R2b: two places, one figure below ten after a space.
            if at + 2 > size:
                return None
            first_figure = text[at]
            second_figure = text[at + 1]
            if second_figure < "0" or second_figure > "9":
                return None
            if first_figure == " ":
                hour = ord(second_figure) - 48
            elif "1" <= first_figure <= "9":
                hour = (ord(first_figure) - 48) * 10 + ord(second_figure) - 48
            else:
                return None
            twelve = name == "_h"
            at = at + 2
            continue
        if name in _LAYOUT_MERIDIEMS:
            # -- 3b.R2b: the marker's morning or afternoon word, exactly.
            morning, evening = _LAYOUT_MERIDIEMS[name]
            if text[at : at + len(morning)] == morning:
                half = "am"
                at = at + len(morning)
            elif text[at : at + len(evening)] == evening:
                half = "pm"
                at = at + len(evening)
            else:
                return None
            continue
        if name == "_D":
            if at + 2 > size:
                return None
            first_figure = text[at]
            second_figure = text[at + 1]
            if second_figure < "0" or second_figure > "9":
                return None
            if first_figure == " ":
                day = ord(second_figure) - 48
            elif "1" <= first_figure <= "9":
                day = (ord(first_figure) - 48) * 10 + ord(second_figure) - 48
            else:
                return None
            at = at + 2
            continue
        if name == "F":
            end = _layout_digits(text, at, 1, LAYOUT_FRACTION_FIGURES)
            if end < 0:
                return None
            fraction = text[at:end]
            at = end
            continue
        if name in _LAYOUT_MONTH_FIELDS:
            end = _layout_letters(text, at)
            word = text[at:end]
            table = _LAYOUT_MONTH_FIELDS[name]
            if word not in table:
                return None
            month = table[word]
            at = end
            continue
        if name in _LAYOUT_WEEKDAY_FIELDS:
            end = _layout_letters(text, at)
            word = text[at:end]
            table = _LAYOUT_WEEKDAY_FIELDS[name]
            if word not in table:
                return None
            weekday = table[word] - 1
            at = end
            continue
        # An offset field, optional or not.
        bare = name
        if name[len(name) - 1 : len(name)] == "?":
            bare = name[0 : len(name) - 1]
        # -- lane TR (P4-D473): a zone word, read with the offset it names.
        if bare in _LAYOUT_ZONE_FIELDS:
            end = _layout_letters(text, at)
            offset = _zone_offset(bare, text[at:end])
            if not offset:
                return None
            at = end
            continue
        if bare in _LAYOUT_ZULU_FIELDS:
            end = at + len(bare)
            if text[at:end] != bare:
                return None
            offset = "Z"
            at = end
            continue
        if at >= size or (text[at] != "+" and text[at] != "-"):
            return None
        sign = text[at]
        hours_end = _layout_digits(text, at + 1, 2, 2)
        if hours_end < 0:
            return None
        hours = text[at + 1 : hours_end]
        minutes = "00"
        at = hours_end
        if bare == "+HH:MM":
            if at >= size or text[at] != ":":
                return None
            at = at + 1
        if bare != "+HH":
            minutes_end = _layout_digits(text, at, 2, 2)
            if minutes_end < 0:
                return None
            minutes = text[at:minutes_end]
            at = minutes_end
        if int(hours) > 14 or int(minutes) > 59:
            return None
        if int(hours) == 14 and minutes != "00":
            return None
        offset = f"{sign}{hours}:{minutes}"
    if at != size:
        return None
    if year < LAYOUT_FIRST_YEAR or year > LAYOUT_LAST_YEAR:
        return None
    if yearday >= 0:
        # -- 3b.R2c (P4-D383): an ordinal day names its month and day.
        if yearday < 1 or yearday > days_from_civil(year + 1, 1, 1) - days_from_civil(year, 1, 1):
            return None
        _year, month, day = civil_from_days(days_from_civil(year, 1, 1) + yearday - 1)
    if not valid_date(year, month, day):
        return None
    if weekday >= 0 and (days_from_civil(year, month, day) + 3) % 7 != weekday:
        return None
    canonical = f"{year:04d}-{month:02d}-{day:02d}"
    if twelve:
        # -- 3b.R2b: on the dial, 1 to 12; a marker's afternoon adds
        # twelve, and the top of the dial is the hour before one.
        if hour < 1 or hour > 12:
            return None
        hour = hour % 12 + (12 if half == "pm" else 0)
    if hour >= 0:
        if hour > 23 or minute < 0 or minute > 59 or second > 59:
            return None
        canonical = f"{canonical} {hour:02d}:{minute:02d}:{second:02d}"
    return canonical, offset, tuple(shows), fraction


def layout_cell(
    items: "tuple[tuple[str, str], ...]",
    canonical: str,
    offset: str = "",
    widths: "tuple[bool, ...]" = (),
    figures: int = 0,
) -> str:
    """One instant written under one compiled layout: `layout_reading` reversed.

    THE TWIN'S CELL, WRITTEN AS ITS SOURCE WROTE IT. Every field comes from
    the canonical instant -- an hour on the dial as its top, 12, and the
    marker of its half of the day (landing R2b); a flexible field is written padded where its
    entry in ``widths`` (layout order) is true or missing, and in as few
    figures as it takes otherwise; the fraction is ``figures`` zeros, as
    every member writes it until its own census is published; and the
    offset is written in the field's own spelling -- `+0100`, `+01`, `Z`,
    ` UTC`. An optional offset with no offset to write is written with
    nothing, not even the literals before it; a field that must write one
    and is handed none writes the shared clock's own, `+00:00` in its
    spelling or its zulu word.

    Guarantees: accepts compiled items and a canonical instant the layout
    can show; returns the cell, which `layout_reading` reads back as that
    instant, that offset and those widths. Determinism: a function of the
    arguments. Raises TypeError for a canonical text that is not text. No
    I/O of any kind.
    """
    if not isinstance(canonical, str):
        raise TypeError(_NOT_TEXT)
    if not isinstance(offset, str):
        raise TypeError(_NOT_TEXT)
    year = int(canonical[0:4])
    month = int(canonical[5:7])
    day = int(canonical[8:10])
    hour = 0
    minute = 0
    second = 0
    if len(canonical) >= 19:
        hour = int(canonical[11:13])
        minute = int(canonical[14:16])
        second = int(canonical[17:19])
    tail = _layout_tail(items)
    if tail < len(items) and not offset:
        items = items[0:tail]
    shared = offset if offset else "+00:00"
    written = ""
    flexible = 0
    for kind, name in items:
        if kind == "l":
            written = f"{written}{name}"
            continue
        bare = name
        if name[len(name) - 1 : len(name)] == "?":
            bare = name[0 : len(name) - 1]
        if bare == "YYYY":
            written = f"{written}{year:04d}"
        elif bare in _LAYOUT_YEAR_WINDOWS:
            written = f"{written}{year % 100:02d}"
        elif bare == "MM":
            written = f"{written}{month:02d}"
        elif bare == "DD":
            written = f"{written}{day:02d}"
        elif bare == "DDD":
            # -- 3b.R2c (P4-D383): the day of the year, three figures.
            ordinal = days_from_civil(year, month, day) - days_from_civil(year, 1, 1) + 1
            written = f"{written}{ordinal:03d}"
        elif bare == "M" or bare == "D":
            value = month if bare == "M" else day
            padded = True
            if flexible < len(widths):
                padded = widths[flexible]
            flexible = flexible + 1
            if padded or value >= 10:
                written = f"{written}{value:02d}"
            else:
                written = f"{written}{value}"
        elif bare == "_D":
            written = f"{written}{day:>2d}"
        elif bare == "HH":
            written = f"{written}{hour:02d}"
        elif bare in _LAYOUT_HOUR_FIELDS:
            # -- 3b.R2b: the other widths, and the dial, whose top is 12.
            shown = hour
            if bare in _LAYOUT_TWELVE_HOURS:
                shown = hour % 12 if hour % 12 else 12
            if bare == "hh":
                written = f"{written}{shown:02d}"
            elif bare == "H" or bare == "h":
                written = f"{written}{shown}"
            else:
                written = f"{written}{shown:>2d}"
        elif bare in _LAYOUT_MERIDIEMS:
            morning, evening = _LAYOUT_MERIDIEMS[bare]
            written = f"{written}{morning if hour < 12 else evening}"
        elif bare == "MI":
            written = f"{written}{minute:02d}"
        elif bare == "SS":
            written = f"{written}{second:02d}"
        elif bare == "F":
            written = f"{written}{'0' * figures}"
        elif bare in _LAYOUT_MONTH_FIELDS:
            written = f"{written}{_layout_word(_LAYOUT_MONTH_FIELDS[bare], month)}"
        elif bare in _LAYOUT_WEEKDAY_FIELDS:
            place = (days_from_civil(year, month, day) + 3) % 7 + 1
            written = f"{written}{_layout_word(_LAYOUT_WEEKDAY_FIELDS[bare], place)}"
        elif bare in _LAYOUT_ZULU_FIELDS:
            written = f"{written}{bare}"
        elif bare in _LAYOUT_ZONE_FIELDS:
            # -- lane TR (P4-D473): the family's word for the offset; an
            # offset the family names no word for, which rule LY4 keeps out
            # of every loaded description, writes its standard word.
            word = _zone_word(bare, shared[0:6])
            written = f"{written}{word or _LAYOUT_ZONE_FIELDS[bare][0][0]}"
        elif bare == "+HH:MM":
            written = f"{written}{shared[0:6]}"
        elif bare == "+HHMM":
            written = f"{written}{shared[0:3]}{shared[4:6]}"
        else:
            written = f"{written}{shared[0:3]}"
    return written


def _layout_word(table: "dict[str, int]", place: int) -> str:
    """The word a name field writes for one month or weekday."""
    for word in table:
        if table[word] == place:
            return f"{word}"
    return ""


# -- the productions: every layout ONE cell can be read under ------------


def _layout_tokens(text: str) -> "list[tuple[str, str]] | None":
    """A cell as runs: `d` digits, `a` letters, `s` one literal mark; or None.

    None for a cell holding any character outside the closed sets, which is
    what makes most text of other kinds cost nothing here.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    runs: "list[tuple[str, str]]" = []
    place = 0
    size = len(text)
    while place < size:
        character = text[place]
        if "0" <= character <= "9":
            end = _layout_digits(text, place, 1, size)
            runs += [("d", text[place:end])]
            place = end
            continue
        if "a" <= character <= "z" or "A" <= character <= "Z":
            end = _layout_letters(text, place)
            runs += [("a", text[place:end])]
            place = end
            continue
        if character in "-/.,: +" or character == LAYOUT_NARROW_SPACE:
            runs += [("s", character)]
            place = place + 1
            continue
        return None
    return runs


def _run(runs: "list[tuple[str, str]]", place: int) -> "tuple[str, str]":
    """One run, or an empty one past either end."""
    if 0 <= place < len(runs):
        return runs[place]
    return "", ""


def _figures(runs: "list[tuple[str, str]]", place: int, sizes: "tuple[int, ...]") -> bool:
    """Whether a run is digits of one of these lengths."""
    kind, text = _run(runs, place)
    return kind == "d" and len(text) in sizes


def _mark(runs: "list[tuple[str, str]]", place: int, marks: str) -> bool:
    """Whether a run is one of these marks."""
    kind, text = _run(runs, place)
    return kind == "s" and len(text) == 1 and text in marks


def _names_of(word: str, fields: "dict[str, dict[str, int]]") -> "list[str]":
    """Every name field of one family that reads this word."""
    if not isinstance(word, str):
        raise TypeError(_NOT_TEXT)
    found: "list[str]" = []
    for name in fields:
        if word in fields[name]:
            found += [name]
    return found


def _layout_date_core(
    runs: "list[tuple[str, str]]", place: int
) -> "list[tuple[str, int, bool]]":
    """Every date production starting at one run: (text, next run, clock inside)."""
    found: "list[tuple[str, int, bool]]" = []
    kind, first = _run(runs, place)
    if kind == "d":
        size = len(first)
        # THREE FIELDS OF FIGURES ON ONE MARK, the same mark twice.
        if (
            _mark(runs, place + 1, "-/.")
            and _figures(runs, place + 2, (1, 2))
            and _run(runs, place + 3) == _run(runs, place + 1)
            and _figures(runs, place + 4, (1, 2, 4))
        ):
            mark = runs[place + 1][1]
            middle = len(runs[place + 2][1])
            last = len(runs[place + 4][1])
            after = place + 5
            # A cell whose two fields are both two figures is read PADDED
            # as well as flexible, and the padded layout is preferred on a
            # tie (`layout_order_key`): a column every cell of which pads
            # its fields says so in its layout and needs no width census.
            padded = middle == 2 and (size == 2 or last == 2)
            if size == 4 and last in (1, 2):
                # Year first on dots is read padded only: `2023.5.17` is
                # how a calendar version is written.
                if padded:
                    found += [(f"{{YYYY}}{mark}{{MM}}{mark}{{DD}}", after, False)]
                if mark != ".":
                    found += [(f"{{YYYY}}{mark}{{M}}{mark}{{D}}", after, False)]
            elif size in (1, 2) and last in (2, 4):
                year = "YYYY" if last == 4 else "YY"
                # C6-22 for two figures: on dots only padded, since `1.2.24`
                # is a version. With four, an unpadded dotted date is how
                # de-DE and Finnish write the day (skeptic M3), read in the
                # year band and preferred padded on a tie.
                if padded:
                    found += [(f"{{MM}}{mark}{{DD}}{mark}{{{year}}}", after, False)]
                    found += [(f"{{DD}}{mark}{{MM}}{mark}{{{year}}}", after, False)]
                if mark != "." or last == 4:
                    found += [(f"{{M}}{mark}{{D}}{mark}{{{year}}}", after, False)]
                    found += [(f"{{D}}{mark}{{M}}{mark}{{{year}}}", after, False)]
        # A RUN OF FIGURES WITH NO MARK: a date, and HL7's timestamps.
        if size == 8:
            found += [("{YYYY}{MM}{DD}", place + 1, False)]
        if size == 12:
            found += [("{YYYY}{MM}{DD}{HH}{MI}", place + 1, True)]
        if size == 14:
            found += [("{YYYY}{MM}{DD}{HH}{MI}{SS}", place + 1, True)]
        # A DAY, A MONTH NAME AND A YEAR, with no mark (SAS, Stata) or one.
        # A two-figure day is read padded AND flexible, as every other
        # production reads one (the Codex review of landing R2a, item 1):
        # `{D}{MON}{YYYY}` reads `17MAR2023` too, so a column cycling
        # `1MAR2023` to `28MAR2023` was offered it only by a one-figure
        # day, and LY1, which writes its sample on the 17th, refused it.
        if size in (1, 2):
            second_kind, word = _run(runs, place + 1)
            if second_kind == "a" and _figures(runs, place + 2, (2, 4)):
                year = "YYYY" if len(runs[place + 2][1]) == 4 else "YY"
                for name in _names_of(word, _LAYOUT_MONTH_FIELDS):
                    for lead in ("DD", "D") if size == 2 else ("D",):
                        found += [(f"{{{lead}}}{{{name}}}{{{year}}}", place + 3, False)]
            if (
                _mark(runs, place + 1, "- ./")
                and _run(runs, place + 2)[0] == "a"
                and _run(runs, place + 3) == _run(runs, place + 1)
                and _figures(runs, place + 4, (2, 4))
            ):
                mark = runs[place + 1][1]
                year = "YYYY" if len(runs[place + 4][1]) == 4 else "YY"
                for name in _names_of(runs[place + 2][1], _LAYOUT_MONTH_FIELDS):
                    for lead in ("DD", "D") if size == 2 else ("D",):
                        found += [
                            (
                                f"{{{lead}}}{mark}{{{name}}}{mark}{{{year}}}",
                                place + 5,
                                False,
                            )
                        ]
        # A YEAR, A MONTH NAME AND A DAY.
        if (
            size == 4
            and _mark(runs, place + 1, "-/ ")
            and _run(runs, place + 2)[0] == "a"
            and _run(runs, place + 3) == _run(runs, place + 1)
            and _figures(runs, place + 4, (1, 2))
        ):
            mark = runs[place + 1][1]
            tail = ("DD", "D") if len(runs[place + 4][1]) == 2 else ("D",)
            for name in _names_of(runs[place + 2][1], _LAYOUT_MONTH_FIELDS):
                for lead in tail:
                    found += [
                        (f"{{YYYY}}{mark}{{{name}}}{mark}{{{lead}}}", place + 5, False)
                    ]
    if kind == "a":
        for name in _names_of(first, _LAYOUT_MONTH_FIELDS):
            # `Mar 17, 2023` and `Mar 17 2023`, and SQL Server's `Mar  1 2023`.
            if _mark(runs, place + 1, " ") and _figures(runs, place + 2, (1, 2)):
                after = place + 3
                comma = ""
                if _mark(runs, after, ","):
                    comma = ","
                    after = after + 1
                if _mark(runs, after, " ") and _figures(runs, after + 1, (2, 4)):
                    year = "YYYY" if len(runs[after + 1][1]) == 4 else "YY"
                    two = len(runs[place + 2][1]) == 2
                    for lead in ("DD", "D") if two else ("D",):
                        found += [
                            (
                                f"{{{name}}} {{{lead}}}{comma} {{{year}}}",
                                after + 2,
                                False,
                            )
                        ]
                    if len(runs[place + 2][1]) == 2 and not comma:
                        found += [(f"{{{name}}} {{_D}} {{{year}}}", after + 2, False)]
            # ...and a one-figure day padded with a space, before a year of
            # either width, as a two-figure `{_D}` stands before either
            # (the Codex review of landing R2a, item 1).
            if (
                _mark(runs, place + 1, " ")
                and _mark(runs, place + 2, " ")
                and _figures(runs, place + 3, (1,))
                and _mark(runs, place + 4, " ")
                and _figures(runs, place + 5, (2, 4))
            ):
                year = "YYYY" if len(runs[place + 5][1]) == 4 else "YY"
                found += [(f"{{{name}}} {{_D}} {{{year}}}", place + 6, False)]
            if (
                _mark(runs, place + 1, "-")
                and _figures(runs, place + 2, (1, 2))
                and _mark(runs, place + 3, "-")
                and _figures(runs, place + 4, (4,))
            ):
                for lead in ("DD", "D") if len(runs[place + 2][1]) == 2 else ("D",):
                    found += [(f"{{{name}}}-{{{lead}}}-{{YYYY}}", place + 5, False)]
    return found


def _layout_dates(runs: "list[tuple[str, str]]") -> "list[tuple[str, int, bool]]":
    """Every date production of a cell: the core, with or without a weekday lead."""
    found = _layout_date_core(runs, 0)
    kind, word = _run(runs, 0)
    if kind == "a":
        for name in _names_of(word, _LAYOUT_WEEKDAY_FIELDS):
            if _mark(runs, 1, ",") and _mark(runs, 2, " "):
                for text, after, timed in _layout_date_core(runs, 3):
                    found += [(f"{{{name}}}, {text}", after, timed)]
            elif _mark(runs, 1, " "):
                for text, after, timed in _layout_date_core(runs, 2):
                    found += [(f"{{{name}}} {text}", after, timed)]
    return found


def _layout_fractions(
    runs: "list[tuple[str, str]]", place: int
) -> "list[tuple[str, int]]":
    """No fraction, or one on `.` or `,`, or SQL Server's three figures on `:`."""
    found: "list[tuple[str, int]]" = [("", place)]
    if _mark(runs, place, ".,") and _figures(runs, place + 1, (1, 2, 3, 4, 5, 6, 7, 8, 9)):
        found += [(f"{runs[place][1]}{{F}}", place + 2)]
    if _mark(runs, place, ":") and _figures(runs, place + 1, (3,)):
        found += [(":{F}", place + 2)]
    return found


def _layout_hours(
    runs: "list[tuple[str, str]]", place: int
) -> "list[tuple[str, int]]":
    """Every hour field one run starts: (24-hour field, next run).

    Two figures are `HH`; and, unless the first is a nought, `H` and `_H`
    too, which write an hour from ten in two figures (landing R2b). One
    figure is `H`, and a space before one figure is `_H`.
    """
    found: "list[tuple[str, int]]" = []
    kind, text = _run(runs, place)
    if kind == "d" and len(text) == 2:
        found += [("HH", place + 1)]
        if text[0] != "0":
            found += [("H", place + 1), ("_H", place + 1)]
    if kind == "d" and len(text) == 1:
        found += [("H", place + 1)]
    if _mark(runs, place, " ") and _figures(runs, place + 1, (1,)):
        found += [("_H", place + 2)]
    return found


def _layout_markers(
    runs: "list[tuple[str, str]]", place: int
) -> "list[tuple[str, int]]":
    """A marker of the half of the day at one run, after no gap, a space or a narrow one.

    (`{AM}`-style text with its gap, next run) for each; none where the
    runs there are no marker (landing R2b). `a.m.` and `A.M.` are four
    runs, a letter, a point, a letter and a point.
    """
    found: "list[tuple[str, int]]" = []
    for gap in ("", " ", LAYOUT_NARROW_SPACE):
        at = place
        if gap:
            if not _mark(runs, at, gap):
                continue
            at = at + 1
        kind, word = _run(runs, at)
        if kind != "a":
            continue
        for name in _LAYOUT_MERIDIEMS:
            morning, evening = _LAYOUT_MERIDIEMS[name]
            if "." not in name:
                if word == morning or word == evening:
                    found += [(f"{gap}{{{name}}}", at + 1)]
                continue
            if (
                (word == morning[0:1] or word == evening[0:1])
                and _mark(runs, at + 1, ".")
                and _run(runs, at + 2) == ("a", morning[2:3])
                and _mark(runs, at + 3, ".")
            ):
                found += [(f"{gap}{{{name}}}", at + 4)]
    return found


def _layout_clocks(
    runs: "list[tuple[str, str]]", place: int, joint: str
) -> "list[tuple[str, int]]":
    """Every clock at one run: its hour, minutes, seconds, fraction and marker.

    `H:MI`, `H:MI:SS` and `H.MI.SS` (a dotted clock writes its seconds),
    each with any fraction, for every hour field the run starts
    (`_layout_hours`) -- and, with a marker after it (`_layout_markers`),
    the same clock on the dial, `hh`, `h` or `_h` (landing R2b); and a
    compact `HHMI` or `HHMISS` after `T` or one space, which no marker
    follows.
    """
    found: "list[tuple[str, int]]" = []
    for hour, start in _layout_hours(runs, place):
        for mark in (":", "."):
            if not (_mark(runs, start, mark) and _figures(runs, start + 1, (2,))):
                continue
            base = f"{{{hour}}}{mark}{{MI}}"
            after = start + 2
            plain: "list[tuple[str, int]]" = []
            if mark == ":":
                plain += [(base, after)]
            if _mark(runs, after, mark) and _figures(runs, after + 1, (2,)):
                for fraction, end in _layout_fractions(runs, after + 2):
                    plain += [(f"{base}{mark}{{SS}}{fraction}", end)]
            dial = f"{{{_LAYOUT_ON_THE_DIAL[hour]}}}"
            for text, end in plain:
                found += [(text, end)]
                for marker, last in _layout_markers(runs, end):
                    found += [(f"{dial}{text[len(hour) + 2 :]}{marker}", last)]
    if joint in ("T", "t", " ") and _figures(runs, place, (4, 6)):
        text = "{HH}{MI}" + ("{SS}" if len(runs[place][1]) == 6 else "")
        if len(runs[place][1]) == 6:
            for fraction, end in _layout_fractions(runs, place + 1):
                found += [(f"{text}{fraction}", end)]
        else:
            found += [(text, place + 1)]
    return found


def _layout_offsets(
    runs: "list[tuple[str, str]]", place: int
) -> "list[tuple[str, int]]":
    """No offset, or one written directly or after one space."""
    found: "list[tuple[str, int]]" = [("", place)]
    kind, word = _run(runs, place)
    if kind == "a" and (word == "Z" or word == "z"):
        found += [(f"{{{word}}}", place + 1)]
    for gap in ("", " "):
        at = place
        if gap:
            if not _mark(runs, at, " "):
                continue
            at = at + 1
        if _mark(runs, at, "+-"):
            if (
                _figures(runs, at + 1, (2,))
                and _mark(runs, at + 2, ":")
                and _figures(runs, at + 3, (2,))
            ):
                found += [(f"{gap}{{+HH:MM}}", at + 4)]
            if _figures(runs, at + 1, (4,)):
                found += [(f"{gap}{{+HHMM}}", at + 2)]
            if _figures(runs, at + 1, (2,)):
                found += [(f"{gap}{{+HH}}", at + 2)]
        kind, word = _run(runs, at)
        if gap and kind == "a" and (word == "UTC" or word == "GMT"):
            found += [(f"{gap}{{{word}}}", at + 1)]
        # -- lane TR (P4-D473): a zone word of the closed list, as its family.
        if gap and kind == "a" and word in _LAYOUT_ZONE_WORDS:
            found += [(f"{gap}{{{_LAYOUT_ZONE_WORDS[word]}}}", at + 1)]
    return found


def _after_joint(runs: "list[tuple[str, str]]", place: int, joint: str) -> int:
    """The run after one joint written at ``place``, or -1."""
    if not isinstance(joint, str):
        raise TypeError(_NOT_TEXT)
    at = place
    for character in joint:
        kind, text = _run(runs, at)
        if character == "T" or character == "t":
            if kind != "a" or text != character:
                return -1
        elif kind != "s" or text != character:
            return -1
        at = at + 1
    return at


def layouts_of(text: str) -> "tuple[str, ...]":
    """Every layout of the grammar one cell can be read under, by its syntax.

    The productions, in a fixed order: a date (three fields of figures on
    one mark; a run of 8, 12 or 14 figures; a month name with a day and a
    year in either order or after the year; any of these after a weekday),
    then, where the cell goes on, one joint, one clock of the date half and
    any offset; a 12- or 14-figure run carries its clock inside. A layout
    returned here reads the cell's SHAPE; whether it reads the cell as a
    date -- the calendar, the year band, the weekday -- is
    `layout_reading`'s question.

    Guarantees: accepts one cell; returns layout texts (no prefix), each
    once, in production order. Determinism: a function of the text. Raises
    TypeError for anything that is not text. No I/O of any kind.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    runs = _layout_tokens(text)
    if not runs:
        return ()
    found: "list[str]" = []
    seen: "dict[str, int]" = {}
    total = len(runs)
    for date, after, timed in _layout_dates(runs):
        written: "list[str]" = []
        if timed:
            for fraction, at in _layout_fractions(runs, after):
                for offset, end in _layout_offsets(runs, at):
                    if end == total:
                        written += [f"{date}{fraction}{offset}"]
        elif after == total:
            written += [date]
        else:
            for joint in _LAYOUT_JOINTS:
                at = _after_joint(runs, after, joint)
                if at < 0:
                    continue
                for clock, end in _layout_clocks(runs, at, joint):
                    for offset, last in _layout_offsets(runs, end):
                        if last == total:
                            written += [f"{date}{joint}{clock}{offset}"]
        for layout in written:
            if layout not in seen:
                seen[layout] = 1
                found += [layout]
    return tuple(found)


# -- one layout's own facts, read off its text ---------------------------


def is_layout_name(name: str) -> bool:
    """Whether a format name is in the layout member's form, `layout <text>`.

    The cheap question, asked wherever a format name is routed: it says the
    name CLAIMS to be a layout. `is_layout_format` says whether it is one.
    """
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    return name[0 : len(LAYOUT_PREFIX)] == LAYOUT_PREFIX


# THE COMPILED LAYOUTS ONE RUN HAS MET (landing R2a), so a reader asked of
# a million cells under one layout compiles it once. A layout's items are a
# fixed function of its text, so what this holds can never differ from a
# fresh compile; it holds at most `_COMPILED_LAYOUT_LIMIT` layouts, and a
# run meeting more compiles the rest each time. A run meets a handful.
_COMPILED_LAYOUTS: "dict[str, tuple[tuple[str, str], ...] | None]" = {}
_COMPILED_LAYOUT_LIMIT = 1024


def layout_items(name: str) -> "tuple[tuple[str, str], ...] | None":
    """The compiled items of a layout, named as a format or as its bare text.

    `layout {DD}{MON}{YYYY}` and `{DD}{MON}{YYYY}` name the same layout:
    no layout text begins with the prefix, so the two forms cannot be taken
    for each other. None for anything that is not a layout.
    """
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    if name in _COMPILED_LAYOUTS:
        return _COMPILED_LAYOUTS[name]
    found: "tuple[tuple[str, str], ...] | None" = None
    if is_layout_name(name):
        found = compiled_layout(name[len(LAYOUT_PREFIX) :])
    elif name[0:1] == "{":
        found = compiled_layout(name)
    if len(_COMPILED_LAYOUTS) < _COMPILED_LAYOUT_LIMIT:
        _COMPILED_LAYOUTS[name] = found
    return found


def layout_format(text: str) -> str:
    """The format name of one layout text: `layout <text>`."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    return f"{LAYOUT_PREFIX}{text}"


def _layout_fields(name: str) -> "list[str]":
    """The bare field names of a layout format name, in order (none if not one)."""
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    items = layout_items(name)
    found: "list[str]" = []
    if items is None:
        return found
    for kind, field in items:
        if kind != "f":
            continue
        bare = field
        if field[len(field) - 1 : len(field)] == "?":
            bare = field[0 : len(field) - 1]
        found += [bare]
    return found


def layout_has_clock(name: str) -> bool:
    """Whether a layout writes a time of day (rule LY2: `datetime` iff so)."""
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    for field in _layout_fields(name):
        if field in _LAYOUT_HOUR_FIELDS:
            return True
    return False


def layout_asks_twelve_hours(name: str) -> bool:
    """Whether a layout's clock could be a 12-hour clock written with no marker (landing R2b).

    True for a layout whose hour is a 24-hour field (`HH`, `H`, `_H`)
    with a mark after it, `14:05` or `14.05.09`: nothing in `8:34` says
    which clock wrote it, so where every hour of such a column lies in 1
    to 12 the person is asked T1's question, and a column they declare is
    read on the dial (`layout_on_twelve_hours`). False for a compact clock
    (`{HH}{MI}`), which HL7, ISO's basic form and a military clock write
    on the 24-hour clock alone, for a layout with a marker, and for every
    name that is no layout. Guarantees: a function of the name. Raises
    TypeError for anything that is not text. No I/O of any kind.
    """
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    items = layout_items(name)
    if items is None:
        return False
    place = 0
    for kind, field in items:
        place = place + 1
        if kind != "f" or field not in _LAYOUT_TWENTY_FOUR_HOURS:
            continue
        if place < len(items) and items[place] in (("l", ":"), ("l", ".")):
            return True
    return False


def layout_on_twelve_hours(name: str) -> str:
    """A layout read on T1's declared 12-hour face: `{HH}:{MI}` becomes `{hh}:{MI}`.

    The column the person answered `twelve-hour` about (`--twelve-hour`):
    its 24-hour hour field becomes the same width on the dial, which reads
    1 to 12 with 12 the hour before one and writes every instant on the
    dial it shows. The name itself where `layout_asks_twelve_hours` is
    false, as `layout_in_window` leaves a four-figure year. Guarantees: a
    function of the name. Raises TypeError for anything that is not text.
    No I/O of any kind.
    """
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    if not layout_asks_twelve_hours(name):
        return name
    return name.replace("{HH}", "{hh}").replace("{H}", "{h}").replace("{_H}", "{_h}")


def _layout_off_the_dial(text: str) -> str:
    """A layout on the declared face taken back to the production it stands for.

    `{hh}:{MI}` with no marker is `{HH}:{MI}` read on the dial, which only
    a declaration makes (rule LY1, landing R2b); a text with a marker, or
    with no 12-hour field, is its own production.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    for name in _LAYOUT_MERIDIEMS:
        if f"{{{name}}}" in text:
            return text
    return text.replace("{hh}", "{HH}").replace("{h}", "{H}").replace("{_h}", "{_H}")


def layout_of_the_clock_half(name: str) -> bool:
    """Whether a layout names a field only the clock half writes (Codex review of landing R2b, item 1).

    An hour field other than `HH` -- `H`, `_H`, `hh`, `h`, `_h` -- or a
    marker, once the layout is taken back off T1's declared dial
    (`_layout_off_the_dial`), where `{hh}` with no marker stands for R2a's
    `{HH}`. A layout naming none of them is one R2a's grammar writes, and
    the choice weighs such a layout first (`taxonomy._chosen_layout`).
    Guarantees: a function of the name; False for anything that is not a
    layout. Raises TypeError for anything that is not text. No I/O.
    """
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    for field in _layout_fields(_layout_off_the_dial(name)):
        if field in _LAYOUT_MERIDIEMS:
            return True
        if field in _LAYOUT_HOUR_FIELDS and field != "HH":
            return True
    return False


def layout_clock_style(name: str) -> "str | None":
    """The written clock a layout names, as T1's styles say it, or None where it writes none.

    Its face -- `''` on the 24-hour clock, `CLOCK_TWELVE_HOUR` on the
    declared dial with no marker, and a marker's pair otherwise, after a
    space where a space or a narrow one is written -- with `h` for an hour
    shown in one figure below ten and `hh` for two (landing R2b). The one
    statement contract rule S8c and the command's notice ask of a layout
    column, as they ask a stamp's mark word. Guarantees: a member of
    `CLOCK_STYLES` or None. Raises TypeError for anything that is not
    text. No I/O of any kind.
    """
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    items = layout_items(name)
    if items is None:
        return None
    width = ""
    twelve = False
    face = ""
    before = ""
    for kind, field in items:
        if kind == "l":
            before = field
            continue
        if field in _LAYOUT_HOUR_FIELDS:
            width = "hh" if field in ("HH", "hh") else "h"
            twelve = field in _LAYOUT_TWELVE_HOURS
        if field in _LAYOUT_MERIDIEMS:
            morning, evening = _LAYOUT_MERIDIEMS[field]
            spaced = " " if before in (" ", LAYOUT_NARROW_SPACE) else ""
            face = f"{spaced}{morning}-{evening}"
        before = ""
    if not width:
        return None
    if twelve and not face:
        face = CLOCK_TWELVE_HOUR
    return f"{width}{face}"


def layout_precision(name: str) -> str:
    """The finest detail a layout writes (rule LY3): one of the PRECISION_ words."""
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    fields = _layout_fields(name)
    if "F" in fields:
        return PRECISION_SUBSECOND
    if "SS" in fields:
        return PRECISION_SECOND
    if "MI" in fields:
        return PRECISION_MINUTE
    return PRECISION_DATE


def layout_flexible(name: str) -> int:
    """How many fields of a layout show a width (rule LY5): none, one or two."""
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    count = 0
    for field in _layout_fields(name):
        if field in _LAYOUT_FLEXIBLE_FIELDS:
            count = count + 1
    return count


def layout_offset_field(name: str) -> str:
    """A layout's offset field, bare, or `''` where it writes none (rule LY4)."""
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    for field in _layout_fields(name):
        if field in _LAYOUT_OFFSET_FIELDS:
            return field
    return ""


def layout_offset_optional(name: str) -> bool:
    """Whether a layout's offset is one some cells omit (`{...?}`)."""
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    items = layout_items(name)
    if not items:
        return False
    kind, field = items[len(items) - 1]
    return kind == "f" and field[len(field) - 1 : len(field)] == "?"


def layout_offset_writable(name: str, offset: str) -> bool:
    """Whether a layout's offset field can write one published offset key.

    `(none)` only where the field is optional or there is none; `Z` only on
    a zulu field -- a signed field reads `+0000` as `+00:00` and never as
    `Z`, so no column of its own publishes that key, and the writer handed
    it wrote a literal `Z` the field cannot read back (the Codex review of
    landing R2a, item 6); a signed offset only on a signed field,
    and on `{+HH}` only a whole hour. `(withheld)` on every layout, with an
    offset field or none (the Codex review of landing R2a, item 2): the
    pool is the census's one count where no key reaches the line, and on a
    layout with no field it pools `(none)` -- five SAS dates beside 995
    blank cells published `{"(withheld)": 5}`, which the loader refused,
    as the same five written in ISO's spelling are not. Rule LY4 asks this
    of every key of `utc_offsets`.
    """
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    if not isinstance(offset, str):
        raise TypeError(_NOT_TEXT)
    field = layout_offset_field(name)
    if offset == MISSING_WITHHELD:
        return True
    if offset == "(none)":
        return not field or layout_offset_optional(name)
    if not field:
        return False
    if field in _LAYOUT_ZULU_FIELDS:
        return offset == "Z"
    if offset == "Z":
        return False
    # -- lane TR (P4-D473): a zone field writes only the offsets its words name.
    if field in _LAYOUT_ZONE_FIELDS:
        return bool(_zone_word(field, offset))
    if field == "+HH":
        return offset[4:6] == "00"
    return True


# THE FIELDS A LAYOUT WRITING NUMBERS IS MADE OF (method G7.9b; skeptic 1
# of landing R2a, item 2): a run of figures, the compact stamps HL7 writes.
_LAYOUT_FIGURE_FIELDS = ("YYYY", "MM", "DD", "HH", "MI", "SS")


def layout_writes_numbers(name: str) -> bool:
    """Whether a layout's cells with no offset are numbers (method G7.9b).

    A run of fixed figure fields, `{YYYY}{MM}{DD}{HH}{MI}{SS}`, with at most
    a point and a fraction after it: `20230317140509` and
    `20230317140509.0000` are numbers to every reader of numbers, and the
    same cell with an offset after it is not. False for every other layout
    and every name that is not one. Guarantees: a function of the name.
    Raises TypeError for anything that is not text. No I/O of any kind.
    """
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    items = layout_items(name)
    if items is None:
        return False
    body = items[0 : _layout_tail(items)]
    if body and body[len(body) - 1][1] in _LAYOUT_OFFSET_FIELDS:
        return False
    size = len(body)
    if size >= 2 and body[size - 2] == ("l", ".") and body[size - 1] == ("f", "F"):
        size = size - 2
    if size < 1:
        return False
    for kind, field in body[0:size]:
        if kind != "f" or field not in _LAYOUT_FIGURE_FIELDS:
            return False
    return True


def layout_offset_added(cell: str, name: str, offset: str) -> "str | None":
    """A cell a layout wrote with no offset, written again wearing one (method G7.9b).

    Only under a layout whose offset some cells omit (`{+HHMM?}`): the cell
    must read under it with no offset, and comes back with the marks before
    the offset field and ``offset`` -- `Z`, or a signed `+HH:MM` -- in that
    field's own spelling, which is what `layout_cell` writes for the same
    instant at that offset. None where the layout has no such field, the
    cell does not read with none, or the field cannot write the offset.

    Guarantees: accepts text; returns the cell or None, and a cell it
    returns reads back under the layout at ``offset``. Raises TypeError for
    anything that is not text. No I/O of any kind.
    """
    if not isinstance(cell, str) or not isinstance(offset, str):
        raise TypeError(_NOT_TEXT)
    items = layout_items(name)
    if items is None:
        return None
    tail = _layout_tail(items)
    if tail >= len(items):
        return None
    read = layout_reading(cell, items)
    if read is None or read[1]:
        return None
    written = cell
    for kind, field in items[tail:]:
        if kind == "l":
            written = f"{written}{field}"
            continue
        bare = field[0 : len(field) - 1]
        if bare in _LAYOUT_ZULU_FIELDS:
            if offset != "Z":
                return None
            written = f"{written}{bare}"
        elif bare in _LAYOUT_ZONE_FIELDS:
            # -- lane TR (P4-D473): the family's word, where it names one.
            word = _zone_word(bare, offset)
            if not word:
                return None
            written = f"{written}{word}"
        elif len(offset) != 6:
            return None
        elif bare == "+HH:MM":
            written = f"{written}{offset}"
        elif bare == "+HHMM":
            written = f"{written}{offset[0:3]}{offset[4:6]}"
        elif offset[4:6] == "00":
            written = f"{written}{offset[0:3]}"
        else:
            return None
    back = layout_reading(written, items)
    if back is None or back[1] != offset:
        return None
    return written


def layout_two_figure_year(name: str) -> int:
    """The first year of a layout's two-figure window, or 0 for a four-figure year."""
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    for field in _layout_fields(name):
        if field in _LAYOUT_YEAR_WINDOWS:
            return _LAYOUT_YEAR_WINDOWS[field]
    return 0


def layout_in_window(name: str, first_year: int) -> str:
    """A layout read in another two-figure window: `{YY}` becomes `{YY1930}`.

    Nothing changes for a layout with a four-figure year, or for the
    default window, which has no field of its own beyond `{YY}`.
    """
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    plain = str(_layout_produced(name))
    if first_year == 1900:
        return plain.replace("{YY}", "{YY1900}")
    if first_year == 1930:
        return plain.replace("{YY}", "{YY1930}")
    if first_year == 1940:
        return plain.replace("{YY}", "{YY1940}")
    if first_year == CENTURY_DEFAULT_FIRST_YEAR:
        return plain
    return name


def layout_day_order(name: str) -> str:
    """`month-first` or `day-first` for a layout whose day order is a question, else `''`.

    The question of the slashed pairs: a month and a day both written as
    figures, BEFORE the year, so `03-04-2024` reads either way. A layout
    whose year leads writes the ISO order, year then month then day, as
    `slashed-iso-date` and the compact member do, and asks nothing; and a
    month written as a name settles it.
    """
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    month = -1
    day = -1
    year = -1
    place = 0
    for field in _layout_fields(name):
        if field in ("M", "MM"):
            month = place
        if field in ("D", "DD"):
            day = place
        if field == "YYYY" or field in _LAYOUT_YEAR_WINDOWS:
            year = place
        place = place + 1
    if month < 0 or day < 0 or year < month or year < day:
        return ""
    return "month-first" if month < day else "day-first"


def layout_swapped(name: str) -> str:
    """The same layout with its numeric month and day fields changed round, or `''`."""
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    if not layout_day_order(name):
        return ""
    swapped = name.replace("{MM}", "{@@}").replace("{DD}", "{MM}")
    swapped = swapped.replace("{@@}", "{DD}")
    swapped = swapped.replace("{M}", "{@}").replace("{D}", "{M}")
    return swapped.replace("{@}", "{D}")


def layout_order_key(name: str, day_first: bool) -> "tuple[int, int, int, int, int, int, str]":
    """Where a layout stands among others that read as many cells (the ties).

    Month first before day first unless the person said the day comes first;
    then a layout whose offset every cell writes before one some omit; then
    fewer space-padded fields; then fewer flexible fields, so a padded
    dotted date keeps its padding and a clock whose hours all show two
    figures keeps `{HH}` (landing R2b); then the standard month names before the
    CLDR sets; then the shorter text; then the text.
    """
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    order = layout_day_order(name)
    swapped = 0
    if order == "day-first":
        swapped = 1
    if order and day_first:
        swapped = 1 - swapped
    optional = 1 if layout_offset_optional(name) else 0
    spaced = 0
    flexible = 0
    rank = 0
    for field in _layout_fields(name):
        if field in _LAYOUT_SPACED_FIELDS:
            spaced = spaced + 1
        # -- 3b.R2b: an hour in one figure below ten is flexible too, so
        # a column whose every hour shows two figures keeps `{HH}`.
        if field in _LAYOUT_FLEXIBLE_FIELDS or field in ("H", "h"):
            flexible = flexible + 1
        if field in _LAYOUT_MONTH_FIELDS:
            suffix = field[len(field) - 2 : len(field)]
            if suffix in _LAYOUT_SET_RANK:
                rank = _LAYOUT_SET_RANK[suffix]
    return swapped, optional, spaced, flexible, rank, len(name), name


# THE FIXED INSTANT A LAYOUT IS WRITTEN AT TO SHOW IT (rule LY1 and the
# evidence sentence): the 17th of March 2024 at 14:05, the instant every
# example of this module's `_FORMAT_EXAMPLES` names.
_LAYOUT_SAMPLE = "2024-03-17 14:05:00"


def _layout_produced(text: str) -> str:
    """The production a layout text stands for: its window and `?` set aside."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    plain = text.replace("?}", "}").replace("{YY1900}", "{YY}")
    return plain.replace("{YY1930}", "{YY}").replace("{YY1940}", "{YY}")


def layout_example(name: str) -> str:
    """A layout written at the fixed sample instant: what its cells look like.

    The text the evidence sentence shows in place of the layout's own
    (`17MAR2024:14:05:00`), so a person reads a date and not a grammar.
    A FLEXIBLE FIELD IS SHOWN IN AS FEW FIGURES AS IT TAKES (skeptic 1 of
    landing R2a, item 5): `{D}.{M}.{YYYY}` is shown `17.3.2024`, as such a
    column writes, and not `17.03.2024`, which is the padded member's; and
    `{YYYY}-{M}-{D}` not as ISO's own `2024-03-17`. Rule LY1's sample, in
    `is_layout_format`, keeps its padding. Empty for a name that is not a
    layout.
    """
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    items = layout_items(name)
    if items is None:
        return ""
    offset = _layout_sample_offset(layout_offset_field(name))
    if not layout_offset_field(name):
        offset = ""
    return layout_cell(items, _LAYOUT_SAMPLE, offset, (False, False), 3)


def is_layout_format(name: str) -> bool:
    """Rule LY1: whether a format name is a layout this grammar produces.

    The name is `layout <text>`, the text compiles under the closed tables
    (`compiled_layout`), and the grammar's own productions make it: written
    at the fixed sample instant, the cell reads back among `layouts_of`'s
    answers for it. That last clause is what keeps out a text built only of
    known fields that no production makes -- two flexible fields side by
    side, which a lucky date reads -- and it is exact: what the producer
    can publish and what this admits are one set. A clock on T1's declared
    dial with no marker stands for the 24-hour production it was declared
    from (`layout_on_twelve_hours`, landing R2b), as `{YY1930}` stands for
    `{YY}`.

    Guarantees: accepts any object; returns a bool; raises nothing. No I/O
    of any kind.
    """
    if not isinstance(name, str):
        return False
    if not is_layout_name(name):
        return False
    text = name[len(LAYOUT_PREFIX) :]
    if compiled_layout(text) is None:
        return False
    plain = _layout_produced(text)
    # -- 3b.R2b (P4-D383): a clock on the declared dial is the 24-hour
    # production read there, and only where that production could be.
    off = _layout_off_the_dial(plain)
    if off != plain:
        if not layout_asks_twelve_hours(off):
            return False
        plain = off
    items = compiled_layout(plain)
    if items is None:
        return False
    offset = ""
    field = layout_offset_field(name)
    if field:
        offset = _layout_sample_offset(field)
    cell = layout_cell(items, _LAYOUT_SAMPLE, offset, (), 3)
    # -- 3b.R2c (P4-D383): ...or the ask-first productions, which no column
    # is read under unless the person said it holds dates.
    return plain in layouts_of(cell) or plain in ask_first_layouts_of(cell)


def layout_without_offset(layout: str) -> str:
    """A layout text with its trailing offset field and the literals before it set aside.

    The text itself where it ends in no offset field. Guarantees: accepts
    a layout text; returns a text. Raises TypeError for anything that is
    not text. No I/O of any kind.
    """
    if not isinstance(layout, str):
        raise TypeError(_NOT_TEXT)
    end = len(layout)
    if layout[end - 1 : end] != "}":
        return layout
    start = end - 1
    while start > 0 and layout[start] != "{":
        start = start - 1
    field = layout[start + 1 : end - 1]
    if field[len(field) - 1 : len(field)] == "?":
        field = field[0 : len(field) - 1]
    if field not in _LAYOUT_OFFSET_FIELDS:
        return layout
    cut = start
    while cut > 0 and layout[cut - 1] in _LAYOUT_LITERALS:
        cut = cut - 1
    return layout[0:cut]


def layout_optional(layout: str) -> str:
    """The same layout text with its trailing offset made one some cells omit.

    The text itself where it ends in no offset field, or in one already
    optional. Guarantees: accepts a layout text; returns a text. Raises
    TypeError for anything that is not text. No I/O of any kind.
    """
    if not isinstance(layout, str):
        raise TypeError(_NOT_TEXT)
    if layout[len(layout) - 2 : len(layout)] == "?}":
        return layout
    if layout_without_offset(layout) == layout:
        return layout
    return f"{layout[0 : len(layout) - 1]}?}}"



def layout_flexible_values(name: str, month: int, day: int) -> "list[int]":
    """The month and day values a layout's flexible fields write, in layout order.

    Read off the text with two searches rather than a compile, because the
    twin's width rules ask it of every rank: `{M}` and `{D}` are the only
    flexible fields, and neither is the head of any other field's name.
    """
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    month_at = name.find("{M}")
    day_at = name.find("{D}")
    if month_at < 0 and day_at < 0:
        return []
    if month_at < 0:
        return [day]
    if day_at < 0:
        return [month]
    if month_at < day_at:
        return [month, day]
    return [day, month]


def width_field_count(format_name: str) -> int:
    """How many numeric fields of a member's cells can show a width.

    Two for the slashed and two-figure families (`VARIABLE_WIDTH_MEMBERS`),
    one for the textual pair (the day beside a month name), a layout's own
    count of flexible fields (landing R2a, rule LY5), and none for every
    other member, which fixes its widths. The one statement every census
    of widths, every twin rule and every check asks.
    """
    if not isinstance(format_name, str):
        raise TypeError(_NOT_TEXT)
    if format_name in VARIABLE_WIDTH_MEMBERS:
        return 2
    if format_name in TEXTUAL_MEMBERS:
        return 1
    if format_name[0:7] == LAYOUT_PREFIX:
        return len(layout_flexible_values(format_name, 1, 1))
    return 0


def width_first_field(format_name: str) -> str:
    """`month` or `day`: which field a member's FIRST width-showing field is.

    The day for a day-first member, a textual member and a layout whose one
    flexible field is its day; the month for a month-first member and a
    layout whose month leads. Empty for a member that shows no width.
    """
    if not isinstance(format_name, str):
        raise TypeError(_NOT_TEXT)
    if format_name in VARIABLE_WIDTH_MEMBERS:
        return "day" if format_name in DAY_FIRST_MEMBERS else "month"
    if format_name in TEXTUAL_MEMBERS:
        return "day"
    if format_name[0:7] == LAYOUT_PREFIX:
        month_at = format_name.find("{M}")
        day_at = format_name.find("{D}")
        if month_at < 0 and day_at < 0:
            return ""
        if month_at >= 0 and (day_at < 0 or month_at < day_at):
            return "month"
        return "day"
    return ""


def _layout_width_style(text: str, format_name: str) -> "str | None":
    """`date_field_style` for a layout: the width word its flexible fields show.

    One flexible field shows `padded` or `unpadded`, as a textual member's
    day does; two show the joint or one-field words a slashed member's
    month and day show, first and second in layout order (rule LY5); none
    shows nothing.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    items = layout_items(format_name)
    if items is None:
        return None
    whole = layout_reading(text, items)
    if whole is None:
        return None
    return layout_width_word(whole[2])


def layout_width_word(shows: "tuple[str, ...]") -> "str | None":
    """The width word one reading's flexible fields show, or None (rule LY5).

    ``shows`` is `layout_reading`'s: `p` for a field written padded, `u` for
    one written in one figure, `''` for two figures either way.
    """
    if len(shows) == 1:
        if shows[0] == "p":
            return WIDTH_PADDED
        if shows[0] == "u":
            return WIDTH_UNPADDED
        return None
    if len(shows) != 2:
        return None
    first = shows[0]
    second = shows[1]
    if not first and not second:
        return None
    if not first:
        return WIDTH_SECOND_FIELD_PADDED if second == "p" else WIDTH_SECOND_FIELD_UNPADDED
    if not second:
        return WIDTH_FIRST_FIELD_PADDED if first == "p" else WIDTH_FIRST_FIELD_UNPADDED
    if first == second:
        return WIDTH_PADDED if first == "p" else WIDTH_UNPADDED
    if first == "p":
        return WIDTH_FIRST_PADDED
    return WIDTH_SECOND_PADDED


def written_layout_date(
    format_name: str,
    canonical: str,
    offset: str = "",
    width: str = DEFAULT_FIELD_WIDTH,
    figures: int = 0,
) -> str:
    """One instant written in a layout column's own spelling (G7.5, landing R2a).

    The writer the twin's every layout cell goes through: the width word
    the rank was allocated is turned into a padding decision per flexible
    field (`pair_widths`, layout order), and the offset is written by the
    layout's own field, so nothing is appended after. A name that is not a
    layout writes the canonical text.

    Guarantees: accepts a layout format name, a canonical instant, its
    offset in ISO's spelling, a width word and the fraction's figures;
    returns the cell. Determinism: a function of the five. Raises
    TypeError for a canonical text that is not text. No I/O of any kind.
    """
    if not isinstance(canonical, str):
        raise TypeError(_NOT_TEXT)
    items = layout_items(format_name)
    if items is None:
        return canonical
    first_padded, second_padded = pair_widths(width)
    if layout_flexible(format_name) == 1:
        first_padded = width != WIDTH_UNPADDED
    return layout_cell(
        items, canonical, offset, (first_padded, second_padded), figures
    )


def layout_low_evidence(name: str) -> "str | None":
    """Whether a layout is one nothing in its cells can tell from a code.

    `-` for three numbers on `-` with a two-figure year -- no named member
    reads a two-figure year on that mark, and `9-14-29` is a unit, a room
    and a bed as readily as a date -- `.` for one or two figures, a dot,
    one or two figures, a dot and a four-figure year, which is how a
    version is written (`1.12.2024`; the dotted members read padded cells
    alone for that reason, C6-22, and skeptic 1 of landing R2a, item 3,
    found P4-D15's column of versions read as dates and asked nothing
    else), and `''` for a run of 12 or 14 figures, which an order number
    writes alike. None for every other layout and every name that is not
    one (landing R2a; the R2 design skeptic, m4).
    """
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    if not is_layout_name(name):
        return None
    plain = str(_layout_produced(name[len(LAYOUT_PREFIX) :]))
    if plain == "{YYYY}{MM}{DD}{HH}{MI}" or plain == "{YYYY}{MM}{DD}{HH}{MI}{SS}":
        return ""
    if plain in ("{M}-{D}-{YY}", "{D}-{M}-{YY}", "{MM}-{DD}-{YY}", "{DD}-{MM}-{YY}"):
        return "-"
    if plain in ("{M}.{D}.{YYYY}", "{D}.{M}.{YYYY}"):
        return "."
    return None


def layout_before_its_offset(name: str) -> str:
    """The layout of a cell's figures before an offset written straight after them, or `''`.

    `layout {YYYY}{MM}{DD}{HH}{MI}{SS}{+HHMM?}` gives
    `layout {YYYY}{MM}{DD}{HH}{MI}{SS}`: the cells that leave the offset
    out are that layout's own cells, so a question asked of the one is
    asked of the other (skeptic 2 of landing R2a, item 3). And so does
    `{...}{SS}{+HHMM}`, whose every cell writes the offset (the Codex
    review of landing R2a, item 3): a suffix every identifier carries is
    the same suffix. `''` for a layout whose last item is no offset field
    written straight after a field, and for every name that is not a
    layout. Guarantees: a function of the name. Raises TypeError for
    anything that is not text. No I/O of any kind.
    """
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    items = layout_items(name)
    if items is None:
        return ""
    size = len(items)
    if size < 2 or items[size - 2][0] != "f":
        return ""
    kind, last = items[size - 1]
    if last[len(last) - 1 : len(last)] == "?":
        last = last[0 : len(last) - 1]
    if kind != "f" or last not in _LAYOUT_OFFSET_FIELDS:
        return ""
    text = ""
    for place in range(size - 1):
        kind, field = items[place]
        if kind == "f":
            text = f"{text}{{{field}}}"
        else:
            text = f"{text}{field}"
    return layout_format(text)


# -- 3b.R2c (P4-D383): ASK-FIRST LAYOUTS AND PARTIAL DATES -----------------
#
# THE ASK-FIRST LAYOUTS (the R2 design, section 3). A day of the year after
# a four-figure year -- ISO 8601's ordinal date `2023-076` and the
# seven-figure Julian date mainframe exports write, `2023076` -- is written
# exactly as an accession number or a lot is, and nothing in the cells can
# tell the two apart. So `layouts_of` never offers one, and a column is read
# under one only where the person said it holds dates (question Q6,
# `--date-column`, the settings key `forced_date_columns`); rule LY1 admits
# them through their own productions, `ask_first_layouts_of`.
#
# PARTIAL DATES (the R2 design, section 4; its skeptic, M2, M5 and M6). A
# FHIR `date` is written `2023`, `2023-03` or `2023-03-17`; an HL7 v2 DTM
# stops at any field, so one feed holds 14, 12 and 10 figures; a CDISC or
# Medidata export writes `UN MAR 2023` and `UN UNK 2023` where the day, or
# the day and the month, are unknown. Each such cell is a TRUNCATION of the
# column's one layout: the layout cut after a field (`layout_truncations`),
# or its day -- or its day and month -- written as one of the closed
# unknown markers. A truncated cell is read at its own precision and at no
# other: it is counted in `resolution_mix` under its truncation's own name
# and inside `n_unparsed`, and reaches no fact of the day, the clock or the
# spread, so no partial cell is ever read at the start of its span (M5:
# read there, the 1st of the month held 44.2 % of a FHIR column against
# 4.1 % of its full dates).

# The markers a partial date writes in place of its day, or its day and
# month: the closed set the R2 design names.
LAYOUT_UNKNOWN_MARKERS = ("UN", "UNK", "--", "XX")

# The order a layout's fields are cut in, finest last: a truncation keeps
# the fields at or above one of these levels.
_PARTIAL_LEVELS = {
    "year": 1, "month": 2, "day": 3, "hour": 4,
    "minute": 5, "second": 6, "fraction": 7,
}


def _figures_only(text: str, start: int, size: int) -> bool:
    """Whether ``size`` ASCII figures stand at ``start`` and the text ends there."""
    return len(text) == start + size and _layout_digits(text, start, size, size) == start + size


def ask_first_layouts_of(text: str) -> "tuple[str, ...]":
    """The ask-first layouts one cell's shape is read under (landing R2c).

    `{YYYY}-{DDD}` for a four-figure year, a hyphen and three figures, and
    `{YYYY}{DDD}` for a run of seven figures. Whether the cell reads as a
    date -- the year band, a day of the year that year has -- is
    `layout_reading`'s question. Guarantees: a function of the text; raises
    TypeError for anything that is not text. No I/O of any kind.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    if len(text) == 8 and text[4:5] == "-":
        if _figures_only(text[0:4], 0, 4) and _figures_only(text, 5, 3):
            return ("{YYYY}-{DDD}",)
        return ()
    if _figures_only(text, 0, 7):
        return ("{YYYY}{DDD}",)
    return ()


def layout_asks_first(name: str) -> bool:
    """Whether a layout is one no column is read under unless declared dates (rule LY7)."""
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    return "DDD" in _layout_fields(name)


def _layout_core_end(items: "tuple[tuple[str, str], ...]") -> int:
    """Where a layout's date-and-clock core ends: before an offset and the literals before it."""
    end = len(items)
    for place in range(len(items)):
        kind, name = items[place]
        if kind == "f" and _layout_field_kind(name) == "offset":
            end = place
            while end > 0 and items[end - 1][0] == "l":
                end = end - 1
            return end
    return end


def _items_text(items: "list[tuple[str, str]]") -> str:
    """Compiled or partial items written back as a layout text."""
    text = ""
    for kind, name in items:
        text = f"{text}{{{name}}}" if kind == "f" else f"{text}{name}"
    return text


def layout_truncations(name: str) -> "tuple[str, ...]":
    """Every partial form of a layout, as format names, in one fixed order (rule LY6).

    First the CUTS, finest first: the layout's core -- its offset set aside --
    keeping only the fields at or above one level (year, month, day, hour,
    minute, second), wherever those fields stand side by side in the text:
    `{YYYY}-{MM}-{DD}` gives `{YYYY}-{MM}` and `{YYYY}`; HL7's
    `{YYYY}{MM}{DD}{HH}{MI}{SS}` gives its 12, 10, 8, 6 and 4 figures;
    `{DD}-{MON}-{YYYY}` gives `{MON}-{YYYY}` and `{YYYY}`; and `{MM}/{DD}/
    {YYYY}`, whose month and year stand apart, gives `{YYYY}` alone. Then,
    on a layout of a date alone with a day and a month, the MASKS: its day
    written as each unknown marker, then its day and its month
    (`{UN} {MON} {YYYY}`, `{UN} {UNK} {YYYY}`). None for a layout with a
    weekday or an ordinal day, and none for a name that is not a layout.

    Guarantees: a function of the name; returns format names, each once.
    Raises TypeError for anything that is not text. No I/O of any kind.
    """
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    items = layout_items(name)
    if items is None:
        return ()
    core = items[0 : _layout_core_end(items)]
    levels: "list[int]" = []
    for kind, field in core:
        if kind != "f":
            levels += [0]
            continue
        part = _layout_field_kind(field)
        if part not in _PARTIAL_LEVELS:
            return ()
        levels += [_PARTIAL_LEVELS[part]]
    finest = 0
    for level in levels:
        finest = max(finest, level)
    found: "list[str]" = []
    for cut in range(finest - 1, 0, -1):
        kept = [place for place in range(len(core)) if 0 < levels[place] <= cut]
        if not kept:
            continue
        first = kept[0]
        last = kept[len(kept) - 1]
        apart = False
        for place in range(first, last + 1):
            if levels[place] > cut:
                apart = True
        if apart:
            continue
        text = layout_format(_items_text(list(core[first : last + 1])))
        if text not in found:
            found += [text]
    if finest == _PARTIAL_LEVELS["day"] and len(core) == len(items):
        day_at = -1
        month_at = -1
        for place in range(len(core)):
            kind, field = core[place]
            if kind == "f" and _layout_field_kind(field) == "day":
                day_at = place
            if kind == "f" and _layout_field_kind(field) == "month":
                month_at = place
        if day_at >= 0 and month_at >= 0:
            for day_marker in LAYOUT_UNKNOWN_MARKERS:
                masked = list(core)
                masked[day_at] = ("f", day_marker)
                found += [layout_format(_items_text(masked))]
            for day_marker in LAYOUT_UNKNOWN_MARKERS:
                for month_marker in LAYOUT_UNKNOWN_MARKERS:
                    masked = list(core)
                    masked[day_at] = ("f", day_marker)
                    masked[month_at] = ("f", month_marker)
                    found += [layout_format(_items_text(masked))]
    return tuple(found)


def partial_items(name: str) -> "tuple[tuple[str, str], ...] | None":
    """The items of a partial form (`layout_truncations`), or None.

    Its fields come from the closed table -- a year, a month, a day, the
    clock's hour, minute and second -- or are unknown markers, its literals
    from the closed set, it holds a year, and it is no more than
    `LAYOUT_TEXT_LIMIT` characters: nothing out of a cell can stand in one.
    Guarantees: a function of the name. Raises TypeError for anything that
    is not text. No I/O of any kind.
    """
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    if not is_layout_name(name):
        return None
    text = name[len(LAYOUT_PREFIX) :]
    if not text or len(text) > LAYOUT_TEXT_LIMIT:
        return None
    items: "list[tuple[str, str]]" = []
    kinds: "dict[str, int]" = {}
    place = 0
    while place < len(text):
        character = text[place]
        if character == "{":
            end = place + 1
            while end < len(text) and text[end] != "}":
                end = end + 1
            if end >= len(text):
                return None
            field = text[place + 1 : end]
            if field in LAYOUT_UNKNOWN_MARKERS:
                items += [("f", field)]
                place = end + 1
                continue
            if (
                field not in _LAYOUT_FIXED_FIELDS
                and field not in _LAYOUT_FLEXIBLE_FIELDS
                and field not in _LAYOUT_SPACED_FIELDS
                and field not in _LAYOUT_MONTH_FIELDS
            ) or field == "DDD":
                return None
            kind = _layout_field_kind(field)
            if kind in kinds:
                return None
            kinds[kind] = 1
            items += [("f", field)]
            place = end + 1
            continue
        if character not in _LAYOUT_LITERALS:
            return None
        items += [("l", character)]
        place = place + 1
    if "year" not in kinds:
        return None
    return tuple(items)


def is_partial_layout_format(name: str) -> bool:
    """Whether a name is a partial form a `resolution_mix` may count (the publication guard).

    A name `partial_items` compiles that is not itself a layout of the
    grammar -- or one that is, as HL7's eight figures are both a date and a
    cut of a stamp. Which layout a column's partial forms belong to is the
    loader's question (rule LY6, `layout_truncations`).
    """
    if not isinstance(name, str):
        return False
    return partial_items(name) is not None


def layout_partial_reading(
    text: str, items: "tuple[tuple[str, str], ...]"
) -> "str | None":
    """One cell read under a partial form, as the canonical text of its precision, or None.

    `YYYY`, `YYYY-MM`, `YYYY-MM-DD`, `YYYY-MM-DD HH`, `YYYY-MM-DD HH:MM` or
    `YYYY-MM-DD HH:MM:SS`, as far as the form's fields reach; a marker reads
    its own text and nothing else. The year band, the month, the day in its
    month and the clock are checked as `layout_reading` checks them, and
    nothing is trimmed. Guarantees: a function of the two; raises TypeError
    for a cell that is not text. No I/O of any kind.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    size = len(text)
    at = 0
    year = -1
    month = -1
    day = -1
    hour = -1
    minute = -1
    second = -1
    for kind, name in items:
        if kind == "l":
            if at >= size or text[at] != name:
                return None
            at = at + 1
            continue
        if name in LAYOUT_UNKNOWN_MARKERS:
            if text[at : at + len(name)] != name:
                return None
            at = at + len(name)
            continue
        if name in _LAYOUT_FIXED_FIELDS:
            width = _LAYOUT_FIXED_FIELDS[name]
            if _layout_digits(text, at, width, width) != at + width:
                return None
            value = int(text[at : at + width])
            at = at + width
            if name == "YYYY":
                year = value
            elif name in _LAYOUT_YEAR_WINDOWS:
                first = _LAYOUT_YEAR_WINDOWS[name]
                year = (first // 100) * 100 + value
                if year < first:
                    year = year + 100
            elif name == "MM":
                month = value
            elif name == "DD":
                day = value
            elif name == "HH":
                hour = value
            elif name == "MI":
                minute = value
            elif name == "SS":
                second = value
            continue
        if name == "M" or name == "D":
            end = _layout_digits(text, at, 1, 2)
            if end < 0:
                return None
            value = int(text[at:end])
            at = end
            if name == "M":
                month = value
            else:
                day = value
            continue
        if name == "_D":
            if at + 2 > size or not ("0" <= text[at + 1] <= "9"):
                return None
            if text[at] == " ":
                day = ord(text[at + 1]) - 48
            elif "1" <= text[at] <= "9":
                day = int(text[at : at + 2])
            else:
                return None
            at = at + 2
            continue
        if name in _LAYOUT_MONTH_FIELDS:
            end = _layout_letters(text, at)
            table = _LAYOUT_MONTH_FIELDS[name]
            if text[at:end] not in table:
                return None
            month = table[text[at:end]]
            at = end
            continue
        return None
    if at != size or year < LAYOUT_FIRST_YEAR or year > LAYOUT_LAST_YEAR:
        return None
    canonical = f"{year:04d}"
    if month < 0:
        return canonical if day < 0 and hour < 0 else None
    if month < 1 or month > 12:
        return None
    canonical = f"{canonical}-{month:02d}"
    if day < 0:
        return canonical if hour < 0 else None
    if not valid_date(year, month, day):
        return None
    canonical = f"{canonical}-{day:02d}"
    if hour < 0:
        return canonical
    if hour > 23:
        return None
    canonical = f"{canonical} {hour:02d}"
    if minute < 0:
        return canonical if second < 0 else None
    if minute > 59:
        return None
    canonical = f"{canonical}:{minute:02d}"
    if second < 0:
        return canonical
    if second > 59:
        return None
    return f"{canonical}:{second:02d}"


def layout_partial_cell(
    items: "tuple[tuple[str, str], ...]", canonical: str
) -> str:
    """One instant written under a partial form: `layout_partial_reading` reversed.

    Every field the form keeps comes from the canonical instant (`YYYY-MM-DD`
    or `YYYY-MM-DD HH:MM:SS`), a flexible field in as few figures as it
    takes, and each marker is written as itself. Guarantees: returns the
    cell, which `layout_partial_reading` reads back at the form's own
    precision. Raises TypeError for a canonical text that is not text. No
    I/O of any kind.
    """
    if not isinstance(canonical, str):
        raise TypeError(_NOT_TEXT)
    year = int(canonical[0:4])
    month = int(canonical[5:7])
    day = int(canonical[8:10])
    hour = int(canonical[11:13]) if len(canonical) >= 19 else 0
    minute = int(canonical[14:16]) if len(canonical) >= 19 else 0
    second = int(canonical[17:19]) if len(canonical) >= 19 else 0
    written = ""
    for kind, name in items:
        if kind == "l" or name in LAYOUT_UNKNOWN_MARKERS:
            written = f"{written}{name}"
        elif name == "YYYY":
            written = f"{written}{year:04d}"
        elif name in _LAYOUT_YEAR_WINDOWS:
            written = f"{written}{year % 100:02d}"
        elif name == "MM":
            written = f"{written}{month:02d}"
        elif name == "DD":
            written = f"{written}{day:02d}"
        elif name == "M":
            written = f"{written}{month}"
        elif name == "D":
            written = f"{written}{day}"
        elif name == "_D":
            written = f"{written}{day:>2d}"
        elif name == "HH":
            written = f"{written}{hour:02d}"
        elif name == "MI":
            written = f"{written}{minute:02d}"
        elif name == "SS":
            written = f"{written}{second:02d}"
        elif name in _LAYOUT_MONTH_FIELDS:
            written = f"{written}{_layout_word(_LAYOUT_MONTH_FIELDS[name], month)}"
    return written


def layout_partial_writes_numbers(name: str) -> bool:
    """Whether every cell a partial form writes is a run of figures (a reader of numbers takes it)."""
    items = partial_items(name)
    if items is None:
        return False
    for kind, field in items:
        if kind == "l" or field in LAYOUT_UNKNOWN_MARKERS:
            return False
        if field not in _LAYOUT_FIXED_FIELDS:
            return False
    return True


# A DATE'S FORM (lane HB, plan P4-D442): the marks its fields stand between, and
# the width codes of a month written as three letters, by their case.
DATE_FORM_MARKS = ("-", "/", ".")
DATE_MONTH_UPPER = -1
DATE_MONTH_TITLE = -2
DATE_MONTH_LOWER = -3


def date_form_fields(form: str, dated: bool = False) -> "tuple[str, list[int]] | None":
    """A form's mark and its fields' widths, where it is a date's; else None (lane HB, plan P4-D442).

    Read the same by the producer, which publishes no place list for such a
    form beside dates, and by the twin, which fills it with valid dates.

    A date's form is three runs of the figure mark between two of one of
    `-`, `/` and `.`, with a year of four figures first (`%%%%-%%-%%`,
    `%%%%/%/%%`) or last (`%%/%%/%%%%`, `%.%.%%%%`) and its other two
    fields of one or two figures; or, since lane HB's repair (skeptic 1,
    item 4), a year of two figures last (`%%/%%/%%`), or a month written
    as three letters between a day of one or two figures and a year of
    four or two (`%%-@@@-%%%%`, `%%-@&&-%%`; its width written
    `DATE_MONTH_UPPER`, `DATE_MONTH_TITLE` or `DATE_MONTH_LOWER` by the letters'
    case marks), or the same with no mark (`%%@@@%%%%`, `%@@@%%`, the
    mark ""; `_date_bare_month_fields`).
    ``dated`` says the column's other forms are dates', and then eight
    figures alone are one too (`%%%%%%%%`, year, month and day), a
    year of four figures beside a month of one or two (`%%/%%%%`,
    `%%%%-%%`, its widths two), and four figures alone a year (`%%%%`,
    its width one). A fixed function of the two; no I/O.
    """
    if not isinstance(form, str):
        raise TypeError("a form reached the date reader as something else")
    if dated and len(form) == 8 and _date_marks_alone(form, SHAPE_DIGIT):
        return "", [4, 2, 2]
    if dated and len(form) == 4 and _date_marks_alone(form, SHAPE_DIGIT):
        return "", [4]
    bare = _date_bare_month_fields(form)
    if bare is not None:
        return "", bare
    for mark in DATE_FORM_MARKS:
        fields = _date_runs_between(form, mark)
        if dated and len(fields) == 2:
            widths = [len(field) for field in fields]
            if not _date_marks_alone(fields[0], SHAPE_DIGIT) or not (
                _date_marks_alone(fields[1], SHAPE_DIGIT)
            ) or not fields[0] or not fields[1]:
                return None
            if widths[0] == 4 and widths[1] <= 2:
                return mark, widths
            if widths[1] == 4 and widths[0] <= 2:
                return mark, widths
            return None
        if len(fields) != 3:
            continue
        widths = []
        for place in range(3):
            field = fields[place]
            if field and _date_marks_alone(field, SHAPE_DIGIT):
                widths += [len(field)]
                continue
            word = _date_month_width(field) if place == 1 else 0
            if not word:
                return None
            widths += [word]
        if widths[1] < 0:
            if widths[0] <= 2 and widths[2] in (2, 4):
                return mark, widths
            return None
        if widths[0] == 4 and widths[1] <= 2 and widths[2] <= 2:
            return mark, widths
        if widths[2] == 4 and widths[0] <= 2 and widths[1] <= 2:
            return mark, widths
        if widths[2] == 2 and widths[0] <= 2 and widths[1] <= 2:
            return mark, widths
        return None
    return None



def _date_bare_month_fields(form: str) -> "list[int] | None":
    """A month word's form written with no mark, its widths, else None (plan P4-D442).

    A day of one or two figures, three letter marks and a year of two or
    four figures, nothing between them (`%@@@%%`, `%%@@@%%`, `%%&&&%%%%`).
    """
    day = 0
    while day < len(form) and form[day] == SHAPE_DIGIT:
        day = day + 1
    year = len(form) - day - 3
    if day not in (1, 2) or year not in (2, 4):
        return None
    word = _date_month_width(form[day : day + 3])
    if not word or not _date_marks_alone(form[day + 3 :], SHAPE_DIGIT):
        return None
    return [day, word, year]


def _date_month_width(field: str) -> int:
    """A field of three letter marks as a month word's width code, or 0 (plan P4-D442)."""
    if not isinstance(field, str):
        raise TypeError("a field reached the month reader as something else")
    if len(field) != 3:
        return 0
    if _date_marks_alone(field, SHAPE_LETTER):
        return DATE_MONTH_UPPER
    if _date_marks_alone(field, SHAPE_LOWER):
        return DATE_MONTH_LOWER
    if field[0] == SHAPE_LETTER and _date_marks_alone(field[1:], SHAPE_LOWER):
        return DATE_MONTH_TITLE
    return 0


def _date_runs_between(text: str, mark: str) -> "list[str]":
    """The runs of ``text`` before, between and after each ``mark``, in order (plan P4-D442)."""
    if not isinstance(text, str) or not isinstance(mark, str):
        raise TypeError("a text reached the run reader as something else")
    runs: "list[str]" = []
    run = ""
    for character in text:
        if character == mark:
            runs += [run]
            run = ""
            continue
        run = run + character
    runs += [run]
    return runs


def _date_marks_alone(text: str, mark: str) -> bool:
    """Whether every character of ``text`` is ``mark`` (plan P4-D442)."""
    if not isinstance(text, str):
        raise TypeError("a text reached the mark reader as something else")
    for character in text:
        if character != mark:
            return False
    return True
