"""The refusal catalog (Phase 1 plan, P1-D7).

Every way synthtwin can refuse to profile a table has exactly one
message builder here, and every message follows the same shape: what
happened, then what to do next, in words a person who has never
programmed can act on. "Invalid input" is a bug report against us, not
an error message.

Positions in these messages are DATA-ROW numbers -- counted after the
header row and skipping blank lines -- never file line numbers. A
quoted value may contain line breaks, so a file line number can point
into the middle of a row and send the reader to the wrong place.

Every value that came out of the user's table -- a column name, a
spelling, a detail quoted from a library -- passes through
`parsing.visible` before it enters a message. A header can contain an
escape sequence, and a refusal is a human-facing sink like any other
(review item P1-R3-F9).

A HANDFUL OF THESE MESSAGES SERVE THREE COMMANDS, and the words they
use for the files differ between them. `ArtifactWords` below holds
exactly those words, the three sets are written out beside it, and the
builders that need one take it as an argument (plan P2-D10, extended to
the quality report by P3-D1).

Imports here stay within the allowlist (plan D6.2): `dataclasses`, for
that one record, and `parsing`, for `visible`.
"""

import dataclasses

from synthtwin import parsing


class ProfileError(Exception):
    """A refusal, carrying a message written for the person running the tool.

    Guarantees:

    - Inputs: constructed with one already-built message string from
      this module's builders.
    - Determinism: the message is fixed by its inputs; nothing here
      reads a clock, an environment variable, or a random source.
    - Errors raised: none. This type is raised, never raising itself.
    - Boundary: no path is read and no data value is ever placed in a
      message by these builders except a column name, which the user
      already knows, and counts.
    """


class TransactionRefusal(ProfileError):
    """A refusal the write transaction composed, cleanup already done.

    The transaction's own handler has exactly one question to ask about
    a failure on its way out: is this one MINE? A refusal built by the
    transaction has already cleared the working files away and already
    names every file on disk in its own message, so running the cleanup
    again and adding a second sentence would give the reader two
    different accounts of one folder. Anything else has had neither.

    Asking that question by testing for `ProfileError` was wrong, and
    the way it was wrong is the point: it treated a TYPE as proof of
    something a type cannot carry. `ProfileError` is the package's
    ordinary refusal and any code in the transaction's reach can raise
    one -- an unexpected one from inside a rename was passed straight
    out, with no cleanup and no sentence, leaving both working files on
    disk (review item P1-R8-F1). This class exists so the question has a
    truthful answer: it is constructed in exactly two places, both of
    which have run the cleanup and put the state of every name into the
    message before handing the object back.

    It is a subclass, so every caller that catches `ProfileError` --
    including the command -- catches it unchanged, and nothing about
    what the person reads depends on which of the two it is.

    ``on_disk`` IS THE MESSAGE'S ACCOUNT OF THE DISK, apart (lane S5a's
    repair 2, Codex's item 8): the sentence the transaction composed
    naming what is at every name after its cleanup, which the message
    holds after the trouble it names. A run's result carries it as its
    refusal's `on_disk`. Built by `transaction_refusal` below and not by
    a constructor of its own, for the reason `ShapeRefusal` states (the
    offline audit admits no `super`); empty on one raised directly.
    """

    on_disk = ""


def transaction_refusal(trouble: str, stated: str) -> TransactionRefusal:
    """The transaction's refusal: ``trouble``, then ``stated``, the disk's account, kept apart too.

    The message is the two joined by one space, as the transaction
    always composed it; ``on_disk`` is ``stated``. A fixed function of
    the two. Raises nothing.
    """
    refusal = TransactionRefusal(f"{trouble} {stated}")
    refusal.on_disk = stated
    return refusal


# WHICH OF THE READER'S REFUSALS ABOUT A FILE'S OWN SHAPE THIS IS.
#
# Three words of this module's own vocabulary, so a caller can ask which
# refusal it caught without reading the sentence a person reads (review
# item P3-V4-F3). `synthtwin validate` reports on two of the reader's
# refusals rather than passing them on -- V9 makes a structural mismatch
# a MISSED verdict with a plain explanation -- and it used to decide
# which of them a file was going to get by walking the file itself,
# BEFORE the reader was called. A walk that has to be kept in step with
# the reader by hand is a walk that drifts: four ways were found in one
# review round where the two disagreed about which refusal a file gets,
# and on each of them two files the producer refuses identically got
# different reports. So the decision is taken from the refusal the
# reader ACTUALLY raised, and these are what it is taken on.
NO_DATA_TO_DESCRIBE = "no-data-to-describe"
HEADER_NAME_MISSING = "header-name-missing"
HEADER_NAME_REPEATED = "header-name-repeated"

_SHAPE_REFUSALS = (
    NO_DATA_TO_DESCRIBE,
    HEADER_NAME_MISSING,
    HEADER_NAME_REPEATED,
)


class ShapeRefusal(ProfileError):
    """A reader refusal about a file's SHAPE, carrying which one it is.

    The reader refuses a file with no rows to describe, and one whose
    first row leaves a name blank or uses a name twice. Both are
    refusals of the profiler and both are things `synthtwin validate`
    REPORTS on instead, so the caller that reports has to know which one
    it caught -- and knowing it from the message would mean matching on
    prose, which is a rule written twice again.

    ``position`` is the column number of a blank name and is zero for the
    other two. It is here because the profiler's own refusal for a blank
    name NAMES that number, so a report may state it (V5.1); the
    profiler's refusal for a REPEATED name quotes the name instead and
    names no position at all, so nothing carries one here.

    Guarantees:

    - Inputs: an already-built message from this module's builders, one
      of this module's three shape words, and a column number for the
      blank-name case.
    - Determinism: nothing here reads a clock, an environment variable,
      or a random source.
    - Errors raised: ValueError for a word that is not one of the three,
      because a caller reaching that has mistyped a constant and a
      refusal nobody can classify would be reported as the wrong kind of
      file.
    - Boundary: no value out of any file is placed in ``kind`` or
      ``position``; both are this module's own vocabulary and a count.

    It is a subclass, so every caller that catches `ProfileError` --
    including the command -- catches it unchanged, and nothing about
    what a person reads depends on which of the two it is.

    IT IS BUILT BY `shape_refusal` BELOW AND NOT BY A CONSTRUCTOR OF ITS
    OWN. Phase 0's offline audit accepts no double-underscore name and
    no `super` in this package's source (plan D6.2), so the two fields
    are class attributes with a stated default and the builder sets
    them. The default is what a caller who raised the class directly
    would see, and it names no refusal, which is why `shape_refusal` is
    the only thing that builds one.
    """

    kind = ""
    position = 0


def shape_refusal(
    message: str, kind: str, position: int = 0
) -> ShapeRefusal:
    """One shape refusal, with the word that says which one it is.

    Guarantees:

    - Inputs: an already-built message from this module's builders, one
      of this module's three shape words, and the column number of a
      blank name where there is one.
    - Determinism: a fixed function of the three.
    - Errors raised: ValueError for a word that is not one of the three.
      A refusal nobody can classify would be reported as the wrong kind
      of file, so it stops here rather than travelling.
    - Boundary: no value out of any file reaches ``kind`` or
      ``position``.
    """
    if kind not in _SHAPE_REFUSALS:
        raise ValueError(
            "synthtwin internal check: a shape refusal must name which "
            "of the reader's shape refusals it is."
        )
    refusal = ShapeRefusal(message)
    refusal.kind = kind
    refusal.position = position
    return refusal


_CHECK_AND_RETRY = "Fix that in the file and run the command again."


def _shown(value: str) -> str:
    """One table-derived value, safe to put on a screen."""
    return parsing.visible(f"{value}")


def _listed(items: list[str]) -> str:
    """Join items with commas for a message, without calling join().

    The offline policy accepts a text method only when every argument
    is a value it has resolved, and a list built at run time is not one
    (plan D6.2). Building the text by hand keeps the source inside the
    policy and costs nothing here.
    """
    text = ""
    for item in items:
        shown = _shown(f"{item}")
        if not text:
            text = shown
        else:
            text = f"{text}, {shown}"
    return text


def _quoted(items: list[str]) -> str:
    """The same list as `_listed`, with each item in quotation marks.

    A column name reads as part of the sentence without them -- "and
    also names dose" -- and a name with a space in it reads as two.
    """
    text = ""
    for item in items:
        shown = f"'{_shown(item)}'"
        if not text:
            text = shown
        else:
            text = f"{text}, {shown}"
    return text


def file_missing(path: str) -> str:
    """Message for a table path that names nothing on disk."""
    return (
        f"There is no file at {path}. Please check the spelling of the "
        f"path, and that the file is on this computer and not in a "
        f"folder you have not opened yet."
    )


def path_is_a_folder(path: str) -> str:
    """Message for a folder given where a table file was expected."""
    return (
        f"{path} is a folder, not a file. Please give the path of the "
        f"CSV file itself, for example the file ending in .csv inside "
        f"that folder."
    )


def file_unreadable(path: str, detail: str) -> str:
    """Message for a file that exists but could not be opened."""
    return (
        f"The file {path} could not be opened ({_shown(detail)}). Please check "
        f"that you have permission to read it and that no other "
        f"program is holding it open, then try again."
    )


def file_changed_while_read(path: str) -> str:
    """Message for a file that changed between two readings of it (lane SR, plan P4-D400).

    A large table is read once for each group of its columns, and the
    readings must be readings of one file: its size, the moment it was
    last changed and a digest of what was read are compared after each,
    and two versions are never mixed.
    """
    return (
        f"The file {path} changed while synthtwin was reading it: a large "
        f"table is read more than once, and it was not the same file each "
        f"time. Nothing was written. Wait until no other program is "
        f"writing to it, or copy it somewhere it will not change, and "
        f"run the command again."
    )


def looks_like_utf16(path: str) -> str:
    """Message for a UTF-32 file, a marked-less UTF-16 one, or a binary file."""
    return (
        f"The file {path} looks like it was saved as UTF-32 text, or as "
        f"UTF-16 text without the byte-order mark that says so, or is not "
        f"a text file at all: it contains the zero bytes those formats "
        f"use. synthtwin reads delimited text saved as UTF-8, as UTF-16 "
        f"with its byte-order mark (Excel's 'Unicode Text'), and as "
        f"Western European text. Open the file in your spreadsheet "
        f"program and save it again choosing 'CSV UTF-8'."
    )


def file_is_empty(path: str) -> str:
    """Message for a completely empty file."""
    return (
        f"The file {path} is empty: it has no column names and no "
        f"rows. Please give the path of the CSV file that holds your "
        f"table."
    )


def no_data_rows(path: str) -> str:
    """Message for a file with a header row and nothing else."""
    return (
        f"The file {path} has column names but no data rows, so there "
        f"is nothing to describe. Please give a file that contains the "
        f"rows as well."
    )


# WHERE THE TWO FIRST-ROW REFUSALS WENT (the owner's ruling of
# 2026-09-17, item 8; plan P4-D232). `header_looks_like_data` and
# `first_row_could_be_a_record` stood here. A first row that reads as a
# record no longer stops the run and asks on the screen: the columns are
# named `column_1`, `column_2` and so on, every row of the file is kept,
# no text of that row is published anywhere, and the question is put in
# the questions file, where `--first-row names` is the answer that takes
# the other reading. So there is nothing left for either message to say,
# and a message no code path raises is what `tests/test_failure_catalog.py`
# exists to refuse. The words the reader found are not lost: they are the
# questions file's account of what was SEEN (`reading._record_evidence`).


def readers_disagree_about_a_name(
    path: str, position: int, first: str, second: str
) -> str:
    """Message for the two reading passes finding different column names."""
    return (
        f"synthtwin read {path} twice and the two readings do not agree "
        f"about the name of column number {position}: the first reading "
        f"found '{_shown(first)}' and the second found "
        f"'{_shown(second)}'. There are two usual causes. Either "
        f"something else was writing to the file while synthtwin was "
        f"reading it -- make sure nothing else is using the file and "
        f"run the command again -- or the first row is written in a "
        f"way the two readers read differently, which a stray carriage "
        f"return, a zero byte, or a quotation mark that was never "
        f"closed will do. Open the file in your spreadsheet program, "
        f"save it again choosing 'CSV UTF-8', and run the command "
        f"again. synthtwin refuses to describe a table it could not "
        f"read the same way twice."
    )


def readers_disagree_about_a_value(path: str, row: int, column: str) -> str:
    """Message for the two reading passes finding different values.

    The two values themselves are never printed: one of them is a
    person's data, and a refusal is a human-facing sink like any other.
    The position is enough to find the place in the file.
    """
    return (
        f"synthtwin read {path} with two separate readers and they do "
        f"not agree about the value in row {row}, column "
        f"'{_shown(column)}'. Rows are counted after the first row, "
        f"leaving out blank lines. There are two usual causes. Either "
        f"something else was writing to the file while synthtwin was "
        f"reading it -- make sure nothing else is using the file and "
        f"run the command again -- or that part of the file is written "
        f"in a way the two readers read differently, which a stray "
        f"carriage return, a zero byte, or a quotation mark that was "
        f"never closed will do. Open the file in your spreadsheet "
        f"program, save it again choosing 'CSV UTF-8', and run the "
        f"command again. synthtwin refuses to describe a table it could "
        f"not read the same way twice."
    )


# THE SAME THREE REFUSALS, FOR A FILE NOBODY PROMISED WAS THEIRS
# (plan P3-D1, V9; review item P3-V1-F10).
#
# The three messages above quote what the reader found -- the name it
# read back, the column a value sits in -- and on the profiler's path
# that is right: the person handed synthtwin their own table and asked
# it to describe it, so naming what is in it tells them where to look.
#
# `synthtwin validate` is pointed at a file nobody promised was theirs.
# It may be a twin, somebody else's table, or the wrong table entirely,
# and a refusal travels as freely as a report does: it is printed, it is
# copied into a ticket, it is pasted into a message. So on that path
# every refusal names POSITIONS -- which column, which row -- and never
# a value. These are those forms. They are separate builders rather than
# a flag inside the ones above because a message a reader can act on is
# written, not assembled, and because the profiler's own wording then
# stays byte for byte what it was.


def checked_file_readers_disagree_about_a_name(
    path: str, position: int
) -> str:
    """Message for the two passes finding different names, by position."""
    return (
        f"synthtwin read {path} twice and the two readings do not agree "
        f"about the name of column number {position}. There are two "
        f"usual causes. Either something else was writing to the file "
        f"while synthtwin was reading it -- make sure nothing else is "
        f"using the file and run the command again -- or that name is "
        f"written in a way the two readers read differently, which a "
        f"stray carriage return, a zero byte, or a quotation mark that "
        f"was never closed will do. Open the file in your spreadsheet "
        f"program, save it again choosing 'CSV UTF-8', and run the "
        f"command again. synthtwin refuses to check a file it could not "
        f"read the same way twice, and it does not print what it found "
        f"in the file: this file may not be your own table."
    )


def checked_file_readers_disagree_about_a_value(
    path: str, row: int, position: int
) -> str:
    """Message for the two passes finding different values, by position."""
    return (
        f"synthtwin read {path} with two separate readers and they do "
        f"not agree about the value in row {row}, column number "
        f"{position}. Rows are counted after the first row, leaving out "
        f"blank lines. There are two usual causes. Either something else "
        f"was writing to the file while synthtwin was reading it -- make "
        f"sure nothing else is using the file and run the command again "
        f"-- or that part of the file is written in a way the two "
        f"readers read differently, which a stray carriage return, a "
        f"zero byte, or a quotation mark that was never closed will do. "
        f"Open the file in your spreadsheet program, save it again "
        f"choosing 'CSV UTF-8', and run the command again. synthtwin "
        f"refuses to check a file it could not read the same way twice, "
        f"and it does not print what it found in the file: this file may "
        f"not be your own table."
    )


def checked_file_unreadable_as_csv(path: str) -> str:
    """Message for a checked file the CSV reader could not make sense of.

    The profiler's form of this quotes the reader's own account of what
    went wrong, and that account can carry a piece of the file with it --
    a byte it stopped at, a fragment of a line. Here it is left out and
    the shape of the trouble is stated instead.
    """
    return (
        f"The file {path} could not be read as a CSV table. synthtwin "
        f"reads comma-separated files with one row per line and "
        f"quotation marks around any value that contains a comma. A "
        f"quotation mark that was never closed is the usual cause. Open "
        f"the file in your spreadsheet program, save it again choosing "
        f"'CSV UTF-8', and run the command again. synthtwin does not "
        f"print what it found in the file: this file may not be your "
        f"own table."
    )


def ragged_rows(
    path: str,
    expected: int,
    offenders: list[tuple[int, int]],
    total: int,
    delimiter: str = "a comma",
    rows: int = 0,
) -> str:
    """Message for rows whose value count differs from the header's.

    ``offenders`` holds up to three (data-row number, value count)
    pairs; ``total`` is the full count of such rows; ``delimiter`` names
    the character the file's fields were read as separated by; ``rows``,
    where given, the rows read after the first.

    LINES UNDER THE TABLE ARE NO QUOTING FAULT (lane ZOO-X). Where every
    such row is one of the file's last rows -- they number at most the
    offenders listed, and they are the last ``total`` of ``rows`` -- they
    are a note or a footer a report writes under its table (`Report
    generated ...`), and the message says so and asks for them to be
    deleted, a row of totals above them too, where it used to say that a
    value needs quotation marks, which sent a person hunting for a comma
    that is not there.
    """
    described = [f"row {number} has {count}" for number, count in offenders]
    listed = _listed(described)
    tail = "" if total <= len(offenders) else f" ({total} rows in total)"
    last = [number for number, _count in offenders]
    if rows > 0 and 0 < total == len(offenders) and last == list(range(rows - total + 1, rows + 1)):
        return (
            f"The last {total} line(s) of {path} hold fewer or more values "
            f"than the {expected} columns its first row names: {listed}. "
            f"Lines at the end of a file that do not fit its columns are "
            f"usually a note, a footer or a total written under the table "
            f"by the program that saved it, not rows of the table. Open the "
            f"file in your spreadsheet program, delete those last lines -- "
            f"and a row of totals just above them, if there is one, since "
            f"synthtwin would read it as a row of your table -- save it, "
            f"and run the command again."
        )
    return (
        f"The rows in {path} do not all have the same number of "
        f"values. The first row names {expected} columns, but {listed}"
        f"{tail}. Rows are counted after the first row, leaving out "
        f"blank lines. A row with too few or too many values usually "
        f"means a value contains {delimiter} and needs quotation marks "
        f"around it. {_CHECK_AND_RETRY}"
    )


def total_row_under_the_table(path: str) -> str:
    """Message for a file whose last row is a row of totals (lane ZOO-X).

    The last row, and no other, opens with a word naming a total
    (`dialect.TOTAL_WORDS`). Read as a row of the table, its sums become
    the largest values of their columns by far. Nothing of the row is
    shown: the message names the file and what to do.
    """
    return (
        f"The last row of {path} opens with a word that names a total, "
        f"and no other row does: it looks like a row of totals written "
        f"under the table, as a report saves one, rather than a row of "
        f"your table. Read as a row, its sums would become the largest "
        f"values of their columns by far, and the twin would be drawn to "
        f"them. Open the file in your spreadsheet program, delete that "
        f"last row, save it, and run the command again."
    )


# The ways one row can differ from the others only by the delimiter
# that closes it (plan P4-D387), for `trailing_delimiter_uneven`.
ROW_LACKS_THE_TRAILING_DELIMITER = 0
ROW_HAS_A_VALUE_AFTER_THE_LAST_DELIMITER = 1
ROW_CARRIES_A_TRAILING_DELIMITER = 2
# A row whose last field, where the other rows close, is an empty value
# in quotation marks (Codex's review of landing R5, item 2).
ROW_ENDS_IN_A_QUOTED_EMPTY_VALUE = 3


def trailing_delimiter_uneven(
    path: str,
    offenders: list[tuple[int, int]],
    total: int,
    delimiter: str = "a comma",
) -> str:
    """Message for rows that differ from the others only by a trailing delimiter.

    A TRAILING DELIMITER THE ROWS DO NOT ALL CARRY (plan P4-D387, lane
    R5's repair). Where the rows end in a delimiter with nothing after
    it (or the first row does and the rows do not), the reader takes
    that delimiter as closing the row, not as opening a column. A row
    that breaks the pattern used to be refused as `ragged_rows`, whose
    sentence -- "names 4 columns, but row 51 has 4", "needs quotation
    marks" -- contradicted itself and gave the wrong reason. This one
    names the real reason. ``offenders`` holds up to three (data-row
    number, kind) pairs, the kind one of the three constants above;
    ``total`` is the full count of such rows.
    """
    described: list[str] = []
    header_side = False
    quoted = False
    # "a semicolon" names the character; "the semicolon" points at one.
    bare = delimiter[2:] if delimiter[:2] == "a " else delimiter
    for number, kind in offenders:
        if kind == ROW_LACKS_THE_TRAILING_DELIMITER:
            described += [f"row {number} does not end in {delimiter}"]
        elif kind == ROW_HAS_A_VALUE_AFTER_THE_LAST_DELIMITER:
            described += [
                f"row {number} has a value after the {bare} "
                f"that ends the other rows"
            ]
        elif kind == ROW_ENDS_IN_A_QUOTED_EMPTY_VALUE:
            quoted = True
            described += [
                f'row {number} ends in an empty value in quotation marks ("")'
            ]
        else:
            header_side = True
            described += [f"row {number} ends in {delimiter}"]
    listed = _listed(described)
    tail = "" if total <= len(offenders) else f" ({total} rows in total)"
    if quoted:
        # A QUOTED EMPTY VALUE WHERE THE OTHER ROWS CLOSE (Codex's
        # review of landing R5, item 2): `""` is a value, so the row
        # holds one more than the rows that close, and a twin, which
        # writes an empty value bare, would end it like them.
        return (
            f"Rows of {path} end in {delimiter} with nothing after it, "
            f"which reads as ending the row, but {listed}{tail}. That "
            f"empty value cannot be told apart from the rows that end in "
            f"{delimiter} once it is written without its quotation marks. "
            f"Rows are counted after the first row, leaving out blank "
            f'lines. Make every row end the same way: take the "" off, or '
            f"name a column for it in the first row and write it on every "
            f"row. {_CHECK_AND_RETRY}"
        )
    if header_side:
        lead = (
            f"The first row of {path} ends in {delimiter} and the rows "
            f"after it do not, so that delimiter was read as ending the "
            f"row rather than starting a column, but {listed}"
        )
    else:
        lead = (
            f"The rows of {path} end in {delimiter} with nothing after "
            f"it, so that delimiter was read as ending each row rather "
            f"than starting a column, but {listed}"
        )
    return (
        f"{lead}{tail}. Rows are counted after the first row, leaving out "
        f"blank lines. Make every row end the same way, with {delimiter} "
        f"at the end of every row or of none. {_CHECK_AND_RETRY}"
    )


def quoted_empty_name_over_an_empty_column(path: str, delimiter: str = "a comma") -> str:
    """Message for a first row ending in a quoted empty name no row fills.

    A QUOTED EMPTY NAME OVER NOTHING (Codex's review of landing R5, item
    2). `a;b;""` over rows `1;2;` or `1;2` names a third column that
    holds no value. Read that way, its twin writes the empty name
    without its quotation marks, `a;b;`, which reads as the delimiter
    that ends the row: the twin would read as two columns and the table
    as three. Read the other way, the quotation marks would be lost. The
    file is refused with the reason rather than read either way.
    """
    return (
        f'The first row of {path} ends in an empty name in quotation '
        f'marks (""), and no row after it holds a value under that name. '
        f"Written without the quotation marks, that row would end in "
        f"{delimiter} with nothing after it, which reads as ending the "
        f"row, so a twin could not be read the way this file is. Give "
        f'the last column a name, or take the "" off the end of the first '
        f"row. {_CHECK_AND_RETRY}"
    )


def twin_not_writable_in_encoding(encoding: str) -> str:
    """Message for a twin holding a character its table's encoding lacks."""
    return (
        f"The twin could not be written as {encoding}, the encoding your "
        f"table was read with: one of its cells holds a character that "
        f"encoding has no byte for. This means a mistake in synthtwin; "
        f"please report it. Nothing has been written."
    )


def blank_line_in_one_column(path: str, row: int) -> str:
    """Message for a blank line in a table that has only one column."""
    return (
        f"There is an empty line in {path} just before row {row}, and "
        f"the table has only one column. synthtwin cannot tell whether "
        f"that line is a record whose one value is missing or simply a "
        f"blank line left in the file. Reading it either way would "
        f"change how many records the description says the table has. "
        f"If it is a record with a missing value, write two quotation "
        f'marks ("") on that line; if it is a blank line, delete it. '
        f"Then run the command again."
    )


def field_too_long(path: str, limit: int) -> str:
    """Message for a single value longer than the reader's limit."""
    return (
        f"One value in {path} is longer than {limit} characters, which "
        f"is more text than synthtwin will read in a single value. "
        f"This usually means a quotation mark is missing somewhere, so "
        f"the reader kept going to the end of the file looking for the "
        f"closing one. {_CHECK_AND_RETRY}"
    )


def unreadable_as_csv(path: str, detail: str) -> str:
    """Message for a file the CSV reader could not make sense of."""
    return (
        f"The file {path} could not be read as a CSV table "
        f"({_shown(detail)}). "
        f"synthtwin reads comma-separated files with one row per line "
        f"and quotation marks around any value that contains a comma. "
        f"{_CHECK_AND_RETRY}"
    )


def readers_disagree(path: str, first: str, second: str) -> str:
    """Message for the two reading passes not agreeing (P1-D3)."""
    return (
        f"synthtwin read {path} twice and got two different answers: "
        f"{first}, then {second}. That usually means the file changed "
        f"while it was being read. Make sure nothing else is writing "
        f"to the file, then run the command again. synthtwin refuses "
        f"to describe a table it could not read the same way twice."
    )


def out_of_memory(path: str, size_bytes: int) -> str:
    """Message for a table too large for the memory available."""
    megabytes = size_bytes // (1024 * 1024)
    return (
        f"There was not enough memory to read {path} ({megabytes} MB "
        f"on disk, and a table takes several times its file size in "
        f"memory). Close other programs and try again, or use a "
        f"smaller extract of the table. Take rows spread through the "
        f"whole file, or a random sample of rows -- not the first rows, "
        f"which describe only one part of a table that is sorted. "
        f"Reading very large files in pieces is planned but not built "
        f"yet."
    )


def out_of_memory_while_describing(path: str) -> str:
    """Message for memory exhausted after the table was read."""
    return (
        f"There was not enough memory to finish describing {path}. "
        f"Close other programs and try again, or run synthtwin on a "
        f"smaller extract of the table. Take rows spread through the "
        f"whole file, or a random sample of rows -- not the first rows: "
        f"if the table is sorted by date, by place, or by how ill "
        f"people were, the first rows describe only one part of it and "
        f"the twin would be wrong in the same way. Describing very "
        f"large files in pieces is planned but not built yet."
    )


def _about(count: int) -> str:
    """A count read from a glance, as a person reads an estimate: three figures kept, the rest noughts (1,234,567 -> 1,230,000)."""
    if count < 1000:
        return f"{count:,}"
    places = len(f"{count}") - 3
    return f"{(count // 10 ** places) * 10 ** places:,}"


def _sized(path: str, rows: int, columns: int, glanced: bool) -> str:
    """The opening sentence of the start-of-run check's words: the table's size, said as an estimate where it was glanced at."""
    if glanced:
        return (
            f"The table {path} holds about {_about(rows)} rows and {_about(columns)} columns "
            f"(read from its first lines and its size on disk)."
        )
    return f"The description {path} is of a table of {rows:,} rows and {columns:,} columns."


def _hours_said(whole: str, covered: "tuple[str, ...]") -> str:
    """The start-of-run check's sentence of hours (lane MEM): what the steps weighed take together, or '' where no hours are given.

    ``whole`` is a duration in words (`sizing.hours`); ``covered`` the
    steps' words, in the order a person runs them: one step is "this step",
    several are named.
    """
    if not whole:
        return ""
    if len(covered) > 1:
        named = ""
        for place, words in enumerate(covered):
            between = "" if place == 0 else (" and " if place == len(covered) - 1 else ", ")
            named = f"{named}{between}{words}"
        return (
            f" All its steps together -- {named} -- would take {whole} on a computer as fast as "
            f"the one synthtwin was measured on (a slower one takes longer)."
        )
    return (
        f" This step would take {whole} on a computer as fast as the one synthtwin was measured "
        f"on (a slower one takes longer)."
    )


# What each answer of the start-of-run check is called in words (lane MEM),
# under the words `sizing.room_of` gives it (`sizing.ROOM_FITS`,
# `ROOM_CLOSE_OTHERS`, `ROOM_DOES_NOT_FIT`; the two are held equal by
# `tests/test_start_check_words.py`).
ROOM_WORDS = {
    "fits": "it fits",
    "fits-if-others-closed": "it fits only if other programs are closed",
    "does-not-fit": "it does not fit",
}


def _rooms_said(rooms: "tuple[tuple[int, str], ...]") -> str:
    """What a run meets on computers of each memory, in one sentence (lane MEM): 'On a computer of 8 GB it does not fit; on 16 GB ...'.

    ``rooms`` holds (a memory in GB, its answer's word, `ROOM_WORDS`), the
    memories rising (`sizing.rooms_on_sold`). Neighbours of the same answer
    are said together ('8 or 16 GB', '8 to 64 GB'); the last, where the run
    fits there, is said with 'or more'. '' for no memory.
    """
    groups: "list[tuple[int, int, int, str]]" = []
    for size, room in rooms:
        if groups and groups[-1][3] == room:
            first, _last, many, _same = groups[-1]
            groups[-1] = (first, size, many + 1, room)
        else:
            groups += [(size, size, 1, room)]
    said = ""
    for place, (first, last, many, room) in enumerate(groups):
        if place == len(groups) - 1 and room == "fits":
            memory = f"{first} GB or more"
        elif many == 1:
            memory = f"{first} GB"
        elif many == 2:
            memory = f"{first} or {last} GB"
        else:
            memory = f"{first} to {last} GB"
        words = ROOM_WORDS[room] if room in ROOM_WORDS else "it is not known whether it fits"
        said = f"{said}; on {memory} {words}" if said else f"On a computer of {memory} {words}"
    return f"{said}." if said else ""


# THE MEMORY A LIMIT GRANTS (lane ENV). On a shared computer -- a notebook
# session, a batch job, a container -- the start-of-run check weighs a run
# against the limit that system sets on this run (`computer.memory_limit`)
# where it is smaller than the computer's own memory, and its words say so:
# what the run may use, who sets it, what the computer has, and to ask for
# more memory for the session or job rather than to buy a computer.
LIMIT_SETTERS = "a notebook session, a batch job or a container"


def _limit_said(allowed: str, bound: str) -> str:
    """The phrase naming a limit (lane ENV): '6.0 GB of memory, a limit the system it runs under sets (...); the computer itself has 384.0 GB'."""
    return (
        f"{allowed} of memory, a limit the system it runs under sets ({LIMIT_SETTERS}); the computer "
        f"itself has {bound}"
    )


def too_large_for_this_computer(
    path: str, rows: int, columns: int, glanced: bool, doing: str,
    needed: str, installed: str, budget: str, least: str, written: str,
    short: str = "", whole: str = "", covered: "tuple[str, ...]" = (), fewer: int = -1,
    open_least: str = "", sold: str = "", bound: str = "",
) -> str:
    """Message for a run whose predicted memory passes this computer's limit, before any work (lanes SCALE and MEM).

    WHAT IT NEEDS, WHAT THIS COMPUTER HAS, WHAT HAPPENS, WHAT TO DO. The
    start-of-run check (`sizing`) predicts a step's peak memory from the
    table's rows, columns and cells and stops a run whose step would pass
    the share of this computer's installed memory one step may take, before
    the hours of work rather than after them: the run would really fail.
    ``path`` is the path as `cli._shown` shows it; ``glanced`` says the rows
    and columns were read from the file's first lines and its size on disk
    (so they are said as estimates), otherwise they are the description's;
    ``doing`` is the step in words; ``needed``, ``installed``, ``budget``
    and ``least`` are sizes in words (`sizing.gigabytes`); ``written`` says
    what stands on disk. Lane MEM's numbers, each said only where given:
    ``short``, how much memory is missing; ``whole`` and ``covered``, the
    hours of the steps weighed and their words (`_hours_said`); ``fewer``,
    how many of the ``columns`` fit this computer at this many rows (0: not
    one; -1: not given, `sizing.columns_that_fit`); ``open_least``, the
    memory on which the run fits with the usual programs open; ``sold``,
    the least memory computers are sold with that holds it. Lane ENV:
    ``bound``, where given, is the computer's own memory and ``installed``
    the smaller limit the system running this process sets on it (a
    notebook session, a batch job, a container): the words say the run may
    use ``installed``, who sets it and what the computer has, and ask for a
    session or job with at least ``least``. It names the planned
    low-memory mode as planned and not built, and promises it no date. It
    carries no cell of the table: a path the person typed, and counts.
    """
    if not isinstance(doing, str):
        raise TypeError("internal check: a step's words were not text")
    if bound:
        return _too_large_for_the_limit(
            path, rows, columns, glanced, doing, needed, installed, budget, least, written,
            short, whole, covered, fewer, bound,
        )
    missing = f": about {short} too little" if short else ""
    computer = f" (that is, a computer sold with {sold})" if sold else ""
    open_too = (
        f", or one of at least {open_least} to keep other programs open beside it"
        if open_least and open_least != least else ""
    )
    if fewer > 0:
        columns_said = (
            f" At this many rows about {fewer:,} of its {columns:,} columns fit this computer: keep only "
            f"the columns your analysis needs, saved as a table of their own, and describe that."
        )
    elif fewer == 0:
        columns_said = " At this many rows even one column would not fit this computer, so fewer columns alone will not do."
    else:
        columns_said = " Or keep only the columns your analysis needs, saved as a table of their own, and describe that."
    return (
        f"{_sized(path, rows, columns, glanced)} {doing[:1].upper()}{doing[1:]} would need "
        f"about {needed} of memory at its peak.{_hours_said(whole, covered)} It does not fit on "
        f"this computer: this computer has {installed} in all, of which synthtwin lets one step "
        f"take at most {budget}, leaving the rest to the computer itself{missing}. So it stops "
        f"here, before the work starts, rather than run for hours and fail. {written} Please run "
        f"it on a computer with at least {least} of memory{computer}{open_too}.{columns_said} Or "
        f"describe a random sample of the rows -- not the first rows, which describe only one part "
        f"of a sorted table -- knowing that the twin then has the sample's number of rows. A "
        f"low-memory mode, which would read the table from the disk in pieces so that a computer "
        f"like this one could hold it, is planned but does not exist yet: no setting today makes "
        f"this run fit this computer."
    )


def _too_large_for_the_limit(
    path: str, rows: int, columns: int, glanced: bool, doing: str,
    needed: str, allowed: str, budget: str, least: str, written: str,
    short: str, whole: str, covered: "tuple[str, ...]", fewer: int, bound: str,
) -> str:
    """`too_large_for_this_computer` where the memory weighed is a limit set on this run alone (lane ENV): ``allowed`` of a computer of ``bound``."""
    if not isinstance(doing, str):
        raise TypeError("internal check: a step's words were not text")
    missing = f": about {short} too little" if short else ""
    if fewer > 0:
        columns_said = (
            f" At this many rows about {fewer:,} of its {columns:,} columns fit in {allowed}: keep only "
            f"the columns your analysis needs, saved as a table of their own, and describe that."
        )
    elif fewer == 0:
        columns_said = f" At this many rows even one column would not fit in {allowed}, so fewer columns alone will not do."
    else:
        columns_said = " Or keep only the columns your analysis needs, saved as a table of their own, and describe that."
    return (
        f"{_sized(path, rows, columns, glanced)} {doing[:1].upper()}{doing[1:]} would need "
        f"about {needed} of memory at its peak.{_hours_said(whole, covered)} It does not fit: this "
        f"run may use {_limit_said(allowed, bound)}. synthtwin lets one step take at most {budget} "
        f"of the {allowed}, leaving the rest to the programs beside it{missing}. So it stops here, "
        f"before the work starts, rather than run for hours and be stopped by that system. {written} "
        f"Please ask for a session or a job with at least {least} of memory, and run it there.{columns_said} "
        f"Or describe a random sample of the rows -- not the first rows, which describe only one part "
        f"of a sorted table -- knowing that the twin then has the sample's number of rows. A "
        f"low-memory mode, which would read the table from the disk in pieces so that less memory "
        f"could hold it, is planned but does not exist yet: no setting today makes this run fit in "
        f"{allowed}."
    )


def close_other_programs(
    path: str, rows: int, columns: int, glanced: bool, doing: str,
    needed: str, installed: str, usual: str, open_least: str, sold: str,
    whole: str = "", covered: "tuple[str, ...]" = (),
) -> str:
    """Caution for a run that fits this computer only with the other programs closed, before any work (lane MEM).

    WHAT IT NEEDS, WHAT THIS COMPUTER HAS, WHAT HAPPENS, WHAT TO DO. The
    step's expected peak (`sizing`) is within the share of the installed
    memory one step may take, and past what is left once the computer
    itself and the programs people keep open beside a long run hold
    ``usual`` (`sizing.USUAL_PROGRAMS_BYTES`, `sizing.open_room_of`). The
    run starts, as before; the person is told to close those programs and
    how to stop. ``doing`` is the step in words; ``needed``, ``installed``,
    ``usual`` and ``open_least`` are sizes in words (`sizing.gigabytes`,
    `sizing.gigabytes_up`); ``sold`` the memory computers are sold with
    that holds the run with those programs open ('' past the largest);
    ``whole`` and ``covered`` as `_hours_said`. It carries no cell of the
    table: a path the person typed, and counts.
    """
    if not isinstance(doing, str):
        raise TypeError("internal check: a step's words were not text")
    computer = f" (that is, a computer sold with {sold})" if sold else ""
    return (
        f"{_sized(path, rows, columns, glanced)} {doing[:1].upper()}{doing[1:]} needs about "
        f"{needed} of memory at its peak.{_hours_said(whole, covered)} This computer has "
        f"{installed} in all, so it fits only if other programs are closed: the computer itself "
        f"and the programs people keep open beside a long run (a web browser, e-mail, office "
        f"programs) take about {usual} of their own. The run starts now. Please close the other "
        f"programs now and keep them closed until the run ends. If the computer still slows to a "
        f"crawl, stop the run (press Ctrl+C) and run it on a computer with at least {open_least} "
        f"of memory{computer}, or keep only the columns your analysis needs, saved as a table of "
        f"their own, and describe that."
    )


def memory_not_read(
    path: str, rows: int, columns: int, glanced: bool, doing: str,
    needed: str, rooms: "tuple[tuple[int, str], ...]", least: str, open_least: str,
    most: str = "", whole: str = "", covered: "tuple[str, ...]" = (),
) -> str:
    """Caution for a run whose computer's memory cannot be read and which an ordinary 8 GB computer cannot hold with its programs open, before any work (lane MEM).

    WHAT IT NEEDS, HOW TO READ WHAT THIS COMPUTER HAS, WHAT HAPPENS ON EACH,
    WHAT TO DO. synthtwin cannot read the installed memory on Windows
    (`computer.installed_memory`), so nothing is decided and the run starts;
    the person is told the need, where Windows shows the memory, and what a
    computer of each common memory does with the run (``rooms``,
    `sizing.rooms_on_sold`, said by `_rooms_said`): below ``least`` it
    does not fit, below ``open_least`` only with other programs closed.
    ``most``, where given, is the peak at most (what a table's first lines
    cannot show, or a size never measured). ``doing`` is the step in
    words; the sizes are in words (`sizing.gigabytes`, `sizing.gigabytes_up`);
    ``whole`` and ``covered`` as `_hours_said`. It names the planned
    low-memory mode as planned and not built. It carries no cell of the
    table: a path the person typed, and counts.
    """
    if not isinstance(doing, str):
        raise TypeError("internal check: a step's words were not text")
    could = (
        f" It could need up to {most}: a table's first lines cannot show everything that costs "
        f"memory, and a size never measured is an extrapolation."
    ) if most else ""
    return (
        f"{_sized(path, rows, columns, glanced)} {doing[:1].upper()}{doing[1:]} needs about "
        f"{needed} of memory at its peak.{could}{_hours_said(whole, covered)} synthtwin cannot read "
        f"how much memory this computer has (on Windows it cannot); to see it, open Settings, then "
        f"System, then About, and read Installed RAM. {_rooms_said(rooms)} The run starts now. If "
        f"this computer has less than {least} of memory, please stop it now (press Ctrl+C) and run "
        f"it on a computer with more, or keep only the columns your analysis needs, saved as a "
        f"table of their own, and run synthtwin on that; a low-memory mode, which would read the table from "
        f"the disk in pieces, is planned but does not exist yet. If it has less than {open_least}, "
        f"close the other programs now and keep them closed until the run ends."
    )


def private_record_on_a_network_drive(folder: str, why: str, open_now: bool) -> str:
    """Caution, before any work, for a private folder on a network drive or another disk (lane NET).

    WHERE IT IS, THAT THE RUN GOES ON, WHY IT IS BEST AVOIDED, WHAT TO
    CHECK, WHAT TO DO. The owner's decision of 2026-12-01: a network drive
    is never refused. The inside record is written there all the same and
    the twin is drawn from it as from a record on this computer's own
    disk; the describe step says this at its start, before the table is
    read, and never only at its end. ``folder`` is the private folder as
    shown; ``why`` the reason (`inside.place_caution`); ``open_now``
    whether that folder shows open to other accounts
    (`inside.open_to_others`), which on a network drive is said here
    rather than refused. It names a folder and a reason, never a value of
    the table or of the record.
    """
    if not isinstance(why, str):
        raise TypeError("internal check: the reason was not text")
    shown = (
        " WARNING: the drive shows this folder, or synthtwin's secret file beside it, open to other accounts "
        "now, so other people on that drive may be able to read them: synthtwin sets them to yours alone where "
        "the drive allows it, and some network drives do not allow it."
    ) if open_now else ""
    return (
        f"Your private synthtwin folder, {folder}, is on a network drive or another disk: {why}. The private "
        f"model of this table, which the twin is drawn from, will be written there, and the "
        f"run goes on as it would on this computer's own disk. A network drive is best avoided for it all "
        f"the same: the model holds your real table in detail and must stay inside the protected data "
        f"area, and a network drive may be seen by other people or kept in copies (backups, snapshots) "
        f"beyond this computer.{shown} Please check that this folder is yours alone and lies inside the "
        f"protected data area. To keep the model on this computer's own disk instead, stop now (press "
        f"Ctrl+C), point the variable XDG_DATA_HOME (on Windows, LOCALAPPDATA) at a private folder on that disk, and run the command "
        f"again; the manual says how."
    )


def data_on_a_network_drive(what: str, path: str, share: str) -> str:
    r"""Caution, before any work, for a table or folder on a Windows mapped network drive (lane NET).

    The owner's rule of 2026-12-01: warn, never block, on a network drive.
    The locality gate lets a drive letter Windows resolves to its share
    through (`paths.network_share`), and the run goes on; this says so at
    its start: where the data is, that a network drive is best avoided,
    and what to check. ``what`` is "table" or "output folder", ``path`` the
    path as shown, ``share`` its ``\\server\share``. It names a path and a
    share, never a value of the table.
    """
    if not isinstance(share, str):
        raise TypeError("internal check: the share was not text")
    return (
        f"The {what} {path} is on a network drive: Windows reaches it over the network, on the share {share}. "
        f"synthtwin reads and writes it there as on this computer's own disk, and the run goes on. A network drive "
        f"is best avoided for real data and for the files synthtwin writes from it: they must stay inside the "
        f"protected data area, and a network drive may be seen by other people or kept in copies (backups, "
        f"snapshots) beyond this computer. Please check that the share is private to you and lies inside the "
        f"protected data area; if you can, copy the table into a folder on this computer's own disk (for example "
        f"C:\\Users\\YOU\\twin-work) and run it there."
    )


def may_not_fit_this_computer(
    path: str, rows: int, columns: int, glanced: bool, doing: str,
    expected: str, most: str, budget: str, least: str, unshown: bool, measured: bool,
    crowded: bool = False, allowed: str = "", bound: str = "",
) -> str:
    """Caution for a run whose expected peak fits this computer and whose peak at most does not, before any work (lane WIDE-2).

    WHAT IS KNOWN, WHAT IS NOT, WHAT TO DO. The start-of-run check
    (`sizing`) predicts a step's peak from what the table's opening shows;
    its peak AT MOST also counts what the opening cannot show (``unshown``:
    more columns whose cells all differ than the first lines show, or each
    person's rows typed by a key) and, past the sizes measured
    (``measured`` False), a wider margin; that peak passes this computer's
    limit. The run starts, and the person is told it may not fit and how
    to stop it. ``doing`` is the step in words; ``expected``, ``most``,
    ``budget`` and ``least`` are sizes in words (`sizing.gigabytes`).
    ``crowded`` (lane MEM): even the expected peak fits only with the other
    programs closed (`sizing.ROOM_CLOSE_OTHERS`), and the person is told to
    close them. Lane ENV: ``allowed`` and ``bound``, where given, are the
    limit the system running this process sets on it and the computer's own
    memory (`_limit_said`): the budget is said as a share of the limit, and
    the person is asked for a session or job with at least ``least``. It
    carries no cell of the table: a path the person typed, and counts.
    """
    if not isinstance(doing, str):
        raise TypeError("internal check: a step's words were not text")
    reasons = ""
    if unshown:
        reasons = (
            "if more of its columns hold a different value on nearly every row than its first "
            "lines show, or if it holds each person's rows typed by a key (an item, a test), it "
            f"could need up to {most}"
        )
    if not measured:
        reasons = (
            reasons + ("; and " if unshown else "")
            + "no table of this size was ever measured, so the figures are an extrapolation"
            + ("" if unshown else f", and it could need up to {most}")
        )
    closed = (
        " Even as expected it fits this computer only with the other programs closed: please close "
        "them now and keep them closed until the run ends."
    ) if crowded else ""
    if allowed and bound:
        return (
            f"{_sized(path, rows, columns, glanced)} {doing[:1].upper()}{doing[1:]} is expected to "
            f"need about {expected} of memory at its peak, within the {budget} synthtwin lets one "
            f"step take of what this run may use: {_limit_said(allowed, bound)}. But it MAY NOT FIT: "
            f"{reasons}.{closed} The run starts now. If that system stops it, or it slows to a crawl, "
            f"please ask for a session or a job with at least {least} of memory and run it there; or "
            f"keep only the columns your analysis needs, saved as a table of their own, and describe "
            f"that; or describe a random sample of the rows, not the first rows."
        )
    return (
        f"{_sized(path, rows, columns, glanced)} {doing[:1].upper()}{doing[1:]} is expected to "
        f"need about {expected} of memory at its peak, within the {budget} synthtwin lets one "
        f"step take on this computer. But it MAY NOT FIT: {reasons}.{closed} The run "
        f"starts now. If the computer slows to a crawl, please stop it (press Ctrl+C) and run it "
        f"on a computer with at least {least} of memory; or keep only the columns your analysis "
        f"needs, saved as a table of their own, and describe that; or describe a random sample "
        f"of the rows, not the first rows."
    )


def what_this_run_needs(
    path: str, rows: int, columns: int, glanced: bool, steps: "list[tuple[str, str, str]]",
    unread: str, installed: str = "", total: str = "", bound: str = "",
) -> str:
    """The words a terminal shows before a long run (lane SCALE): each step's time and peak memory, predicted.

    ``path`` is shown as `cli._shown` shows it; ``steps`` holds each
    step's words, its time and its peak memory in words (`sizing.hours`,
    `sizing.gigabytes`); ``unread`` is '' where this computer's memory
    was read, else the memory to compare it with: the person is then
    asked to stop a run their computer cannot hold. Lane MEM: ``total``,
    where given, is the steps' time together; ``installed``, where given,
    is this computer's memory in words, given where the run fits with the
    usual programs open (`sizing.ROOM_FITS`), and the person is told so.
    Lane ENV: ``bound``, where given beside ``installed``, is the computer's
    own memory, ``installed`` being the smaller limit set on this run
    (`_limit_said`).
    """
    parts = ""
    for words, time, memory in steps:
        parts = parts + ("; " if parts else "") + f"{words}, {time} and up to {memory} of memory"
    together = f"; {total} in all" if total else ""
    fits = (
        f" This computer has {installed} of memory: the run fits, with room left for other programs "
        f"beside it."
    ) if installed else ""
    if installed and bound:
        fits = f" This run may use {_limit_said(installed, bound)}: the run fits."
    said = (
        f"{_sized(path, rows, columns, glanced)} Expected on a computer as fast as the one "
        f"synthtwin was measured on (a slower one takes longer): {parts}{together}.{fits} Please "
        f"leave this window open until the run ends."
    )
    if unread:
        said = (
            f"{said} This computer's memory could not be read: if it has less than "
            f"{unread}, stop now (press Ctrl+C) and use a computer with more."
        )
    return said


def stopped_nested_too_deep(path: str) -> str:
    """Message for a run that one of synthtwin's own steps stopped from too deep inside.

    Python stops a program whose work is nested deeper than a fixed
    limit, and until plan P4-D380 a column of numbers written to full
    precision -- the hours between two times as seconds over 3,600 --
    reached that limit inside the description, and the person got a
    stack trace and no files. That step no longer nests, but a stack
    trace is never the way a run ends, so any step that still reaches
    the limit ends here: on the file the person typed, saying the fault
    is synthtwin's, because it is, and what to do next.
    """
    return (
        f"synthtwin stopped before it finished with {path}: one of its own "
        f"steps went deeper than the Python it runs on allows, and Python "
        f"stopped it. This is a fault in synthtwin itself, not in your "
        f"file, and running the same command again will stop the same "
        f"way. Please report it to the synthtwin maintainers with the "
        f"command you ran and how many rows the table has -- and please do "
        f"not include your data. Until it is repaired, describing a "
        f"smaller extract of the table, with rows spread through the whole "
        f"file rather than the first rows, may get past it."
    )


def cell_too_long_to_search(limit: int) -> str:
    """Message for a cell whose search for the number it holds was stopped at its bound.

    A cell reading as a number with text around it -- `14.2 g/dL`,
    `$1,250` -- is split into the text and the number by a search over
    its runs of figures, signs and marks (`taxonomy.affixed_split`), and
    since the Codex review of 3b-R0, item 2, that search reads at most
    ``limit`` characters of one cell rather than search on for minutes.
    Only a run of figures many thousands long reaches the bound. No
    character of the cell is placed here, and neither is its length.
    """
    return (
        f"synthtwin stopped before it finished describing the table: one "
        f"cell holds a run of figures, signs and spaces so long that "
        f"searching it for the number it holds would read more than "
        f"{limit:,} characters, which is the most synthtwin reads of one "
        f"cell. Nothing was written. Please check the table for a column "
        f"holding thousands of figures in one cell -- a long series of "
        f"readings or a code written into a single cell -- and describe "
        f"the table without that column, or with those cells split or "
        f"shortened, and run the command again."
    )


def publication_guard_stopped(where: str) -> str:
    """Message for a description carrying something it may not publish.

    `where` names the PLACE in the description -- `publication_notes[]
    .note`, `columns[].levels[].label` -- and never what stood there.
    The whole reason this run is stopping is that synthtwin could not
    account for that text, so showing it would publish to a screen what
    the guard is refusing to publish to a file (plan P2-D2).

    It says the fault is synthtwin's, because it is: no table can cause
    it, nothing about the file needs changing, and the only useful next
    step is to tell the people who can repair it.
    """
    return (
        f"synthtwin stopped before writing anything. While checking the "
        f"description it had just built, it found something at "
        f"'{where}' that its own publication rules do not account for, "
        f"and it will not write a description it cannot account for. "
        f"Nothing was written and your table was not changed. This is a "
        f"fault in synthtwin itself: no table causes it and there is "
        f"nothing to fix in your file. Please report it to the "
        f"synthtwin maintainers, with the quoted place above and the "
        f"command you ran -- and please do not include your data."
    )


# WHAT ONE COMMAND CALLS ITS OWN FILES (plan P2-D10).
#
# The write transaction serves every command that writes. `profile`
# reads a table and writes a profile beside a summary; `generate` reads
# that profile and writes a twin beside a report; `validate` reads the
# profile and one file and writes the quality report. The machinery is
# one piece of code and
# has to be -- two files or neither, every name looked at, every leftover
# named -- but the WORDS are not one set of words, and an inherited
# wording here is not a small blemish. A `generate` run that stopped
# would have told the person that their PROFILE could not be written,
# when the profile is the file they handed in and is the one file that
# run never writes to; and it would have sent them to check a table that
# is not part of that command at all. Somebody acting on either sentence
# looks at the wrong file, which is the whole cost of getting a message
# wrong.
#
# So the nouns are an argument. Each builder that needs them takes one
# `ArtifactWords` and defaults to the profiler's set, which is why every
# message the profiler produces is the same byte for byte as it was
# before this argument existed.
#
# The words live HERE, with every other message, rather than arriving
# from the module that composes the refusal: somebody who wants to know
# what a person reads reads this file and no other.


@dataclasses.dataclass(frozen=True)
class ArtifactWords:
    """What one command calls the files it writes and the file it was given.

    Guarantees:

    - Inputs: five pieces of text, each written out in one of the two
      sets below. Nothing here comes from a table, a profile, or
      anything else a run reads.
    - Determinism: a frozen record of constants, so the same set always
      composes the same message.
    - Errors raised: none.
    - Boundary: no value out of a user's file can reach one of these,
      because the only instances are the two module constants below and
      neither is built from anything a run read.

    The five, and exactly where each one lands:

    * ``produced`` -- what this command writes, as one noun: "The
      {produced} could not be written to ...", and "a file of the
      {produced}'s name is a link ...";
    * ``given`` -- what the person handed the command, as one noun:
      "... next to your {given}", and "... replaced your own {given} at
      ...";
    * ``new_file`` -- that same output named as a thing being written:
      "synthtwin stopped because writing {new_file} would have ...". It
      is a second field rather than a reuse of ``produced`` because the
      profiler's two sentences genuinely say two different words, and
      folding them together would have changed a message that no review
      asked to change;
    * ``loss`` -- one whole sentence saying what replacing ``given``
      would have cost. A sentence rather than a noun because what is
      lost differs in kind: a table is data nobody can rebuild, while a
      profile is the description a twin is built from;
    * ``mismatch`` -- one clause saying why this command's two files must
      never be left standing side by side from two different runs;
    * ``published`` -- the same output as the noun a sentence about what
      is on disk uses: "No new {published} was published", "... holds
      the new {published} this run produced", "... holds the
      {published} from before this run". It is a fourth spelling of the
      same file rather than a reuse of ``new_file`` because these
      sentences take no article, and folding them together would have
      moved a message no review asked to change;
    * ``working_holds`` -- one clause saying what a working file this
      command could not clear away is holding.

    THE LAST TWO ARRIVED WITH REVIEW ITEM P3-V4-F11, and the defect they
    close is the one this whole record exists for, found in the place it
    had not reached. A stopped `validate` run -- one that had installed
    a quality report and put the earlier one back -- told the person "No
    new description was published", about a command that writes no
    description and had just written a report. The words describing what
    is at each name were the same: a twin's own rollback said its twin
    file "holds the new description this run produced". Both sentences
    were composed here, from constants, with no way for the running
    command to say what it was actually writing.

    Four fields hold whole clauses or article-less nouns rather than one
    noun, and that is the deliberate choice. Substituting nouns into one
    fixed sentence would have forced every command to say the same thing
    about facts that are not the same, and a sentence that is
    grammatical and untrue is worse than three sentences.
    """

    produced: str
    given: str
    new_file: str
    loss: str
    mismatch: str
    published: str
    working_holds: str


# The profiler's set: the words every one of these messages used before
# they took an argument, unchanged to the byte.
PROFILE_WORDS = ArtifactWords(
    produced="profile",
    given="table",
    new_file="the description",
    loss="That would have destroyed the data you asked it to describe.",
    mismatch=(
        "a profile and a summary from two different runs do not describe "
        "the same table"
    ),
    published="description",
    working_holds="text taken from your table",
)

# The generator's set. `mismatch` says what actually goes wrong there:
# the report describes the twin beside it -- how well it matches, which
# columns were approximated, which warnings apply -- so a report from one
# run standing beside a twin from another describes a file that is not
# there.
TWIN_WORDS = ArtifactWords(
    produced="twin",
    given="profile",
    new_file="the twin",
    loss="That would have destroyed the description your twin is built from.",
    mismatch="a report from one run does not describe the twin from another",
    published="twin",
    # `generate` opens no table, so a working file of its own holds text
    # derived from the description it was handed and from nothing else.
    working_holds="text taken from the description your twin is built from",
)

# The validator's set (plan P3-D1). `validate` writes ONE file, so the
# transaction it uses is the one-target form and `mismatch` reads
# differently here from the two sets above: there is no second file this
# one has to match, and what a stale quality report contradicts is the
# FILE IT MEASURED. A report left standing from an earlier run states
# verdicts about bytes that are no longer at that name, which is the
# same failure -- a reader trusting a sentence about a file that is not
# there -- reached by a different route.
#
# `given` is the description rather than the measured file because that
# is the file the command is HANDED, exactly as `generate` is handed a
# description; the measured file is named by its own noun wherever a
# message needs to tell the two apart (`INPUT_MEASURED_FILE` below).
QUALITY_WORDS = ArtifactWords(
    produced="quality report",
    given="description",
    new_file="the quality report",
    loss=(
        "That would have destroyed the description the verdicts are "
        "measured against."
    ),
    mismatch=(
        "a quality report from one run does not describe the file "
        "another run measured"
    ),
    published="quality report",
    # A validate working file holds the report, which is counts and
    # measurements taken from the file that was checked -- and that file
    # may be the person's own table or may be a twin of it, which is why
    # this names what was measured rather than guessing which it was.
    working_holds=(
        "counts and measurements taken from the file synthtwin checked"
    ),
)

# The two files a `validate` run reads, as the nouns a refusal uses to
# say WHICH of them an output name would have landed on (plan P3-D1).
# One `ArtifactWords` carries one `given`, and this command is handed
# two files, so the second one is named here rather than by bending a
# record that exists to name one.
INPUT_DESCRIPTION = "description"
INPUT_MEASURED_FILE = "file you asked synthtwin to check"

# AND THE TWO A `profile` RUN MUST NOT LAND ITS THIRD FILE ON (review
# item L17b-R1-1). The questions file is written after the description
# and the summary and outside their transaction, so by the time it is
# written those two are real files of this run and the table is the
# person's own. All three are guarded, and a refusal has to say which
# one the output name reached: "your table" is the noun for the worst
# of the three, and it is the person's own words for it.
INPUT_TABLE = "table you asked synthtwin to describe"
INPUT_SUMMARY = "plain-language summary beside the description"


COULD_NOT_CHECK = (
    "synthtwin could not read what is at that name to see whether it is "
    "safe to write there"
)

# What one name on disk can be holding when a run stops part way. The
# caller LOOKS at the disk and passes one of these codes for each name;
# the words a person reads live here, with every other message.
#
# The codes distinguish states that an earlier version ran together,
# because the difference is exactly what a researcher needs: an old
# profile still in place, a new one, and a name that is empty because
# its file was moved aside and could not be put back are three
# different situations, and only one of them is safe to ignore (review
# item P1-R6-F5).
ON_DISK_BEFORE = "before"
ON_DISK_RESTORED = "restored"
ON_DISK_ABSENT = "absent"
ON_DISK_TAKEN_AWAY = "taken-away"
ON_DISK_NEW = "new"
ON_DISK_SET_ASIDE = "set-aside"
ON_DISK_WORKING = "working"
ON_DISK_EMPTY_WORKING = "empty-working"
# A working name synthtwin created and then could not examine. It is
# separate from `empty-working` because synthtwin cannot say the name
# still holds the empty file it made, and separate from `unchecked`
# because synthtwin DID make it -- which is what the reader needs in
# order to know whose file it is (review item P1-R7-F1).
ON_DISK_UNCERTAIN_WORKING = "uncertain-working"
# A working name synthtwin had CLAIMED and was in the middle of creating
# when the run stopped. Creating a file is one step for the operating
# system and two moments for this program -- the file appears, and only
# then does the creating call hand back -- so a run stopped in between
# holds a name it may or may not have made anything at.
#
# It is separate from `empty-working` because synthtwin cannot say it
# made this one, and separate from `uncertain-working` because that one
# IS synthtwin's for certain and only its condition is in doubt. The
# difference decides what happens next: a name in this state is NAMED to
# the person and never removed, because removing it would risk deleting
# a file that was already there under that name (review item P1-R8-F1).
ON_DISK_CLAIMED_WORKING = "claimed-working"
ON_DISK_UNCHECKED = "unchecked"
# A name that HAS a file, at a moment when synthtwin was moving the two
# names into place and stopped for a reason it did not foresee -- memory
# exhausted, or a person pressing Ctrl-C. Which of the run's files
# ended up here is exactly what the code that did not finish would have
# known. It is separate from `unchecked` because the name WAS examined,
# and separate from `new`, `before` and `set-aside` because any of those
# would be a guess presented as a fact (review item P1-R7-F1).
ON_DISK_UNSETTLED = "unsettled"


def _on_disk_words(words: "ArtifactWords") -> "dict[str, str]":
    """What each on-disk code says, for the command that is running.

    Three of these name the file the RUNNING COMMAND writes and one
    says what a working file holds, so the table is built from that
    command's own nouns rather than written out once with the
    profiler's (review item P3-V4-F11).

    Guarantees:

    - Inputs: one `ArtifactWords`, whose fields are module constants of
      this file; nothing here comes from a table, a profile, or
      anything else a run reads.
    - Determinism: a fixed function of that record.
    - Errors raised: none.
    - Boundary: no value out of a user's file can reach one of these.
    """
    return {
        ON_DISK_BEFORE: "the file that was there before this run, unchanged",
        ON_DISK_RESTORED: "the file that was there before this run, put back",
        ON_DISK_ABSENT: (
            "nothing -- there is no file of that name, just as before "
            "this run"
        ),
        ON_DISK_TAKEN_AWAY: (
            "nothing -- the file that was there before this run was moved "
            "aside and could not be put back"
        ),
        # THESE THREE NAME THE FILE THIS COMMAND WRITES, and used to
        # name a description whichever command was running (review item
        # P3-V4-F11). The profiler's set fills them with exactly the
        # words that stood here before, so nothing a `profile` run
        # prints moved.
        ON_DISK_NEW: f"the new {words.published} this run produced",
        ON_DISK_SET_ASIDE: (
            f"the {words.published} from before this run, which synthtwin "
            f"moved here and could not move back"
        ),
        ON_DISK_WORKING: (
            f"a working file synthtwin could not clear away; it holds "
            f"{words.working_holds}"
        ),
        ON_DISK_EMPTY_WORKING: (
            "an empty working file synthtwin could not clear away; it holds "
            "nothing"
        ),
        ON_DISK_UNCERTAIN_WORKING: (
            "something synthtwin made for its own use, wrote nothing into, "
            "and could not clear away or examine afterwards"
        ),
        ON_DISK_CLAIMED_WORKING: (
            "something at a working name synthtwin had claimed and was still "
            "creating when the run stopped. synthtwin wrote nothing into it "
            "and did not remove it, because it cannot tell whether it made "
            "this file or whether the name was already taken by something "
            "else; please look at it before you delete it"
        ),
        ON_DISK_UNCHECKED: "not known: synthtwin could not check this name",
        ON_DISK_UNSETTLED: (
            "a file -- but synthtwin stopped while it was moving these "
            "names into place, so it cannot say which of this run's files "
            "ended up here; look at every name in this message before you "
            "use or delete any of them"
        ),
    }


_UNKNOWN_STATE = "not known: synthtwin could not say what is there"


def _stated(
    on_disk: "list[tuple[str, str]]", words: "ArtifactWords"
) -> str:
    """One clause per name: the path, then what is at it now.

    Each pair is a path and one of the ON_DISK_ codes above. A code
    this module does not recognize is reported as unknown rather than
    dropped: a message about what is on disk must never quietly leave a
    file out.

    ``words`` names the file the running command writes, because three
    of those codes are about that file and used to say "description"
    whichever command was running (review item P3-V4-F11).
    """
    table = _on_disk_words(words)
    text = ""
    for path, code in on_disk:
        said = _UNKNOWN_STATE
        if code in table:
            said = table[code]
        piece = f"{_shown(path)} holds {said}"
        if not text:
            text = piece
        else:
            text = f"{text}; {piece}"
    return text


def _anything_is_there(on_disk: "list[tuple[str, str]]") -> bool:
    """True when at least one of these names holds a file right now."""
    for _path, code in on_disk:
        if code == ON_DISK_ABSENT or code == ON_DISK_TAKEN_AWAY:
            continue
        return True
    return False


def nothing_was_written(
    stubborn: list[str],
    on_disk: "list[tuple[str, str]] | None" = None,
    words: ArtifactWords = PROFILE_WORDS,
) -> str:
    """Say what is on disk after a run that published no new output.

    ``words`` names the file THIS command writes (review item
    P3-V4-F11). It used to say "description" whichever command was
    running, so a stopped `validate` run that had put an earlier
    quality report back told the person no new description was
    published -- naming a file that command never writes, about a run
    that had just written a report. The default is the profiler's set,
    so every sentence a stopped `profile` run prints is the same byte
    for byte as it was before this argument existed.

    ``on_disk`` carries one (path, code) pair for every name the run
    could have changed -- the two output names first, then any working
    file left behind -- where each code is one of the ON_DISK_ constants
    above and the caller has LOOKED at the disk to arrive at it.

    ``stubborn`` names working files that would not go away, for a
    caller that has not looked; a caller that passes ``on_disk``
    describes those same files there, with what each one holds.

    The sentence never claims a clean failure it did not check. The
    earlier version said "both files are as they were before" whatever
    had happened, and said working files "hold no description of your
    table" even when one held a full profile (review item P1-R6-F5).
    """
    if on_disk:
        tail = "Check each one before you use it."
        if not _anything_is_there(on_disk):
            tail = "There is nothing left to clear up."
        return (
            f"No new {words.published} was published. This is what is at "
            f"each name now: {_stated(on_disk, words)}. {tail}"
        )
    if stubborn:
        listed = _listed(stubborn)
        return (
            f"No new {words.published} was published, and synthtwin could "
            f"not clear away its own working file(s): {listed}. Check "
            f"each one -- a working file can hold {words.working_holds} "
            f"-- and delete it when you have."
        )
    return (
        f"No new {words.published} was published. synthtwin did not check "
        f"the output name(s) afterwards, so please look at each one "
        f"before you use it."
    )


def rollback_failed(
    left: list[str],
    on_disk: "list[tuple[str, str]] | None" = None,
    words: ArtifactWords = PROFILE_WORDS,
) -> str:
    """Say what is on disk after a run that could not undo its own work.

    The first two parameters mean exactly what they mean in
    ``nothing_was_written``. This wording is for the case where the
    files on disk no longer match what was there before the run and
    synthtwin could not put them back -- so it names each one and says
    which run its contents came from.

    ``words`` names the files for the command that is running. Its
    ``mismatch`` clause closes the message -- the instruction has to say
    why the files must not be left as they are, and that reason is not
    the same for a profile beside a summary as it is for a twin beside a
    report -- and its ``published`` noun names what each name is holding
    (review item P3-V4-F11): a rollback of a `generate` run used to say
    that the twin's own name "holds the new description this run
    produced". Left out, the profiler's set is used, which is the
    wording this message has always had.
    """
    if on_disk:
        return (
            f"synthtwin could not put things back as they were. This is "
            f"what is at each name now: {_stated(on_disk, words)}. Check "
            f"each one before you use it, and finish by hand what "
            f"synthtwin could not: {words.mismatch}."
        )
    listed = _listed(left)
    return (
        f"synthtwin could not put things back as they were, so these "
        f"files are left: {listed}. Check each one before using it: it "
        f"may hold the {words.published} from this run or from an "
        f"earlier one."
    )


def working_name_unavailable(
    target: str, tried: list[str], attempts: int
) -> str:
    """Message for working names beside an output that are all taken."""
    listed = _listed(tried)
    return (
        f"synthtwin could not make itself a working file beside {target}. "
        f"It writes each file under a working name first and moves it "
        f"into place only once the whole file is on disk, and all "
        f"{attempts} working names it tried are already taken (the first "
        f"of them: {listed}). synthtwin never writes over a file it did "
        f"not create, so it stopped instead. Those files are usually "
        f"left over from a run that was interrupted: check what they "
        f"are, move or delete them, and run the command again."
    )


def output_folder_missing(
    path: str, words: ArtifactWords = PROFILE_WORDS
) -> str:
    """Message for an output folder that does not exist.

    ``words`` decides both nouns: what the command would have written
    there, and what the person's own file is called, since the advice
    for leaving the option out is "next to the file you gave me". Left
    out, the profiler's words are used, which is the wording this
    message has always had.
    """
    return (
        f"The folder {path} does not exist, so synthtwin cannot write "
        f"the {words.produced} there. Create the folder first, or leave "
        f"the option out to write the {words.produced} next to your "
        f"{words.given}."
    )


def output_not_writable(
    path: str, detail: str, words: ArtifactWords = PROFILE_WORDS
) -> str:
    """Message for an output location that could not be written.

    ``words`` decides which file this says could not be written. It
    matters more here than anywhere else in the catalog, because this is
    the message almost every stop inside the write transaction ends up
    composing: a `generate` run that told somebody their PROFILE could
    not be written would be naming the one file that run never writes
    to, and sending them to look at it. Left out, the profiler's word is
    used, which is the wording this message has always had.
    """
    return (
        f"The {words.produced} could not be written to {path} "
        f"({_shown(detail)}). "
        f"Please check that you have permission to write there and "
        f"that the file is not open in another program, then run the "
        f"command again."
    )


def output_is_a_folder(path: str) -> str:
    """Message for an output target that a folder already occupies."""
    return (
        f"synthtwin cannot write to {path}, because a folder of that "
        f"name is already there. Move or rename the folder, or use the "
        f"option for a different output folder, then run the command "
        f"again."
    )


def output_would_replace_the_table(
    path: str, words: ArtifactWords = PROFILE_WORDS
) -> str:
    """Message for an output target that IS the file the person gave.

    The name of this builder is the profiler's: there, the file being
    protected is the user's own table, and that is what the name says.
    Under ``words`` it protects whichever file the running command was
    handed -- the table for `profile`, the profile document for
    `generate` -- because the rule is the same one in both: nothing
    synthtwin writes may land on the file it was asked to read. The name
    was left alone so that every caller and every catalog entry written
    against it keeps working; the words a person reads are the ones that
    change.

    All four of ``words``'s remaining pieces land here: what would have
    been replaced, what writing it was, what that would have cost, and
    whose name the stray link is wearing.
    """
    return (
        f"synthtwin stopped because writing {words.new_file} would have "
        f"replaced your own {words.given} at {path}. {words.loss} This "
        f"usually means a file of the {words.produced}'s name is a link "
        f"pointing back at the {words.given}. Remove that link, or use "
        f"the option for a different output folder, then run the command "
        f"again. Nothing was written."
    )


def output_would_replace_an_input(
    path: str, source: str, words: ArtifactWords = PROFILE_WORDS
) -> str:
    """Message for an output name that leads back to one of two inputs.

    `output_would_replace_the_table` above protects the ONE file its
    command was handed. `validate` is handed two -- the description and
    the file it measures -- and a report written over either of them is
    the same accident with two different costs, so the refusal has to
    say which one it caught (plan P3-D1). ``source`` is one of the two
    nouns written out beside `QUALITY_WORDS`, never a value out of a
    file: on this path the measured file may not be the reader's own
    table, and a refusal travels as freely as a report does.

    ``words`` supplies what would have been written. The remaining
    fields of the record are not used here on purpose: `loss` and
    `given` speak about one handed-in file, and this message's whole
    job is that there are two.
    """
    return (
        f"synthtwin stopped because writing {words.new_file} would have "
        f"replaced the {source} at {path}. Both files a check reads have "
        f"to still be there when it finishes, so synthtwin wrote nothing. "
        f"This usually means a file of the {words.produced}'s name is a "
        f"link pointing back at one of them. Remove that link, or use "
        f"the option for a different output folder, then run the command "
        f"again. Nothing was written."
    )


def output_is_not_a_plain_file(path: str) -> str:
    """Message for an output target that is not an ordinary file."""
    return (
        f"synthtwin cannot write to {path}, because something that is "
        f"not an ordinary file is already there -- a pipe, a device, or "
        f"another special entry. Writing to it could send your "
        f"real-derived description somewhere you cannot see. Remove it, "
        f"or use the option for a different output folder, then run the "
        f"command again."
    )


def outputs_are_the_same_file(first: str, second: str) -> str:
    """Message for two output targets that are one file underneath."""
    return (
        f"synthtwin stopped because {first} and {second} are two names "
        f"for the same file. Writing both would leave you with only one "
        f"of them and no way to tell which. This usually means one name "
        f"is a link to the other. Remove that link, or use the option "
        f"for a different output folder, then run the command again. "
        f"Nothing was written."
    )


def unknown_column_named(purpose: str, name: str, known: list[str]) -> str:
    """Message for an option naming a column the table does not have."""
    shown = _listed(known[:10])
    more = "" if len(known) <= 10 else f", and {len(known) - 10} more"
    return (
        f"You asked synthtwin to treat a column called '{_shown(name)}' as "
        f"{purpose}, but this table has no column with that name. Its "
        f"columns are: {shown}{more}. Check the spelling and run the "
        f"command again. Nothing was written."
    )


def delimiter_not_supported(given: str) -> str:
    """Message for a --delimiter value this format cannot read (plan P4-D110)."""
    return (
        f"--delimiter takes one of four characters, but {given} was "
        f"given. It says which character separates the columns of your "
        f"file: a comma, a semicolon, a vertical bar, or a tab. Please "
        f"run the command again with --delimiter followed by ',' or "
        f"';' or '|', or by the word tab, each in quotation marks where "
        f"your command line needs them. Nothing was read and nothing "
        f"was written."
    )


def delimiter_declared_against_the_file(
    path: str, declared: str, written: str
) -> str:
    """Message for a --delimiter the file's own separator line contradicts."""
    return (
        f"You said the columns of {path} are separated by {declared}, "
        f"and the file's first line says they are separated by "
        f"{written}: that line is the separator line a spreadsheet "
        f"writes to name the character it used. synthtwin will not "
        f"choose between the two. If the file is right, run the command "
        f"again without --delimiter; if it is not, the file itself "
        f"needs correcting first. Nothing was written."
    )


def delimiter_declared_on_a_workbook(path: str) -> str:
    """Message for a --delimiter given on a workbook (plan P4-D110)."""
    return (
        f"{path} is a workbook, and a workbook keeps its values in "
        f"cells, so there is no character between its columns to "
        f"declare. Please run the command again without --delimiter. "
        f"Nothing was written."
    )


def metadata_rows_not_supported(given: str) -> str:
    """Message for a --metadata-rows value this format cannot carry."""
    return (
        f"--metadata-rows takes 0 or 2, but {given} was given. It says "
        f"how many rows immediately under your column names DESCRIBE "
        f"those columns rather than holding a record -- the two rows a "
        f"survey export writes, a question wording and a row of "
        f"ImportId markers. A description can carry two such rows or "
        f"none, so those are the two answers. Please run the command "
        f"again with --metadata-rows 2, or with the option left out "
        f"altogether: every row under your column names is then read as "
        f"a record of your table, which is what it is unless you say "
        f"otherwise."
    )


def floor_not_positive(given: str) -> str:
    """Message for a small-cell floor that is not a positive whole number.

    IT SAYS WHAT THE DEFAULT BUYS IN THE UNIT IT IS COUNTED IN (review of
    2026-09-23, finding 6). It read "so none is small enough to point at
    one person", and the floor counts ROWS (plan P4-D348): twelve visits
    of one patient clear a floor of eleven. The sentence now names the
    rows the default covers and stops there.
    """
    return (
        f"The smallest group size must be a whole number of 1 or more, "
        f"but {given} was given. Give a whole number, or leave the "
        f"option out altogether to use the default of "
        f"{parsing.DEFAULT_SMALL_CELL_FLOOR}: no group named in the "
        f"profile then covers fewer than "
        f"{parsing.DEFAULT_SMALL_CELL_FLOOR} rows. That counts rows and "
        f"not people, so where your table holds several rows per person "
        f"a group of {parsing.DEFAULT_SMALL_CELL_FLOOR} rows can still "
        f"be one person's."
    )


def the_table_is_below_the_floor(
    rows: int, people: int, column: str, floor: int
) -> str:
    """Message for a table under the owner's table floor (plan P4-D425).

    The owner, 2026-10-22: "we don't make twins of small tables". THE
    MINIMUM SIZES AS THE OWNER'S POLICY, THIS TABLE'S ROWS AND PEOPLE,
    WHY, WHAT TO DO, AND THAT NOTHING WAS WRITTEN, in words a person who
    is not a statistician can act on and that a statistician would sign.
    The why claims no more than holds (skeptic 1 of lane POP, item 5;
    Codex's review, item 1): a count is published only when it covers at
    least the smallest group of this run (``floor``: 11, or more if the
    person raised it with --smallest-group; never lower, the owner,
    2026-10-23), counted in people where a column names the person and
    in rows where none does; the fewer rows or people, the MORE counts
    fall under it -- not "most", which is false
    just under the floor for a column of a few common levels.

    ``people`` and ``column`` are given where a declared or answered
    person column repeats (``column`` names it, as the person typed or
    answered it); 0 and empty where the rows were counted. ``people`` is
    the floor's count, spellings merged (`parsing.subject_key`).

    Guarantees: a fixed function of the four; one paragraph. Raises
    nothing. No I/O of any kind.
    """
    held = f"{rows:,} rows that hold a value"
    if column:
        held = (
            f"{held} and {_people_said(people)}, counted by "
            f"'{_shown(column)}': rows whose values of it are written "
            f"alike, apart from case, spaces, punctuation and leading "
            f"zeros, are one person, and rows holding no value of it "
            f"count as one person between them"
        )
    return (
        f"synthtwin makes twins of large tables only, and this table is "
        f"below its floor. The floor, a policy for every table synthtwin "
        f"twins, is {parsing.TABLE_ROW_FLOOR:,} rows that hold a value "
        f"and, where one person has several rows, "
        f"{parsing.TABLE_PEOPLE_FLOOR:,} people. This table holds "
        f"{held}. Why: synthtwin publishes a count only when it covers "
        f"at least the smallest group, {floor} (11, or more if you raised "
        f"it with --smallest-group), counted in people where a column names "
        f"the person and in rows where none does; the fewer rows or people "
        f"a table has, the more of its counts -- rare categories, and cells of "
        f"two or more columns taken together -- fall under it and are "
        f"pooled or withheld, so an analysis run on the twin stands less "
        f"well on the real table, and small groups are where a published "
        f"fact can point to one person. What you can do: describe the "
        f"whole extract rather than a sample of it, or combine sites or "
        f"years into one table, and run the command again. A row counts "
        f"only when it holds a value: one whose every cell this run reads "
        f"as no value -- a blank, a spelling that means no value, a "
        f"number declared with --missing-value, or a stand-in such as "
        f"-999 -- is counted nowhere. Nothing was written."
    )


def floor_under_the_minimum(given: str) -> str:
    """Message for `--smallest-group` typed under the floor of 11.

    THE OWNER'S FLOOR OF 11 IS A MINIMUM (plan P4-D426, the owner's
    answer of 2026-10-23): the option may raise the floor, never lower
    it, so that every file a run writes keeps decision D7's promise that
    the twin may be shared freely. IT NAMES THE UNIT THE FLOOR COUNTS
    (Codex's review of lane MIN, item 2; plan P4-D348's qualification,
    which SECURITY.md requires of every such sentence): rows, and people
    as well where the person column is known (plan P4-D406), so where one person has
    several rows and nobody has said whose they are, a group of 11 rows
    can still be one person's. The command is refused before
    anything is read or written, with code 2, as every other unusable
    option is. ``given`` is the number as typed, already shown through
    the display boundary. Nothing of any table reaches it.
    """
    return (
        f"The smallest group size can be raised but not lowered: {given} "
        f"was given, and the least it can be is "
        f"{parsing.DEFAULT_SMALL_CELL_FLOOR}. synthtwin names no group "
        f"smaller than {parsing.DEFAULT_SMALL_CELL_FLOOR} in what it "
        f"writes. A group is counted in rows, and in people as well where "
        f"synthtwin knows which column names the person (you named it "
        f"with --identifier, or answered its question) -- so where one "
        f"person has several rows and no column says whose they are, a "
        f"group of "
        f"{parsing.DEFAULT_SMALL_CELL_FLOOR} rows can still be one "
        f"person's. Nothing was read or written. Give a whole number of "
        f"{parsing.DEFAULT_SMALL_CELL_FLOOR} or more -- for example "
        f"--smallest-group 20 leaves out every group of fewer than 20 -- "
        f"or leave the option out to use "
        f"{parsing.DEFAULT_SMALL_CELL_FLOOR}."
    )


def floor_not_a_whole_number(given: str) -> str:
    """Message for `--smallest-group` followed by something not a number.

    It was argparse's own line ("invalid int value") until plan P4-D426,
    which copied the text as typed past the display boundary and named
    no next step. ``given`` is the text as typed, already shown through
    the display boundary; nothing of any table reaches it.
    """
    return (
        f"The smallest group size must be a whole number written in "
        f"figures, but {given} was given. Nothing was read or written. "
        f"Give a whole number of {parsing.DEFAULT_SMALL_CELL_FLOOR} or "
        f"more, or leave the option out to use "
        f"{parsing.DEFAULT_SMALL_CELL_FLOOR}."
    )


def description_floor_under_the_minimum(
    shown: str, floor: int, building: bool
) -> str:
    """Message for a description written under a floor lowered below 11.

    A description written by a version before plan P4-D426 may record a
    smallest group size under 11, which `--smallest-group` allowed then.
    It MAY name such groups -- a column whose every value many rows share
    names none -- so the message says "may" (Codex's review of lane MIN,
    item 2); the number it records is what is judged, because only a
    walk of the real table could say more. HIPAA FIRST, the plan's
    decision: `generate` will not build a twin from it, because the twin
    would hold every group it names, however small, and the owner's
    decision D7 lets a twin be shared freely; and
    `validate` will not check a file against it, because its report
    would quote those groups and the checked file's own counts at that
    size. Both are refused before anything is written. ``shown`` is the
    description's path through the display boundary, ``floor`` the size
    it records, ``building`` True for `generate`. Nothing of the table
    reaches it beyond that number.
    """
    refused = "build a twin from it" if building else "check a file against it"
    return (
        f"{shown} was written with the smallest group size lowered to "
        f"{floor}, which an earlier version of synthtwin allowed and this "
        f"one does not: it may name groups smaller than "
        f"{parsing.DEFAULT_SMALL_CELL_FLOOR}, which can be small enough to "
        f"point at one person, so synthtwin will not {refused}. Nothing was "
        f"written. "
        f"Describe the table again with  synthtwin profile  (the smallest "
        f"group size is then {parsing.DEFAULT_SMALL_CELL_FLOOR}, or the "
        f"larger number you give) and use the new description; delete "
        f"this description and every file made from it before any of "
        f"them goes anywhere."
    )


def the_population_is_too_small(count: int, unit: str, column: str) -> str:
    """Message for a table with too few rows, or too few people, to describe.

    WHAT HAPPENED, THE COUNT AND THE LINE, WHAT TO DO, AND THAT NOTHING
    WAS WRITTEN (plan P4-D341). The population floor is the one refusal
    that is about the SIZE of somebody's table rather than about
    anything they typed, so it has to say why a size is the reason:
    every count a description publishes is a count over the population
    it was taken from, and under a hundred there are not enough people
    in the table for those counts to describe a population at all
    rather than the individuals in it.

    IT NAMES THE COLUMN WHERE THE PEOPLE WERE COUNTED, or nothing where
    the rows were counted. That name is one the person typed after
    `--identifier`, so it carries nothing of the table that they did
    not put on the command line themselves.

    AND IT SAYS WHICH ROWS WERE COUNTED (repair of landing 3.2). The
    count is the rows that HOLD A VALUE and not the rows the reader
    returned, so somebody looking at a file of a hundred lines and
    reading "20 rows" here is owed the reason in the same breath: the
    other eighty hold nothing this run READS as a value, and every count
    a description would publish over them is a count over twenty.

    "NOTHING THIS RUN READS AS A VALUE" IS WIDER THAN BLANK, and the
    sentence said blank until the review of stage 3 (floor item 3). The
    census now asks the same five passes the description asks, so the
    eighty rows may be blank, may hold a spelling this format reads as
    "no value", may hold a number the person named with
    `--missing-value`, or may hold a stand-in this run judged for itself
    -- `-999` among readings, `9999-12-31` among dates, `-999 mg` among
    amounts. A person told only about blanks would look at eighty cells
    of `-999` and think the message was about another file.

    Guarantees: accepts the population, the word it was counted in, and
    the column the people were counted by (empty where the rows were
    counted); returns one paragraph. Determinism: a fixed function of
    the three. Raises nothing. No I/O of any kind.
    """
    # Never '1 people' (lane EZ-a, plan P4-D479).
    counted = "1 person" if count == 1 and unit == "people" else f"{count} {unit}"
    by = (
        " Check that this is the table you meant to describe and that "
        "it was read the way you expect: the count above is the rows "
        "that HOLD A VALUE, and a row counts nowhere when this run "
        "reads every cell of it as no value -- a blank, a spelling that "
        "means no value, a number declared with --missing-value, or a "
        "stand-in this run judged for itself, such as -999 among "
        "readings or 9999-12-31 among dates -- and --first-row data "
        "adds one where your first line is a record rather than the "
        "column names."
    )
    if column:
        by = (
            f" The people were counted by '{_shown(column)}', the "
            f"column you named with --identifier: rows sharing a value "
            f"of it are one person, rows holding no value of it count "
            f"as one person between them, and a row that holds no value "
            f"in ANY column counts as nobody at all. Check that this is "
            f"the column you meant, and that the values in it are "
            f"written the same way on every row of one person."
        )
    return (
        f"This table holds {counted}, and synthtwin describes a table "
        f"of {parsing.POPULATION_FLOOR} {unit} or more.{by} Every count "
        f"a description publishes is a count over the population it was "
        f"taken from, and below {parsing.POPULATION_FLOOR} {unit} those "
        f"counts describe the individuals in the table rather than a "
        f"population: a larger smallest group size cannot repair that, "
        f"because the whole table is already smaller than the groups a "
        f"description is meant to be read as. Then describe the fuller "
        f"table, or pool it with the rest of the data it belongs to, "
        f"and run the command again. Nothing was written."
    )


def column_declared_twice(name: str) -> str:
    """Message for a column named as BOTH a record number and a code.

    The two declarations ask for opposite things -- one publishes none
    of the column's values, the other publishes its distribution -- so
    the pair is refused rather than ranked. Ranking them would mean
    guessing which the person meant, and the guess would be invisible
    in the profile that came out.
    """
    return (
        f"The column '{_shown(name)}' was named with both --identifier "
        f"and --code, and those ask for opposite things. --identifier "
        f"publishes none of a column's values, which is what a record "
        f"number needs. --code publishes which values are common and how "
        f"many rows carried each, which is what a coding system needs. "
        f"synthtwin will not choose between them for you. Name the "
        f"column once, with whichever of the two you meant, and run the "
        f"command again. Nothing was written."
    )


def a_declared_value_reads_two_ways(spelling: str, option: str) -> str:
    """Message for a declared VALUE whose number depends on the grammar.

    THE ONE COMBINATION `--decimal-comma` CANNOT BE HONEST ABOUT (plan
    amendment for P4-D26; review item P4-G3-R7-F1). `--decimal-comma`
    names COLUMNS. `--keep-value` and `--missing-value` name VALUES and
    reach every column in the table. A spelling whose number depends on
    which grammar reads it therefore means one thing on a declared
    column and another everywhere else -- and the description has one
    settings block in which to record what was declared.

    That is not a defect in any one function. It was carried for a
    while as a residual on the argument that the consequence was
    conservative -- a column's obligations withheld rather than
    checked -- and THAT ARGUMENT WAS WRONG, which is why this refusal
    exists. The count can fall on either side: two spellings that are
    one number under the ordinary grammar and two under the comma one
    make the recovery look complete when it is not, and the checked
    file then receives MISSED verdicts on presence, role and its
    numbers, against a description that is correct about all three.

    So the pair is refused. What a person loses is the ability to name
    a "no value" word that is itself grammar-dependent; what they keep
    is every word that is not -- `NA`, `unknown`, `-999`, and any
    spelling reading the same way under both.
    """
    return (
        f"You named the value '{_shown(spelling)}' with {option}, and "
        f"you also used --decimal-comma. Those cannot both be acted "
        f"on: '{_shown(spelling)}' is one number when a column's "
        f"numbers are written with a comma for the decimal point and a "
        f"different number everywhere else, so synthtwin cannot record "
        f"what you meant by it. The description has one place to say "
        f"what a declared value is, and this value would need two. "
        f"Choose a word that means the same thing either way -- a word "
        f"with no digits in it, such as 'NA' or 'unknown', or a whole "
        f"number such as -999 -- and run the command again. Nothing "
        f"was written."
    )


def the_comma_declaration_was_answered_away(name: str) -> str:
    """Message when an ANSWER withdraws a `--decimal-comma` column.

    The command line refuses `--decimal-comma` beside `--code` or
    `--identifier`, because both silence the numeric reading and the
    declaration would be accepted and then ignored. A question answered
    after the table is read can create the same pair, and the answer is
    the newer statement -- the person has just been asked directly what
    the column holds. So the comma declaration is dropped rather than
    the run refused, and it is said out loud, because a declaration
    that quietly stops applying is the thing this whole family of
    checks exists to prevent.
    """
    return (
        f"You named the column '{_shown(name)}' with --decimal-comma, "
        f"and then answered that it holds codes or record numbers. "
        f"Those cannot both be acted on: the comma reading is only "
        f"used for columns read as numbers, and your answer says this "
        f"column is not read as numbers. synthtwin has taken your "
        f"answer and dropped the --decimal-comma for this column, so "
        f"its values are kept exactly as your file writes them. If "
        f"that is wrong, run the command again with --decimal-comma "
        f"and answer that the column holds measurements."
    )


def the_twelve_hour_declaration_did_not_reach(name: str, role: str) -> str:
    """Message when `--twelve-hour` names a column it cannot change (landing T1).

    NOT A REFUSAL, for the comma declaration's reason: the declaration
    reaches a column read as clock times, or as dates with a clock, whose
    clock writes no AM or PM, and which columns those are is known only
    once the table is read.
    """
    return (
        f"The column '{_shown(name)}' was named with --twelve-hour, but "
        f"synthtwin read it as {role}, and that declaration only changes "
        f"a column of times of day -- alone, or after a date -- written "
        f"without AM or PM. Nothing about this column was read on a "
        f"12-hour clock. The description that was written is correct "
        f"about everything else, and says which columns were declared. "
        f"Check that the name is the column you meant, and run the "
        f"command again without --twelve-hour for this one."
    )


def the_twelve_hour_declaration_did_not_reach_in_part(name: str) -> str:
    """Message when `--twelve-hour` names a layout column read in part (the Codex review of landing I3a, item 2).

    NOT A REFUSAL, for the same reason as
    `the_twelve_hour_declaration_did_not_reach`: which cells are written
    short of a full date and time is known only once the table is read.
    """
    return (
        f"The column '{_shown(name)}' was named with --twelve-hour, and "
        f"synthtwin read it as dates with a time of day written without AM "
        f"or PM, but some of its cells are written short of the full date "
        f"and time -- without their seconds, say -- and a column read that "
        f"way is read on the 24-hour clock only: a 12-hour reading of it is "
        f"not supported, so 12:15 in it is a quarter past noon, in the "
        f"description and in its twin. The description that was written is "
        f"correct about everything else, and says which columns were "
        f"declared. Run the command again without --twelve-hour for this "
        f"one."
    )


def century_not_supported(given: str) -> str:
    """Message for a --century value that is not COLUMN=YEAR with a window it offers (landing R2a)."""
    return (
        f"--century takes a column's name, an equals sign and the first "
        f"year of the century its two-figure years lie in, but {given} was "
        f"given. The years it can take are 1930 (years 1930 to 2029), 1940 "
        f"(1940 to 2039) and 1900 (1900 to 1999); without the option a "
        f"two-figure year is read in 1969 to 2068. Please run the command "
        f"again with, for example, --century birth_date=1930. Nothing was "
        f"read and nothing was written."
    )


def the_dates_declaration_did_not_reach(name: str, role: str) -> str:
    """Message when `--date-column` names a column it cannot read as dates (landing R2c).

    NOT A REFUSAL, for the century declaration's reason: whether half of a
    column's values read as dates is known only once the table is read.
    """
    return (
        f"The column '{_shown(name)}' was named with --date-column, but "
        f"fewer than half of its values read as dates written one way, so "
        f"synthtwin read it as {role}. The description that was written is "
        f"correct about everything else, and says which columns were "
        f"declared. Check that the name is the column you meant, and run "
        f"the command again without --date-column for this one."
    )


def the_dates_declared_are_hidden(name: str, reason: str) -> str:
    """Message when `--date-column` names a column that reads as dates and is held all the same (plan P4-D653).

    ``reason`` is the description's own evidence for the column. It was told
    that "fewer than half of its values read as dates", which was untrue: 73
    in 100 did, and one year of few people was the reason.
    """
    return (
        f"The column '{_shown(name)}' was named with --date-column, and its "
        f"values do read as dates, but synthtwin shows none of them and the "
        f"twin writes made-up dates in it. The reason: {reason}. The answer "
        f"was not wrong, and nothing needs to be run again for it. Please "
        f"check any result that uses these dates on your real table."
    )


def the_century_declaration_did_not_reach(name: str, role: str) -> str:
    """Message when `--century` names a column it cannot change (landing R2a).

    NOT A REFUSAL, for the comma declaration's reason: which columns write
    their dates with two-figure years is known only once the table is read.

    IT SAYS WHAT THE RUN TOOK AND NOTHING IT DID NOT MEASURE (skeptic 1 of
    landing R2a, item 1): the column was not read as dates written with
    two-figure years, and it was read as ``role``. It said "with no
    two-figure year" before, which was false of a column of such dates the
    declaration had moved off the member that read them; since that repair
    a declared century reads every cell the member read, and this is said
    only of a column the run did not read as such dates at all.
    """
    return (
        f"The column '{_shown(name)}' was named with --century, but "
        f"synthtwin did not read it as dates whose years are written with "
        f"two figures: it read it as {role}, and that declaration only "
        f"changes a column of such dates. Nothing about this column was "
        f"read in the century you gave. The description that was written "
        f"is correct about everything else, and says which columns were "
        f"declared. Check that the name is the column you meant, and run "
        f"the command again without --century for this one."
    )


def the_twelve_hour_style_was_held_back(name: str) -> str:
    """Message when `--twelve-hour` was honoured but its written clock is pooled (the T1 review's item 9).

    NOT A REFUSAL, and not the notice of a declaration that reached
    nothing: the cells were read as the person declared, and only the
    word naming how the column writes its clock was held back, because
    too few rows write it -- the stated limit of plan P4-D370, under
    which that twin writes the 24-hour clock.
    """
    return (
        f"The column '{_shown(name)}' was named with --twelve-hour, and its "
        f"times were read that way. Too few of its rows write a time for "
        f"the description to name how they are written, so it does not "
        f"say which clock that is, and the twin writes these times on a "
        f"24-hour clock. Keep --twelve-hour: it was used. Check that code "
        f"reading this column's times on the twin allows for either "
        f"clock."
    )


def the_date_codes_answer_reached_nothing(name: str) -> str:
    """Message when an answer about a column's codes finds none (plan P4-D381).

    The questions file names a column and not its codes, so the codes
    are found again in the table the run opens -- and where the table or
    the other options changed since the file was written, the column may
    no longer read as dates or times beside a few repeated codes. NOT A
    REFUSAL, for the comma declaration's reason: nothing is wrong with
    the person's file, and the column is described as it reads.
    """
    return (
        f"You answered in the questions file about the codes in the "
        f"column '{_shown(name)}', but synthtwin no longer sees that "
        f"column as dates or times beside a few repeated spellings, so "
        f"that answer declared nothing and the column is described the "
        f"way it reads. If your table or your options changed since the "
        f"questions file was written, run the command again without "
        f"--answers and read the questions file it writes."
    )


def the_date_codes_answer_left_typed_words(
    name: str, option: str, count: int
) -> str:
    """Message when an answer about a column's codes leaves typed words as they were.

    The run that reads the answer finds the column's codes again, and
    takes the reading whose codes are the ones the question described --
    under the declarations typed on its own command line, or with the
    typed words a code of the column would match taken out
    (`asking.date_codes_answered`). Where neither is described, the
    table or the options changed since the file was written, and the
    typed words stand: one typed after ``option`` that says the opposite
    of the answer, which the question may have counted, is left as typed
    and the person is told so (the Codex review of lane R1, item 5,
    where thirty cells stayed missing without a word). NOT A REFUSAL,
    for `the_date_codes_answer_reached_nothing`'s reason. It names how
    many words, and no word: the person typed them.
    """
    words = "a word" if count == 1 else f"{count} words"
    them = "it" if count == 1 else "them"
    return (
        f"Your answer in the questions file about the codes in the column "
        f"'{_shown(name)}' did not reach {words} you typed after {option}, "
        f"so {them} stayed as you typed {them}: the codes in that column no "
        f"longer look as the question described them, so synthtwin cannot "
        f"tell whether your answer was about {them}. If it was, take {them} "
        f"out of the command and run the command again with --answers."
    )


def answered_codes_contradict_each_other(path: str, clash: str) -> str:
    """Message when two answers make one spelling a value and 'no value' (plan P4-D381).

    One column's codes answered `missing` and another's `real-value` can
    name the same spelling, and `--missing-value` and `--keep-value`
    both reach every column of the table -- so the pair is the same
    contradiction the command line refuses, arriving by the questions
    file, and it is refused the same way rather than ranked.
    """
    return (
        f"Your answers in {path} say one spelling is both a value and "
        f"'no value': {clash}. One column's codes were answered 'missing' "
        f"and another's 'real-value', and a spelling is read the same way "
        f"in every column of your table. Change one of the two answers "
        f"and run the command again. Nothing was written."
    )


def one_column_answered_both_ways(path: str, name: str) -> str:
    """Message when one column's codes are answered `missing` AND `real-value`.

    An edited questions file can carry two entries for one column (the
    Codex review of lane R1, item 8): one answered that its codes stand
    for a missing date, the other that they are values of their own.
    The run took the first and dropped the second without a word, so
    the pair is refused as the command line refuses `--missing-value`
    beside `--keep-value` on one spelling, rather than ranked.
    """
    return (
        f"Your answers in {path} say two things about the codes in the "
        f"column '{_shown(name)}': one entry answers 'missing' and another "
        f"answers 'real-value'. synthtwin will not choose between them. "
        f"Leave one of the two answers blank and run the command again. "
        f"Nothing was written."
    )


def measurement_answered_both_ways(path: str, name: str, measurement: str) -> str:
    """Message when one measurement of a long table is answered two ways (lane IN-4c, plan P4-D514).

    An edited questions file can carry two entries for one measurement of
    a value column under `measurements_asked`; taking either would drop
    the other without a word, so the pair is refused, as two answers about
    one column's codes are.
    """
    return (
        f"Your answers in {path} say two things about the measurement "
        f"'{_shown(measurement)}' of the column '{_shown(name)}': two entries "
        f"give it different answers. synthtwin will not choose between them. "
        f"Leave one of the two answers blank and run the command again. "
        f"Nothing was written."
    )


def answers_measurement_names_none(place: str) -> str:
    """One entry of the measurements a long table asks about lost its measurement's name (lane IN-4c, plan P4-D514)."""
    return (
        f"The question at {place} in the questions file has no measurement "
        f"name, so synthtwin cannot tell which measurement your answer is "
        f"about. The name belongs beside 'measurement'. {_ANSWER_IT_AGAIN}"
    )


def date_count_system_not_supported(given: str) -> str:
    """Message for a `--date-count` system that is not one of the twelve (landing R4).

    Refused before the table is opened, and it takes what the person
    typed, which is theirs already.
    """
    return (
        f"--date-count takes a column's name and then the system its "
        f"dates are counted in, but {given} is not one of the systems "
        f"synthtwin reads. They are excel-1900, excel-1904, "
        f"days-since-1960, seconds-since-1960, milliseconds-since-1960, "
        f"days-since-1970, seconds-since-1970, milliseconds-since-1970, "
        f"microseconds-since-1970, nanoseconds-since-1970, "
        f"days-since-1840 and seconds-since-1582. Please run the command "
        f"again with, for example, --date-count visit_day excel-1900. "
        f"Nothing was read and nothing was written."
    )


def the_date_count_declaration_did_not_reach(name: str, member: str) -> str:
    """Message when `--date-count` names a column whose cells did not read as such dates (landing R4).

    NOT A REFUSAL, for the comma declaration's reason: whether a column's
    cells are counts that name dates is known only once the table is
    read. AND THE COLUMN IS HELD (plan P4-D406, contract NF127; the
    orchestrator's ruling on lane HX2's second verify, item 3): read
    without the declaration its numbers would be those dates published
    as plain numbers, so on every table it publishes none of its values,
    and the description and the questions file say so too. The answer
    is the person's: the column's name, the system, or one way of
    writing its dates.
    """
    return (
        f"The column '{_shown(name)}' was named with --date-count as "
        f"dates counted as {member}, but its cells did not read as such "
        f"dates -- too few of them are counts that name a date, the "
        f"dates they name are too few to describe as dates, or the "
        f"figures after the point step between the units a date is "
        f"written to, as one to three figures of a day or tenths of a "
        f"second do, some cells are written as dates in text beside the "
        f"counts, or the counts are not written one way. A count that "
        f"names a date is that date all the same, so the column is held: "
        f"none of its values is published, the description treats it as "
        f"record numbers, and the twin writes made-up values there. The "
        f"description that was written is correct about everything else. "
        f"Check the column's name and the system; where its dates are "
        f"written two ways, write every one the same way -- all as counts "
        f"in one spelling, or all as text -- and run the command again."
    )


def the_clock_figures_answer_was_not_taken(name: str) -> str:
    """Message when a `clock-figures` answer would write a spelling the table reads as no value (lane TR, plan P4-D473).

    NOT A REFUSAL, and the column is NOT held (Codex's review of lane TR,
    item 2): the answer is valid for the cells, but each time written as
    figures takes its fraction of a second as noughts, and some such
    spelling is one the table names as no value, so the twin would write
    those times as missing cells -- every present cell, where they all
    fall on that second. A form of figures has no other spelling of the
    same time, so the answer is not taken and the column is read as it
    was before it. The message names no value of the column.
    """
    return (
        f"The column '{_shown(name)}' was answered as clock times written "
        f"as figures, but written that way -- each fraction of a second as "
        f"noughts, as the twin writes it -- some of its times would be "
        f"spelled exactly as a value this table reads as no value (one "
        f"named with --missing-value, or by synthtwin's own list), so the "
        f"twin would write those times as missing cells. The answer was "
        f"not taken: the column is read as it was before it. To read it "
        f"as clock times, name the column's missing values with a "
        f"spelling no clock time is written in, and run the command again."
    )


def the_comma_declaration_did_not_reach(name: str, role: str) -> str:
    """Message when `--decimal-comma` lands on a role it cannot help.

    NOT A REFUSAL, because nothing has gone wrong with the person's
    file and a description was written. It is the loud remark
    principle 5 asks for: a column is never silently miscast, and this
    is the one case where a declaration is accepted and then cannot be
    honoured (residual R-P4-52).

    Which columns a declaration REACHES cannot be known before the
    table is read, because it depends on the role the values take. So
    the refusals that can be made early are made early -- a name the
    table does not hold, a declaration beside one that would silence it
    -- and this one is said afterwards, naming the column and the role
    it landed on.
    """
    return (
        f"The column '{_shown(name)}' was named with --decimal-comma, "
        f"but synthtwin read it as {role}, and the comma reading is "
        f"only used for columns read as plain numbers. Its numbers "
        f"were NOT read with the comma as a decimal point, and its "
        f"twin will not be written with one. A number wearing one "
        f"shared unit or currency mark, such as '795,64 EUR', IS "
        f"read that way; what is not is a cell holding two numbers "
        f"with a separator between them, or a value published as the "
        f"text it was written in, because then synthtwin cannot tell "
        f"which mark in the cell is the decimal point. The description "
        f"that was written is correct about everything else, and says "
        f"which columns were declared. If this column really does hold "
        f"numbers, check whether something else in each cell -- a "
        f"second number after a slash or a dash, a word beside the "
        f"figures -- is being read as part of it, and run the command "
        f"again with that column as it should be. If the cells really "
        f"are that shape, leave the option off for this column: "
        f"synthtwin cannot yet read a comma inside one of them, and "
        f"the description is the same either way."
    )


def comma_declaration_would_be_ignored(name: str, other: str) -> str:
    """Message for `--decimal-comma` on a column already silenced.

    REFUSED BECAUSE IT WOULD BE IGNORED, which is the whole reason
    (plan P4-D26). `--decimal-comma` says how a column's NUMBERS are
    spelled, and both `--identifier` and `--code` stop the column being
    read as numbers at all -- so accepting the pair would take an
    instruction, do nothing with it, and leave the person believing
    they had corrected their file's reading. A declaration a tool
    quietly ignores is worse than one it refuses, because only the
    refusal is visible.

    `--measurement` is NOT refused beside it: that pair is coherent and
    is the commonest true thing a person has to say about a file whose
    quantities are written with commas.
    """
    return (
        f"The column '{_shown(name)}' was named with both "
        f"--decimal-comma and {other}, and synthtwin would have to "
        f"ignore one of them. --decimal-comma says the numbers in a "
        f"column are written with a comma where the decimal point "
        f"goes, so '1,5' means one and a half. {other} stops the "
        f"column being read as numbers at all, so there would be no "
        f"number left for the comma to be part of. Decide which one "
        f"this column needs -- if its cells really are quantities, "
        f"drop {other}; if they are codes or record numbers, drop "
        f"--decimal-comma -- and run the command again. Nothing was "
        f"written."
    )


# -- reading a description back: the strict loader's refusals ---------
#
# Nineteen ways reading a profile document can fail, one message each,
# catalogued as R1 to R19 in `docs/spec/profile-contract-v4.md` section
# 10.7, carried into version 5 unchanged except that R11 and R12 read
# against 5 (`docs/spec/profile-contract-v5.md` section 10), and carried
# out by `contract.py`. The word "description" is used
# throughout rather than "profile document", because it is what the
# person running the tool was told the file is.
#
# NO MESSAGE BELOW QUOTES A ROW COUNT, and the rule has no exceptions.
# Reading a description can run out of memory before a single field has
# been checked, so a message naming a row count could be naming a number
# nobody read. Where a row count is the thing that is wrong, the message
# says which row count and where it lives, and never what it says.

_MAKE_IT_AGAIN = (
    "Please make the description again by running 'synthtwin profile' "
    "on your table, and use the file it writes exactly as it writes it."
)

_A_DESCRIPTION_IS_WRITTEN = (
    "A description is always written by 'synthtwin profile'; it is not "
    "a file to edit by hand."
)


def profile_file_missing(path: str) -> str:
    """R1: the description path names nothing on disk."""
    return (
        f"There is no file at {path}. That is where synthtwin looked for "
        f"the description of your table. Please check the spelling of "
        f"the path, and that the file -- the one whose name ends in "
        f"-profile.json -- is on this computer and not in a folder you "
        f"have not opened yet."
    )


def profile_file_unreadable(path: str, detail: str) -> str:
    """R2: the description exists but could not be read."""
    return (
        f"The description at {path} could not be opened "
        f"({_shown(detail)}). Please check that you have permission to "
        f"read it, that the drive or folder it is on is still connected, "
        f"and that no other program is holding it open, then run the "
        f"command again."
    )


def profile_path_is_a_folder(path: str) -> str:
    """R3: a folder was given where the description was expected."""
    return (
        f"{path} is a folder, not a file. Please give the path of the "
        f"description itself: the file inside that folder whose name "
        f"ends in -profile.json."
    )


def profile_not_text(path: str) -> str:
    """R4: the bytes are not valid UTF-8."""
    return (
        f"The file at {path} is not readable as text, so it is not a "
        f"description synthtwin can use. {_A_DESCRIPTION_IS_WRITTEN} It "
        f"is saved as UTF-8 text and stays that way unless something "
        f"else has rewritten it. {_MAKE_IT_AGAIN}"
    )


def profile_not_json(path: str, line: int, character: int) -> str:
    """R5: the text is not the machine-readable form at all."""
    return (
        f"The description at {path} stopped making sense at line {line}, "
        f"character {character}, so synthtwin could not read it. A file "
        f"that has been edited by hand, or that was only partly copied "
        f"or downloaded, usually stops like this. {_MAKE_IT_AGAIN}"
    )


def profile_holds_unwritable_text(path: str) -> str:
    """R6: an escaped lone surrogate, which cannot be written as text."""
    return (
        f"The description at {path} holds a character that cannot be "
        f"written as text at all, so synthtwin cannot check that the "
        f"file is exactly as it was written. A description synthtwin "
        f"writes never contains one. {_MAKE_IT_AGAIN}"
    )


def profile_holds_a_number_that_is_not_one(path: str) -> str:
    """R7: a non-finite number the parser would otherwise accept."""
    return (
        f"The description at {path} holds something written as a number "
        f"that is not a number: an infinity, or the words for 'not a "
        f"number'. A description synthtwin writes never contains one, "
        f"and no program that reads this format may write one. "
        f"{_MAKE_IT_AGAIN}"
    )


def profile_nested_too_deeply(path: str, limit: int) -> str:
    """R8: blocks nested deeper than the loader's one depth bound."""
    return (
        f"The description at {path} has blocks nested inside one another "
        f"more than {limit} deep. A description synthtwin writes is six "
        f"deep whatever your table holds, so no table can make it "
        f"deeper, and this is not a file synthtwin wrote. "
        f"{_MAKE_IT_AGAIN}"
    )


def profile_number_too_long(path: str, limit: int) -> str:
    """R9: a single numeric token longer than the loader's bound."""
    return (
        f"The description at {path} holds a number written with more "
        f"than {limit} characters. A description synthtwin writes never "
        f"contains one anywhere near that long, so this is not a file "
        f"synthtwin wrote. {_MAKE_IT_AGAIN}"
    )


def profile_not_canonical(path: str) -> str:
    """R10: the file is not byte for byte the form synthtwin writes."""
    return (
        f"The description at {path} is not in the exact form synthtwin "
        f"writes: written out again, it does not come out the same. "
        f"Opening a description in an editor and saving it, saving it "
        f"from another program, merging two versions of it, or repeating "
        f"or reordering an entry will each do this. synthtwin will not "
        f"build a twin from a description it cannot prove is unchanged. "
        f"{_MAKE_IT_AGAIN}"
    )


def profile_version_is_older(found: int, reads: int) -> str:
    """R11: an older description, which is safely made again.

    THE WORDING IS FIXED BY THE CONTRACT, word for word (contract 5
    section 10.2, C5-26), with only the two version numbers filled in.
    It has to say three things and it says them in this order: which
    version each side is, WHY the older file cannot simply be read --
    because it does not record which of synthtwin's own words for "no
    value" the person named -- and what to do, which is to describe the
    table again UNDER THE SAME OPTIONS.

    IT NAMES NINETEEN OPTIONS. `--stay` joined with plan P4-D636: it
    holds its column as `--identifier` does and says it numbers the
    patient's stays, so a re-run without it describes that column like any
    other where `--identifier` does not name it, and its twin keeps no
    stay's rows together; the answer `record` says the same, so the
    `--answers` clause names it too. Before it named eighteen.
    `--person` joined with lane EZ-a (plan
    P4-D479): it holds its column as `--identifier` does and counts the
    people by it, so a re-run without it describes that column like any
    other where `--identifier` does not name it, and counts the people
    by every repeating record-number column together; the person
    question's `identifier` answers it, so the `--answers` clause names
    it too. Before it named seventeen.
    `--date-column` joined with landing R2c
    (plan P4-D383): left out, a column holding dates beside values written
    another way, or written as a year and a day of the year, is described
    as text or numbers, and none of its dates is published; question Q6
    answers it, so the `--answers` clause names it too. Before it named
    sixteen. `--date-count` joined with landing R4 (plan
    P4-D384): left out, a column whose dates are written as counts is
    described as numbers, so its twin keeps how they spread and loses the
    day of the week and the time of day each date falls on; question Q3
    answers it, so the `--answers` clause names it too. Before it named
    fifteen. `--century` joined with landing R2a (plan
    P4-D383): left out, a two-figure year is read as one of 1969 to
    2068, so a birth date of 1931 written 31 is read as 2031 and the
    published dates move a century; question Q5 answers it, so the
    `--answers` clause names it too. Before it named fourteen.
    `--twelve-hour` joined with landing T1
    (plan P4-D370): left out, the hour from twelve o'clock is read as
    noon, and the published times move. Before it named thirteen.
    `--metadata-rows` (plan P4-D81) and
    `--sheet` (plan P4-D77) reached the command line without reaching
    this sentence, and the test that derives the owed set from the
    shipped parser was red for both; landing 2b.17's repair pass added
    them with `--delimiter` (plan P4-D110), each priced by what leaving
    it out publishes. Before that it named ten. It named two until 2026-08-17, five after
    that, gained `--code` on 2026-08-25 with the declaration itself
    (plan amendment A-P4-38), and gained `--answers` on 2026-09-10 with
    the hand-back (amendment A-P4-60). `--answers` belongs here for a
    reason of its own and it is not a new kind: every answer in a
    questions file BECOMES one of `--code`, `--identifier` or
    `--measurement`, so leaving the file out of a re-run costs exactly
    what leaving those out costs, which this sentence already prices.
    Naming it is what stops a person who answered forty columns in a
    file from re-running with a command line that names none of them. `--code` belongs here by the same test as
    every other name on the list: leaving it out of a re-run moves a
    column off the label roles and back onto the numeric ones, and the
    new description then publishes a ladder of real codes the old one
    never named. THE TWO ORIGINALS COULD DISCLOSE (review item
    P3-V9-F6; plan amendment A-P3-36). The
    retired wording named `--keep-value` and `--missing-value` only.
    Follow it to the letter -- which is what a person who does not
    program will do, because it is the whole of what they were told --
    after a first run that used `--smallest-group 20` on a table holding
    a declared marker in twelve cells, and the floor goes back to the
    default eleven. Twelve now clears it, so the NEW description names a
    spelling the old one pooled: the old file withheld a word of the
    person's own and the new one publishes it, with no warning anywhere.
    `--identifier` is the same shape and reaches further, because a
    column named there publishes no value of the table at all, and a
    re-run without it describes that column of record numbers like any
    other.

    AND ALL FIVE CHANGE WHAT IT PUBLISHES, WHERE THIS SAID TWO UNTIL
    2026-08-17 (review item P3-V10-F2; plan amendment A-P3-42 clause 1).
    The sentence named five options, priced two of them as
    disclosure-changing, and said of the other three only that they
    change how the table is READ. That was measured and it is false;
    each of the three was run through the real producer, twice, and the
    two descriptions compared:

    * `--first-row`. A file with no header row, whose first line holds a
      code. Described with `--first-row data` the column is called
      `column_1` and the code is one free-text value among many, which a
      free-text column publishes nowhere. Left out, the first line is
      taken for the column NAMES by convention and the code IS the
      column's name -- published in full, with no floor over it, because
      a column name is not a value of the table and no floor applies.
    * `--missing-value`. Sixty readings and five cells holding `-100`,
      named as "no value". Described that way the five are absent, five
      is under the floor and the number is published nowhere. Left out,
      `-100` is a reading, and every moment and both tail groups of the
      column move with it; with TWELVE such cells the end is heaped and
      the number itself is published, as the column's minimum and as
      the value its low tail lists. Hence the sentence's "CAN be
      published": since stage 3 the tail rule withholds that rung where
      too few rows hold the end (contract 6.7a), and before it the
      smallest reading was published whatever its count.
    * `--keep-value`. Sixty readings and twelve cells holding a word,
      named as real data. Described that way the column reads as free
      text -- twelve of its values are not numbers -- and free text
      publishes no value at all. Left out, the word is one of
      synthtwin's own for "no value", the column reads as numbers, and
      the description publishes the whole distribution of the sixty
      readings AND the word, character for character, in
      `missing_by_source`.

    So the message names every option of `synthtwin profile` that
    changes what the description says about the table, says of every one
    of them that it changes what the description PUBLISHES, gives the
    consequence of leaving each out, and sends the person to the summary
    page before either new file travels. An option added to the profiler
    joins this sentence in the commit that adds it -- and it joins the
    priced list too, unless somebody can show it changes only the
    reading, which is what nobody could show for these three.

    WHY THE ADVICE IS SAFE TO GIVE, AND WHEN IT STOPS BEING SAFE.
    Somebody holding an old description of their own table is normally
    somebody who still holds the table, and today that is true of every
    description in existence: there is no release and no tag. After the
    first release this assumption is no longer safe for every reader,
    and this wording is re-examined rather than inherited.

    Nothing of the document is quoted here except the version it claims
    (C5-28), so the message cannot tell the person which options THEIR
    description was made with even though its settings block records
    them: the version is read before that block is validated at all.
    What is owed and paid is that they are told which options matter.
    """
    return (
        f"This description was written by an older version of synthtwin: "
        f"it says it is version {found}, and this synthtwin reads "
        f"version {reads}. A version {reads} description records things "
        f"an older description does not \u2014 which of synthtwin's own "
        f"words for \"no value\" you named on the command line, and how "
        f"dates whose day and month are both numbers were read "
        f"\u2014 so this file cannot be read back "
        f"exactly. Please make the "
        f"description again by running 'synthtwin profile' on your "
        f"table, giving it every option you gave the first time: "
        f"--keep-value, --missing-value, --identifier, --person, --stay, --code, --date-count, "
        f"--measurement, --decimal-comma, --smallest-group, --first-row, "
        f"--day-first, --twelve-hour, --century, --date-column, "
        f"--metadata-rows, --sheet, "
        f"--delimiter and "
        f"--answers. "
        f"Every one of them changes what the "
        f"description PUBLISHES about your table, so any option you "
        f"leave out can put something into the new description that the "
        f"old one held back: without the --smallest-group you gave, a "
        f"value that fewer rows share can be named; without the "
        f"--identifier you gave, a column of record numbers is "
        f"described like any other column; without the --person you gave, "
        f"the column naming the people the rows are about is described "
        f"like any other column unless --identifier names it, and where "
        f"another column of record numbers repeats beside it, rows sharing "
        f"a value of either are counted as one person, so the table can "
        f"read as fewer people and be refused; without the --stay you gave, "
        f"the column numbering a patient's stays, visits or operations is "
        f"described like any other column unless --identifier names it, and "
        f"the twin keeps no stay's rows together; without the --code you gave, a column of codes is described as measurements, so its values are described by a ladder and by the two groups beyond it, and an end a group of rows shares \u2014 which is a real code \u2014 is published; its twin loses any leading zeros; without the --measurement you gave, a column of readings written as two numbers in one cell, such as a blood pressure, is described as text and its twin holds no readings at all; without the --decimal-comma you gave, a column whose numbers are written with a comma where the decimal point goes is read by the ordinary rules, so a column of quantities is described as text and every number in it is lost, or a value such as 1,234 is published as one thousand two hundred and thirty-four; without the --date-count you gave, a column whose dates are written as counts -- days, seconds or milliseconds from a fixed day -- is described as numbers, so the twin keeps how the numbers spread but loses the day of the week and the time of day each date falls on; without the --missing-value "
        f"you gave, a stand-in is read as a real reading, and the "
        f"stand-in itself can be published as the column's smallest "
        f"value; without the --keep-value you gave, a word you had "
        f"counted as an ordinary value becomes a gap, which can change "
        f"what kind of column synthtwin sees and publish both that word "
        f"and the column's own numbers; without the --first-row you "
        f"gave, the first line of your file is read as the column names "
        f"and published as them; and without the --day-first you gave, "
        f"a date whose day and month are both written as numbers \u2014 "
        f"with slashes, with dots, or with a two-figure year \u2014 can "
        f"be read the other way round, which changes "
        f"the dates the description publishes and can leave the column "
        f"described as text instead; without the --twelve-hour you "
        f"gave, a column of times written on a 12-hour clock with no "
        f"AM or PM is read as a 24-hour clock, so the hour from twelve "
        f"o'clock is read as noon instead of the hour after midnight, "
        f"which changes the times the description publishes; without "
        f"the --century you gave, a date whose year is written with "
        f"two figures is read as one of 1969 to 2068, so a birth date "
        f"of 1931 written 31 is read as 2031, which changes the dates "
        f"the description publishes; without the --date-column you gave, "
        f"a column holding dates beside values written another way, or "
        f"dates written as a year and a day of the year, is described as "
        f"text or numbers, so none of its dates is published and its twin "
        f"writes none; without "
        f"the --metadata-rows you "
        f"gave, the rows under your column names that describe your "
        f"columns are read as records of your table, so their text is "
        f"counted and described as data and every count is two rows "
        f"out; without the --sheet you gave, another sheet of your "
        f"workbook can be described, and everything the new description "
        f"publishes is then about that sheet's table; without the "
        f"--delimiter you gave, a file that reads equally well with two "
        f"delimiters can be split the other way, which changes every "
        f"column name the description publishes and every value it "
        f"describes; and without the --answers you "
        f"gave, every answer you wrote in the questions file is gone \u2014 "
        f"each of them was a --code, an --identifier, a --person, a --stay, a "
        f"--date-count, a "
        f"--measurement, "
        f"a --decimal-comma, a --metadata-rows, a --delimiter, a "
        f"--twelve-hour, a --century, a --date-column, a --day-first, "
        f"a --missing-value "
        f"or a "
        f"--keep-value, "
        f"so leaving the file out costs whichever of those you had "
        f"given, and this same sentence says what each one costs. If "
        f"you do not hold the table "
        f"yourself, ask whoever made this description to run it again "
        f"for you. Read the summary page synthtwin writes "
        f"beside the new description before either file goes anywhere, "
        f"and use the description exactly as synthtwin writes it."
    )


def profile_version_is_newer(found: int, reads: int) -> str:
    """R12: a newer description, which is never made again here.

    A newer description means this synthtwin is behind. Telling somebody
    to re-run a profiler on a machine that may not hold the table -- or
    that may hold a different table -- is advice that cannot be followed
    and may be acted on anyway, so it is not given.
    """
    return (
        f"This description was written by a newer version of synthtwin: "
        f"it says it is version {found}, and this synthtwin reads "
        f"version {reads}. Please update synthtwin to a version that "
        f"reads version {found}, then run the command again. Do not make "
        f"the description again on this computer: the file you have is "
        f"the newer one, and this computer may not hold the table it "
        f"describes."
    )


def profile_unknown_key(key: str, where: str) -> str:
    """R13: an entry this version of synthtwin does not know."""
    return (
        f"The description has an entry called '{_shown(key)}' "
        f"{_shown(where)}, and this version of synthtwin does not know "
        f"it. That usually means the file was written by a newer "
        f"synthtwin, or that it was edited. Please update synthtwin if "
        f"the file came from a newer one. Otherwise: {_MAKE_IT_AGAIN}"
    )


def profile_missing_key(key: str, where: str, required_by: str) -> str:
    """R14: an entry that every block of this kind carries."""
    return (
        f"The description has no entry called '{_shown(key)}' "
        f"{_shown(where)}, and {_shown(required_by)} has one. "
        f"{_MAKE_IT_AGAIN}"
    )


def profile_wrong_type(
    key: str, where: str, found: str, required: str
) -> str:
    """R15: an entry holding a kind of value it may not hold.

    What was found is named as a KIND of value and never quoted: the
    thing that is wrong is the kind, and quoting a value nobody asked
    to see puts real-derived text on a screen for no reason.
    """
    return (
        f"The entry called '{_shown(key)}' {_shown(where)} holds "
        f"{_shown(found)}, and it has to hold {_shown(required)}. "
        f"{_MAKE_IT_AGAIN}"
    )


def profile_out_of_range(
    key: str, where: str, shown: str, permitted: str
) -> str:
    """R16: a value outside its range or its list of allowed values."""
    return (
        f"The entry called '{_shown(key)}' {_shown(where)} holds "
        f"{_shown(shown)}, and the only thing allowed there is "
        f"{_shown(permitted)}. {_MAKE_IT_AGAIN}"
    )


def profile_out_of_range_unquoted(
    key: str, where: str, permitted: str
) -> str:
    """R16 for a row count, whose value is deliberately not shown.

    The only difference from `profile_out_of_range` is that the value
    itself does not appear. No message on the loader's path quotes a row
    count, because reading a description can run out of memory before
    any field has been checked (contract 10.7).
    """
    return (
        f"The entry called '{_shown(key)}' {_shown(where)} holds "
        f"something that is not allowed there: it has to be "
        f"{_shown(permitted)}. {_MAKE_IT_AGAIN}"
    )


def profile_invariant_broken(
    rule: str, words: str, where: str, first: str, second: str
) -> str:
    """R17: a rule of the description that this file breaks.

    ``rule`` is the rule's short name in the description contract, which
    is there for anybody who wants to look it up; ``words`` is the rule
    itself in plain language, and the two clauses are the quantities
    that disagree and where each of them lives.
    """
    return (
        f"The description does not hold together {_shown(where)}: "
        f"{_shown(words)}. But {_shown(first)}, and {_shown(second)}. A "
        f"description synthtwin writes always keeps that rule (it is "
        f"called {_shown(rule)} in synthtwin's description contract), so "
        f"this file has been changed since it was written. "
        f"{_MAKE_IT_AGAIN}"
    )


def profile_relationships_carried(key: str) -> str:
    """R18: an entry of the cross-column block this version leaves empty carries something."""
    return (
        f"The description says something under '{_shown(key)}' about how "
        f"the columns move together, and this version of synthtwin does "
        f"not carry that: it writes and reads that entry empty. A file "
        f"that fills it was written by a newer synthtwin. Please update "
        f"synthtwin, then run the command again."
    )


def profile_out_of_memory(path: str) -> str:
    """R19: the machine ran out of memory while reading the file.

    The message names no count of anything out of the file: this can
    happen before a single field has been read.
    """
    return (
        f"There was not enough memory to read the description at {path}. "
        f"This computer could not hold a file of that size, and reading "
        f"one takes several times its size in memory. Close other "
        f"programs and try again, use a computer with more memory, or "
        f"describe a table with fewer columns: a description grows with "
        f"the number of columns, not with the number of rows."
    )


# -- building the twin: what `generate` refuses -----------------------
#
# Three refusals belong to the command rather than to the loader or to
# the method: a seed nobody can use, and a pair of output names that are
# already taken. Each is written here with every other message a person
# reads, and each says the same three things: what happened, what
# synthtwin did NOT do, and what to type next.
#
# WHY THE SEED HAS TWO MESSAGES rather than one. "That is not a number
# synthtwin can use" and "that number is larger than synthtwin's largest
# seed" are two different mistakes with two different repairs, and a
# single message covering both would have to be vague about both. The
# library underneath accepts a wider set than synthtwin does and refuses
# a negative one in its own words, which name a bit width and a data
# type; neither message below lets that reach a person (plan P2-D8).


def quality_out_of_memory(path: str) -> str:
    """Message for a machine that ran out of memory checking a file.

    It names the DESCRIPTION, which is the file the person typed. A
    failure inside the measurement itself is composed where the file
    being read is known, and names that file instead; this one covers
    the rest of the run, where the honest answer is that synthtwin
    cannot say which of the two files it was holding at the time.
    """
    return (
        f"There was not enough memory to finish checking a file against "
        f"the description at {path}. Checking holds a whole description "
        f"of the measured file in memory at once, beside the description "
        f"it is being compared with, so it needs several times the space "
        f"the files themselves take. Please close other programs and run "
        f"the command again, or use a computer with more memory. Nothing "
        f"was written."
    )


# THE ONE OVERWRITE RULE'S WORDS (lane TT, plan P4-D460): every command
# that finds a name it would write already taken stops, writes nothing and
# says so in these words, which name what it writes, what is in the way,
# the usual reason to replace it and the one flag that does, `--replace`.
# `generate`'s two files and `validate`'s one file read as they always
# did (the stage-5 battery's R3 and R4, byte for byte); `profile`'s three
# and `twin`'s six read the same way.
BUILDING_AGAIN = "building the twin again with a different seed"
CHECKING_AGAIN = "checking the same twin again"
DESCRIBING_AGAIN = "describing the table again"
MAKING_AGAIN = "making the twin again"
_HOW_MANY_FILES = ("no files", "one file", "two files", "three files", "four files", "five files", "six files")


def outputs_taken(written: "list[str]", taken: "list[str]", usual: str) -> str:
    """Message for a run whose output names are taken (lane TT, plan P4-D460).

    ``written`` names every file the run writes, as shown; ``taken`` those
    already there; ``usual`` the usual reason to replace them. One file
    is named once; two or more are all named, and the ones in the way
    named again, for the reasons `outputs_already_there` gives. A fixed
    function of the three; raises nothing. One paragraph, as every
    message here is.
    """
    if len(written) == 1:
        return (
            f"synthtwin stopped because something is already at the name it "
            f"would write. This run writes one file, {written[0]}, and it is "
            f"already there. Nothing was written and nothing was changed. If "
            f"that file can be replaced -- the usual reason is {usual} -- add "
            f"--replace to the command. If not, move or rename what is there, "
            f"or give --out-dir a different folder to write into, then run "
            f"the command again."
        )
    names = ""
    place = 0
    for name in written:
        place = place + 1
        if not names:
            names = name
        elif place == len(written):
            names = f"{names} and {name}"
        else:
            names = f"{names}, {name}"
    many = (
        _HOW_MANY_FILES[len(written)]
        if len(written) < len(_HOW_MANY_FILES)
        else f"{len(written)} files"
    )
    one_only = len(taken) == 1
    is_are = "this one is" if one_only else "these are"
    it_them = "that file" if one_only else "those files"
    return (
        f"synthtwin stopped because something is already at one of the "
        f"names it would write. This run writes {many}, {names}, and "
        f"{is_are} already there: {_listed(taken)}. Nothing was written and "
        f"nothing was changed. If {it_them} can be replaced -- the usual "
        f"reason is {usual} -- add --replace to the command. If not, move "
        f"or rename what is there, or give --out-dir a different folder to "
        f"write into, then run the command again."
    )


def twin_folder_missing(path: str) -> str:
    """Message for `synthtwin twin --out-dir` naming a folder that is not there (lane TT, plan P4-D460)."""
    return (
        f"The folder {path} does not exist, so synthtwin cannot write the "
        f"twin's six files there. Nothing was read and nothing was written. "
        f"Create the folder first, or leave --out-dir out to write them into "
        f"a folder of their own beside your table."
    )


def twin_folder_taken(path: str) -> str:
    """Message for a twin whose own folder's name is taken by something that is not a folder (lane TT, plan P4-D460)."""
    return (
        f"Something that is not a folder is already at {path}, the folder "
        f"synthtwin twin writes this table's six files into. Nothing was read "
        f"and nothing was written. Move or rename what is there, or give "
        f"--out-dir a folder to write into, then run the command again."
    )


def no_twin_to_check(twin: str) -> str:
    """Message for `synthtwin check` finding no twin where `synthtwin twin` writes one (lane TOOLS)."""
    return (
        f"There is no twin at {twin} to check, which is where synthtwin "
        f"twin writes the twin of this table. Nothing was read and nothing "
        f"was written. Make the twin first with synthtwin twin and your "
        f"table's file; if you made it into a folder of your own, add "
        f"--out-dir and that folder, or add --twin and the twin's own file, "
        f"and run the command again."
    )


def checks_out_of_memory(path: str) -> str:
    """Message for `synthtwin check` running out of memory while it reads the table and the twin (lane TOOLS)."""
    return (
        f"There was not enough memory to check the twin against {path}. "
        f"Nothing was written. Close other programs and run the command "
        f"again, or run it on a computer with more memory."
    )


def checks_report_over_an_input(report: str) -> str:
    """Message for `synthtwin check` whose report would be written over the table or the twin (lane TOOLS)."""
    return (
        f"The checks' report would be written at {report}, which is your "
        f"table or the twin itself, or a link to one of them. Nothing was "
        f"read and nothing was written. Move or rename what stands at that "
        f"name, then run the command again."
    )


def twin_output_would_replace_the_table(output: str, path: str) -> str:
    """Message for a twin one of whose file names leads back to the table it was given (lane TT's repair).

    Codex's review of lane TT, item 1: a link at the twin's name in its
    folder, pointing at the table, would have had the twin written over
    the real table. ``output`` is the name in the folder, ``path`` the
    table, both as shown.
    """
    return (
        f"synthtwin stopped because writing {output} would have replaced "
        f"your own table at {path}. That would have destroyed the data you "
        f"asked it to describe. This usually means a file of that name in "
        f"the twin's folder is a link pointing back at the table. Remove that "
        f"link, or give --out-dir a different folder, then run the command "
        f"again. Nothing was read and nothing was written."
    )


def twin_folder_not_made(path: str) -> str:
    """Message for a twin whose own folder cannot be made where the table is (lane TT's repair, Codex's item 8)."""
    return (
        f"synthtwin cannot make the folder {path} for the twin's six files: "
        f"this computer does not let it save a folder there. Nothing was "
        f"written. Give --out-dir a folder you can save files in, such as "
        f"one inside your Documents folder, then run the command again."
    )


def twin_answers_about_another_table(path: str, folder: str) -> str:
    """Message for a twin whose folder's kept answers were given about another file (lane TT's repair, Codex's item 4).

    ``path`` is the folder's questions file and ``folder`` the folder,
    both as shown. The file read is not the one those answers name: its
    size or fingerprint differs, or another sheet was read.
    """
    return (
        f"synthtwin stopped because the answers kept in {path} were given "
        f"about another file, another sheet of it, or this one before it "
        f"changed, so they are not handed back to it: answers about one table must never "
        f"decide how another is read. Nothing was written. To make this "
        f"table's twin in {folder}, move or delete {path} and run the "
        f"command again with --replace, which puts its questions again; or "
        f"give --out-dir a different folder."
    )


def twin_answers_not_bound(path: str) -> str:
    """Message for a twin whose folder holds a questions file that names no file its answers were given about (lane TT's repair, Codex's item 4)."""
    return (
        f"synthtwin stopped because {path} does not say which file its "
        f"answers were given about, so synthtwin twin does not hand it back "
        f"by itself. Nothing was read and nothing was written. To use those "
        f"answers, name the file with --answers and add --replace; to start "
        f"again, move or delete it and run the command again with --replace, "
        f"or give --out-dir a different folder."
    )


def twin_answers_read_otherwise(path: str, option: str, then: str, now: str) -> str:
    """Message for a twin whose folder's kept answers were given under another reading option (lane TT's repair, Codex's item 3).

    ``option`` is the option, ``then`` and ``now`` how it stood when the
    answers were given and in this run, in words: "set to 12" for the
    smallest group, "given once" or "given 0 times" for a declaration.
    """
    return (
        f"synthtwin stopped because the answers kept in {path} were given "
        f"when the table was read with {option} {then}, and in this run "
        f"{option} is {now}: the same answers could then read a column "
        f"another way. Nothing was read and nothing was written. Give "
        f"{option} as you did the first time and run the command again; to "
        f"read the table the new way, move or delete {path} and run the "
        f"command again with --replace, or give --out-dir a different folder."
    )


def quality_target_already_there(target: str) -> str:
    """Message for a `validate` run whose one output name is taken.

    The generate refusal's reasoning, at one file (plan P3-D1, R-P2-12
    parity). synthtwin cannot tell an earlier quality report of its own
    from a file of the person's that happens to sit at that name, and
    reading it to find out would open a third file on a path that is
    allowed exactly two. So it refuses, names the file, and teaches
    `--replace`.

    It is one paragraph, like every other message here: a refusal is
    shown as a VALUE on its way to the screen, so a line feed inside one
    reaches the reader as text rather than as layout.
    """
    return outputs_taken([target], [target], CHECKING_AGAIN)


# WHY THE FOUR REFUSALS OF METHOD G12 ARE NAMED HERE (amendment
# A-P3-23, review item P3-V7-F7). The message a person reads when no
# twin of their description can exist was built by a private helper of
# `validation.py`, so it stood outside the failure catalog: none of the
# catalog's rules about the shape of a sentence reached it, no test
# pinned it, and nothing drove it through the shipped command. Plan
# P3-D6 asks for exact-shape AND reachability tests on it by name.
#
# The names live beside the message rather than in `validation`, because
# `errors` may not import the module that raises its messages and one
# spelling of these four strings is what keeps the message and the
# decision in step. `validation.refusal_of` answers one of these or the
# empty text, and a test asserts it can answer nothing else.
REFUSAL_COUNTS_CONTRADICT = "generation-counts-contradict"
REFUSAL_WORDS_EXCEED_LENGTH = "generation-words-exceed-length"
REFUSAL_WHOLE_NUMBERS_NEED_ROOM = "generation-whole-numbers-need-room"
REFUSAL_DOMAIN_TOO_SMALL = "generation-domain-too-small"

class KeyedRefusal(ProfileError):
    """A refusal of method G12 that names its key in this catalog (plan P4-D395).

    The four refusals of a description no twin can hold are raised as one
    of the four subclasses below by the generator and the validator, so a
    run's result carries the refusal's key without reading its sentence.
    The message a person reads is the one the refusal holds, unchanged.
    It is a subclass of `ProfileError`, so every caller that catches that
    catches it unchanged. One class a key, because the offline audit
    admits no constructor of this package's own (`keyed_refusal`).
    """

    key = ""


class CountsContradict(KeyedRefusal):
    """`REFUSAL_COUNTS_CONTRADICT`."""

    key = REFUSAL_COUNTS_CONTRADICT


class WordsExceedLength(KeyedRefusal):
    """`REFUSAL_WORDS_EXCEED_LENGTH`."""

    key = REFUSAL_WORDS_EXCEED_LENGTH


class WholeNumbersNeedRoom(KeyedRefusal):
    """`REFUSAL_WHOLE_NUMBERS_NEED_ROOM`."""

    key = REFUSAL_WHOLE_NUMBERS_NEED_ROOM


class DomainTooSmall(KeyedRefusal):
    """`REFUSAL_DOMAIN_TOO_SMALL`."""

    key = REFUSAL_DOMAIN_TOO_SMALL


def keyed_refusal(message: str, key: str) -> ProfileError:
    """The refusal holding ``message`` under its G12 key; a plain one for any other key."""
    if key == REFUSAL_COUNTS_CONTRADICT:
        return CountsContradict(message)
    if key == REFUSAL_WORDS_EXCEED_LENGTH:
        return WordsExceedLength(message)
    if key == REFUSAL_WHOLE_NUMBERS_NEED_ROOM:
        return WholeNumbersNeedRoom(message)
    if key == REFUSAL_DOMAIN_TOO_SMALL:
        return DomainTooSmall(message)
    return ProfileError(message)


# What is wrong with the description, in the person's own words, one
# clause per refusal. Each names the TWO published facts that cannot
# both hold, because that is what the reader has to go and change.
NO_TWIN_TROUBLE = {
    REFUSAL_COUNTS_CONTRADICT: (
        "one column says how many of its numbers are zero and how many "
        "are negative, and those two counts together are more numbers "
        "than the column has"
    ),
    REFUSAL_WORDS_EXCEED_LENGTH: (
        "one column of text says its values hold more words than their "
        "own published lengths have room for"
    ),
    REFUSAL_WHOLE_NUMBERS_NEED_ROOM: (
        "one column of record numbers says its codes are whole numbers "
        "and gives them a length that leaves no room to write one"
    ),
    REFUSAL_DOMAIN_TOO_SMALL: (
        "one column of text asks for more different values than there "
        "are ways to write a value of its own published lengths at all"
    ),
}


def no_twin_of_this_description_exists(named: str, shown: str) -> str:
    """Message for a description no file on earth can be the twin of.

    It mirrors the generation refusal -- the description is valid, and
    two published facts cannot both hold -- and adds the sentence this
    path needs: whatever the measured file is, it cannot be that
    description's twin. It names no value of the measured file, because
    on this path that file may not be the person's own table.

    Both instructions are load-bearing and are why this is not one
    sentence: the person holding the table describes it again, and the
    person who was handed the description has to ask whoever wrote it,
    because there is nothing they can do to the FILE that would help.
    """
    return (
        f"synthtwin stopped because the description asks for a table "
        f"that cannot exist: {NO_TWIN_TROUBLE[named]}. The description "
        f"itself is valid -- it was written by synthtwin and it loads -- "
        f"but no file can hold both of those facts at once, so whatever "
        f"is in {shown}, it cannot be this description's twin and there "
        f"is nothing to measure it against. Describe the table again to "
        f"get a description these two facts agree in, and if you no "
        f"longer hold the table, ask whoever wrote the description to "
        f"do so."
    )


def twin_out_of_memory(path: str) -> str:
    """Message for a machine that ran out of memory building the twin.

    It names no count out of the description, for the same reason the
    loader's memory message names none: the run can stop before a single
    field has been read, so a number in this sentence could be a number
    nobody read.
    """
    return (
        f"There was not enough memory to build the twin from the "
        f"description at {path}. A twin holds every value of every column "
        f"at once while it is being built, so it needs several times the "
        f"space the finished file takes. Please close other programs and "
        f"run the command again, or use a computer with more memory. "
        f"Nothing was written."
    )


def seed_not_in_figures(given: str, ceiling: str) -> str:
    """Message for a seed spelled in anything but plain ASCII figures.

    Covers every spelling outside the grammar: a sign, a separator such
    as an underscore, a space anywhere in it, a figure from another
    writing system, and nothing at all. One message covers them all
    because the repair is one repair -- write it in plain figures -- and
    naming which of the five it was would tell the reader nothing they
    cannot see.
    """
    return (
        f"The seed has to be written in plain figures, and "
        f"'{_shown(given)}' is not. Please give a whole number from 0 to "
        f"{ceiling} with nothing else in it -- no plus or minus sign, no "
        f"spaces, no commas, no underscores -- for example --seed 0 or "
        f"--seed 12345. Leading zeros are fine and change nothing: 007 is "
        f"the seed 7. Nothing was written."
    )


def seed_too_large(given: str, ceiling: str) -> str:
    """Message for a seed above the largest one synthtwin accepts."""
    return (
        f"The seed {_shown(given)} is larger than the largest seed "
        f"synthtwin uses. Please give a whole number from 0 to {ceiling} "
        f"-- any of them builds a twin that follows the description just "
        f"as closely, so 0, 1 or 12345 will do. Nothing was written."
    )


def outputs_already_there(
    first: str, second: str, taken: "list[str]"
) -> str:
    """Message for a run whose output names are already in use.

    Both names are printed whichever of them is taken, and the one that
    is in the way is named again: a person who ran the command twice
    needs to see the pair the run would write, and a person whose own
    file is sitting at one of those names needs to see WHICH file is
    about to be replaced.

    There is no way to prove that a file at one of these names is an
    earlier twin of this run rather than somebody's own work (plan
    P2-D10, review item P2-R4-F1), so no such proof is attempted and no
    file is replaced without the person saying so. The cost is one word
    on a re-run, and this message teaches it.

    It is one paragraph, like every other message in this catalog: the
    command shows a refusal as a VALUE on its way to the screen, which
    means a line feed inside one is shown as text rather than obeyed, so
    a message that laid its paths out in a column would reach the reader
    as one long line with the escapes in it.
    """
    return outputs_taken([first, second], taken, BUILDING_AGAIN)


def the_questions_were_not_finished() -> str:
    """Message for a person who ended the run at a question.

    Ctrl-C and Ctrl-D at a prompt mean stop. A profile built on half an
    interview would record some columns as the person described them
    and the rest as synthtwin guessed, with nothing on its face saying
    which were which -- so nothing is written and the run says so.

    IN A PHYSICIAN'S WORDS (lane FIX-C, the physician review of 40f, item
    20): the way back is the same command again; the options that answer
    without questions are the manual's to teach, never this sentence's.
    """
    return (
        "You ended the run before answering every question, so nothing "
        "was written. Run the command again to answer them."
    )


# THE QUESTIONS FILE IS THE ONE FILE A PERSON IS MEANT TO EDIT, which
# is why these four messages read the way they do (amendment A-P4-58).
# Every other file synthtwin writes is refused with "make it again":
# the description is machine-written and a hand-edited one is a
# corrupted one. This file is the opposite -- it is written blank and
# handed over precisely so that somebody types in it -- so a refusal
# here tells them what to type, names the place in the file, and never
# suggests that editing it was the mistake.
_ANSWER_IT_AGAIN = (
    "Open the file, fix that one line, save it, and run the command "
    "again."
)

_A_QUESTIONS_FILE_IS_WRITTEN = (
    "A questions file is written by 'synthtwin profile', beside the "
    "description, and its name ends '-questions.json'."
)


def answers_file_is_not_one(path: str) -> str:
    """The file parsed, but it is not shaped like a questions file."""
    return (
        f"The file at {path} was read, but it is not a synthtwin "
        f"questions file: a questions file holds a list called 'asked' "
        f"and a section called 'checklist', and this one does not. "
        f"{_A_QUESTIONS_FILE_IS_WRITTEN} If you have one, name that "
        f"file after --answers instead."
    )


# THE ANSWERS FILE'S OWN MESSAGES (lane EZ-a, plan P4-D479; the usability
# walkthrough's item 5): `contract.load_answers` raised the description's
# messages, so a curly quotation mark a text editor put in the questions
# file was reported as "the description ... stopped making sense" with the
# advice to make the description again and use it exactly as written -- the
# opposite of what the person had just been told to do. These are raised
# from `load_answers` alone; `generate` and `validate` keep the description's
# words byte for byte. Each names the answers file, never the description,
# and ends by asking for the same command again.
_SAME_COMMAND_AGAIN = "then run the same command again."
# A curly double quotation mark, which a text editor's smart quotes put
# where a straight one belongs.
CURLY_DOUBLE_QUOTES = "“”„‟"


def answers_file_missing(path: str) -> str:
    """No file is at the path typed after `--answers`."""
    return (
        f"There is no file at {path}. That is where synthtwin looked for "
        f"your answers, the file you named after --answers. Please check the "
        f"spelling of the path and that the file is on this computer, "
        f"{_SAME_COMMAND_AGAIN}"
    )


def answers_path_is_a_folder(path: str) -> str:
    """A folder was named after `--answers`."""
    return (
        f"{path} is a folder, not a file. Please name your answers file itself "
        f"after --answers -- the questions file whose name ends in "
        f"-questions.json, or a text file of lines 'column = answer' -- and "
        f"{_SAME_COMMAND_AGAIN}"
    )


def answers_not_text(path: str) -> str:
    """The answers file's bytes are not UTF-8 text."""
    return (
        f"Your answers file at {path} is not readable as text. Please open it "
        f"in a plain text editor, save it as plain text (UTF-8), and "
        f"{_SAME_COMMAND_AGAIN}"
    )


def answers_out_of_memory(path: str) -> str:
    """The answers file could not be held in memory."""
    return (
        f"This computer ran out of memory reading your answers file at "
        f"{path}, which is far larger than a questions file ever is. Please "
        f"check that the path after --answers names your questions file or "
        f"your text file of answers, {_SAME_COMMAND_AGAIN}"
    )


def answers_file_unreadable(path: str, detail: str) -> str:
    """The answers file exists but could not be opened."""
    return (
        f"Your answers file at {path} could not be opened "
        f"({_shown(detail)}). Please check that you have permission to read "
        f"it, that the drive or folder it is on is still connected, and that "
        f"no other program is holding it open, {_SAME_COMMAND_AGAIN}"
    )


def answers_not_json(path: str, line: int, character: int, curly: bool) -> str:
    """The questions file handed back stopped making sense at one place.

    ``curly`` is whether its text holds a curly double quotation mark, which
    is said first: a text editor's smart quotes are the commonest cause.
    """
    where = f"at line {line}, character {character}"
    if curly:
        return (
            f"Your answers file at {path} holds curly quotation marks, and "
            f"synthtwin could not read it {where}. A text editor may have "
            f"turned the straight quotation marks (\") into curly ones: "
            f"please put straight quotes back around every answer and name, "
            f"save the file as plain text, and {_SAME_COMMAND_AGAIN}"
        )
    return (
        f"Your answers file at {path} could not be read {where}. Please check "
        f"the quotation marks there: a text editor may have turned them "
        f"curly, so use straight quotes (\") around every answer, check the "
        f"commas between entries, save the file, and {_SAME_COMMAND_AGAIN}"
    )


def answers_nested_too_deeply(path: str, limit: int) -> str:
    """The answers file nests blocks deeper than any questions file does."""
    return (
        f"Your answers file at {path} has blocks nested inside one another "
        f"more than {limit} deep, which no questions file synthtwin writes "
        f"has. Please check that the path after --answers names your "
        f"questions file, {_SAME_COMMAND_AGAIN}"
    )


def answers_number_too_long(path: str, limit: int) -> str:
    """The answers file holds a number longer than any questions file does."""
    return (
        f"Your answers file at {path} holds a number written with more than "
        f"{limit} characters, which no questions file synthtwin writes "
        f"holds. Please check that the path after --answers names your "
        f"questions file, {_SAME_COMMAND_AGAIN}"
    )


# THE PLAIN-TEXT ANSWERS FILE (lane EZ-a, plan P4-D479; the walkthrough's
# item 4): lines `column = answer`, matched against the questions file the
# last run wrote, so the person need not edit that file at all. A refusal
# names the line and the column the line names, and quotes no answer
# written there.
def answers_text_without_questions(path: str, questions: str) -> str:
    """A text answers file, and no questions file beside the table to match it against."""
    return (
        f"Your answers file at {path} is written as lines 'column = answer', "
        f"which synthtwin matches against the questions file it wrote beside "
        f"your table, and there is none at {questions}. Please run synthtwin "
        f"profile on your table once without --answers to write it, "
        f"{_SAME_COMMAND_AGAIN}"
    )


def answers_line_not_understood(path: str, line: int) -> str:
    """One line of a text answers file is not `column = answer`."""
    return (
        f"Line {line} of your answers file at {path} is not written as "
        f"'column = answer'. Please write each answer on a line of its own: "
        f"the column's name exactly as the questions file writes it, an "
        f"equals sign, and one of the answers that question offers; a line "
        f"opening with # is a note and is skipped. Fix that line, "
        f"{_SAME_COMMAND_AGAIN}"
    )


def answers_line_names_nothing(path: str, line: int, column: str) -> str:
    """One line of a text answers file names no open question."""
    return (
        f"Line {line} of your answers file at {path} names "
        f"'{_shown(column)}', and no open question of the questions file "
        f"synthtwin wrote beside your table is about that. Please check the "
        f"name against that file, {_SAME_COMMAND_AGAIN}"
    )


# WHERE TWO QUESTIONS ABOUT ONE COLUMN TAKE ONE ANSWER, OR A NUMBER STANDS
# BEFORE A COLUMN (lane EZ-a's second repair; the orchestrator's LANE EZ
# RULINGS 7, Codex's items 2 and 3): a text line names a column and an
# answer and no question, so it is never settled by which question comes
# first, and the numbers the screen prints are labels a text file does not
# read back for a column, so that a number copied from an older screen, or
# mistyped, can never answer another question.
_ANSWER_THEM_ELSEWHERE = (
    "answer it at the keyboard (run your command again with --answers and "
    "the questions file), or write the answer beside 'your_answer' in the "
    "questions file itself and name that file after --answers"
)


def answers_line_asks_twice(path: str, line: int, column: str, which: list[str]) -> str:
    """One line of a text answers file names a column more than one question about it could take its answer for."""
    return (
        f"Line {line} of your answers file at {path} names "
        f"'{_shown(column)}', and more than one question about that column "
        f"takes the answer it gives ({_listed(which)}), so a line of text "
        f"cannot say which it means. Please delete the line and "
        f"{_ANSWER_THEM_ELSEWHERE}, {_SAME_COMMAND_AGAIN}"
    )


def answers_line_numbered(path: str, line: int, number: int, column: str) -> str:
    """One line of a text answers file writes a question's number before a column."""
    return (
        f"Line {line} of your answers file at {path} writes the number "
        f"{number} before '{_shown(column)}'. The numbers the screen prints "
        f"beside the questions are not read in a text answers file, so that "
        f"a number copied from an older screen can never answer another "
        f"question: please write the column's name alone, "
        f"'{_shown(column)} = ' and the answer; where two questions about it "
        f"take that answer, {_ANSWER_THEM_ELSEWHERE}, {_SAME_COMMAND_AGAIN}"
    )


def answers_line_number_alone(path: str, line: int, number: int, column: str) -> str:
    """One line of a text answers file gives a question's number with no column, and that question is about a column."""
    return (
        f"Line {line} of your answers file at {path} gives the number "
        f"{number} alone, and question {number} of the questions file "
        f"synthtwin wrote beside your table is about the column "
        f"'{_shown(column)}'. A number alone answers only a question about "
        f"the file; a question about a column is answered by the column's "
        f"name: please write '{_shown(column)} = ' and the answer, "
        f"{_SAME_COMMAND_AGAIN}"
    )


def answers_line_number_not_there(path: str, line: int, number: int) -> str:
    """One line of a text answers file gives a number alone, and the questions file holds no open question of that number."""
    return (
        f"Line {line} of your answers file at {path} gives the number "
        f"{number} alone, and the questions file synthtwin wrote beside your "
        f"table holds fewer open questions than that. The numbers count the "
        f"questions still open, so they change once questions are answered, "
        f"and an answer given in an earlier run is kept in that file already: "
        f"please delete the line, or check the number against the last "
        f"screen, {_SAME_COMMAND_AGAIN}"
    )


def answers_line_capitals(path: str, line: int, column: str, written: list[str]) -> str:
    """One line of a text answers file names a column with other capitals than the questions file writes it."""
    return (
        f"Line {line} of your answers file at {path} names "
        f"'{_shown(column)}', and the questions file synthtwin wrote beside "
        f"your table writes {_quoted(written)}. A column is named exactly as "
        f"that file writes it, capitals included, because two columns may "
        f"differ by their capitals alone: please write the name exactly, "
        f"{_SAME_COMMAND_AGAIN}"
    )


def answers_line_answers_again(path: str, line: int, column: str, earlier: int) -> str:
    """Two lines of a text answers file answer one question."""
    return (
        f"Line {line} of your answers file at {path} answers the question "
        f"about '{_shown(column)}' that line {earlier} answers already, and "
        f"synthtwin will not choose between them. Please delete the line you "
        f"did not mean, {_SAME_COMMAND_AGAIN}"
    )


def answers_line_not_offered(path: str, line: int, column: str, offered: list[str]) -> str:
    """One line of a text answers file gives an answer its question does not offer."""
    return (
        f"Line {line} of your answers file at {path} answers "
        f"'{_shown(column)}' with a word its question does not offer. Please "
        f"write one of these instead: {_listed(offered)}; or delete the line "
        f"to leave the question open, {_SAME_COMMAND_AGAIN}"
    )


# PEOPLE COUNTED BY THE COLUMN SAID TO NAME THEM (lane EZ-a, plan P4-D479;
# the walkthrough's item 2): several repeating record-number columns are
# counted together, so a key many people share -- a clinician number -- joins
# them all into one, and a table of 1,000 patients read as one person.
def _people_said(count: int) -> str:
    """A count of people in words: '1 person', '1,000 people'."""
    return "1 person" if count == 1 else f"{count:,} people"


def people_counted_together(rows: int, people: int, columns: list[str]) -> str:
    """A scripted run's table is below the people floor only because several repeating keys are counted together.

    Said where nothing names which column is the person, two or more
    declared record-number columns repeat, the rows sharing a value of ANY of
    them are one person, and counting by one of them alone would reach the
    floor. The base's floor message stays for a table small by every count.

    IT NAMES NO COLUMN AS AN EXAMPLE (lane EZ-a's second repair; LANE EZ
    RULINGS 8 (4)): the first column in name order was offered as 'for
    example --person', which on a table with a clinician number beside the
    patient number is the clinician number, and followed, it counted the
    clinicians as the people and published a level 5 patients hold. Each
    column is a choice of its own, asked as the keyboard's neutral question
    asks it, and none is offered first or as a default.
    """
    choices = _listed([f"--person {one}" for one in columns])
    return (
        f"synthtwin makes twins of large tables only, and this table reads as "
        f"{_people_said(people)}, below its floor of "
        f"{parsing.TABLE_PEOPLE_FLOOR:,} people, because rows sharing a value "
        f"of ANY of {_listed(columns)} are counted as one person: a number "
        f"several people share, such as a clinician's, joins all of them "
        f"into one. The table holds {rows:,} rows that hold a value. Which of "
        f"these columns names the patients the rows are about? Only you know: "
        f"please say it with --person and that column's name, one of "
        f"{choices}; "
        f"the other columns stay held as record numbers and join nobody. Then "
        f"run the command again. Nothing was written."
    )


def answers_entry_is_not_a_question(place: str) -> str:
    """One entry of the file is not shaped like a question."""
    return (
        f"The questions file has something at {place} that is not a "
        f"question. Each entry names a column, says what synthtwin saw "
        f"in it, and offers you a set of answers. {_ANSWER_IT_AGAIN} If "
        f"the file has been edited past repair, run 'synthtwin profile' "
        f"on your table again and answer the fresh file it writes."
    )


def answers_entry_names_no_column(place: str) -> str:
    """One entry lost its column name, so nothing can be done with it."""
    return (
        f"The question at {place} in the questions file has no column "
        f"name, so synthtwin cannot tell which column your answer is "
        f"about. The name belongs beside 'column'. {_ANSWER_IT_AGAIN}"
    )


def questions_would_replace_a_file(path: str, noun: str) -> str:
    """The questions file's name resolves onto a file that must survive.

    SAID BEFORE ANYTHING IS WRITTEN (review item L17b-R1-1). The write
    transaction refuses to land on any of its guarded names, so the
    file survives either way; what this buys is that the person is not
    first told their own table is about to be written and then left to
    work out why the third file never appeared.
    """
    return (
        f"synthtwin will not write its questions to {path}, because "
        f"that name is the {noun}. A link or a name of your own is "
        f"standing where the questions file goes, and writing there "
        f"would destroy a file this run needs or that you asked it to "
        f"describe. The description and its plain-language summary are "
        f"written as usual, and the columns synthtwin could not settle "
        f"are named on the screen. To get the questions file too, move "
        f"or rename whatever is at that name, or run the command again "
        f"with --out-dir and a folder of its own."
    )


def answers_names_one_key_twice(path: str, key: str) -> str:
    """One object of the questions file names the same key twice.

    REFUSED BECAUSE A PARSE KEEPS ONLY ONE OF THEM (review item
    L17b-R1-2). A description is refused unless its bytes are exactly
    synthtwin's own, which catches this among six other defects; a file
    a person EDITS cannot be held to that without refusing their
    answers for their editor's indentation. So the ambiguity is refused
    on its own: a repeated `column` key would silently move an answer
    from the column they meant to another real column of their table.
    """
    return (
        f"The questions file at {path} names '{_shown(key)}' twice "
        f"inside one question, and synthtwin cannot tell which of the "
        f"two you meant -- reading it would silently act on one and "
        f"ignore the other. Delete the line you did not mean and leave "
        f"one. {_ANSWER_IT_AGAIN}"
    )


def answers_entry_offers_nothing(place: str, name: str) -> str:
    """A question whose list of answers is missing or malformed.

    REFUSED RATHER THAN TREATED AS "ANYTHING GOES" (review item
    L17b-R1-5). The offered answers are what an answer is checked
    against, so an entry that has lost them is an entry where no answer
    can be verified -- and accepting one anyway would take a word
    nobody offered and act on it.
    """
    return (
        f"The question about '{_shown(name)}' at {place} in the "
        f"questions file has lost the list of answers it offers, so "
        f"synthtwin cannot tell whether what you wrote is one of them. "
        f"Run 'synthtwin profile' on your table again to get a fresh "
        f"questions file, and write your answers into that one. "
        f"{_ANSWER_IT_AGAIN}"
    )


def answers_answer_is_not_offered(
    path: str, name: str, given: str, offered: list[str]
) -> str:
    """An answer was written that the question did not offer.

    REFUSED RATHER THAN IGNORED, and the message carries the person's
    own word back to them. Dropping an answer nobody could read would
    describe the table the old way while the file on disk said
    otherwise, so the person would have corrected their description and
    been told nothing.
    """
    return (
        f"The questions file at {path} answers the column "
        f"'{_shown(name)}' with '{_shown(given)}', which is not one of "
        f"the answers that question offers. Write one of these instead: "
        f"{_listed(offered)}. Leave it blank to keep the reading "
        f"synthtwin made. {_ANSWER_IT_AGAIN}"
    )


def answers_change_the_reading_and_name_columns(
    path: str, changed: list[str], named: list[str], options: str
) -> str:
    """An answer that changes the reading stands beside one naming a column.

    REFUSED RATHER THAN RANKED (review of stage 3, floor item 1). The
    column names in a questions file are the names of the reading that
    WROTE it. An answer that changes the reading gives those names to
    different columns, so a declaration applied by name afterwards
    reaches a column the person was not looking at -- measured, an
    `identifier` answer meant for the first field landed on the second,
    and the run published twelve real subject codes with their counts.
    Which column a name means under the corrected reading is exactly
    what nothing here can tell, so the pair is refused and the person
    answers the file's own question first.
    """
    return (
        f"The questions file at {path} answers a question about how the "
        f"file is read -- {_listed(changed)} -- and also names "
        f"{_quoted(named)}. synthtwin will not act on both at once. The "
        f"column names in that file are the names your table had when "
        f"the file was written, and answering the question above changes "
        f"which column each name stands for, so a declaration made by "
        f"name would reach a column you were not looking at. Do it in "
        f"two runs. The shortest way: run the command again without that "
        f"file and with {_shown(options)} --replace, which says the same "
        f"about how the file is read, then answer the columns in the "
        f"questions file that run writes, where the names are the ones "
        f"your table really has. Or clear the answers that name columns, "
        f"leave the one about how the file is read, and run the command "
        f"again with that file. Nothing was written."
    )


# -- reading a workbook: what a spreadsheet file refuses --------------
#
# Plan P4-D77. Every one of these is a refusal about a file the person
# pointed at, and each says which limit was passed and what to do about
# it. None of them quotes a cell: a workbook synthtwin refuses may not
# be the reader's own table, and a refusal travels as freely as a
# report does.


def workbook_unreadable(path: str) -> str:
    """Message for a file that begins as a package but is not one."""
    return (
        f"The file {path} begins like a spreadsheet workbook but the "
        f"rest of it could not be opened: the package is damaged or "
        f"incomplete. Please open it in your spreadsheet program, save "
        f"it again as .xlsx, and run the command again."
    )


def workbook_part_unreadable(path: str) -> str:
    """Message for a workbook part that is not well-formed markup."""
    return (
        f"The file {path} is a spreadsheet workbook whose inside is "
        f"damaged: one of its parts is not readable as the markup a "
        f"workbook is made of. Please open it in your spreadsheet "
        f"program, save it again as .xlsx, and run the command again."
    )


def workbook_declares_a_document_type(path: str) -> str:
    """Message for a workbook part carrying a document type declaration."""
    return (
        f"The file {path} contains a document type declaration, which "
        f"no spreadsheet program writes and which is how a file is "
        f"built to make a reader fetch something or expand without "
        f"limit. synthtwin will not read it. Please open the workbook "
        f"in your spreadsheet program, save it again as .xlsx, and use "
        f"that path."
    )


def workbook_is_protected(path: str) -> str:
    """Message for a workbook whose cells are encrypted by a password (lane FORMATS-1)."""
    return (
        f"The file {path} is a workbook protected by a password: its cells are "
        f"encrypted, and synthtwin does not ask for passwords. Please open it "
        f"in your spreadsheet program with the password, remove the password "
        f"(in Excel: File, Info, Protect Workbook, Encrypt with Password, and "
        f"clear it), save it, and run the command again on the saved file. "
        f"A sheet protected without a password needs nothing: it is read as "
        f"it is."
    )


def workbook_is_too_old(path: str) -> str:
    """Message for an Excel 5.0/95 (or older) workbook (lane FORMATS-1)."""
    return (
        f"The file {path} is a workbook saved by Excel 95 or earlier, whose "
        f"layout synthtwin does not read (Excel 97 to 2003 workbooks, .xlsx, "
        f".xlsm, .xlsb and .ods are read). Please open it in your spreadsheet "
        f"program, choose 'Save As' and pick 'Excel Workbook (.xlsx)', then "
        f"run the command again on the saved file."
    )


def workbook_is_not_a_workbook(path: str) -> str:
    """Message for a compound file that holds no workbook (a Word document, say) (lane FORMATS-1)."""
    return (
        f"The file {path} is an Office compound file that holds no workbook "
        f"-- a document or a presentation, say, rather than a table. Please "
        f"check that this is the file holding your table, and run the command "
        f"again on the workbook or CSV file that holds it."
    )


def workbook_is_markup(path: str) -> str:
    """Message for a web page or other markup holding no table, wearing a spreadsheet name (since lane FORMATS-1 a page's tables and Excel 2003 XML are read)."""
    return (
        f"The file {path} is named like a spreadsheet workbook but it "
        f"holds a web page or markup rather than a workbook, and no table "
        f"synthtwin could find in it. Please open "
        f"it in your spreadsheet program, choose 'Save As' and pick "
        f"'Excel Workbook (.xlsx)', then run the command again on the "
        f"saved file."
    )


def workbook_expands_too_far(path: str, limit: int) -> str:
    """Message for a package whose parts expand past the total cap."""
    return (
        f"The file {path} is a spreadsheet workbook whose contents "
        f"expand to more than {limit // 1_000_000} megabytes, which is "
        f"more than synthtwin will open at once. A workbook this large "
        f"is usually one built to exhaust a reader. Please check that "
        f"the file is the table you meant to describe."
    )


def workbook_part_expands_too_far(path: str, limit: int) -> str:
    """Message for one member whose expansion ratio passes the cap."""
    return (
        f"The file {path} is a spreadsheet workbook holding a part that "
        f"expands to more than {limit} times its packed size, which no "
        f"ordinary workbook does and which is how a file is built to "
        f"exhaust a reader. Please check that the file is the table you "
        f"meant to describe."
    )


def workbook_too_many_parts(path: str, limit: int) -> str:
    """Message for a package holding more members than the cap allows."""
    return (
        f"The file {path} is a spreadsheet workbook holding more than "
        f"{limit} parts, which is far more than a workbook of a table "
        f"has. Please check that the file is the table you meant to "
        f"describe."
    )


def workbook_is_packaged_unreadably(path: str) -> str:
    """Message for a workbook packed a way this reader cannot expand.

    WHY THIS IS A REFUSAL OF ITS OWN (plan P4-D289, the repair of review
    item 10 of the files review of 2026-09-18). A workbook is a zip
    package, and two shapes of member cannot be expanded at all: one
    that is encrypted -- a password on the file, which Excel writes for
    a protected workbook -- and one packed by a method the standard
    library does not implement. Both used to escape the reader as a raw
    `RuntimeError` or `NotImplementedError` with no message a person
    could act on. Which of the two it was is not named: it is a fact
    about the packaging rather than about the table, and both have the
    same answer.
    """
    return (
        f"The file {path} is a spreadsheet workbook whose contents are "
        f"packed in a way synthtwin cannot open -- it is protected by a "
        f"password, or it is packed by a method this reader does not "
        f"know. Please open the workbook in your spreadsheet program, "
        f"take the password off it or save it again as an ordinary "
        f".xlsx file, and run the command again. Alternatively, save "
        f"the sheet holding your table as a .csv file and describe "
        f"that instead."
    )


def workbook_part_named_away(path: str) -> str:
    """Message for a member named outside the package."""
    return (
        f"The file {path} is a spreadsheet workbook holding a part "
        f"named as though it belonged outside the file. No spreadsheet "
        f"program writes one, and synthtwin will not read it. Please "
        f"check that the file is the table you meant to describe."
    )


def workbook_cell_too_long(path: str, limit: int) -> str:
    """Message for one cell's text past the cap."""
    return (
        f"The file {path} holds a cell with more than {limit} "
        f"characters of text in it, which is more than a spreadsheet "
        f"cell can hold. Please check that the file is the table you "
        f"meant to describe."
    )


def workbook_holds_too_many_cells(path: str, limit: int) -> str:
    """Message for a sheet holding more cells than the walk will read.

    THE CAP THAT ANSWERS THE MEASURED ATTACK. A workbook may sit well
    inside every other limit and still cost a reader minutes: the
    study's own package packs 5.2 megabytes into 46, which is an
    ordinary ratio, and spends it all on one sheet of a million styled
    rows. Capping the cells read is what bounds the work whatever the
    ratio, so this refusal exists beside the size ones rather than
    instead of them.

    SAVING AS DELIMITED TEXT IS THE ROUTE PAST IT, and the message said
    to delete rows (plan P4-D382). A table of more than a million cells
    is an ordinary table -- the owner's run past a million rows -- and
    deleting rows hands synthtwin a different table. A delimited file
    has no cell cap, so the message names that route first, and the
    trimming only for a sheet whose stray cells are not the table's.
    """
    return (
        f"The sheet in {path} holds more than {limit} cells, which is "
        f"more than synthtwin will read from a workbook. If your table "
        f"really is that large, save the sheet holding it as a .csv file "
        f"(comma-separated text) and describe that file instead: "
        f"synthtwin reads a .csv file of any size. If the sheet holds "
        f"cells that are not part of your table, open the workbook, "
        f"delete them, save it again, and run the command again."
    )


def workbook_too_many_shared_strings(path: str, limit: int) -> str:
    """Message for a shared-string table past the cap."""
    return (
        f"The file {path} is a spreadsheet workbook whose table of "
        f"stored text runs to more than {limit} entries, which is more "
        f"than synthtwin will read at once. Please check that the file "
        f"is the table you meant to describe."
    )


def workbook_too_many_rows(path: str, limit: int) -> str:
    """Message for a sheet claiming more rows than a spreadsheet holds."""
    return (
        f"The file {path} has a sheet reaching past row {limit}, which "
        f"is further than a spreadsheet goes. Please open the workbook, "
        f"delete the rows below your table, save it again, and run the "
        f"command again."
    )


def workbook_too_many_columns(path: str, limit: int) -> str:
    """Message for a sheet claiming more columns than a spreadsheet holds."""
    return (
        f"The file {path} has a sheet reaching past column {limit}, "
        f"which is further than a spreadsheet goes. Please open the "
        f"workbook, delete the columns to the right of your table, save "
        f"it again, and run the command again."
    )


def workbook_has_no_sheet(path: str) -> str:
    """Message for a workbook whose sheets are all hidden, or absent."""
    return (
        f"The file {path} is a spreadsheet workbook with no sheet "
        f"synthtwin can read: it has none at all, or every one of them "
        f"is hidden. Please open it, unhide the sheet holding your "
        f"table, save it again, and run the command again."
    )


def workbook_sheet_not_found(path: str, named: str, known: list[str]) -> str:
    """Message for --sheet naming a sheet the workbook does not have."""
    return (
        f"The file {path} has no sheet called '{_shown(named)}'. Its "
        f"sheets are: {_listed(known)}. Please check the spelling and "
        f"run the command again with one of those names after --sheet."
    )


def workbook_sheets_not_described(
    path: str, chosen: str, position: int, count: int, others: "list[str]", by_size: bool
) -> str:
    """Caution: the sheet a workbook's table was read from, and the other sheets holding records (lane FORMATS-1).

    A WORKBOOK WITH RECORDS ON MORE THAN ONE SHEET IS READ, NOT REFUSED
    (the owner's words of 2026-12-03). The description holds one table,
    so every other sheet holding two rows or more -- a notes sheet, a
    codebook, a second table -- is described as holding nothing and the
    twin writes it empty; this sentence says which sheet was read, why,
    and what the twin holds on the others. Said on `profile`'s own path
    alone, where a sheet's name may be shown: the run is reading the
    person's own file.
    """
    why = "the one holding the most cells" if by_size else "the one you named with --sheet"
    said = (
        f"synthtwin read your table from the sheet '{_shown(chosen)}' of "
        f"{path} (sheet {position} of {count}), {why}."
    )
    if not others:
        return (
            f"{said} To describe another sheet instead, run the command "
            f"again with --sheet followed by its name."
        )
    return (
        f"{said} The other sheet(s) holding rows -- {_quoted(others)} -- "
        f"are not described: the twin writes them EMPTY, in their own "
        f"place in the workbook, so code that reads them from the twin "
        f"finds no rows, and the twin carries nothing of them. To describe "
        f"another sheet instead, run the command again with --sheet "
        f"followed by its name."
    )


def workbook_read_as_another_kind(path: str, kind: str) -> str:
    """Caution: a workbook of another kind than .xlsx read, its twin written as .xlsx (lane FORMATS-1)."""
    named = {
        "xls": "an Excel 97-2003 workbook (.xls)",
        "xlsb": "an Excel binary workbook (.xlsb)",
        "ods": "an OpenDocument spreadsheet (.ods)",
        "xml": "an Excel 2003 XML workbook",
        "html": "a web page holding a table, as many systems export one and name it as a workbook",
    }
    said = named[kind] if kind in named else "a workbook"
    return (
        f"The file {path} is {said}. synthtwin read it as it is, every cell "
        f"as the same cell of an .xlsx workbook reads. The twin is written as "
        f"an Excel workbook (.xlsx), because synthtwin writes no other kind "
        f"of workbook: code that reads the real file with pandas' read_excel "
        f"or R's readxl reads the twin by its own name unchanged: "
        f"please give that code the twin's name; nothing else needs to change."
    )


def workbook_sheet_is_empty(path: str, named: str) -> str:
    """Message for a chosen sheet holding no cell at all."""
    return (
        f"The sheet '{_shown(named)}' of {path} holds no cells at all, "
        f"so there is nothing to describe. Please run the command again "
        f"naming a sheet that holds your table, with --sheet followed "
        f"by its name."
    )


def workbook_table_spans_too_many_cells(path: str, limit: int) -> str:
    """Message for a table whose rectangle passes the cell cap (P4-D165).

    THE CAP ON CELLS STORED WAS NOT A CAP ON THE WORK. A sheet holding
    two stored cells -- `A1` and `ALM1001` -- passed it and then became a
    table of 1,001,000 cells, because every place between the first and
    the last cell of a table is a cell of it whether the sheet stores it
    or not. So the rectangle is measured before a single column is
    built.

    AND A TABLE THAT REALLY IS THAT LARGE IS TOLD ITS ROUTE (plan
    P4-D382): the message spoke only of a stray value, and a table of a
    million rows holds none -- saving it as delimited text, which has no
    cell cap, is what lets it be described.
    """
    return (
        f"The table on a sheet of {path} stretches across more than "
        f"{limit} cells from its first row and column to its last, and "
        f"every place in between becomes a cell of the table even where "
        f"the sheet leaves it empty. That is more than synthtwin will "
        f"read from a workbook. If a stray value stands far below or to "
        f"the right of your table, open the workbook, delete it, save it "
        f"again, and run the command again. If your table really is that "
        f"large, save the sheet holding it as a .csv file "
        f"(comma-separated text) and describe that file instead: "
        f"synthtwin reads a .csv file of any size."
    )


def checked_clocks_described_as_numbers(path: str, position: int) -> str:
    """A checked workbook column read as clocks that the description gives numbers.

    REVIEW ITEM 4 OF LANDING R3. Plan P4-D382 reads a column whose every
    value cell is a time-format number at a whole second under one day
    as clock times, where the reading before read those cells as
    numbers, and a description written before still loads. Checked
    against its own unchanged table, such a description missed its
    role, its type and its counts: a verdict on the file for a change
    in the reading. So the check stops and says to describe the table
    again. The column is named by POSITION, as every refusal on the
    validate path is (V9): this file may not be the person's own table.
    """
    return (
        f"Column number {position} of {path} holds numbers shown as times "
        f"of day, which synthtwin reads as clock times, but the description "
        f"publishes numbers for that column. Either the "
        f"description was made by an earlier version of synthtwin, which "
        f"read those cells as plain numbers, or it describes another "
        f"table. synthtwin did not check the file, because every line "
        f"about that column would be about the change in reading and not "
        f"about the file. Please describe the table again with synthtwin "
        f"profile, make the twin again from the new description, and run "
        f"the check against the new description."
    )


def checked_workbook_sheet_not_found(path: str, sheets: int) -> str:
    """The same refusal for a workbook `validate` was pointed at (V9).

    A sheet's name is text out of the file, which a refusal on the
    validate path may not print, so the sheets are counted, not named.
    """
    return (
        f"The file {path} has no sheet by the name given after --sheet; "
        f"it has {sheets} sheet(s). Please check the spelling and run the "
        f"command again. synthtwin does not print the names it found: "
        f"this file may not be your own table."
    )


def checked_workbook_sheet_is_empty(path: str, position: int) -> str:
    """The empty-sheet refusal by position, for the validate path (V9)."""
    return (
        f"Sheet number {position} of {path} holds no cells at all, so "
        f"there is nothing to check. Please run the command again naming "
        f"the sheet that holds the table, with --sheet followed by its "
        f"name. synthtwin does not print the sheet's name: this file may "
        f"not be your own table."
    )


# THE TWO WAYS A WORKBOOK COLUMN CAN MIX HOW ITS CELLS ARE STORED THAT A
# TWIN CANNOT CARRY (plan P4-D166), named for the sentence below.
MIXED_FORMATS = "formats"
# ...and the mix one level down, which the kind census cannot carry
# either (plan P4-D283): two number format CODES of the same kind, each
# worn by the line. `workbook.mixed_number_formats` names it.
MIXED_CODES = "codes"
# ...and a time format over numbers both inside one day and outside it
# -- a day or more, or below nought -- which a reader such as openpyxl
# returns as two kinds of value (review item 3 of landing R3).
# `workbook.mixed_storage` names it.
MIXED_DAYS = "days"
# ...and clock times stored as numbers beside present cells holding
# another kind of value, such as a word the person has not named with
# `--missing-value`: the clocks are read as numbers there, and their
# twin is not clocks (the repair of review item 3 of landing R3).
# `workbook.mixed_storage` names it.
MIXED_CLOCKS = "clocks"


def workbook_column_mixes_number_formats(path: str, column: str) -> str:
    """Message for a column wearing two number formats of the same kind.

    WHY THIS IS A REFUSAL (plan P4-D283). A description publishes ONE
    number format code per column, so a column wearing two codes of one
    kind -- `0%` on some cells and `0.0` on others -- gets a twin
    wearing the commoner of them everywhere: the values a person reads
    off the two files differ, and code selecting cells by their format
    finds a different population. `workbook.mixed_number_formats` asks
    it, and asks it only where each code is worn by the line, so the one
    cell somebody reformatted is counted into the column's commonest
    format as the owner's sixth ruling of 2026-09-17 says.

    NO CODE IS NAMED IN THE MESSAGE. A custom format code can hold text
    somebody typed -- a unit, a label, a department's name -- so the
    refusal names the column and says what to do, and never what the
    column's cells are dressed in.

    TWO DATE, DATE-AND-TIME OR CLOCK CODES NO LONGER REACH IT (plan
    P4-D382), and the sentence gives its two shapes as examples rather
    than as the whole list: two codes of plain numbers or of lengths of
    time can differ in other ways -- leading zeros, grouping -- and a
    date column refused here was told it differed in decimal places.
    """
    return (
        f"The column '{_shown(column)}' of {path} holds cells wearing "
        f"more than one number format of the same kind -- for example "
        f"some shown with a different number of decimal places, or as "
        f"percentages beside plain numbers. A description carries one "
        f"number format for a column, so a twin would put one of them on "
        f"every cell, and the values you read off the two files would not "
        f"match. Please open the workbook, give every cell of that column "
        f"one number format, save it again, and run the command again."
    )


# WHAT EACH KIND OF NUMBER FORMAT SHOWS A NUMBER AS, in the words the
# storage refusal names a column's mix with (plan P4-D382). The kinds
# are synthtwin's own six words (`dialect.SHEET_FORMAT_KINDS`), so no
# code a person wrote reaches the message.
_SHOWN_AS = {
    "plain": "plain numbers",
    "date": "dates",
    "datetime": "dates with a time of day",
    "time": "times of day",
    "elapsed": "lengths of time",
    "text": "text",
}


def workbook_column_mixes_storage(
    path: str, column: str, mixed: str, kinds: "tuple[str, ...]" = ()
) -> str:
    """Message for a column whose numbers wear two kinds of number format.

    WHY THIS IS A REFUSAL (review item 6 of the files review, plan
    P4-D166). A workbook column can hold some numbers wearing a date
    format and others none. The description publishes how many cells wear
    each kind, and the column's values as one distribution -- nothing that
    says WHICH values were the dates. So such a column is refused, by
    name, rather than twinned wrong. ``mixed`` names the mix, and
    `MIXED_FORMATS` is the one left: numbers stored as text are read since
    plan P4-D187.

    ``kinds`` are the kinds the column's numbers wear, and the message
    names them (plan P4-D382): it said "some shown as dates or times and
    others not" of every mix, which was false of a column of dates beside
    dates with a time -- a mix that is now read, not refused -- and is
    false of dates beside times of day, which still is. Left empty, the
    message speaks of the mix it names most often.

    ``mixed`` of `MIXED_DAYS` is a column whose numbers all wear a time
    format, some inside one day and some outside it -- a day or more, or
    below nought (review item 3 of landing R3): a reader such as
    openpyxl returns the first as a time of day and the others as a date
    with a time, so the message says that, and that the cure is a format
    showing the date on the cells holding one, or a format for a length
    of time on a column of lengths of time. It does not say EVERY
    reader: some hand back a date with a time for each of them.

    ``mixed`` of `MIXED_CLOCKS` is a column of clock times stored as
    numbers, most of its present cells, beside cells holding something
    else that the run does not read as no value (the repair of review
    item 3 of landing R3). The message says that those cells may be
    named as missing with `--missing-value`, which reads the column as
    clocks and counts them as missing values, and otherwise how to give
    the column one kind of value. NO CELL IS QUOTED: the cells
    beside the clocks are the person's own text, and the refusal names
    the column and what to do, as every other refusal here does.
    """
    if mixed == MIXED_CLOCKS:
        return (
            f"The column '{_shown(column)}' of {path} holds times of day "
            f"stored as numbers, and beside them cells holding something "
            f"else -- text, or another kind of value. A twin of that "
            f"column cannot keep both: its times would come back as plain "
            f"numbers, with seconds they never had, so code reading that "
            f"column would get different values from the twin and from "
            f"your table. If those other cells mean that no time was "
            f"recorded, run the command again with --missing-value "
            f"followed by the word they hold (once for each such word): "
            f"the column is then read as times of day, with those cells "
            f"counted as missing values. Otherwise, please open the "
            f"workbook, give that column one kind of value, save it "
            f"again, and run the command again."
        )
    if mixed == MIXED_DAYS:
        return (
            f"The column '{_shown(column)}' of {path} holds numbers all "
            f"shown as times of day, some of them from nought up to one day "
            f"and others a whole day or more -- a date with a time, of which "
            f"the format shows only the time -- or below nought. A reader such "
            f"as pandas hands the first back as a time of day and the others "
            f"as a date with a time, and a twin cannot keep which values "
            f"were which, so code reading that column would get different "
            f"kinds of value from the twin and from your table. Please open "
            f"the workbook, give the cells of that column that hold a date a "
            f"format that shows the date as well, or take the date out of "
            f"them -- or, if the column holds lengths of time, give it a "
            f"format such as [h]:mm -- save it again, and run the command "
            f"again."
        )
    if mixed != MIXED_FORMATS:
        raise ValueError("internal check: an unknown kind of mixed column")
    words: "list[str]" = []
    for kind in kinds:
        if kind in _SHOWN_AS:
            words += [_SHOWN_AS[kind]]
    if len(words) < 2:
        words = [_SHOWN_AS["date"], _SHOWN_AS["plain"]]
    shown = f"some shown as {words[0]}"
    for word in words[1 : len(words) - 1]:
        shown = f"{shown}, some as {word}"
    shown = f"{shown} and others as {words[len(words) - 1]}"
    return (
        f"The column '{_shown(column)}' of {path} holds numbers wearing more "
        f"than one kind of number format -- {shown}. A twin cannot keep "
        f"which values were stored which way, so code that picks out one "
        f"kind would get different answers on the twin and on your table. "
        f"Please open the workbook, give every cell of that column one "
        f"number format, save it again, and run the command again."
    )


def profile_chain_broken(invariant: str, where: str, detail: str) -> str:
    """S23 to S28 (contract 4.6b.11, lane CHa): the chain between columns breaks one of its invariants.

    Reached where a loader reads the chain, as every shipped command's
    does (plan P4-D464).
    """
    return (
        f"The description's chain between columns breaks its rule "
        f"{invariant} at '{_shown(where)}': {detail}. A description "
        f"synthtwin writes always keeps this rule, so this file was changed "
        f"by hand or written by another version of synthtwin. Describe the "
        f"table again with this version, then run the command again."
    )


# -- files from other systems (lane FORMATS) ----------------------------
#
# Every argument is a path, a column's name, a system's name or a count:
# no value of the file reaches a refusal.


def _a_or_an(name: str) -> str:
    """The article before a file kind's name: "an" before a vowel (an Arrow file, an ORC file), else "a" (lane POLISH-1).

    The two messages below said "is a Arrow (Feather) file". A fixed
    function of the name's first letter; raises nothing.
    """
    return "an" if name[:1] in ("A", "E", "I", "O", "U", "a", "e", "i", "o", "u") else "a"


def native_unreadable(path: str, system: str) -> str:
    """Message for a Parquet, SAS, Stata or SPSS file its reader could not open."""
    return (
        f"The file {path} begins like {_a_or_an(system)} {system} file but could not be "
        f"read as one: it may be damaged, cut short, or written by a "
        f"version of {system} this release does not read. Please open it "
        f"in the program that wrote it, save it again, and run the command "
        f"again; saving it as CSV is always read."
    )


def native_without_a_reader(path: str, system: str) -> str:
    """Message for a file kind synthtwin recognises but does not read."""
    return (
        f"The file {path} is {_a_or_an(system)} {system} file, which this release of "
        f"synthtwin does not read. It reads CSV, Excel workbooks, Parquet, "
        f"SAS (.sas7bdat and .xpt), Stata (.dta) and SPSS (.sav). Please "
        f"save the table in one of those formats and run the command again."
    )


def native_column_nested(path: str, column: str) -> str:
    """Message for a Parquet column that holds lists, maps or structures."""
    where = f"The column '{_shown(column)}'" if column else "A column"
    return (
        f"{where} of {path} holds lists, maps or groups of fields in each "
        f"cell rather than one value, and synthtwin describes tables of "
        f"one value a cell. Please flatten that column into columns of "
        f"single values, save the file again, and run the command again."
    )


def native_column_elsewhere(path: str) -> str:
    """Message for a Parquet file whose columns are kept in other files."""
    return (
        f"The file {path} keeps some of its columns in other files that it "
        f"names, and synthtwin reads only the one file it is given. Please "
        f"write the table into one Parquet file and run the command again."
    )


def native_column_type_unknown(path: str, column: str) -> str:
    """Message for a Parquet column of a type synthtwin has no reading for."""
    where = f"The column '{_shown(column)}'" if column else "A column"
    return (
        f"{where} of {path} is stored as a kind of value synthtwin does "
        f"not read (raw bytes, an interval, or a type it does not know). "
        f"Please convert that column to text, numbers or dates, save the "
        f"file again, and run the command again."
    )


def native_dates_out_of_range(path: str, column: str) -> str:
    """Message for a date column holding a date before year 1 or after 9999."""
    return (
        f"The column '{_shown(column)}' of {path} holds a date before the "
        f"year 1 or after the year 9999, which synthtwin cannot write back "
        f"exactly. Please check that column for a mistyped date, correct "
        f"it, and run the command again."
    )


def native_twin_not_writable(column: str, system: str, why: str) -> str:
    """Message for a twin column the native writer cannot store as its source stored it."""
    return (
        f"The twin's column '{_shown(column)}' could not be written into a "
        f"{system} file: {why}. Nothing was written. Please describe the "
        f"table again with this release and run the command again; if the "
        f"problem stays, describe a CSV copy of the table instead."
    )
