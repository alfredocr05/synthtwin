"""The plain-language summary of a profile (plan P1-D5, P1-D6).

The same text is printed to the screen and written beside the profile.
It is written for a researcher who has never programmed: no jargon that
is not explained in the sentence that uses it, no statistical notation,
and every number said in words a person can act on.

It has one job beyond being readable. The profile is computed FROM real
data, so it is real-derived material, and the person running the tool
has to be able to see -- before they move the file anywhere -- exactly
which of their real values it carries and which it does not. That is
what the disclosure section is for, and it is printed every run,
whether or not anything was withheld.

The summary is built from the profile document, never from the table.
That is deliberate: the machine-readable record and the words a person
reads are then two views of the same thing and cannot disagree.

Imports here stay within the allowlist (plan D6.2): this module imports
only from this package.
"""

from synthtwin import contract, dialect, parsing, taxonomy

_ROLE_WORDS = {
    taxonomy.ROLE_EMPTY: "no values at all",
    taxonomy.ROLE_CONSTANT: "one repeated value",
    # This role is never inferred: it appears only when the person
    # running the tool named the column with --identifier, so the words
    # say who decided (review item P1-R6-F8).
    taxonomy.ROLE_IDENTIFIER: (
        "record numbers or codes (you named this column)"
    ),
    taxonomy.ROLE_BINARY: "two possible values",
    taxonomy.ROLE_DATETIME: "dates or times",
    taxonomy.ROLE_COUNT: "whole numbers that count things",
    taxonomy.ROLE_CONTINUOUS: "measured numbers",
    taxonomy.ROLE_CATEGORICAL: "a set of categories",
    taxonomy.ROLE_TEXT: "free text",
    taxonomy.ROLE_UNREPRESENTABLE: (
        "numbers this file format cannot hold"
    ),
}

# Roles whose real labels can appear in the profile, and roles whose
# values never appear in it at all.
_ROLES_WITH_LABELS = (
    taxonomy.ROLE_CONSTANT,
    taxonomy.ROLE_BINARY,
    taxonomy.ROLE_CATEGORICAL,
    # THE LONG TAIL BELONGS HERE OR THIS PAGE UNDERSTATES ITSELF (plan
    # P4-D5, which requires the summary to list every column whose
    # labels will be visible BEFORE anything is written). It is the one
    # role that CHANGED what a column publishes: such a column was free
    # text and published no value at all, and now names its
    # floor-clearing spellings. A page that left it out would tell a
    # person the fewest columns are the ones that disclose.
    taxonomy.ROLE_LONG_TAIL,
)
_ROLES_WITHOUT_VALUES = (
    taxonomy.ROLE_IDENTIFIER,
    taxonomy.ROLE_TEXT,
    taxonomy.ROLE_UNREPRESENTABLE,
)
# THE ONE ROLE IN TWO LISTS, and it is in both because it publishes
# both (residual R-P4-13, landing L8). A compound column carries a
# quantitative block over its numbers AND a label block over its
# words, so a page that named it under one heading would tell a person
# half of what leaves their machine. The sentences it draws are read
# out of its two sub-blocks rather than off the column, which is why
# it needs its own lines rather than a place in either walk above.
_ROLES_WITH_BOTH = (taxonomy.ROLE_COMPOUND,)

_ROLES_WITH_RANGES = (
    taxonomy.ROLE_COUNT,
    taxonomy.ROLE_CONTINUOUS,
    taxonomy.ROLE_DATETIME,
    # THE TWO PHASE 4 RANGE ROLES, and they were in NO list at all
    # until 2026-08-22, so a person reading this page was told nothing
    # about a column of clock times, or about one whose numbers each
    # wear a unit -- two of the kinds of column this phase taught
    # synthtwin to read. Both publish
    # a smallest and a largest value and a ladder between them, which
    # is exactly what this list is for. The affixed role's shared text
    # is disclosed separately below, because it is a spelling and this
    # list is about ranges.
    taxonomy.ROLE_CLOCK,
    taxonomy.ROLE_AFFIXED,
    # AND THE FOURTEENTH ROLE (plan P4-D21). A column of two numbers in
    # one cell publishes a smallest, a largest and a ladder between them
    # FOR EACH POSITION, which is what this list is about; its separator
    # is a spelling and is disclosed with the affixed role's shared text
    # rather than here.
    taxonomy.ROLE_JOINED,
)

# What was decided about a number synthtwin uses as a stand-in for "no
# value", in words. The profile records codes so a program can act on
# them; these are the same decisions for a person to read, and neither
# of these tables holds a value of anybody's table.
_VERDICT_WORDS = {
    taxonomy.VERDICT_MISSING: "counted as 'no value'",
    taxonomy.VERDICT_KEPT: "kept as a number",
}
_REASON_WORDS = {
    taxonomy.REASON_OUTLIER_AND_FREQUENT: (
        "far outside the rest of the column, and in enough rows to be a "
        "convention rather than a reading"
    ),
    taxonomy.REASON_NOT_AN_OUTLIER: (
        "inside the range the rest of the column covers, so it reads as "
        "an ordinary value"
    ),
    taxonomy.REASON_TOO_RARE: (
        "in too few rows to be a convention, and removing it would throw "
        "away a real reading"
    ),
    taxonomy.REASON_TOO_FEW_OTHERS: (
        "there are too few other values in this column to judge it against"
    ),
    taxonomy.REASON_KEPT_BY_USER: "you named it with --keep-value",
}

_RULE = "=" * 66


def _text_of(value: object) -> str:
    """Any value as text, for a message, with display controls shown."""
    return parsing.visible(f"{value}")


def _raw_text_of(value: object) -> str:
    """Any value as text, EXACTLY, for anything that is not a message.

    The display boundary belongs where text meets a screen, and this
    module's own page crosses it once, in `cli`, over the whole text.
    Anything this module ASKS a question about -- is this word one of
    synthtwin's own? -- has to be asked about the text the description
    stores, or the question is put to something the description does not
    hold (review item P3-V9-F3).
    """
    return f"{value}"


def _list_of(value: object) -> list[object]:
    """``value`` when it is a list, an empty list otherwise."""
    if isinstance(value, list):
        return value
    return []


def _numeric_lines(column: "dict[str, object]", floor: int) -> "list[str]":
    """What a column of numbers says about its own shape (stage 3).

    A block written before stage 3 says its smallest, middle and largest
    value. A TAIL BLOCK says its middle, then what each tail holds: how
    many rows lie beyond the boundary rung and how far from it they lie
    on average. It names no smallest and no largest value, because those
    are one row's values and the description does not carry them -- only
    an end at least a tail's own number of rows held, which is a value of
    a group and is said so. A block below its floor says that it is, and
    a block publishing its moments alone says only those.

    AND EACH TAIL'S FIRST LINE IS ABOUT THE TAIL IN FRONT OF IT (plan
    P4-D349, and the review of 2026-09-23 -- item 7's inverse on the
    floor pass, item 11 on the numeric one). There are three of them: a
    tail that NAMES its values, one that publishes its shape, and one
    that publishes neither distance -- and says why, in the words of
    the block's own remark (`_withheld_because`, plan P4-D353): its own
    pair would give back an outer cell or how many hold one value, or the
    other tail's is withheld, or the check did not finish, or this format
    cannot hold the pair. One
    sentence for all three said "not published" over a
    block that printed two of the values below. A published END counts
    as naming one too: at least a tail's own number of rows hold it, and
    the very next line reads "the smallest value itself is 0.0".
    """
    ladder = _map_of(column["percentiles"])
    moments = (
        f"    average: {_text_of(column['mean'])};   "
        f"spread (standard deviation): {_text_of(column['std'])}"
    )
    if "tails" not in column:
        return [
            (
                f"    smallest: {_text_of(ladder['min'])};   "
                f"middle: {_text_of(ladder['p50'])};   "
                f"largest: {_text_of(ladder['max'])}"
            ),
            moments,
        ]
    tails = column["tails"]
    if tails is None:
        return [
            "    fewer values than the smallest group size, so this "
            "description gives no shape for them at all"
        ]
    sides = _map_of(tails)
    low = sides["low"] if "low" in sides else None
    high = sides["high"] if "high" in sides else None
    if not isinstance(low, dict) or not isinstance(high, dict):
        return [
            moments,
            "    too few values to describe either end apart from the "
            "middle, so no step of the ladder is given",
        ]
    lines = [f"    middle: {_text_of(ladder['p50'])}", moments]
    for name, side, end, word, which in (
        ("low", low, ladder["min"], "below", "smallest"),
        ("high", high, ladder["max"], "above", "largest"),
    ):
        listed = side["values"] if "values" in side else None
        names = isinstance(listed, list) and bool(listed)
        rung = _text_of(_rung_at_percent(column, _count_of(side["percent"])))
        percent = _count_of(side["percent"])
        # WHAT THIS LINE SAYS FOLLOWS FROM WHAT THE BLOCK PUBLISHES
        # (plan P4-D349). It said "the 12 smallest values are not
        # published" on every tail block and then printed two of them
        # three lines later: on a column of each integer 0 to 10 ten
        # times, whose low tail lists `0.0, 1.0` and whose high tail
        # lists `9.0, 10.0`, one summary contradicted itself twice and
        # which half a reader believed was whichever they read second.
        # The three shapes a tail can take each have their own sentence
        # now, and each is true of the block it is printed under.
        if names or end is not None:
            lines += [
                (
                    f"    the {_count_of(side['rows'])} {which} values lie "
                    f"{word} {rung}, the value {percent} per cent of the "
                    f"way up, and what this end stands on IS published, "
                    f"below"
                )
            ]
        elif side["mean_distance"] is None:
            lines += [
                (
                    f"    the {_count_of(side['rows'])} {which} values are "
                    f"not published, and neither is how far {word} {rung} "
                    f"-- the value {percent} per cent of the way up -- they "
                    f"lie: {_withheld_because(column, name)}"
                )
            ]
        else:
            lines += [
                (
                    f"    the {_count_of(side['rows'])} {which} values are "
                    f"not published: they lie on average "
                    f"{_text_of(side['mean_distance'])} {word} {rung}"
                    f", the value {percent} per cent of the way up"
                )
            ]
        if end is not None:
            lines += [
                (
                    f"      the {which} value itself is "
                    f"{_text_of(end)}: at least "
                    f"{parsing.tail_units(floor)} rows hold it, so it is a "
                    f"value of a group and not of one row"
                )
            ]
        if names and isinstance(listed, list):
            shown = ""
            for value in listed:
                shown = (
                    _text_of(value) if not shown
                    else f"{shown}, {_text_of(value)}"
                )
            lines += [
                (
                    f"      the values that end lies on: {shown} -- the "
                    f"description names which values, and how many rows "
                    f"hold each follows from them and the distances "
                    f"printed above"
                )
            ]
    return lines


# WHY A TAIL PUBLISHES NEITHER DISTANCE, in the words true of it (plan
# P4-D353). The description says the reason (`taxonomy.tail_withheld_because`),
# and where its own pair is the reason, what that pair would give back
# (plan P4-D357 A): every value, the outermost, or how many rows hold one.
# A side saying none is one whose pair would give back one of the last two,
# and the sentence claims no more than that.
_WITHHELD_BECAUSE = {
    taxonomy.TAIL_PINNED: (
        "on this column the two distances together would give back "
        "something the smallest group protects: the outermost of those "
        "values, or how many rows hold one of them"
    ),
    taxonomy.TAIL_PINS_EVERY: (
        "on this column the two distances together would give those values "
        "back one by one"
    ),
    taxonomy.TAIL_PINS_END: (
        "on this column the two distances together would give back at "
        "least the outermost of those values"
    ),
    taxonomy.TAIL_PINS_A_COUNT: (
        "on this column the two distances together would give back at "
        "least how many rows hold one of those values"
    ),
    taxonomy.TAIL_WITHHELD_FOR_THE_OTHER: (
        "on their own the two distances would not give those values back, "
        "but beside the column's exact average and spread they could give "
        "back the other end's, which are withheld"
    ),
    taxonomy.TAIL_WITHHELD_UNSETTLED: (
        "whether the two distances together would give those values back "
        "could not be settled, so they are withheld"
    ),
    taxonomy.TAIL_WITHHELD_UNHOLDABLE: (
        "the two distances are too large for this file format to hold"
    ),
}


def _withheld_because(column: "dict[str, object]", side: str) -> str:
    """The reason one side of a column publishes neither distance, as a clause."""
    return _WITHHELD_BECAUSE[taxonomy.tail_withheld_because(column["remarks"], side)]


def _rung_at_percent(column: "dict[str, object]", percent: int) -> object:
    """The published rung at one percent, from either half of the ladder."""
    for name, number in (
        ("min", 0), ("p01", 1), ("p05", 5), ("p10", 10), ("p25", 25),
        ("p50", 50), ("p75", 75), ("p90", 90), ("p95", 95), ("p99", 99),
        ("max", 100),
    ):
        if number == percent:
            return _map_of(column["percentiles"])[name]
    finer = _map_of(column["percentiles_between"])
    key = f"p{percent:02d}"
    return finer[key] if key in finer else None


def _map_of(value: object) -> dict[str, object]:
    """``value`` when it is a mapping, an empty mapping otherwise."""
    if isinstance(value, dict):
        return value
    return {}


# The unit an age is counted in, by the mark its block's `top_coded` names
# (plan P4-D454; `taxonomy.AGE_MARKS`).
_UNIT_OF_MARK = {1080: "months", 4695: "weeks", 32871: "days"}


def _labels_of(column: "dict[str, object]") -> "list[str]":
    """A described column's published level labels, in its order; none where it publishes no levels."""
    levels = column["levels"] if "levels" in column else None
    if not isinstance(levels, list):
        return []
    return [f"{level['label']}" for level in levels if isinstance(level, dict) and "label" in level]


def _levels_are_bands(column: "dict[str, object]") -> bool:
    """Whether two in three at least of a described column's levels are bands of ages (plan P4-D472, `taxonomy.a_band_cell`)."""
    levels = column["levels"] if "levels" in column else None
    if not isinstance(levels, list):
        return False
    labels = _labels_of(column)
    bands = [label for label in labels if taxonomy.a_band_cell(label) is not None]
    return bool(bands) and 3 * len(bands) >= 2 * len(labels)


def _count_of(value: object) -> int:
    """``value`` when it is a whole number, zero otherwise."""
    if isinstance(value, int):
        return value
    return 0


def _listed(items: list[str]) -> str:
    """Join names with commas, without handing a list to a text method."""
    text = ""
    for item in items:
        text = item if not text else f"{text}, {item}"
    return text


def _role_words(role: str) -> str:
    """The plain-language name of a role."""
    if role not in _ROLE_WORDS:
        return role
    return _ROLE_WORDS[role]


def _decision_words(code: str) -> str:
    """What was decided about a stand-in number, in words."""
    if code not in _VERDICT_WORDS:
        return code
    return _VERDICT_WORDS[code]


def _because_words(code: str) -> str:
    """Why that was decided, in words."""
    if code not in _REASON_WORDS:
        return code
    return _REASON_WORDS[code]


def _occurrence_shape(column: dict[str, object]) -> dict[str, object]:
    """The repetition mapping a column block carries, or an empty one.

    Absent on every role but the declared identifier, and absent from
    every profile written before version 3, so its absence is an
    ordinary answer here and not a fault.
    """
    if "n_distinct_by_occurrences" not in column:
        return {}
    return _map_of(column["n_distinct_by_occurrences"])


def _number_in(text: str) -> int:
    """A key written as a base-ten number, read back, or zero.

    The repetition mapping's keys are row counts left-padded with zeros
    so that sorted keys are in numeric order; reading one back is what
    turns a key into the number of rows it names. Anything that is not
    a run of digits is not one of those keys and reads as zero.
    """
    if not isinstance(text, str):
        return 0
    if not parsing.is_digit_text(text):
        return 0
    return int(text)


def _repetition_lines(column: dict[str, object]) -> list[str]:
    """What the column's repetition mapping says, in words.

    The profile carries how many different values cover one row, two
    rows and so on. These lines read TWO facts out of that mapping --
    how many values appear in one row only, and the most rows any one
    value covers -- and then say what the mapping is for. They do not
    claim to be the whole mapping: the machine-readable record holds
    every entry, and a summary that printed one line per entry would
    have no bound on its length.

    Both facts are counts of rows and counts of values. Neither is a
    value of the table, and the mapping they come from holds none
    (review item P1-R8-F4).
    """
    shape = _occurrence_shape(column)
    if not shape:
        return []
    alone = 0
    most = 0
    for key in shape:
        occurrences = _number_in(key)
        if occurrences == 1:
            alone = _count_of(shape[key])
        most = max(most, occurrences)
    return [
        (
            f"    how often values repeat: {alone} of the different values "
            f"appear in one row only, and the most repeated of them "
            f"appears in {most} row(s)."
        ),
        (
            "    synthtwin recorded how OFTEN values repeat here, never "
            "which values"
        ),
        (
            "    repeat, so the twin can invent its own codes and repeat "
            "them the same"
        ),
        "    number of times as yours.",
    ]


def _sentinel_lines(column: dict[str, object]) -> list[str]:
    """What the column decided about values that can mean "no value".

    Written from the column block and nothing else, so the words and
    the machine-readable record cannot disagree -- including about the
    value itself. A column whose role publishes values carries the
    candidate's spelling; a column whose role publishes none carries
    `(withheld)` in its place (review item P1-R7-F2). This function
    never decides what may be shown; it shows what the profile holds.

    IT SHOWS IT WITHOUT CALLING A POOLED NAME A NUMBER (review of the
    shipped reports, 2026-08-15). `(withheld)` used to be printed where
    the candidate goes, so the line read "(withheld), in 40 row(s):
    kept as a number" -- a sentence naming a spelling no table wrote.
    Where the profile withholds the candidate the line says the number
    is not named here, which is the fact the profile carries.

    The candidates that appeared in too few rows to be named at all are
    NOT listed here. The column's own remark already says how many
    there were, and a line about them here would have had to say which
    way each one went while the profile deliberately does not record
    that against a candidate it will not name.
    """
    verdicts = _list_of(column["sentinel_verdicts"])
    if not verdicts:
        return []
    # TWO KINDS OF CANDIDATE, AND THE HEADING SAYS WHICH (review item
    # P4-HOLE-F5). This page introduced a placeholder day under a
    # heading promising numbers, which tells a reader the wrong thing
    # about what their own column held.
    days = 0
    numbers = 0
    for item in verdicts:
        found = _text_of(_map_of(item)["candidate"])
        if found in parsing.calendar_placeholders():
            days = days + 1
        elif found != parsing.MISSING_WITHHELD:
            numbers = numbers + 1
    heading = "    numbers synthtwin checks as stand-ins for 'no value':"
    if days and not numbers:
        heading = "    dates synthtwin checks as stand-ins for 'no value':"
    elif days:
        heading = (
            "    numbers and dates synthtwin checks as stand-ins for "
            "'no value':"
        )
    lines = [heading]
    for item in verdicts:
        entry = _map_of(item)
        candidate = _text_of(entry["candidate"])
        if candidate == parsing.MISSING_WITHHELD:
            candidate = "a value not named here"
        lines += [
            (
                f"      {candidate}, in "
                f"{_count_of(entry['n_occurrences'])} row(s): "
                f"{_decision_words(_text_of(entry['verdict']))} "
                f"-- {_because_words(_text_of(entry['reason']))}"
            )
        ]
    return lines


def _shown_spelling(spelling: str) -> str:
    """One absent-value spelling, shown so a reader can tell it apart.

    A SPELLING MADE ONLY OF SPACE IS WRITTEN OUT CHARACTER BY CHARACTER
    (plan P4-D74). Since contract C6-125 a whitespace-only spelling is
    an ordinary key of `missing_by_source`, and the display boundary
    leaves a space alone -- rightly, for a value inside a sentence. Here
    it would print `  (30)`, where a reader cannot tell one space from
    two, or a space from a no-break space, in the one line the report
    has to tell them apart in. Every other spelling crosses the ordinary
    boundary, exactly as before.
    """
    if spelling and not parsing.trimmed(spelling):
        return parsing.spelled_out(spelling)
    return _text_of(spelling)


def _missing_spelling_words(
    column: dict[str, object], floor: int
) -> list[str]:
    """The spellings the absent cells wore, and the two counts beside them.

    A POOLED NAME IS NOT A SPELLING (review of the shipped reports,
    2026-08-15). Version 4's `missing_by_source` pooled every spelling
    under the publication floor into the single key `(withheld)`, which
    is synthtwin's word for "not published here". Listed beside the real
    spellings it read as one of them, so a column of eight EMPTY cells
    said `counted as missing: (withheld) (8)` -- telling the person
    their blanks wore a marker they would have to account for, which was
    false of all eight.

    FROM CONTRACT VERSION 5 THE TWO ARE NOT EVEN IN THE SAME FIELD
    (section 5). The map holds spellings the table wrote and nothing
    else; the blank cells and the pooled remainder are two counts of
    their own, and each is said here as what it is.

    AND EVERY SPELLING CROSSES THE DISPLAY BOUNDARY HERE (C5-3). The
    description now stores a key character for character, so this is
    the surface that has to show it safely -- version 4 stored a key
    that had already crossed, and this line printed it as it stood.
    """
    sources = _map_of(column["missing_by_source"])
    spellings: list[str] = []
    blank = _count_of(column["n_missing_blank"])
    if blank:
        spellings += [
            f"{blank} cell(s) with nothing written in them"
        ]
    for spelling in sorted(sources):
        counted = _count_of(sources[spelling])
        spellings += [f"{_shown_spelling(spelling)} ({counted})"]
    pooled = _count_of(column["n_missing_withheld"])
    if pooled:
        spellings += [
            (
                f"{pooled} cell(s) whose spelling is not named "
                f"here, because fewer than {floor} cell(s) were "
                f"written that way"
            )
        ]
    return spellings


def _width_lines(column: "dict[str, object]") -> "list[str]":
    """How wide this column was read to be, in words (residual R-P4-26).

    THE PROFILE PUBLISHES THREE WIDTH CENSUSES AND SAID NONE OF THEM
    OUT LOUD. `field_widths` records how many figures every cell
    written as a whole number wrote, `pad_widths` how many characters
    the cells written with a leading zero were written in, and
    `fraction_widths` how many figures came after the point. The twin honours both, and
    the twin's report names either one the twin could not reach -- but
    where they are HONOURED, no surface said in words that a column of
    five-figure codes was read as five figures wide and that the twin
    keeps it. A person reading this page found out only by opening the
    JSON, or by not finding out.

    A width is a fact about the WRITING and never a value: it is a
    count of characters, and this line names counts and nothing else.
    """
    said: "list[str]" = []
    for key, words in (
        ("field_widths", "written as a whole number"),
        ("pad_widths", "written with a leading zero"),
        ("fraction_widths", "written after the point"),
    ):
        if key not in column:
            continue
        census = _map_of(column[key])
        if not census:
            continue
        parts: "list[str]" = []
        for width in sorted(census):
            if width == taxonomy.SUPPRESSED_LABEL:
                continue
            parts += [
                f"{width} character(s) in {_count_of(census[width])} cell(s)"
            ]
        if parts:
            said += [
                f"    figures {words}: {_listed(parts)}"
            ]
    return said


# HOW A NEGATIVE NUMBER WAS WRITTEN, in this page's words (landing 2b.2).
# The hyphen-minus in front is the default and this page says nothing of
# it, as it says nothing of a column that groups no thousands.
_NEGATIVE_WORDS = (
    (parsing.NEGATIVE_BRACKETS, "inside brackets, as (12.50)"),
    (
        parsing.NEGATIVE_MINUS_SIGN,
        "with the minus sign of the character tables in front, which is "
        "not the hyphen on a keyboard",
    ),
    (parsing.NEGATIVE_TRAILING, "with the minus after the figures, as 12.50-"),
)


def _group_separator_lines(column: "dict[str, object]") -> "list[str]":
    """The mark this column's numbers wore between thousands, in words.

    THE DESCRIPTION PUBLISHES `group_separator` AND THIS PAGE SAID
    NOTHING OF IT, the gap residual R-P4-26 closed for the widths. A
    column of charges written `2,198.92` is read as grouped with a
    comma, the twin writes the comma back, and until this line the
    only place a person could learn either fact was the JSON. Said out
    loud, a reader knows the twin's cells carry the mark and that code
    reading them has to expect it.

    EVERY NUMERIC BLOCK, not only the column's own. An affixed column
    carries the fact at the top, a joined column once per position and
    a column of numbers with labels inside its numbers half, so the
    blocks are found the way `_empty_bin_lines` finds them and each is
    named where it is not the column itself.

    A mark is a fact about the WRITING and never a value: the line
    names the mark and no number of the table.

    THE MARK IS NAMED IN WORDS (landing 2b.2), from
    `parsing.GROUP_MARK_WORDS`: four of the marks a column may publish
    since that landing cannot be seen on a page, and a line reading
    "numbers written with ' ' between the thousands" names nothing.

    Guarantees: accepts one column block; returns one line per numeric
    block publishing a mark, and none where the block publishes the
    empty string or carries no such key. Determinism: a function of the
    mapping. Raises nothing. No I/O of any kind.
    """
    said: "list[str]" = []
    for where, block in _quantitative_blocks(column, ""):
        if "group_separator" not in block:
            continue
        mark = block["group_separator"]
        words = ""
        for known, named_as in parsing.GROUP_MARK_WORDS:
            if known == mark and known != "":
                words = named_as
        if not words:
            continue
        named = f"{where}: " if where else ""
        said += [
            f"    {named}numbers written with {words} between the "
            f"thousands, and the twin writes {words} between the "
            f"thousands too"
        ]
    return said


def _sign_lines(column: "dict[str, object]") -> "list[str]":
    """How this column's negatives and signed decimals were written.

    THE TWO SPELLINGS LANDING 2b.2 PUBLISHES BESIDE THE MARK, said where
    the mark is said and for its reason: a column of charges written
    `(1,234.56)` for a credit keeps its brackets in the twin, and a
    reader of this page is told so here rather than in the JSON alone. Every
    numeric block is read, as for the mark.

    Guarantees: accepts one column block; returns at most two lines per
    numeric block -- one where it publishes a notation other than the
    minus in front, one where it counts signed decimals -- and none
    otherwise. Determinism: a function of the mapping. Raises nothing.
    No I/O of any kind. The count said is the published one.
    """
    said: "list[str]" = []
    for where, block in _quantitative_blocks(column, ""):
        named = f"{where}: " if where else ""
        if "negative_form" in block:
            form = block["negative_form"]
            for known, words in _NEGATIVE_WORDS:
                if known == form:
                    said += [
                        f"    {named}negative numbers written {words}, and "
                        f"the twin writes them that way too"
                    ]
        if "decimal_plus" in block:
            census = block["decimal_plus"]
            count = 0
            if isinstance(census, dict) and "+" in census:
                count = census["+"]
            if isinstance(count, int) and not isinstance(count, bool) and count > 0:
                said += [
                    f"    {named}{count} numbers written with a point carry "
                    f"a plus in front, and the twin writes that many too"
                ]
        # THE TWO MIXED CONVENTIONS, SAID OUT LOUD (landing 2b.7). A column that
        # mixes two conventions publishes a count for each, and until
        # this line the only place a person could learn that their
        # brackets or their narrow spaces survive into the twin was the
        # JSON. Only a census naming MORE THAN ONE convention is worth a
        # line: where a column writes its negatives one way, the
        # majority key above has already said so.
        if "negative_notations" in block:
            for line in _mixture_lines(
                block["negative_notations"],
                named,
                "negative numbers",
                _NEGATIVE_NOTATION_WORDS,
            ):
                said += [line]
        if "thousands_marks" in block:
            for line in _mixture_lines(
                block["thousands_marks"],
                named,
                "numbers grouped between their thousands",
                parsing.GROUP_MARK_WORDS,
            ):
                said += [line]
    return said


# The four notations a negative may wear, in the words this page uses
# for them. `_NEGATIVE_WORDS` above names three, because the fourth is
# the default a column publishes when it mixes nothing; a census that
# counts the default needs a word for it like any other.
_NEGATIVE_NOTATION_WORDS = (
    (parsing.NEGATIVE_MINUS, "with a minus in front"),
) + _NEGATIVE_WORDS


def _mixture_lines(
    census: object,
    named: str,
    population: str,
    words: "tuple[tuple[str, str], ...]",
) -> "list[str]":
    """One line per convention, where a column mixed more than one.

    A MIXTURE IS WHAT THIS SAYS, and a single convention is what it
    stays silent about: the majority key has its own line already, and
    repeating it here would say the same fact twice on one page.

    THE CONVENTION IS NAMED IN WORDS, never as itself, for the reason
    `_group_separator_lines` names a mark in words: four of the marks a
    column may publish cannot be seen on a page, and a line reading
    "100 numbers grouped with ' '" names nothing at all.

    A count is a count and no value of the table reaches this line.

    Guarantees: accepts one census, how the block is named, what the
    cells are called and the words for each convention; returns one line
    per named convention where the census names two or more, and none
    otherwise. Determinism: a function of those, in the words' own
    order. Raises nothing. No I/O of any kind.
    """
    if not isinstance(census, dict):
        return []
    counted: "list[tuple[str, int]]" = []
    for known, said_as in words:
        if known not in census:
            continue
        count = census[known]
        if isinstance(count, int) and not isinstance(count, bool) and count > 0:
            counted += [(said_as, count)]
    if len(counted) < 2:
        return []
    lines: "list[str]" = []
    for said_as, count in counted:
        lines += [
            f"    {named}{count} of this column's {population} are "
            f"written {said_as}, and the twin writes that many too"
        ]
    return lines


# The marks a moment can wear between its day and its time of day, in
# the words this page uses for them and in the order it says them.
_SEPARATOR_WORDS = (
    (parsing.SEPARATOR_SPACE, "a space"),
    (parsing.SEPARATOR_UPPER_T, "a capital T"),
    (parsing.SEPARATOR_LOWER_T, "a lower-case t"),
)


def _datetime_separator_lines(
    column: "dict[str, object]", floor: int
) -> "list[str]":
    """Which mark stood between the day and the time of day, in words.

    THE DESCRIPTION PUBLISHES A CENSUS OF THESE MARKS (plan P4-D39) AND
    THIS PAGE SAID NONE OF IT. A warehouse writes `2025-09-04 06:16:00`
    with a space, and code that splits on that space depends on it; the
    census is what tells the twin to write it, and a person reading this
    page is owed the same fact in words.

    A POOLED NAME IS NOT A MARK (the rule `_missing_spelling_words`
    follows). Since plan P4-D222 the census pools under `(withheld)` only
    where every mark was worn by fewer rows than `parsing.census_floor`
    (a rarer mark beside a named one is counted into the commonest), so
    that entry is said as a count of values whose mark is not named, never
    as a mark of its own, and the line is the one the census asks.

    A mark is a fact about the WRITING: the line names marks and counts
    of values and nothing else.

    Guarantees: accepts one datetime column block and the floor it was
    made under; returns one line where the census names at least one
    mark or pools any, and none where it is empty or absent -- a column
    that writes no time of day. Determinism: a function of the mapping
    and the floor, in a fixed order. Raises nothing. No I/O of any kind.
    """
    if "datetime_separators" not in column:
        return []
    census = _map_of(column["datetime_separators"])
    parts: "list[str]" = []
    for key, words in _SEPARATOR_WORDS:
        if key in census:
            parts += [f"{words} in {_count_of(census[key])} value(s)"]
    # A key this page has no words for is named as the description spells
    # it rather than dropped: the loader refuses one, but this page is
    # rendered before the loader has read anything.
    known = [key for key, _words in _SEPARATOR_WORDS]
    for key in sorted(census):
        if key in known or key == parsing.MISSING_WITHHELD:
            continue
        # A SLASHED STAMP'S WORD NAMES ITS WRITTEN CLOCK (landing T1,
        # contract NF109), said in words.
        style = parsing.stamp_style(_text_of(key))
        if style is not None:
            parts += [
                f"a space in {_count_of(census[key])} value(s), and then "
                f"{parsing.clock_style_said(style)}"
            ]
            continue
        parts += [f"'{_text_of(key)}' in {_count_of(census[key])} value(s)"]
    if parsing.MISSING_WITHHELD in census:
        pooled = _count_of(census[parsing.MISSING_WITHHELD])
        parts += [
            f"{pooled} value(s) whose mark was too rare to name here, "
            f"because fewer than {parsing.census_floor(floor)} value(s) were "
            f"written with each such mark"
        ]
    if not parts:
        return []
    return [
        f"    between the day and the time of day, written with: "
        f"{_listed(parts)}"
    ]


def _tail_lines(
    column: "dict[str, object]", unit: str, clock: str
) -> "list[str]":
    """Where a column of dates or clock times runs, once its tails are set aside.

    STAGE 3 (plan P4-D328): a column of dates publishes no first or last
    value, so this page says what it does publish -- the two tail
    boundaries, how many values lie beyond each, and how far beyond them on
    average -- in one of three fixed forms: with both distances, with the
    count of different values a tail holds where it publishes them, or
    with nothing where the column has no tails at all; a tail publishing
    neither distance says why in the words of the block's own remark
    (`_withheld_because`). Every figure is one the description itself
    carries.

    A COLUMN A CARRIED RULE COMPUTES (contract 4.6b.7; plan P4-D464, the
    landing that turned the rule steps on in every `synthtwin profile`
    run) publishes no value of its own: its block's other keys are
    `null`, `{}` or `[]`, so both tails are empty and the page says that
    in place of the boundaries it has none of.

    Guarantees: accepts one datetime or clock block, the tail unit's word
    and the clock clause; returns the lines. Determinism: a function of
    the three. Raises nothing. No I/O of any kind.
    """
    low = column["low_tail"]
    high = column["high_tail"]
    if low == {} and high == {}:
        return [
            (
                "    written in the twin by a rule this description carries, "
                "from the column or columns the rule names; no value of this "
                "column's own is published"
            )
        ]
    if not isinstance(low, dict) or not isinstance(high, dict):
        return [
            (
                "    too few values, or too many of them tied at either end, "
                "for this description to publish any value of this column; "
                "the twin writes stand-in values that keep its counts"
            )
        ]
    lines = [
        (
            f"    from {_text_of(low['boundary'])} to "
            f"{_text_of(high['boundary'])} once the "
            f"{_count_of(low['rows'])} earliest and "
            f"{_count_of(high['rows'])} latest values are set aside{clock}"
        )
    ]
    parts: "list[str]" = []
    for name, side, tail in (("low", "earliest", low), ("high", "latest", high)):
        values = tail["values"]
        mean = tail["mean_distance"]
        said = f"the {side} lie"
        if isinstance(values, list):
            said = (
                f"{said} on {len(values)} different value(s), which the "
                f"description lists"
            )
            if mean is not None:
                said = f"{said}, on average {_text_of(mean)} {unit}(s) beyond"
        elif mean is None:
            # THE TAIL THAT PUBLISHES NEITHER DISTANCE (plan P4-D349).
            # Printing "on average None" was never a sentence; what is
            # true of this tail is that the description says how many
            # cells lie beyond the boundary and nothing else about them.
            said = (
                f"{said} beyond it and no distance is published for them: "
                f"{_withheld_because(column, name)}"
            )
        else:
            said = (
                f"{said} on average {_text_of(mean)} {unit}(s) beyond "
                f"(root-mean-square {_text_of(tail['rms_distance'])})"
            )
        parts += [said]
    lines += [f"    {parts[0]}; {parts[1]}"]
    return lines


def _midnight_lines(column: "dict[str, object]") -> "list[str]":
    """Said where every value of a column of moments stood at midnight.

    THE DESCRIPTION PUBLISHES `all_at_midnight` (plan P4-D39) AND THIS
    PAGE SAID NOTHING OF IT. A date stored as the date plus `00:00:00`
    reads as a column of moments, and a reader who sees only its
    earliest and latest value cannot tell that it is really a column of
    dates -- nor that the twin keeps every value at midnight rather than
    making up a time of day for each.

    Guarantees: accepts one datetime column block; returns one line
    where the block publishes `all_at_midnight` as true, and none where
    it is false or absent. Determinism: a function of the mapping.
    Raises nothing. No I/O of any kind.
    """
    if "all_at_midnight" not in column:
        return []
    if column["all_at_midnight"] is not True:
        return []
    return [
        "    every value stood exactly at midnight, so this column holds "
        "dates, and the twin keeps every value at midnight too"
    ]


def _empty_bin_lines(column: "dict[str, object]") -> "list[str]":
    """The stretches this column held nothing in, in words (P4-D32).

    THE DESCRIPTION PUBLISHES A FACT NO OTHER LINE OF THIS PAGE SAYS.
    Every other numeric line here names where the values ARE -- the
    smallest, the middle, the largest, the average, the spread -- and
    a column with two clusters and nothing between them looks, in all
    of them, exactly like one smooth column. A person reading that
    their readings run from 15 to 90 with a middle of 50 has every
    reason to take it that some cell held about 50, and none did.

    AND THE DESCRIPTION NAMES TWO VALUES FOR EACH STRETCH, which this
    page says out loud because it is the one line here that puts a real
    cell's value in front of a reader (review round 1 item 3). The bins
    themselves name no value and no cell -- they are a division of a
    range the line above already prints -- but `empty_edges` names, for
    each stretch, the largest value the column holds below it and the
    smallest above it, and those two are values of real cells. The
    person who is deciding whether they may share the description has
    to be told that in the plain-language page and not only in the
    contract.

    THE COUNT IS SAID AND THE EDGES ARE NOT LISTED. A list of them
    would be arithmetic rather than words on a page written for a
    reader; what this line owes is the SENTENCE that they are there
    and what kind of fact they are. A person who wants the numbers has
    the description.
    """
    return _empty_bin_lines_of(_quantitative_blocks(column, ""))


def _quantitative_blocks(
    column: "dict[str, object]", where: str
) -> "list[tuple[str, dict[str, object]]]":
    """Every block of this column that carries a numeric shape.

    THE KEY IS NOT ALWAYS ON THE COLUMN. A `joined_numbers` column
    carries one block per POSITION under `parts`, and a
    `numbers_with_labels` column carries its numeric half under
    `numbers`; both publish `empty_bins` and `empty_edges` at that
    depth and neither carries them at the top. A page that read the
    column alone therefore told the holder of a joined or compound
    description nothing about the exact values in it (review round 2
    item 1).

    Guarantees: accepts one column block; returns the column itself
    where it carries the key, and otherwise every nested block that
    does, in the order the description writes them. Determinism: a
    function of the mapping. Raises nothing. No I/O of any kind.
    """
    found: "list[tuple[str, dict[str, object]]]" = []
    if "empty_bins" in column:
        found += [(where, column)]
    for key in ("numbers", "labels"):
        if key in column:
            half = column[key]
            if isinstance(half, dict):
                found = found + _quantitative_blocks(
                    half, f"its {key}"
                )
    if "parts" in column:
        parts = column["parts"]
        if isinstance(parts, list):
            for place in range(len(parts)):
                part = parts[place]
                if isinstance(part, dict):
                    found = found + _quantitative_blocks(
                        part, f"part {place + 1} of each cell"
                    )
    return found


def _empty_bin_lines_of(
    blocks: "list[tuple[str, dict[str, object]]]",
) -> "list[str]":
    """The stretch lines for every block that carries the fact.

    Guarantees: accepts the blocks `_quantitative_blocks` found;
    returns the lines they earn, joined in order. Determinism: a
    function of those mappings. Raises nothing. No I/O of any kind.
    """
    lines: "list[str]" = []
    for where, block in blocks:
        lines = lines + _one_blocks_empty_bin_lines(block, where)
    return lines


def _one_blocks_empty_bin_lines(
    column: "dict[str, object]", where: str
) -> "list[str]":
    """The stretch lines for ONE block that carries the fact.

    Guarantees: accepts a block carrying `empty_bins`; returns its
    lines, or none where it names no stretch. Determinism: a function
    of the mapping. Raises nothing. No I/O of any kind.
    """
    if "empty_bins" not in column:
        return []
    bins = column["empty_bins"]
    if not isinstance(bins, list) or not bins:
        return []
    stretches = 0
    last = -2
    for place in bins:
        if not isinstance(place, int):
            return []
        if place != last + 1:
            stretches = stretches + 1
        last = place
    named = f"{where}: " if where else ""
    lines = [
        f"    {named}held no value at all in {stretches} stretch(es) "
        f"of its range, covering {len(bins)} of the "
        f"{parsing.HISTOGRAM_BINS} equal steps between its smallest "
        f"value and its largest"
    ]
    edges = column["empty_edges"] if "empty_edges" in column else []
    if isinstance(edges, list) and edges:
        # HOW MANY DIFFERENT VALUES, counted and not doubled (review
        # round 8 item 7). Two stretches with one value between them
        # name that value twice, so twice the number of pairs is not
        # the number of values a reader is being told about.
        apart: "list[float]" = []
        for entry in edges:
            if not isinstance(entry, list):
                continue
            for one in entry:
                if isinstance(one, (int, float)) and one not in apart:
                    apart += [one]
        # AND THE COMPARISON IT USED TO DRAW IS GONE (review of
        # 2026-09-23, finding 7). It read "the same kind of fact as the
        # smallest and the largest values of this column", and since
        # stage 3 this column publishes neither of those. The fact is
        # named for what it is instead: a value of a real cell, which is
        # what the sentence was trying to convey.
        lines += [
            f"      and for each of those stretches the description "
            f"names the two values your column really holds either "
            f"side of it -- {len(apart)} different value(s) of real "
            f"cells, named as themselves, where neither end of this "
            f"column is"
        ]
    return lines


# A RECORD NUMBER NOBODY DECLARED (plan P4-D401): a column whose question
# offering `identifier` is still open is described as record numbers,
# and the two lines that say a person named it would be false of it.
_UNANSWERED_EVIDENCE = taxonomy.rendered(
    taxonomy.EVIDENCE_UNANSWERED_IDENTITY, ()
)
# ...and one counted in people (plan P4-D406): no answer gives it back.
_HELD_IN_PEOPLE_EVIDENCE = taxonomy.rendered(taxonomy.EVIDENCE_HELD_IN_PEOPLE, ())
# ...and a column of dates counted in rows (plan P4-D433, contract NF130).
_HELD_IN_ROWS_EVIDENCE = taxonomy.rendered(taxonomy.EVIDENCE_HELD_IN_ROWS, ())
# ...and one declared as counted dates its cells did not read as (plan
# P4-D406, contract NF127): held on every table, its dates written again.
_COUNTED_DATES_HELD_EVIDENCE = taxonomy.rendered(
    taxonomy.EVIDENCE_COUNTED_DATES_HELD, ()
)
# ...and one of numbers too large or too small to hold whose made-up
# spellings would be written as real values (lane ID-ROOM4, plan P4-D489,
# contract NF139): spelled one letter or figure wider, or held, whatever the
# answer.
_MADE_UP_SPELLED_EVIDENCE = taxonomy.rendered(
    taxonomy.EVIDENCE_MADE_UP_SPELLED_REAL, ()
)


# THE PATIENT LAYER'S EMPTIED BLOCKS (lane GRa, plan P4-D449; contract
# 4.6c.6 (c) and 4.6c.5 (e), S30): where the patient layer stands,
# a position-like or held column publishes no key but its name,
# place and role. Its words are lane ST's; here it is named and said to
# publish nothing of its own.
_EMPTIED_KEPT = ("name", "position", "role")
# ...and a position-like block keeps the marks its list was read through
# (`patient_rules.POSITION_MARKS` and the dated remark; lane GRb's repair 2,
# Codex's item 6): none is a count, and the block is still emptied.
_POSITION_MARKS = ("top_coded", "top_category_pooled", "top_category_people", "top_coded_year", "present_count_withheld")


def _published_once_a_patient(document: "dict[str, object]") -> "frozenset[str]":
    """The columns a description publishes fixed per patient: its grain's class `patient_fixed` (none without one).

    The same reading as `contract.patient_counted` and
    `inside_relations.fixed_by_the_description`: each such column's block
    is counted over each patient's first row (landing 40h). A fixed
    function of the document. Raises nothing. No I/O.
    """
    relationships = document["relationships"] if "relationships" in document else None
    grain = relationships["grain"] if isinstance(relationships, dict) and "grain" in relationships else None
    classes = grain["classes"] if isinstance(grain, dict) and "classes" in grain else None
    fixed: "set[str]" = set()
    if isinstance(classes, list):
        for entry in classes:
            if isinstance(entry, dict) and "class" in entry and "column" in entry:
                if entry["class"] == "patient_fixed" and isinstance(entry["column"], str):
                    fixed = fixed | {entry["column"]}
    return frozenset(fixed)


def _emptied_by_the_patient_layer(column: "dict[str, object]") -> bool:
    """Whether a block holds no key but its name, place and role, and a position-like column's marks (a switched description's patient layer)."""
    if "statistical_type" not in column or column["statistical_type"] is not None:
        return False
    dated = taxonomy.rendered(taxonomy.REMARK_DATED_VALUES_HELD, ())
    for key in column:
        if key in _POSITION_MARKS or (key == "remarks" and column[key] == [dated]):
            continue
        if key not in _EMPTIED_KEPT and column[key] not in (None, {}, []):
            return False
    return True


def _emptied_lines(column: "dict[str, object]") -> "list[str]":
    """The lines naming a column the patient layer describes by position or holds."""
    return [
        f"{_text_of(column['name'])}",
        "  Nothing of its own is published: with several rows per person, "
        "this column is described by its place in each person's rows, or "
        "held.",
    ]


def _names_in_a_list(names: "list[str]") -> str:
    """Names written one after another, a comma and a space between, joined by hand (the offline audit reads a text method's argument only where it resolves every value in it)."""
    written = ""
    for name in names:
        written = name if not written else f"{written}, {name}"
    return written


def _keyed_lines(column: "dict[str, object]", floor: int) -> "list[str]":
    """The lines a keyed pair adds to its columns' blocks (lane KV, plan P4-D487): none on every other column.

    On the value column: that its counts on the page read every keyed row
    as blank, how many measurements are described each as a column of its
    name, how many of them are held, and that the rare measurements' values
    are read together. On the key column: which column its keys type, and,
    where it names its rare keys, that they are named and never counted.
    Names only counts and column names. Raises nothing. No I/O.
    """
    found: "list[str]" = []
    by_key = column["by_key"] if "by_key" in column else None
    if isinstance(by_key, dict):
        blocks = by_key["key_blocks"] if "key_blocks" in by_key else []
        listed = blocks if isinstance(blocks, list) else []
        held = 0
        # EACH HELD AND EACH TOP-CODED MEASUREMENT NAMED (the orchestrator's
        # LANE KV RULINGS 4 (1), the statistics check's item 2 (d)): the page
        # tells a physician which measurements the twin makes up and which it
        # writes 90 for every value from 90, so no analysis of them is run on
        # the twin unawares. The names are the published keys'.
        held_names: "list[str]" = []
        capped_names: "list[str]" = []
        for entry in listed:
            block = entry["block"] if isinstance(entry, dict) and "block" in entry else None
            if not isinstance(block, dict):
                continue
            if block["role"] == taxonomy.ROLE_IDENTIFIER:
                held = held + 1
                held_names += [_text_of(block["name"])]
            elif "top_coded" in block:
                capped_names += [_text_of(block["name"])]
        found += [
            f"    values typed by a key: the counts of this column on this page "
            f"read as blank every row on which the column "
            f"{_text_of(by_key['key'])} names a measurement; on such a row the "
            f"value is that measurement's, and {_count_of(len(listed))} "
            f"measurements held by {floor} people or more are described each "
            f"as a column of its name ({_count_of(held)} of them held, their "
            f"values made up in the twin)"
            + (
                f"; the measurements fewer than {floor} people hold are read "
                f"together"
                if "pool" in by_key
                else ""
            )
        ]
        if held_names:
            found += [
                "    measurements held, their values made up in the twin: "
                + _names_in_a_list(held_names)
            ]
        if capped_names:
            found += [
                "    measurements whose every value from 90 up is written as 90 "
                "(the rule for an age over 89): "
                + _names_in_a_list(capped_names)
            ]
    if "keyed" in column:
        found += [
            f"    keys: this column says which measurement each row of the "
            f"column {_text_of(column['keyed'])} holds"
            + (
                f"; the measurements fewer than {floor} people hold are named "
                f"in one list, none of them counted"
                if "held_back_names" in column
                else ""
            )
        ]
    return found


def _column_lines(column: dict[str, object], floor: int, in_patients: bool = False) -> list[str]:
    """The block of lines describing one column; `in_patients` where the description publishes it once a patient.

    A column the patient layer publishes fixed per patient (its grain's
    class `patient_fixed`, read by `_published_once_a_patient`) has its
    block counted over each patient's first row, so the count of rows its
    held-back values cover is a count of patients, and the line says so
    (landing 40h; the owner's ruling of 2026-12-11, "show the count of 7
    patients"). Raises nothing of its own. No I/O.
    """
    role = _text_of(column["role"])
    unanswered = (
        role == taxonomy.ROLE_IDENTIFIER
        and _text_of(column["detection_evidence"]) == _UNANSWERED_EVIDENCE
    )
    held_in_people = (
        role == taxonomy.ROLE_IDENTIFIER
        and _text_of(column["detection_evidence"]) == _HELD_IN_PEOPLE_EVIDENCE
    )
    counted_dates_held = (
        role == taxonomy.ROLE_IDENTIFIER
        and _text_of(column["detection_evidence"]) == _COUNTED_DATES_HELD_EVIDENCE
    )
    held_in_rows = (
        role == taxonomy.ROLE_IDENTIFIER
        and _text_of(column["detection_evidence"]) == _HELD_IN_ROWS_EVIDENCE
    )
    spelled_held = (
        role == taxonomy.ROLE_IDENTIFIER
        and _text_of(column["detection_evidence"]) == _MADE_UP_SPELLED_EVIDENCE
    )
    spelled_wider = (
        role == taxonomy.ROLE_UNREPRESENTABLE
        and _text_of(column["detection_evidence"]) == _MADE_UP_SPELLED_EVIDENCE
    )
    said_role = _role_words(role)
    if unanswered:
        said_role = (
            "record numbers or codes, until you answer the question "
            "about this column"
        )
    if held_in_people:
        said_role = (
            "record numbers or codes, because too few people hold "
            "its values"
        )
    if held_in_rows:
        said_role = (
            "record numbers or codes, because too few rows hold its dates"
        )
    if counted_dates_held:
        said_role = (
            "record numbers or codes, because its counts did not read as "
            "the dates you named"
        )
    if spelled_held:
        said_role = (
            "record numbers or codes, whatever the answer, because "
            "synthtwin's own made-up spellings for numbers this large or "
            "this small would be written like some of its values or "
            "cannot be made at its width"
        )
    if spelled_wider:
        said_role = (
            f"{said_role}, each written one letter or figure longer than "
            "its longest value whatever the answer, because synthtwin's own "
            "made-up spellings for numbers this large or this small would be "
            "written like some of its values"
        )
    # A COLUMN COUNTED ABSENT (plan P4-D453): how many of its cells hold a
    # value is not published, and nothing here says the real table is empty.
    counted_absent = "present_count_withheld" in column
    if counted_absent:
        said_role = (
            "written blank in the twin; how many of its cells hold a value "
            "is not published"
        )
        # ...AND A COLUMN OF WORDS SO COUNTED IS WRITTEN AS ITS WORD (lane PL's
        # repair 2, the orchestrator's LANE PL RULINGS 4 (6), Codex's item 8):
        # the twin writes it in the floor's number of cells, never blank.
        if "withheld_words_from" in column:
            said_role = (
                f"a column of words, written in the twin as the made-up word "
                f"'{_text_of(column['withheld_words_from'])}' in {floor} "
                f"cells, the smallest group size, whatever the real table "
                f"holds; how many of its cells hold a value is not published"
            )
    lines = [
        f"  {_text_of(column['name'])}",
        f"    read as: {said_role}",
        f"    why: {_text_of(column['detection_evidence'])}",
        (
            "    values present: not published"
            if counted_absent
            else (
                f"    values present: {_count_of(column['n_present'])};   "
                f"missing: {_count_of(column['n_missing'])}"
            )
        ),
    ]
    # VALUES TYPED BY A KEY (lane KV, plan P4-D487): the lines above speak of
    # the rows that hold no key; these say how the rest is described.
    lines = lines + _keyed_lines(column, floor)
    # THE SAFE HARBOR TOP-CODE (plan P4-D427), said where it was applied.
    # The answer `yes` keeps it (lane SH3, plan P4-D454); `no` lifts it.
    # ...and the pooling of a small top category, said in words true of
    # every column the rule was recorded on, whether or not one was pooled
    # (lane SH3's repair, Codex's item 9: the words said every such value
    # was read as the mark where a few were read below it), naming no count.
    pooled_words = ""
    if "top_category_pooled" in column and _count_of(column["top_category_pooled"]):
        pooled_words = (
            f"; where fewer than {_count_of(column['top_category_pooled'])} "
            f"rows or people hold such values, they are read as the largest "
            f"value below it instead, so no small group is named"
        )
    if "top_coded" in column and taxonomy.age_groups_kept_in_block(column):
        # ...A COLUMN WHOSE GROUPS OF AGES ARE KEPT AS THE TABLE WRITES THEM (the
        # owner's rulings of 2026-12-11; `taxonomy.age_groups_kept`): only one of
        # them holds the ages of 90 or more, so no group is pooled or capped.
        # Read from the description's own groups, however many of its labels
        # are words (Codex's review of release 40g, item 6: `pending` and
        # `unavailable` beside three groups were said capped at 90).
        lines += [
            "    ages over 89: your table writes its ages as groups and only one group holds the ages of 90 or more, "
            "so every group is kept as your table writes it, here and in the twin"
        ]
    elif "top_coded" in column and column["top_coded"] == 90 and _levels_are_bands(column):
        # ...A COLUMN OF BANDS OF AGES (plan P4-D472): its bands past 89 and
        # a band holding 90 are read as one band, never as the number 90.
        lines += [
            f"    ages over 89: every band past 89, and a band holding 90, is "
            f"read as one band written from 90 (\"90 or more\"), or from the "
            f"first age of the band holding 90, here and in the twin"
            f"{pooled_words}, until the Safe Harbor question about this column "
            f"is answered no in the questions file"
        ]
    elif "top_coded" in column and column["top_coded"] == 90:
        lines += [
            f"    ages over 89: every value above 89 is read as "
            f"{_count_of(column['top_coded'])} (\"90 or more\") here and in "
            f"the twin{pooled_words}, until the Safe Harbor question about "
            f"this column is answered no in the questions file"
        ]
    elif "top_coded" in column:
        # ...in the unit its ages are counted in (plan P4-D454).
        mark = _count_of(column["top_coded"])
        unit = _UNIT_OF_MARK[mark] if mark in _UNIT_OF_MARK else "another unit"
        lines += [
            f"    ages over 89, counted in {unit}: every value from {mark} is "
            f"read as {mark} (\"90 years or more\") here and in the "
            f"twin{pooled_words}, until the Safe Harbor question about this "
            f"column is answered no in the questions file"
        ]
    # ...and its ends pooled in people where the description says so (lane
    # HB2, plan P4-D477): the two values each end's band is read as.
    ends = column["top_coded_ends"] if "top_coded_ends" in column else None
    # ...each band at the mean age of its rows where the description says so
    # (`top_coded_band_values`, lane RX-1).
    band = column["top_coded_band_values"] if "top_coded_band_values" in column else None
    if "top_coded" in column and isinstance(ends, list) and len(ends) == 2 and isinstance(band, list) and len(band) == 2:
        lines += [
            f"    ages at its ends: every age up to {_count_of(ends[0])} is read as "
            f"{_count_of(band[0])}, the mean age of those rows, and every age from "
            f"{_count_of(ends[1])} as {_count_of(band[1])}, theirs, here and in the "
            f"twin, so each end is held by the smallest group size's people or "
            f"more; this loses less of the ages' spread than writing each end at its edge, and the variation inside each end is still lost"
        ]
    elif "top_coded" in column and isinstance(ends, list) and len(ends) == 2:
        lines += [
            f"    ages at its ends: every age below {_count_of(ends[0])} is read as "
            f"{_count_of(ends[0])} and every age above {_count_of(ends[1])} as "
            f"{_count_of(ends[1])}, here and in the twin, so each end is held by "
            f"the smallest group size's people or more"
        ]
    # ...and the ages between them that few people hold, each read as the
    # nearest of those the smallest group's people do (plan P4-D779).
    common = column["top_coded_common"] if "top_coded_common" in column else None
    if "top_coded" in column and isinstance(ends, list) and len(ends) == 2 and isinstance(common, list) and common:
        lines += [
            f"    ages few people have: between {_count_of(ends[0])} and "
            f"{_count_of(ends[1])}, an age of fewer people than the smallest group "
            f"size is read as the nearest age of that many or more (kept as they "
            f"are: {len(common)}), here and in the twin"
        ]
    # ...AND THE SAFE HARBOR YEARS (plan P4-D434).
    if "top_coded_year" in column:
        lines += [
            f"    years of birth showing an age over 89: every year up to "
            f"{column['top_coded_year']} is read as {column['top_coded_year']} "
            f"(\"{column['top_coded_year']} or earlier\") here and in the twin, "
            f"until the Safe Harbor question about this column is answered in "
            f"the questions file"
        ]
    spellings = _missing_spelling_words(column, floor)
    if spellings:
        lines += [f"    counted as missing: {_listed(spellings)}"]
    lines = lines + _sentinel_lines(column)
    lines = lines + _width_lines(column)
    lines = lines + _group_separator_lines(column)
    lines = lines + _sign_lines(column)
    lines = lines + _empty_bin_lines(column)
    if role in _ROLES_WITH_LABELS:
        levels = _list_of(column["levels"])
        shown = [
            f"{_text_of(_map_of(level)['label'])} "
            f"({_count_of(_map_of(level)['count'])})"
            for level in levels
        ]
        if shown:
            lines += [f"    values in the profile: {_listed(shown)}"]
        withheld = _count_of(column["suppressed_levels"])
        if withheld:
            lines += [
                (
                    f"    values left out because too few "
                    f"{'patients share' if in_patients else 'people or rows hold' if 'pool_in_people' in column else 'rows share'} them: "
                    f"{withheld} (covering "
                    f"{_count_of(column['suppressed_rows'])} {'patients' if in_patients else 'rows'})"
                )
            ]
        # ...AND THE SCALE OF THE ONES THAT WERE NUMBERS (plan P4-D301).
        # A person reading this page is owed every fact the
        # description carries about the values it will not name, and
        # this one is the reason a statistic over the twin's numbers
        # here means something. The line stands only where the block
        # speaks; where it says nothing there is nothing to print, and
        # printing a "not published" line would tell a reader which of
        # the block's several silences it was -- a column with no
        # held-back numbers at all, or one of the refusals contract
        # 6.3.3 states, which is what the floor exists to withhold.
        #
        # AND THE SENTENCE SAYS WHAT IS NOT THERE, which costs nothing
        # and is owed (owner's decision of 2026-09-21, plan P4-D302).
        # This line used to print a spread beside the average. It is not
        # published any more, because a mean and a spread together solve
        # a tightly spaced pool for its own values -- so a person
        # reading this page would otherwise be left to assume the twin's
        # own spread over these cells meant something. It does not. The
        # clause is printed on EVERY column that reaches this line, so
        # it tells a reader nothing about which column they are looking
        # at.
        scale = _map_of(column["suppressed_numbers"])
        if _count_of(scale["n_cells"]):
            lines += [
                (
                    f"    of those, the ones that were numbers: "
                    f"{_count_of(scale['n_cells'])} cells, "
                    f"average {_text_of(scale['mean'])}"
                ),
                (
                    "      this description does not say how far apart "
                    "they lay, so a spread over them is not a fact "
                    "about your table"
                ),
            ]
    if role in (taxonomy.ROLE_COUNT, taxonomy.ROLE_CONTINUOUS):
        lines = lines + _numeric_lines(column, floor)
    if role == taxonomy.ROLE_DATETIME:
        # A column written on two clocks is published on one, and this
        # line has to say which, or a reader compares a UTC time with
        # the wall clock they remember writing down.
        clock = ""
        if _text_of(column["datetimes_read_at"]) == "utc":
            clock = (
                "  (written in more than one time zone, so these are "
                "given at UTC)"
            )
        lines = lines + _tail_lines(
            column, _text_of(column["tail_unit"]), clock
        )
        lines = lines + _datetime_separator_lines(column, floor)
        lines = lines + _midnight_lines(column)
    if role == taxonomy.ROLE_CLOCK:
        # THE SAME LINE FOR A COLUMN OF CLOCK TIMES (stage 3), counted in
        # the form's own unit.
        unit = "minute"
        form = _text_of(column["clock_form"])
        if form in parsing.CLOCK_FORMS and parsing.clock_step(form) == 1:
            unit = "second"
        # THE WRITTEN CLOCK IN WORDS (landing T1, contract NF109), where it
        # is not the two-figure 24-hour clock every earlier page wrote.
        if form in parsing.CLOCK_FORMS[2:]:
            lines += [
                f"    written with "
                f"{parsing.clock_style_said(parsing.clock_style_of(form))}"
            ]
        lines = lines + _tail_lines(column, unit, "")
    if role == taxonomy.ROLE_IDENTIFIER:
        # A column is here because the reader of this summary put it
        # here. Saying so keeps the words honest: synthtwin never works
        # this role out for itself (review item P1-R6-F8).
        lines += [
            (
                f"    {_count_of(column['n_distinct'])} different values, "
                f"between {_count_of(column['min_length'])} and "
                f"{_count_of(column['max_length'])} characters long. The "
                f"values themselves are not in the profile: this column "
                f"publishes no value of the table."
            ),
        ]
        # THE ONE TEXT OF THE TABLE THIS ROLE CARRIES, said where the
        # person reads what the column publishes (owner ruling of
        # 2026-09-17, item 1; contract 7.12a). A summary that promised
        # nothing of the column and stayed silent about a published prefix
        # would claim less than the profile holds.
        prefixes: dict[str, object] = {}
        if "layout_prefixes" in column:
            prefixes = _map_of(column["layout_prefixes"])
        for scope in sorted(prefixes):
            opening = _text_of(prefixes[scope])
            if scope == parsing.PREFIX_OF_THE_COLUMN:
                lines += [
                    (
                        f"    Every value opens with the same text, "
                        f"'{opening}', and the profile records that text so "
                        f"the twin's values open with it too."
                    )
                ]
                continue
            lines += [
                (
                    f"    Every value written in the layout {_text_of(scope)} "
                    f"opens with the same text, '{opening}', and the profile "
                    f"records that text so the twin's values in that layout "
                    f"open with it too."
                )
            ]
        # What the profile records about REPETITION, which is a fact
        # about the column and not a value of it (review item P1-R8-F4).
        # It goes before the sentence about who decided the role so that
        # the two claims about what is and is not recorded read together.
        lines = lines + _repetition_lines(column)
        if unanswered:
            lines += [
                (
                    "    Nobody has answered the question synthtwin asked "
                    "about this column. Answer it in the questions file and "
                    "describe the table again with --answers, and the "
                    "column is described as your answer says."
                ),
            ]
        elif held_in_people:
            lines += [
                (
                    "    Each row of this table belongs to a person, and "
                    "some value of this column is held by too few people "
                    "to be published, so none of its values is."
                ),
            ]
        elif held_in_rows:
            lines += [
                (
                    "    No column of this table that names a person on "
                    "several rows names as many people as the smallest group "
                    "size, so each row is counted as its own, and some date "
                    "of this column falls on too few rows to be published, "
                    "so none of its values is."
                ),
            ]
        elif counted_dates_held:
            lines += [
                (
                    "    You said this column writes its dates as counts, "
                    "and its cells did not read as such dates, so none of "
                    "its values is published: a count that names a date "
                    "is that date. Write every date in it the same way -- "
                    "all as counts in one spelling, or all as text -- and "
                    "describe the table again."
                ),
            ]
        else:
            lines += [
                (
                    "    synthtwin never decides this for itself: a column "
                    "holds record numbers only when you say so with "
                    "--identifier."
                ),
            ]
    if role == taxonomy.ROLE_TEXT:
        length = _map_of(column["length"])
        lines += [
            (
                f"    text between {_count_of(length['min'])} and "
                f"{_count_of(length['max'])} characters long. The text "
                f"itself is not in the profile."
            ),
            # What the role MEANS, in one line: synthtwin ruled readings
            # out and settled on none. The column's own remark carries
            # the option to declare it when its values never repeat, so
            # this line does not repeat that (review item P1-R6-F8).
            (
                "    No value of this column reaches the profile, and "
                "synthtwin makes no claim about what these values mean."
            ),
        ]
    for remark in _list_of(column["remarks"]):
        lines += [f"    worth knowing: {_text_of(remark)}"]
    return lines


def words_of_your_own(
    document: dict[str, object],
) -> "list[tuple[str, str, int]]":
    """The person's OWN spellings this description names, and where.

    Each entry is one spelling, the column that names it, and how many
    of that column's cells wore it. A spelling named by two columns is
    two entries, because a person deciding whether to move this file is
    looking for where their word went and not for how many words there
    were.

    WHAT THIS IS FOR, AND IT IS THE WHOLE OF REVIEW ITEM P3-V9-F1.
    Contract 5 section 3.3.1 fixes the derivation: every key of a
    published `missing_by_source` that is not blank and is not a member
    of synthtwin's own twenty-three published words is a spelling somebody
    typed after `--missing-value`. So a version 5 description CARRIES
    the person's own declared word, character for character, wherever
    the floor permits the group to be named and the column publishes
    values at all -- and until this function existed, no page said so.
    The summary told the reader the opposite: that synthtwin would not
    keep a record of any word outside those twenty-three, printed four
    screens under `counted as missing: <their word> (12)`.

    A FALSE ASSURANCE ABOUT WITHHOLDING IS WORSE THAN NO ASSURANCE.
    The profile is safer to move than the table because of what it
    holds back; a researcher who reads that their diagnosis code is
    absent, and it is not, shares the file on the strength of the
    sentence.

    Guarantees:

    - Inputs: a profile document as built by `profile.build_document`.
      No table and no file is consulted.
    - Determinism: sorted by column position, then by spelling, so two
      runs over one document produce one list.
    - Errors raised: none for a document this package built.
    - Boundary: the spellings are returned RAW, as the document stores
      them from contract version 5 (C5-3). Every caller prints them
      through the display boundary -- the summary through
      `parsing.visible_lines` over the whole page, the command line
      through its own `_shown` -- which is where a key is made safe to
      show and is the same rule `_missing_spelling_words` follows.

    THE QUESTION IS ASKED OF THE RAW SPELLING, and the answer is the raw
    spelling (review item P3-V9-F3's sweep). The first version of this
    function escaped a key before asking whether it is one of
    synthtwin's own words and returned the escaped text -- which made
    the sentence above false, and put a comparison on the wrong side of
    a boundary that exists for screens. No page moves a byte either way,
    because the whole summary crosses the boundary once in `cli` and
    crossing it twice changes nothing; what would have moved is a
    consumer comparing what this returns with the description's own key.
    """
    found: list[tuple[str, str, int]] = []
    for entry in _list_of(document["columns"]):
        column = _map_of(entry)
        name = _raw_text_of(column["name"])
        sources = _map_of(column["missing_by_source"])
        for spelling in sorted(sources):
            raw = _raw_text_of(spelling)
            if taxonomy.is_published_vocabulary(raw):
                continue
            found += [(raw, name, _count_of(sources[spelling]))]
    return found


def words_behind(named: "list[tuple[str, str, int]]") -> int:
    """How many words somebody TYPED the listed spellings came from.

    WHY THIS IS NOT `len(named)` (review item P3-V10-F9; plan amendment
    A-P3-42 clause 5). `words_of_your_own` returns one entry per
    spelling per column, because a person looking for their word wants
    to know every place it went. That is the right list and it is the
    wrong COUNT for a sentence about what the person did: one
    `--missing-value XX` over a table holding eleven `XX` cells and
    eleven `" xx "` cells publishes two spellings, and the screen said
    "Words you typed after --missing-value are written into the
    description" about one word they typed and one spelling their table
    chose. Nothing was hidden and nothing was wrong about the list; the
    attribution was wrong, and a person reading it goes looking for a
    second option they never gave.

    THE GROUPING IS THE PRODUCER'S OWN, not a second rule.
    `settings.declaration_matching` has one permitted value -- the exact
    number where the spelling reads as one, else the trimmed and folded
    spelling -- and it is the rule that decided which cells each
    declaration took. Grouping the published spellings by it therefore
    counts declarations exactly as the producer counted them
    (`n_declared`, contract 5 C5-18 as amended), and the same way the
    validator's own recovery does.

    Guarantees:

    - Inputs: the list `words_of_your_own` returns. Nothing is read.
    - Determinism: a fixed function of that list.
    - Errors raised: none.
    - Boundary: a count leaves this function and no spelling does.
    """
    identities: dict[object, int] = {}
    for spelling, _column, _count in named:
        exact = taxonomy.exact_of_spelling(spelling)
        if exact is None:
            identities[("word", parsing.folded(spelling))] = 1
        else:
            identities[("number", exact)] = 1
    return len(identities)


def _your_own_words_lines(document: dict[str, object]) -> list[str]:
    """Which of the reader's own words this description names, by name.

    THIS PAGE HAS TO SAY IT ON ITS OWN FACE (review item P3-V9-F1). A
    person is handed one of the five files, not the set, and the one
    they can read is this one. The column blocks above already print
    every spelling among `counted as missing:`, but nothing there tells
    the reader which of those spellings is a word THEY typed rather
    than a word their table happened to hold -- and the word they typed
    is the one they chose, so it is the one they can be wrong about.

    Nothing new leaves the machine here. Every spelling listed is
    already printed in its own column's block on this page and stored
    in the description beside it; what this adds is the sentence that
    tells a reader which of them came off their command line.

    IT LISTS SPELLINGS AND COUNTS WORDS (review item P3-V10-F9). A word
    somebody typed can reach the description under several spellings,
    because the cells decide the spellings and the person decides the
    word. So the list below has a line per spelling and the sentence
    over it counts what was typed, and where the two numbers differ the
    page says which side each came from rather than leaving the reader
    to think they gave an option they never gave.
    """
    named = words_of_your_own(document)
    if not named:
        return [
            "    The settings are not the whole description, though, and",
            "    no column of this one names a word of your own. That is",
            "    this run and not a rule: it is what the floor, the roles",
            "    of your columns and your table's own cells came to, and",
            "    another table under the same command could name one.",
            "",
        ]
    words = words_behind(named)
    # The sentence is about the words THIS DESCRIPTION NAMES and not
    # about how many were typed, because those are two numbers and the
    # second is on the line above ("named as 'no value': 2"). A person
    # can name two words and have one of them reach the description,
    # which is the ordinary outcome when the other one's cells fall
    # below the floor.
    if words == 1:
        lines = [
            "    WORDS OF YOUR OWN THAT THIS DESCRIPTION NAMES. The settings",
            "    are not the whole description, and this word of yours is",
            "    written into it -- and printed above -- exactly as your",
            "    table spelled it:",
        ]
    else:
        lines = [
            "    WORDS OF YOUR OWN THAT THIS DESCRIPTION NAMES. The settings",
            f"    are not the whole description, and these {words} words of",
            "    yours are written into it -- and printed above -- exactly",
            "    as your table spelled them:",
        ]
    for spelling, column, count in named:
        lines += [f"      {spelling} -- in {column} ({count} cell(s))"]
    if len(named) > words:
        lines += [
            "    There are more lines there than words you named, because",
            "    your table wrote "
            + ("that word" if words == 1 else "some of those words")
            + " more than one way and",
            "    each way is a line of its own. What you typed decided",
            "    which cells count as missing; your table decided how each",
            "    of them is spelled here.",
        ]
    return lines + [
        "    If one of those spellings is something you would not send in",
        "    an email, neither this description nor this page may go",
        "    anywhere until you have dealt with it.",
        "",
    ]


def _declared_count(settings: dict[str, object], key: str) -> int:
    """How many values were declared under ``key``, or zero.

    Zero is also the answer for a profile written under the older shape,
    where the key held the spellings themselves rather than a count.
    Reading that shape is not this function's job; not falling over on
    it is.
    """
    if key not in settings:
        return 0
    block = _map_of(settings[key])
    if "n_declared" not in block:
        return 0
    return _count_of(block["n_declared"])


def _declaration_lines(document: dict[str, object]) -> list[str]:
    """What the profile records about the values the person named.

    Guarantees:

    - Inputs: a profile document as built by `profile.build_document`.
    - Determinism: the text depends only on the document.
    - Errors raised: none for a document this package built.
    - Boundary: no spelling of the PERSON'S reaches the lines rendered
      from the SETTINGS BLOCK, because none reaches that block (review
      item P1-R7-F2). From contract version 5 the block also names
      which members of synthtwin's own twenty-three published words were
      typed; these lines say that it does and print how many, and they
      do not repeat the members -- saying the fact is what the contract
      asks of this page (its section 6.6), and a page that travels says
      no more than it must. The block CLOSES with
      `_your_own_words_lines`, which does print the person's own
      spellings, out of the columns that named them and off this same
      page; the boundary that governs those is the display boundary
      every spelling on this page crosses, not silence.

    WHAT THESE LINES MAY NOT CLAIM. The first version of them told the
    person that a value they typed was in neither file, on the reasoning
    that they typed it because it was a value of their table and it was
    therefore held back like any other. That was false, and provably so:
    a column of 200 readings
    with three cells of `-999`, profiled with `--keep-value -999`,
    printed `smallest: -999.0` four lines above. The publication was
    right -- declaring a value KEPT says it is real data, so it is an
    ordinary number of that column, and every column of numbers
    published a real smallest and a real largest; that is what a range
    was. What was wrong was the paragraph, and a person deciding whether
    to move this file has to be able to trust the paragraph exactly.
    Overclaiming safety is worse than claiming less.

    AND SINCE LANDING 3.3 THE SAME RUN PRINTS NO SUCH LINE: the tail
    rule publishes an end only where at least max(`small_cell_floor`, 3)
    rows hold it, so three cells of `-999` are counted in the group
    beyond the low boundary and the number itself is named nowhere. The
    paragraph says that too, because the reverse error -- telling a
    person their kept value will be published when it will not -- is
    the same kind of untruth in the other direction.

    So these lines separate the settings from the columns, and the two
    directions from each other. Each statement below was checked against
    what the code does:

    * the settings record counts and the matching rule; in the settings
      block never a spelling of the person's own, in both directions
      and on every role -- and, from contract version 5, which members
      of synthtwin's own published vocabulary were among them;
    * a value named as 'no value' is counted absent, and its spelling is
      listed by its column as one of the spellings it counted as missing
      -- but only where that column publishes values at all and at least
      `small_cell_floor` rows share it, otherwise it is pooled unnamed;
    * a value named as real data is data from that point on, so it can
      be the smallest or largest number of a column of numbers where
      at least max(`small_cell_floor`, 3) rows hold that number, and is
      otherwise counted in the group of outermost values the tail rule
      of stage 3 describes without naming (contract 6.7a) -- the
      sentence said HOWEVER FEW rows hold it until landing 3.3, which
      was true of a range that always published its two ends and is
      false of one that publishes an end only where a group holds it;
      and it can be one of the labels of a column of categories only
      when at least `small_cell_floor` rows share it;
    * a column that publishes nothing at all -- record numbers, free
      text, numbers no format can hold -- publishes no VALUE of the
      table, in either direction, and now in every field of its block
      rather than in the fields somebody remembered. What it does
      publish, since plan P4-D85, is which of SYNTHTWIN'S OWN words its
      absent cells were spelled with: `NA`, `N/A`, `NULL` and the rest
      of the closed vocabulary are this package's words and no table's,
      so naming them discloses nothing of the column and lets the twin
      write the holes the table wrote. A column that publishes no value of
      the table publishes none of the person's own spellings either
      way, declared or not, because no loader holding one document
      could tell one from a value of the column. A value named with
      `--keep-value` used to travel out of a declared identifier column
      as the `candidate` of a sentinel verdict, which is the one
      remaining way a spelling could leave a column declared precisely
      to keep its spellings in (review item P1-R7-F2). The decision and
      the rows it accounted for are still published; the spelling reads
      `(withheld)`.

    THE CLOSING SENTENCE WAS RETIRED TWICE, and only the second time
    was it retired for the right reason. It began by telling the person
    to keep a note of their own command line because synthtwin would
    keep no record of which values they had named. Contract version 5
    made that false of synthtwin's own twenty-three words, since the
    settings now name which of them were typed -- so the sentence was
    narrowed to the words that are NOT synthtwin's, which carried the
    defect forward whole rather than repairing it.

    IT WAS FALSE OF THE VERY RUN IT WAS WRITTEN FOR (review item
    P3-V9-F1). Sixty numbers and twelve cells reading a declared
    marker, at the ordinary floor, publish that marker in
    `missing_by_source` -- correctly, because contract 5 section 3.2
    way 4 is what makes the description readable back -- and this page
    prints it four screens above as `counted as missing: <the marker>
    (12)`. So the page told a researcher their word was not kept while
    showing them the word it had kept. A person who believed it could
    hand on a description carrying a diagnosis code they had been told
    was absent, and the profile is only safer to move than the table
    because of what it withholds: a false assurance about what it
    withholds is worse than no assurance.

    Both halves now say WHERE they hold. The settings-block half keeps
    the claim contract 5 section 6 actually holds to and names its
    scope; `_your_own_words_lines` closes the block by naming the words
    the columns kept, so the page states the exposure rather than
    denying it.

    AND THE OPENING SENTENCE WAS CORRECTED IN THE SAME FAMILY, one
    stage earlier, because the page contradicted itself on the run that
    matters most (plan amendment A-P3-30). It said "the spellings YOU
    typed are not written into its settings" and then, eight lines
    lower, told the person who typed `n/a` that the description records
    which of synthtwin's own words they named. Both halves were true and
    the pair was not readable: the reader who has to act on this page is
    exactly the reader who typed one of the twenty-three. The opening now
    names the exception where it makes the claim.

    Nothing is said on a run where nothing was declared. A sentence
    printed on every ordinary run is a sentence people stop reading, and
    the person who has to see this is the person who typed a value.
    """
    settings = _map_of(document["settings"])
    kept = _declared_count(settings, "kept_values")
    declared_missing = _declared_count(settings, "declared_missing_values")
    if not kept and not declared_missing:
        return []
    floor = _count_of(settings["small_cell_floor"])
    lines = [
        "  Values you named yourself, with --keep-value or",
        "  --missing-value:",
        (
            f"    named as real data: {kept};   named as 'no value': "
            f"{declared_missing}"
        ),
        "    The profile records how many DIFFERENT values you named",
        "    each way, and the rule it used to match them. Naming one",
        "    value twice, or naming it again with other spacing or",
        "    capitals, counts once: synthtwin reads those as one value.",
        "    For a value that is one of synthtwin's own words --",
        "    the ones described lower down -- it also records which of",
        "    those words it was. A word of YOUR OWN is not written",
        "    into its settings. That is a rule about the settings and",
        "    nothing else, so read the next lines before you decide",
        "    this file may travel: naming a value does not hide it",
        "    from the description of the column it is in,",
    ]
    if kept and declared_missing:
        # Both options were used, so the reader is about to be given two
        # rules and has to be told they are not one rule said twice.
        lines += [
            "    and the two directions do not work the same way:",
        ]
    else:
        lines += [
            "    and here is what that means:",
        ]
    if declared_missing:
        lines += [
            "      a value you named as 'no value' is counted as absent,",
            "      and THE WORD ITSELF is then written into that column's",
            "      description and printed on this page, spelled character",
            "      for character as your table spelled it, if at least",
            f"      {floor} rows share that spelling and that column",
            "      publishes any values at all. Below that many rows it is",
            "      counted without being named, and a column that publishes",
            "      no values names no spelling at all;",
        ]
    if kept:
        lines += [
            "      a value you named as real data IS data from then on,",
            "      so it appears wherever that column publishes values:",
            "      as the smallest or largest number of a column of",
            f"      numbers if at least {max(floor, 3)} rows hold that number,",
            "      and otherwise counted in the group of smallest or",
            "      largest values that column describes without naming",
            "      them; or as one of the labels of a column of",
            f"      categories if at least {floor} rows share it.",
        ]
    lines += [
        "    A column that publishes nothing -- record numbers, free",
        "    text -- names no value of yours either way. Where its empty",
        "    cells were spelled with one of synthtwin's own words, such",
        "    as NA, it says which word and how many, because that word",
        "    is synthtwin's and not your table's; a spelling of your own",
        "    it never names.",
    ]
    return (
        lines
        + _own_words_lines(settings)
        + _your_own_words_lines(document)
    )


# The twenty-three words of the published vocabulary, counted rather than
# repeated. The contract fixes the list in its own appendix; this page
# says that the description records WHICH of them were typed, and how
# many, because a person deciding whether to move this file has to know
# what it carries about what they typed (contract 5 section 6.6).
_OWN_WORD_KEYS = ("built_in_texts", "built_in_numbers", "built_in_dates")


def _own_words_named(settings: dict[str, object], key: str) -> int:
    """How many of synthtwin's own published words one option named."""
    record = _map_of(settings[key])
    found = 0
    for name in _OWN_WORD_KEYS:
        if name in record:
            found = found + len(_list_of(record[name]))
    return found


def _own_words_lines(settings: dict[str, object]) -> list[str]:
    """Which of SYNTHTWIN'S OWN words the settings record you named.

    Two sentences, and which of them is printed depends on the run
    rather than on a rule somebody has to remember: a person who named
    only words of their own is told the settings record none of them,
    and a person who named one of synthtwin's is told they record that.

    THE SCOPE OF EVERY SENTENCE HERE IS THE SETTINGS BLOCK, and saying
    so is the repair of review item P3-V9-F1. These lines used to close
    by sending the person away to their own shell history for a record
    of any word outside the twenty-three, on the ground that synthtwin
    would keep none. Read as it stood, that spoke for the whole
    document, and it was false of one from the moment contract version
    5 landed: a word of the person's own reaches its column's
    `missing_by_source` under the ordinary floor, and this same page
    prints it four screens above beside the count of cells that wore
    it. What the settings block does not carry is still worth saying --
    it is the one field a declaration is compared against every column
    through -- but it is said with its scope attached, and
    `_your_own_words_lines` below names the words the columns DID keep.
    """
    kept = _own_words_named(settings, "kept_values")
    absent = _own_words_named(settings, "declared_missing_values")
    named = kept + absent
    # THE THIRTEEN ARE NOT SPELLED OUT HERE, and that is deliberate.
    # Three of them are numbers, and a page that travels printing a
    # number beside a column's own facts is a page a reader can mistake
    # for a statement about that column. The list is synthtwin's own and
    # is published in its description contract; what this page owes is
    # the FACT that the description records which of them were typed.
    lines = [
        "    synthtwin has twenty-three words of its own that it",
        "    already reads as 'no value' -- an empty cell, NA, n/a, none,",
        "    null, the spreadsheet error cells like #N/A, and a few more,",
        "    with three numbers and two dates often used as stand-ins.",
        "    They are listed in synthtwin's description contract, and",
        "    the description records which of them you named.",
    ]
    if named:
        lines += [
            (
                f"    {named} of the values you named "
                + ("is" if named == 1 else "are")
                + " one of those, and the"
            ),
            "    description says which. It has to: without that, a check",
            "    of your own table against its own description would read",
            "    those cells the wrong way and report failures that are",
            "    not real. No other word you typed is in the settings, and",
            "    no count, column or row goes with the ones that are.",
        ]
    else:
        lines += [
            "    You named none of them, so the settings record nothing",
            "    there.",
        ]
    return lines + [""]


def _lowered_floor_lines(floor: int) -> list[str]:
    """Said only where this profile was made under a lowered floor.

    SINCE PLAN P4-D426 NO PERSON REACHES IT. The owner answered on
    2026-10-23 that the floor of 11 is a minimum: `--smallest-group`
    under 11 is refused, writing nothing, and `generate` and `validate`
    refuse a description recorded under 11. Such a description is made
    now only through `cli.main`'s internal keyword
    `internal_smallest_group`, for
    the suite and the measurement drivers, and this text is kept byte
    for byte for them.

    THIS PAGE IS ONE OF THE FOUR THAT MUST SAY IT (owner ruling
    2026-08-14, plan amendment A-P3-11). The owner ruled that
    `--smallest-group` below the default is let through end to end, and
    ruled with it that every artifact made from such a description
    carries the fact on its own face -- because a person is handed one
    of these files, not the set, and the JSON's `small_cell_floor` is a
    number in a document a non-programmer does not open. So this page
    says it, the generation report says it and the quality report says
    it, each without reference to the others.

    IT IS CONDITIONAL, and that is the opposite of the rule the honest
    limits are written under. A limit true of every run is printed on
    every run so that nobody comes to expect its absence. This is not a
    limit of synthtwin; it is a fact about THIS description that is
    false of an ordinary one, and printing it on every run -- "your
    floor was not lowered" -- is how a reader is trained to skip
    the paragraph that matters.

    Guarantees:

    - Inputs: the floor this description was made with.
    - Determinism: a fixed function of that number.
    - Errors raised: none.
    - Boundary: no value of the table reaches it.
    """
    if floor >= contract.SMALL_GROUP_NOTICE_LINE:
        return []
    usual = contract.SMALL_GROUP_NOTICE_LINE
    # THE DEFAULT IS NAMED AS THE DEFAULT (plan P4-D316), for the reason
    # `rendering._lowered_floor_lines` gives.
    default = contract.DEFAULT_SMALL_CELL_FLOOR
    lines = [
        (
            "  THIS PROFILE NAMES GROUPS AS SMALL AS "
            f"{floor} ROW(S)."
        ),
        "",
        f"  By default a profile leaves out a value unless {default} rows",
        "  share it, counting it into a total that names none of them.",
        f"  This profile was made with a smallest group of {floor}: it names",
        f"  values that as few as {floor} row(s) share, and says how many",
        "  rows that is.",
        "",
    ]
    # "a group of 1 is 1 people" is not English, so at a floor of one the
    # sentence is the one that is true there rather than the general one
    # with a bad number in it.
    if floor < 2:
        lines += [
            "  A named group can be a single row. If one row of your table",
            "  is one person, this profile says out loud that exactly one",
            "  person -- on their own -- has that value.",
            "",
        ]
    else:
        lines += [
            (
                "  If one row of your table is one person, a group of "
                f"{floor} is"
            ),
            f"  {floor} people.",
            "",
        ]
    return lines + [
        "  What that can mean for a person. Somebody who already knows",
        "  one true thing about someone in your table -- that they are in",
        "  it at all -- can find the small group that person must be in",
        "  and read off everything else this profile says about that",
        f"  group. That is what the usual {usual} prevents and what this",
        "  profile does not.",
        "",
        "  It does not stop with this file. The twin is built to hold",
        "  these counts exactly, and the questions file, the twin's",
        "  report and the quality report quote them back, so all six",
        "  files of a full run carry them.",
        "",
    ]


def _all_labels_held_back(column: dict[str, object]) -> bool:
    """Whether a twin of this label column would invent its every cell.

    Two shapes reach it. The floor held every one of this column's
    levels back; or the floor held back every spelling of the levels it
    did publish, which needs no suppressed level at all. In both the
    generator writes neutral stand-ins for every present cell, so plan
    amendment A-P4-2 calls such a column fully invented however its role
    publishes. Since plan P4-D275 the producer writes only the first:
    every spelling below the floor is counted into the level's
    commonest, so `variants_withheld` is empty on every level it
    publishes. The second is still read here because the contract still
    accepts it (invariant W5) and the twin's page reads it too.

    THIS ARITHMETIC IS WRITTEN TWICE, HERE AND IN `rendering`, and the
    duplication is deliberate rather than tidy: this side reads the
    document the producer is about to write, that side reads the typed
    profile a loader handed back, and neither representation is
    available where the other is. `test_p4d2_loud_decline` holds the
    two to the same answer on one table, so a change to one that is not
    a change to the other turns the suite red.
    """
    present = _count_of(column["n_present"])
    if not present:
        return False
    invented = _count_of(column["suppressed_rows"])
    for entry in _list_of(column["levels"]):
        level = _map_of(entry)
        withheld = _map_of(level["variants_withheld"])
        for key in sorted(withheld):
            rows = _count_of(withheld[key])
            # The keys are row counts written as text, zero-padded so
            # they sort as text; `int` reads one because this side of
            # the format has no loader to ask.
            invented = invented + int(key) * rows
    return invented >= present


def _disclosure_lines(document: dict[str, object]) -> list[str]:
    """What of the real table this profile carries, and what it does not."""
    with_labels: list[str] = []
    without_values: list[str] = []
    with_ranges: list[str] = []
    with_shared_text: list[str] = []
    all_invented: list[str] = []
    for entry in _list_of(document["columns"]):
        column = _map_of(entry)
        # A block the patient layer empties publishes nothing to disclose
        # (lane GRa, plan P4-D449), and none of its role's keys.
        if _emptied_by_the_patient_layer(column):
            continue
        name = _text_of(column["name"])
        role = _text_of(column["role"])
        if role in _ROLES_WITH_LABELS and _list_of(column["levels"]):
            with_labels += [name]
        if role in _ROLES_WITHOUT_VALUES:
            without_values += [name]
            all_invented += [name]
        if role in _ROLES_WITH_RANGES:
            with_ranges += [name]
        # A COMPOUND COLUMN IS IN BOTH LISTS, because it publishes
        # both: a range over its numbers and levels over its words
        # (residual R-P4-13, landing L8). Its facts sit one step deeper
        # than every other role's -- inside `numbers` and `labels` --
        # so they are read from there, and a page that walked only the
        # column would have said NOTHING about such a column at all.
        # It said exactly that until this branch: "No column has labels
        # visible in the profile", on a table holding one.
        if role in _ROLES_WITH_BOTH:
            with_ranges += [name]
            half = _map_of(column["labels"])
            if _list_of(half["levels"]):
                with_labels += [name]
        # THE ONE SPELLING A RANGES ROLE PUBLISHES. An affixed column
        # names the piece of text its cells share -- `mg`, `$`, `%` --
        # where enough rows wrote it, and that is text of the table
        # however short it is. It has its own sentence because it is
        # not a label and not a range, and a person deciding what may
        # leave their machine is owed it in the place they read about
        # everything else (plan P4-D4.1).
        if role == taxonomy.ROLE_AFFIXED:
            with_shared_text += [name]
        # A LABEL COLUMN CAN BE FULLY INVENTED WITHOUT PUBLISHING
        # NOTHING (plan amendment A-P4-2, review item P4-C2-F1). It
        # keeps its place in the disclosure lists above -- a published
        # folded label IS something of the table's, and moving it out
        # of them would misstate what this profile carries -- but the
        # forward sentence below is about what a TWIN of it would hold,
        # which is a different question with a different answer.
        if role in _ROLES_WITH_LABELS and _all_labels_held_back(column):
            all_invented += [name]
    floor = _count_of(_map_of(document["settings"])["small_cell_floor"])
    lines = [
        "WHAT THIS PROFILE CARRIES FROM YOUR TABLE",
        "",
        "  The profile was computed from your real data, so your",
        "  institution's rules for real-derived material apply to it.",
        "  It contains no rows of your table, but it is not anonymous",
        "  either. Here is exactly what is in it.",
        "",
        # THE HANDLING RULE COVERS FIVE FILES, NOT ONE (plan P2-D11,
        # widened by P3-D3 and again by amendment A-P3-8). Saying it of
        # the profile alone reads as permission for the others, and it
        # is not: the twin reproduces published counts exactly, the
        # report quotes published facts back, the quality report states
        # measurements taken from the file it checked, and THIS FILE --
        # the one being read right now -- repeats the published labels
        # in words. The person deciding what may leave their machine has
        # to be told about all six in the one place they are reading
        # about it, and the file they are holding is one of the six.
        "  The same is true of the other five files a full run makes,",
        "  this page among them: it repeats in words what the profile",
        "  carries, the real labels listed below included.",
        "  The profile, the plain-language summary beside it, the",
        "  questions file, the twin, the twin's report and the quality",
        "  report all carry facts computed from your real data, so",
        "  those rules apply to all six of them, not to the profile",
        "  alone.",
        "",
    ]
    lines = lines + _lowered_floor_lines(floor)
    if with_labels:
        # THE SPELLINGS ARE PART OF THIS CLAIM, and saying only "labels"
        # would now be a promise the profile no longer keeps. A label is
        # published in one settled form -- trimmed, upper and lower case
        # folded together -- and beside it the profile records each
        # exact spelling the file used for that label, held to the same
        # floor (owner decisions 9 and 11). A person deciding whether
        # the profile may leave their machine has to read that here, not
        # discover it in the file.
        #
        # AND THE NUMBER BESIDE A SPELLING IS NOT A COUNT OF THAT
        # SPELLING (review of 2026-09-23, finding 8). Ruling 6 of
        # 2026-09-17 counts a spelling below the floor into the label's
        # COMMONEST spelling rather than holding it back, so the count
        # printed beside a named spelling covers every row whose own
        # spelling settled to it. Measured: four labels each written
        # nine times lower case, eight upper and eight with a leading
        # space publish one spelling counted 25 while no spelling the
        # file wrote reaches eleven. The old wording -- "only where 11
        # rows or more wrote it that way" -- said the opposite of what
        # the number means.
        lines += [
            "  Real labels you will see in the profile, with how often each",
            f"  appears (only labels shared by at least {floor} rows). Beside",
            "  each label, the spellings your file uses for it -- capitals",
            "  and spacing included -- with how many rows are counted into",
            f"  each. A spelling fewer than {floor} rows wrote is not named",
            "  on its own: its rows are counted into the commonest spelling",
            "  of the same label, so a number here can cover rows that",
            "  wrote the label another way:",
            f"    {_listed(with_labels)}",
            "",
        ]
    else:
        lines += [
            "  No column has labels visible in the profile.",
            "",
        ]
    if with_ranges:
        # NEITHER END IS ANNOUNCED ANY MORE (stage 3; review of
        # 2026-09-23, finding 7). This heading read "Real smallest and
        # largest values, and the points in between" on a page whose own
        # column blocks say the smallest and largest values are not
        # published. Measured on 100 readings 0.125 to 99.125: the
        # description publishes p25, p50 and p75 and withholds `min`,
        # `max` and six of the nine interior rungs, so the ladder put no
        # end and no outer rung into the file at all.
        lines += [
            "  Real values from inside each column's range, and the shape",
            "  of its two ends. An end is published as itself only where",
            f"  at least {floor} rows share it; otherwise what stands there",
            "  is a boundary, how many rows lie beyond it and, where its",
            "  tail rule lets it, how far beyond they lie. Where a bounded",
            "  scale's tail holds few shared values, the description names",
            "  which values those are:",
            f"    {_listed(with_ranges)}",
            "",
        ]
    if with_shared_text:
        lines += [
            "  A piece of text your cells share -- the unit or the sign",
            "  written around each number, like mg or $ -- named exactly",
            f"  as your file writes it, and only where at least {floor} rows",
            "  wrote it that way:",
            f"    {_listed(with_shared_text)}",
            "",
        ]
    if without_values:
        # The claim is exact, and it is worth saying why it is worded
        # this way. These columns still carry counts -- how many values
        # there are, how long they are, how many of them are all digits
        # -- and they carry what synthtwin decided about a number that
        # can mean "no value": how many rows it accounted for and which
        # way the decision went, with the number itself replaced by
        # `(withheld)`. The earlier wording said "only how many there
        # are and how long they are" while one of those decisions
        # carried the number's spelling out of a column whose whole
        # purpose was to keep its values in (review item P1-R7-F2). The
        # spelling is gone now; so is the wording that did not cover
        # the rest.
        #
        # EVERY column in this list carries one count more since profile
        # version 4: how many different values cover one row, two rows,
        # and so on. A column declared with --identifier has carried it
        # since review item P1-R8-F4; free text and columns of numbers
        # this format cannot hold carry it now too (plan P2-D4), because
        # they publish no value either and their shape of repetition was
        # otherwise unrecorded. It is a count of rows and a count of
        # values, so "only counts" below still covers it, and the
        # column's own block above says it in words for the person who
        # wants to know what shape of repetition was recorded.
        lines += [
            "  No value at all -- only counts, lengths, the SHAPE its values",
            "  were written in where enough shared one, and what synthtwin",
            "  decided about the column:",
            f"    {_listed(without_values)}",
            "",
        ]
    # WHAT THIS MEANS FOR THE TWIN, said where a person meets the
    # withholding rather than only in the twin's own report (plan P4-D2
    # item 4). It is true of the generator this version ships: a column
    # this description carries no writable value of gives the generator
    # nothing but counts and shapes, so every present cell of that
    # column's twin is synthtwin's own. The list is NOT the one above:
    # a label column whose every level or every spelling the floor held
    # back is fully invented too, and saying so only for the three
    # publishing-nothing roles left the person unwarned about it
    # (amendment A-P4-2, review item P4-C2-F1).
    if all_invented:
        # THE REASON HAS TO BE TRUE OF BOTH ROUTES INTO THIS LIST
        # (review item P4-C3-F1). "There is nothing of yours in this
        # description for it to write" is true of a column that
        # publishes no value at all -- and false of a label column
        # whose folded label IS published while every spelling of it
        # sits below the floor. Both end with a twin whose every cell
        # is invented, for two different reasons, so the sentence
        # names both rather than the first one twice.
        lines += [
            "  If you build a twin from this description, every value in",
            "  these columns will be one synthtwin made up. Either the",
            "  column publishes no value at all, or its spellings were",
            "  each worn by too few rows to publish, and either way the",
            "  twin has to invent what it writes --",
            f"    {_listed(all_invented)}",
            "  The twin's own report says so again, column by column.",
            "",
        ]
    lines = lines + _declaration_lines(document)
    notes = _list_of(document["publication_notes"])
    # A NOTE THAT NAMES NO COLUMN IS ABOUT THE WHOLE TABLE (plan
    # P4-D341), and it is said FIRST and under its own heading: a
    # sentence about the table's population read out of a list headed
    # "column by column" is a sentence a reader takes for a column's.
    about_table: "list[str]" = []
    about_columns: "list[dict[str, object]]" = []
    for entry in notes:
        note = _map_of(entry)
        if not _text_of(note["column"]):
            about_table += [_text_of(note["note"])]
            continue
        about_columns += [note]
    if about_table:
        lines += ["  About this table as a whole:"]
        for sentence in about_table:
            lines += [f"    {sentence}"]
        lines += [""]
    if about_columns:
        lines += ["  What was left out, column by column:"]
        for note in about_columns:
            lines += [
                f"    {_text_of(note['column'])}: {_text_of(note['note'])}"
            ]
        lines += [""]
    return lines


def _first_row_lines(document: dict[str, object]) -> "list[str]":
    """What the summary says about where the column names came from.

    Guarantees:

    - Inputs: a profile document as built by `profile.build_document`.
    - Determinism: the text depends only on the document.
    - Errors raised: none for a document this package built.
    - Boundary: says nothing when the reading was settled by evidence or
      by the person, and speaks only when the names were ASSUMED or when
      the first row could not be TOLD from a record (the owner's ruling
      of 2026-09-17, item 8; plan P4-D232). An assumption the reader is
      not told about is the defect this exists to prevent; saying it on
      every ordinary run instead would train people to skip it.
    """
    source = _map_of(document["source"])
    if "header_evidence" in source:
        spoken = _text_of(source["header_evidence"])
        if spoken == f"{taxonomy.note(taxonomy.HEADER_NAMES_NOT_TOLD)}":
            return _names_not_told_lines()
    if "header_by_convention" not in source:
        return []
    if not source["header_by_convention"]:
        return []
    return [
        "",
        "About the first row of your file:",
        "  synthtwin read the first row as the column names because that is",
        "  how a table is normally written, and nothing in your file said",
        "  otherwise. It did not confirm that those values are names.",
        "  If your file has no column names, then what synthtwin is calling",
        "  column names is really your first record -- it is described here",
        "  as names and it is NOT counted among the rows above.",
        "  Run the command again with --first-row data if that is the case,",
        "  and synthtwin will name the columns itself and keep every record.",
        "  AND WHAT THAT ROW HOLDS IS PUBLISHED AS WRITTEN. Column names",
        "  are schema: they stand in the description as they are spelt and",
        "  are written into the twin's own header line. So a title line",
        "  above your table -- one holding your delimiter, which is what",
        "  makes it read as a row of cells rather than as a line before",
        "  the table -- becomes your column names and its words are",
        "  carried, where a line synthtwin reads as standing BEFORE the",
        "  table has no word of it published at any smallest group.",
    ]


def _names_not_told_lines() -> "list[str]":
    """What the summary says where the first row could not be told apart.

    The owner's ruling of 2026-09-17, item 8 (plan P4-D232). The names
    in this description are synthtwin's own, every row of the file is
    described including the first, and no text of that first row is
    published anywhere -- which is the whole reason the reading was
    taken. A person who knows the row holds their column names says so
    with `--first-row names`, and is told here what taking that reading
    would publish, because it publishes that row's words.

    Guarantees: a fixed list of sentences; no argument, no value of any
    table, and no I/O of any kind.
    """
    return [
        "",
        "About the first row of your file:",
        "  synthtwin could not tell the first row apart from a record of",
        "  your table, so it named the columns itself -- column_1,",
        "  column_2, and so on -- and kept every row of the file, that",
        "  first row included. No text of it appears in this description,",
        "  in the twin, or in any report.",
        "  The questions file beside this one asks which reading is right.",
        "  If that row really holds your column names, run the command",
        "  again with --first-row names: the columns are then named as",
        "  that row names them, which publishes its words here, in the",
        "  twin's own header line and in the quality report, and the",
        "  table is described without that row.",
    ]


def _preamble_lines(document: dict[str, object]) -> "list[str]":
    """What the summary says about lines before the names published as written.

    A line before the column names is free text that may name anybody,
    and the description publishes NO text of it at any smallest group
    (contract FD11, plan P4-D80). What is said here is that the lines
    are there, how many held text, and that the twin carries a neutral
    line of the same shape in each one's place -- because a person
    whose title line does not appear in their twin is owed the reason.
    Nothing is said where no line held text.
    """
    source = _map_of(document["source"])
    if "dialect" not in source:
        return []
    form = _map_of(source["dialect"])
    held = 0
    for run in _list_of(form["preamble"]):
        entry = _map_of(run)
        if _text_of(entry["kind"]) != dialect.PREAMBLE_BLANK:
            counted = entry["lines"]
            held = held + (counted if isinstance(counted, int) else 0)
    if not held:
        return []
    return [
        "",
        "About the lines before your column names:",
        f"  {held} line(s) of text stand before the column names in your",
        "  file. Such a line can name somebody, so NONE of its text is in",
        "  the description, at any smallest group: what is recorded is how",
        "  many lines there are and their shape -- blank, or the mark a",
        "  comment began with. Your twin carries a neutral line of the same",
        "  shape in each one's place, so code that skips these lines skips",
        "  as many in the twin as in your table.",
    ]


def _workbook_lines(document: dict[str, object]) -> "list[str]":
    """What the summary says about the spreadsheet the table came from.

    THREE THINGS A PERSON WAS NEVER TOLD (repair of landing 2b.10). The
    command's own help promised synthtwin "says on screen which one it
    chose"; the contract said "the person is told on their own screen
    which sheet was read"; the plan carried a paragraph headed "what the
    twin withholds, and why the report names each". None of the three
    was true: a workbook was described with no word anywhere about which
    sheet was read, that a sheet's name had been withheld, or that a
    macro project had been found and not copied. The only trace of the
    macro was a machine-readable line in a quality report.

    Nothing here prints a name the description does not already
    publish, so this page carries no word of the file that the
    description itself withholds.
    """
    source = _map_of(document["source"])
    if "workbook" not in source:
        return []
    block = source["workbook"]
    if not isinstance(block, dict):
        return []
    form = _map_of(block)
    position = _count_of(form["sheet_position"])
    count = _count_of(form["sheet_count"])
    names = _list_of(form["sheet_names"])
    named = ""
    if 1 <= position <= len(names):
        found = names[position - 1]
        if isinstance(found, str):
            named = found
    withheld = 0
    for entry in names:
        if not isinstance(entry, str):
            withheld = withheld + 1
    lines = ["", "About the sheet your table was read from:"]
    if named:
        lines += [
            f"  Your table was read from sheet {position} of {count}, the one",
            f"  named {named}. Another sheet is read with --sheet and its name.",
        ]
    else:
        lines += [
            f"  Your table was read from sheet {position} of {count}. Its name is",
            "  not written here or in the description, because a sheet's name",
            "  can be somebody's name. Another sheet is read with --sheet.",
        ]
    if withheld:
        lines += [
            f"  {withheld} sheet name(s) of this workbook are withheld for that",
            "  reason. The twin writes those sheets under a neutral name, so",
            "  code that names one of them by hand will not find it.",
        ]
    holding = 0
    for entry in _list_of(form["sheet_extents"]):
        if not isinstance(entry, dict):
            continue
        rows = entry["rows"] if "rows" in entry else 0
        if isinstance(rows, int) and not isinstance(rows, bool) and rows > 0:
            holding = holding + 1
    if holding:
        lines += [
            f"  {holding} other sheet(s) of this workbook hold cells. The twin",
            "  carries a sheet of the same shape there, with one word of",
            "  synthtwin's own in every cell, so a reader meets the same",
            "  workbook and nothing you wrote on those sheets is copied.",
        ]
    if form["macro_project"]:
        lines += [
            "  This workbook carries a macro project. synthtwin does not read",
            "  it, does not describe it, and never copies it into the twin.",
        ]
    return lines


def render(document: dict[str, object], encoding_note: str) -> str:
    """The whole summary, as the text printed and written to disk.

    Guarantees:

    - Inputs: a profile document as built by `profile.build_document`,
      and one sentence describing how the file was read.
    - Determinism: the text depends only on the document and that
      sentence; every list it prints is in the document's own order or
      sorted, and nothing consults a clock or the environment.
    - Errors raised: none for a document this package built.
    - Boundary: no file is opened, and nothing appears here that is not
      already in the document -- which is what keeps the words and the
      machine-readable record from ever disagreeing.
    """
    n_rows = _count_of(document["n_rows"])
    n_columns = _count_of(document["n_columns"])
    lines = [
        _RULE,
        "synthtwin: what your table looks like",
        _RULE,
        "",
        f"Your table has {n_rows} rows and {n_columns} columns.",
        encoding_note,
        "",
    ]
    # When the column names were assumed rather than shown, the person
    # reading this must be told before they read anything below it: if
    # the assumption is wrong, the first row of their table is being
    # described as column names and is missing from every count on this
    # page. It goes here, near the top, and not in the disclosure block
    # at the end, because it changes what every later line means.
    lines = lines + _first_row_lines(document)
    lines = lines + _workbook_lines(document)
    lines = lines + _preamble_lines(document)
    lines += [
        "",
        "This is a description of your table, not a copy of it. Next,",
        "'synthtwin generate' uses this description to build a synthetic",
        "twin: a table with the same columns, the same number of rows, and",
        "each column holding the kinds of values and the counts recorded",
        "below, every cell of it worked out from this description, the",
        "inside record written beside it on this computer (the screen",
        "names it where one is written), and a seed.",
        "Your table is not opened again, and the generator samples or",
        "copies no row of it. Numbers computed on a twin are not research",
        "results -- develop your analysis on the twin, then run the",
        "finished analysis on your real table.",
        "",
        "After that, 'synthtwin validate' measures the twin against this",
        "description and writes the quality report: which of the",
        "obligations recorded below the file meets, which it misses, and",
        "which nothing written in a CSV can evidence either way. Each",
        "command prints the next one for you when it finishes, so you",
        "never have to work out a command line from this page.",
        "",
        # WHAT THE TWIN CARRIES BETWEEN COLUMNS (plan P2-D11, residual
        # R-P2-3; restated by lane DOCS once the inside record shipped).
        # This page is where a person first meets the idea of a twin of
        # their table, and every column below is described on its own --
        # so the page says where what holds BETWEEN their columns comes
        # from, how far it goes, and what a twin without it carries.
        "What the twin carries between columns. Every column below is",
        "described on its own, and between columns this description",
        "publishes only tables of counts over bands of two or more",
        "columns, under the same floor as everything else here. The",
        "relations between columns are in the inside record: a model of",
        "your table fitted on its rows and holding none of them, which",
        "'synthtwin profile' writes in a private folder on this computer",
        "and never prints. A twin drawn from it keeps how a number or a",
        "label depends on the columns before it, which cells are empty",
        "together and, where a column names the person, each person's",
        "rows in order with their dates as one timeline; a date it draws",
        "keeps the real month, weekday and time of day, with the day of",
        "the month made up. The relations are approximate, and the twin",
        "can show one your table does not have: check on your table any",
        "effect the twin shows. A twin built from the description alone,",
        "where no inside record stands beside it, carries nothing between",
        "columns but those tables of counts.",
        "",
        # THE QUALIFIED CLAIM, IN THE PLACE A PERSON ACTUALLY READS IT
        # (plan P2-D11). "Built from the description" is a statement
        # about where the twin's values come from. It is not a promise
        # that no twin row can equal a real one, and this summary made
        # exactly that promise until Phase 2, in a flat clause asserting
        # the twin holds none of the reader's rows, which was false.
        # Meeting published counts exactly can force the match, and the
        # eleven-row case is the shortest true example rather than a
        # corner nobody meets: it is what every small single-label
        # column does.
        "One thing that sentence does NOT say. Because the twin has to",
        "match the counts in this description exactly, the arithmetic can",
        "force a twin row to match a real one. If your table had 100 rows",
        "and one column, and all 100 rows shared one label, this",
        "description publishes that label with the count 100 -- so the",
        "twin has to write it in all 100 of its rows, and each of those",
        "rows is the row you have. Nothing was copied; there was no other",
        "answer. 100 rows is the shortest true example: synthtwin",
        "describes no table under 20,000 rows, and the same arithmetic",
        "holds there for any column its published facts pin completely.",
        "synthtwin offers no formal privacy guarantee.",
        "",
        _RULE,
        "COLUMNS, ONE BY ONE",
        _RULE,
        "",
    ]
    floor = _count_of(_map_of(document["settings"])["small_cell_floor"])
    once_a_patient = _published_once_a_patient(document)
    for entry in _list_of(document["columns"]):
        if _emptied_by_the_patient_layer(_map_of(entry)):
            lines = lines + _emptied_lines(_map_of(entry)) + [""]
            continue
        lines = lines + _column_lines(_map_of(entry), floor, _map_of(entry)["name"] in once_a_patient) + [""]
    lines = lines + [_RULE] + _disclosure_lines(document)
    # The lines are joined by hand: the offline policy accepts a text
    # method only with arguments it has resolved, and a list built at
    # run time is not one (plan D6.2).
    text = ""
    for line in lines:
        text = text + line + "\n"
    return text
