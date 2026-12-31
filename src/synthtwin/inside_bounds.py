"""The bounds between numbers of a row: one number never past another, and a count kept to one side of a cut (lane CLOCK-1).

WHAT WAS LOST. A monitored series is written as its summary beside the
case (the first and last pressure, the lowest and the highest, the minutes
under a threshold), and the relations zone draws each of those numbers on
the ones before it, so the twin keeps each one's distribution and their
correlations but not the rules every real row obeys: on lane COVER's
case_clocks table at 20,000 rows the twin's first or last pressure lay
outside its own lowest to highest on 10 % of the cases, and its minutes
under 65 disagreed with its lowest pressure (minutes counted where the
lowest never fell under 65, or none where it did) on 18 %. Code that
counts episodes from the summary and code that reads the lowest value then
disagree on the twin, where they agree on every row of the real table.

WHAT THE ZONE KEEPS (`zone_of`, on the ties' rows, `inside_dates.tie_rows`),
a rule a pair, never a value of a row:

* an ORDER between two modelled numbers: the first never above the second
  on any row holding both (at least `LEAST_ROWS` of them), and the two
  differ on some row, where it is a rule of the rows and not of the two
  ranges: the real rows reach its edge -- at least `ORDER_LEAST_TIES` of
  them hold the two equal (a series whose lowest is its first reading, a
  scale whose total is one item's score) -- or two values drawn apart from
  the two columns would break it on at least `ORDER_LEAST_BROKEN` of those
  rows. An age never above a systolic pressure on a cohort's 20,000 rows
  (no row equal, the nearest four apart, one pair in 1,400 drawn apart
  crossing) is an order of the two ranges, and a twin keeps it by its two
  distributions alone;
* a CUT: a count of whole numbers from nought (or a label of two levels)
  is above nought (or at one level) on exactly the rows where a modelled
  number of at least `CUT_LEAST_VALUES` values stands on one side of a
  cut -- minutes under 65 counted exactly where the lowest pressure is
  under 65 -- with at least `CUT_LEAST_SIDE` rows on each side. The cut is
  kept as the middle of the two real values either side of it.

HOW THE TWIN HOLDS THEM (`held`, after every zone that writes a number).
No value is made: a column's cells are only exchanged between rows, so
each column keeps every value and spelling it had, its distribution exact
-- but for a cut whose two sides the twin holds on different numbers of
rows, where each row left over takes a cell its column already writes for
its side (its nought, or its smallest count above nought).
Each ordered column, in the table's order, is held to the columns before
it that bound it: a row past its bounds exchanges its cell with the row
whose value is nearest it among those that fit inside this row's bounds and
whose own bounds take this row's value (`_exchanged`). Then each cut's count
(or label) is exchanged between the rows standing on the wrong side of it,
the largest counts to the rows furthest past the cut, where both rows' own
orders take the exchanged values. A row no exchange can mend keeps its
cells. Nothing else of the twin moves.

AND A TOTAL EQUAL TO THE SUM OF ITS ITEMS (lane VALUES; `_sums`, `_sums_held`,
at the end of this module): a questionnaire's total held to its items on the
twin by exchanges of the total's and the items' cells, a sum written only on a
row no exchange can mend.

The module reads no file and imports no random source: the exchanges are a
fixed function of the twin's cells and the zone.
"""

import dataclasses
import typing

from synthtwin import inside_dates

ZONE = "bounds"
VERSION = 1
# The switches: held on the twin, and looked for on the protected computer, only where they are on -- the zone as a
# whole, and its orders alone (lane GATE-1 holds an order between two numbers of a row in the relations zone's own
# draw, `inside_relations.held_in_bounds`; where both lanes land, one of the two order holds is switched off here).
BOUNDS_HELD = True
ORDERS_HELD = True
LEAST_ROWS = 400
SCREEN = 256
SCREEN_LEAST = 32
# The rows holding a pair's two numbers equal, or the rows two values drawn apart from its columns would put out of
# order (`_apart`), for its order to be read as a rule of the rows.
ORDER_LEAST_TIES = 10
ORDER_LEAST_BROKEN = 50.0
CUT_LEAST_VALUES = 20
CUT_LEAST_SIDE = 40
# The rows a row past its bounds looks through for its exchange, nearest value first, before it is left as it is.
LOOK_MOST = 1000
# ...and, where no exchange of two rows mends it, the rows each place of a trade of three is looked for over.
ROTATE_MOST = 50
# The most pairs a table is screened for (number by number), so a wide table costs a bounded time; the most pairs the
# screen passes on to be read on every row; the most columns' values held at once while they are.
PAIRS_MOST = 250_000
ORDER_CANDIDATES_MOST = 2000
ORDER_HELD_MOST = 16


class BoundsError(ValueError):
    """A refusal of the bounds zone, in plain words naming columns and reasons, never a value."""


def _object(value: object) -> "dict[str, object]":
    if not isinstance(value, dict):
        raise BoundsError("The bounds zone is damaged: an object is missing where the zone keeps one.")
    return typing.cast("dict[str, object]", value)


def _word(value: object) -> str:
    if not isinstance(value, str):
        raise BoundsError("The bounds zone is damaged: a word is missing where the zone keeps one.")
    return value


def _list(value: object) -> "list[object]":
    if not isinstance(value, list):
        raise BoundsError("The bounds zone is damaged: a list is missing where the zone keeps one.")
    return typing.cast("list[object]", value)


def _float(value: object) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise BoundsError("The bounds zone is damaged: a number is missing where the zone keeps one.")
    return float(value)


def _bare(cell: object) -> str:
    if not isinstance(cell, str):
        raise TypeError("synthtwin reads a table's cells as text only.")
    return cell.strip()


def _value(cell: object) -> "float | None":
    """A cell's number where the whole cell is one plain finite number (`inside_dates`' own reading), else None."""
    return inside_dates.plain_value(cell)


def _spread(count: int, most: int) -> "list[int]":
    if count <= most:
        return list(range(count))
    return [(k * count) // most for k in range(most)]


# -- what the zone keeps (on the protected computer) -------------------------------------------------------------


def _values(source: "inside_dates.TieSource", places: "list[int]") -> "list[float | None]":
    return inside_dates.source_values(source, places)


def _ordered(first: "list[float | None]", second: "list[float | None]") -> "tuple[int, bool, int]":
    """The rows holding both, whether the first is never above the second on them and below it on one, and the rows
    holding the two equal."""
    both = ties = 0
    below = False
    for at in range(len(first)):
        a, b = first[at], second[at]
        if a is None or b is None:
            continue
        if a > b:
            return both, False, ties
        both += 1
        if a < b:
            below = True
        else:
            ties += 1
    return both, below, ties


def _orders(numbers: "list[inside_dates.TieSource]", rows: int) -> "list[list[str]]":
    """Each ordered pair of numbers the ties' rows hold in order (the first never above the second), read first on
    `SCREEN` spread rows -- where the pair must keep its order and meet its edge (two values equal, or the two columns
    crossing when drawn apart: a pair of two ranges that never meet is dropped there, so a wide table's many columns
    of distant ranges cost a screen each) -- then, at most `ORDER_CANDIDATES_MOST` pairs in the table's order, on every
    row, each column's values read once a pair and at most `ORDER_HELD_MOST` columns held at once."""
    screen = _spread(rows, SCREEN)
    looked: "dict[str, list[float | None]]" = {}
    ends: "dict[str, tuple[float, float]]" = {}
    for source in numbers:
        looked[source.name] = _values(source, screen)
        present = [value for value in looked[source.name] if value is not None]
        ends[source.name] = (min(present), max(present)) if present else (0.0, 0.0)
    survivors: "list[tuple[int, int]]" = []
    for i in range(len(numbers)):
        for j in range(len(numbers)):
            if i == j or len(survivors) >= ORDER_CANDIDATES_MOST:
                continue
            first, second = looked[numbers[i].name], looked[numbers[j].name]
            both, below, ties = _ordered(first, second)
            if both < SCREEN_LEAST or not below:
                continue
            # ...the screen's own order holds; its rows meet the edge (two values equal, or the ranges overlapping and
            # crossing when drawn apart); every row decides.
            if ties > 0 or (ends[numbers[i].name][1] > ends[numbers[j].name][0] and _apart(first, second) > 0.0):
                survivors += [(i, j)]
    if not survivors:
        return []
    places = list(range(rows))
    whole: "dict[int, list[float | None]]" = {}
    out: "list[list[str]]" = []
    for i, j in survivors:
        for k in (i, j):
            if k not in whole:
                if len(whole) >= ORDER_HELD_MOST:
                    whole = {kept: whole[kept] for kept in (i, j) if kept in whole}
                whole[k] = _values(numbers[k], places)
        both, below, ties = _ordered(whole[i], whole[j])
        if both < LEAST_ROWS or not below:
            continue
        if not _a_rule(both, ties, _apart(whole[i], whole[j]) if ties < ORDER_LEAST_TIES else 0.0):
            continue
        out += [[numbers[i].name, numbers[j].name]]
    return out


def _a_rule(both: int, ties: int, apart: float) -> bool:
    """Whether an order every one of `both` rows keeps is a rule of the rows: at least `ORDER_LEAST_TIES` of them on its
    edge (`ties`), or at least `ORDER_LEAST_BROKEN` of them crossed by two values drawn apart (`apart`, a share)."""
    return ties >= ORDER_LEAST_TIES or apart * both >= ORDER_LEAST_BROKEN


def _apart(first: "list[float | None]", second: "list[float | None]") -> float:
    """The share of pairs of a first column's value and a second's, each drawn from its own rows apart, in which the
    first is above the second (both columns sorted and walked once)."""
    lows = sorted([value for value in first if value is not None])
    highs = sorted([value for value in second if value is not None])
    if not lows or not highs:
        return 0.0
    above = 0
    at = 0
    for value in lows:
        while at < len(highs) and highs[at] < value:
            at += 1
        above += at
    return above / (len(lows) * len(highs))


def _counts(values: "list[float | None]") -> bool:
    """Whether a number is a count from nought: whole numbers, none below nought, nought among them and above it."""
    nought = above = False
    for value in values:
        if value is None:
            continue
        if value < 0 or value != int(value):
            return False
        if value == 0:
            nought = True
        else:
            above = True
    return nought and above


def _sides(states: "list[bool | None]", by: "list[float | None]", least: int = CUT_LEAST_SIDE) -> "tuple[str, float] | None":
    """The side and cut of a number the states follow exactly (above nought, or the second level, exactly where the
    number stands under the cut: 'below'; over it: 'above'), with at least `least` rows each side; None."""
    on_low = on_high = off_low = off_high = 0.0
    on = off = 0
    for at in range(len(states)):
        state, value = states[at], by[at]
        if state is None or value is None:
            continue
        if state:
            on_low = value if on == 0 or value < on_low else on_low
            on_high = value if on == 0 or value > on_high else on_high
            on += 1
        else:
            off_low = value if off == 0 or value < off_low else off_low
            off_high = value if off == 0 or value > off_high else off_high
            off += 1
    if on < least or off < least:
        return None
    if on_high < off_low:
        return "below", (on_high + off_low) / 2.0
    if off_high < on_low:
        return "above", (off_high + on_low) / 2.0
    return None


def _states(source: "inside_dates.TieSource", places: "list[int]") -> "tuple[list[bool | None], str] | None":
    """Each row's state of a candidate of a cut: a count's (above nought), or a two-level label's (its second level
    in the order the zone met them), with the level a state True writes ("" for a count); None for any other column."""
    if source.kind == "number":
        values = _values(source, places)
        if not _counts(values):
            return None
        return [None if value is None else value > 0 for value in values], ""
    if len(source.levels) != 2:
        return None
    spellings = inside_dates.source_spellings(source, places)
    first, second = _bare(source.levels[0]), _bare(source.levels[1])
    if not first or not second:
        return None
    states: "list[bool | None]" = []
    for spelling in spellings:
        states += [True if spelling == second else (False if spelling == first else None)]
    return states, second


def _cuts(sources: "list[inside_dates.TieSource]", numbers: "list[inside_dates.TieSource]",
          rows: int) -> "list[dict[str, object]]":
    """Each count or two-level label whose state a number's cut decides on every row both hold (`_sides`), read first
    on `SCREEN` spread rows and then on every row; one cut a column (the first number in the table's order)."""
    screen = _spread(rows, SCREEN)
    places = list(range(rows))
    wide: "list[inside_dates.TieSource]" = []
    looked: "dict[str, list[float | None]]" = {}
    for source in numbers:
        values = _values(source, screen)
        if len(set([value for value in values if value is not None])) >= CUT_LEAST_VALUES:
            wide += [source]
            looked[source.name] = values
    out: "list[dict[str, object]]" = []
    for source in sources:
        screened = _states(source, screen)
        if screened is None:
            continue
        whole_states: "tuple[list[bool | None], str] | None" = None
        for by in wide:
            if by.name == source.name:
                continue
            # ...the screen drops a number the states cross on it (one row each side is enough to see a crossing);
            # a screen holding one side alone decides nothing.
            seen = [screened[0][at] for at in range(len(screen)) if looked[by.name][at] is not None]
            if True in seen and False in seen and _sides(screened[0], looked[by.name], 1) is None:
                continue
            if whole_states is None:
                whole_states = _states(source, places)
            if whole_states is None:
                break
            by_values = _values(by, places)
            read = sum(1 for at in range(rows) if whole_states[0][at] is not None and by_values[at] is not None)
            if read < LEAST_ROWS:
                continue
            found = _sides(whole_states[0], by_values)
            if found is None:
                continue
            out += [{"column": source.name, "by": by.name, "side": found[0], "cut": found[1],
                     "level": whole_states[1], "other": "" if not whole_states[1] else _bare(source.levels[0])}]
            break
    return out


def zone_of(sources: "list[inside_dates.TieSource]", rows: int) -> "dict[str, object] | None":
    """The bounds zone of the ties' sources (`inside_dates.TieSource`, each column's cells on the same `rows` rows),
    or None where it holds no order and no cut, or the switch is off.

    `order` is the modelled columns' names in the table's order (the order
    the twin holds them in). Deterministic: a fixed function of its
    inputs. A table of more than `PAIRS_MOST` pairs of numbers is not
    looked at (None). Raises what the sources' readers raise on a damaged
    source.
    """
    if not BOUNDS_HELD or rows < LEAST_ROWS:
        return None
    ranked = sorted([(source.place, at) for at, source in enumerate(sources)])
    ordered = [sources[at] for _place, at in ranked]
    numbers = [source for source in ordered if source.kind == "number"]
    if len(numbers) * len(numbers) > PAIRS_MOST:
        return None
    orders = _orders(numbers, rows) if len(numbers) >= 2 and ORDERS_HELD else []
    cuts = _cuts(ordered, numbers, rows) if numbers else []
    # ...and each total equal to the sum of its items (lane VALUES), written only where one stands, so a zone with none
    # is the same bytes as before.
    sums = _sums(ordered, rows)
    if not orders and not cuts and not sums:
        return None
    zone: "dict[str, object]" = {"version": VERSION, "order": [source.name for source in ordered], "orders": orders,
                                 "cuts": cuts}
    if sums:
        zone[SUM_KEY] = sums
    return zone


# -- how the twin holds them -------------------------------------------------------------------------------------


def columns_of(zone: "dict[str, object]") -> "list[str]":
    """Every column `held` reads, once each, in the zone's order ([] for a zone of another version or none)."""
    found = _object(zone)
    if "version" not in found or found["version"] != VERSION or not BOUNDS_HELD:
        return []
    named: "set[str]" = set()
    for pair in _list(found["orders"]):
        for name in _list(pair):
            named = named | {_word(name)}
    for cut in _list(found["cuts"]):
        entry = _object(cut)
        named = named | {_word(entry["column"]), _word(entry["by"])}
    for total, items in sum_rules(found):
        named = named | {total} | set(items)
    return [_word(name) for name in _list(found["order"]) if _word(name) in named]


def tied_columns(zone: "dict[str, object]") -> "list[list[str]]":
    """The columns that the zone's orders and totals tie to one another on a row, group by group, a column in one group alone
    ([] for a zone of another version or none)."""
    found = _object(zone)
    if "version" not in found or found["version"] != VERSION or not BOUNDS_HELD:
        return []
    groups: "list[list[str]]" = []
    for rule in [[_word(name) for name in _list(pair)] for pair in _list(found["orders"])] + [
            [total, *items] for total, items in sum_rules(found)]:
        joined = [name for group in groups if any(name in rule for name in group) for name in group]
        groups = [group for group in groups if not any(name in rule for name in group)] + [
            joined + [name for name in rule if name not in joined]]
    return groups


def cut_columns(zone: "dict[str, object]") -> "list[str]":
    """Every column a cut of the zone reads or exchanges (its count or label and its number), once each, in the zone's
    order ([] for a zone of another version or none)."""
    found = _object(zone)
    if "version" not in found or found["version"] != VERSION or not BOUNDS_HELD:
        return []
    named: "set[str]" = set()
    for cut in _list(found["cuts"]):
        entry = _object(cut)
        named = named | {_word(entry["column"]), _word(entry["by"])}
    return [_word(name) for name in _list(found["order"]) if _word(name) in named]


def _bounds_at(row: int, lows: "list[list[float | None]]", highs: "list[list[float | None]]") -> "tuple[float, float]":
    """A row's room: the largest of its lower bounds and the smallest of its upper ones (an absent one is no bound)."""
    low = -float("inf")
    high = float("inf")
    for column in lows:
        value = column[row]
        if value is not None and value > low:
            low = value
    for column in highs:
        value = column[row]
        if value is not None and value < high:
            high = value
    return low, high


def _places_in(sorted_values: "list[float]", low: float, high: float, from_high: bool, most: int) -> range:
    """The places of the column's sorted values inside [low, high], at most `most`, from the high end or the low end
    (a range, walked only as far as a caller reads it)."""
    first = _first_at_least(sorted_values, low)
    last = _first_above(sorted_values, high) - 1
    if first > last:
        return range(0)
    count = min(most, last - first + 1)
    return range(last, last - count, -1) if from_high else range(first, first + count)


def _exchanged(cells: "list[str]", values: "list[float | None]", lows: "list[list[float | None]]",
               highs: "list[list[float | None]]") -> int:
    """Hold one column inside its bounds by exchanging cells between rows (`cells` and `values` changed in place); the
    rows moved.

    A row past its room (`_bounds_at`) takes the cell, among the rows whose
    value fits inside its room, of the value nearest its own whose row's
    room takes its value, looked for over at most `LOOK_MOST` rows nearest
    the room's violated end; the most constrained rows first (the narrowest
    room). Where no such row takes its value, three rows trade around
    (`_rotated`: the row takes a second row's cell, the second a third's,
    the third the row's). A row none of these fits keeps its cell. Every
    value and spelling of the column stays: only their rows change."""
    present = [row for row in range(len(values)) if values[row] is not None]
    if not present:
        return 0
    ranked = sorted([(typing.cast(float, values[row]), row) for row in present])
    order = [row for _value, row in ranked]
    sorted_values = [value for value, _row in ranked]
    position: "dict[int, int]" = {}
    for at in range(len(order)):
        position[order[at]] = at
    past: "list[tuple[float, int]]" = []
    for row in present:
        low, high = _bounds_at(row, lows, highs)
        value = typing.cast(float, values[row])
        if value < low or value > high:
            past += [(high - low, row)]
    moved = 0
    for _width, row in sorted(past):
        value = typing.cast(float, values[row])
        low, high = _bounds_at(row, lows, highs)
        if low <= value <= high or low > high:
            continue
        exchanged = False
        for place in _places_in(sorted_values, low, high, value > high, LOOK_MOST):
            other = order[place]
            if other == row:
                continue
            other_low, other_high = _bounds_at(other, lows, highs)
            if not other_low <= value <= other_high:
                continue
            # ...exchange the two rows' cells (and values): the multiset of the column is unchanged.
            cells[row], cells[other] = cells[other], cells[row]
            values[row], values[other] = values[other], values[row]
            at_row = position[row]
            order[place], order[at_row] = row, other
            position[row], position[other] = place, at_row
            moved += 1
            exchanged = True
            break
        if not exchanged and _rotated(row, cells, values, lows, highs, sorted_values, order, position):
            moved += 1
    return moved


def _rotated(row: int, cells: "list[str]", values: "list[float | None]", lows: "list[list[float | None]]",
             highs: "list[list[float | None]]", sorted_values: "list[float]", order: "list[int]",
             position: "dict[int, int]") -> bool:
    """Three rows trading around, where no exchange of two holds a row inside its room: the row takes a second row's
    cell that fits its room, the second a third's that fits the second's, and the third the row's own, which must fit
    the third's room; each looked for over at most `ROTATE_MOST` rows nearest the violated end of the room it fills.
    Whether a trade was made (`cells`, `values`, `order` and `position` changed in place)."""
    value = typing.cast(float, values[row])
    low, high = _bounds_at(row, lows, highs)
    for second_place in _places_in(sorted_values, low, high, value > high, ROTATE_MOST):
        second = order[second_place]
        if second == row:
            continue
        second_value = typing.cast(float, values[second])
        second_low, second_high = _bounds_at(second, lows, highs)
        # ...the second row's room, without its own value, read on the side the row's value leaves.
        for third_place in _places_in(sorted_values, second_low, second_high, value < second_low, ROTATE_MOST):
            third = order[third_place]
            if third in (row, second):
                continue
            third_low, third_high = _bounds_at(third, lows, highs)
            if not third_low <= value <= third_high:
                continue
            third_value = typing.cast(float, values[third])
            if not second_low <= third_value <= second_high or not low <= second_value <= high:
                continue
            row_text, second_text, third_text = cells[row], cells[second], cells[third]
            cells[row], cells[second], cells[third] = second_text, third_text, row_text
            values[row], values[second], values[third] = second_value, third_value, value
            row_place = position[row]
            order[second_place], order[third_place], order[row_place] = row, second, third
            position[row], position[second], position[third] = second_place, third_place, row_place
            return True
    return False


def _first_at_least(ordered: "list[float]", value: float) -> int:
    low, high = 0, len(ordered)
    while low < high:
        middle = (low + high) // 2
        if ordered[middle] < value:
            low = middle + 1
        else:
            high = middle
    return low


def _first_above(ordered: "list[float]", value: float) -> int:
    low, high = 0, len(ordered)
    while low < high:
        middle = (low + high) // 2
        if ordered[middle] <= value:
            low = middle + 1
        else:
            high = middle
    return low


def _on_side(value: float, side: str, cut: float) -> bool:
    return value < cut if side == "below" else value > cut


def _cut_held(cells: "list[str]", by: "list[float | None]", entry: "dict[str, object]",
              lows: "list[list[float | None]]", highs: "list[list[float | None]]") -> int:
    """Hold one cut by exchanging the column's cells between the rows on the wrong side of it (`cells` changed in
    place); the exchanges made. A count's cells above nought (a label's level) go to the rows whose number stands past
    the cut, the largest count to the row furthest past it; each exchange only where both rows' own orders (`lows`,
    `highs`, the column's bounds) take the values they receive."""
    side, cut, level = _word(entry["side"]), _float(entry["cut"]), _word(entry["level"])
    on: "list[tuple[float, int]]" = []
    off: "list[tuple[float, int]]" = []
    values: "list[float | None]" = []
    for row in range(len(cells)):
        cell = cells[row]
        mark = by[row]
        number: "float | None" = None
        if level:
            bare = _bare(cell)
            state: "bool | None" = True if bare == level else (False if bare == _word(entry["other"]) else None)
        else:
            number = _value(cell)
            state = None if number is None else number > 0
        values += [number]
        if state is None or mark is None:
            continue
        past = _on_side(mark, side, cut)
        if state and not past:
            on += [(-(number if number is not None else 1.0), row)]
        elif past and not state:
            off += [(mark if side == "below" else -mark, row)]
    givers = [row for _key, row in sorted(on)]
    takers = [row for _key, row in sorted(off)]
    made = 0
    used: "set[int]" = set()
    given: "set[int]" = set()
    # ...each giver looks from the first taker not yet used, at most `LOOK_MOST` takers on, so the walk is linear in
    # the rows (release 40's outside review, item 11: every giver had walked every taker from the first).
    first_free = 0
    for giver in givers:
        while first_free < len(takers) and takers[first_free] in used:
            first_free += 1
        for taker in takers[first_free:first_free + LOOK_MOST]:
            if taker in used:
                continue
            if not level and (lows or highs):
                give, take = values[giver], values[taker]
                low, high = _bounds_at(taker, lows, highs)
                other_low, other_high = _bounds_at(giver, lows, highs)
                if give is None or take is None or not low <= give <= high or not other_low <= take <= other_high:
                    continue
            cells[giver], cells[taker] = cells[taker], cells[giver]
            values[giver], values[taker] = values[taker], values[giver]
            used |= {taker}
            given |= {giver}
            made += 1
            break
    # ...and where the two sides hold different numbers of such rows (the twin's number past the cut on more rows, or
    # fewer, than its count above nought), each row left takes a cell the column already writes for the side it
    # stands on: nought (or the other level) on a row short of the cut, the smallest count above nought (or the
    # level) on a row past it, where the row's own orders take it.
    nought, least = _side_cells(cells, values, level, _word(entry["other"]))
    taking = set(takers)
    for row in [giver for giver in givers if giver not in given] + [taker for taker in takers if taker not in used]:
        wanted = least if row in used or row in taking else nought
        if wanted is None:
            continue
        text, number = wanted
        if not level and (lows or highs):
            low, high = _bounds_at(row, lows, highs)
            if number is None or not low <= number <= high:
                continue
        cells[row] = text
        values[row] = number
        made += 1
    return made


def _side_cells(cells: "list[str]", values: "list[float | None]", level: str,
                other: str) -> "tuple[tuple[str, float | None] | None, tuple[str, float | None] | None]":
    """A cell the column writes for each side of a cut, as written, with its number (None for a label): a count's
    nought and its smallest count above nought, a label's other level and its level; None for a side it never writes."""
    nought: "tuple[str, float | None] | None" = None
    least: "tuple[str, float | None] | None" = None
    for row in range(len(cells)):
        if level:
            bare = _bare(cells[row])
            if bare == other and nought is None:
                nought = (cells[row], None)
            if bare == level and least is None:
                least = (cells[row], None)
            continue
        number = values[row]
        if number is None:
            continue
        if number == 0 and nought is None:
            nought = (cells[row], number)
        if number > 0 and (least is None or (least[1] is not None and number < least[1])):
            least = (cells[row], number)
    return nought, least


def held(zone: "dict[str, object]", cells: "dict[str, list[str]]", rows: int,
         exclude: "typing.Collection[str]" = ()) -> "dict[str, list[str]]":
    """The twin's columns a bound moves, each with its cells exchanged between rows so every order and cut of the zone
    holds where an exchange can make it hold (lane CLOCK-1); only the columns that move.

    `cells` holds the twin's cells of every column `columns_of` names; an
    order or cut naming a column missing from it is left as it stands, and
    so is one that would move a column of `exclude` (a column each person
    holds one value of, or one another zone writes by its own rule: its
    cells exchanged between two persons' rows would break that rule).
    Orders first (where `ORDERS_HELD`), each column in the zone's order
    held to the columns before it (`_exchanged`), a row no exchange mends
    taking its bound's own cell (`_clamped`); then each cut (`_cut_held`); then each total to its items
    (`_sums_held`, lane VALUES). No cell is made: each column of an order
    keeps every cell it had, and a cut's column every cell but on the rows
    its two sides' numbers differ by; a total's column every cell but on
    the rows whose items add up to a total no exchange can bring them.
    Deterministic: a fixed function of the zone and the cells. Raises
    BoundsError on a damaged zone.
    """
    found = _object(zone)
    if "version" not in found or found["version"] != VERSION or not BOUNDS_HELD:
        return {}
    order = [_word(name) for name in _list(found["order"])]
    place_of: "dict[str, int]" = {}
    for at in range(len(order)):
        place_of[order[at]] = at
    pairs: "list[tuple[str, str]]" = []
    for pair in _list(found["orders"]) if ORDERS_HELD else []:
        items = _list(pair)
        if len(items) == 2 and _word(items[0]) in cells and _word(items[1]) in cells:
            if len(cells[_word(items[0])]) == rows and len(cells[_word(items[1])]) == rows:
                pairs += [(_word(items[0]), _word(items[1]))]
    working: "dict[str, list[str]]" = {}
    numbers: "dict[str, list[float | None]]" = {}
    changed: "set[str]" = set()
    # ...each ordered column held to the columns before it.
    for name in order:
        lows = [first for first, second in pairs if second == name and place_of[first] < place_of[name]]
        highs = [second for first, second in pairs if first == name and place_of[second] < place_of[name]]
        if (not lows and not highs) or name in exclude:
            continue
        values = list(_numbers_of(numbers, working, cells, name))
        own = list(cells[name])
        if _exchanged(own, values, [_numbers_of(numbers, working, cells, low) for low in lows],
                      [_numbers_of(numbers, working, cells, high) for high in highs]):
            working[name] = own
            numbers[name] = values
            changed = changed | {name}
    # ...and a row no exchange mends (the twin holds more first readings above 115 than highest readings: its two
    # columns' values cannot be paired so) takes, in the later column, the earlier column's own cell at its bound (a
    # series whose highest is its first reading, as real series often are).
    for name in order:
        lows = [first for first, second in pairs if second == name and place_of[first] < place_of[name]]
        highs = [second for first, second in pairs if first == name and place_of[second] < place_of[name]]
        if (not lows and not highs) or name in exclude:
            continue
        values = _numbers_of(numbers, working, cells, name)
        texts = [working[bound] if bound in working else cells[bound] for bound in lows + highs]
        bounds = [_numbers_of(numbers, working, cells, bound) for bound in lows + highs]
        if not _out_of_bounds(values, bounds[:len(lows)], bounds[len(lows):]):
            continue
        own = list(working[name] if name in working else cells[name])
        values = list(values)
        if _clamped(own, values, bounds, texts, len(lows)):
            working[name] = own
            numbers[name] = values
            changed = changed | {name}
    for entry in _cuts_in_order([_object(cut) for cut in _list(found["cuts"])]):
        name, by = _word(entry["column"]), _word(entry["by"])
        if name not in cells or by not in cells or len(cells[name]) != rows or len(cells[by]) != rows:
            continue
        if name in exclude:
            continue
        own = list(working[name] if name in working else cells[name])
        lows = [first for first, second in pairs if second == name]
        highs = [second for first, second in pairs if first == name]
        if _cut_held(own, _numbers_of(numbers, working, cells, by), entry,
                     [_numbers_of(numbers, working, cells, low) for low in lows],
                     [_numbers_of(numbers, working, cells, high) for high in highs]):
            working[name] = own
            if name in numbers:
                del numbers[name]
            changed = changed | {name}
    # ...and each total held to its items, last (lane VALUES): a total or an item of `exclude` leaves the rule as it
    # stands, and an item an order or a cut of this zone ties to a column outside the rule is never exchanged (that
    # bound would break; an order between the rule's own columns holds wherever the sum does, its items whole and
    # none below nought, and is no reason to keep an item still).
    links: "list[tuple[str, str]]" = list(pairs)
    for found_cut in _list(found["cuts"]):
        cut = _object(found_cut)
        links += [(_word(cut["column"]), _word(cut["by"]))]
    for total, addends in sum_rules(found):
        named = [total] + addends
        if any(each not in cells or len(cells[each]) != rows or each in exclude for each in named):
            continue
        tied = {first for first, second in links if second not in named} | {
            second for first, second in links if first not in named}
        written, parts, _made = _sums_held(
            working[total] if total in working else cells[total],
            [working[addend] if addend in working else cells[addend] for addend in addends],
            [addend not in tied for addend in addends],
        )
        moved: "list[tuple[str, list[str]]]" = [(total, written)] + list(zip(addends, parts))
        for each, now in moved:
            if now != (working[each] if each in working else cells[each]):
                working[each] = now
                if each in numbers:
                    del numbers[each]
                changed = changed | {each}
    return {name: working[name] for name in order if name in changed}


def _cuts_in_order(cuts: "list[dict[str, object]]") -> "list[dict[str, object]]":
    """The cuts, each one whose column another cut reads as its number held before that one (release 40's outside
    review, item 9: minutes under a cut held after the flag read on them broke the flag's cut); otherwise in the
    zone's order, and where cuts read one another in a ring, the first left in the zone's order."""
    left = list(cuts)
    out: "list[dict[str, object]]" = []
    while left:
        chosen = 0
        for at in range(len(left)):
            reads = _word(left[at]["by"])
            if not [other for other in left if other is not left[at] and _word(other["column"]) == reads]:
                chosen = at
                break
        out += [left[chosen]]
        left = left[:chosen] + left[chosen + 1:]
    return out


def _clamped(cells: "list[str]", values: "list[float | None]", bounds: "list[list[float | None]]",
             texts: "list[list[str]]", lows: int) -> int:
    """Each row past its room taking the cell of the column that sets the room's end it passes (`bounds[:lows]` the
    lower bounds, the rest the upper, `texts` their cells), where that cell stays inside the room's other end;
    `cells` and `values` changed in place. The rows changed. Only a cell written in a form the column itself writes is
    taken -- one of its own spellings, or a plain number of as many decimals as some cell of it holds (`_form_of`;
    release 40's outside review, item 3: another column's `1.5` had been written into a count). A column the
    description top-codes under Safe Harbor is never handed here (`cli._bounds_held`)."""
    made = 0
    own = set(cells)
    forms: "set[int]" = set()
    for cell in own:
        form = _form_of(cell)
        if form is not None:
            forms |= {form}
    for row in range(len(values)):
        value = values[row]
        if value is None:
            continue
        low, high = _bounds_at(row, bounds[:lows], bounds[lows:])
        if low <= value <= high or low > high:
            continue
        wanted = low if value < low else high
        for at in range(len(bounds)):
            bound = bounds[at][row]
            text = texts[at][row]
            form = _form_of(text)
            if (bound is not None and bound == wanted and (at < lows) == (value < low)
                    and (text in own or (form is not None and form in forms))):
                cells[row] = texts[at][row]
                values[row] = bound
                made += 1
                break
    return made


def _form_of(cell: object) -> "int | None":
    """The decimals a plain number is written with (`-12` 0, `3.50` 2), None for any other text (an exponent, a unit,
    a word, a comma)."""
    bare = _bare(cell)
    figures = 0
    decimals = -1
    for place in range(1 if bare[:1] == "-" else 0, len(bare)):
        character = bare[place]
        if "0" <= character <= "9":
            if decimals >= 0:
                decimals += 1
            else:
                figures += 1
        elif character == "." and decimals < 0 and figures:
            decimals = 0
        else:
            return None
    if not figures or decimals == 0:
        return None
    return max(decimals, 0)


def _out_of_bounds(values: "list[float | None]", lows: "list[list[float | None]]",
                   highs: "list[list[float | None]]") -> bool:
    """Whether any row of a column stands past its room (`_bounds_at`)."""
    for row in range(len(values)):
        value = values[row]
        if value is None:
            continue
        low, high = _bounds_at(row, lows, highs)
        if value < low or value > high:
            return True
    return False


def _numbers_of(numbers: "dict[str, list[float | None]]", working: "dict[str, list[str]]",
                cells: "dict[str, list[str]]", name: str) -> "list[float | None]":
    """A column's numbers as its cells now stand (the cells `held` changed, else the twin's), read once and kept in
    `numbers` until the column's cells change."""
    if name not in numbers:
        numbers[name] = [_value(cell) for cell in (working[name] if name in working else cells[name])]
    return numbers[name]


# -- a total equal to the sum of its items (lane VALUES) ---------------------------------------------------------
#
# WHAT WAS LOST. A questionnaire writes its items and their total (the nine PHQ-9 items and the PHQ-9 total; GAD-7,
# the Oswestry index, a Glasgow coma score's three parts and their sum). The relations zone draws the total from its
# fitted relation to the items, so the twin kept every item's and the total's distribution and their correlation
# (0.996 with the sum) but not the rule every real row obeys: on the catalogue's patient-reported table at 20,000
# rows the total was not the sum of its nine items on 1,380 rows (6.9 %), off by 1.05 points where it was not. Code
# that checks the total against its items (an `assert`) stopped on the twin, and a total recomputed from the items
# disagreed with the one written on 7 % of rows.
#
# WHAT THE ZONE KEEPS (`_sums`, on the ties' rows): a rule naming columns, never a value -- a column of whole numbers
# equal, on every row holding it and its items (at least `LEAST_ROWS` of them), to the sum of the columns of whole
# numbers written right before it in the table (or right after it), two to `SUM_ITEMS_MOST` of them; the fewest items
# that make it, read first on `SCREEN` rows. A rule naming a column another rule names is not kept, nor is that other
# (a subtotal that is also an item of the total after it: an exchange holding one would break the other).
#
# HOW THE TWIN HOLDS IT (`_sums_held`, after the orders and the cuts): on the rows holding the total and every item
# as whole numbers, (1) the total's cells are exchanged among the rows whose total is not their items' sum, each such
# row taking, in row order, a total cell equal to its sum where one is free among them; (2) on the rows still apart,
# an item's cells are exchanged between a row whose total is above its sum and one whose total is below, wherever the
# two cells' difference closes some of both gaps, the item columns in the table's order; both keep every column's
# cells, so every count the description publishes stands. (3) A row no exchange mends -- the twin's items add up to a
# total its total column does not hold -- takes its sum, written as a whole number as the column writes them: the one
# place a value is made, and it moves the total's published counts by those rows (validate says so where it does).
SUMS_HELD = True
SUM_ITEMS_MOST = 40
SUM_PASSES = 3
SUM_KEY = "sums"


def _whole(value: "float | None") -> "int | None":
    """A plain number as a whole number where it is one (and within binary64's exact integers), else None."""
    if value is None or value != value or abs(value) >= 9007199254740992.0 or value != int(value):
        return None
    return int(value)


def _all_whole(values: "list[float | None]") -> bool:
    """Whether a column's present values are whole numbers, at least one present and not all equal."""
    seen: "set[int]" = set()
    for value in values:
        if value is None:
            continue
        whole = _whole(value)
        if whole is None:
            return False
        seen = seen | {whole}
    return len(seen) >= 2


def _sum_holds(total: "list[float | None]", items: "list[list[float | None]]") -> int:
    """The rows holding the total and every item, -1 where the total is not their sum on one of them, or one of the
    numbers on such a row is not a whole number."""
    both = 0
    for row in range(len(total)):
        value = total[row]
        if value is None:
            continue
        added = 0
        held = True
        for item in items:
            part = item[row]
            if part is None:
                held = False
                break
            whole_part = _whole(part)
            if whole_part is None:
                return -1
            added += whole_part
        if not held:
            continue
        if _whole(value) != added:
            return -1
        both += 1
    return both


def _whole_values(source: "inside_dates.TieSource", places: "list[int]") -> "list[float | None]":
    """A source's plain value at each place: a number's own, a label's read from its spelling (an item scored 0 to 3
    is drawn as a label of four levels)."""
    if source.kind == "number":
        return _values(source, places)
    return [inside_dates.plain_value(spelling) for spelling in inside_dates.source_spellings(source, places)]


def _sums(numbers: "list[inside_dates.TieSource]", rows: int) -> "list[dict[str, object]]":
    """Each total among the sources (numbers, and labels written as whole numbers) equal on every row to the sum of the
    whole-number columns written right before it (else right after it), the fewest that make it; at most one rule a
    column (see the account above)."""
    if not SUMS_HELD or rows < LEAST_ROWS or len(numbers) < 3:
        return []
    screen = _spread(rows, SCREEN)
    looked: "dict[str, list[float | None]]" = {}
    at_place: "dict[int, inside_dates.TieSource]" = {}
    for source in numbers:
        values = _whole_values(source, screen)
        if _all_whole(values):
            looked[source.name] = values
            at_place[source.place] = source
    places = list(range(rows))
    found: "list[dict[str, object]]" = []
    named: "dict[str, int]" = {}
    for total in numbers:
        if total.name not in looked:
            continue
        rule: "list[str]" = []
        for step in (-1, 1):
            items: "list[inside_dates.TieSource]" = []
            place = total.place + step
            while place in at_place and len(items) < SUM_ITEMS_MOST and not rule:
                items += [at_place[place]]
                place += step
                if len(items) < 2:
                    continue
                if _sum_holds(looked[total.name], [looked[item.name] for item in items]) < SCREEN_LEAST:
                    continue
                whole = [_whole_values(item, places) for item in items]
                if _sum_holds(_whole_values(total, places), whole) >= LEAST_ROWS:
                    rule = [name for _place, name in sorted([(item.place, item.name) for item in items])]
            if rule:
                break
        if not rule:
            continue
        found += [{"total": total.name, "items": rule}]
        for name in [total.name] + rule:
            named[name] = (named[name] if name in named else 0) + 1
    # ...and no column in two rules: a scale's subtotals and its grand total keep none.
    return [entry for entry in found
            if all(named[name] == 1 for name in [_word(entry["total"])] + [_word(each) for each in _list(entry["items"])])]


# THE RULES READ AGAIN ON EVERY ROW (release 40e's outside review, item 7): on a table of more than
# `inside_dates.TIE_ROWS` rows the ties read an even spread of rows, and a total equal to its items' sum on those rows
# and apart on the others was kept as a rule the twin then imposed. The record writer reads each total and its items
# again over every row, a column at a time (`sum_check_begun`, `sum_check_item`, `sum_check_stands`): a row's sum is
# kept as one running whole number, so the memory is two numbers a row whatever the items; a total that is not the
# sum on some row holding it and them is dropped (`sums_dropped`).
@dataclasses.dataclass
class SumCheck:
    """One total read again over every row: the rows holding it and every item read so far, the items' running sums,
    the total's values, and whether the rule still stands."""

    held: "list[bool]"
    running: "list[int]"
    totals: "list[int]"
    stands: bool


def sum_check_begun(cells: "list[str]", rows: int) -> SumCheck:
    """A total's cells read for `SumCheck`: a whole number holds its row; a number that is not whole ends the rule (as
    `_sum_holds` does on the ties' rows); any other cell leaves its row out. Raises TypeError for a cell not text."""
    held = [False] * rows
    totals = [0] * rows
    stands = True
    for row in range(min(rows, len(cells))):
        read = inside_dates.plain_value(cells[row])
        value = _whole(read)
        if value is not None:
            held[row] = True
            totals[row] = value
        elif read is not None:
            stands = False
    return SumCheck(held, [0] * rows, totals, stands)


def sum_check_item(check: SumCheck, cells: "list[str]") -> bool:
    """An item's cells added to the running sums of the rows still held (a row whose item is not a number leaves);
    whether the rule still stands (a number that is not whole ends it)."""
    if not check.stands:
        return False
    for row in range(min(len(check.held), len(cells))):
        if not check.held[row]:
            continue
        read = inside_dates.plain_value(cells[row])
        value = _whole(read)
        if read is None:
            check.held[row] = False
        elif value is None:
            check.stands = False
            return False
        else:
            check.running[row] += value
    return True


def sum_check_stands(check: SumCheck) -> bool:
    """Whether the total is its items' sum on every row holding it and them, at least `LEAST_ROWS` of them."""
    if not check.stands:
        return False
    both = 0
    for row in range(len(check.held)):
        if check.held[row]:
            if check.running[row] != check.totals[row]:
                return False
            both += 1
    return both >= LEAST_ROWS


def sums_dropped(zone: "dict[str, object]", totals: "list[str]") -> "dict[str, object]":
    """The zone without the rules of ``totals`` (the zone itself where it drops none)."""
    found = _object(zone)
    if not totals or SUM_KEY not in found:
        return zone
    kept: "list[object]" = []
    for entry in _list(found[SUM_KEY]):
        if _word(_object(entry)["total"]) not in totals:
            kept += [entry]
    out: "dict[str, object]" = {}
    for key in found:
        if key != SUM_KEY or kept:
            out[key] = kept if key == SUM_KEY else found[key]
    return out


def sum_rules(zone: "dict[str, object]") -> "list[tuple[str, list[str]]]":
    """The zone's totals, each with its items, in the zone's order ([] for a zone of another version, one with none, or
    the switch off). Raises BoundsError on a damaged entry."""
    found = _object(zone)
    if "version" not in found or found["version"] != VERSION or not BOUNDS_HELD or not SUMS_HELD:
        return []
    out: "list[tuple[str, list[str]]]" = []
    for entry in _list(found[SUM_KEY]) if SUM_KEY in found else []:
        rule = _object(entry)
        out += [(_word(rule["total"]), [_word(name) for name in _list(rule["items"])])]
    return out


def sum_columns(zone: "dict[str, object]") -> "list[str]":
    """Every column a total of the zone names (the total and its items), once each, in the zone's order."""
    named: "set[str]" = set()
    for total, items in sum_rules(zone):
        named = named | {total} | set(items)
    found = _object(zone)
    return [_word(name) for name in _list(found["order"]) if _word(name) in named] if named else []


def _plain_whole(cell: object) -> "int | None":
    """A cell written as a whole number, as the zone's reading of a total and its items takes it (`_whole_values`:
    `7`, `-3`, `+3`, `007`, `7.0`, `7.00`): its value, else None. At most fifteen figures before the point; only
    noughts after it (release 40e's outside review, item 11: `7.0` was read by the zone and not by the hold)."""
    bare = _bare(cell)
    whole, point, after = _whole_parts(bare)
    if not whole or len(whole) > 15 or (point and not after):
        return None
    for character in whole:
        if not ("0" <= character <= "9"):
            return None
    for character in after:
        if character != "0":
            return None
    return -int(whole) if bare[:1] == "-" else int(whole)


def _whole_parts(bare: str) -> "tuple[str, bool, str]":
    """A bare cell's figures before its point (its sign set aside), whether it holds a point, and what follows it."""
    body = bare[1:] if bare[:1] in ("-", "+") else bare
    for at in range(len(body)):
        if body[at] == ".":
            return body[:at], True, body[at + 1:]
    return body, False, ""


def _whole_cells(cells: "list[str]") -> "list[int | None]":
    return [_plain_whole(cell) for cell in cells]


def _whole_form(cells: "list[str]") -> "tuple[bool, int, int] | None":
    """How a column writes its whole numbers, where it writes them one way: a plus sign before those above nought, the
    width its figures are padded to with noughts (0 where none is), and how many noughts follow its point (-1 where
    it writes none); None where its cells are written more ways than one, or one is not a whole number."""
    form: "tuple[bool, int, int] | None" = None
    for cell in cells:
        bare = _bare(cell)
        if not bare:
            continue
        if _plain_whole(bare) is None:
            return None
        whole, point, after = _whole_parts(bare)
        signed = bare[:1] == "+"
        padded = len(whole) if len(whole) > 1 and whole[:1] == "0" else 0
        places = len(after) if point else -1
        if form is None:
            form = (signed, padded, places)
            continue
        if form[0] != signed and bare[:1] != "-" or form[2] != places:
            return None
        if padded and form[1] not in (0, padded) or form[1] and not padded and len(whole) < form[1]:
            return None
        if padded:
            form = (form[0], padded, form[2])
    return form


def _written_whole(value: int, form: "tuple[bool, int, int]") -> str:
    """A whole number written in a column's form (`_whole_form`)."""
    signed, width, places = form
    figures = f"{abs(value)}"
    if width > len(figures):
        figures = "0" * (width - len(figures)) + figures
    sign = "-" if value < 0 else ("+" if signed and value > 0 else "")
    return sign + figures + ("." + "0" * places if places >= 0 else "")


# How many waiting rows of one value the search for a partner looks at before it takes the next value: a row passed
# over (its gap too small for this exchange) stays for another, so the search is bounded and the hold linear.
_PARTNER_LOOKS = 32


def _partner(below: "dict[int, list[int]]", keys: "list[int]", mine: int, need: int, cells: "list[int | None]",
             sums: "list[int | None]", values: "list[int | None]") -> int:
    """A row below its sum whose cell of the item is greater than ``mine`` by a step no greater than ``need`` nor than
    its own gap: the smallest such value first, the latest row waiting under it; -1 where none is found. Rows that no
    longer wait under their value (their cell moved, or their gap closed) are dropped as they are met."""
    for theirs in keys:
        step = theirs - mine
        if step <= 0:
            continue
        if step > need:
            return -1
        waiting = below[theirs]
        looked = 0
        at = len(waiting) - 1
        while at >= 0 and looked < _PARTNER_LOOKS:
            low = waiting[at]
            over = (sums[low] or 0) - (values[low] or 0)
            if cells[low] != theirs or over <= 0:
                waiting[at] = waiting[len(waiting) - 1]
                del waiting[len(waiting) - 1]
                at = min(at, len(waiting)) - 1
                continue
            looked += 1
            if over >= step:
                waiting[at] = waiting[len(waiting) - 1]
                del waiting[len(waiting) - 1]
                return low
            at -= 1
    return -1


def _sums_held(total: "list[str]", items: "list[list[str]]", movable: "list[bool]") -> "tuple[list[str], list[list[str]], int]":
    """One total held to its items on the twin (see the account above): the total's cells and each item's, and the rows
    that took their sum, written. ``movable`` says, item by item, whether its cells may be exchanged.

    TIME LINEAR IN THE ROWS (release 40e's outside review, item 10): each value's pool of totals grows in place, the
    rows' sums are kept and moved with each exchange, and an item's exchange looks for its partner among the rows
    below their sum by the item's value (`below`), not row by row."""
    out = list(total)
    parts = [list(item) for item in items]
    rows = len(out)
    values = _whole_cells(out)
    numbers = [_whole_cells(part) for part in parts]
    sums: "list[int | None]" = []
    for row in range(rows):
        found: "int | None" = 0
        for column_numbers in numbers:
            value = column_numbers[row]
            if value is None:
                found = None
                break
            found = typing.cast("int", found) + value
        sums += [found]

    apart: "list[int]" = []
    for row in range(rows):
        whole = sums[row]
        if values[row] is not None and whole is not None and values[row] != whole:
            apart += [row]
    if not apart:
        return out, parts, 0
    # (1) the totals of the rows apart, exchanged among them: each row, in row order, takes a cell equal to its sum.
    free: "dict[int, list[str]]" = {}
    for row in apart:
        value = values[row]
        if value is not None:
            if value not in free:
                free[value] = []
            free[value] += [out[row]]
    taken: "dict[int, int]" = {}
    left: "list[int]" = []
    for row in apart:
        want = sums[row]
        if want is not None and want in free and (taken[want] if want in taken else 0) < len(free[want]):
            at = taken[want] if want in taken else 0
            out[row] = free[want][at]
            values[row] = want
            taken[want] = at + 1
        else:
            left += [row]
    # ...the cells left over dealt to the rows left, the smallest cell to the row of the smallest sum, so each row's
    # gap is as small as the cells allow.
    spare: "list[str]" = []
    for value in sorted(free):
        spare += free[value][taken[value] if value in taken else 0:]
    ranked = [row for _sum, row in sorted([(sums[row] or 0, row) for row in left])]
    for place in range(len(ranked)):
        out[ranked[place]] = spare[place]
        values[ranked[place]] = _plain_whole(spare[place])
    # (2) an item's cells exchanged between a row whose total is above its sum and one whose total is below, the
    # items in the table's order, at most `SUM_PASSES` passes while one mends a row; a row above takes, among the rows
    # below, one whose cell of the item is greater than its own by no more than both gaps (the smallest such value
    # first, the earliest row of it).
    still = [row for row in left if values[row] != sums[row]]
    for _pass in range(SUM_PASSES):
        before = len(still)
        for column in range(len(parts)):
            if not movable[column] or not still:
                continue
            cells = numbers[column]
            above = [row for row in still if (values[row] or 0) > (sums[row] or 0)]
            below: "dict[int, list[int]]" = {}
            for row in still:
                theirs = cells[row]
                if theirs is not None and (values[row] or 0) < (sums[row] or 0):
                    if theirs not in below:
                        below[theirs] = []
                    below[theirs] += [row]
            for key in below:
                below[key] = below[key][::-1]
            keys = sorted(below)
            for high in above:
                # ...as many exchanges as close this row's gap, each with the partner the index gives first.
                while True:
                    mine = cells[high]
                    need = (values[high] or 0) - (sums[high] or 0)
                    if mine is None or need <= 0:
                        break
                    partner = _partner(below, keys, mine, need, cells, sums, values)
                    if partner < 0:
                        break
                    low = partner
                    theirs = typing.cast("int", cells[low])
                    step = theirs - mine
                    parts[column][high], parts[column][low] = parts[column][low], parts[column][high]
                    cells[high], cells[low] = theirs, mine
                    sums[high] = (sums[high] or 0) + step
                    sums[low] = (sums[low] or 0) - step
                    if (sums[low] or 0) > (values[low] or 0):
                        if mine not in below:
                            below[mine] = []
                            keys = sorted(below)
                        below[mine] += [low]
            still = [row for row in still if values[row] != sums[row]]
        if len(still) == before:
            break
    # (3) a row no exchange mends takes its sum, written as the total column writes its whole numbers, where it writes
    # them one way.
    written = 0
    form = _whole_form(out)
    for row in still:
        whole = sums[row]
        if whole is not None and form is not None:
            out[row] = _written_whole(whole, form)
            written += 1
    return out, parts, written
