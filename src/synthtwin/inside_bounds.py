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

The module reads no file and imports no random source: the exchanges are a
fixed function of the twin's cells and the zone.
"""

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
    if not orders and not cuts:
        return None
    return {"version": VERSION, "order": [source.name for source in ordered], "orders": orders, "cuts": cuts}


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
    return [_word(name) for name in _list(found["order"]) if _word(name) in named]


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
    taking its bound's own cell (`_clamped`); then each cut (`_cut_held`). No cell is made: each column of an order
    keeps every cell it had, and a cut's column every cell but on the rows
    its two sides' numbers differ by. Deterministic: a fixed function of
    the zone and the cells. Raises BoundsError on a damaged zone.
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
