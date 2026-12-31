"""THE KEYED ZONE OF THE INSIDE RECORD: a long table whose rows are typed by a key, as a model kept on the protected computer (lane IN-4, plan P4-D499).

WHAT IT IS. A long table -- bedside charting, laboratory results,
medication orders, a question-and-answer export -- writes one measurement
a row, and a KEY column (an item, a test, a drug) says what the row's
value means: its scale, its unit, its words, the range printed beside it.
The strict description published such a value column key block by key
block, rounded, floored and held where a block looked like ages or record
numbers, and the twin wrote each row's value apart from its patient, its
time and the other cells of its row. The inside record stays on the
computer the real table is on (`inside`, plan P4-D495), so this zone
carries the table's keyed structure as a MODEL, not its rows:

* `key`: the column that types the others (a label of `KEY_LEVELS_LEAST`
  to `KEY_LEVELS_MOST` levels moving within a person, the one that fixes
  or types the most other columns of the row; the first in the table's
  order on a tie);
* `copies`: the rules between two columns of a row that need no key: a
  column equal to another wherever that one is a number, and one fixed
  spelling elsewhere (a numeric copy of a text result and its sentinel);
* for each key level (`levels`, at most `MODELLED_LEVELS_MOST` of them,
  the commonest), THE RULES INSIDE A ROW: the joint table of the row's
  label cells at that level (a unit, a device flag, a printed range: so
  each follows the key, and each other), EVERY SET THAT FEWER THAN ELEVEN
  PEOPLE HOLD TAKEN APART but for the largest part of it that so many hold
  together (`_taken_apart`, plan P4-D783: such a set was a real patient's
  row, and its cells came back together in the twin); every number
  column's MARGINAL
  at that level and, where a label sets the number's scale (a unit whose
  groups stand apart), in each of that label's groups: a value table of
  its written spellings, or a quantile function of `GRID` points with its
  written decimals, its censoring atoms (`<x`, `>x`) and its words as
  states; a pair of numbers written `a/b` as two marginals and the
  correlation of their normal scores; a flag that is a function of
  intervals of a number (a value outside its printed range) as its cut
  points; and THE LEVEL'S TRAJECTORY on the normal scores of its numbers:
  a trend over each person's own time, a person's share of the variance,
  and the lag-one correlation of a person's successive readings
  (moments, unbalanced and corrected for the lag, read on at most
  `FIT_ROWS` rows of whole persons).

A level's number is tied to its person beyond its own level (lane FIXE1):
to the person's FACTS, the columns one value a person (`facts`, `FACTS`);
to the person's levels of the commonest other levels' numbers, drawn
together at their correlations (`shared`), the start of the person's
series as well as its level (`start`, `STARTS`); to the person's EVENTS on the
table's own time axis, a step at each (`events`, `EVENTS`). Where no date
column anchors the axis, the table's own time column does (`AXIS_NUMBER`,
`TIME_COLUMN`), and a level written once a person is dealt so (`ONCE`).

A value column published key by key under ANOTHER column naming exactly the
key's levels -- the concept number beside the code that names the same test
-- is scoped too and moved with that column (`aliases`, lane VALUES).

A key block the description holds as identifiers (an answered or an open
question offering `identifier`) is NEVER modelled, whatever its values
repeat across persons (lane IN-4b, batch 4x's outside review, item 1: a
name repeats across the persons a clinician sees): that column's cells at
that level stay the description's twin's made-up ones, while the level's
other columns are modelled. So is a key block the description holds by a
privacy mark of its own (a year cut, an age's words, a withheld count:
batch 4y's fix round), a column whose cells at a level read as dates, and
a column of more than `LABELS_MOST` spellings at a level. A column the
description publishes key by key (`by_key`) is named in `scoped`. A level
or a column the description top-codes at 90 (an age, Safe Harbor) is
written so here too, a copy's own levels among them; a copy any of whose
own key blocks the description holds is not written. The zone's size
follows columns, levels, grids and the different spellings of a level (at
most `TUPLES_MOST` sets of them a joint table, or, once the sets of few
people are taken apart, a few thousand a column: `BLOCKS_LEAST`; past
them each column alone, but for a code and its own name: `TOGETHER`;
`LABELS_MOST` a column), never rows; how many rows of a level hold a
spelling is counted even where one alone does.

HOW THE TWIN READS IT (lane IN-4b), in two steps of
`generation.generate_inside` (the dates zone, lane IN-5, writes the dates
between them). The zone writes no person and no spelling of its own: the
persons are the description's twin's, never re-cut (item 5), and every
column it deals holds that twin's own cells -- a `scoped` column on each
key level's rows, any other over the rows of the keys it types -- the
zone deciding only which row holds which cell, as the relations zone
does (lane IN-2b). (1) `persons_and_labels`: a `scoped` column moved with
its key where the relations zone moved the key, and each row's label
cells dealt toward its key level's joint table; (2) `numbers_and_rules`,
on the time axis the dates zone wrote: each level's numbers dealt in the
order of a latent score that carries the trend, the person's level and
the lag (a number the deal leaves on the scale of another label's group
written at its row's place on its own scale, in the cell's own written
form, never past a top code: item 2), every flag dealt toward its
intervals, each later clock moved to its level's gap after the anchor
keeping the dates zone's presence, form and month on every row (item 6),
and each copy written by its rule where no level of its source is held.
Every random quantity comes from SplitMix64 words seeded by the twin's
seed; the arithmetic is binary64 `+ - * /` and `sqrt` in the order
written, with the shared module's logarithm and normal quantile, so a
twin is the same on every machine.

NOTHING HERE PRINTS A VALUE. The producer returns the zone, the
generator returns cells; neither writes a line.
"""

import dataclasses
import math
import typing

from synthtwin import chain_walk, inside_dates, inside_trajectories, parsing

ZONE = "keyed"
# Version 2 (lane IN-4b): no census of persons, `scoped` columns, a level's held columns, gaps without a presence
# rule, a copy's top code. Version 3 (batch 4y's fix round): a level's blocks held by a privacy mark of their own,
# and a copy's own holds key by key (its levels top-coded at 90, a copy any of whose blocks is held left unwritten);
# a zone of version 2 lacks them, so it is refused as every zone of another version is, and the twin keeps the
# description's keyed values.
ZONE_VERSION = 3
KEY_LEVELS_LEAST = 3
KEY_LEVELS_MOST = 1000
MODELLED_LEVELS_MOST = 300
KEY_SAMPLE = 20000
# The written cells a key level holds before its reading counts toward the key typing a column (`key_of`).
TYPED_WRITTEN_LEAST = 20
FIXED_SHARE = 0.9
KEYED_SHARE = 0.5
MOVED_SHARE = 0.1
CONSTANT_SHARE = 0.95
NUMERIC_SHARE = 0.9
PAIR_SHARE = 0.95
LABELS_MOST = 200
TUPLES_MOST = 500
TABLE_MOST = 50
GRID = 1001
SCALE_LABELS_MOST = 10
SCALE_SHARE = 0.8
RULE_SHARE = 0.995
CUTS_MOST = 4
FIT_ROWS = 200000
FIT_ROWS_LEAST = 40
FIT_PERSONS_LEAST = 10
GATE_Z = 3.29
LAG_MOST = 0.95
LAG_LEAST = -0.5
TOP_CODE = 90
SECONDS_A_DAY = 86400.0
GAP_GRID = 201
# A gap grid's two ends set so each end cell keeps its real gaps' mean (`_gap_grid`, lane STATS-G).
GAP_ENDS_MEAN = True
GAP_MOVED = 0.1
GAP_LEAST = 20
AXIS_DAYS = "days"
AXIS_POSITION = "position"
# THE TABLE'S OWN TIME COLUMN AS THE AXIS (lane FIXE1, STATDIAG-1's class 1). A long table whose time is a number --
# minutes from the stay's start, seconds from the operation, an elapsed clock `47:30` -- and no date column read on
# nine rows in ten took its axis from each row's place among its person's rows: a test's course was a trend over the
# row's place, and the twin's tests followed the order of the rows, never the time column the twin writes beside them
# (the public laboratory table's creatinine course -0.035 a day real, 0.002 twin; a pressure's trend +0.059 an hour
# real, +0.002 twin). Where no date anchors it, the axis is now the first content column (the key aside) whose cells
# read as times (`time_value`) on `TIME_FILLED_SHARE` of the rows, by which the real rows of `TIME_SORTED_SHARE` of
# the persons of two timed rows or more stand in order and which moves within `TIME_MOVES_SHARE` of them: a table
# written person by person in the order of its own time column (`AXIS_NUMBER`, the column the zone's `anchor`). Each
# row's time is its value less its person's first, in the column's own unit; the trend, the lag and their fit read
# it, and the twin reads it off its own cells of that column, which the zone then never deals. With `TIME_COLUMN`
# off, the row's place, as before.
AXIS_NUMBER = "number"
TIME_COLUMN = True
TIME_FILLED_SHARE = 0.9
TIME_SORTED_SHARE = 0.95
TIME_MOVES_SHARE = 0.5
KEPT_IDENTIFIER = "possible record numbers"
KEPT_DATES = "dates"
KEPT_RARE = "past the levels modelled"
# A key block the description holds by a privacy mark of its own (a year cut, an age's words, a withheld count, a
# Safe Harbor top code other than an age's 90): never modelled, its rows keeping the description's twin's cells
# (batch 4y's fix round, Codex's review of the batch, item 3).
KEPT_PRIVACY = "held for privacy"
_SEP = "\x1f"
_ZONE_KEYS = ("anchor", "axis", "content", "copies", "gaps", "key", "levels", "person", "rows", "scoped", "version")


class KeyedError(ValueError):
    """The keyed zone cannot be read or applied (its record does not fit the twin it is asked to shape)."""


# -- cells ------------------------------------------------------------------------------------------------


def _text(cell: object) -> str:
    return cell if isinstance(cell, str) else ""


def _bare(cell: object) -> str:
    if not isinstance(cell, str):
        raise TypeError("synthtwin reads a table's cells as text only.")
    return cell.strip()


def _point_parts(body: object) -> "tuple[str, str, str]":
    """A number's written figures split at its point: before, the point, after."""
    if not isinstance(body, str):
        raise TypeError("synthtwin reads a table's cells as text only.")
    at = body.find(".")
    if at < 0:
        return body, "", ""
    return body[:at], ".", body[at + 1:]


def _slash_parts(text: object) -> "tuple[str, str, str]":
    if not isinstance(text, str):
        raise TypeError("synthtwin reads a table's cells as text only.")
    at = text.find("/")
    if at < 0:
        return text, "", ""
    return text[:at], "/", text[at + 1:]


def _joined(parts: "list[str]") -> str:
    """The parts written one after another with `_SEP` between them."""
    out = ""
    for at in range(len(parts)):
        out += (_SEP if at else "") + parts[at]
    return out


def _digits(text: str) -> bool:
    if not text:
        return False
    for character in text:
        if character < "0" or character > "9":
            return False
    return True


def plain_number(cell: object) -> "float | None":
    """A cell written as a plain decimal number (a sign, figures, a point; no exponent, no affix), else None."""
    text = _bare(cell)
    if not text:
        return None
    body = text[1:] if text[0] in "+-" else text
    if not body:
        return None
    whole, point, fraction = _point_parts(body)
    if point and not whole and not fraction:
        return None
    if whole and not _digits(whole):
        return None
    if fraction and not _digits(fraction):
        return None
    if not whole and not fraction:
        return None
    return float(text)


def atom_of(cell: object) -> "tuple[str, float] | None":
    """A censoring atom: `<x` or `>x` (a space allowed after the sign) with x a plain number, as ('<' or '>', x)."""
    text = _bare(cell)
    if len(text) < 2 or text[0] not in "<>":
        return None
    value = plain_number(text[1:])
    return None if value is None else (text[0], value)


def pair_of(cell: object) -> "tuple[str, str] | None":
    """A pair of plain numbers written `a/b`, as its two written parts, else None."""
    first, slash, second = _slash_parts(_bare(cell))
    if not slash or plain_number(first) is None or plain_number(second) is None:
        return None
    return first, second


def decimals_of(text: object) -> int:
    _whole, point, fraction = _point_parts(text)
    return len(fraction) if point else 0


def _position(cell: object) -> "float | None":
    """A number cell's place on its column's line: a plain number at itself, `<x` just below x, `>x` just above."""
    value = plain_number(cell)
    if value is not None:
        return value
    atom = atom_of(cell)
    if atom is None:
        return None
    step = abs(atom[1]) * 1e-9 + 1e-12
    return atom[1] - step if atom[0] == "<" else atom[1] + step


def _log_size(value: float) -> float:
    return chain_walk.natural_log(1.0 + abs(value))


def fold(level: object) -> str:
    """A key level as the description's key blocks name it: trimmed and lower-cased."""
    if not isinstance(level, str):
        raise TypeError("synthtwin reads a key level as text only.")
    return level.strip().lower()


# -- small statistics -------------------------------------------------------------------------------------


def _counts(cells: "list[str]") -> "dict[str, int]":
    out: "dict[str, int]" = {}
    for cell in cells:
        out[cell] = (out[cell] if cell in out else 0) + 1
    return out


def _commonest(counts: "dict[str, int]") -> "tuple[str, int]":
    best, most = "", -1
    for cell in sorted(counts):
        if counts[cell] > most:
            best, most = cell, counts[cell]
    return best, most


def _between_share(groups: "dict[str, list[float]]") -> float:
    """The share of the variance of the values that lies between the groups (groups of fewer than 3 values set aside)."""
    values: "list[float]" = []
    for name in sorted(groups):
        if len(groups[name]) >= 3:
            values += groups[name]
    if len(values) < 6:
        return 0.0
    mean = math.fsum(values) / len(values)
    total = math.fsum([(value - mean) * (value - mean) for value in values])
    if total <= 0.0:
        return 0.0
    between = 0.0
    for name in sorted(groups):
        group = groups[name]
        if len(group) >= 3:
            middle = math.fsum(group) / len(group)
            between += len(group) * (middle - mean) * (middle - mean)
    return between / total


def _spread_rows(rows: int, most: int) -> "list[int]":
    if rows <= most:
        return list(range(rows))
    return [(k * rows) // most for k in range(most)]


def _largest_remainders(weights: "list[int]", total: int) -> "list[int]":
    """Whole counts summing to `total` in the proportions of `weights` (largest remainders, ties to the first)."""
    whole = sum(weights)
    if whole <= 0 or total <= 0:
        return [0 for _weight in weights]
    counts = [(weight * total) // whole for weight in weights]
    left = total - sum(counts)
    order = [at for _rest, at in sorted((-((weights[at] * total) % whole), at) for at in range(len(weights)))]
    for place in range(left):
        counts[order[place % len(order)]] += 1
    return counts


def _shuffled(items: "list[typing.Any]", state: "list[int]") -> "list[typing.Any]":
    out = [item for item in items]
    for at in range(len(out) - 1, 0, -1):
        other = inside_trajectories.next_word(state) % (at + 1)
        out[at], out[other] = out[other], out[at]
    return out


# -- the producer -----------------------------------------------------------------------------------------


def _persons(cells: "list[str]") -> "tuple[list[int], int]":
    """Each row's person number (-1 for an empty cell and a word for no number, `parsing.is_missing_text`) and the number of persons."""
    seen: "dict[str, int]" = {}
    out: "list[int]" = []
    for cell in cells:
        text = _bare(cell)
        if not text or (text not in seen and parsing.is_missing_text(text)):
            out += [-1]
            continue
        if text not in seen:
            seen[text] = len(seen)
        out += [seen[text]]
    return out, len(seen)


def _repeats(cells: "list[str]") -> bool:
    """Whether a person's column could hold several rows of one person: some person number written twice."""
    seen: "dict[str, int]" = {}
    for cell in cells:
        text = _bare(cell)
        if text in seen:
            return True
        if not parsing.is_missing_text(text):
            seen[text] = 1
    return False


def _numeric_share(cells: "list[str]") -> float:
    present = 0
    numeric = 0
    for cell in cells:
        if not _bare(cell):
            continue
        present += 1
        if _position(cell) is not None:
            numeric += 1
    return numeric / present if present else 0.0


def _varies_within(keys: "list[str]", owners: "list[int]") -> bool:
    first: "dict[int, str]" = {}
    several: "dict[int, int]" = {}
    moved: "dict[int, int]" = {}
    for row in range(len(keys)):
        owner = owners[row]
        if owner < 0:
            continue
        if owner not in first:
            first[owner] = keys[row]
            continue
        several[owner] = 1
        if keys[row] != first[owner]:
            moved[owner] = 1
    return bool(several) and len(moved) >= 0.5 * len(several)


def _leading(cell: object) -> "float | None":
    """A cell's number: a plain number, a censoring atom's, or the number before a space and a word (`650 mg`)."""
    if not isinstance(cell, str):
        raise TypeError("synthtwin reads a table's cells as text only.")
    place = _position(cell)
    if place is not None:
        return place
    at = cell.strip().find(" ")
    return plain_number(cell.strip()[:at]) if at > 0 else None


def _by_level(key_cells: "list[str]", cells: "list[str]") -> "dict[str, list[str]]":
    by: "dict[str, list[str]]" = {}
    for row in range(len(cells)):
        level = key_cells[row]
        if level not in by:
            by[level] = []
        by[level] += [cells[row]]
    return by


def _typed_by(key_cells: "list[str]", cells: "list[str]", written_least: int = 0) -> bool:
    """Whether a key types a column's value: its reading (number or word) or its scale (the logarithm of its number) set by the key.

    A level is read only where it holds ``written_least`` written cells
    or more (nought: every level, as `_moved_by` reads it), and its share
    of numbers only where it holds 20 rows; `key_of` asks
    `TYPED_WRITTEN_LEAST` (lane W5-302), so a level whose cells are all or
    nearly all empty, which says nothing of how the column's values are
    written, never makes a key: neither by a share of nought among no
    written cell nor by the spread of three or four values between a few
    such levels.
    """
    by = _by_level(key_cells, cells)
    shares: "list[float]" = []
    groups: "dict[str, list[float]]" = {}
    numbered = 0
    present = 0
    for level in sorted(by):
        level_cells = by[level]
        values: "list[float]" = []
        written = 0
        for cell in level_cells:
            if _bare(cell):
                written += 1
            value = _leading(cell)
            if value is not None:
                values += [_log_size(value)]
        if written < written_least:
            continue
        if len(level_cells) >= 20:
            shares += [_numeric_share(level_cells)]
        present += written
        numbered += len(values)
        groups[level] = values
    if shares and max(shares) >= NUMERIC_SHARE and min(shares) <= 1.0 - NUMERIC_SHARE:
        return True
    return present > 0 and numbered >= 0.5 * present and _between_share(groups) >= KEYED_SHARE


@dataclasses.dataclass(frozen=True)
class _Read:
    """A column's cells as `_typed_by` reads them, each read once: written, numeric where written, the logarithm of its number."""

    written: "list[bool]"
    numeric: "list[bool]"
    sized: "list[float | None]"


def _read(cells: "list[str]") -> _Read:
    written: "list[bool]" = []
    numeric: "list[bool]" = []
    sized: "list[float | None]" = []
    for cell in cells:
        bare = _bare(cell)
        written += [bool(bare)]
        numeric += [bool(bare) and _position(cell) is not None]
        value = _leading(cell)
        sized += [_log_size(value) if value is not None else None]
    return _Read(written, numeric, sized)


def _places_by_level(key_cells: "list[str]") -> "list[tuple[str, list[int]]]":
    """Each level of a key with its rows in order, the levels sorted (as `_typed_by` walks them)."""
    by: "dict[str, list[int]]" = {}
    for row in range(len(key_cells)):
        level = key_cells[row]
        if level not in by:
            by[level] = []
        by[level] += [row]
    return [(level, by[level]) for level in sorted(by)]


def _typing_share(places: "list[tuple[str, list[int]]]", read: _Read, written_least: int = 0) -> float:
    """How far a key's levels type a column: 1 where they set its reading (a number for some levels, words for others),
    else the share of its spread they hold where at least half of its written cells are numbers, else 0. A fixed
    function of its arguments; raises nothing."""
    shares: "list[float]" = []
    groups: "dict[str, list[float]]" = {}
    numbered = 0
    present = 0
    for level, rows in places:
        values: "list[float]" = []
        written = 0
        numeric = 0
        for row in rows:
            if read.written[row]:
                written += 1
                if read.numeric[row]:
                    numeric += 1
            value = read.sized[row]
            if value is not None:
                values += [value]
        if written < written_least:
            continue
        if len(rows) >= 20:
            shares += [numeric / written if written else 0.0]
        present += written
        numbered += len(values)
        groups[level] = values
    if shares and max(shares) >= NUMERIC_SHARE and min(shares) <= 1.0 - NUMERIC_SHARE:
        return 1.0
    return _between_share(groups) if present > 0 and numbered >= 0.5 * present else 0.0


def _moved_by(key_cells: "list[str]", cells: "list[str]") -> bool:
    """Whether a key moves a column: fixed by it, typed by it, or its spellings spread apart by it (weighted total variation)."""
    rows = len(cells)
    if rows == 0:
        return False
    by = _by_level(key_cells, cells)
    overall = _counts(cells)
    if _commonest(overall)[1] < FIXED_SHARE * rows:
        fixed = 0
        for level in sorted(by):
            fixed += _commonest(_counts(by[level]))[1]
        if fixed >= FIXED_SHARE * rows:
            return True
    if _typed_by(key_cells, cells):
        return True
    if len(overall) > LABELS_MOST:
        groups: "dict[str, list[float]]" = {}
        for level in sorted(by):
            groups[level] = [_log_size(value) for value in (_leading(cell) for cell in by[level]) if value is not None]
        return _between_share(groups) >= MOVED_SHARE
    weighted = 0.0
    counted = 0
    for level in sorted(by):
        level_cells = by[level]
        if len(level_cells) < 20:
            continue
        own = _counts(level_cells)
        distance = 0.0
        for cell in overall:
            share = (own[cell] if cell in own else 0) / len(level_cells)
            distance += abs(share - overall[cell] / rows)
        weighted += 0.5 * distance * len(level_cells)
        counted += len(level_cells)
    return counted > 0 and weighted / counted >= MOVED_SHARE


def _constant_within(cells: "list[str]", owners: "list[int]") -> bool:
    """Whether a column holds one value a person on `CONSTANT_SHARE` of the persons of two rows or more."""
    first: "dict[int, str]" = {}
    several: "dict[int, int]" = {}
    broken: "dict[int, int]" = {}
    for row in range(len(cells)):
        owner = owners[row]
        if owner < 0:
            continue
        if owner not in first:
            first[owner] = cells[row]
            continue
        several[owner] = 1
        if cells[row] != first[owner]:
            broken[owner] = 1
    return bool(several) and len(several) - len(broken) >= CONSTANT_SHARE * len(several)


def _held_together(columns: "dict[str, list[str]]", record_numbers: "tuple[str, ...]", rows: "list[int]") -> "list[list[int]]":
    """The rows that share a stay's or a visit's number, for each column held back as a record number that numbers
    `GROUP_ROWS_LEAST` rows or more at a time: each row's group, -1 where it is blank. Raises nothing."""
    out: "list[list[int]]" = []
    for name in record_numbers:
        if name in columns:
            owners, groups = _persons([columns[name][row] for row in rows])
            if groups and len([owner for owner in owners if owner >= 0]) >= GROUP_ROWS_LEAST * groups:
                out += [owners]
    return out


def _a_fact(cells: "list[str]", owners: "list[int]", groups: "list[list[int]]") -> bool:
    """Whether a column holds one value a person, or one value a stay or visit (`_held_together`'s ``groups``)."""
    if _constant_within(cells, owners):
        return True
    for each in groups:
        if _constant_within(cells, each):
            return True
    return False


def _fixed_by_levels(places: "list[tuple[str, list[int]]]", cells: "list[str]") -> bool:
    """Whether a column holds one written spelling a level of a key (`_places_by_level`'s ``places``) on
    `FIXED_SHARE` of its written cells, the levels pooled (lane FIXH1): the key's own code or name written beside it.
    ``cells`` are bare. A fixed function of its arguments; raises nothing."""
    written = 0
    held = 0
    for _level, rows in places:
        counts: "dict[str, int]" = {}
        for row in rows:
            cell = cells[row]
            if cell:
                counts[cell] = (counts[cell] if cell in counts else 0) + 1
        most = 0
        for cell in counts:
            written += counts[cell]
            most = max(most, counts[cell])
        held += most
    return written > 0 and held >= FIXED_SHARE * written


# A KEY'S OWN CODE TYPES NOTHING (lane FIXH1). A label types a value where the value's reading or its size is set by
# the label's level; but a column holding ONE value a level -- the label's own code written beside its name, a class
# group beside its class -- is set by the level whatever the table is, so every label written beside its code
# "typed" a value. On the public perioperative record's table of operations (one row an operation, 65,728 rows) the
# anaesthesia class's name typed its own code, so the class was read as the key of a long table: the keyed zone
# dealt 8 of the 12 modelled columns again key by key after the relations zone drew them, and on the wide outcome
# table 34 of 65 -- a disposition code with its words, real Cramer's V 0.997, came back 0.03; the class of the
# admission with its group 1.000 against 0.07; two anti-nausea medicines given together 0.85 against 0.23 -- and the
# patient layer was left out of both tables because a keyed zone stood. Such a column now types nothing
# (`_fixed_by_levels`): a long table's value differs within a key level (a test's results, a medicine's amounts), so a
# true key is still found by its values.
# With `ALIASES_TYPE_NOTHING` off, as before.
ALIASES_TYPE_NOTHING = True
# ...AND NEITHER DOES A PERSON'S OWN FACT (lane FIXH1). A column one value a person (`_constant_within`: a stay's
# predicted mortality, its unit) is set by the person, not by a key that moves within the person; but where a
# fact's presence differs between the persons who hold a level and those who do not, the level "typed" it: on the
# public intensive-care orders table, read a stay at a time, the route of an order typed the stay's predicted
# mortality (written for some hospitals' stays alone), and the route was taken for a long table's key -- whose
# zone would deal the orders' medicines again by route, apart from the stay's outcome. Such a column types nothing.
# With `FACTS_TYPE_NOTHING` off, as before.
# A STAY'S FACT TYPES NOTHING EITHER (plan P4-D734). Where that same table names the patient and a patient holds several
# stays, the predicted mortality moves inside the patient and the route, or the frequency, was the key again. The
# columns held back as record numbers say which rows are one stay: a column of one value a stay is no value of a test.
FACTS_TYPE_NOTHING = True
GROUP_ROWS_LEAST = 2


# A KEY NAMES WHAT ITS VALUE IS, NOT ONE THING THE VALUE DEPENDS ON (lane FEW, plan P4-D702). A label typed a value by
# its size where its levels held half of the value's spread (`KEYED_SHARE`, on the logarithm), which any strong effect
# reaches: on an invented table of emergency visits the complaint (a fever) held 0.59 of the temperature's spread, so
# the table was read as a long table keyed by the complaint and every column the complaint moves was dealt again
# complaint by complaint, apart from the row: the triage level's effect on being admitted fell from 2.54 to 0.75 (log
# odds, level 2 against 4) and on the wait from -1.09 to -0.17. Measured on 28 tables: the true keys -- a test's code,
# a medicine's name -- hold 0.78 to 0.84 of their value's spread; the labels wrongly read as one held 0.53 to 0.64 (a
# questionnaire's impairment and its total, a muscle's grade and the session's number, a tumour's site and its size).
# With `KEY_NAMES_THE_VALUE` off, as before.
#
# ...UNLESS IT NAMES THE TABLE'S NUMBERS (plan P4-D702 too). Tests of like size share a scale: four tests of a stay, three
# of them near 20, hold 0.64 to 0.67 of the result's spread, and such a table is a long table all the same -- its tests
# move together inside a stay, which only the keyed zone writes. What tells it from a visit's complaint is the rest of
# the table: a test's name types the result, the one number beside the clock, and comes back in the same stay again and
# again (0.80 of a stay's later rows). A label between the two lines is a key where it types at least half of the
# numbers that move inside a person (`KEY_NAMES_NUMBERS`; a column of one value a level, the test's own code or limit,
# goes with it) and two rows of a person hold one level at least half as often as two rows of the table do
# (`KEY_COMES_AGAIN`: half is each test done twice). The labels wrongly read as keys type one number of four or of
# twelve, or never come back (a tumour's site: 0.00).
#
# ...OR IT LISTS THINGS DONE ONCE (plan P4-D734, the outside review of version 0.1.1). An admission's ten tests, once
# each, a questionnaire's twenty questions, never come back either, and lost their key and with it how the tests of
# one patient go together. What tells them from a tumour's site or a crossover's treatment: the typical row's person
# holds `KEY_ROWS_LEAST` rows or more and at least `KEY_LIST_SHARE` of as many as the label has levels (counted by
# their weight), and no date stands apart on nearly every pair of its rows (`KEY_TOLD_APART`), as a visit's does.
#
# COUNTED BY PAIRS OF ROWS. A patient of very many rows is read on some of them (`KEY_PERSON_ROWS`): the share of a
# patient's later rows whose test an earlier one holds falls with it, and how often two rows of a person agree does not.
KEY_NAMES_THE_VALUE = True
KEY_SHARE = 0.7
KEY_NAMES_NUMBERS = 0.5
KEY_COMES_AGAIN = 0.5
KEY_ROWS_LEAST = 5
KEY_LIST_SHARE = 0.5
KEY_TOLD_APART = 0.9


def _alike_within(cells: "list[str]", owners: "list[int]") -> "tuple[int, int]":
    """The pairs of written cells one person holds, and those of them that are alike. A fixed function of its arguments."""
    of_owner: "dict[int, int]" = {}
    of_both: "dict[tuple[int, str], int]" = {}
    for row in range(len(cells)):
        owner, cell = owners[row], cells[row]
        if owner < 0 or not cell:
            continue
        of_owner[owner] = (of_owner[owner] if owner in of_owner else 0) + 1
        of_both[(owner, cell)] = (of_both[(owner, cell)] if (owner, cell) in of_both else 0) + 1
    return (sum(of_owner[owner] * (of_owner[owner] - 1) // 2 for owner in of_owner),
            sum(of_both[both] * (of_both[both] - 1) // 2 for both in of_both))


def _alike_at_all(cells: "list[str]") -> float:
    """The chance that two written cells of the column are alike."""
    counts = _counts([cell for cell in cells if cell])
    written = sum(counts[cell] for cell in counts)
    return sum(counts[cell] * (counts[cell] - 1) for cell in counts) / (written * (written - 1)) if written > 1 else 0.0


def _comes_again(cells: "list[str]", owners: "list[int]") -> float:
    """How often two rows of a person hold one level, against two rows of the table: 0 where no level comes back, 1
    where a person's rows hold the levels as all rows do. A fixed function of its arguments; raises nothing."""
    pairs, alike = _alike_within(cells, owners)
    at_all = _alike_at_all(cells)
    return alike / pairs / at_all if pairs and at_all > 0.0 else 0.0


def _lists_things_once(cells: "list[str]", owners: "list[int]", sizes: "list[int]", clocks: "list[list[str]]") -> bool:
    """Whether a label that hardly comes again in a person lists things done once each, one beside another, as the
    account above says. ``sizes`` is each row's person's number of rows in the whole table, ``clocks`` the cells of
    each date column on the same rows. A fixed function of its arguments; raises nothing."""
    held = sorted(sizes[row] for row in range(len(cells)) if cells[row] and owners[row] >= 0)
    at_all = _alike_at_all(cells)
    if not held or at_all <= 0.0 or held[len(held) // 2] < max(float(KEY_ROWS_LEAST), KEY_LIST_SHARE / at_all):
        return False
    for clock in clocks:
        pairs, alike = _alike_within(clock, owners)
        if pairs and pairs - alike >= KEY_TOLD_APART * pairs:
            return False
    return True


def _names_the_numbers(cells: "list[str]", places: "list[tuple[str, list[int]]]", typed: "dict[str, bool]",
                       key: str, cut: "dict[str, list[str]]", owners: "list[int]", sizes: "list[int]",
                       clocks: "list[list[str]]", groups: "list[list[int]]") -> bool:
    """Whether a label that types a value between the two lines is a long table's key all the same: it comes again in
    its persons (`KEY_COMES_AGAIN`) or lists things done once each (`_lists_things_once`), and at least half of the
    numbers that move inside a person, and inside a stay (``groups``), are the ones it types (``typed``) or hold one
    value a level (`KEY_NAMES_NUMBERS`). A fixed function of its arguments; raises nothing."""
    if _comes_again(cells, owners) < KEY_COMES_AGAIN and not _lists_things_once(cells, owners, sizes, clocks):
        return False
    moving = 0
    named = 0
    for other in cut:
        if other == key or _numeric_share(cut[other]) < 0.5 or _a_fact(cut[other], owners, groups):
            continue
        moving += 1
        if other in typed or _fixed_by_levels(places, cut[other]):
            named += 1
    return moving > 0 and named >= KEY_NAMES_NUMBERS * moving


def key_of(columns: "dict[str, list[str]]", content: "list[str]", owners: "list[int]",
           sizes: "list[int] | None" = None, clocks: "tuple[str, ...]" = (),
           record_numbers: "tuple[str, ...]" = ()) -> str:
    """The key of a long table: the content label of `KEY_LEVELS_LEAST` to `KEY_LEVELS_MOST` levels, moving within persons, that types a value (`_typed_by`) and moves the most other content columns (`_moved_by`); '' where none does.

    A label types a value only where its levels are written
    (`TYPED_WRITTEN_LEAST` written cells a level, lane W5-302):
    a column empty on most rows -- a test written for a few patients --
    holds levels with no written cell, and those once read as a column
    "typed" by every label beside it, so a wide table without any key
    took a clock or a code for one. A label that types no column is no
    key, and the columns it moves are not counted (the count decides
    only between labels that type one), so a wide table spends one pass
    a label instead of two. A column holding one value a level of the
    label (`_fixed_by_levels`: its code, its group) types nothing, nor
    one holding one value a person, or a stay of ``record_numbers``
    (`_a_fact`) (lane FIXH1,
    `ALIASES_TYPE_NOTHING`, `FACTS_TYPE_NOTHING`). ``sizes`` is each
    row's person's number of rows in the whole table where the rows
    given are not all of it, ``clocks`` the table's date columns,
    ``record_numbers`` its columns held back as record numbers.
    Guarantees: a fixed function of the
    columns' cells on `key_sample_rows` and their persons; reads nothing
    else; raises nothing but what its helpers raise on a cell that is not
    text.
    """
    of_owner = _rows_a_person(owners) if sizes is None else {}
    sample = key_sample_rows(owners)
    cut: "dict[str, list[str]]" = {}
    for name in content:
        whole = columns[name]
        cut[name] = [_bare(whole[row]) for row in sample]
    cut_owners = [owners[row] for row in sample]
    cut_sizes = [sizes[row] if sizes is not None else of_owner[owners[row]] for row in sample]
    cut_clocks = [[_bare(columns[name][row]) for row in sample] for name in clocks if name in columns]
    groups = _held_together(columns, record_numbers, sample)
    # Each column's cells read once (`_Read`), not once a label (lane W5-302): the typing of a column by every label
    # is then a pass over row places.
    readings: "dict[str, _Read]" = {}
    facts_of: "dict[str, bool]" = {}
    best, best_score = "", 0
    for key in content:
        cells = cut[key]
        levels = _counts(cells)
        if not KEY_LEVELS_LEAST <= len(levels) <= KEY_LEVELS_MOST:
            continue
        if _numeric_share(cells) >= 0.5 or not _varies_within(cells, cut_owners):
            continue
        places = _places_by_level(cells)
        typed = False
        weakly: "dict[str, bool]" = {}
        for other in content:
            if other == key:
                continue
            if other not in readings:
                readings[other] = _read(cut[other])
            share = _typing_share(places, readings[other], TYPED_WRITTEN_LEAST)
            if share < KEYED_SHARE:
                continue
            # ...read only once a column reads as typed, so a column the label types nothing of costs what it did.
            if ALIASES_TYPE_NOTHING and _fixed_by_levels(places, cut[other]):
                continue
            if FACTS_TYPE_NOTHING:
                if other not in facts_of:
                    facts_of[other] = _a_fact(cut[other], cut_owners, groups)
                if facts_of[other]:
                    continue
            if KEY_NAMES_THE_VALUE and share < KEY_SHARE:
                weakly[other] = True
                continue
            typed = True
            break
        if not typed and not (weakly and _names_the_numbers(cells, places, weakly, key, cut, cut_owners, cut_sizes,
                                                            cut_clocks, groups)):
            continue
        score = 0
        for other in content:
            if other != key and _moved_by(cells, cut[other]):
                score += 1
        if score > best_score:
            best, best_score = key, score
    return best


# THE KEY IS READ ON WHOLE PATIENTS (plan P4-D734). Twenty thousand rows spread evenly over 250,000 hold no two rows of a
# patient of twelve rows or fewer, and the rules read two: what varies inside a person, what is one value a person, which
# level comes back. No label then varied inside a person, so a large table of ten tests a visit had no key, in version
# 0.1.0 as well, where one of 100,000 rows had.
KEY_PERSON_ROWS = 200
# The persons are taken by the golden section, not every second or every tenth: a table whose persons alternate (a trial's
# two arms by turns) had one arm read and no other (the outside review of version 0.1.1).
KEY_TURN = 2654435769
KEY_ROUND = 4294967296


def _rows_a_person(owners: "list[int]") -> "dict[int, int]":
    """How many rows each person holds."""
    counts: "dict[int, int]" = {}
    for owner in owners:
        counts[owner] = (counts[owner] if owner in counts else 0) + 1
    return counts


def key_sample_rows(owners: "list[int]") -> "list[int]":
    """The rows of a table that `key_of` reads, ``owners`` each row's person (`_persons`): every row up to `KEY_SAMPLE`,
    else at most that many, those of whole persons spread over the table (`KEY_TURN`), a person of very many rows read
    on some of them spread evenly (`KEY_PERSON_ROWS`, more where the persons are few). In the table's order; one pass;
    a fixed function of its argument; raises nothing."""
    if len(owners) <= KEY_SAMPLE:
        return list(range(len(owners)))
    counts = _rows_a_person(owners)
    persons = len([owner for owner in counts if owner >= 0])
    if not persons:
        return _spread_rows(len(owners), KEY_SAMPLE)
    most = max(KEY_PERSON_ROWS, KEY_SAMPLE // persons)
    step = max(1, -(-sum(min(counts[owner], most) for owner in counts if owner >= 0) // KEY_SAMPLE))
    passed: "dict[int, int]" = {}
    out: "list[int]" = []
    for row in range(len(owners)):
        owner = owners[row]
        if owner < 0 or owner * KEY_TURN % KEY_ROUND * step >= KEY_ROUND:
            continue
        at = passed[owner] if owner in passed else 0
        passed[owner] = at + 1
        if counts[owner] <= most or (at + 1) * most // counts[owner] > at * most // counts[owner]:
            out += [row]
            if len(out) == KEY_SAMPLE:
                break
    return out


def key_sample_rows_of(person_cells: "list[str]") -> "list[int]":
    """`key_sample_rows` of the person column's cells."""
    return key_sample_rows(_persons(person_cells)[0])


def sampled_key(person_cells: "list[str]", sampled: "dict[str, list[str]]", person: str,
                skipped: "tuple[str, ...]" = (), dated: "tuple[str, ...]" = ()) -> str:
    """The key `build_zone` would find, read from the person column whole and each column's cells on `key_sample_rows` alone.

    THE TABLE IS NOT HELD WHOLE TO LEARN IT HOLDS NO KEY (lane W5-302).
    `build_zone` reads every column of the table whole as text, and most
    tables -- a wide export of 302 columns among them, 3.6 GB of text at
    200,000 rows -- hold no key, which `key_of` decides from at most
    `KEY_SAMPLE` rows. ``sampled`` holds each column of the table, in its
    order, at the rows `key_sample_rows(_persons(person_cells)[0])` names;
    ``skipped`` and ``dated`` are `build_zone`'s. Returns the key
    `build_zone` reads at the same arguments with every column whole, or
    '' where it would return None for want of a person that repeats or of
    a key. Raises TypeError where a sampled column holds another number
    of rows; nothing else.
    """
    if not person or person not in sampled or not _repeats(person_cells):
        return ""
    owners, _persons_counted = _persons(person_cells)
    sample = key_sample_rows(owners)
    content = [name for name in sampled if name != person and name not in skipped and name not in dated]
    for name in content:
        if len(sampled[name]) != len(sample):
            raise TypeError("internal check: a sampled column holds another number of rows")
    held = _rows_a_person(owners)
    return key_of(sampled, content, [owners[row] for row in sample], [held[owners[row]] for row in sample], dated,
                  skipped)


def _copies(columns: "dict[str, list[str]]", content: "list[str]", rows: int) -> "list[dict[str, object]]":
    """Columns equal to another wherever that one is a plain number, one fixed spelling elsewhere (`RULE_SHARE` of rows)."""
    sample = _spread_rows(rows, KEY_SAMPLE)
    out: "list[dict[str, object]]" = []
    taken: "dict[str, int]" = {}
    for copy in content:
        copy_cells = [_bare(columns[copy][row]) for row in sample]
        if _numeric_share(copy_cells) < 0.95:
            continue
        for source in content:
            if source == copy or source in taken or copy in taken:
                continue
            source_cells = [_bare(columns[source][row]) for row in sample]
            numbers = 0
            same = 0
            others: "dict[str, int]" = {}
            for at in range(len(sample)):
                if plain_number(source_cells[at]) is not None:
                    numbers += 1
                    if copy_cells[at] == source_cells[at]:
                        same += 1
                else:
                    others[copy_cells[at]] = (others[copy_cells[at]] if copy_cells[at] in others else 0) + 1
            if numbers < 0.5 * len(sample) or same < RULE_SHARE * numbers:
                continue
            rest = len(sample) - numbers
            sentinel, held = _commonest(others) if others else ("", 0)
            if rest and held < RULE_SHARE * rest:
                continue
            out += [{"column": copy, "from": source, "else": sentinel}]
            taken[copy] = 1
            break
    return out


def time_value(cell: object) -> "float | None":
    """A cell of a time column (lane FIXE1): a plain number, or a time elapsed written H:MM or H:MM:SS (hours past 23
    allowed, a leading minus sign read) in minutes; None for any other cell. A fixed function of the cell."""
    if not isinstance(cell, str):
        raise TypeError("synthtwin reads a table's cells as text only.")
    text = cell.strip()
    if not text:
        return None
    found = plain_number(text)
    if found is not None:
        return found
    negative = text[:1] == "-"
    body = text[1:] if negative else text
    parts = body.split(":")
    if len(parts) not in (2, 3) or not all(part and _digits(part) for part in parts):
        return None
    if any(len(part) != 2 for part in parts[1:]) or int(parts[1]) > 59 or (len(parts) == 3 and int(parts[2]) > 59):
        return None
    minutes = float(int(parts[0]) * 60 + int(parts[1]))
    if len(parts) == 3:
        minutes = minutes + int(parts[2]) / 60.0
    return -minutes if negative else minutes


def _time_column(columns: "dict[str, list[str]]", candidates: "list[str]", owners: "list[int]",
                 persons: int) -> "tuple[str, list[float | None]]":
    """The table's own time column (`AXIS_NUMBER`, lane FIXE1): the first of ``candidates`` whose cells are times
    (`time_value`) on `TIME_FILLED_SHARE` of the rows, by which the rows of `TIME_SORTED_SHARE` of the persons of two
    timed rows or more stand in order (never falling, in the table's order) and which moves within `TIME_MOVES_SHARE`
    of them; ('', []) where none is."""
    rows = len(owners)
    for name in candidates:
        if name not in columns:
            continue
        values = [time_value(cell) for cell in columns[name]]
        present = len([value for value in values if value is not None])
        if present == 0 or present < TIME_FILLED_SHARE * rows:
            continue
        last: "list[float | None]" = [None for _person in range(persons)]
        first: "list[float | None]" = [None for _person in range(persons)]
        timed = [0 for _person in range(persons)]
        fallen = [False for _person in range(persons)]
        for row in range(rows):
            owner = owners[row]
            value = values[row]
            if owner < 0 or value is None:
                continue
            known = last[owner]
            if known is not None and value < known:
                fallen[owner] = True
            if first[owner] is None:
                first[owner] = value
            last[owner] = value
            timed[owner] += 1
        several = [person for person in range(persons) if timed[person] >= 2]
        if not several:
            continue
        in_order = len([person for person in several if not fallen[person]])
        moving = len([person for person in several if last[person] != first[person]])
        if in_order >= TIME_SORTED_SHARE * len(several) and moving >= TIME_MOVES_SHARE * len(several):
            return name, values
    return "", []


def _times(columns: "dict[str, list[str]]", dated: "tuple[str, ...]", owners: "list[int]",
           persons: int, candidates: "list[str] | None" = None) -> "tuple[str, str, list[float]]":
    """The anchor date column, the axis ('days', 'number' or 'position') and each row's time since its person's first
    row: a date column first; else (lane FIXE1) the table's own time column among ``candidates`` (`_time_column`);
    else each row's place among its person's rows."""
    rows = len(owners)
    for name in dated:
        if name not in columns:
            continue
        cells = columns[name]
        reading = inside_dates.reading_of([_text(cell) for cell in cells])
        if reading is None:
            continue
        moments: "list[float | None]" = []
        present = 0
        for cell in cells:
            found = inside_dates.moment_of(cell, reading)
            if found is None:
                moments += [None]
                continue
            present += 1
            second = found[1] if found[1] >= 0 else 0
            moments += [found[0] + second / SECONDS_A_DAY]
        if present < 0.9 * rows:
            continue
        return name, AXIS_DAYS, _since_first(moments, owners, persons)
    if TIME_COLUMN and candidates:
        found_name, found_values = _time_column(columns, candidates, owners, persons)
        if found_name:
            return found_name, AXIS_NUMBER, _since_first(found_values, owners, persons)
    positions: "list[float | None]" = []
    seen = [0 for _person in range(persons)]
    for owner in owners:
        if owner < 0:
            positions += [None]
            continue
        positions += [float(seen[owner])]
        seen[owner] += 1
    return "", AXIS_POSITION, _since_first(positions, owners, persons)


def _since_first(moments: "list[float | None]", owners: "list[int]", persons: int) -> "list[float]":
    first: "list[float | None]" = [None for _person in range(persons)]
    for row in range(len(owners)):
        owner = owners[row]
        moment = moments[row]
        if owner < 0 or moment is None:
            continue
        known = first[owner]
        if known is None or moment < known:
            first[owner] = moment
    out: "list[float]" = []
    for row in range(len(owners)):
        owner = owners[row]
        moment = moments[row]
        known = first[owner] if owner >= 0 else None
        out += [moment - known if moment is not None and known is not None else 0.0]
    return out


def _minute_stamps(cells: "list[str]") -> "tuple[list[int | None], str] | None":
    """A column of minute stamps (`YYYY-MM-DD HH:MM`, one joint) as minutes, or None where it is not one."""
    out: "list[int | None]" = []
    joints: "dict[str, int]" = {}
    present = 0
    for cell in cells:
        found = inside_trajectories.moment_of(cell)
        if found is None:
            out += [None]
            if _bare(cell):
                return None
            continue
        if found.kind != inside_trajectories.KIND_MINUTE:
            return None
        present += 1
        joints[found.joint] = 1
        out += [found.seconds // 60]
    if present == 0 or len(joints) != 1:
        return None
    return out, _commonest(joints)[0]


def _moved(gaps_of: "dict[str, list[int]]") -> float:
    """The weighted Kolmogorov distance of each level's gaps from the pooled gaps (levels of fewer than `GAP_LEAST` set aside)."""
    pooled: "list[int]" = []
    for level in sorted(gaps_of):
        if len(gaps_of[level]) >= GAP_LEAST:
            pooled += gaps_of[level]
    if not pooled:
        return 0.0
    pooled = sorted(pooled)
    total = 0.0
    for level in sorted(gaps_of):
        own = sorted(gaps_of[level])
        if len(own) < GAP_LEAST:
            continue
        most = 0.0
        at_own = 0
        at_pooled = 0
        for value in own:
            while at_own < len(own) and own[at_own] <= value:
                at_own += 1
            while at_pooled < len(pooled) and pooled[at_pooled] <= value:
                at_pooled += 1
            most = max(most, abs(at_own / len(own) - at_pooled / len(pooled)))
        total += most * len(own) / len(pooled)
    return total


def _gap_points(people: int) -> int:
    """How many points the grid of the gaps of so many people has: `GAP_GRID`, or as many fewer as it takes for
    `ENTRY_PEOPLE` of them to stand between two points (plan P4-D783). On a grid of 201 points every gap of fifty rows is
    a point, four points each, and the twin's rows then read the very minutes of one patient off it."""
    return min(GAP_GRID, 1 + max(1, people // ENTRY_PEOPLE))


def _gap_grid(gaps: "list[int]", points: int = GAP_GRID) -> "list[int]":
    """A level's gaps as a quantile function on so many ``points`` (each an observed gap, the lower order statistic).

    THE TWO ENDS (lane STATS-G, `GAP_ENDS_MEAN`): the writer reads a gap between the grid's two points around its share
    (`_gap_at`), so the last cell stands for its values by the mean of its two ends -- and the top end was the largest
    gap seen, far past that cell's own mean on a long tail: the charting table's hand-typed rows were entered 11.48 to
    11.62 minutes after charting in the shipped twins against a real 11.44 at 100,000 rows. Each end is now the value
    that gives its cell the mean of the real gaps it covers (twice that mean, less the inner point), held between the
    inner point and the sample's own end, so a cell's mean is the real one wherever that fits.
    """
    ordered = sorted(gaps)
    last = len(ordered) - 1
    grid = [ordered[(k * last) // (points - 1)] for k in range(points)]
    if GAP_ENDS_MEAN and last >= 2 * (points - 1):
        inner_low = (1 * last) // (points - 1)
        inner_high = ((points - 2) * last) // (points - 1)
        low_mean = math.fsum([float(value) for value in ordered[: inner_low + 1]]) / (inner_low + 1)
        high_mean = math.fsum([float(value) for value in ordered[inner_high:]]) / (last - inner_high + 1)
        low = int(2.0 * low_mean - grid[1] + (0.5 if 2.0 * low_mean - grid[1] >= 0.0 else -0.5))
        high = int(2.0 * high_mean - grid[points - 2] + (0.5 if 2.0 * high_mean - grid[points - 2] >= 0.0 else -0.5))
        grid[0] = min(grid[1], max(ordered[0], low))
        grid[points - 1] = max(grid[points - 2], min(ordered[last], high))
    return grid


def _keyed_gaps(columns: "dict[str, list[str]]", dated: "tuple[str, ...]", anchor: str, by: "dict[str, list[int]]",
                levels: "list[dict[str, object]]", candidates: "list[str]", whose: "list[int]") -> "list[list[str]]":
    """The later clocks whose gap from the anchor the key moves: each level's gaps (split by the label that moves them
    most), put in its entry. Their presence is not modelled: the twin keeps the dates zone's (lane IN-4b, item 6).

    Nor are the gaps of fewer than `ENTRY_PEOPLE` people (``whose``: each row's person, -1 for none), at a level or
    beside one spelling of the label that splits them: a level few people have holds none, and a spelling few people
    have there reads the level's (plan P4-D783)."""
    if not anchor:
        return []
    read = _minute_stamps(columns[anchor])
    if read is None:
        return []
    anchor_minutes = read[0]
    out: "list[list[str]]" = []
    for name in dated:
        if name == anchor or name not in columns:
            continue
        found = _minute_stamps(columns[name])
        if found is None:
            continue
        minutes, joint = found
        gaps_of: "dict[str, list[int]]" = {}
        people_of: "dict[str, int]" = {}
        for level in sorted(by):
            gaps: "list[int]" = []
            people: "dict[int, bool]" = {}
            for row in by[level]:
                first, second = anchor_minutes[row], minutes[row]
                if first is not None and second is not None:
                    gaps += [second - first]
                    people[whose[row]] = True
            gaps_of[level] = gaps
            people_of[level] = sum(1 for person in people if person >= 0)
        if _moved(gaps_of) < GAP_MOVED:
            continue
        for entry in levels:
            level = _text(entry["level"])
            if _text(entry["kept"]) or level not in gaps_of or people_of[level] < ENTRY_PEOPLE:
                continue
            rows = by[level]
            labels: "list[str]" = []
            for label in candidates:
                if 2 <= len(_counts([_bare(columns[label][row]) for row in rows])) <= SCALE_LABELS_MOST:
                    labels += [label]
            split_by, grids = "", {}
            best = GAP_MOVED
            for label in labels:
                parts: "dict[str, list[int]]" = {}
                holders: "dict[str, dict[int, bool]]" = {}
                for at in range(len(rows)):
                    first, second = anchor_minutes[rows[at]], minutes[rows[at]]
                    if first is None or second is None:
                        continue
                    cell = _bare(columns[label][rows[at]])
                    if cell not in parts:
                        parts[cell] = []
                        holders[cell] = {}
                    parts[cell] += [second - first]
                    if whose[rows[at]] >= 0:
                        holders[cell][whose[rows[at]]] = True
                if not 2 <= len(parts) <= SCALE_LABELS_MOST:
                    continue
                moved = _moved(parts)
                if moved >= best:
                    best = moved
                    split_by = label
                    grids = {cell: _gap_grid(parts[cell], _gap_points(len(holders[cell]))) for cell in sorted(parts)
                             if len(holders[cell]) >= ENTRY_PEOPLE}
            gaps_entry: "dict[str, object]" = {"grid": _gap_grid(gaps_of[level], _gap_points(people_of[level])),
                                               "split_by": split_by, "grids": grids}
            held = typing.cast("dict[str, object]", entry["gaps"]) if "gaps" in entry else {}
            held[name] = gaps_entry
            entry["gaps"] = held
        out += [[name, joint]]
    return out


def _grid(values: "list[float]") -> "list[float]":
    ordered = sorted(values)
    count = len(ordered)
    out: "list[float]" = []
    for k in range(GRID):
        place = k * (count - 1) / (GRID - 1)
        low = int(place)
        high = low + 1 if low + 1 < count else low
        part = place - low
        out += [ordered[low] + (ordered[high] - ordered[low]) * part]
    return out


# A FILLER NUMBER IS KEPT AS IT IS WRITTEN (lane FIXI1; class G6 of the third public-data round). A source writes "no
# value" as a number of nines -- the perioperative record's laboratory results `9999999` ("not reported"), a survey's
# `9999`, `99999` and its reserve codes `9997` ("refused"), `99998` ("not ascertained") -- and the description, whose
# stand-in numbers are its contract's three (-9999, -999, 9999, judged only where frequent), reads every other one as a
# number of the column's tail. Drawn from a quantile function reaching from the column's own values to it, the twin
# wrote numbers in the millions in its place: 583 laboratory results between 2,388 and 9,999,999 where the real
# table holds none, a hemoglobin of 9.2 million. A number whose figures, its sign and a nought fraction aside, are four
# or more of one of `FILLER_FIGURES` repeated, or nines ending in one of them (`parsing.filler_figures`), and that
# stands at least `FILLER_IQRS` interquartile ranges past the quartiles of the column's other numbers, is a filler:
# kept out of the numbers' table and quantile function, and written by the twin as its own spelling on its share of
# the rows (`fill`), dealt like a word, never at a number's place -- where at least `FILLER_ROWS_LEAST` rows hold it;
# a filler fewer rows hold is left out, its rows taking numbers. The description is unchanged (its contract's
# stand-ins stay its three); the private record gains the spellings and counts. Off, as release 40l.
FILLERS_KEPT = True
FILLER_IQRS = 20.0
FILLER_ROWS_LEAST = 11
FILL = "fill"
# A NUMBER WHOSE EVERY VALUE IS WHOLE IS DEALT WHOLE (lane FIXI1; the relations zone's `WHOLE_KEPT` says why): a
# level's quantile function read between two points far apart wrote a stay the source writes `34.0` as `34.6`; on the
# perioperative record's surgeries, whose stay this zone deals again by the anesthesia class, 3,728 stays (5.7 per
# cent; 54 per cent of those of 30 days or more). A marginal whose plain numbers are all whole says so (`WHOLE`), and
# a value read off its grid is rounded to the nearest whole number. Off, or a marginal written before, as release 40l.
WHOLE_KEPT = True
WHOLE = "whole"


def _fillers(plain: "dict[str, int]") -> "set[str]":
    """The spellings of `plain` (a number spelling and its count) that are fillers (`FILLERS_KEPT`): written as
    `parsing.filler_figures` reads them and standing at least `FILLER_IQRS` interquartile ranges past the quartiles of
    the other numbers (at least four of them). A fixed function of its input."""
    if not FILLERS_KEPT:
        return set()
    shaped = [cell for cell in sorted(plain) if parsing.filler_figures(cell)]
    if not shaped:
        return set()
    others: "list[float]" = []
    for cell in sorted(plain):
        if cell in shaped:
            continue
        value = plain_number(cell)
        if value is not None:
            others += [value for _count in range(plain[cell])]
    if len(others) < 4:
        return set()
    others = sorted(others)
    lower = others[len(others) // 4]
    upper = others[(3 * len(others)) // 4]
    reach = FILLER_IQRS * max(upper - lower, 0.0)
    out: "set[str]" = set()
    for cell in shaped:
        value = plain_number(cell)
        if value is not None and (value > upper + reach or value < lower - reach) and (value > others[-1] or value < others[0]):
            out = out | {cell}
    return out


def _marginal(cells: "list[str]") -> "dict[str, object]":
    """A number column's marginal over its cells: atoms, fillers (`FILLERS_KEPT`), and plain numbers as a value table or
    a quantile function with their form."""
    low: "dict[str, int]" = {}
    high: "dict[str, int]" = {}
    plain: "dict[str, int]" = {}
    values: "list[float]" = []
    for cell in cells:
        text = _bare(cell)
        value = plain_number(text)
        if value is not None:
            plain[text] = (plain[text] if text in plain else 0) + 1
            continue
        atom = atom_of(text)
        if atom is not None:
            side = low if atom[0] == "<" else high
            side[text] = (side[text] if text in side else 0) + 1
    # ...its fillers set apart: kept as spellings where enough rows hold them, out of the numbers either way.
    fillers = _fillers(plain)
    fill = [[cell, plain[cell]] for _place, cell in sorted((_position(cell), cell) for cell in fillers)
            if plain[cell] >= FILLER_ROWS_LEAST]
    for cell in fillers:
        del plain[cell]
    for cell in sorted(plain):
        value = plain_number(cell)
        if value is not None:
            values += [value for _count in range(plain[cell])]
    entry: "dict[str, object]" = {
        "low": [[cell, low[cell]] for _place, cell in sorted((_position(cell), cell) for cell in low)],
        "high": [[cell, high[cell]] for _place, cell in sorted((_position(cell), cell) for cell in high)],
        "plain": len(values),
    }
    if fill:
        entry[FILL] = fill
    places: "dict[float, list[list[object]]]" = {}
    for cell in sorted(plain):
        value = plain_number(cell)
        if value is None:
            continue
        if value not in places:
            places[value] = []
        places[value] += [[cell, plain[cell]]]
    if len(places) <= TABLE_MOST:
        entry["table"] = [[value, places[value]] for value in sorted(places)]
        return entry
    # ...and where every plain number is whole, whatever its decimals (`2.0`), its grid is read on whole numbers
    # (`WHOLE_KEPT`), so a value read between two points far apart is no fraction the column never writes.
    if WHOLE_KEPT and values and all(value == int(value) for value in values):
        entry[WHOLE] = True
    figures = 0
    for cell in plain:
        figures = max(figures, decimals_of(cell))
    entry["grid"] = [float(f"{value:.{figures + 3}f}") for value in _grid(values)]
    decimals: "dict[str, int]" = {}
    small = 0
    dotted = 0
    for cell in plain:
        places_key = str(decimals_of(cell))
        decimals[places_key] = (decimals[places_key] if places_key in decimals else 0) + plain[cell]
        bare = cell[1:] if cell[:1] in ("+", "-") else cell
        value = plain_number(cell)
        if value is not None and abs(value) < 1.0 and value != 0.0:
            small += plain[cell]
            if bare[:1] == ".":
                dotted += plain[cell]
    entry["decimals"] = [[int(places_), decimals[places_]] for _n, places_ in sorted((int(d), d) for d in decimals)]
    entry["dotted"] = (dotted * 1000000) // small if small else 0
    return entry


def _model(z: "dict[int, float]", times: "list[float]", owners: "list[int]", order: "list[int]") -> "dict[str, float]":
    """The trajectory of a level's number on its normal scores: trend over the person's time, person share, lag one, noise."""
    rows_of: "dict[int, list[int]]" = {}
    for row in order:
        if row in z and owners[row] >= 0:
            owner = owners[row]
            if owner not in rows_of:
                rows_of[owner] = []
            rows_of[owner] += [row]
    flat = {"slope": 0.0, "person": 0.0, "noise": 1.0, "lag": 0.0}
    several = [owner for owner in sorted(rows_of) if len(rows_of[owner]) >= 2]
    if len(z) < FIT_ROWS_LEAST or len(several) < FIT_PERSONS_LEAST:
        return flat
    kept: "list[int]" = []
    total = 0
    for owner in sorted(rows_of):
        if total + len(rows_of[owner]) > FIT_ROWS:
            break
        kept += [owner]
        total += len(rows_of[owner])
    sxx = 0.0
    sxy = 0.0
    for owner in kept:
        rows = rows_of[owner]
        if len(rows) < 2:
            continue
        mean_t = math.fsum([times[row] for row in rows]) / len(rows)
        mean_z = math.fsum([z[row] for row in rows]) / len(rows)
        for row in rows:
            sxx += (times[row] - mean_t) * (times[row] - mean_t)
            sxy += (times[row] - mean_t) * (z[row] - mean_z)
    slope = sxy / sxx if sxx > 0.0 else 0.0
    residual: "dict[int, float]" = {}
    for owner in kept:
        for row in rows_of[owner]:
            residual[row] = z[row] - slope * times[row]
    within = 0.0
    lag_sum = 0.0
    lag_null = 0.0
    lag_pairs = 0
    count = 0
    groups = 0
    squares = 0
    means: "list[tuple[float, int]]" = []
    for owner in kept:
        rows = rows_of[owner]
        size = len(rows)
        mean_r = math.fsum([residual[row] for row in rows]) / size
        means += [(mean_r, size)]
        count += size
        groups += 1
        squares += size * size
        deviations = [residual[row] - mean_r for row in rows]
        within += math.fsum([d * d for d in deviations])
        if size >= 2:
            for at in range(size - 1):
                lag_sum += deviations[at] * deviations[at + 1]
            lag_pairs += size - 1
            lag_null += (size - 1) / size
    if count <= groups or groups < 2 or within <= 0.0:
        return flat
    within_pairs = within / (count - groups)
    se_slope = math.sqrt(within_pairs / sxx) if sxx > 0.0 else 0.0
    if se_slope <= 0.0 or abs(slope) < GATE_Z * se_slope:
        slope = 0.0
    lag = 0.0
    if lag_pairs > 0:
        lengths: "dict[int, int]" = {}
        for owner in kept:
            size = len(rows_of[owner])
            lengths[size] = (lengths[size] if size in lengths else 0) + 1
        observed = lag_sum / within
        if abs(observed - _expected_ratio(lengths, 0.0)) * math.sqrt(lag_pairs) >= GATE_Z:
            lag = _lag_solved(lengths, observed)
    factor = 0.0
    spread = 0.0
    for owner in kept:
        size = len(rows_of[owner])
        within_sum = _series_sum(size, lag)
        factor += size - within_sum / size
        spread += (within_sum / size) * (1.0 - size / count)
    noise = within / factor if factor > 0.0 else within_pairs
    grand = math.fsum([mean * size for mean, size in means]) / count
    between = math.fsum([size * (mean - grand) * (mean - grand) for mean, size in means]) / (groups - 1)
    n0 = (count - squares / count) / (groups - 1)
    person = (between - noise * spread / (groups - 1)) / n0 if n0 > 0.0 else 0.0
    return {"slope": slope, "person": max(0.0, person), "noise": max(noise, 1e-9), "lag": lag}


def _expected_ratio(lengths: "dict[int, int]", lag: float) -> float:
    """The expected ratio of a person's lag-one cross products to its sum of squares about its own mean, AR(1) noise.

    For a series of n places, deviations d about the series' mean, S the
    sum of the correlations over every pair of places and r the sum over
    one end's: E[sum d_j d_j+1] = (n-1) lag - (2 S - 2 r) / n + (n-1) S / n^2
    and E[sum d_j^2] = n - S / n, in units of the noise's variance; the
    person's own level cancels in both.
    """
    top = 0.0
    bottom = 0.0
    for size in sorted(lengths):
        if size < 2:
            continue
        total = _series_sum(size, lag)
        end = 0.0
        power = 1.0
        for _step in range(size):
            end += power
            power = power * lag
        count = lengths[size]
        top += count * ((size - 1) * lag - (2.0 * total - 2.0 * end) / size + (size - 1) * total / (size * size))
        bottom += count * (size - total / size)
    return top / bottom if bottom > 0.0 else 0.0


def _lag_solved(lengths: "dict[int, int]", observed: float) -> float:
    """The lag whose expected ratio (`_expected_ratio`) is the observed one, by bisection inside the lag's bounds."""
    low, high = LAG_LEAST, LAG_MOST
    if observed <= _expected_ratio(lengths, low):
        return low
    if observed >= _expected_ratio(lengths, high):
        return high
    for _step in range(40):
        middle = (low + high) / 2.0
        if _expected_ratio(lengths, middle) < observed:
            low = middle
        else:
            high = middle
    return (low + high) / 2.0


def _series_sum(size: int, lag: float) -> float:
    """The sum of an AR(1) series' correlations over every pair of its `size` places (the places themselves included)."""
    total = float(size)
    power = 1.0
    for step in range(1, size):
        power = power * lag
        if power == 0.0:
            break
        total += 2.0 * (size - step) * power
    return total


# A TEST TIED TO ITS PERSON'S OWN FACTS, AND TO THE PERSON'S OTHER TESTS (lane FIXE1, STATDIAG-1's class 5). Each
# level's number was a trend over the person's time, a level of the person drawn for that test alone and lag-one noise:
# nothing tied a test to the person's outcome, unit or other tests (the public intensive-care table: odds of death per
# standard deviation of the highest lactate 2.1 real, 1.0 twin; a stay's BUN and creatinine 0.70 real, 0.03 twin; the
# public operations table's albumin by the anaesthetist's physical-status class 0.271 real, 0.032 twin). Two rules more, each read on the normal scores the
# trajectory reads, kept only past the gate, so the twin adds no tie the table does not show:
# * THE PERSON'S FACTS (`facts`): each content column one value a person (`_constant_within`: an outcome, a unit, an
#   age, a class) read once a person (its first row): a number as its normal score among the persons (mid-ranks, no
#   value kept), a label as one indicator for each of its commonest levels past the first that `FACT_PERSONS_LEAST`
#   persons hold (at most `FACT_LEVELS_MOST`). Each level's number regresses its persons' mean score about its trend
#   on them, one person a point: every term whose own z reaches `GATE_Z` alone is a candidate, the `FACT_TERMS_MOST`
#   strongest are fitted together, and those whose z stays past `GATE_Z` kept (`_facts_fit`). The person's level is
#   then the facts' part plus what is left of it (its share less the part the facts explain), a level of one row a
#   person the facts' part plus its noise.
# * THE PERSON'S LEVELS TOGETHER (`shared`): over the `SHARED_MOST` commonest levels' numbers whose person keeps a
#   share past the facts, the covariance of two of them over the persons holding both, of each person's mean score
#   less its trend and facts (the noise of a mean is the person's own and falls out of a covariance between two
#   tests), read as a correlation of the two persons' levels where its own correlation reaches `GATE_Z` over the
#   persons (`SHARED_PERSONS_LEAST` at least); the matrix shrunk toward none until it holds a Cholesky factor
#   (`_shared_of`). The twin draws each person's levels of those numbers together from it.
# No row, no person and no value is kept: coefficients, correlations and, for a label, the levels' spellings that the
# floor's persons hold. With `FACTS` off, neither, as before.
FACTS = True
# A LEVEL ONE ROW A PERSON (lane FIXE1, STATDIAG-1's class 3): a descriptor written once in each person's rows -- an
# age, a gender, a stature, a unit at admission -- held by `ONCE_PERSONS_LEAST` persons or more, `ONCE_SHARE` of them
# on exactly one row, was dealt to the twin's rows apart from their persons: on the public table of 1,100 stays each
# holding one gender row the twin's gender rows stood on 694 stays, two or three on some, and the share of men fell
# from 55 % to 35 %. Such a level is named in its entry (`once`), and the twin's key is dealt so each person holds one row of it
# where the rows allow (`_once_dealt`, before step one deals the rest): every key spelling keeps its count. With
# `ONCE` off, as before.
ONCE = True
ONCE_SHARE = 0.95
ONCE_PERSONS_LEAST = 50
# A TEST'S COURSE STEPPING AT ITS PERSON'S EVENT (lane FIXE1, STATDIAG-1's class 1). On a table timed by its own time
# column (`AXIS_NUMBER`), a column one value a person written on that column's own scale -- an operation's start or
# end, in the seconds a laboratory time is written in -- that falls inside the person's own span of times (rows before
# it and rows at or after it) on `EVENT_INSIDE_SHARE` of the persons of two timed rows or more is the person's EVENT
# (at most `EVENTS_MOST`, in the table's order): a haemoglobin falls and a creatinine rises after an operation, and a
# trend over the time alone drew them as a slow drift (the public operations table's haemoglobin drop across the
# operation 1.71 real, 0.83 on 40j's twin). Each level's number is fitted, beside its trend, a step at each event (one
# where the row's time stands at or after the person's event), within each person, by least squares; a step whose z
# reaches `GATE_Z` is kept (`steps`), its part taken off the scores before the person's share, noise and lag are read
# again; the twin adds it where its own row's time stands at or after its own person's event. With `EVENTS` off, no
# step, as before.
EVENTS = True
EVENTS_MOST = 4
EVENT_INSIDE_SHARE = 0.5
# ...and an event moves with its person on that scale: the spread of its values over the persons (between their
# quartiles) reaches `EVENT_SPREAD_LEAST` of a person's own span of times (the median over the persons). A column whose
# values all stand at one point of the axis -- an age, a weight or a blood loss read against seconds from the
# operation's day, inside every span only because the spans cross nought -- is a fixed point of the axis, never an
# event (the public operations table: the operation's start 0.003 and end 0.021 of a span; the age 0.00005, the blood
# loss 0.0006).
EVENT_SPREAD_LEAST = 0.002
# ...leaves a tenth of a person's rows on each side of it at the least (at the median over the persons: a stay's score
# of 15 read as its fifteenth minute leaves 4.5 % of a stay's rows before it), and moves with the person's own times:
# persons whose event comes later hold later rows (the rank correlation of a person's value with the median of its
# times reaches `EVENT_TRACKS_LEAST`: the operation's end 0.39, a discharge 0.54; an age, a stature, a weight, a
# hospital's number read against minutes 0.00 to 0.14).
EVENT_SIDE_LEAST = 0.1
EVENT_TRACKS_LEAST = 0.3
FACT_PERSONS_LEAST = 20
FACT_LEVELS_MOST = 8
FACT_TERMS_MOST = 8
FACTS_FITTED_LEAST = 50
# THE PERSON'S START (lane FIXE1, STATDIAG-1's class 5, after the public intensive-care table's first round). A test
# that drifts slowly over a stay -- a BUN read against its lag of 0.92 -- leaves the person's level almost no share: the
# lag-one series alone accounts for the stays' differences, so the facts' part was cut to what the level's share holds
# (an odds of death per standard deviation of the highest BUN of 0.36 for 0.49 real) and the levels drawn together
# reached no drifting test (a stay's BUN and creatinine 0.08 twin, 0.70 real; the one share of 0.001 also pushed every
# other correlation of the matrix toward none, 0.43 of itself, before it held a factor). The person's series starts
# where its person stands: the first reading of the lag-one series (a standard normal) is the facts' part beyond what
# the level holds (`start`, its share `start_share`, at most `START_SHARE_MOST`) plus the rest of a draw -- the series
# keeps its spread at every reading and its lag, and drifts from where the person starts. The numbers drawn together
# are drawn as a person's whole part of each (its level's draw and its start's), one draw a number at the correlations
# of the persons' means (`_shared_of`, read against what the level and the start give a person's mean: the start's
# part is the start times the mean of the lag's powers over the person's readings, `_reach`), split between the level
# and the start by their parts for the twin person's own number of readings with a second draw of the person's own
# (`_split`), so each number's level and start stay the independent standard normals the fit read. With `STARTS` off,
# as before.
STARTS = True
START_SHARE_MOST = 0.98
SHARED_MOST = 30
SHARED_PERSONS_LEAST = 30
SHARED_CORRELATION_MOST = 0.95
SHARED_SHRINK = 0.9
SHARED_TRIES = 40
_PIVOT = 1e-10


def _first_rows(owners: "list[int]", persons: int) -> "list[int]":
    """Each person's first row (-1 for a person no row names)."""
    out = [-1 for _person in range(persons)]
    for row in range(len(owners)):
        owner = owners[row]
        if owner >= 0 and out[owner] < 0:
            out[owner] = row
    return out


def _person_scores(values: "list[float | None]") -> "list[float]":
    """Each person's normal score among the persons holding a value (mid-ranks, `chain_walk.normal_score`); 0.0 where
    none. A fixed function of the values."""
    present = sorted((typing.cast(float, values[at]), at) for at in range(len(values)) if values[at] is not None)
    out = [0.0 for _value in values]
    count = len(present)
    start = 0
    while start < count:
        end = start
        while end + 1 < count and present[end + 1][0] == present[start][0]:
            end += 1
        score = chain_walk.normal_score((start + end + 1) / (2 * count))
        for at in range(start, end + 1):
            out[present[at][1]] = score
        start = end + 1
    return out


def _fact_spec(name: str, cells: "list[str]") -> "dict[str, object] | None":
    """One column of the persons' facts read from each person's cell (see `FACTS`): a number of three values or more,
    or a label (a number of two values among them) of its commonest levels `FACT_PERSONS_LEAST` persons hold (the
    first the baseline); None where it is neither."""
    present = [cell for cell in cells if cell]
    if not present:
        return None
    numbered: "dict[float, int]" = {}
    for cell in present:
        place = _position(cell)
        if place is not None:
            numbered[place] = 1
    if len(numbered) >= 3 and len([cell for cell in present if _position(cell) is not None]) >= NUMERIC_SHARE * len(present):
        return {"name": name, "kind": "number"}
    # ...a label, or a number of two values (a yes/no written 0 and 1), by its spellings.
    counted = _counts(cells)
    ranked = [cell for negative, cell in sorted((-counted[cell], cell) for cell in counted)
              if counted[cell] >= FACT_PERSONS_LEAST]
    levels = ranked[: FACT_LEVELS_MOST + 1]
    return {"name": name, "kind": "label", "levels": levels} if len(levels) >= 2 else None


def _fact_values(spec: "dict[str, object]", cells: "list[str]") -> "list[list[float]]":
    """Each person's terms of one fact (`_fact_spec`): a number's normal score, a label's indicators past its first
    level. ``cells`` holds each person's cell (bare)."""
    if _text(spec["kind"]) == "number":
        scores = _person_scores([_position(cell) if cell else None for cell in cells])
        return [[score] for score in scores]
    levels = [_text(level) for level in _list(spec["levels"])]
    return [[1.0 if cell == level else 0.0 for level in levels[1:]] for cell in cells]


def _facts_terms(specs: "list[dict[str, object]]", columns: "dict[str, list[str]]", owners: "list[int]",
                 persons: int) -> "list[list[float]]":
    """Each person's terms of every fact, in the order of ``specs``, read off each person's first row."""
    first = _first_rows(owners, persons)
    out: "list[list[float]]" = [[] for _person in range(persons)]
    for spec in specs:
        name = _text(spec["name"])
        if name not in columns:
            values = [[0.0 for _term in range(_fact_width(spec))] for _person in range(persons)]
        else:
            whole = columns[name]
            values = _fact_values(spec, [_bare(whole[first[person]]) if first[person] >= 0 else ""
                                         for person in range(persons)])
        for person in range(persons):
            out[person] += values[person]
    return out


def _fact_width(spec: "dict[str, object]") -> int:
    """How many terms a fact gives: one for a number, a label's levels but its first."""
    return 1 if _text(spec["kind"]) == "number" else len(_list(spec["levels"])) - 1


def _facts(columns: "dict[str, list[str]]", names: "list[str]", owners: "list[int]",
           persons: int) -> "tuple[list[dict[str, object]], list[list[float]]]":
    """The persons' facts (`FACTS`): the specs of the columns read so, and each person's terms."""
    first = _first_rows(owners, persons)
    specs: "list[dict[str, object]]" = []
    for name in names:
        spec = _fact_spec(name, [_bare(columns[name][first[person]]) if first[person] >= 0 else ""
                                 for person in range(persons)])
        if spec is not None and _fact_width(spec) > 0:
            specs += [spec]
    return specs, _facts_terms(specs, columns, owners, persons)


def _solved(matrix: "list[list[float]]", rhs: "list[float]") -> "list[float] | None":
    """The solution of a small symmetric system by Gaussian elimination with the largest pivot, in the order written;
    None where it is singular."""
    size = len(rhs)
    work = [[matrix[i][j] for j in range(size)] + [rhs[i]] for i in range(size)]
    for column in range(size):
        best = column
        for row in range(column + 1, size):
            if abs(work[row][column]) > abs(work[best][column]):
                best = row
        if abs(work[best][column]) <= _PIVOT:
            return None
        work[column], work[best] = work[best], work[column]
        for row in range(column + 1, size):
            factor = work[row][column] / work[column][column]
            for at in range(column, size + 1):
                work[row][at] = work[row][at] - factor * work[column][at]
    out = [0.0 for _at in range(size)]
    for row in range(size - 1, -1, -1):
        total = work[row][size]
        for at in range(row + 1, size):
            total = total - work[row][at] * out[at]
        out[row] = total / work[row][row]
    return out


def _least_squares(terms: "list[list[float]]", response: "list[float]",
                   chosen: "list[int]") -> "tuple[list[float], list[float]] | None":
    """The coefficients of ``chosen`` terms (each centred) on the centred response, and each one's standard error."""
    count = len(response)
    width = len(chosen)
    if count <= width + 2 or width == 0:
        return None
    mean_y = math.fsum(response) / count
    means = [math.fsum([terms[at][k] for at in range(count)]) / count for k in chosen]
    centred = [[terms[at][chosen[j]] - means[j] for j in range(width)] for at in range(count)]
    gram = [[math.fsum([row[i] * row[j] for row in centred]) for j in range(width)] for i in range(width)]
    rhs = [math.fsum([centred[at][i] * (response[at] - mean_y) for at in range(count)]) for i in range(width)]
    beta = _solved(gram, rhs)
    if beta is None:
        return None
    gaps = [response[at] - mean_y - math.fsum([centred[at][j] * beta[j] for j in range(width)]) for at in range(count)]
    residual = math.fsum([gap * gap for gap in gaps]) / (count - width - 1)
    errors: "list[float]" = []
    for j in range(width):
        unit = [1.0 if i == j else 0.0 for i in range(width)]
        column = _solved(gram, unit)
        errors += [math.sqrt(residual * column[j]) if column is not None and column[j] > 0.0 else 0.0]
    return beta, errors


def _person_means(z: "dict[int, float]", times: "list[float]", owners: "list[int]",
                  slope: float) -> "dict[int, float]":
    """Each person's mean score about the trend over the rows of one level's number."""
    sums: "dict[int, float]" = {}
    counts: "dict[int, int]" = {}
    for row in sorted(z):
        owner = owners[row]
        if owner < 0:
            continue
        sums[owner] = (sums[owner] if owner in sums else 0.0) + (z[row] - slope * times[row])
        counts[owner] = (counts[owner] if owner in counts else 0) + 1
    return {owner: sums[owner] / counts[owner] for owner in sorted(sums)}


def _reach(lag: float, size: int) -> float:
    """The mean of the lag's powers over a person's ``size`` readings (one, the lag, its square, ...): what a start of
    one adds to the person's mean score (`STARTS`). A fixed function of the lag and the count."""
    if size <= 0:
        return 0.0
    power = 1.0
    total = 0.0
    for _at in range(size):
        total = total + power
        power = power * lag
    return total / size


def _split(whole: float, apart: float, level_sd: float, start_sd: float) -> "tuple[float, float]":
    """A person's draws of one number's level and start (`STARTS`, `shared`): its whole draw ``whole`` (joined with
    the other numbers') and its own ``apart``, turned so the level's part (``level_sd`` times the first) plus the
    start's (``start_sd`` times the second) is the whole draw times their whole spread, the two still standard
    normals apart from each other."""
    total = level_sd * level_sd + start_sd * start_sd
    if total <= 0.0:
        return whole, apart
    spread = math.sqrt(total)
    return (level_sd * whole + start_sd * apart) / spread, (start_sd * whole - level_sd * apart) / spread


def _facts_fit(means: "dict[int, float]", features: "list[list[float]]",
               model: "dict[str, typing.Any]",
               sizes: "dict[int, int] | None" = None) -> "tuple[dict[str, object], dict[int, float]]":
    """A level's number's model with its persons' facts (`FACTS`) where any passes the gate, and each person's mean
    less the facts' part (for `_shared_of`). The person's share (or, for a level of one row a person, the noise) is
    lessened by the part the facts explain, their coefficients shrunk so it never passes the share it had; with
    ``sizes`` (each person's readings, `STARTS`) a lagged number's facts' part beyond its level's share moves to the
    start of the person's series (`start`, `start_share`), shrunk so it never passes what the start can hold."""
    persons = sorted(means)
    out: "dict[str, object]" = {key: model[key] for key in model}
    left = {person: means[person] for person in persons}
    if len(persons) < FACTS_FITTED_LEAST or not features or not features[0]:
        return out, left
    width = len(features[0])
    response = [means[person] for person in persons]
    terms = [features[person] for person in persons]
    count = len(persons)
    mean_y = math.fsum(response) / count
    spread_y = math.fsum([(value - mean_y) * (value - mean_y) for value in response])
    alone: "list[tuple[float, int]]" = []
    for k in range(width):
        column = [row[k] for row in terms]
        mean_x = math.fsum(column) / count
        sxx = math.fsum([(value - mean_x) * (value - mean_x) for value in column])
        if sxx <= 0.0 or spread_y <= 0.0:
            continue
        sxy = math.fsum([(column[at] - mean_x) * (response[at] - mean_y) for at in range(count)])
        corr = sxy / math.sqrt(sxx * spread_y)
        if abs(corr) * math.sqrt(count - 2) >= GATE_Z * math.sqrt(max(1e-12, 1.0 - corr * corr)):
            alone += [(-abs(corr), k)]
    chosen = [k for _strength, k in sorted(alone)][:FACT_TERMS_MOST]
    for _round in range(FACT_TERMS_MOST):
        if not chosen:
            return out, left
        fitted = _least_squares(terms, response, sorted(chosen))
        if fitted is None:
            return out, left
        beta, errors = fitted
        order = sorted(chosen)
        weak = [order[j] for j in range(len(order)) if errors[j] <= 0.0 or abs(beta[j]) < GATE_Z * errors[j]]
        if not weak:
            break
        chosen = [k for k in chosen if k not in weak]
    else:
        return out, left
    order = sorted(chosen)
    means_x = [math.fsum([row[k] for row in terms]) / count for k in order]
    part = [math.fsum([(terms[at][order[j]] - means_x[j]) * beta[j] for j in range(len(order))]) for at in range(count)]
    explained = math.fsum([value * value for value in part]) / count
    if explained <= 0.0:
        return out, left
    person = float(model["person"])
    lag = float(model["lag"]) if "lag" in model else 0.0
    if STARTS and sizes is not None and lag > 0.0 and explained > START_SHARE_MOST * person:
        # ...THE PERSON'S START (lane FIXE1): the level holds what its share allows (a part ``own`` of the facts' part,
        # the cross term of the two parts counted against the level), the start of the series the rest.
        noise = float(model["noise"])
        reach = math.fsum([_reach(lag, sizes[at] if at in sizes else 1) for at in persons]) / count
        level_room = START_SHARE_MOST * person
        start_room = START_SHARE_MOST * noise * reach * reach
        if level_room + start_room <= 0.0 or noise <= 0.0 or reach <= 0.0:
            return out, left
        if explained > level_room + start_room:
            scale = math.sqrt((level_room + start_room) / explained)
            beta = [value * scale for value in beta]
            part = [value * scale for value in part]
            explained = level_room + start_room
        own = 1.0 - math.sqrt(max(0.0, 1.0 - level_room / explained))
        out["person"] = max(0.0, person - level_room)
        if own > 0.0:
            out["facts"] = [[order[j], own * beta[j]] for j in range(len(order))]
        moved = (1.0 - own) / (math.sqrt(noise) * reach)
        out["start"] = [[order[j], moved * beta[j]] for j in range(len(order))]
        out["start_share"] = min(START_SHARE_MOST, (1.0 - own) * (1.0 - own) * explained / (noise * reach * reach))
        for at in range(count):
            left[persons[at]] = response[at] - mean_y - part[at]
        return out, left
    share = person if person > 0.0 else float(model["noise"])
    ceiling = 0.98 * share
    if explained > ceiling:
        scale = math.sqrt(ceiling / explained)
        beta = [value * scale for value in beta]
        part = [value * scale for value in part]
        explained = ceiling
    if float(model["person"]) > 0.0:
        out["person"] = float(model["person"]) - explained
    else:
        out["noise"] = max(1e-9, float(model["noise"]) - explained)
    out["facts"] = [[order[j], beta[j]] for j in range(len(order))]
    for at in range(count):
        left[persons[at]] = response[at] - mean_y - part[at]
    return out, left


def _cholesky(matrix: "list[list[float]]") -> "list[list[float]] | None":
    """The lower Cholesky factor of a symmetric matrix, in the order written; None where it is not positive."""
    size = len(matrix)
    lower = [[0.0 for _j in range(size)] for _i in range(size)]
    for i in range(size):
        for j in range(i + 1):
            total = matrix[i][j]
            for k in range(j):
                total = total - lower[i][k] * lower[j][k]
            if i == j:
                if total <= 1e-6:
                    return None
                lower[i][j] = math.sqrt(total)
            else:
                lower[i][j] = total / lower[j][j]
    return lower


def shared_factor(correlations: "list[float]", size: int) -> "list[list[float]] | None":
    """The Cholesky factor of the correlation matrix a zone's `shared` holds (its lower triangle, row by row)."""
    matrix = [[1.0 if i == j else 0.0 for j in range(size)] for i in range(size)]
    at = 0
    for i in range(1, size):
        for j in range(i):
            matrix[i][j] = correlations[at]
            matrix[j][i] = correlations[at]
            at += 1
    return _cholesky(matrix)


def _shared_of(members: "list[tuple[str, str, float, dict[int, float], float, dict[int, float]]]",
               ) -> "dict[str, object] | None":
    """The correlations of the persons' levels of several numbers (`FACTS`, `shared`): ``members`` holds each
    number's level, name, person's share, each person's mean less its trend and facts, the start's own share of the
    noise and each person's reach (`STARTS`: what a start of one adds to the person's mean). A covariance of two
    numbers' means is read against each person's whole parts of the two (level and start, at the person's own number
    of readings), which the twin draws at that correlation (`_split`). None where none passes."""
    size = len(members)
    if size < 2:
        return None
    correlations: "list[float]" = []
    found = False
    for i in range(1, size):
        for j in range(i):
            first, second = members[i][3], members[j][3]
            if len(first) > len(second):
                first, second = second, first
            both = [person for person in sorted(first) if person in second]
            value = 0.0
            if len(both) >= SHARED_PERSONS_LEAST:
                a = [members[i][3][person] for person in both]
                b = [members[j][3][person] for person in both]
                mean_a = math.fsum(a) / len(a)
                mean_b = math.fsum(b) / len(b)
                cov = math.fsum([(a[k] - mean_a) * (b[k] - mean_b) for k in range(len(a))]) / len(a)
                var_a = math.fsum([(x - mean_a) * (x - mean_a) for x in a]) / len(a)
                var_b = math.fsum([(x - mean_b) * (x - mean_b) for x in b]) / len(b)
                seen = cov / math.sqrt(var_a * var_b) if var_a > 0.0 and var_b > 0.0 else 0.0
                carried = math.sqrt(members[i][2] * members[j][2])
                if STARTS:
                    # ...each person's whole part of each number (level and start), at its own number of readings.
                    reach_i, reach_j = members[i][5], members[j][5]
                    wholes: "list[float]" = []
                    for person in both:
                        at_i = reach_i[person] if person in reach_i else 0.0
                        at_j = reach_j[person] if person in reach_j else 0.0
                        wholes += [math.sqrt((members[i][2] + members[i][4] * at_i * at_i)
                                             * (members[j][2] + members[j][4] * at_j * at_j))]
                    carried = math.fsum(wholes) / len(both)
                if (carried > 0.0 and abs(seen) * math.sqrt(len(both) - 2)
                        >= GATE_Z * math.sqrt(max(1e-12, 1.0 - seen * seen))):
                    value = cov / carried
                    value = max(-SHARED_CORRELATION_MOST, min(SHARED_CORRELATION_MOST, value))
                    found = True
            correlations += [value]
    if not found:
        return None
    for _try in range(SHARED_TRIES):
        if shared_factor(correlations, size) is not None:
            found_shared: "dict[str, object]" = {"members": [[member[0], member[1]] for member in members],
                                                 "correlations": correlations}
            if STARTS:
                found_shared["starts"] = 1
            return found_shared
        correlations = [value * SHARED_SHRINK for value in correlations]
    return None


def _ranked(values: "list[float]") -> "list[float]":
    """Each value's mid-rank among the values (ties one rank). A fixed function of the values."""
    order = sorted((values[at], at) for at in range(len(values)))
    out = [0.0 for _value in values]
    start = 0
    while start < len(order):
        end = start
        while end + 1 < len(order) and order[end + 1][0] == order[start][0]:
            end += 1
        for at in range(start, end + 1):
            out[order[at][1]] = (start + end) / 2.0
        start = end + 1
    return out


def _rank_agreement(first: "list[float]", second: "list[float]") -> float:
    """Spearman's rank correlation of two lists of one length (0.0 where either is constant)."""
    a, b = _ranked(first), _ranked(second)
    count = len(a)
    if count < 3:
        return 0.0
    mean_a, mean_b = math.fsum(a) / count, math.fsum(b) / count
    sab = math.fsum([(a[at] - mean_a) * (b[at] - mean_b) for at in range(count)])
    saa = math.fsum([(x - mean_a) * (x - mean_a) for x in a])
    sbb = math.fsum([(x - mean_b) * (x - mean_b) for x in b])
    return sab / math.sqrt(saa * sbb) if saa > 0.0 and sbb > 0.0 else 0.0


def _events_of(columns: "dict[str, list[str]]", names: "list[str]", raw: "list[float | None]", owners: "list[int]",
               persons: int) -> "tuple[list[str], list[list[float | None]]]":
    """The persons' events on the time column's own scale (`EVENTS`): of ``names`` (columns one value a person), those
    whose person's value (its first row's, read as a time) falls inside the person's own span of ``raw`` times -- a
    row before it and a row at or after it -- on `EVENT_INSIDE_SHARE` of the persons of two timed rows or more; whose
    values spread over the persons by `EVENT_SPREAD_LEAST` of a person's span or more; which leave at least
    `EVENT_SIDE_LEAST` of a person's rows on each side (at the median over the persons); and which move with the
    persons' own times (the rank correlation of a person's value with the median of its times reaches
    `EVENT_TRACKS_LEAST`). Their names and each person's values (None where a person writes none)."""
    first = _first_rows(owners, persons)
    timed_of: "list[list[float]]" = [[] for _person in range(persons)]
    for row in range(len(owners)):
        owner = owners[row]
        value = raw[row]
        if owner >= 0 and value is not None:
            timed_of[owner] += [value]
    several = [person for person in range(persons) if len(timed_of[person]) >= 2]
    found: "list[str]" = []
    marks: "list[list[float | None]]" = [[] for _person in range(persons)]
    if not several:
        return found, marks
    for person in several:
        timed_of[person] = sorted(timed_of[person])
    spans = sorted(timed_of[person][len(timed_of[person]) - 1] - timed_of[person][0] for person in several)
    span = spans[len(spans) // 2]
    middles = [timed_of[person][len(timed_of[person]) // 2] for person in range(persons)
               if len(timed_of[person]) >= 2]
    for name in names:
        if len(found) >= EVENTS_MOST or name not in columns:
            continue
        values = [time_value(columns[name][first[person]]) if first[person] >= 0 else None
                  for person in range(persons)]
        inside = 0
        shares: "list[float]" = []
        paired_marks: "list[float]" = []
        paired_middles: "list[float]" = []
        for at in range(len(several)):
            person = several[at]
            mark = values[person]
            times = timed_of[person]
            if mark is None:
                continue
            if times[0] < mark <= times[len(times) - 1]:
                inside += 1
            before = 0
            while before < len(times) and times[before] < mark:
                before += 1
            shares += [before / len(times)]
            paired_marks += [mark]
            paired_middles += [middles[at]]
        held = sorted(value for value in values if value is not None)
        spread = held[(3 * len(held)) // 4] - held[len(held) // 4] if held else 0.0
        side = sorted(shares)[len(shares) // 2] if shares else 0.0
        if (inside >= EVENT_INSIDE_SHARE * len(several) and spread > 0.0 and spread >= EVENT_SPREAD_LEAST * span
                and EVENT_SIDE_LEAST <= side <= 1.0 - EVENT_SIDE_LEAST
                and _rank_agreement(paired_marks, paired_middles) >= EVENT_TRACKS_LEAST):
            found += [name]
            for person in range(persons):
                marks[person] += [values[person]]
    return found, marks


def _steps_fit(z: "dict[int, float]", times: "list[float]", owners: "list[int]", order: "list[int]",
               raw: "list[float | None]", marks: "list[list[float | None]]") -> "tuple[dict[int, float], list[list[object]]] | None":
    """The steps of a level's number at its persons' events (`EVENTS`), fitted beside its trend within each person
    (least squares on each person's rows less their means, the trend's term with them), each kept where its z reaches
    `GATE_Z`: the scores with the kept steps taken off, and the steps (`[event, coefficient]`); None where none is."""
    events = len(marks[0]) if marks else 0
    if events == 0:
        return None

    def stepped(row: int, event: int) -> float:
        owner = owners[row]
        mark = marks[owner][event] if owner >= 0 else None
        value = raw[row]
        return 1.0 if mark is not None and value is not None and value >= mark else 0.0

    rows_of: "dict[int, list[int]]" = {}
    for row in order:
        if row in z and owners[row] >= 0:
            owner = owners[row]
            if owner not in rows_of:
                rows_of[owner] = []
            rows_of[owner] += [row]
    kept: "list[int]" = []
    total = 0
    for owner in sorted(rows_of):
        if len(rows_of[owner]) < 2:
            continue
        if total + len(rows_of[owner]) > FIT_ROWS:
            break
        kept += [owner]
        total += len(rows_of[owner])
    if total < FIT_ROWS_LEAST or len(kept) < FIT_PERSONS_LEAST:
        return None
    chosen = [event for event in range(events)]
    for _round in range(events + 1):
        if not chosen:
            return None
        width = 1 + len(chosen)
        gram = [[0.0 for _j in range(width)] for _i in range(width)]
        rhs = [0.0 for _i in range(width)]
        squares = 0.0
        count = 0
        for owner in kept:
            rows = rows_of[owner]
            terms = [[times[row]] + [stepped(row, event) for event in chosen] for row in rows]
            means = [math.fsum([term[j] for term in terms]) / len(rows) for j in range(width)]
            mean_z = math.fsum([z[row] for row in rows]) / len(rows)
            for at in range(len(rows)):
                centred = [terms[at][j] - means[j] for j in range(width)]
                gap = z[rows[at]] - mean_z
                for i in range(width):
                    rhs[i] += centred[i] * gap
                    for j in range(width):
                        gram[i][j] += centred[i] * centred[j]
                squares += gap * gap
                count += 1
        beta = _solved(gram, rhs)
        if beta is None:
            return None
        explained = math.fsum([beta[i] * rhs[i] for i in range(width)])
        freedom = count - len(kept) - width
        if freedom <= 0:
            return None
        noise = max(1e-12, (squares - explained) / freedom)
        weak: "list[int]" = []
        for k in range(1, width):
            unit = [1.0 if i == k else 0.0 for i in range(width)]
            column = _solved(gram, unit)
            error = math.sqrt(noise * column[k]) if column is not None and column[k] > 0.0 else 0.0
            if error <= 0.0 or abs(beta[k]) < GATE_Z * error:
                weak += [chosen[k - 1]]
        if not weak:
            steps: "list[list[object]]" = [[chosen[k - 1], beta[k]] for k in range(1, width)]
            out: "dict[int, float]" = {}
            for row in sorted(z):
                value = z[row]
                for k in range(1, width):
                    value = value - beta[k] * stepped(row, chosen[k - 1])
                out[row] = value
            return out, steps
        chosen = [event for event in chosen if event not in weak]
    return None


def _scale_label(labels: "dict[str, list[str]]", cells: "list[str]") -> str:
    """The label (2 to `SCALE_LABELS_MOST` spellings at the level) whose groups hold `SCALE_SHARE` of the number's spread on its logarithm."""
    best, best_share = "", SCALE_SHARE
    for name in sorted(labels):
        level_cells = labels[name]
        spellings = _counts(level_cells)
        if not 2 <= len(spellings) <= SCALE_LABELS_MOST:
            continue
        groups: "dict[str, list[float]]" = {}
        for at in range(len(cells)):
            value = _position(cells[at])
            if value is None:
                continue
            group = level_cells[at]
            if group not in groups:
                groups[group] = []
            groups[group] += [_log_size(value)]
        share = _between_share(groups)
        if share >= best_share:
            best, best_share = name, share
    return best


def _normal_scores(cells: "list[str]", groups: "list[str]") -> "dict[int, float]":
    """Each number cell's normal score at its mid-rank inside its group (atoms at their places)."""
    by: "dict[str, list[int]]" = {}
    for at in range(len(cells)):
        if _position(cells[at]) is None:
            continue
        if groups[at] not in by:
            by[groups[at]] = []
        by[groups[at]] += [at]
    out: "dict[int, float]" = {}
    for group in sorted(by):
        places = by[group]
        scores = inside_trajectories.mid_scores([typing.cast(float, _position(cells[at])) for at in places])
        for k in range(len(places)):
            out[places[k]] = scores[k]
    return out


def _number_entry(cells: "list[str]", groups: "list[str]", scale: str) -> "dict[str, object]":
    by: "dict[str, list[str]]" = {}
    states: "dict[str, dict[str, int]]" = {}
    for at in range(len(cells)):
        group = groups[at]
        if group not in by:
            by[group] = []
            states[group] = {}
        if _position(cells[at]) is not None:
            by[group] += [cells[at]]
        else:
            states[group][cells[at]] = (states[group][cells[at]] if cells[at] in states[group] else 0) + 1
    out: "dict[str, object]" = {}
    for group in sorted(by):
        out[group] = {"marginal": _marginal(by[group]),
                      "states": [[cell, states[group][cell]] for cell in sorted(states[group])]}
    return {"scale": scale, "groups": out}


def _interval_rule(flag: "list[str]", values: "list[float | None]", tuple_keys: "list[str]") -> "dict[str, object] | None":
    """A flag that is a function of intervals of a number inside each group of the row's other labels, as its cuts; None where it is not."""
    by: "dict[str, list[int]]" = {}
    for at in range(len(flag)):
        if tuple_keys[at] not in by:
            by[tuple_keys[at]] = []
        by[tuple_keys[at]] += [at]
    groups: "dict[str, object]" = {}
    covered = 0
    cut_count = 0
    for key in sorted(by):
        places = by[key]
        numbered = [(typing.cast(float, values[at]), flag[at]) for at in places if values[at] is not None]
        others = _counts([flag[at] for at in places if values[at] is None])
        numbered = sorted(numbered)
        cuts: "list[list[object]]" = []
        for at in range(1, len(numbered)):
            if numbered[at][1] != numbered[at - 1][1]:
                if numbered[at][0] == numbered[at - 1][0]:
                    return None
                cuts += [[(numbered[at][0] + numbered[at - 1][0]) / 2.0, numbered[at - 1][1]]]
        if len(cuts) > CUTS_MOST:
            return None
        covered += len(numbered)
        cut_count += len(cuts)
        groups[key] = {"cuts": cuts, "last": numbered[len(numbered) - 1][1] if numbered else "",
                       "other": _commonest(others)[0] if others else ""}
    if covered == 0 or cut_count == 0:
        return None
    return groups


def _labels_written(entry: "dict[str, typing.Any]", labels: "dict[str, list[str]]", rows: int) -> None:
    """Write a level's label columns, each one's cells on the level's ``rows``: joined in one table of the different sets of
    a row's cells, or, past `TUPLES_MOST` sets, each column apart. Changes ``entry`` in place."""
    names = sorted(labels)
    parts_of: "dict[str, list[str]]" = {}
    joined_rows: "list[str]" = []
    for at in range(rows):
        parts = [labels[name][at] for name in names]
        joined = _joined(parts)
        parts_of[joined] = parts
        joined_rows += [joined]
    tuples = _counts(joined_rows)
    entry["labels"] = names
    if len(tuples) <= TUPLES_MOST:
        entry["tuples"] = [[parts_of[joined], tuples[joined]] for joined in sorted(tuples)]
        return
    apart: "dict[str, object]" = {}
    for name in names:
        counted = _counts(labels[name])
        apart[name] = [[cell, counted[cell]] for cell in sorted(counted)]
    entry["apart"] = apart


def _level_entry(columns: "dict[str, list[str]]", rows: "list[int]", content: "list[str]", owners: "list[int]",
                 times: "list[float]", tops: "dict[str, int]", level_tops: "dict[str, int]",
                 features: "list[list[float]] | None" = None,
                 collected: "dict[str, tuple[float, dict[int, float], float, dict[int, float]]] | None" = None,
                 raw: "list[float | None] | None" = None,
                 marks: "list[list[float | None]] | None" = None) -> "dict[str, object]":
    """One key level's rules inside a row, marginals and trajectories (see the module's account); with ``features``
    (lane FIXE1, `FACTS`) each number's model ties its person's level (and, `STARTS`, the start of its series) to the
    persons' facts, and ``collected`` gains each number's person share, its persons' means less trend and facts, the
    start's own share of the noise and each person's reach (`_shared_of`); with ``raw`` and
    ``marks`` (each row's time as written, each person's events: `EVENTS`) each number's course steps at them."""
    labels: "dict[str, list[str]]" = {}
    numbers: "dict[str, list[str]]" = {}
    pairs: "dict[str, list[str]]" = {}
    kept_columns: "list[str]" = []
    for name in content:
        cells = [_bare(columns[name][row]) for row in rows]
        present = [cell for cell in cells if cell]
        paired = 0
        numeric = 0
        distinct: "dict[float, int]" = {}
        for cell in present:
            if pair_of(cell) is not None:
                paired += 1
            place = _position(cell)
            if place is not None:
                numeric += 1
                distinct[place] = 1
        if present and paired >= PAIR_SHARE * len(present):
            pairs[name] = cells
        elif present and numeric >= NUMERIC_SHARE * len(present) and len(distinct) >= 3:
            numbers[name] = cells
        elif len(_counts(cells)) <= LABELS_MOST:
            labels[name] = cells
        else:
            kept_columns += [name]
    entry: "dict[str, object]" = {"rows": len(rows), "kept": "", "kept_columns": kept_columns}
    intervals: "dict[str, object]" = {}
    for flag_name in sorted(labels):
        flag = labels[flag_name]
        if not 2 <= len(_counts(flag)) <= 3:
            continue
        others = [name for name in sorted(labels) if name != flag_name and name not in intervals]
        tuple_keys = [_joined([labels[name][at] for name in others]) for at in range(len(rows))]
        for number_name in sorted(numbers):
            if _scale_label({flag_name: flag}, numbers[number_name]):
                continue
            values = [plain_number(cell) for cell in numbers[number_name]]
            rule = _interval_rule(flag, values, tuple_keys)
            if rule is not None:
                intervals[flag_name] = {"of": number_name, "by": others, "groups": rule}
                break
    tuple_names = [name for name in sorted(labels) if name not in intervals]
    _labels_written(entry, {name: labels[name] for name in tuple_names}, len(rows))
    entry["intervals"] = intervals
    number_entries: "dict[str, object]" = {}
    order = [row for _time, row in sorted((times[rows[at]], rows[at]) for at in range(len(rows)))]
    for name in sorted(numbers):
        cells = numbers[name]
        scale = _scale_label(labels, cells)
        groups = labels[scale] if scale else ["" for _cell in cells]
        built = _number_entry(cells, groups, scale)
        scores = _normal_scores(cells, groups)
        z = {rows[at]: scores[at] for at in scores}
        model: "dict[str, typing.Any]" = _model(z, times, owners, order)
        if raw is not None and marks:
            # ...A STEP AT THE PERSON'S EVENT (lane FIXE1): fitted beside the trend, its part taken off the scores.
            stepped = _steps_fit(z, times, owners, order, raw, marks)
            if stepped is not None:
                z = stepped[0]
                again = _model(z, times, owners, order)
                refitted: "dict[str, typing.Any]" = {}
                for key in again:
                    refitted[key] = again[key]
                refitted["steps"] = stepped[1]
                model = refitted
        if features or collected is not None:
            # ...THE PERSON'S FACTS (lane FIXE1): the level of the person tied to its facts, past the gate; and its
            # persons' means less trend and facts gathered for the levels' correlations.
            sizes: "dict[int, int]" = {}
            for row in sorted(z):
                if owners[row] >= 0:
                    sizes[owners[row]] = (sizes[owners[row]] if owners[row] in sizes else 0) + 1
            fitted, left = _facts_fit(_person_means(z, times, owners, model["slope"]), features or [], model,
                                      sizes if STARTS else None)
            built["model"] = fitted
            kept_share = float(typing.cast(float, fitted["person"]))
            start_share = float(typing.cast(float, fitted["start_share"])) if "start_share" in fitted else 0.0
            # ...the start's own share of the noise and each person's reach (`STARTS`), for the levels together.
            start_left = float(typing.cast(float, fitted["noise"])) * (1.0 - start_share) if STARTS else 0.0
            lag = float(typing.cast(float, fitted["lag"]))
            reach = {owner: _reach(lag, sizes[owner]) for owner in sorted(sizes)} if STARTS else {}
            if collected is not None and (kept_share > 0.0 or start_left > 0.0):
                collected[name] = (kept_share, left, start_left, reach)
        else:
            built["model"] = model
        built["cap"] = TOP_CODE if (name in tops or name in level_tops) else 0
        number_entries[name] = built
    entry["numbers"] = number_entries
    pair_entries: "dict[str, object]" = {}
    for name in sorted(pairs):
        cells = pairs[name]
        firsts: "list[str]" = []
        seconds: "list[str]" = []
        for cell in cells:
            found = pair_of(cell)
            firsts += [found[0] if found is not None else cell]
            seconds += [found[1] if found is not None else ""]
        scale = _scale_label(labels, firsts)
        groups = labels[scale] if scale else ["" for _cell in cells]
        first_entry = _number_entry(firsts, groups, scale)
        second_entry = _number_entry(seconds, groups, scale)
        first_scores = _normal_scores(firsts, groups)
        second_scores = _normal_scores(seconds, groups)
        shared = [at for at in sorted(first_scores) if at in second_scores]
        corr = 0.0
        if len(shared) >= 3:
            a = [first_scores[at] for at in shared]
            b = [second_scores[at] for at in shared]
            mean_a = math.fsum(a) / len(a)
            mean_b = math.fsum(b) / len(b)
            sab = math.fsum([(a[k] - mean_a) * (b[k] - mean_b) for k in range(len(a))])
            saa = math.fsum([(x - mean_a) * (x - mean_a) for x in a])
            sbb = math.fsum([(x - mean_b) * (x - mean_b) for x in b])
            corr = sab / math.sqrt(saa * sbb) if saa > 0.0 and sbb > 0.0 else 0.0
        z = {rows[at]: first_scores[at] for at in first_scores}
        pair_entries[name] = {"first": first_entry, "second": second_entry, "corr": max(-0.999, min(0.999, corr)),
                              "agreement": _agreement_of(cells),
                              "model": _model(z, times, owners, order),
                              "cap": TOP_CODE if (name in tops or name in level_tops) else 0}
    entry["pairs"] = pair_entries
    return entry


# WHAT FEW PATIENTS HOLD TOGETHER IS TAKEN APART (plan P4-D783). A level's joint table held each different set of its
# rows' label cells with how many rows hold it: at most `TUPLES_MOST` sets, and no word of how many PEOPLE hold one. The
# twin deals its rows toward those sets, which is right where they go with the item -- a medicine, its unit, its route.
# Where the columns beside the item have little to do with one another and many values each (a room, a monitor, a bed),
# nearly every set is one row of one patient, and the twin held it whole. Measured on an invented table of 2,000 patients
# of ten rows, five such columns: 1,858 of 10,000 twin rows held a set that one real patient alone has, where the rows of
# the other real patients do on 6; version 0.1.0 the same.
#
# THE RULE. A set stays whole where `ENTRY_PEOPLE` people or more hold it, each patient counted once however numbered. Of
# every other set the largest part stays that so many people hold together (`_part_held`: what the item itself fixes
# before the rest, then what most people hold, never a draw of chance). Each cell outside it goes to another row of the
# item when the record is written, so every column keeps its count of each spelling at that level: it changes places
# with a row drawn at random among those whose cell in the same column goes too and stays beside the same (`_exchanged`),
# beside the largest part of what stays that so many people hold with it, or beside nothing. Cells that enough people hold
# together go as one. Rows of other sets join the draw only as far as it takes for `ENTRY_PEOPLE` people or more and for no
# set few people hold to stand on more than half of its rows: drawn among one patient's own rows, his cells would come
# back to each other; taken from rows many people hold alike, they take away what those hold. (Mixed whole, every cell of
# such a set, a rare cell in one column took the other cells of its row out of what many patients hold: the share of one
# antibiotic given in grams, 4.5 in 100 in a public table, fell from 3.5 to 2.7 in its twins.)
#
# ONE CELL TELLS ANOTHER (`_tells`): a code and its name, a room and its ward are one fact and not two, so they stay
# together however few hold them -- where the whole table shows it, on `TELLS_PEOPLE` people or more, and where every row
# of that code says that name. They go as one, or a room changes places inside its ward where the ward stays. A room and a
# nurse that tell one ward are not one fact: each changes places inside the ward first (`_planned`), over as few rows as
# hold that ward at the item.
#
# AN ITEM FEW PEOPLE HAVE. On the one row of a medicine ordered once, every column looks as if it went with the medicine,
# the ward and the reason too. Of an item fewer than `ENTRY_PEOPLE` people have, the level keeps only the columns the
# item itself fixes on the items many people have (`_items_own`: a unit, a printed range); the others keep the cells the
# description's twin wrote. A zone of version 0.1.0 counted rows and nobody's people: every level of it is read so
# (`_uncounted`), and the twin's report says of each column left out what to do (`left_out`).
#
# A FLAG'S RULE held a group for each set of its row's other labels, with no limit on their number: on a set of one row,
# that row's set and its real flag. It is read by as few labels as it stands by, and no group of few people is kept
# (`_rules_of_many`).
ENTRY_PEOPLE = parsing.DEFAULT_SMALL_CELL_FLOOR
TELLS_PEOPLE = 30
TELLS_SHARE = 0.95
TELLS_ENTRIES = 20000
# At most so many parts of a row's cells are looked at one by one for the largest that enough people hold (`_part_held`),
# and none at an item where more columns than that move.
PARTS_MOST = 64
PART_COLUMNS_MOST = 10
# The cells of an item change places row by row; past so many rows to be taken apart in blocks, at least so many of them,
# so that the record keeps no more different sets than a few thousand a column.
BLOCKS_LEAST = 1000
COUNTED = "people"
LEFT_OUT = "left_out"
# A CODE KEEPS ITS OWN NAME (plan P4-D788), in two ways that a real table breaks.
#
# A NAME LEFT BLANK SAYS NOTHING. The step above read a blank as another name: once more than about 5 names in 100 were
# left blank no column told another any more, and a code with one blank name said nothing, so the rarer codes lost their
# names (names blank on 10 rows in 100: right on 72 of 100 rows of the rarer codes, version 0.1.0 all). A row on which one
# alone of the two is blank is read for neither (`_tells`), and what a code says is what stands beside it wherever the name
# is filled (`_says`). Where a blank means something, a kind of isolation filled for few patients beside their room, it
# must not tie the one filled cell to the room: of a cell that stands beside a blank too, two people or more must show it.
# And a name that one ward alone asks for tells that ward though no patient shows it beside another (`_tells`): beside codes
# that are the items themselves 79 to 86 such names in 100 stood in their ward, in version 0.1.0 92, now all.
#
# PAST `TUPLES_MOST` SETS a level wrote each label column alone, and the twin dealt each alone. Measured on invented
# tables: of results with a room and a monitor, a specimen's code stood beside its own name on 6 to 11 rows in 100,
# version 0.1.0 the same; of readings where code and name go with the rarer items, on 15 to 29 in 100 of 4 tables in 8 and
# on all in the others, which 4 being the chance by which a room comes near `MOVED_SHARE`. Of such a level's columns those
# of which one only repeats another are written joined now, `TOGETHER`: their names, the one that says the others first,
# and their different sets. The other columns stand alone as before, a room and a monitor among them.
#
# WHAT REPEATS ANOTHER. Over the whole table the first tells the second (`_tells`), which counts the people behind each
# cell and leaves out a cell that one person alone holds; and on the level's own rows (`_only_repeats`), of those on which
# both are filled, `REPEATS_ROWS` hold the second cell that stands beside their first oftenest, or as nearly as many as
# chance allows where all such levels together do; and half or more hold a first cell that two people show. So a few
# mistyped cells do not part a code from its name, and two columns that go together on 98 rows in 100 stay apart. One
# direction is enough: many codes may share one name. A column with a cell of its own on nearly every row (an order's
# number) stands beside one cell of every other column and shows nothing; a column that is nearly the same everywhere is
# told by none, for its commonest cell says as much.
#
# WHAT GOES IN WITH THEM. The column that says the others leads, and of these as many are written with it as leave the sets
# `TUPLES_MOST` or fewer, as at any other level. Past them a column joins only while, on `REPEATS_ROWS` of the rows, one of
# the filled cells says all the others: names asked in one ward alone say that ward, but on the rows of the other wards,
# where the name is blank, nothing says the ward, and each code would stand there in the wards of its own patients.
#
# WHAT FEW PEOPLE HOLD THERE is taken apart as at every other level (`_taken_apart`): a code and what it says are one fact
# however few hold them, and a cell that goes against it (the name of another code) changes places. So each such row makes
# two or three on which the name is not the code's own (30 of them 76), one or two rows in 100 at the most.
TOGETHER = "together"
REPEATS_ROWS = 0.995


@dataclasses.dataclass
class _Table:
    """One level's joint table while the zone is built (plan P4-D783): ``names`` its label columns, ``parts`` each
    different set of their cells, ``rows`` the rows that hold it and ``people`` whose they are, each person once."""

    names: "list[str]"
    parts: "list[list[str]]"
    rows: "list[int]"
    people: "list[list[int]]"


@dataclasses.dataclass
class _Told:
    """Which columns tell which others over the whole table (``laws``: first, then second), for a pair of columns looked
    up what each cell of the first says of the second on every one of its rows (``said``), and each row's person (``whose``,
    -1 for none)."""

    laws: "dict[str, dict[str, bool]]"
    said: "dict[str, dict[str, str]]"
    whose: "list[int]"


def _table_of(columns: "dict[str, list[str]]", names: "list[str]", rows: "list[int]", whose: "list[int]") -> _Table:
    """The joint table of the columns ``names`` on a level's rows, in the order of the joined cells; a row whose person
    is unknown (-1) counts as a row and as nobody. Linear in the rows. Raises nothing."""
    counts: "dict[str, int]" = {}
    parts_of: "dict[str, list[str]]" = {}
    held: "dict[str, dict[int, bool]]" = {}
    for row in rows:
        parts = [_bare(columns[name][row]) for name in names]
        joined = _joined(parts)
        if joined not in parts_of:
            parts_of[joined] = parts
            counts[joined] = 0
            held[joined] = {}
        counts[joined] += 1
        if whose[row] >= 0:
            held[joined][whose[row]] = True
    order = sorted(parts_of)
    return _Table(names, [parts_of[joined] for joined in order], [counts[joined] for joined in order],
                  [sorted(held[joined]) for joined in order])


def _seen_too(seen: "dict[int, bool]", people: "list[int]") -> None:
    """Add ``people`` to those ``seen``, until `ENTRY_PEOPLE` are. Changes ``seen`` in place."""
    for person in people:
        if len(seen) >= ENTRY_PEOPLE:
            break
        seen[person] = True


def _moving(table: _Table) -> "list[int]":
    """The places of a table's columns that hold two different cells or more."""
    out: "list[int]" = []
    for place in range(len(table.names)):
        for parts in table.parts:
            if parts[place] != table.parts[0][place]:
                out += [place]
                break
    return out


def _tells(tables: "list[_Table]") -> "dict[str, dict[str, bool]]":
    """The label columns one of which tells the other: {first: {second: True}}.

    Read on the first `TELLS_ENTRIES` sets of the levels, the levels pooled:
    knowing the first column's cell takes away `TELLS_SHARE` or more of the
    people whose second cell is not simply the commonest one, and
    `TELLS_PEOPLE` people or more are such, each counted once, on however many
    cells he shows it. A cell of the first that one person alone holds shows
    nothing and is left out, and so is a set in which one alone of the two is
    blank. A COLUMN FILLED ONLY BESIDE ONE CELL OF ANOTHER tells it too: a name
    asked in one ward alone stands beside no other ward, and nobody is counted
    who shows one. There as many people are taken to be such as would be, did
    the filled cells stand beside the second column's as all its rows do.
    A fixed function of the tables; at most a pass over those sets a pair of
    columns, most pairs settled by the first of them; raises nothing.
    """
    beside: "dict[str, dict[str, bool]]" = {}
    read: "list[tuple[_Table, dict[str, int], int]]" = []
    left = TELLS_ENTRIES
    for table in tables:
        moving = _moving(table)
        if len(moving) < 2 or left <= 0:
            continue
        place_of = {table.names[place]: place for place in moving}
        size = min(left, len(table.parts))
        left -= size
        read += [(table, place_of, size)]
        for first in place_of:
            if first not in beside:
                beside[first] = {}
            for second in place_of:
                if second != first:
                    beside[first][second] = True
    # The most rows on which a column can be told of anything: those that hold another cell than its commonest.
    unusual: "dict[str, int]" = {}
    for name in beside:
        cells: "dict[str, int]" = {}
        for table, place_of, size in read:
            if name in place_of:
                for entry in range(size):
                    cell = table.parts[entry][place_of[name]]
                    cells[cell] = (cells[cell] if cell in cells else 0) + table.rows[entry]
        unusual[name] = sum(cells[cell] for cell in cells) - _commonest(cells)[1]
    out: "dict[str, dict[str, bool]]" = {}
    for first in sorted(beside):
        for second in sorted(beside[first]):
            # ...the rows first, for they are quick to count, and only until they say no: most pairs of columns end at
            # the first tables, since a row on which the one does not tell the other is never taken back by a later one.
            rows_of: "dict[str, dict[str, int]]" = {}
            most_of: "dict[str, int]" = {}
            unsaid: "dict[str, int]" = {}
            wrong = 0
            for table, place_of, size in read:
                if first not in place_of or second not in place_of:
                    continue
                if wrong > (1.0 - TELLS_SHARE) * unusual[second]:
                    break
                one, other = place_of[first], place_of[second]
                for entry in range(size):
                    cell, said, more = table.parts[entry][one], table.parts[entry][other], table.rows[entry]
                    if (not cell) != (not said):
                        if said:
                            unsaid[said] = (unsaid[said] if said in unsaid else 0) + more
                        continue
                    if cell not in rows_of:
                        rows_of[cell] = {}
                        most_of[cell] = 0
                    now = (rows_of[cell][said] if said in rows_of[cell] else 0) + more
                    rows_of[cell][said] = now
                    wrong += more - max(0, now - most_of[cell])
                    most_of[cell] = max(most_of[cell], now)
            whole: "dict[str, int]" = {}
            for cell in rows_of:
                for said in rows_of[cell]:
                    whole[said] = (whole[said] if said in whole else 0) + rows_of[cell][said]
            usual, usual_rows = _commonest(whole)
            # ...of the rows on which the first is filled, those that would hold another cell than the second's commonest.
            others = 0.0
            if unsaid:
                every_ = {said: (whole[said] if said in whole else 0) + (unsaid[said] if said in unsaid else 0)
                          for said in {**whole, **unsaid} if said}
                others = 1.0 - _commonest(every_)[1] / sum(every_[said] for said in every_)
            filled = sum(rows_of[cell][said] for cell in rows_of if cell for said in rows_of[cell])
            if wrong > (1.0 - TELLS_SHARE) * max(sum(whole[said] for said in whole) - usual_rows, others * filled):
                continue
            people_of: "dict[str, dict[str, dict[int, bool]]]" = {}
            for table, place_of, size in read:
                if first not in place_of or second not in place_of:
                    continue
                one, other = place_of[first], place_of[second]
                for entry in range(size):
                    cell, said = table.parts[entry][one], table.parts[entry][other]
                    if (not cell) != (not said):
                        continue
                    if cell not in people_of:
                        people_of[cell] = {}
                    if said not in people_of[cell]:
                        people_of[cell][said] = {}
                    for person in table.people[entry]:
                        people_of[cell][said][person] = True
            missed = 0
            otherwise = 0
            # ...each person once, on however many cells he shows it.
            shown: "dict[int, bool]" = {}
            holding: "dict[int, bool]" = {}
            held = 0
            for cell in people_of:
                anyone: "dict[int, bool]" = {}
                counted = {said: len(people_of[cell][said]) for said in people_of[cell]}
                for said in people_of[cell]:
                    for person in people_of[cell][said]:
                        anyone[person] = True
                        if len(anyone) > 1:
                            break
                if len(anyone) < 2:
                    continue
                every = sum(counted[said] for said in counted)
                missed += every - max(counted[said] for said in counted)
                otherwise += every - (counted[usual] if usual in counted else 0)
                for said in people_of[cell]:
                    for person in people_of[cell][said] if said != usual and len(shown) < TELLS_PEOPLE else []:
                        shown[person] = True
                    for person in people_of[cell][said] if cell and unsaid else []:
                        holding[person] = True
                held += every if cell else 0
            if max(float(len(shown)), others * len(holding)) >= TELLS_PEOPLE and missed <= (
                    1.0 - TELLS_SHARE) * max(float(otherwise), others * held):
                if first not in out:
                    out[first] = {}
                out[first][second] = True
    return out


def _filled_beside(first: "list[str]", second: "list[str]", whose: "list[int]",
            ) -> "tuple[dict[str, dict[str, int]], dict[str, bool], dict[str, bool]]":
    """What stands beside each cell of one column in another, row by row: its filled cells with the rows that hold each
    ({} where none is); the cells that two people or more show beside a filled one; and those that stand beside a blank.
    ``whose``: each row's person, -1 for none, who is nobody. One pass. Raises nothing."""
    filled: "dict[str, dict[str, int]]" = {}
    holder: "dict[str, int]" = {}
    shared: "dict[str, bool]" = {}
    silent: "dict[str, bool]" = {}
    for cell, said, person in zip(first, second, whose):
        if cell not in filled:
            filled[cell] = {}
        if not said:
            silent[cell] = True
            continue
        filled[cell][said] = (filled[cell][said] if said in filled[cell] else 0) + 1
        if person >= 0:
            if cell not in holder:
                holder[cell] = person
            if holder[cell] != person:
                shared[cell] = True
    return filled, shared, silent


def _says(columns: "dict[str, list[str]]", told: _Told, first: str, second: str) -> "dict[str, str]":
    """What each cell of ``first`` says of ``second``: the one filled cell that stands beside it wherever ``second`` is filled,
    or a blank where it nowhere is. A cell beside which two filled ones stand says nothing, nor does one that stands beside a
    blank too and that one person alone shows beside a filled one; {} where the one column does not tell the other
    (`_tells`). Read off the rows once a pair of columns."""
    if first not in told.laws or second not in told.laws[first]:
        return {}
    pair = first + _SEP + second
    if pair not in told.said:
        filled, shared, silent = _filled_beside([_bare(cell) for cell in columns[first]], [_bare(cell) for cell in columns[second]],
                                         told.whose)
        told.said[pair] = {cell: _commonest(filled[cell])[0] if cell else "" for cell in filled
                           if not cell or not filled[cell] or (len(filled[cell]) == 1 and (cell not in silent or cell in shared))}
    return told.said[pair]


def _says_so(says: "dict[str, str]", cell: str, beside: str) -> bool:
    """Whether a row holds beside a cell what the cell says, or a blank: a code is a code where its name was left out."""
    return cell in says and (not beside or says[cell] == beside)


@dataclasses.dataclass
class _Sets:
    """The different sets of cells of a level's joint table, each a bit of one number: ``alike`` holds by a column's
    place and a cell the sets with that cell there, ``every`` all of them, ``many`` those `ENTRY_PEOPLE` people or more
    hold and ``lone`` those that somebody holds who holds no other; ``enough`` and ``people`` keep what was read of some
    sets together, ``ways`` the choices of cells left out."""

    table: _Table
    alike: "dict[int, dict[str, int]]"
    every: int
    many: int
    lone: int
    enough: "dict[int, bool]"
    people: "dict[int, int]"
    ways: "dict[tuple[int, int], list[list[int]]]"


def _sets_of(table: _Table, places: "list[int]") -> _Sets:
    """The sets of a level's joint table as `_Sets` holds them, by the cells at ``places``. Raises nothing."""
    out = _Sets(table, {place: {} for place in places}, (1 << len(table.parts)) - 1, 0, 0, {}, {}, {})
    times: "dict[int, int]" = {}
    for people in table.people:
        for person in people:
            times[person] = (times[person] if person in times else 0) + 1
    for entry in range(len(table.parts)):
        for place in places:
            cell = table.parts[entry][place]
            out.alike[place][cell] = (out.alike[place][cell] if cell in out.alike[place] else 0) | (1 << entry)
        if len(table.people[entry]) >= ENTRY_PEOPLE:
            out.many |= 1 << entry
        for person in table.people[entry]:
            if times[person] == 1:
                out.lone |= 1 << entry
                break
    return out


def _entries(bits: int) -> "list[int]":
    """The sets whose bits are in ``bits``, in their order."""
    out: "list[int]" = []
    entry = -1
    for before in format(bits, "b")[::-1].split("1")[:-1]:
        entry += len(before) + 1
        out += [entry]
    return out


def _holding(sets: _Sets, cells: "list[str]", places: "list[int]") -> int:
    """The sets that hold these cells at ``places``, all of them, as bits."""
    bits = sets.every
    for place in places:
        bits &= sets.alike[place][cells[place]]
    return bits


def _enough(sets: _Sets, bits: int) -> bool:
    """Whether `ENTRY_PEOPLE` people or more hold the sets of these bits, each person once. Raises nothing."""
    if bits & sets.many:
        return True
    if bits not in sets.enough:
        if format(bits & sets.lone, "b").count("1") >= ENTRY_PEOPLE:
            sets.enough[bits] = True
            return True
        seen: "dict[int, bool]" = {}
        entry = -1
        for before in format(bits, "b")[::-1].split("1")[:-1]:
            entry += len(before) + 1
            for person in sets.table.people[entry]:
                seen[person] = True
            if len(seen) >= ENTRY_PEOPLE:
                break
        sets.enough[bits] = len(seen) >= ENTRY_PEOPLE
    return sets.enough[bits]


def _patients(sets: _Sets, bits: int) -> int:
    """How many people hold the sets of these bits, a person once in each set. Raises nothing."""
    if bits not in sets.people:
        sets.people[bits] = sum(len(sets.table.people[entry]) for entry in _entries(bits))
    return sets.people[bits]


def _ways_to_leave_out(sets: _Sets, size: int, some: int) -> "list[list[int]]":
    """Every choice of ``some`` places among ``size``, in order; [] where there are more than `PARTS_MOST`."""
    if (size, some) not in sets.ways:
        ways: "list[list[int]]" = [[]]
        for _step in range(some):
            ways = [way + [at] for way in ways for at in range(way[-1] + 1 if way else 0, size)]
        sets.ways[(size, some)] = ways if len(ways) <= PARTS_MOST else []
    return sets.ways[(size, some)]


def _part_held(sets: _Sets, cells: "list[str]", places: "list[int]", fixed: "dict[int, bool]", beside: int) -> "list[int]":
    """The largest part of a row's cells at ``places`` that `ENTRY_PEOPLE` people or more hold together, counting only the
    sets of the bits ``beside``; its places in order, [] where so many people hold none of the cells.

    A cell that fewer hold is in no such part. Of the others none is left out,
    then every one by itself, every two and so on, until such a part is
    found, as long as no more than `PARTS_MOST` parts are looked at: up to
    six cells that is every part there is, and with ten of them two are left
    out at most. Of parts equally large the one stands that keeps the most
    cells the item itself fixes (``fixed``), then the one most people hold,
    then the one that keeps the earlier columns.

    PAST THAT LIMIT, and at a level where more than `PART_COLUMNS_MOST`
    columns move, the part is grown: the cells the item fixes first, then the
    others, those most people hold first, each taken in where enough people
    hold it with those already in. No cell could then join it, though another
    part may be larger. A fixed function of the counts. Raises nothing.
    """
    order = [place for place in places if place in fixed] + [place for place in places if place not in fixed]
    looked = PARTS_MOST if len(sets.alike) > PART_COLUMNS_MOST else 0
    if not looked:
        order = [place for place in order if _enough(sets, beside & sets.alike[place][cells[place]])]
    held = [sets.alike[place][cells[place]] for place in order]
    size = len(order)
    before, after = [beside], [beside for _at in range(size + 1)]
    for at in range(size if not looked else 0):
        before += [before[at] & held[at]]
        after[size - 1 - at] = after[size - at] & held[size - 1 - at]
    for some in range(size if not looked else 0):
        ways = _ways_to_leave_out(sets, size, some)
        looked += len(ways)
        if not ways or looked > PARTS_MOST:
            break
        best: "list[int]" = []
        most = (-1, -1)
        for way in ways:
            part = before[way[0]] & after[way[-1] + 1] if way else before[size]
            for step in range(1, len(way)):
                for at in range(way[step - 1] + 1, way[step]):
                    part &= held[at]
            if _enough(sets, part):
                kept = [order[at] for at in range(size) if at not in way]
                rank = (sum(1 for place in kept if place in fixed), _patients(sets, part))
                if rank >= most:
                    best, most = kept, rank
        if best:
            return sorted(best)
    grown: "list[int]" = []
    part = beside
    for _fixed, _people, at in sorted((0 if order[at] in fixed else 1, -_patients(sets, held[at]), at) for at in range(size)):
        if _enough(sets, part & held[at]):
            part &= held[at]
            grown += [order[at]]
    return sorted(grown)


def _said_twice(table: _Table, columns: "dict[str, list[str]]", told: _Told, moving: "list[int]") -> "dict[int, list[int]]":
    """The moving columns of a table but those that only say one of them over again, each with these: a code and its
    name, where at this level every cell of either tells the other's. Raises nothing."""
    out: "dict[int, list[int]]" = {}
    for place in moving:
        of = -1
        for first in out:
            says = _says(columns, told, table.names[first], table.names[place])
            said = _says(columns, told, table.names[place], table.names[first])
            if says and said and all(parts[first] in says and says[parts[first]] == parts[place] and parts[place] in said
                                     and said[parts[place]] == parts[first] for parts in table.parts):
                of = first
                break
        if of >= 0:
            out[of] += [place]
        else:
            out[place] = []
    return out


@dataclasses.dataclass
class _Move:
    """The cells of the set ``entry`` at the places ``part``, which go as one and stay beside the cells it holds at
    ``beside``; ``fact`` where one of them tells another, or a cell they stay beside, so that they may not come apart."""

    entry: int
    part: "list[int]"
    beside: "list[int]"
    fact: bool


@dataclasses.dataclass
class _Plan:
    """What changes places at a level: ``within`` first the cells that stay beside one they tell though it goes too, then
    ``under`` those that stay beside one that stays, then ``across`` the others. ``loose`` holds by the place, as bits,
    the sets whose cell there is moved."""

    within: "list[_Move]"
    under: "list[_Move]"
    across: "list[_Move]"
    loose: "dict[int, int]"


def _tied(tells: "dict[int, list[int]]", one: int, other: int) -> bool:
    """Whether in a row the cell at one place tells that at the other, or is told by it."""
    return other in tells[one] or one in tells[other]


def _facts_of(tells: "dict[int, list[int]]", loose: "list[int]") -> "list[list[int]]":
    """The places ``loose`` parted into those tied to one another, straight or through others. Raises nothing."""
    out: "list[list[int]]" = []
    seen: "dict[int, bool]" = {}
    for place in loose:
        if place in seen:
            continue
        seen[place] = True
        fact = [place]
        at = 0
        while at < len(fact):
            for other in loose:
                if other not in seen and _tied(tells, fact[at], other):
                    seen[other] = True
                    fact += [other]
            at += 1
        out += [sorted(fact)]
    return out


def _tops(tells: "dict[int, list[int]]", fact: "list[int]") -> "list[list[int]]":
    """The places of one fact that no other place in it tells, each with those that say the same: of a room, its ward and
    a nurse of that ward, the room and the nurse. Raises nothing."""
    out: "list[list[int]]" = []
    for place in fact:
        same = [other for other in fact if other == place or (other in tells[place] and place in tells[other])]
        if same[0] == place and not any(place in tells[other] for other in fact if other not in same):
            out += [same]
    return out


def _planned(sets: _Sets, few: "list[int]", fixed: "dict[int, bool]",
             laws: "dict[int, list[tuple[int, dict[str, str]]]]") -> _Plan:
    """What changes places in the sets ``few`` people hold (the account above): of each, the cells outside the largest
    part of it that enough people hold. ``laws`` holds by a place the places its cells may tell, with what each says.
    Raises nothing."""
    places = sorted(sets.alike)
    out = _Plan([], [], [], {place: 0 for place in places})
    for entry in few:
        cells = sets.table.parts[entry]
        tells = {place: [other for other, says in laws[place] if _says_so(says, cells[place], cells[other])]
                 for place in places}
        kept = _part_held(sets, cells, places, fixed, sets.every)
        loose = [place for place in places if place not in kept]
        for place in loose:
            out.loose[place] |= 1 << entry
        single: "list[int]" = []
        for fact in _facts_of(tells, loose):
            beside = [place for place in kept if any(_tied(tells, place, one) for one in fact)]
            if len(fact) == 1 and not beside:
                single += fact
                continue
            # TWO CELLS THAT TELL A THIRD, a room and a nurse of one ward, are no one fact: each first changes places with
            # those of the rows that hold the same ward, however few they are.
            tops = _tops(tells, fact)
            for top in tops if len(tops) > 1 else []:
                under = [place for place in fact + beside if place not in top and any(_tied(tells, place, one) for one in top)]
                out.within += [_Move(entry, top, under, True)]
            more = _part_held(sets, cells, [place for place in kept if place not in beside], fixed,
                              _holding(sets, cells, fact + beside))
            if beside:
                out.under += [_Move(entry, fact, sorted(beside + more), True)]
            else:
                out.across += [_Move(entry, fact, more, True)]
        while single:
            # ...the cells that are left are parted in the same way: the largest part of them goes as one.
            part = _part_held(sets, cells, single, fixed, sets.every)
            if not part:
                out.across += [_Move(entry, [place], [], False) for place in single]
                break
            out.across += [_Move(entry, part, _part_held(sets, cells, kept, fixed, _holding(sets, cells, part)), False)]
            single = [place for place in single if place not in part]
    return out


@dataclasses.dataclass
class _Pool:
    """The sets with whose rows a cell changes places: ``near`` those that give the same columns and stay beside the
    same, ``others`` those that keep them and hold what it stays beside, each with the row where it starts among them
    and, last, how many there are; ``wanted`` rows of the others join."""

    near: "list[int]"
    near_ends: "list[int]"
    others: "list[int]"
    others_ends: "list[int]"
    wanted: int


def _pool(table: _Table, near: int, others: int) -> _Pool:
    """The pool of the sets of the bits ``near`` and ``others``: as many rows of the others join as it takes for
    `ENTRY_PEOPLE` people or more and for no set few people hold to stand on more than half of the rows."""
    out = _Pool(_entries(near), [0], [], [0], 0)
    seen: "dict[int, bool]" = {}
    most = 0
    for entry in out.near:
        out.near_ends += [out.near_ends[-1] + table.rows[entry]]
        _seen_too(seen, table.people[entry])
        most = max(most, table.rows[entry])
    wanted = max(0, ENTRY_PEOPLE - len(seen), 2 * most - out.near_ends[-1])
    if wanted:
        out.others = _entries(others)
        for entry in out.others:
            out.others_ends += [out.others_ends[-1] + table.rows[entry]]
        out.wanted = min(wanted, out.others_ends[-1])
    return out


def _set_at(ends: "list[int]", row: int) -> int:
    """Which set a row lies in, by the rows where the sets start and, last, where they end."""
    low, high = 0, len(ends) - 2
    while low < high:
        middle = (low + high + 1) // 2
        if ends[middle] <= row:
            low = middle
        else:
            high = middle - 1
    return low


def _cut(runs: "list[list[int]]", at: int) -> int:
    """The place in ``runs``, each a set and its rows, of the one that starts at the row ``at``: the one that row lies in
    is cut in two for it. Changes ``runs`` in place."""
    place = 0
    while at > 0:
        if runs[place][1] > at:
            runs[place: place + 1] = [[runs[place][0], at], [runs[place][0], runs[place][1] - at]]
        at -= runs[place][1]
        place += 1
    return place


def _change_places(one: "list[list[int]]", first: int, other: "list[list[int]]", second: int, rows: int) -> None:
    """Let ``rows`` rows of ``one``, from its row ``first`` on, and as many of ``other``, from ``second`` on, change their
    cells. Changes both in place."""
    start, end = _cut(one, first), _cut(one, first + rows)
    begin, stop = _cut(other, second), _cut(other, second + rows)
    mine = one[start: end]
    one[start: end] = other[begin: stop]
    other[begin: stop] = mine


def _run_at(runs: "list[list[int]]", row: int) -> "tuple[int, int]":
    """The set whose cell a row holds, by the ``runs`` of its set, and how many rows from this one on hold the same."""
    for entry, rows in runs:
        if row < rows:
            return entry, rows - row
        row -= rows
    return 0, 0


def _stays_whole(table: _Table, laws: "dict[int, list[tuple[int, dict[str, str]]]]", laid: "dict[int, list[list[list[int]]]]",
                 part: "list[int]", one: "tuple[int, int]", other: "tuple[int, int]", rows: int) -> int:
    """How many of ``rows`` rows may change their cells at the places ``part``, each a set and its first row, so that
    every cell that tells another still stands beside it in both; 0 where they would come apart at once."""
    held: "dict[int, list[str]]" = {}
    for first in laws:
        for second, says in laws[first]:
            if (first in part) == (second in part):
                continue
            for place in (first, second):
                if place not in held:
                    held[place] = []
                    for entry, row in (one, other):
                        source, left = _run_at(laid[place][entry], row)
                        rows = min(rows, left)
                        held[place] += [table.parts[source][place]]
            if held[first][0] != held[first][1] and held[second][0] != held[second][1]:
                for at in (0, 1):
                    if _says_so(says, held[first][at], held[second][at]):
                        return 0
    return rows


def _exchanged(sets: _Sets, plan: _Plan, moving: "dict[int, list[int]]",
               laws: "dict[int, list[tuple[int, dict[str, str]]]]", block: int,
               state: "list[int]") -> "dict[int, list[list[list[int]]]]":
    """The cells after the exchange: by a column's place and a set of the level, runs of that set's rows, each the set
    whose cell they hold there and how many they are. ``moving`` holds each place with those that say it over again.

    Each cell to be moved changes places, ``block`` rows at a time at most,
    with that of a row drawn at random from its pool (`_pool`): the rows of
    the sets that give the same columns and stay beside the same cells; those
    of the sets that keep their cells there and hold what it stays beside,
    only as far as the floor asks for them. (A cell that may go anywhere at
    the item, taken by one that stays inside a ward, would stay beside its
    own ward.) A row is looked for in which every cell that tells another
    still stands beside it afterwards, in both (`_stays_whole`),
    `ENTRY_PEOPLE` times at most: then what is one fact stays where it is,
    and any other cell goes all the same. A fixed function of the plan and
    the stream. Raises nothing.
    """
    table = sets.table
    ruled = {place: True for first in laws for second, _says_it in laws[first] for place in (first, second)}
    laid = {place: [[[entry, table.rows[entry]]] for entry in range(len(table.parts))]
            for first in moving for place in [first] + moving[first]}
    for moves in (plan.within, plan.under, plan.across):
        names = [_joined([f"{move.part} {move.beside}"] + [table.parts[move.entry][place] for place in move.beside])
                 for move in moves]
        alike: "dict[str, int]" = {}
        for at in range(len(moves)):
            alike[names[at]] = (alike[names[at]] if names[at] in alike else 0) | (1 << moves[at].entry)
        pools: "dict[str, _Pool]" = {}
        for at in range(len(moves)):
            move = moves[at]
            if names[at] not in pools:
                others = _holding(sets, table.parts[move.entry], move.beside)
                for place in move.part:
                    others &= ~plan.loose[place]
                pools[names[at]] = _pool(table, alike[names[at]], others)
            pool = pools[names[at]]
            careful = any(place in ruled for place in move.part)
            done, tries = 0, 0
            while done < table.rows[move.entry]:
                drawn = int(inside_trajectories.next_uniform(state) * (pool.near_ends[-1] + pool.wanted))
                if drawn < pool.near_ends[-1]:
                    other = pool.near[_set_at(pool.near_ends, drawn)]
                else:
                    drawn = int(inside_trajectories.next_uniform(state) * pool.others_ends[-1])
                    other = pool.others[_set_at(pool.others_ends, drawn)]
                some = min(block, table.rows[move.entry] - done, table.rows[other])
                second = some * int(inside_trajectories.next_uniform(state) * (table.rows[other] // some))
                if other != move.entry:
                    whole = _stays_whole(table, laws, laid, move.part, (move.entry, done), (other, second), some
                                         ) if careful else some
                    tries += 1
                    if not whole and tries < ENTRY_PEOPLE:
                        continue
                    some = whole if whole else some
                    for first in move.part if whole or not move.fact else []:
                        for place in [first] + moving[first]:
                            _change_places(laid[place][move.entry], done, laid[place][other], second, some)
                done, tries = done + some, 0
    return laid


def _taken_apart(table: _Table, columns: "dict[str, list[str]]", told: _Told, own: "dict[str, bool]",
                 state: "list[int]") -> "list[list[object]] | None":
    """A level's joint table with the sets that few people hold taken apart (the account above), in the record's form
    [[cells], rows]; None where every set stays: many people hold each, or at most one column moves at the level, whose
    cells are then a column's own. The rows of each cell of each column stay the same. A fixed function of the table and
    the stream. Raises nothing."""
    moving = _said_twice(table, columns, told, _moving(table))
    few = [entry for entry in range(len(table.parts)) if len(table.people[entry]) < ENTRY_PEOPLE]
    if not few or len(moving) < 2:
        return None
    names = table.names
    laws = {place: [(other, _says(columns, told, names[place], names[other])) for other in moving
                    if names[place] in told.laws and names[other] in told.laws[names[place]]] for place in moving}
    sets = _sets_of(table, sorted(moving))
    plan = _planned(sets, few, {place: True for place in moving if names[place] in own}, laws)
    laid = _exchanged(sets, plan, moving, laws, 1 + sum(table.rows[entry] for entry in few) // BLOCKS_LEAST, state)
    counts: "dict[str, int]" = {}
    parts_of: "dict[str, list[str]]" = {}
    for entry in range(len(table.parts)):
        left = table.rows[entry]
        # ...along the rows of a set, the run each column is in and how much of it is left.
        run = {place: 0 for place in laid}
        rest = {place: laid[place][entry][0][1] for place in laid}
        while left > 0:
            some = min(rest[place] for place in laid)
            parts = [cell for cell in table.parts[entry]]
            for place in laid:
                parts[place] = table.parts[laid[place][entry][run[place]][0]][place]
                rest[place] -= some
            left -= some
            for place in laid if left > 0 else []:
                if rest[place] == 0:
                    run[place] += 1
                    rest[place] = laid[place][entry][run[place]][1]
            joined = _joined(parts)
            parts_of[joined] = parts
            counts[joined] = (counts[joined] if joined in counts else 0) + some
    return [[parts_of[joined], counts[joined]] for joined in sorted(parts_of)]


def _items_own(levels: "list[dict[str, typing.Any]]", shared: "list[bool]") -> "dict[str, bool]":
    """The label columns the item itself fixes: `FIXED_SHARE` of the rows of the levels marked ``shared`` hold their
    level's commonest spelling (a unit, a printed range; not a ward or a reason). Raises nothing."""
    written: "dict[str, int]" = {}
    fixed: "dict[str, int]" = {}
    for place in range(len(levels)):
        level = levels[place]
        if not shared[place] or _text(level["kept"]):
            continue
        for name in [_text(each) for each in _list(level["labels"])]:
            counts = _label_counts(level, name)
            written[name] = (written[name] if name in written else 0) + sum(counts[cell] for cell in counts)
            fixed[name] = (fixed[name] if name in fixed else 0) + _commonest(counts)[1]
    return {name: True for name in sorted(written) if fixed[name] >= FIXED_SHARE * written[name]}


def _own_alone(level: "dict[str, typing.Any]", own: "dict[str, bool]") -> None:
    """Leave of a level's label columns, joined in one table or apart, only those the item itself fixes (``own``,
    `_items_own`), and of its rules only a flag's that reads none but these; the others go among its `kept_columns`: the
    twin keeps there the cells its description gave it. Changes ``level`` in place."""
    rules = _object(level["intervals"])
    loose = [name for name in sorted(rules) if any(_text(each) not in own for each in _list(_object(rules[name])["by"]))]
    if loose:
        level["intervals"] = {name: rules[name] for name in sorted(rules) if name not in loose}
        level["kept_columns"] = _list(level["kept_columns"]) + loose
    names = [_text(each) for each in _list(level["labels"])]
    kept = [place for place in range(len(names)) if names[place] in own]
    if len(kept) == len(names):
        return
    level["kept_columns"] = _list(level["kept_columns"]) + [name for name in names if name not in own]
    if "tuples" not in level:
        level["labels"] = [names[place] for place in kept]
        level["apart"] = {names[place]: _object(level["apart"])[names[place]] for place in kept}
        return
    counts: "dict[str, int]" = {}
    parts_of: "dict[str, list[str]]" = {}
    for entry in _list(level["tuples"]):
        cells = _list(_list(entry)[0])
        parts = [_text(cells[place]) for place in kept]
        joined = _joined(parts)
        parts_of[joined] = parts
        counts[joined] = (counts[joined] if joined in counts else 0) + int(_list(entry)[1])
    level["labels"] = [names[place] for place in kept]
    level["tuples"] = [[parts_of[joined], counts[joined]] for joined in sorted(parts_of)]


def _holders(columns: "dict[str, list[str]]", names: "list[str]", rows: "list[int]",
             whose: "list[int]") -> "tuple[list[str], dict[str, dict[int, bool]], dict[str, int]]":
    """Each of the ``rows``' cells of the columns ``names`` joined; up to `ENTRY_PEOPLE` of the people who hold each such
    set; and its rows. Linear in the rows. Raises nothing."""
    keys = [_joined([_bare(columns[name][row]) for name in names]) for row in rows]
    people: "dict[str, dict[int, bool]]" = {}
    counts: "dict[str, int]" = {}
    for at in range(len(rows)):
        joined = keys[at]
        if joined not in people:
            people[joined] = {}
            counts[joined] = 0
        counts[joined] += 1
        if whose[rows[at]] >= 0 and len(people[joined]) < ENTRY_PEOPLE:
            people[joined][whose[rows[at]]] = True
    return keys, people, counts


def _rules_of_many(columns: "dict[str, list[str]]", rows: "list[int]", level: "dict[str, typing.Any]",
                   whose: "list[int]") -> None:
    """Leave in the level's rules of a flag no group of cells that few people hold (plan P4-D783).

    A flag that follows the intervals of a number was ruled inside each set
    of all the row's other labels, however few rows held a set: the rule held
    the set, and on a set of one row the real flag. Where some set is few
    people's, the rule is read again by no other label, else by one, else by
    all of them, the groups of few people left out, and stands where the
    groups that stay hold half of the rows or more; where none does the flag
    is a label among the others. (Sets put together again, `_taken_apart`,
    hold some that stood together on no real row, for which the old rule had
    no group.) Changes ``level`` in place.
    """
    intervals = _object(level["intervals"])
    dropped: "list[str]" = []
    for name in sorted(intervals):
        rule = _object(intervals[name])
        by = [_text(each) for each in _list(rule["by"])]
        _keys, people, _counted = _holders(columns, by, rows, whose)
        if all(len(people[joined]) >= ENTRY_PEOPLE for joined in people):
            continue
        flag = [_bare(columns[name][row]) for row in rows]
        values = [plain_number(columns[_text(rule["of"])][row]) for row in rows]
        fewer: "list[list[str]]" = [[]]
        if len(by) > 1:
            fewer += [[one] for one in by]
        if by:
            fewer += [by]
        stands = False
        for some in fewer:
            keys, people, counted = _holders(columns, some, rows, whose)
            groups = _interval_rule(flag, values, keys)
            if groups is None:
                continue
            if some:
                groups = {joined: groups[joined] for joined in sorted(groups) if len(people[joined]) >= ENTRY_PEOPLE}
                if 2 * sum(counted[joined] for joined in groups) < len(rows):
                    continue
            rule["by"] = some
            rule["groups"] = groups
            stands = True
            break
        if not stands:
            dropped += [name]
    if dropped:
        level["intervals"] = {name: intervals[name] for name in sorted(intervals) if name not in dropped}
        names = [_text(each) for each in _list(level["labels"])] + dropped
        for form in ("tuples", "apart"):
            if form in level:
                del level[form]
        _labels_written(level, {name: [_bare(columns[name][row]) for row in rows] for name in names}, len(rows))


def _against(first: "list[str]", second: "list[str]", whose: "list[int]") -> "tuple[int, int, int]":
    """Of the rows on which two columns are filled: how many there are; on how many the second cell is another than the one
    that stands beside their first oftenest; how many hold a first cell that two people or more show beside a filled one.
    ``whose``: each row's person, -1 for none. Raises nothing."""
    filled, shared, _silent = _filled_beside(first, second, whose)
    rows = {cell: sum(filled[cell][said] for said in filled[cell]) for cell in filled if cell and filled[cell]}
    every = sum(rows[cell] for cell in rows)
    return every, every - sum(_commonest(filled[cell])[1] for cell in rows), sum(rows[cell] for cell in rows if cell in shared)


def _only_repeats(here: "tuple[int, int, int]", everywhere: "tuple[int, int]") -> bool:
    """Whether at a level the second column of a pair only repeats the first (the account of plan P4-D788 above). ``here``:
    `_against` on the level's rows; ``everywhere``: its first two counts, summed over all such levels. Raises nothing."""
    every, odd, shown = here
    line = (1.0 - REPEATS_ROWS) * every
    if everywhere[1] <= (1.0 - REPEATS_ROWS) * everywhere[0]:
        line += GATE_Z * math.sqrt(line)
    return every > 0 and odd <= line and 2 * shown >= every


def _said_by(name: str, says: "dict[str, list[str]]", among: "list[str]") -> "list[str]":
    """A label column and those of ``among`` that it says, straight or through one another (``says`` holds by a column those
    it says straight): itself, those that say it too, and the rest. Raises nothing."""
    found = [name]
    at = 0
    while at < len(found):
        found += [other for other in says[found[at]] if other in among and other not in found]
        at += 1
    return [name] + [other for other in found[1:] if name in says[other]] + [other for other in found[1:] if name not in says[other]]


def _may_stand(table: _Table, says: "dict[str, list[str]]") -> bool:
    """Whether a level may hold this joint table: it has `TUPLES_MOST` different sets or fewer, or on `REPEATS_ROWS` of its
    rows one of the columns filled there says all the others that are (``says``, `_said_by`). Raises nothing."""
    if len(table.parts) <= TUPLES_MOST:
        return True
    unsaid = 0
    for entry in range(len(table.parts)):
        filled = [table.names[place] for place in range(len(table.names)) if table.parts[entry][place]]
        if filled and not any(len(_said_by(name, says, filled)) == len(filled) for name in filled):
            unsaid += table.rows[entry]
    return unsaid <= (1.0 - REPEATS_ROWS) * sum(table.rows)


def _joined_as_may(columns: "dict[str, list[str]]", names: "list[str]", rows: "list[int]", whose: "list[int]",
                   says: "dict[str, list[str]]") -> _Table:
    """The joint table of the first of ``names`` with all the others, or, where a level may not hold that (`_may_stand`),
    with each of them in turn that still leaves one it may. Raises nothing."""
    table = _table_of(columns, names, rows, whose)
    if _may_stand(table, says):
        return table
    held = [names[0]]
    for name in names[1:]:
        if _may_stand(_table_of(columns, held + [name], rows, whose), says):
            held += [name]
    return _table_of(columns, held, rows, whose)


def _told_tables(columns: "dict[str, list[str]]", rows: "list[int]", whose: "list[int]", many: "dict[str, int]",
                 says: "dict[str, list[str]]") -> "list[_Table]":
    """The joint tables of a level past `TUPLES_MOST` sets: each of a label column that says others and of these, a column in
    one alone. The one that says the most others comes first, then the one of the most different cells (``many``). Raises
    nothing."""
    out: "list[_Table]" = []
    left = sorted(many)
    for _others, _cells, leader in sorted([(-len(_said_by(name, says, left)), -many[name], name) for name in many]):
        names = _said_by(leader, says, left) if leader in left else []
        if len(names) > 1:
            table = _joined_as_may(columns, names, rows, whose, says)
            if len(table.names) > 1:
                out += [table]
                left = [name for name in left if name not in table.names]
    return out


def _most_said(first: "list[str]", second: "list[str]", whose: "list[int]", lone: bool) -> "dict[str, str]":
    """What each cell of ``first`` that two people or more show beside a filled one says of ``second``: the filled cell that
    stands beside it on the most rows. With ``lone`` a cell that one person alone shows says it too, but a blank where it
    also stands beside a blank. Raises nothing."""
    filled, shared, silent = _filled_beside(first, second, whose)
    return {cell: _commonest(filled[cell])[0] if cell in shared or cell not in silent else "" for cell in filled
            if cell and filled[cell] and (lone or cell in shared)}


def _own_cells(level: "dict[str, typing.Any]") -> "dict[str, int]":
    """The label columns that a level writes each alone, with how many different cells each holds there."""
    alone = _object(level["apart"])
    return {name: len(_list(alone[name])) for name in [_text(each) for each in _list(level["labels"])]}


def _repeats_joined(columns: "dict[str, list[str]]", key: str, levels: "list[dict[str, typing.Any]]", rows_of: "list[list[int]]",
                    told: _Told, own: "dict[str, bool]") -> None:
    """Of the levels past `TUPLES_MOST` different sets, whose label columns stand each alone, write joined those of which
    one only repeats another, and take apart what few people hold there (the account of plan P4-D788 above). ``told``: which
    columns tell which at the other levels; `TELLS_ENTRIES` rows of these are read besides, as many of each. ``own``: the
    columns the item itself fixes. Changes ``levels`` in place. Raises nothing."""
    whose = told.whose
    far = [place for place in range(len(levels)) if "apart" in levels[place]]
    if not far:
        return
    some = max(1, TELLS_ENTRIES // len(far))
    shown = _tells([_table_of(columns, [_text(name) for name in _list(levels[place]["labels"])],
                              [rows_of[place][at] for at in _spread_rows(len(rows_of[place]), some)], whose) for place in far])
    laws = {name: {**(told.laws[name] if name in told.laws else {}), **(shown[name] if name in shown else {})}
            for name in sorted({**told.laws, **shown})}
    # ...of each pair of columns one of which tells the other, the rows that go against it: at each level, and at them all.
    here: "dict[int, dict[tuple[str, str], tuple[int, int, int]]]" = {}
    everywhere: "dict[tuple[str, str], tuple[int, int]]" = {}
    for place in far:
        owners = [whose[row] for row in rows_of[place]]
        cells = {name: [_bare(columns[name][row]) for row in rows_of[place]] for name in _own_cells(levels[place])}
        here[place] = {(first, second): _against(cells[first], cells[second], owners) for first in cells if first in laws
                       for second in cells if second in laws[first]}
        for pair in here[place]:
            before = everywhere[pair] if pair in everywhere else (0, 0)
            everywhere[pair] = (before[0] + here[place][pair][0], before[1] + here[place][pair][1])
    whole: "dict[tuple[str, str], dict[str, str]]" = {}
    for place in far:
        level = levels[place]
        rows = rows_of[place]
        owners = [whose[row] for row in rows]
        many = _own_cells(level)
        cells = {name: [_bare(columns[name][row]) for row in rows] for name in many}
        says = {first: [second for second in sorted(many) if (first, second) in here[place] and many[second] > 1
                        and _only_repeats(here[place][(first, second)], everywhere[(first, second)])] for first in many}
        alone = _object(level["apart"])
        joined: "list[dict[str, object]]" = []
        for table in _told_tables(columns, rows, whose, many, says):
            block = _Told({first: {second: True for second in says[first] if second in table.names} for first in table.names}, {}, whose)
            for first in block.laws:
                for second in block.laws[first]:
                    pair = (first, second)
                    if pair not in whole:
                        whole[pair] = _most_said([_bare(cell) for cell in columns[first]], [_bare(cell) for cell in columns[second]],
                                                 whose, True)
                    # ...what the level's own rows say, and of a cell that one person alone shows there the whole table's.
                    block.said[first + _SEP + second] = {
                        "": "", **whole[pair], **_most_said(cells[first], cells[second], owners, False)}
            state = inside_trajectories.stream_of(0, inside_trajectories.name_salt(
                key + _SEP + _text(level["level"]) + _SEP + TOGETHER + _SEP + table.names[0]))
            apart = _taken_apart(table, columns, block, own, state)
            joined += [{"labels": table.names, "tuples": apart if apart is not None else [
                [table.parts[entry], table.rows[entry]] for entry in range(len(table.parts))]}]
            alone = {name: alone[name] for name in sorted(alone) if name not in table.names}
        if joined:
            level["apart"] = alone
            level[TOGETHER] = joined


def _few_taken_apart(columns: "dict[str, list[str]]", key: str, levels: "list[dict[str, typing.Any]]",
                     rows_of: "list[list[int]]", whose: "list[int]") -> None:
    """Take apart, level by level, what few people hold together in the joint tables and in the rules of the flags (the
    account of plan P4-D783 above). ``rows_of`` holds each level's rows and ``whose`` each row's person as the record
    counts people, -1 for none. Changes ``levels`` in place; a level every set of which many people hold stays as it is.
    Raises nothing."""
    tables: "list[_Table | None]" = []
    shared: "list[bool]" = []
    for place in range(len(levels)):
        level = levels[place]
        many: "dict[int, bool]" = {}
        for row in rows_of[place]:
            if whose[row] >= 0:
                many[whose[row]] = True
                if len(many) >= ENTRY_PEOPLE:
                    break
        shared += [len(many) >= ENTRY_PEOPLE]
        _rules_of_many(columns, rows_of[place], level, whose)
        tables += [_table_of(columns, [_text(name) for name in _list(level["labels"])], rows_of[place], whose)
                   if "tuples" in level else None]
    told = _Told(_tells([table for table in tables if table is not None]), {}, whose)
    own = _items_own(levels, shared)
    for place in range(len(levels)):
        table = tables[place]
        level = levels[place]
        if not shared[place]:
            _own_alone(level, own)
        elif table is not None:
            state = inside_trajectories.stream_of(0, inside_trajectories.name_salt(
                key + _SEP + _text(level["level"]) + _SEP + "apart"))
            apart = _taken_apart(table, columns, told, own, state)
            if apart is not None:
                level["tuples"] = apart
    held = [place for place in range(len(levels)) if shared[place]]
    _repeats_joined(columns, key, [levels[place] for place in held], [rows_of[place] for place in held], told, own)


def _held_somewhere(blocks: "dict[str, dict[str, object]]") -> bool:
    """Whether any key block of a column the description publishes key by key is held as identifiers."""
    for level in sorted(blocks):
        block = blocks[level]
        if "identifier" in block and block["identifier"]:
            return True
    return False


def _kept_for_privacy(block: "dict[str, object]") -> bool:
    """Whether a key block as `key_blocks_of` reads it carries a privacy mark of its own (`PRIVACY_KEYS`, or a Safe
    Harbor top code other than an age's 90): such a block is never modelled (batch 4y's fix round)."""
    return "privacy" in block and block["privacy"] is True


def _agreement_of(cells: "list[str]") -> float:
    """The rank agreement of a pair column's two parts over its cells that are pairs (`parsing.rank_agreement`, the
    measure the description publishes as `part_agreements` and validation reads; lane IN-4c)."""
    firsts: "list[float]" = []
    seconds: "list[float]" = []
    for cell in cells:
        found = pair_of(cell)
        if found is None:
            continue
        first = plain_number(found[0])
        second = plain_number(found[1])
        if first is None or second is None:
            continue
        firsts += [first]
        seconds += [second]
    return parsing.rank_agreement(firsts, seconds)


def _facts_read(levels: "list[dict[str, object]]", key: str = "facts") -> bool:
    """Whether any level's number model reads the persons' facts (lane FIXE1), or their events (``key`` 'steps')."""
    for entry in levels:
        numbers = entry["numbers"] if "numbers" in entry else None
        if not isinstance(numbers, dict):
            continue
        for name in sorted(numbers):
            built = numbers[name]
            model = built["model"] if isinstance(built, dict) and "model" in built else None
            if isinstance(model, dict) and key in model:
                return True
    return False


def build_zone(columns: "dict[str, list[str]]", person: str, skipped: "tuple[str, ...]" = (),
               dated: "tuple[str, ...]" = (), tops: "dict[str, int] | None" = None,
               held: "dict[str, dict[str, dict[str, object]]] | None" = None,
               typed: "dict[str, str] | None" = None, whose: "list[int] | None" = None) -> "dict[str, object] | None":
    """The keyed zone of a long table, or None where the table holds no key (see the module's account).

    `columns` holds every column's cells as text; `person` names the
    column of persons (it must repeat); `skipped` the columns kept whole
    (record numbers, free text); `dated` the date columns (the first read
    on nine rows in ten is the time axis); `tops` the columns top-coded
    at 90; `held` each keyed value column's key blocks as the description
    holds them ({column: {folded level: {"identifier": bool, "top": int,
    "privacy": bool}}}, `key_blocks_of`); `typed` each column the
    description publishes key by key, with its key column (`typed_of`). A
    key block held as identifiers (lane IN-4b, item 1) or by a privacy mark
    of its own (batch 4y's fix round) is never modelled; a column published
    key by key under another key with any block held as identifiers is left
    out of the zone whole; a copy reads its own blocks (its levels' top
    codes, its holds). `whose` holds each row's person as the record's
    floors count people (`cli._people_of`: one for all the numbers of a
    patient), where `person` may name his stays; without it the rows are
    counted by `person`.
    Guarantees: a fixed function of its inputs; no I/O. Raises nothing
    but TypeError on an internal mismatch.
    """
    if not person or person not in columns or not _repeats(columns[person]):
        return None
    rows = len(columns[person])
    owners, persons = _persons(columns[person])
    tops = tops or {}
    held = held or {}
    typed = typed or {}
    content = [name for name in columns if name != person and name not in skipped and name not in dated]
    for name in content:
        if len(columns[name]) != rows:
            raise TypeError("internal check: the columns of one table hold different numbers of rows")
    key = key_of(columns, content, owners, clocks=dated, record_numbers=skipped)
    if not key:
        return None
    # A column published key by key under ANOTHER key whose blocks the description holds anywhere: its held cells
    # cannot be told apart by this key's levels, so the zone leaves the whole column to the description's twin.
    content = [name for name in content
               if not (name in typed and typed[name] != key and name in held and _held_somewhere(held[name]))]
    sample = key_sample_rows(owners)
    key_sample = [_bare(columns[key][row]) for row in sample]
    owner_sample = [owners[row] for row in sample]
    constant: "list[str]" = []
    taken: "list[str]" = []
    for name in content:
        if name == key:
            continue
        cut = [_bare(columns[name][row]) for row in sample]
        if _constant_within(cut, owner_sample):
            constant += [name]
        elif _moved_by(key_sample, cut):
            taken += [name]
    copies = [rule for rule in _copies(columns, [name for name in content if name != key and name not in constant], rows)
              if rule["from"] in taken]
    for rule in copies:
        # THE COPY'S OWN HOLDS, KEY BY KEY (batch 4y's fix round, Codex's review of the batch, item 2): a copy is
        # taken out of the modelled columns before their key blocks are read, so its own blocks are read here: the
        # rows of each key level whose block the description top-codes at 90 take no number past it, and a copy any
        # of whose blocks the description holds (as identifiers or by a privacy mark) is not written at all.
        destination = typing.cast(str, rule["column"])
        rule["cap"] = TOP_CODE if destination in tops else 0
        own = held[destination] if destination in held else {}
        capped = [level for level in sorted(own) if "top" in own[level] and own[level]["top"] == TOP_CODE]
        if capped:
            rule["capped"] = capped
        if _held_somewhere(own) or any([_kept_for_privacy(own[level]) for level in sorted(own)]):
            rule["held"] = True
    copied = [typing.cast(str, rule["column"]) for rule in copies]
    rest = [name for name in taken if name not in copied]
    scoped = [name for name in rest if name in typed and typed[name] == key]
    # ...AND ONE PUBLISHED KEY BY KEY UNDER ANOTHER NAME OF THE SAME KEY (lane VALUES): `aliases`.
    aliases = _aliased(columns, key, rest, typed, scoped)
    scoped = [name for name in rest if name in scoped or name in aliases]
    # ...the time axis: a date column, else the table's own time column among the content (lane FIXE1), which the
    # zone then never deals (the twin's own cells of it are the axis its numbers follow).
    anchor, axis, times = _times(columns, dated, owners, persons, [name for name in content if name != key])
    if axis == AXIS_NUMBER:
        rest = [name for name in rest if name != anchor]
        scoped = [name for name in scoped if name != anchor]
        aliases = {name: aliases[name] for name in aliases if name != anchor}
    by: "dict[str, list[int]]" = {}
    for row in range(rows):
        level = _bare(columns[key][row])
        if level not in by:
            by[level] = []
        by[level] += [row]
    levels: "list[dict[str, object]]" = []
    ranked = [level for _count, level in sorted((-len(by[level]), level) for level in by)]
    # THE PERSONS' FACTS (lane FIXE1): each content column one value a person, read once a person; and the persons'
    # levels of the commonest levels' numbers, gathered for their correlations (`shared`).
    fact_specs: "list[dict[str, object]]" = []
    features: "list[list[float]]" = []
    if FACTS:
        fact_specs, features = _facts(columns, [name for name in constant if name != anchor], owners, persons)
    # ...AND THE PERSONS' EVENTS ON THE TABLE'S OWN TIME COLUMN (lane FIXE1, `EVENTS`).
    raw: "list[float | None] | None" = None
    events: "list[str]" = []
    marks: "list[list[float | None]]" = []
    if EVENTS and axis == AXIS_NUMBER:
        raw = [time_value(cell) for cell in columns[anchor]]
        events, marks = _events_of(columns, [name for name in constant if name != anchor], raw, owners, persons)
    gathered: "list[tuple[str, str, float, dict[int, float], float, dict[int, float]]]" = []
    for place in range(len(ranked)):
        level = ranked[place]
        level_rows = by[level]
        if place >= MODELLED_LEVELS_MOST:
            levels += [{"level": level, "rows": len(level_rows), "kept": KEPT_RARE}]
            continue
        folded = fold(level)
        level_tops: "dict[str, int]" = {}
        # THE COLUMNS HELD AT THIS LEVEL (lane IN-4b, batch 4x's outside review, item 1): a key block the
        # description holds as identifiers is never modelled, whatever its values repeat across persons (a name
        # repeats across the persons one clinician sees), and a column whose cells read as dates here is not
        # either; each keeps the description's twin's cells on this level's rows, while the level's other
        # columns are modelled.
        set_aside: "list[list[str]]" = []
        for name in rest:
            blocks = held[name] if name in held else {}
            block = blocks[folded] if folded in blocks else {}
            if "top" in block and block["top"] == TOP_CODE:
                level_tops[name] = TOP_CODE
            if "identifier" in block and block["identifier"]:
                set_aside += [[name, KEPT_IDENTIFIER]]
                continue
            # ...and a block held by a privacy mark of its own (a year cut: Codex's review of batch 4y, item 3,
            # birth years before the cut written from the record's marginal) is never modelled either.
            if _kept_for_privacy(block):
                set_aside += [[name, KEPT_PRIVACY]]
                continue
            cells = [_text(columns[name][row]) for row in level_rows]
            if _numeric_share(cells) < NUMERIC_SHARE and inside_dates.reading_of(cells) is not None:
                set_aside += [[name, KEPT_DATES]]
        aside = [pair[0] for pair in set_aside]
        collected: "dict[str, tuple[float, dict[int, float], float, dict[int, float]]]" = {}
        built = _level_entry(columns, level_rows, [name for name in rest if name not in aside], owners, times, tops,
                             level_tops, features if fact_specs else None,
                             collected if FACTS and place < SHARED_MOST else None,
                             raw if events else None, marks if events else None)
        for name in sorted(collected):
            gathered += [(level, name, collected[name][0], collected[name][1], collected[name][2], collected[name][3])]
        collected = {}
        built["level"] = level
        built["held"] = set_aside
        # ...A LEVEL ONE ROW A PERSON (lane FIXE1, `ONCE`): written only where it is so.
        if ONCE and _once_a_person(level_rows, owners):
            built["once"] = True
        levels += [built]
    _few_taken_apart(columns, key, levels[:MODELLED_LEVELS_MOST], [by[level] for level in ranked[:MODELLED_LEVELS_MOST]],
                     whose if whose is not None else owners)
    keyed_gaps = _keyed_gaps(columns, dated, anchor, by, levels,
                             [name for name in content if name != key and name not in constant],
                             whose if whose is not None else owners)
    zone: "dict[str, object]" = {
        "version": ZONE_VERSION, "key": key, "person": person, "anchor": anchor, "axis": axis,
        "content": rest, "copies": copies, "levels": levels, "rows": rows, "gaps": keyed_gaps, "scoped": scoped,
        COUNTED: ENTRY_PEOPLE,
    }
    # ...the persons' facts and their levels together (lane FIXE1), written only where a model reads them, so a zone
    # with none is the same bytes as before.
    shared = _shared_of(gathered[:SHARED_MOST]) if FACTS else None
    gathered = []
    if fact_specs and (_facts_read(levels) or _facts_read(levels, "start")):
        zone["facts"] = fact_specs
    if events and _facts_read(levels, "steps"):
        zone["events"] = events
    if shared is not None:
        zone["shared"] = shared
    # Written only where one stands, so a zone with none is the same bytes as before (`aliases_of`).
    if aliases:
        zone[ALIASES] = aliases
    return zone


# THE VALUE COLUMN PUBLISHED KEY BY KEY UNDER ANOTHER NAME OF THE ZONE'S KEY (lane VALUES). An OMOP measurement slice
# writes the test twice, as a concept number and as the code beside it: the description publishes the value column key by key under the concept, and the zone, which never takes a key
# written in figures (`key_of`), keys on the code. The value column was then no `scoped` column, its cells stayed
# where the description's twin wrote them under ITS concepts while the concept was dealt to follow the drawn code,
# and on the catalogue's slice (20,000 rows) the blood-type concept took a number on 84 % of its rows (real 0 %),
# each laboratory concept lost its number on 16 to 18 % (real 0 %), and 2,836 rows held both a number and an answer.
# Where the description's key names exactly the zone key's levels -- each level of one written beside one level of
# the other on every row, and the reverse -- the value column is scoped too and is moved with ITS key: `aliases`
# maps it to that key, and the twin moves its cells with that key's cells (`persons_and_labels`), so each key block's
# cells -- the numbers and the empty cells the description publishes for it -- stand on that key's rows.
ALIASES = "aliases"


def _one_to_one(first: "list[str]", second: "list[str]") -> bool:
    """Whether two columns name the same levels: each spelling of one (bare) beside one spelling of the other on every
    row, and the reverse; an empty cell is a spelling like any other. A fixed function of the cells; raises
    TypeError for a cell that is not text."""
    if len(first) != len(second):
        return False
    forth: "dict[str, str]" = {}
    back: "dict[str, str]" = {}
    for row in range(len(first)):
        one, other = _bare(first[row]), _bare(second[row])
        if one not in forth:
            forth[one] = other
        if other not in back:
            back[other] = one
        if forth[one] != other or back[other] != one:
            return False
    return True


def _aliased(columns: "dict[str, list[str]]", key: str, rest: "list[str]", typed: "dict[str, str]",
             scoped: "list[str]") -> "dict[str, str]":
    """Each content column published key by key under another content column that names exactly the levels of the
    zone's key (`_one_to_one`), with that column's name. A fixed function of its inputs; raises TypeError for a cell
    that is not text."""
    out: "dict[str, str]" = {}
    named: "dict[str, bool]" = {}
    for name in rest:
        own = typed[name] if name in typed else ""
        if not own or own == key or name in scoped or own not in rest or own not in columns:
            continue
        if own not in named:
            named[own] = _one_to_one(columns[key], columns[own])
        if named[own]:
            out[name] = own
    return out


def aliases_of(zone: "dict[str, object]") -> "dict[str, str]":
    """The zone's value columns moved with their own key, each with that key's name ({} for a zone with none). Raises
    KeyedError where the entry is damaged."""
    found = zone[ALIASES] if ALIASES in zone else {}
    if not isinstance(found, dict):
        raise KeyedError("The inside record's keyed zone is not a zone synthtwin wrote.")
    out: "dict[str, str]" = {}
    for name in sorted(found):
        if not isinstance(name, str) or not isinstance(found[name], str):
            raise KeyedError("The inside record's keyed zone is not a zone synthtwin wrote.")
        out[name] = found[name]
    return out


def key_blocks_of(document: object) -> "tuple[dict[str, int], dict[str, dict[str, dict[str, object]]]]":
    """From a description written: the columns top-coded at 90, and each keyed value column's key blocks' holds and top codes.

    Each key block reads as {"identifier": held as identifiers, "top": its
    top code, "privacy": whether it carries any other privacy mark of its
    own (`PRIVACY_KEYS`: a year cut, an age's words, a withheld count; or
    a top code other than 90)} -- every safety mark a nested block keeps
    reaches the zone (batch 4y's fix round, Codex's review of the batch,
    item 3: a block's year cut was dropped here). Raises nothing.
    """
    tops: "dict[str, int]" = {}
    held: "dict[str, dict[str, dict[str, object]]]" = {}
    columns = document["columns"] if isinstance(document, dict) and "columns" in document else None
    if not isinstance(columns, list):
        return tops, held
    for block in columns:
        if not isinstance(block, dict) or "name" not in block or not isinstance(block["name"], str):
            continue
        name = block["name"]
        if "top_coded" in block and block["top_coded"] == TOP_CODE:
            tops[name] = TOP_CODE
        by_key = block["by_key"] if "by_key" in block else None
        blocks = by_key["key_blocks"] if isinstance(by_key, dict) and "key_blocks" in by_key else None
        if not isinstance(blocks, list):
            continue
        read: "dict[str, dict[str, object]]" = {}
        for each in blocks:
            if not isinstance(each, dict) or "key" not in each or not isinstance(each["key"], str):
                continue
            inner = each["block"] if "block" in each and isinstance(each["block"], dict) else {}
            role = inner["role"] if "role" in inner else ""
            structural = inner["structural_role"] if "structural_role" in inner else ""
            top = inner["top_coded"] if "top_coded" in inner and isinstance(inner["top_coded"], int) else 0
            privacy = top not in (0, TOP_CODE)
            for mark in PRIVACY_KEYS:
                if mark in inner and inner[mark]:
                    privacy = True
            read[fold(each["key"])] = {"identifier": role == "identifier" or structural == "identifier", "top": top,
                                       "privacy": privacy}
        held[name] = read
    return tops, held


def typed_of(document: object) -> "dict[str, str]":
    """From a description written: each column it publishes key by key (`by_key`), with the name of its key column."""
    out: "dict[str, str]" = {}
    columns = document["columns"] if isinstance(document, dict) and "columns" in document else None
    if not isinstance(columns, list):
        return out
    for block in columns:
        if not isinstance(block, dict) or "name" not in block or not isinstance(block["name"], str):
            continue
        by_key = block["by_key"] if "by_key" in block else None
        if isinstance(by_key, dict) and "key" in by_key and isinstance(by_key["key"], str):
            out[block["name"]] = by_key["key"]
    return out


# A column block's keys that keep a column out of the keyed zone, whatever the key does to it: holds the
# description makes for privacy (a withheld count, words withheld, a year or word top code) and a column it
# computes from others by a rule of its own.
PRIVACY_KEYS = ("computed_from", "top_coded_year", "top_coded_words", "present_count_withheld", "withheld_words_from")
KEPT_ROLES = ("identifier", "free_text")


def kept_by_description(document: object) -> "tuple[str, ...]":
    """The columns of a description written that the keyed zone never draws: identifiers, free text, a Safe Harbor top code other than an age's 90, and every column a privacy hold or a computing rule keeps (`PRIVACY_KEYS`)."""
    columns = document["columns"] if isinstance(document, dict) and "columns" in document else None
    out: "list[str]" = []
    if not isinstance(columns, list):
        return ()
    for block in columns:
        if not isinstance(block, dict) or "name" not in block or not isinstance(block["name"], str):
            continue
        role = block["role"] if "role" in block else ""
        structural = block["structural_role"] if "structural_role" in block else ""
        top = block["top_coded"] if "top_coded" in block and isinstance(block["top_coded"], int) else 0
        kept = role in KEPT_ROLES or structural == "identifier" or top not in (0, TOP_CODE)
        for key in PRIVACY_KEYS:
            if key in block and block[key]:
                kept = True
        if kept:
            out += [block["name"]]
    return tuple(out)


def _uncounted(zone: "dict[str, object]") -> None:
    """Leave of each level of a zone that counted rows and nobody's people (version 0.1.0 wrote such) the columns the item
    itself fixes, for a set on any number of rows may be one patient's (plan P4-D783). Changes the zone in place, once,
    and names in it the columns left out of any level (`left_out`)."""
    levels = [_object(entry) for entry in _list(zone["levels"])]
    own = _items_own(levels, [int(level["rows"]) >= ENTRY_PEOPLE for level in levels])
    left: "dict[str, bool]" = {}
    for level in levels:
        if "gaps" in level:
            # ...nor how many people's the minutes between two clocks are.
            for name in _object(level["gaps"]):
                left[name] = True
            del level["gaps"]
        if not _text(level["kept"]):
            before = [_text(name) for name in _list(level["kept_columns"])]
            _own_alone(level, own)
            for name in [_text(each) for each in _list(level["kept_columns"])]:
                if name not in before:
                    left[name] = True
    zone["gaps"] = []
    zone[COUNTED] = 0
    zone[LEFT_OUT] = sorted(left)


def left_out(zone: "dict[str, object]") -> "tuple[str, ...]":
    """The columns a zone as `zone_of_record` gives it no longer deals beside their item, for it was written without
    counting the people of its sets (`_uncounted`): their cells stay where the description's twin wrote them."""
    return tuple([_text(name) for name in _list(zone[LEFT_OUT])]) if LEFT_OUT in zone else ()


def zone_of_record(record: object) -> "dict[str, object] | None":
    """The keyed zone of an inside record, checked, or None where the record holds none; one that did not count the
    people who hold its sets is read as `_uncounted` leaves it."""
    zones = record["zones"] if isinstance(record, dict) and "zones" in record else None
    zone = zones[ZONE] if isinstance(zones, dict) and ZONE in zones else None
    if zone is None:
        return None
    if not isinstance(zone, dict):
        raise KeyedError("The inside record's keyed zone is not a zone synthtwin wrote.")
    for name in _ZONE_KEYS:
        if name not in zone:
            raise KeyedError("The inside record's keyed zone is not a zone synthtwin wrote.")
    if zone["version"] != ZONE_VERSION:
        raise KeyedError("The inside record's keyed zone was written by another version of synthtwin.")
    if COUNTED not in zone:
        _uncounted(zone)
    return zone


# -- the generator ----------------------------------------------------------------------------------------
#
# THE DESCRIPTION'S TWIN'S OWN CELLS (lane IN-4b, after batch 4x's outside review, items 1, 2, 5 and 6, and the
# landing's validation of the keyed tables): the zone writes no person and no spelling of its own choosing. Each
# column it deals keeps the description's twin's cells for it -- a column the description publishes key by key
# (`scoped`) on each key level's rows, any other over every row whose key is written -- and the zone decides only
# which row holds which (`_dealt`, `_numbers_dealt`), as the relations zone does (lane IN-2b). So every count and
# written form the description publishes for those columns stands, a held block keeps its made-up cells, and the
# persons are the twin's. Two writings are bounded exceptions: a number a deal leaves on the scale of another label's
# group is written at its row's place on its own scale in the cell's own written form, never past a top code
# (`_in_form`); a copy is written by its rule from its source's cells where no level of the source is held.


def _object(value: object) -> "dict[str, typing.Any]":
    if not isinstance(value, dict):
        raise KeyedError("The inside record's keyed zone is not a zone synthtwin wrote.")
    return value


def _list(value: object) -> "list[typing.Any]":
    if not isinstance(value, list):
        raise KeyedError("The inside record's keyed zone is not a zone synthtwin wrote.")
    return value


def _levels_by_spelling(zone: "dict[str, object]") -> "dict[str, dict[str, typing.Any]]":
    out: "dict[str, dict[str, typing.Any]]" = {}
    folded: "dict[str, dict[str, typing.Any]]" = {}
    for entry in _list(zone["levels"]):
        level = _object(entry)
        spelling = _text(level["level"])
        out[spelling] = level
        if fold(spelling) not in folded:
            folded[fold(spelling)] = level
    for spelling in folded:
        if spelling not in out:
            out[spelling] = folded[spelling]
    return out


def _level_rows(zone: "dict[str, object]", key_cells: "list[str]") -> "dict[str, list[int]]":
    """The twin's rows of each modelled key level (a key cell the zone does not model is left to the description's twin)."""
    known = _levels_by_spelling(zone)
    out: "dict[str, list[int]]" = {}
    for row in range(len(key_cells)):
        cell = _bare(key_cells[row])
        level = known[cell] if cell in known else (known[fold(cell)] if fold(cell) in known else None)
        if level is None or _text(level["kept"]):
            continue
        name = _text(level["level"])
        if name not in out:
            out[name] = []
        out[name] += [row]
    return out


def _scoped(zone: "dict[str, object]") -> "list[str]":
    """The columns the description publishes key by key on this zone's key."""
    return [_text(name) for name in _list(zone["scoped"])]


def _current(out: "dict[str, list[str]]", cells: "dict[str, list[str]]", name: str) -> "list[str]":
    """A column's cells as the zone has them now: its own writing where it wrote it, the twin's otherwise."""
    if name in out:
        return out[name]
    if name in cells:
        return cells[name]
    raise KeyedError("The inside record's keyed zone names a column this twin does not hold.")


def capped_anywhere(zone: "dict[str, object]", name: str) -> bool:
    """Whether a level of the zone writes `name` under a top code (a key block the description top-codes at 90)."""
    for entry in _list(zone["levels"]):
        level = _object(entry)
        for kind in ("numbers", "pairs"):
            entries = _object(level[kind]) if kind in level else {}
            if name in entries and int(_object(entries[name])["cap"]):
                return True
    return False


def held_anywhere(zone: "dict[str, object]", name: str) -> bool:
    """Whether a level of the zone leaves `name` held as identifiers (its block made up in the twin)."""
    for entry in _list(zone["levels"]):
        level = _object(entry)
        for pair in (_list(level["held"]) if "held" in level else []):
            if _text(_list(pair)[0]) == name and _text(_list(pair)[1]) == KEPT_IDENTIFIER:
                return True
    return False


def _realigned(value: "list[str]", original: "list[str]", current: "list[str]") -> "list[str]":
    """A column published key by key, moved with its key (the relations zone deals a key column anew): a row whose key
    spelling did not move keeps its cell, and a row whose spelling moved takes, in row order, the cells of the rows
    that left that spelling, which the description's twin wrote under it. Raises KeyedError where the key's
    spellings are not the same multiset on both sides."""
    if len(value) != len(original) or len(current) != len(original):
        raise KeyedError("The inside record's keyed zone does not fit this twin's rows.")
    leaving: "dict[str, list[int]]" = {}
    for row in range(len(original)):
        if original[row] != current[row]:
            spelling = original[row]
            if spelling not in leaving:
                leaving[spelling] = []
            leaving[spelling] += [row]
    taken: "dict[str, int]" = {}
    out = [cell for cell in value]
    for row in range(len(current)):
        if original[row] == current[row]:
            continue
        spelling = current[row]
        rows = leaving[spelling] if spelling in leaving else []
        at = taken[spelling] if spelling in taken else 0
        if at >= len(rows):
            raise KeyedError("The inside record's keyed zone does not fit this twin's rows.")
        out[row] = value[rows[at]]
        taken[spelling] = at + 1
    return out


def _drawn_rank(key: str, key_cells: "list[str]", seed: int) -> "dict[int, int]":
    """Each row that holds a key, at its place in the order the seed draws (the order every deal serves rows in)."""
    rows = [row for row in range(len(key_cells)) if _bare(key_cells[row])]
    order = _shuffled(rows, inside_trajectories.stream_of(seed, inside_trajectories.name_salt(key + _SEP + "deal")))
    rank: "dict[int, int]" = {}
    for place in range(len(order)):
        rank[order[place]] = place
    return rank


def _in_order(rows: "list[int]", rank: "dict[int, int]") -> "list[int]":
    """Rows in the drawn order (a row the order does not hold after every one it does, in row order)."""
    last = len(rank)
    return [row for _place, row in sorted((rank[row] if row in rank else last + row, row) for row in rows)]


def _unmodelled(rank: "dict[int, int]", by_level: "dict[str, list[int]]") -> "list[int]":
    """The rows that hold a key the zone does not model (past the levels modelled, or a spelling it does not know)."""
    modelled: "dict[int, int]" = {}
    for level_name in by_level:
        for row in by_level[level_name]:
            modelled[row] = 1
    return [row for row in sorted(rank) if row not in modelled]


def _plan(weights: "list[int]", rows: int, state: "list[int]") -> "list[int]":
    """Each of `rows` places' entry of `weights`, in exact shares (largest remainders), in the order the stream draws."""
    if sum(weights) <= 0:
        return [len(weights) - 1 for _row in range(rows)]
    dealt = _largest_remainders(weights, rows)
    plan: "list[int]" = []
    for place in range(len(dealt)):
        plan += [place for _count in range(dealt[place])]
    return _shuffled(plan, state)


def _tuple_wants(zone: "dict[str, object]", by_level: "dict[str, list[int]]",
                 levels: "dict[str, dict[str, typing.Any]]", seed: int) -> "dict[str, dict[int, str]]":
    """Each modelled row's label cells as its key level's joint table deals them (exact shares, in an order the seed draws)."""
    key = _text(zone["key"])
    wanted: "dict[str, dict[int, str]]" = {}
    for level_name in sorted(by_level):
        level = levels[level_name]
        rows_k = by_level[level_name]
        label_names = [_text(name) for name in _list(level["labels"])]
        for name in label_names:
            if name not in wanted:
                wanted[name] = {}
        level_state = inside_trajectories.stream_of(seed, inside_trajectories.name_salt(key + _SEP + level_name))
        if "tuples" in level:
            table = _list(level["tuples"])
            plan = _plan([int(_list(entry)[1]) for entry in table], len(rows_k), level_state)
            for at in range(len(rows_k)):
                chosen = _list(_list(table[plan[at]])[0])
                for k in range(len(label_names)):
                    wanted[label_names[k]][rows_k[at]] = _text(chosen[k])
        else:
            apart = _object(level["apart"])
            for block in [_object(each) for each in _list(level[TOGETHER])] if TOGETHER in level else []:
                table = _list(block["tuples"])
                plan = _plan([int(_list(entry)[1]) for entry in table], len(rows_k), level_state)
                for at in range(len(rows_k)):
                    chosen = _list(_list(table[plan[at]])[0])
                    for k, name in enumerate(_list(block["labels"])):
                        wanted[_text(name)][rows_k[at]] = _text(chosen[k])
            for name in [each for each in label_names if each in apart or TOGETHER not in level]:
                table = _list(apart[name])
                plan = _plan([int(_list(entry)[1]) for entry in table], len(rows_k), level_state)
                for at in range(len(rows_k)):
                    wanted[name][rows_k[at]] = _text(_list(table[plan[at]])[0])
    return wanted


def _label_counts(level: "dict[str, typing.Any]", name: str) -> "dict[str, int]":
    """A label's spellings at a level with the rows of each, off its joint table or its columns apart."""
    counts: "dict[str, int]" = {}
    for table in [level] + ([_object(each) for each in _list(level[TOGETHER])] if TOGETHER in level else []):
        label_names = [_text(each) for each in _list(table["labels"])] if "labels" in table else []
        for k in range(len(label_names)) if "tuples" in table else []:
            if label_names[k] != name:
                continue
            for entry in _list(table["tuples"]):
                cell = _text(_list(_list(entry)[0])[k])
                counts[cell] = (counts[cell] if cell in counts else 0) + int(_list(entry)[1])
    if "tuples" not in level and "apart" in level:
        apart = _object(level["apart"])
        if name in apart:
            for pair in _list(apart[name]):
                cell = _text(_list(pair)[0])
                counts[cell] = (counts[cell] if cell in counts else 0) + int(_list(pair)[1])
    return counts


def _spellings_at(level: "dict[str, typing.Any]", name: str) -> "list[str]":
    """A label's spellings at a level, commonest first: its joint table's, or its flag rule's labels."""
    counts = _label_counts(level, name)
    intervals = _object(level["intervals"]) if "intervals" in level else {}
    if name in intervals:
        groups = _object(_object(intervals[name])["groups"])
        for joined in sorted(groups):
            bounds = _object(groups[joined])
            named = [_text(_list(cut)[1]) for cut in _list(bounds["cuts"])]
            named += [_text(bounds["last"]), _text(bounds["other"])]
            for cell in named:
                counts[cell] = (counts[cell] if cell in counts else 0) + 1
    return [cell for _count, cell in sorted((-counts[cell], cell) for cell in counts)]


def _dealt(rows: "list[int]", wanted: "dict[int, str]", have: "list[str]", level_of: "dict[int, str]",
           preferred: "dict[str, list[str]]") -> "dict[int, str]":
    """The cells `have` holds on `rows`, dealt anew among those rows (the same cells, each once).

    In the order `rows` comes in, a row takes the cell it is wanted to hold
    while one is left; then a row left takes one equal to it once trimmed
    and folded, else the commonest of its level's own spellings left
    (`preferred`, by the row's level in `level_of`); the rows still left
    take the cells left, commonest first. Raises nothing.
    """
    pool: "dict[str, int]" = {}
    for row in rows:
        cell = have[row]
        pool[cell] = (pool[cell] if cell in pool else 0) + 1
    out: "dict[int, str]" = {}
    left: "list[int]" = []
    for row in rows:
        if row in wanted:
            want = wanted[row]
            if want in pool and pool[want] > 0:
                out[row] = want
                pool[want] -= 1
                continue
        left += [row]
    if not left:
        return out
    by_fold: "dict[str, list[str]]" = {}
    for cell in sorted(pool):
        folded = fold(cell)
        if folded not in by_fold:
            by_fold[folded] = []
        by_fold[folded] += [cell]
    rest: "list[int]" = []
    for row in left:
        found = ""
        taken = False
        if row in wanted:
            folded = fold(wanted[row])
            for cell in (by_fold[folded] if folded in by_fold else []):
                if pool[cell] > 0:
                    found, taken = cell, True
                    break
            if not taken and row in level_of and level_of[row] in preferred:
                for cell in preferred[level_of[row]]:
                    if cell in pool and pool[cell] > 0:
                        found, taken = cell, True
                        break
        if taken:
            out[row] = found
            pool[found] -= 1
        else:
            rest += [row]
    remaining: "list[str]" = []
    for _count, cell in sorted((-pool[cell], cell) for cell in pool):
        for _copy in range(pool[cell]):
            remaining += [cell]
    for at in range(len(rest)):
        out[rest[at]] = remaining[at]
    return out


def _column_dealt(scoped: bool, wanted: "dict[int, str]", have: "list[str]", levels_of_name: "dict[str, list[int]]",
                  rank: "dict[int, int]", leftover: "list[int]", preferred: "dict[str, list[str]]") -> "list[str]":
    """One column dealt from the description's twin's own cells (`_dealt`): on each level's rows apart for a column
    published key by key, else over every listed level's rows at once, the rows of a key the zone does not model
    taking the cells left (so the cells over the keys the zone models are those its joint tables ask for)."""
    written = [cell for cell in have]
    level_of: "dict[int, str]" = {}
    for level_name in levels_of_name:
        for row in levels_of_name[level_name]:
            level_of[row] = level_name
    groups: "list[list[int]]" = []
    if scoped:
        for level_name in sorted(levels_of_name):
            groups += [_in_order(levels_of_name[level_name], rank)]
    else:
        every: "list[int]" = []
        for level_name in sorted(levels_of_name):
            every += levels_of_name[level_name]
        served = _in_order(every, rank)
        served += _in_order(leftover, rank)
        groups += [served]
    for rows in groups:
        dealt = _dealt(rows, wanted, have, level_of, preferred)
        for row in rows:
            written[row] = dealt[row]
    return written


def _flagged(zone: "dict[str, object]") -> "list[str]":
    """The columns some level rules by the intervals of a number: dealt in step two, once the numbers are."""
    out: "list[str]" = []
    for entry in _list(zone["levels"]):
        level = _object(entry)
        intervals = _object(level["intervals"]) if "intervals" in level else {}
        for name in sorted(intervals):
            if name not in out:
                out += [name]
    return out


def _once_a_person(rows: "list[int]", owners: "list[int]") -> bool:
    """Whether a level is one row a person (`ONCE`): of the `ONCE_PERSONS_LEAST` persons or more holding it, at least
    `ONCE_SHARE` hold exactly one of its rows."""
    held: "dict[int, int]" = {}
    for row in rows:
        owner = owners[row]
        if owner >= 0:
            held[owner] = (held[owner] if owner in held else 0) + 1
    if len(held) < ONCE_PERSONS_LEAST:
        return False
    return len([owner for owner in held if held[owner] == 1]) >= ONCE_SHARE * len(held)


def _once_dealt(zone: "dict[str, object]", cells: "dict[str, list[str]]", key: str, seed: int) -> "list[str] | None":
    """The twin's key cells with each level one row a person (`ONCE`) dealt so: a person holding two rows or more of
    such a level gives each extra row's key, in exchange for the key of a row of another level (one no person holds
    once), to a person holding none of it, persons and rows taken in an order of the seed. Every key spelling keeps
    its count; only which person's row holds it moves. None where the zone names no such level or no row moved."""
    once = [_text(_object(entry)["level"]) for entry in _list(zone["levels"])
            if "once" in _object(entry) and _object(entry)["once"] is True]
    person = _text(zone["person"])
    if not once or person not in cells:
        return None
    owners, persons = _persons([_bare(cell) for cell in cells[person]])
    out = [cell for cell in cells[key]]
    folded_once = {fold(level): True for level in once}
    rows_of: "list[list[int]]" = [[] for _person in range(persons)]
    for row in range(len(out)):
        if owners[row] >= 0:
            rows_of[owners[row]] += [row]
    state = inside_trajectories.stream_of(seed, inside_trajectories.name_salt(key + _SEP + "once"))
    moved = False
    held_by: "dict[str, dict[int, list[int]]]" = {level: {} for level in once}
    for row in range(len(out)):
        spelling = _bare(out[row])
        owner = owners[row]
        if spelling in held_by and owner >= 0:
            if owner not in held_by[spelling]:
                held_by[spelling][owner] = []
            held_by[spelling][owner] += [row]
    for level in sorted(once):
        holding = held_by[level]
        extra: "list[int]" = []
        for owner in sorted(holding):
            extra += holding[owner][1:]
        takers = _shuffled([owner for owner in range(persons) if owner not in holding and rows_of[owner]], state)
        at = 0
        for row in extra:
            while at < len(takers):
                taker = takers[at]
                at += 1
                swaps = [each for each in rows_of[taker]
                         if _bare(out[each]) and fold(_bare(out[each])) not in folded_once]
                if not swaps:
                    continue
                other = swaps[inside_trajectories.next_word(state) % len(swaps)]
                out[row], out[other] = out[other], out[row]
                moved = True
                break
    return out if moved else None


def persons_and_labels(zone: "dict[str, object]", cells: "dict[str, list[str]]", seed: int,
                       original: "list[str] | None" = None,
                       alias_original: "dict[str, list[str]] | None" = None) -> "dict[str, list[str]]":
    """Step one: each modelled row's label cells, dealt from the description's twin's own cells (lane IN-4b).

    The persons are the twin's as they stand: none is re-cut (batch 4x's
    outside review, item 5), so every column the relations zone drew
    against them keeps its sequences and its persons' values. Where the
    relations zone dealt the key column anew (`original` holds it as the
    description's twin wrote it), each column published key by key moves
    with its key first (`_realigned`). Then every label of a level's joint
    table -- but a column some level rules by a number's intervals, dealt in
    step two -- holds the same cells, each row taking the one its level's
    joint table deals it where the cells allow (`_column_dealt`). `cells`
    holds the twin's key column and the columns the zone deals, as written
    so far. Returns every column it wrote. Raises KeyedError where the zone
    does not fit the twin.

    A COLUMN PUBLISHED UNDER ANOTHER NAME OF THE KEY (`aliases_of`, lane
    VALUES) moves with ITS key: once every label is dealt, its cells as the
    description's twin wrote them are moved from that key's cells as that
    twin wrote them (``alias_original``, by the key's name) to that key's
    cells as they now stand (`_realigned`), and only then is it dealt on
    the levels where it is a label. So each of its key blocks -- the
    numbers and the empty cells the description publishes for that key --
    stands on that key's rows. A key ``alias_original`` does not hold
    leaves its column as the zone's own key moves it (the reading before).
    """
    key = _text(zone["key"])
    if key not in cells:
        raise KeyedError("The inside record's keyed zone names a column this twin does not hold.")
    key_cells = cells[key]
    scoped = _scoped(zone)
    aliases = aliases_of(zone)
    moved_alone = [name for name in aliases
                   if alias_original is not None and aliases[name] in alias_original and name in cells]
    out: "dict[str, list[str]]" = {}
    # A LEVEL ONE ROW A PERSON (lane FIXE1, `ONCE`): the key dealt so first, each column published key by key moving
    # with it below.
    once_cells = _once_dealt(zone, cells, key, seed)
    if once_cells is not None:
        original = original if original is not None else [cell for cell in key_cells]
        key_cells = once_cells
        out[key] = once_cells
    if original is not None:
        if len(original) != len(key_cells):
            raise KeyedError("The inside record's keyed zone does not fit this twin's rows.")
        moved = False
        for row in range(len(key_cells)):
            if original[row] != key_cells[row]:
                moved = True
                break
        if moved:
            for name in scoped:
                if name in cells and name not in moved_alone:
                    out[name] = _realigned(cells[name], original, key_cells)
    by_level = _level_rows(zone, key_cells)
    levels = _levels_by_spelling(zone)
    wanted = _tuple_wants(zone, by_level, levels, seed)
    later = _flagged(zone)
    rank = _drawn_rank(key, key_cells, seed)
    leftover = _unmodelled(rank, by_level)

    def labels_of(name: str) -> None:
        levels_of_name: "dict[str, list[int]]" = {}
        preferred: "dict[str, list[str]]" = {}
        for level_name in sorted(by_level):
            level = levels[level_name]
            if name in [_text(each) for each in _list(level["labels"])]:
                levels_of_name[level_name] = by_level[level_name]
                preferred[level_name] = _spellings_at(level, name)
        out[name] = _column_dealt(name in scoped, wanted[name], _current(out, cells, name), levels_of_name, rank,
                                  leftover, preferred)

    for name in sorted(wanted):
        if name in later or name in moved_alone:
            continue
        labels_of(name)
    # ...then each column published under another name of the key, moved with that key as it now stands.
    for name in moved_alone:
        own = aliases[name]
        if own not in cells:
            continue
        before = alias_original[own] if alias_original is not None else []
        now = _current(out, cells, own)
        if len(before) != len(now):
            raise KeyedError("The inside record's keyed zone does not fit this twin's rows.")
        out[name] = _realigned(cells[name], before, now) if before != now else list(cells[name])
        if name in wanted and name not in later:
            labels_of(name)
    return out


@dataclasses.dataclass
class _Drawn:
    """A marginal read for drawing: its atoms, its plain part (a value table or a grid with its form) and their counts."""

    low: "list[tuple[str, int]]"
    high: "list[tuple[str, int]]"
    plain: int
    table: "list[tuple[float, list[tuple[str, int]]]]"
    grid: "list[float]"
    decimals: "list[tuple[int, int]]"
    dotted: int
    total: int
    fill: "list[tuple[str, int]]" = dataclasses.field(default_factory=list)
    whole: bool = False


def _drawn_of(entry: "dict[str, typing.Any]") -> _Drawn:
    low = [(_text(_list(pair)[0]), int(_list(pair)[1])) for pair in _list(entry["low"])]
    high = [(_text(_list(pair)[0]), int(_list(pair)[1])) for pair in _list(entry["high"])]
    plain = int(entry["plain"])
    table: "list[tuple[float, list[tuple[str, int]]]]" = []
    grid: "list[float]" = []
    decimals: "list[tuple[int, int]]" = []
    dotted = 0
    if "table" in entry:
        for place in _list(entry["table"]):
            spellings = [(_text(_list(each)[0]), int(_list(each)[1])) for each in _list(_list(place)[1])]
            table += [(float(_list(place)[0]), spellings)]
    else:
        grid = [float(value) for value in _list(entry["grid"])]
        decimals = [(int(_list(pair)[0]), int(_list(pair)[1])) for pair in _list(entry["decimals"])]
        dotted = int(entry["dotted"])
    total = sum(count for _cell, count in low) + plain + sum(count for _cell, count in high)
    # ...and its fillers (`FILLERS_KEPT`), dealt as words beside the marginal, never on its line.
    fill = ([(_text(_list(pair)[0]), int(_list(pair)[1])) for pair in _list(entry[FILL])]
            if FILLERS_KEPT and FILL in entry else [])
    whole = WHOLE_KEPT and WHOLE in entry and entry[WHOLE] is True
    return _Drawn(low, high, plain, table, grid, decimals, dotted, total, fill, whole)


def _place_of(cell: str) -> float:
    place = _position(cell)
    return place if place is not None else 0.0


def _plain_value(drawn: _Drawn, share: float) -> float:
    """The plain part's value at `share` of it (its value table by counts, or its grid read between points, rounded to
    a whole number where every plain number of the marginal is whole: `WHOLE_KEPT`)."""
    if drawn.table:
        total = 0
        for _value, spellings in drawn.table:
            total += sum(count for _cell, count in spellings)
        point = share * total
        for value, spellings in drawn.table:
            held = sum(count for _cell, count in spellings)
            if point < held:
                return value
            point -= held
        return drawn.table[len(drawn.table) - 1][0]
    if not drawn.grid:
        return 0.0
    place = min(max(share, 0.0), 1.0) * (len(drawn.grid) - 1)
    low = int(place)
    high = low + 1 if low + 1 < len(drawn.grid) else low
    value = drawn.grid[low] + (drawn.grid[high] - drawn.grid[low]) * (place - low)
    if drawn.whole:
        return float(int(value + 0.5)) if value >= 0.0 else -float(int(0.5 - value))
    return value


def _target(drawn: _Drawn, share: float) -> float:
    """The place on its line of the marginal's cell at `share` of it: an atom at its place, a plain value at its own."""
    if drawn.total <= 0:
        return 0.0
    point = share * drawn.total
    for cell, count in drawn.low:
        if point < count:
            return _place_of(cell)
        point -= count
    if point < drawn.plain or not drawn.high:
        return _plain_value(drawn, point / drawn.plain if drawn.plain else 0.0)
    point -= drawn.plain
    for cell, count in drawn.high:
        if point < count:
            return _place_of(cell)
        point -= count
    return _place_of(drawn.high[len(drawn.high) - 1][0])


def _written(value: float, places: int) -> str:
    """A number written with `places` decimals (rounding half away from nought on the written figures)."""
    scale = 1
    for _place in range(places):
        scale = scale * 10
    whole = int(abs(value) * scale + 0.5)
    sign = "-" if value < 0.0 and whole != 0 else ""
    figures = str(whole)
    if places == 0:
        return sign + figures
    figures = "0" * (places + 1 - len(figures)) + figures if len(figures) <= places else figures
    return sign + figures[: len(figures) - places] + "." + figures[len(figures) - places:]


def _capped(cell: str, value: float, cap: int) -> str:
    if cap and value > cap:
        return str(cap)
    return cell


def _in_form(cell: str, value: float, cap: int) -> str:
    """`value` written in `cell`'s own written form, never past `cap` (an age's top code; lane IN-4b, item 2).

    The form is the cell's: its decimals, a sign written or not, a point
    with no figure before it. Where the form cannot carry the value (the
    cell is no plain number, its figures open with a nought that pads them,
    the value has a sign the cell does not, or a point with no figure
    before it would hold a value of 1 or more), the cell itself is
    returned. Raises nothing.
    """
    text = _bare(cell)
    if plain_number(text) is None:
        return cell
    if cap and value > cap:
        value = float(cap)
    sign = text[:1] if text[:1] in "+-" else ""
    body = text[len(sign):]
    whole, _point, _fraction = _point_parts(body)
    if len(whole) > 1 and whole[:1] == "0":
        return cell
    if (sign == "-") != (value < 0.0):
        return cell
    places = decimals_of(body)
    written = _written(abs(value), places)
    if not whole:
        if abs(value) >= 1.0 or written[:2] != "0.":
            return cell
        written = written[1:]
    written = sign + written
    if plain_number(written) is None or decimals_of(written[len(sign):]) != places:
        return cell
    return written


def _time_axis(zone: "dict[str, object]", cells: "dict[str, list[str]]", owners: "list[int]",
               persons: int) -> "list[float]":
    anchor = _text(zone["anchor"])
    if anchor and anchor in cells and _text(zone["axis"]) == AXIS_NUMBER:
        # ...the table's own time column (lane FIXE1), read off the twin's own cells.
        return _since_first([time_value(cell) for cell in cells[anchor]], owners, persons)
    if anchor and anchor in cells:
        reading = inside_dates.reading_of([_text(cell) for cell in cells[anchor]])
        if reading is not None:
            moments: "list[float | None]" = []
            for cell in cells[anchor]:
                found = inside_dates.moment_of(cell, reading)
                if found is None:
                    moments += [None]
                    continue
                second = found[1] if found[1] >= 0 else 0
                moments += [found[0] + second / SECONDS_A_DAY]
            return _since_first(moments, owners, persons)
    positions: "list[float | None]" = []
    seen = [0 for _person in range(persons)]
    for owner in owners:
        if owner < 0:
            positions += [None]
            continue
        positions += [float(seen[owner])]
        seen[owner] += 1
    return _since_first(positions, owners, persons)


def _latents(model: "dict[str, typing.Any]", rows_k: "list[int]", owners: "list[int]", times: "list[float]",
             seed: int, salt: str, people: "list[str]", features: "list[list[float]] | None" = None,
             together: "list[float] | None" = None, raw: "list[float | None] | None" = None,
             marks: "list[list[float | None]] | None" = None,
             starts: "list[float] | None" = None) -> "dict[int, float]":
    """Each row's latent score: the trend over its person's time, its person's level, a lag-one series over its person's rows.

    With the persons' facts (lane FIXE1, `FACTS`: the model's `facts`, read
    on ``features``, each twin person's terms) the person's level adds the
    facts' part; with ``together`` (each twin person's standard normal draw
    of this number's level, drawn with the other numbers' by `shared`) that
    draw stands for the person's own; with the model's `start` (`STARTS`) the
    series' first reading is the facts' part it holds (about its mean over the
    persons) plus the rest of a draw; with ``starts`` too (each twin person's
    second draw of its own, `shared`'s `starts`) the joined draw is the
    person's whole part, split between level and start (`_split`); with the
    model's `steps` (`EVENTS`), each
    row adds a step's coefficient where its time as written (``raw``) stands at
    or after its person's event (``marks``). None moves a word of the streams.
    """
    slope = float(model["slope"])
    facts = [(int(pair[0]), float(pair[1])) for pair in model["facts"]] if "facts" in model else []
    begun = ([(int(pair[0]), float(pair[1])) for pair in model["start"]]
             if "start" in model and features is not None else [])
    begun_share = float(model["start_share"]) if begun and "start_share" in model else 0.0
    rest = math.sqrt(max(0.0, 1.0 - begun_share))
    steps = ([(int(pair[0]), float(pair[1])) for pair in model["steps"]]
             if "steps" in model and raw is not None and marks is not None else [])
    person_var = float(model["person"])
    noise_var = float(model["noise"])
    lag = float(model["lag"])
    person_sd = math.sqrt(person_var) if person_var > 0.0 else 0.0
    noise_sd = math.sqrt(noise_var) if noise_var > 0.0 else 0.0
    innovation = math.sqrt(max(0.0, 1.0 - lag * lag))
    by: "dict[int, list[tuple[float, int]]]" = {}
    for row in rows_k:
        owner = owners[row]
        if owner not in by:
            by[owner] = []
        by[owner] += [(times[row], row)]
    # ...each person's start (`STARTS`): the facts' part the start holds, about its mean over this level's persons.
    shifts: "dict[int, float]" = {}
    if begun and features is not None:
        for owner in sorted(by):
            if owner < 0:
                continue
            terms = features[owner]
            shift = 0.0
            for at, beta in begun:
                if at < len(terms):
                    shift = shift + beta * terms[at]
            shifts[owner] = shift
        if shifts:
            centre = math.fsum([shifts[owner] for owner in sorted(shifts)]) / len(shifts)
            for owner in sorted(shifts):
                shifts[owner] = shifts[owner] - centre
    out: "dict[int, float]" = {}
    for owner in sorted(by):
        series = sorted(by[owner])
        name = people[series[0][1]]
        state = inside_trajectories.stream_of(seed, inside_trajectories.name_salt(salt + _SEP + name))
        level = person_sd * inside_trajectories.next_normal(state)
        start_draw: "float | None" = None
        if together is not None and owner >= 0:
            level = person_sd * together[owner]
            if starts is not None:
                # ...the person's whole part split between its level and its start (`STARTS`, `_split`).
                level_draw, start_draw = _split(together[owner], starts[owner], person_sd,
                                                noise_sd * rest * _reach(lag, len(series)))
                level = person_sd * level_draw
        if facts and features is not None and owner >= 0:
            terms = features[owner]
            for at, beta in facts:
                if at < len(terms):
                    level = level + beta * terms[at]
        noise = 0.0
        for at in range(len(series)):
            fresh = inside_trajectories.next_normal(state)
            if at == 0:
                drawn = start_draw if start_draw is not None else fresh
                noise = (shifts[owner] if owner in shifts else 0.0) + rest * drawn
            else:
                noise = lag * noise + innovation * fresh
            time, row = series[at]
            value = slope * time + level + noise_sd * noise
            if steps and raw is not None and marks is not None and owner >= 0:
                written = raw[row]
                for event, beta in steps:
                    mark = marks[owner][event] if event < len(marks[owner]) else None
                    if mark is not None and written is not None and written >= mark:
                        value = value + beta
            out[row] = value
    return out


@dataclasses.dataclass
class _Want:
    """A row's part in a number's deal: the state (a word or an empty cell) it is dealt, else its place on its scale's
    line by the rank of its latent score; and its group's marginal, at which a plain number cell dealt to it is
    written in its own form (`written`: a number column's, not a pair's)."""

    row: int
    state: "str | None"
    place: float
    latent: float
    drawn: _Drawn
    written: bool
    cap: int
    share: float
    filler: "str | None" = None
    # ...a row of a key the zone does not model, which takes the cells left (`_wants_beside_numbers`, plan P4-D670).
    free: bool = False


def _number_wants(body: "dict[str, typing.Any]", model: "dict[str, typing.Any]", rows_k: "list[int]",
                  scales: "list[str] | None", owners: "list[int]", times: "list[float]", seed: int, salt: str,
                  people: "list[str]", cap: int, written: bool, features: "list[list[float]] | None" = None,
                  together: "list[float] | None" = None, raw: "list[float | None] | None" = None,
                  marks: "list[list[float | None]] | None" = None,
                  starts: "list[float] | None" = None) -> "list[_Want]":
    """Each of a level's rows' part in one number column's deal: its group by the label that sets the number's scale
    (`scales`, that label's cells), the states its group deals in exact shares, and its place on its group's line
    at the rank of its latent score (the trend, the person's level, the lag)."""
    groups = _object(body["groups"])
    groups_of: "dict[str, list[int]]" = {}
    for row in rows_k:
        group = _bare(scales[row]) if scales is not None else ""
        if group not in groups_of:
            groups_of[group] = []
        groups_of[group] += [row]
    state = inside_trajectories.stream_of(seed, inside_trajectories.name_salt(salt))
    latents = _latents(model, rows_k, owners, times, seed, salt, people, features, together, raw, marks, starts)
    out: "list[_Want]" = []
    for group in sorted(groups_of):
        named = group if group in groups else _largest_name(groups)
        part = _object(groups[named])
        drawn = _drawn_of(_object(part["marginal"]))
        states = [(_text(_list(pair)[0]), int(_list(pair)[1])) for pair in _list(part["states"])]
        rows_g = groups_of[group]
        # ...its fillers (`FILLERS_KEPT`) planned in exact shares beside its states and its numbers, as a word is.
        plan = _plan([count for _cell, count in states] + [count for _cell, count in drawn.fill] + [drawn.total],
                     len(rows_g), state)
        stated: "dict[int, str]" = {}
        filled: "dict[int, str]" = {}
        for at in range(len(rows_g)):
            if plan[at] < len(states):
                stated[rows_g[at]] = states[plan[at]][0]
            elif plan[at] < len(states) + len(drawn.fill):
                filled[rows_g[at]] = drawn.fill[plan[at] - len(states)][0]
        ranked = [row for _latent, row in sorted((latents[row], row) for row in rows_g)]
        for place in range(len(ranked)):
            row = ranked[place]
            share = (place + 0.5) / len(ranked)
            out += [_Want(row, stated[row] if row in stated else None, _target(drawn, share), latents[row], drawn,
                          written, cap, share, filled[row] if row in filled else None)]
    return out


def _plain_share(drawn: _Drawn, share: float) -> float:
    """A share of a marginal read as a share of its plain part (its censoring atoms set aside)."""
    if drawn.plain <= 0:
        return 0.0
    low = 0
    for _cell, count in drawn.low:
        low += count
    return min(max((share * drawn.total - low) / drawn.plain, 0.0), 1.0)


def _cell_place(cell: str) -> "float | None":
    """A cell's place on its column's line for a number's deal: a number or an atom at itself, a pair at its first part."""
    place = _position(cell)
    if place is not None:
        return place
    found = pair_of(cell)
    return plain_number(found[0]) if found is not None else None


def _same_number(cell: str) -> str:
    """A cell's text, one for every way a plain number is written (`30`, `30.0`)."""
    value = plain_number(cell)
    return _bare(cell) if value is None else f"{value}"


def _asks_for_a_word(want: _Want) -> bool:
    """Whether a row of a number's deal asks for a word or an empty cell, never a number."""
    return want.state is not None and _cell_place(want.state) is None


def _numbers_dealt(wants: "list[_Want]", have: "list[str]", rank: "dict[int, int]") -> "dict[int, str]":
    """One number column's cells on the wanted rows (the description's twin's), dealt anew among them.

    A row dealt a state takes it while the cells hold one (in the drawn
    order); the states left go to the rows dealt a state first, then to the
    others; every row left takes the number cells by rank: the row at the
    lowest place the lowest cell, and so on. A plain number cell so dealt is
    written at its row's place on its group's marginal (the record's, on the
    scale the row's label sets) in the cell's own written form (`_in_form`:
    its decimals, its sign, a point with no figure before it; never past a
    top code), so the level's written forms are the description's twin's and
    its values follow the record; an atom, a word, a pair or a cell whose form
    cannot carry the value stays the twin's. A row whose key always holds one
    number (its state is that number, `_wants_beside_numbers`) takes a cell
    of that number while one is left, else a cell by rank at the number's
    place; a row left free takes a word or an empty cell left over before
    any row of a number does. Raises KeyedError on an internal mismatch.
    """
    numbers: "list[tuple[float, str]]" = []
    states: "dict[str, int]" = {}
    by_row: "dict[int, _Want]" = {}
    # ...the cells of each number a row asks for by itself (none where no row does).
    asked: "dict[str, list[tuple[float, str]]]" = {}
    for want in wants:
        if want.state is not None and _cell_place(want.state) is not None:
            asked[_same_number(want.state)] = []
    for want in wants:
        by_row[want.row] = want
        cell = have[want.row]
        place = _cell_place(cell)
        if place is None:
            states[cell] = (states[cell] if cell in states else 0) + 1
        elif asked and _same_number(cell) in asked:
            asked[_same_number(cell)] += [(place, cell)]
        else:
            numbers += [(place, cell)]
    out: "dict[int, str]" = {}
    need: "list[int]" = []
    for row in _in_order([want.row for want in wants], rank):
        stated = by_row[row].state
        if stated is not None and stated in states and states[stated] > 0:
            out[row] = stated
            states[stated] -= 1
        elif stated is not None and _same_number(stated) in asked and asked[_same_number(stated)]:
            out[row] = asked[_same_number(stated)][-1][1]
            del asked[_same_number(stated)][-1]
        else:
            need += [row]
    for number in asked:
        numbers += asked[number]
    extra: "list[str]" = []
    for _count, cell in sorted((-states[cell], cell) for cell in states):
        for _copy in range(states[cell]):
            extra += [cell]
    first = [row for row in need if _asks_for_a_word(by_row[row])] + [row for row in need if by_row[row].free]
    first += [row for row in need if not by_row[row].free and not _asks_for_a_word(by_row[row])]
    for at in range(len(extra)):
        out[first[at]] = extra[at]
    ranked = [row for _place, _latent, row in sorted(
        (by_row[row].place, by_row[row].latent, row) for row in need if row not in out)]
    numbers = sorted(numbers)
    if len(ranked) != len(numbers):
        raise KeyedError("internal check: a number's deal holds as many cells as rows")
    for at in range(len(ranked)):
        want = by_row[ranked[at]]
        place, cell = numbers[at]
        if want.written:
            cell = _carried(cell, _plain_value(want.drawn, _plain_share(want.drawn, want.share)), want.cap, want.drawn)
        out[want.row] = cell
    # ...and a row planned a filler (`FILLERS_KEPT`) writes it as the source spells it, whatever number it was dealt --
    # past a top code's mark as the mark (the outside review of release 40m, item 11: a key block of ages the description
    # top-codes at 90 wrote its twenty `7777` as they stand, ages past 89; the description read them as 90).
    for want in wants:
        if want.filler is not None and want.row in out and _cell_place(out[want.row]) is not None:
            filler_value = plain_number(want.filler)
            out[want.row] = (_capped(want.filler, filler_value, want.cap) if filler_value is not None
                             else want.filler)
    return out


def _carried(cell: str, value: float, cap: int, drawn: _Drawn) -> str:
    """`value` in `cell`'s own written form (`_in_form`), or in its level's own commonest form where the cell's form
    cannot carry it (lane STATS-B).

    A cell of a pooled stand-in written in whole numbers dealt to a level of
    thousandths wrote every value of the level as `0` (187 troponin cells of
    the battery's laboratory twin, whose real cells are `.012` and the like):
    where the form writes a value other than nought as nought, or more than
    half of it away, or with a number of decimals the level never writes (a
    whole number on a level written to one place, 119 C-reactive protein
    cells; a glucose's two units' forms crossed, 191), the value is written
    with its level's commonest decimals (`drawn.decimals`) and, where most of
    the level's cells write a point with no figure before it (`drawn.dotted`),
    so; never past `cap`. Raises nothing.
    """
    written = _in_form(cell, value, cap)
    shown = plain_number(written)
    own_places = [places for places, count in drawn.decimals if count > 0]
    foreign = bool(own_places) and shown is not None and decimals_of(f"{written}".strip().lstrip("+-")) not in own_places
    if shown is None or ((value == 0.0 or (shown != 0.0 and abs(shown - value) <= 0.5 * abs(value))) and not foreign):
        return written
    if cap and value > cap:
        value = float(cap)
    places = 0
    best = -1
    for count_places, count in drawn.decimals:
        if count > best:
            best, places = count, count_places
    own = _written(value, places)
    if plain_number(own) in (None, 0.0):
        return written
    if drawn.dotted * 2 > max(1, drawn.plain) and own[:2] == "0.":
        own = own[1:]
    elif drawn.dotted * 2 > max(1, drawn.plain) and own[:3] == "-0.":
        own = "-" + own[2:]
    return own


def _flags_dealt(zone: "dict[str, object]", cells: "dict[str, list[str]]", out: "dict[str, list[str]]",
                 by_level: "dict[str, list[int]]", levels: "dict[str, dict[str, typing.Any]]", seed: int,
                 rank: "dict[int, int]", leftover: "list[int]") -> None:
    """Each column some level rules by a number's intervals, dealt from the description's twin's own cells: a row
    of such a level wanted the label its number's interval names, a row of a level whose joint table holds the
    column wanted the label that table deals it (`_column_dealt`)."""
    later = _flagged(zone)
    if not later:
        return
    tuples = _tuple_wants(zone, by_level, levels, seed)
    scoped = _scoped(zone)
    for name in later:
        wanted: "dict[int, str]" = {}
        if name in tuples:
            for row in tuples[name]:
                wanted[row] = tuples[name][row]
        levels_of_name: "dict[str, list[int]]" = {}
        preferred: "dict[str, list[str]]" = {}
        for level_name in sorted(by_level):
            level = levels[level_name]
            intervals = _object(level["intervals"]) if "intervals" in level else {}
            if name in intervals:
                rule = _object(intervals[name])
                values = _current(out, cells, _text(rule["of"]))
                others = [_current(out, cells, _text(each)) for each in _list(rule["by"])]
                groups = _object(rule["groups"])
                for row in by_level[level_name]:
                    joined = _joined([_bare(other[row]) for other in others])
                    if joined not in groups:
                        continue
                    bounds = _object(groups[joined])
                    value = plain_number(values[row])
                    if value is None:
                        wanted[row] = _text(bounds["other"])
                        continue
                    label = _text(bounds["last"])
                    for cut in _list(bounds["cuts"]):
                        if value < float(_list(cut)[0]):
                            label = _text(_list(cut)[1])
                            break
                    wanted[row] = label
            elif name not in [_text(each) for each in _list(level["labels"])]:
                continue
            levels_of_name[level_name] = by_level[level_name]
            preferred[level_name] = _spellings_at(level, name)
        out[name] = _column_dealt(name in scoped, wanted, _current(out, cells, name), levels_of_name, rank, leftover,
                                  preferred)


def _gap_at(grid: "list[int]", share: float) -> int:
    """A gap in minutes at `share` of a level's gap grid, read between its points (a quantile function: the grid's
    top point, the largest gap seen, weighs no more than the gaps beside it), to the nearest whole minute."""
    place = min(max(share, 0.0), 1.0) * (len(grid) - 1)
    low = int(place)
    high = low + 1 if low + 1 < len(grid) else low
    # Rounded to the nearest minute on BOTH sides of nought (Codex's review of batch 4y, item 11): `int(x + 0.5)`
    # truncates toward nought, so a gap of -60 minutes read -59 and one of -1 read 0 (an event written at its
    # anchor's minute). The floor of `x + 0.5`, taken by `int` and one step down where `int` rounded up, is the
    # same number for every gap at or above nought.
    halfway = grid[low] + (grid[high] - grid[low]) * (place - low) + 0.5
    whole = int(halfway)
    return whole - 1 if whole > halfway else whole


def _month_of(seconds: int) -> "tuple[int, int]":
    year, month, _day = inside_trajectories.civil_from_days(seconds // 86400)
    return year, month


def _gaps_written(zone: "dict[str, object]", cells: "dict[str, list[str]]", out: "dict[str, list[str]]",
                  by_level: "dict[str, list[int]]", levels: "dict[str, dict[str, typing.Any]]", seed: int) -> None:
    """Each modelled row's later clocks moved to its level's gap after the anchor (lane IN-4b, item 6).

    The dates zone's presence stands on every row: an empty cell stays
    empty and a written one stays written. A written cell in the anchor's
    minute form is moved to the anchor's moment plus a gap from its level's
    grid (split by a label where one moves the gap), written in that cell's
    own form, where the new moment stays in the cell's month; any other cell
    keeps the dates zone's writing.
    """
    anchor = _text(zone["anchor"])
    chained = _list(zone["gaps"]) if "gaps" in zone else []
    if not anchor or not chained or anchor not in cells:
        return
    read = _minute_stamps(cells[anchor])
    if read is None:
        return
    anchor_minutes = read[0]
    for pair in chained:
        name = _text(_list(pair)[0])
        written = [cell for cell in _current(out, cells, name)]
        moved = False
        for level_name in sorted(by_level):
            level = levels[level_name]
            held = _object(level["gaps"]) if "gaps" in level else {}
            if name not in held:
                continue
            entry = _object(held[name])
            pooled = [int(value) for value in _list(entry["grid"])]
            split_by = _text(entry["split_by"]) if "split_by" in entry else ""
            grids = _object(entry["grids"]) if "grids" in entry else {}
            labels = _current(out, cells, split_by) if split_by else None
            state = inside_trajectories.stream_of(seed, inside_trajectories.name_salt(level_name + _SEP + name))
            for row in by_level[level_name]:
                draw = inside_trajectories.next_uniform(state)
                start = anchor_minutes[row]
                old = inside_trajectories.moment_of(written[row])
                if start is None or old is None or old.kind != inside_trajectories.KIND_MINUTE:
                    continue
                if inside_trajectories.moment_text(old.seconds, old.kind, old.joint) != written[row]:
                    continue
                grid = pooled
                if labels is not None and _bare(labels[row]) in grids:
                    grid = [int(value) for value in _list(grids[_bare(labels[row])])]
                if not grid:
                    continue
                seconds = (start + _gap_at(grid, draw)) * 60
                if _month_of(seconds) != _month_of(old.seconds):
                    continue
                written[row] = inside_trajectories.moment_text(seconds, inside_trajectories.KIND_MINUTE, old.joint)
                moved = True
        if moved:
            out[name] = written


def _copies_written(zone: "dict[str, object]", cells: "dict[str, list[str]]", out: "dict[str, list[str]]") -> None:
    """Each copy by its rule: the source's cell where it is a plain number (never past the copy's top code, the
    whole column's or its row's key level's), its sentinel elsewhere; a row whose two cells are both empty stays
    so. A copy any of whose own key blocks the description holds is not written (batch 4y's fix round), nor one
    whose sentinel the description's twin does not write. A copy whose source a level writes under a top code IS
    written by its rule (lane STATS-B, reversing lane IN-4c's hold): its cells on that level's rows are the source's,
    so never past the source's top code, and a copy is never more than its source shows. Held back, the copy was the
    description's twin's own column, its sentinel on about one row in twelve of every test and its numbers no
    test's, so an analysis reading the copy (a potassium mean, the sentinel filtered out) read 25,927 against the
    real 4.1; written, the copy's own facts the cap moves (its numbers above 90 on the capped levels' rows) are the
    price. AND A COPY WHOSE SOURCE ONE LEVEL HOLDS AS IDENTIFIERS IS WRITTEN TOO (lane STATS-D, reversing lane
    IN-4b's hold of the whole copy): one held level -- the battery's laboratory table at one seed, its C-reactive
    protein held until a question is answered -- left every other level's copy unwritten, and the potassium mean
    read from the copy came back 30,985 against 4.1 on all three twins. On every other level's rows the copy is its
    source's model-drawn cell; on the held level's rows it repeats the source's made-up cell, so no cell of the copy
    is ever a real one there either, and the rule the table keeps (the copy is its text where that is a number, the
    sentinel elsewhere) holds on every row."""
    for rule_entry in _list(zone["copies"]):
        rule = _object(rule_entry)
        origin = _text(rule["from"])
        copy_name = _text(rule["column"])
        if "held" in rule and rule["held"] is True:
            continue
        source = _current(out, cells, origin)
        current = _current(out, cells, copy_name)
        sentinel = _text(rule["else"])
        cap = int(rule["cap"]) if "cap" in rule else 0
        capped = {_text(level): 1 for level in _list(rule["capped"])} if "capped" in rule else {}
        key_cells = _current(out, cells, _text(zone["key"])) if capped else []
        written_somewhere = not sentinel
        for cell in current:
            if _bare(cell) == sentinel:
                written_somewhere = True
                break
        if not written_somewhere:
            continue
        written = [cell for cell in current]
        for row in range(len(current)):
            if not _bare(source[row]) and not _bare(current[row]):
                continue
            value = plain_number(source[row])
            row_cap = TOP_CODE if capped and fold(key_cells[row]) in capped else cap
            written[row] = sentinel if value is None else _capped(_bare(source[row]), value, row_cap)
        out[copy_name] = written


def _together(zone: "dict[str, object]", seed: int, people: "list[str]", owners: "list[int]",
              persons: int) -> "tuple[dict[str, list[float]], dict[str, list[float]]]":
    """Each twin person's standard normal draws of the levels `shared` names, drawn together at their correlations
    (lane FIXE1): a person's own stream (seeded by the twin's seed and the person's key) gives one draw a level, and
    the correlations' Cholesky factor joins them, in the order written; where `shared` was read against the persons'
    whole parts (its `starts`, `STARTS`) that draw is each number's whole part, and the same stream then gives each
    number a second draw of the person's own, apart from the others, to split it between level and start
    (`_split`). Keyed by level and name, the joined draws and the second ones; empty where the zone holds no `shared`
    or its factor cannot be made."""
    if "shared" not in zone:
        return {}, {}
    shared = _object(zone["shared"])
    members = [_list(member) for member in _list(shared["members"])]
    size = len(members)
    factor = shared_factor([float(value) for value in _list(shared["correlations"])], size)
    if factor is None or size < 2:
        return {}, {}
    begun = "starts" in shared
    first = _first_rows(owners, persons)
    out: "dict[str, list[float]]" = {}
    out_starts: "dict[str, list[float]]" = {}
    columns = [[0.0 for _person in range(persons)] for _member in range(size)]
    starts = [[0.0 for _person in range(persons)] for _member in range(size if begun else 0)]
    for person in range(persons):
        if first[person] < 0:
            continue
        state = inside_trajectories.stream_of(seed, inside_trajectories.name_salt("shared" + _SEP + people[first[person]]))
        draws = [inside_trajectories.next_normal(state) for _member in range(size)]
        for i in range(size):
            total = 0.0
            for j in range(i + 1):
                total = total + factor[i][j] * draws[j]
            columns[i][person] = total
        if begun:
            for i in range(size):
                starts[i][person] = inside_trajectories.next_normal(state)
    for i in range(size):
        out[_text(members[i][0]) + _SEP + _text(members[i][1])] = columns[i]
        if begun:
            out_starts[_text(members[i][0]) + _SEP + _text(members[i][1])] = starts[i]
    return out, out_starts


def _events_twin(zone: "dict[str, object]", cells: "dict[str, list[str]]", owners: "list[int]",
                 persons: int) -> "tuple[list[float | None] | None, list[list[float | None]] | None]":
    """Each twin row's time as written and each twin person's events (lane FIXE1, `EVENTS`): read off the twin's own
    cells of the time column and of each event column (its person's first row's), or (None, None) where the zone holds
    no event."""
    if "events" not in zone or _text(zone["axis"]) != AXIS_NUMBER:
        return None, None
    anchor = _text(zone["anchor"])
    if anchor not in cells:
        return None, None
    raw = [time_value(cell) for cell in cells[anchor]]
    first = _first_rows(owners, persons)
    marks: "list[list[float | None]]" = [[] for _person in range(persons)]
    for name_object in _list(zone["events"]):
        name = _text(name_object)
        whole = cells[name] if name in cells else None
        for person in range(persons):
            marks[person] += [time_value(whole[first[person]]) if whole is not None and first[person] >= 0 else None]
    return raw, marks


# A SECOND NUMBER BLANK FOR SOME KEYS (plan P4-D670). A medicines table keyed by the medicine holds its dose, published
# key by key, and beside it the minutes of an infusion, blank on every row of a tablet. The tablet's level holds the
# minutes as a label (one empty cell) and the infusion's as a number, so step one dealt the label levels' rows among
# themselves and step two the number levels' among themselves: a tablet kept the numbers the description's twin had
# put on its rows, an infusion its empty cells. Measured on an invented table with known answers: the medicine decides
# blank or filled on every row of the table and on none of the twin's. Such a column is now one deal: every row of a
# level that holds it as a label asks for the cell its joint table deals it, in the same order as step one.
def _wants_beside_numbers(zone: "dict[str, object]", by_level: "dict[str, list[int]]",
                          levels: "dict[str, dict[str, typing.Any]]", wants_of: "dict[str, dict[str, list[_Want]]]",
                          have: "dict[str, list[str]]", rank: "dict[int, int]", seed: int) -> None:
    """Add to the deal of each number column published under no key (scope '') the rows of the keys that hold it as a
    label: always blank, a word, or one or two numbers alone (plan P4-D670).

    A row dealt a blank or a word asks for it as a state; one dealt a number
    asks for that number, written so where the twin's own column holds it
    somewhere (`have`), so no number the twin does not already write is
    written here. The rows of the keys the zone does not model join the deal
    and take the cells left, as they do in step one. A column some level
    rules by a number's intervals is left to `_flags_dealt`. A table no key
    of which holds such a column is dealt as before. Changes ``wants_of`` in
    place. Linear in the rows. Raises nothing.
    """
    flagged = _flagged(zone)
    mixed = [name for name in sorted(have) if name not in flagged and any(
        name in [_text(each) for each in _list(levels[level]["labels"])] for level in by_level)]
    if not mixed:
        return
    dealt = _tuple_wants(zone, by_level, levels, seed)
    leftover = _unmodelled(rank, by_level)
    for name in mixed:
        seen: "dict[float, bool]" = {}
        for cell in have[name]:
            place = _cell_place(cell)
            if place is not None:
                seen[place] = True
        cap = TOP_CODE if capped_anywhere(zone, name) else 0
        some = wants_of[name][""][0].drawn
        for row in sorted(dealt[name]):
            label = dealt[name][row]
            number = plain_number(label)
            if number is None:
                place = _cell_place(label)
                wants_of[name][""] += [_Want(row, label, place if place is not None else 0.0, 0.0, some, False, 0, 0.5)]
                continue
            alone = _Drawn([], [], 1, [(number, [(label, 1)])], [], [(decimals_of(label), 1)], 0, 1)
            wants_of[name][""] += [_Want(row, label, number, 0.0, alone, number in seen, cap, 0.5)]
        for row in leftover:
            place = _cell_place(have[name][row])
            wants_of[name][""] += [_Want(row, None, place if place is not None else 0.0, 0.0, some, False, 0, 0.5,
                                         free=True)]


def numbers_and_rules(zone: "dict[str, object]", cells: "dict[str, list[str]]", seed: int) -> "dict[str, list[str]]":
    """Step two: each modelled row's numbers and pairs, dealt from the description's twin's own cells by the latent
    order; then each flag dealt toward its intervals, each later clock moved to its level's gap, each copy written.

    `cells` holds the twin as written so far (persons, key, label cells,
    and the dates the dates zone wrote). Returns every column the zone
    writes. Raises KeyedError where the zone does not fit.
    """
    person = _text(zone["person"])
    key = _text(zone["key"])
    if person not in cells or key not in cells:
        raise KeyedError("The inside record's keyed zone names a column this twin does not hold.")
    people = [_bare(cell) for cell in parsing.cells_that_name(cells[person])]
    owners, persons = _persons(people)
    times = _time_axis(zone, cells, owners, persons)
    # THE PERSONS' FACTS AND THEIR LEVELS TOGETHER (lane FIXE1), read off the twin's own persons and cells.
    fact_specs = [_object(spec) for spec in _list(zone["facts"])] if "facts" in zone else []
    features = _facts_terms(fact_specs, cells, owners, persons) if fact_specs else None
    together, together_starts = _together(zone, seed, people, owners, persons)
    # ...and each row's time as written with each person's events (lane FIXE1, `EVENTS`), off the twin's own cells.
    raw, marks = _events_twin(zone, cells, owners, persons)
    scoped = _scoped(zone)
    out: "dict[str, list[str]]" = {}
    key_cells = cells[key]
    by_level = _level_rows(zone, key_cells)
    levels = _levels_by_spelling(zone)
    rank = _drawn_rank(key, key_cells, seed)
    wants_of: "dict[str, dict[str, list[_Want]]]" = {}
    for level_name in sorted(by_level):
        level = levels[level_name]
        rows_k = by_level[level_name]
        salt = key + _SEP + level_name
        for kind in ("numbers", "pairs"):
            entries = _object(level[kind]) if kind in level else {}
            for name in sorted(entries):
                entry = _object(entries[name])
                body = entry if kind == "numbers" else _object(entry["first"])
                scale = _text(body["scale"])
                own = level_name + _SEP + name
                wants = _number_wants(body, _object(entry["model"]), rows_k,
                                      _current(out, cells, scale) if scale else None, owners, times, seed,
                                      salt + _SEP + name, people, int(entry["cap"]), kind == "numbers",
                                      features if kind == "numbers" else None,
                                      together[own] if kind == "numbers" and own in together else None,
                                      raw if kind == "numbers" else None, marks if kind == "numbers" else None,
                                      together_starts[own] if kind == "numbers" and own in together_starts else None)
                scope = level_name if name in scoped else ""
                if name not in wants_of:
                    wants_of[name] = {}
                if scope not in wants_of[name]:
                    wants_of[name][scope] = []
                wants_of[name][scope] += wants
    _wants_beside_numbers(zone, by_level, levels, wants_of, {name: _current(out, cells, name) for name in wants_of
                                                             if "" in wants_of[name]}, rank, seed)
    for name in sorted(wants_of):
        have = _current(out, cells, name)
        written = [cell for cell in have]
        for scope in sorted(wants_of[name]):
            dealt = _numbers_dealt(wants_of[name][scope], have, rank)
            for row in dealt:
                written[row] = dealt[row]
        out[name] = written
    # ...each level's pairs joined again at the record's correlation of their parts (lane IN-4c).
    for level_name in sorted(by_level):
        level = levels[level_name]
        entries = _object(level["pairs"]) if "pairs" in level else {}
        for name in sorted(entries):
            if name in out:
                _pairs_rejoined(out[name], by_level[level_name], _object(entries[name]), seed,
                                key + _SEP + level_name + _SEP + name)
    _flags_dealt(zone, cells, out, by_level, levels, seed, rank, _unmodelled(rank, by_level))
    _gaps_written(zone, cells, out, by_level, levels, seed)
    _copies_written(zone, cells, out)
    return out


def _pairs_rejoined(written: "list[str]", rows_k: "list[int]", entry: "dict[str, typing.Any]", seed: int,
                    salt: str) -> None:
    """A level's pair cells, joined again so their two parts move together as the record's do (lane IN-4c).

    The deal keeps each pair cell whole, so the two parts move together
    only as the description's twin paired them: a rank agreement held to
    its published value, but a pairing whose correlation fell short of the
    real one (measured on the battery's charting table: 0.823 against
    0.852). Here the level's first parts stay where the deal put them and
    the second parts -- the same spellings, none made -- are dealt again
    by the rank of a normal score that carries the record's correlation of
    the two parts' normal scores (`corr`): the first part's normal score
    times `corr`, plus a fresh normal draw times the rest. The new pairing
    stands only where it keeps the count of cells whose first part is the
    larger, and its rank agreement lies within half the validator's window
    of the record's (`agreement`); otherwise, and for a pair under a top
    code, a scale label, or a record written before this lane, the cells
    stay as dealt. Changes ``written`` in place. Raises nothing.
    """
    if "agreement" not in entry or int(entry["cap"]) or _text(_object(entry["first"])["scale"]):
        return
    corr = float(entry["corr"])
    target = float(entry["agreement"])
    rows = [row for row in rows_k if pair_of(written[row]) is not None]
    if len(rows) < 3:
        return
    firsts: "dict[int, tuple[float, str]]" = {}
    seconds: "list[tuple[float, str]]" = []
    above_before = 0
    for row in rows:
        found = pair_of(written[row])
        if found is None:
            return
        first = plain_number(found[0])
        second = plain_number(found[1])
        if first is None or second is None:
            return
        firsts[row] = (first, found[0])
        seconds += [(second, found[1])]
        above_before += int(first > second)
    ordered = [row for _first, row in sorted((firsts[row][0], row) for row in rows)]
    state = inside_trajectories.stream_of(seed, inside_trajectories.name_salt(salt + _SEP + "rejoined"))
    rest = math.sqrt(max(0.0, 1.0 - corr * corr))
    scores: "dict[int, float]" = {}
    for place in range(len(ordered)):
        lead = chain_walk.normal_score((place + 0.5) / len(ordered))
        scores[ordered[place]] = corr * lead
    for row in sorted(rows):
        scores[row] = scores[row] + rest * inside_trajectories.next_normal(state)
    seconds = sorted(seconds)
    by_score = [row for _score, row in sorted((scores[row], row) for row in rows)]
    joined: "dict[int, tuple[float, str]]" = {}
    for place in range(len(by_score)):
        joined[by_score[place]] = seconds[place]
    above_after = 0
    for row in rows:
        above_after += int(firsts[row][0] > joined[row][0])
    agreement = parsing.rank_agreement([firsts[row][0] for row in rows], [joined[row][0] for row in rows])
    if above_after != above_before or abs(agreement - target) > parsing.RANK_AGREEMENT_WINDOW / 2.0:
        return
    for row in rows:
        written[row] = firsts[row][1] + "/" + joined[row][1]


def _largest_name(groups: "dict[str, typing.Any]") -> str:
    """The group of a number entry whose plain part holds the most cells (the first on a tie)."""
    best, most = "", -1
    for name in sorted(groups):
        marginal = _object(_object(groups[name])["marginal"])
        if int(marginal["plain"]) > most:
            best, most = name, int(marginal["plain"])
    if most < 0:
        raise KeyedError("The inside record's keyed zone is not a zone synthtwin wrote.")
    return best


def read_columns(zone: "dict[str, object]") -> "list[str]":
    """The columns the zone reads but does not write: the labels that split a later clock's gap, and the persons'
    facts its numbers read (lane FIXE1)."""
    out: "list[str]" = []
    for spec in (_list(zone["facts"]) if "facts" in zone else []):
        name = _text(_object(spec)["name"])
        if name not in out:
            out += [name]
    for event in (_list(zone["events"]) if "events" in zone else []):
        if _text(event) not in out:
            out += [_text(event)]
    for entry in _list(zone["levels"]):
        level = _object(entry)
        held = _object(level["gaps"]) if "gaps" in level else {}
        for name in sorted(held):
            gap = _object(held[name])
            label = _text(gap["split_by"]) if "split_by" in gap else ""
            if label and label not in out:
                out += [label]
    return out


def copy_columns(zone: "dict[str, object]") -> "list[str]":
    """The columns the zone writes by a copy's rule (their source's cells, not their own)."""
    return [_text(_object(rule)["column"]) for rule in _list(zone["copies"])]


def written_columns(zone: "dict[str, object]") -> "list[str]":
    """Every column the zone may write: the content columns, every copy and every later clock (never the persons)."""
    out: "list[str]" = []
    for name in _list(zone["content"]):
        out += [_text(name)]
    for rule in _list(zone["copies"]):
        out += [_text(_object(rule)["column"])]
    for pair in (_list(zone["gaps"]) if "gaps" in zone else []):
        name = _text(_list(pair)[0])
        if name not in out:
            out += [name]
    return out
