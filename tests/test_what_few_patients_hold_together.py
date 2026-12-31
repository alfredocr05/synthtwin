"""The keyed zone keeps no row of one patient whole (plan P4-D783).

A long table -- one measurement or one order a row -- has a column that says what the row is about: the item. For each
item the private record holds which cells of the other columns stand in one row. As long as it counted rows and nobody's
people, a room, a monitor and a place on the body that one patient alone had together stood in the record as they stood
in his row, and the twin dealt them out together again: on an invented table of readings at the bedside 3,158 of 10,000
twin rows held the item, the room and the monitor of one real patient, where the rows of other real patients do on 245,
in version 0.1.0 too, and the last check let the twin go.

What is asked here, each clause red on the program before (or on the change named in the case):

* what fewer than eleven people hold together is taken apart, in the record and so in the twin, each patient counted once
  however many numbers he has, and no column's count of a cell at an item moves;
* what belongs together stays: what eleven people or more hold, a code and its name, a room and its ward -- and a room
  only where every row of the table says that ward of it;
* a set taken apart keeps the largest part of its cells that eleven people or more hold together, chosen by counts
  alone, and only the others go elsewhere;
* an item fewer than eleven people have keeps only what the item itself fixes;
* the minutes between two clocks stand for eleven people or more, at an item and on each side of the label that parts them;
* a record of version 0.1.0, which counted nobody, is read so at every item, and the twin's report says what to do;
* a flag follows its number all the same, whatever stands beside it;
* through the commands, on a table of 20,000 readings.
"""

from __future__ import annotations

import collections
import contextlib
import copy
import csv
import datetime
import io
import json
import pathlib
import random
import typing

import pytest

import reliability_battery as B
import reliability_tables as T
from synthtwin import generation, inside, inside_keyed, installation

ITEMS = tuple(f"item {n:02d}" for n in range(60))
UNITS = ("mL", "mmHg", "points", "cm", "kg")
ROOMS = tuple(f"room {n}" for n in range(1, 81))
WARDS = tuple(f"ward {n}" for n in range(40))
MONITORS = tuple(f"monitor {n}" for n in range(1, 91))
PLACES = tuple(f"place {n}" for n in range(1, 31))
Columns = dict[str, list[str]]


def _charted(rows: int, seed: int = 4, people: int = 1500, two_wards: "tuple[str, ...]" = (), items: int = 20) -> Columns:
    """Readings of so many ``items``, each in its unit, with the room, its ward, the monitor and the place on the body
    beside each: chance alone says which room, monitor and place stand together. In the rooms ``two_wards`` one row says
    another ward."""
    draw = random.Random(f"few-{seed}")
    out: Columns = {name: [] for name in ("subject", "item", "reading", "unit", "room", "ward", "monitor", "place")}
    other = set(two_wards)
    for _row in range(rows):
        at = draw.randrange(items)
        room = draw.choice(ROOMS)
        ward = WARDS[int(room[5:]) % 40]
        if room in other:
            other.discard(room)
            ward = WARDS[(int(room[5:]) + 1) % 40]
        for name, cell in (("subject", f"P{draw.randrange(people):05d}"), ("item", ITEMS[at]),
                           ("reading", f"{draw.gauss(20 + 30 * at, 4 + at):.1f}"), ("unit", UNITS[at % 5]), ("room", room),
                           ("ward", ward), ("monitor", draw.choice(MONITORS)), ("place", draw.choice(PLACES))):
            out[name] += [cell]
    return out


def _zone(table: Columns, whose: "list[int] | None" = None) -> "dict[str, typing.Any]":
    people = {} if whose is None else {"whose": whose}
    zone = inside_keyed.build_zone(table, "subject", (), (), {}, {}, {"reading": "item"}, **people)
    assert zone is not None and zone["key"] == "item"
    return typing.cast("dict[str, typing.Any]", zone)


def _twin(zone: "dict[str, typing.Any]", table: Columns, seed: int = 7) -> Columns:
    """The labels dealt on a stand-in for the description's twin: the reading mixed within its item, the others over the
    table, nobody's cells beside each other but by chance."""
    draw = random.Random(f"stand-{seed}")
    cells = {name: list(table[name]) for name in table}
    by: "dict[str, list[int]]" = {}
    for row, item in enumerate(table["item"]):
        by.setdefault(item, []).append(row)
    for rows in by.values():
        held = [table["reading"][row] for row in rows]
        draw.shuffle(held)
        for row, cell in zip(rows, held):
            cells["reading"][row] = cell
    for name in table:
        if name not in ("subject", "item", "reading"):
            draw.shuffle(cells[name])
    cells.update(inside_keyed.persons_and_labels(zone, cells, seed))
    return cells


def _of_few(table: Columns, names: "tuple[str, ...]", most: int = 10) -> "set[tuple[str, ...]]":
    """The sets of cells of these columns that one to ``most`` patients hold."""
    held: "dict[tuple[str, ...], set[str]]" = collections.defaultdict(set)
    for who, *cells in zip(table["subject"], *(table[name] for name in names)):
        held[tuple(cells)].add(who)
    return {cells for cells in held if len(held[cells]) <= most}


def _on(table: Columns, names: "tuple[str, ...]", sets: "set[tuple[str, ...]]") -> int:
    """How many rows of a table hold one of the sets."""
    return sum(1 for cells in zip(*(table[name] for name in names)) if cells in sets)


def _joint(zone: "dict[str, typing.Any]") -> "typing.Iterator[tuple[str, dict[str, str], int]]":
    """Each set of a zone's joint tables: its item, its cells by column, its rows."""
    for level in zone["levels"]:
        for cells, rows in level.get("tuples", ()):
            yield level["level"], dict(zip(level["labels"], cells)), rows


FREE = ("item", "room", "monitor", "place")


@pytest.fixture(scope="module")
def charted() -> "tuple[Columns, dict[str, typing.Any]]":
    table = _charted(8000)
    return table, _zone(table)


def test_neither_the_record_nor_the_twin_puts_a_patients_row_together(
        charted: "tuple[Columns, dict[str, typing.Any]]") -> None:
    table, zone = charted
    few = _of_few(table, FREE)
    assert _on(table, FREE, few) == len(table["item"])
    kept = sum(rows for item, cells, rows in _joint(zone) if (item, cells["room"], cells["monitor"], cells["place"]) in few)
    assert kept * 100 <= len(table["item"]), kept
    twin = _twin(zone, table)
    assert _on(twin, FREE, few) * 100 <= len(table["item"]), _on(twin, FREE, few)
    # ...and the columns two by two: a pair that few hold is no more often there than the rows of a second table have it.
    pair = ("item", "room", "monitor")
    second = _on(_charted(8000, 5), pair, _of_few(table, pair))
    assert _on(twin, pair, _of_few(table, pair)) <= 1.5 * second + 40, (_on(twin, pair, _of_few(table, pair)), second)


def test_every_column_keeps_its_count_of_each_cell_at_an_item(charted: "tuple[Columns, dict[str, typing.Any]]") -> None:
    table, zone = charted
    for name in ("unit", "room", "ward", "monitor", "place"):
        now: "collections.Counter[tuple[str, str]]" = collections.Counter()
        for item, cells, rows in _joint(zone):
            now[(item, cells[name])] += rows
        assert now == collections.Counter(zip(table["item"], table[name])), name


def test_a_room_goes_with_its_ward_and_an_item_with_its_unit(charted: "tuple[Columns, dict[str, typing.Any]]") -> None:
    table, zone = charted
    ward_of = dict(zip(table["room"], table["ward"]))
    unit_of = dict(zip(table["item"], table["unit"]))
    for item, cells, _rows in _joint(zone):
        assert cells["ward"] == ward_of[cells["room"]] and cells["unit"] == unit_of[item]
    twin = _twin(zone, table)
    kept = sum(1 for room, ward in zip(twin["room"], twin["ward"]) if ward_of[room] == ward)
    assert kept >= 0.97 * len(twin["room"]), kept


def test_a_room_that_one_row_puts_in_another_ward_is_no_rule(charted: "tuple[Columns, dict[str, typing.Any]]") -> None:
    # ...every row of the table must say so: of forty rooms one row says another ward, and with some six rows a room at
    # each item, nobody can say of these that eleven people hold the room and the ward together. That row may stand before
    # the others of its room or after them.
    said = ROOMS[:40]
    ward_of = {room: WARDS[int(room[5:]) % 40] for room in ROOMS}
    for way in (1, -1):
        table = {name: cells[::way] for name, cells in _charted(8000, two_wards=said).items()}
        of = {True: [0, 0], False: [0, 0]}
        for _item, cells, rows in _joint(_zone(table)):
            side = of[cells["room"] in said]
            side[0] += rows
            side[1] += rows if cells["ward"] == ward_of[cells["room"]] else 0
        assert of[False][1] == of[False][0]
        assert of[True][1] < 0.5 * of[True][0], of


def test_what_many_people_hold_together_stays() -> None:
    # Three ways of giving, one of them each item's usual one, and the hour that goes with the way, on many people at each
    # item, beside a room, a monitor and a place that go with nothing.
    table = _charted(8000)
    draw = random.Random("many")
    kinds, hours = ("by mouth", "by vein", "by patch"), ("morning", "noon", "night")
    ways = [draw.choices(kinds, [6 if at == int(item[5:]) % 3 else 2 for at in range(3)])[0] for item in table["item"]]
    table["way"] = ways
    table["hour"] = [hours[kinds.index(way)] if draw.random() < 0.8 else draw.choice(hours) for way in ways]
    zone = _zone(table)
    now: "collections.Counter[tuple[str, str, str]]" = collections.Counter()
    for item, cells, rows in _joint(zone):
        now[(item, cells["way"], cells["hour"])] += rows
    was = collections.Counter(zip(table["item"], ways, table["hour"]))
    apart = sum(abs(now[each] - was[each]) for each in set(now) | set(was)) / 2
    # ...at some items fewer than eleven people hold the rarest of the nine pairs, which alone may come out otherwise.
    rare = sum(was[each] for each in was if was[each] < 13)
    assert apart <= rare <= 0.06 * len(ways), (apart, rare)
    assert _on(_twin(zone, table), FREE, _of_few(table, FREE)) * 100 <= len(ways)


def test_an_odd_cell_leaves_the_rest_of_its_row_together() -> None:
    # Way, hour and unit go together three at a time and no two of them alone: the unit is the first where way and hour are
    # both the first or both the second. In fifteen of a hundred rows a fourth column holds an odd spelling, eight of them
    # at each item, each on few people.
    table = _charted(8000)
    draw = random.Random("odd")
    for name in ("room", "ward", "monitor", "place", "unit"):
        del table[name]
    often = {item: (draw.choice((0.24, 0.76)), draw.choice((0.24, 0.76))) for item in ITEMS}
    ways = ["by mouth" if draw.random() < often[item][0] else "by vein" for item in table["item"]]
    hours = ["morning" if draw.random() < often[item][1] else "night" for item in table["item"]]
    table["way"], table["hour"] = ways, hours
    table["unit"] = ["mL" if (way == "by mouth") == (hour == "morning") else "mmHg" for way, hour in zip(ways, hours)]
    table["form"] = [f"{item} {draw.randrange(8)}" if draw.random() < 0.15 else "usual" for item in table["item"]]
    names = ("way", "hour", "unit")
    now: "collections.Counter[tuple[str, ...]]" = collections.Counter()
    beside: "collections.Counter[tuple[str, ...]]" = collections.Counter()
    for item, cells, rows in _joint(_zone(table)):
        now[(item, *(cells[name] for name in names))] += rows
        beside[(item, *(cells[name] for name in (*names, "form")))] += rows
    # ...what many hold together stays to the row, though one cell of the row is odd;
    assert now == collections.Counter(zip(table["item"], *(table[name] for name in names)))
    # ...and the odd cell goes elsewhere: it stands with the other cells of its own row no more often than where the odd
    # cells of an item are dealt over its odd rows by chance.
    was = collections.Counter(zip(table["item"], *(table[name] for name in (*names, "form"))))
    odd = {each: rows for each, rows in was.items() if each[-1] != "usual"}
    chance = 0
    for _deal in range(20):
        dealt: "collections.Counter[tuple[str, ...]]" = collections.Counter()
        for item in ITEMS[:20]:
            rows_there = [each for each, rows in odd.items() for _row in range(rows) if each[0] == item]
            forms = [each[-1] for each in rows_there]
            draw.shuffle(forms)
            dealt.update((*each[:-1], form) for each, form in zip(rows_there, forms))
        chance += sum(min(rows, dealt[each]) for each, rows in odd.items())
    assert sum(min(rows, beside[each]) for each, rows in odd.items()) <= 1.06 * chance / 20


def _level(sets: "list[tuple[str, range]]") -> inside_keyed._Table:
    """A joint table by hand: of each set its cells, a letter a column, and the people who hold it, a row each."""
    return inside_keyed._Table([f"column {at}" for at in range(len(sets[0][0]))], [list(cells) for cells, _people in sets],
                               [len(people) for _cells, people in sets], [list(people) for _cells, people in sets])


def _kept(sets: "list[tuple[str, range]]", fixed: "tuple[int, ...]" = ()) -> "list[int]":
    """The places of the first set's cells that stay together."""
    table = _level(sets)
    read = inside_keyed._sets_of(table, list(range(len(table.names))))
    return inside_keyed._part_held(read, table.parts[0], list(range(len(table.names))), {at: True for at in fixed}, read.every)


def test_the_part_that_stays_is_chosen_by_counts_alone() -> None:
    # The first set is one patient's. Its first two cells stand together on twelve people, its last two on fifteen, any
    # three of them on nobody else.
    sets = [("abcd", range(1)), ("abzz", range(10, 21)), ("yycd", range(30, 44))]
    assert _kept(sets) == [2, 3]
    # ...the cells the item itself fixes come first,
    assert _kept(sets, (0,)) == [0, 1] and _kept(sets, (0, 3)) == [2, 3]
    # ...and where as many people hold both, the earlier columns;
    assert _kept([sets[0], sets[1], ("yycd", range(30, 41))]) == [0, 1]
    # ...the larger part before the one more people hold; and a cell or a pair that ten people hold in none.
    assert _kept([*sets, ("abcy", range(50, 60))]) == [0, 1, 2]
    assert _kept([("abcd", range(1)), ("abzz", range(10, 19)), ("yycz", range(30, 60))]) == [2]
    assert _kept([("abcd", range(1)), ("abzz", range(10, 19)), ("yycz", range(30, 39))]) == []
    # ...a person who holds two of the sets counts once: ten people, though eleven stand in the sets.
    assert _kept([("abcd", range(1)), ("abzz", range(10, 19)), ("abyy", range(10, 11))]) == []
    # ...and of six cells every part is looked at: three that twelve people have, though each of the others has more.
    assert _kept([("abcdef", range(1)), ("azzzzz", range(10, 90)), ("ybyyyy", range(100, 160)), ("xxcxxx", range(200, 250)),
                  ("wwwdef", range(300, 312))]) == [3, 4, 5]


def test_past_ten_columns_the_part_is_built_up_from_what_the_item_fixes() -> None:
    # Of one patient's twelve cells the first four stand together on forty people and the sixth on twelve others.
    sets = [("a" * 12, range(1)), ("aaaa" + "b" * 8, range(10, 50)), ("bbbbba" + "b" * 6, range(60, 72))]
    assert _kept(sets) == [0, 1, 2, 3]
    assert _kept(sets, (5,)) == [5]
    # ...then from what most people have, wherever it stands.
    assert _kept([("a" * 12, range(1)), ("a" + "b" * 11, range(10, 25)), ("bbbbbbaaabbb", range(30, 70))]) == [6, 7, 8]
    # ...with ten columns the largest part stands, whatever the item fixes.
    assert _kept([(cells[:10], people) for cells, people in sets], (5,)) == [0, 1, 2, 3]


def test_at_an_item_with_many_columns_the_part_is_grown_until_no_cell_can_join() -> None:
    draw = random.Random("wide")
    sets: "list[tuple[str, range]]" = [("".join("a" if draw.random() < 0.7 else "b" for _column in range(14)), range(at, at + 1))
                                       for at in range(300)]
    table = _level(sets)
    read = inside_keyed._sets_of(table, list(range(14)))
    for cells in table.parts[:60]:
        kept = inside_keyed._part_held(read, cells, list(range(14)), {}, read.every)
        held = inside_keyed._holding(read, cells, kept)
        assert kept and inside_keyed._enough(read, held)
        assert not any(inside_keyed._enough(read, held & read.alike[place][cells[place]])
                       for place in range(14) if place not in kept)


def _each_a_person(rows: "list[tuple[str, ...]]") -> inside_keyed._Table:
    """The joint table of an item's rows, each another person's."""
    held: "dict[tuple[str, ...], list[int]]" = collections.defaultdict(list)
    for who, cells in enumerate(rows):
        held[cells].append(who)
    order = sorted(held)
    return inside_keyed._Table([f"column {at}" for at in range(len(rows[0]))], [list(cells) for cells in order],
                               [len(held[cells]) for cells in order], [held[cells] for cells in order])


def _dealt(table: inside_keyed._Table, seed: int, columns: "Columns | None" = None,
           laws: "dict[str, dict[str, bool]] | None" = None) -> "collections.Counter[tuple[str, ...]]":
    """The sets of a joint table once they are taken apart, each with its rows; every row of ``columns`` is another person's."""
    whose = list(range(max((len(cells) for cells in (columns or {}).values()), default=0)))
    apart = inside_keyed._taken_apart(table, columns or {}, inside_keyed._Told(laws or {}, {}, whose), {}, [seed, 11, 13, 17])
    assert apart is not None
    return collections.Counter({tuple(typing.cast("list[str]", cells)): typing.cast(int, rows) for cells, rows in apart})


def _sums(held: "collections.Counter[tuple[str, ...]]", *places: int) -> "collections.Counter[tuple[str, ...]]":
    """The rows of each set of the cells at these places."""
    out: "collections.Counter[tuple[str, ...]]" = collections.Counter()
    for cells, rows in held.items():
        out[tuple(cells[place] for place in places)] += rows
    return out


def test_a_cell_that_goes_stays_beside_what_many_people_have_with_it() -> None:
    # A way of giving, and a team and a room of that way: many people have a team with its way and a room with its way,
    # few a team with a room.
    draw = random.Random("beside")
    ways = [draw.choice(("vein", "mouth")) for _person in range(600)]
    rows: "list[tuple[str, ...]]" = [(way, f"{way} team {draw.randrange(8)}", f"{way} room {draw.randrange(8)}") for way in ways]
    was, now = collections.Counter(rows), _dealt(_each_a_person(rows), 3)
    assert _sums(now, 0, 1) == _sums(was, 0, 1) and _sums(now, 0, 2) == _sums(was, 0, 2)
    assert sum((was - now).values()) >= 100
    # Cells that go go as one where many people have them together: here the first three stay and the last two go.
    firsts = [(draw.randrange(16), draw.randrange(2), draw.randrange(16), draw.randrange(2)) for _person in range(800)]
    rows = [(f"a{a}", f"b{(a + b) % 16}", f"c{a // 2}", f"d{d}", f"e{(d + e) % 16}") for a, b, d, e in firsts]
    was, now = collections.Counter(rows), _dealt(_each_a_person(rows), 3)
    assert _sums(now, 3, 4) == _sums(was, 3, 4) and _sums(now, 0, 1, 2) == _sums(was, 0, 1, 2)
    assert sum((was - now).values()) >= 200


def test_the_rows_that_change_cells_are_eleven_peoples_or_more() -> None:
    # Six hundred people have one of four usual pairs of a room and a monitor and keep them.
    pairs = [["room 1", "monitor 1"], ["room 1", "monitor 2"], ["room 2", "monitor 1"], ["room 2", "monitor 2"]]
    many = [list(range(1000 * at, 1000 * at + 150)) for at in range(1, 5)]

    def beside(own: "list[list[str]]", rows: int, seeds: int) -> int:
        """On how many rows a room and a monitor that one patient alone has stand together again."""
        table = inside_keyed._Table(["room", "monitor"], own + pairs, [rows] * len(own) + [150] * 4,
                                    [[at] for at in range(len(own))] + many)
        return sum(_dealt(table, seed)[(own_room, own_monitor)] for seed in range(1, seeds + 1) for own_room, own_monitor in own)

    # ...one patient's sixty rows: with as many rows of the others, a room and a monitor stay each on half of his, and
    # both on a quarter.
    assert beside([["room 9", "monitor 9"]], 60, 20) <= 0.4 * 60 * 20
    # ...three patients with a row each: among their three rows alone a pair would meet again one time in three.
    assert beside([["room 7", "monitor 7"], ["room 8", "monitor 8"], ["room 9", "monitor 9"]], 1, 200) <= 0.1 * 3 * 200


def test_a_cell_that_goes_takes_no_room_out_of_its_ward() -> None:
    # Rooms 1 to 6 each stand in one ward, room 9 in many, three of these on one patient each. That ward goes to another
    # row of the item, and never beside a room that tells its own.
    pairs = [[f"room {at}", f"ward {at}"] for at in range(1, 7)] + [["room 9", f"ward {at}"] for at in range(1, 7)]
    odd = [["room 9", f"ward {at}"] for at in (7, 8, 10)]
    rows = [40] * 6 + [20] * 6 + [1] * 3
    people = [list(range(100 * at, 100 * at + rows[at])) for at in range(15)]
    parts = pairs + odd
    columns = {name: [cells[at] for cells, many in zip(parts, rows) for _row in range(many)]
               for at, name in enumerate(("room", "ward"))}
    for seed in range(1, 41):
        now = _dealt(inside_keyed._Table(["room", "ward"], parts, rows, people), seed, columns, {"room": {"ward": True}})
        assert all(room == "room 9" or room[5:] == ward[5:] for room, ward in now), now


def test_what_one_column_tells_of_another_is_shown_by_thirty_people() -> None:
    # A program and its coach, on so many people a program, beside a hundred people who have neither.
    def told(programs: int, people: "typing.Callable[[int], range]") -> bool:
        parts = [["", ""]] + [[f"program {at}", f"coach {at}"] for at in range(programs)]
        owners = [list(range(1000, 1100))] + [list(people(at)) for at in range(programs)]
        table = inside_keyed._Table(["program", "coach"], parts, [len(each) for each in owners], owners)
        found = inside_keyed._tells([table])
        assert not found or found == {"program": {"coach": True}, "coach": {"program": True}}
        return bool(found)

    assert told(15, lambda at: range(2 * at, 2 * at + 2)) and not told(14, lambda at: range(2 * at, 2 * at + 2))
    # ...each person once, however many programs he was in; and a program of one person alone shows nothing.
    assert not told(15, lambda at: range(2)) and not told(40, lambda at: range(at, at + 1))


def test_a_room_and_a_nurse_of_one_ward_are_two_facts() -> None:
    # Room and nurse each tell the ward. Together they are a patient's own: at an item, few people have the two.
    draw = random.Random("nurses")
    table = _charted(8000)
    del table["monitor"], table["place"]
    nurse_of = {ward: [f"nurse {ward[5:]}-{at}" for at in range(4)] for ward in WARDS}
    table["nurse"] = [draw.choice(nurse_of[ward]) for ward in table["ward"]]
    zone = _zone(table)
    ward_of = dict(zip(table["room"], table["ward"])) | dict(zip(table["nurse"], table["ward"]))
    for _item, cells, _rows in _joint(zone):
        assert cells["ward"] == ward_of[cells["room"]] == ward_of[cells["nurse"]], cells
    both = ("item", "room", "nurse")
    few = _of_few(table, both)
    held = sum(rows for item, cells, rows in _joint(zone) if (item, cells["room"], cells["nurse"]) in few)
    # ...by chance a room meets one nurse in four of its ward, and at an item some ten rows are of a ward.
    second = _charted(8000, 5)
    second["nurse"] = [draw.choice(nurse_of[ward]) for ward in second["ward"]]
    assert held <= 1.3 * _on(second, both, few) + 40, (held, _on(second, both, few))


def test_long_items_change_places_in_blocks_and_keep_every_count() -> None:
    # 480 patients of sixty rows each at one item, all sixty in one room, beside one monitor, at one place of the body.
    draw = random.Random("long")
    parts = sorted({(draw.choice(ROOMS), draw.choice(MONITORS), draw.choice(PLACES)) for _patient in range(480)})
    table = inside_keyed._Table(["room", "monitor", "place"], [list(cells) for cells in parts], [60 for _cells in parts],
                                [[at] for at in range(len(parts))])
    apart = inside_keyed._taken_apart(table, {}, inside_keyed._Told({}, {}, []), {}, [7, 11, 13, 17])
    assert apart is not None
    now = [(tuple(typing.cast("list[str]", cells)), typing.cast(int, rows)) for cells, rows in apart]
    for place in range(3):
        counts: "collections.Counter[str]" = collections.Counter()
        for cells, rows in now:
            counts[cells[place]] += rows
        assert counts == collections.Counter({cell: 60 * many for cell, many in collections.Counter(
            cells[place] for cells in parts).items()})
    # ...in blocks, not row by row: nearly every one of the 28,800 rows would be a set of its own, and the record as long
    # as the table.
    assert len(parts) <= len(now) <= 8000, len(now)
    assert sum(rows for cells, rows in now if cells in set(parts)) <= 0.03 * 60 * len(parts)


def test_one_patient_of_many_numbers_is_one(charted: "tuple[Columns, dict[str, typing.Any]]") -> None:
    # The column that names the rows' persons numbers a stay. One patient of 24 stays has the same room, monitor and place
    # at one item each time; the program knows whose the stays are.
    table = {name: list(charted[0][name]) for name in charted[0]}
    whose = [int(cell[1:]) for cell in table["subject"]]
    for stay in range(24):
        for name, cell in (("subject", f"S{stay:05d}"), ("item", ITEMS[3]), ("reading", f"{110 + stay}.5"),
                           ("unit", UNITS[3]), ("room", ROOMS[8]), ("ward", WARDS[9 % 40]), ("monitor", MONITORS[4]),
                           ("place", PLACES[2])):
            table[name] += [cell]
        whose += [90000]
    his = (ITEMS[3], ROOMS[8], MONITORS[4], PLACES[2])

    def on_his(zone: "dict[str, typing.Any]") -> int:
        return sum(rows for item, cells, rows in _joint(zone)
                   if (item, cells["room"], cells["monitor"], cells["place"]) == his)

    # ...(a set that stays may give a row or two to the draw of a set beside it).
    assert on_his(_zone(table)) >= 20
    assert on_his(_zone(table, whose)) <= 6


def test_an_item_few_people_have_keeps_what_the_item_fixes(charted: "tuple[Columns, dict[str, typing.Any]]") -> None:
    table = {name: list(charted[0][name]) for name in charted[0]}
    draw = random.Random("rare")
    for row in range(40):
        room = draw.choice(ROOMS)
        for name, cell in (("subject", f"R{row % 10:05d}"), ("item", "a rare item"), ("reading", f"{draw.gauss(900, 9):.1f}"),
                           ("unit", "drops"), ("room", room), ("ward", WARDS[int(room[5:]) % 40]),
                           ("monitor", draw.choice(MONITORS)), ("place", draw.choice(PLACES))):
            table[name] += [cell]
    zone = _zone(table)
    level = next(level for level in zone["levels"] if level["level"] == "a rare item")
    assert level["labels"] == ["unit"] and level["tuples"] == [[["drops"], 40]]
    assert set(level["kept_columns"]) == {"room", "ward", "monitor", "place"}
    assert next(level for level in zone["levels"] if level["level"] == ITEMS[0])["labels"] == [
        "monitor", "place", "room", "unit", "ward"]


def _of_010(zone: "dict[str, typing.Any]", table: Columns) -> "dict[str, typing.Any]":
    """The zone as version 0.1.0 wrote it: every set of a row's cells as it stands, and no word of people."""
    old = copy.deepcopy(zone)
    del old[inside_keyed.COUNTED]
    for level in old["levels"]:
        rows = [row for row, item in enumerate(table["item"]) if item == level["level"]]
        held = collections.Counter(tuple(table[name][row] for name in level["labels"]) for row in rows)
        level["tuples"] = [[list(cells), held[cells]] for cells in sorted(held)]
    return old


def test_a_record_that_counted_nobody_is_read_by_what_the_item_fixes(
        charted: "tuple[Columns, dict[str, typing.Any]]") -> None:
    table, zone = charted
    assert inside_keyed.left_out(zone) == ()
    read = inside_keyed.zone_of_record({"zones": {inside_keyed.ZONE: _of_010(zone, table)}})
    assert read is not None and inside_keyed.left_out(read) == ("monitor", "place", "room", "ward")
    assert all(level["labels"] == ["unit"] for level in typing.cast("list[dict[str, typing.Any]]", read["levels"]))
    twin = _twin(read, table)
    assert _on(twin, FREE, _of_few(table, FREE)) * 100 <= len(table["item"])
    unit_of = dict(zip(table["item"], table["unit"]))
    assert all(unit_of[item] == unit for item, unit in zip(twin["item"], twin["unit"]))
    # ...once read so it stays so, and a zone that did count is read as it stands.
    assert inside_keyed.zone_of_record({"zones": {inside_keyed.ZONE: read}}) == read
    assert inside_keyed.zone_of_record({"zones": {inside_keyed.ZONE: copy.deepcopy(zone)}}) == zone


def _flagged(rows: int, few: bool) -> Columns:
    """Readings with the range printed beside each, one of two at each item, where the reading stands against it, and the
    room: some 160 sets of a range and a room at an item, of two or three rows each. ``few``: the flag is one of the
    patient's instead, and follows no number."""
    table = {name: cells for name, cells in _charted(rows).items() if name not in ("ward", "monitor", "place")}
    draw = random.Random("flag")
    table["range"], table["flag"] = [], []
    for item, reading, who in zip(table["item"], table["reading"], table["subject"]):
        middle = 20 + 30 * int(item[5:])
        low, high = (middle - 6, middle + 6) if draw.random() < 0.5 else (middle - 3, middle + 9)
        table["range"] += [f"{low}-{high}"]
        of, often = random.Random(f"{who}{item}").random(), 0.02 * int(item[5:])
        table["flag"] += [("low" if of < often else "high" if of < 0.4 else "usual") if few else
                          "low" if float(reading) < low else "high" if float(reading) > high else "usual"]
    return table


def test_a_flag_follows_its_number_and_no_rule_holds_a_patients_row() -> None:
    # A flag ruled by every label of its row had one group a set, and on a set of one row that row's own flag.
    table = _flagged(8000, False)
    zone = _zone(table)
    # ...(where the three spellings of a flag part a number's sizes as two units do, the program reads no rule).
    assert sum(1 for level in zone["levels"] if level["intervals"].get("flag", {}).get("by") == ["range"]) >= 18
    twin = _twin(zone, table)
    twin.update(inside_keyed.numbers_and_rules(zone, twin, 7))
    right = 0
    for reading, printed, flag in zip(twin["reading"], twin["range"], twin["flag"]):
        low, high = (float(end) for end in printed.split("-"))
        right += 1 if flag == ("low" if float(reading) < low else "high" if float(reading) > high else "usual") else 0
    assert right >= 0.95 * len(twin["flag"]), right
    # ...and where the flag follows no number, a rule by sets of one or two rows would only say these rows over: none is
    # kept, and the flag stands among the labels of the item, its count of each spelling as in the table.
    table = _flagged(8000, True)
    zone = _zone(table)
    assert not any(level["intervals"] for level in zone["levels"])
    now: "collections.Counter[tuple[str, str]]" = collections.Counter()
    for item, cells, rows in _joint(zone):
        now[(item, cells["flag"])] += rows
    assert now == collections.Counter(zip(table["item"], table["flag"]))


# -- the minutes between two clocks ------------------------------------------------------

STANDS = ("ground floor", "first floor", "second floor", "west wing", "east wing", "annex")


def _timed(rows: int = 8000, seed: int = 4) -> Columns:
    """Readings of twenty items, each taken at a minute and entered some minutes later: every item at a pace of its own,
    and slower or quicker by the floor it is taken on, of which two have few readings of an item."""
    table = {name: cells for name, cells in _charted(rows, seed).items() if name not in ("room", "ward", "monitor", "place")}
    draw = random.Random(f"timed-{seed}")
    pace = random.Random("paces")
    of = {item: 10 ** pace.uniform(0.5, 1.8) for item in ITEMS}
    table["floor"] = draw.choices(STANDS, (40, 30, 15, 11, 2, 2), k=rows)
    table["taken_at"], table["entered_at"] = [], []
    for item, floor in zip(table["item"], table["floor"]):
        start = datetime.datetime(2025, 1, 2) + datetime.timedelta(minutes=draw.randrange(480000))
        wait = max(1, round(of[item] * (1 + STANDS.index(floor)) * draw.lognormvariate(0, 0.5)))
        table["taken_at"] += [start.strftime("%Y-%m-%d %H:%M")]
        table["entered_at"] += [(start + datetime.timedelta(minutes=wait)).strftime("%Y-%m-%d %H:%M")]
    return table


def _minutes(table: Columns) -> "list[str]":
    return [str(round((datetime.datetime.strptime(late, "%Y-%m-%d %H:%M")
                       - datetime.datetime.strptime(first, "%Y-%m-%d %H:%M")).total_seconds() / 60))
            for first, late in zip(table["taken_at"], table["entered_at"])]


def _timed_zone(table: Columns) -> "dict[str, typing.Any]":
    zone = inside_keyed.build_zone(table, "subject", (), ("taken_at", "entered_at"), {}, {}, {"reading": "item"})
    assert zone is not None and zone["key"] == "item" and [each[0] for each in typing.cast("list[list[str]]", zone["gaps"])] == [
        "entered_at"]
    return typing.cast("dict[str, typing.Any]", zone)


def test_the_minutes_between_two_clocks_are_no_patients_own() -> None:
    # The gaps of an item were kept on 201 points whatever their number: of an item of fewer rows, every gap there is.
    table = _timed()
    for row in range(30):
        for name, cell in (("subject", f"R{row % 10:05d}"), ("item", "a rare item"), ("reading", f"{900 + row}.5"),
                           ("unit", "drops"), ("floor", STANDS[row % 2]), ("taken_at", "2025-05-05 08:00"),
                           ("entered_at", f"2025-05-05 09:{row:02d}")):
            table[name] += [cell]
    zone = _timed_zone(table)
    holders: "dict[tuple[str, str], set[str]]" = collections.defaultdict(set)
    for item, floor, who in zip(table["item"], table["floor"], table["subject"]):
        holders[(item, floor)].add(who)
        holders[(item, "")].add(who)
    split = 0
    for level in zone["levels"]:
        if level["level"] == "a rare item":
            assert "gaps" not in level
            continue
        kept = level["gaps"]["entered_at"]
        assert len(kept["grid"]) <= 1 + len(holders[(level["level"], "")]) // 11
        for floor, grid in kept["grids"].items():
            assert len(holders[(level["level"], floor)]) >= 11
            assert len(grid) <= 1 + len(holders[(level["level"], floor)]) // 11, (level["level"], floor)
        split += len(kept["grids"])
    assert split >= 20
    # ...and the twin's rows, each entered at a pace of its item: no more of them than of other patients' stand on an item,
    # a floor and minutes that one patient alone has.
    stand = _timed(8000, 9)
    cells = _twin(zone, {name: table[name][:8000] for name in table})
    cells["taken_at"], cells["entered_at"] = stand["taken_at"], stand["entered_at"]
    cells.update(inside_keyed.numbers_and_rules(zone, cells, 7))
    cells["minutes"], other = _minutes(cells), _timed(8000, 5)
    table["minutes"], other["minutes"] = _minutes(table), _minutes(other)
    names = ("item", "floor", "minutes")
    alone = _of_few(table, names, 1)
    assert _on(cells, names, alone) <= 1.15 * _on(other, names, alone), (_on(cells, names, alone), _on(other, names, alone))
    # ...at its pace all the same: at each item, the middle one of its minutes lies near the real one.
    for item in ITEMS[:20]:
        now, was = (sorted(int(cell) for cell, on in zip(each["minutes"], each["item"]) if on == item) for each in (cells, table))
        assert abs(now[len(now) // 2] - was[len(was) // 2]) <= 0.2 * was[len(was) // 2] + 2, item
    # A record of version 0.1.0 does not say whose they are: they are left out, and the report names their column.
    old = copy.deepcopy(zone)
    del old[inside_keyed.COUNTED]
    read = inside_keyed.zone_of_record({"zones": {inside_keyed.ZONE: old}})
    assert read is not None and read["gaps"] == [] and "entered_at" in inside_keyed.left_out(read)
    assert not any("gaps" in level for level in typing.cast("list[dict[str, typing.Any]]", read["levels"]))


# -- through the commands ----------------------------------------------------------------

KNOWS = {"pid": "identifier", "reading": "measurement", "unit": "keep", "room": "no", "ward": "no", "monitor": "no",
         "place": "no", "item": "no"}


def _text(table: Columns) -> str:
    """The table as a file, a day beside each reading and an age and a gender beside each patient."""
    draw = random.Random("file")
    of = {who: (str(draw.randrange(20, 85)), draw.choice("FM")) for who in sorted(set(table["subject"]))}
    order = sorted(range(len(table["item"])), key=lambda row: table["subject"][row])
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["pid", "charted_on", *(name for name in table if name != "subject"), "age", "gender"])
    for row in order:
        who = table["subject"][row]
        writer.writerow([who, f"2025-{draw.randrange(1, 13):02d}-{draw.randrange(1, 29):02d}",
                         *(table[name][row] for name in table if name != "subject"), *of[who]])
    return out.getvalue()


def _read(text: str) -> Columns:
    rows = list(csv.reader(io.StringIO(text)))
    out = {name: [row[at] for row in rows[1:]] for at, name in enumerate(rows[0])}
    out["subject"] = out.pop("pid")
    return out


@contextlib.contextmanager
def _installed(tmp: pathlib.Path) -> "typing.Iterator[inside.Places]":
    places = inside.Places(tmp / "product" / "installation" / "synthtwin" / "inside", (), (), installation.system_name(), ())
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr("synthtwin.cli._INSIDE_RECORD_SHIPPED", True)
        patch.setattr(inside, "default_places", lambda: places)
        patch.setitem(T.FILES, "FEW", "charting.csv")
        patch.setitem(T.KNOWS, "FEW", KNOWS)
        patch.setitem(T.AGES, "FEW", ("age",))
        patch.setitem(T.PERSON, "FEW", "pid")
        yield places


def test_twenty_thousand_readings_through_the_commands(tmp_path: pathlib.Path) -> None:
    # Sixty items of some 330 readings each: past 500 different sets at an item each column stood apart before too.
    table = _charted(20000, 6, 1200, items=60)
    with _installed(tmp_path) as places:
        product = B.make_twins(tmp_path / "product", "FEW", _text(table), (0,), False)
        assert product.twins, product.errors
        kept = sorted(places.private.glob(f"*{inside.SUFFIX}"))[-1]
        record = inside.load_record(kept)
        zone = typing.cast("dict[str, typing.Any]", typing.cast("dict[str, typing.Any]", record["zones"])["keyed"])
        assert zone["key"] == "item" and zone[inside_keyed.COUNTED] == inside_keyed.ENTRY_PEOPLE
        few = _of_few(table, FREE)
        chance = _on(_charted(20000, 8, 1200, items=60), FREE, few)
        twin = _read(product.twins[0])
        assert _on(twin, FREE, few) <= 2 * chance + 60, (_on(twin, FREE, few), chance)
        unit_of = dict(zip(table["item"], table["unit"]))
        assert sum(1 for item, unit in zip(twin["item"], twin["unit"]) if unit_of[item] == unit) >= 0.99 * 20000
        # A RECORD OF VERSION 0.1.0 on the same description: the twin holds no more of the patients' rows, and its report
        # says of each column left out what to do.
        old = {**record, "zones": {**typing.cast("dict[str, typing.Any]", record["zones"]),
                                   "keyed": _of_010(zone, {**table, "item": table["item"]})}}
        inside.write_record(json.loads(json.dumps(old)), kept, places)
        out = tmp_path / "product" / "out"
        with B.installed(tmp_path / "product"):
            code, said = B.command(["generate", str(out / "charting-profile.json"), "--out-dir", str(out), "--seed", "1",
                                    "--replace"], False)
        assert code == 0, said
        older = _read((out / "charting-twin.csv").read_text(encoding="utf-8"))
        assert _on(older, FREE, few) <= 2 * chance + 60, (_on(older, FREE, few), chance)
        report = " ".join((out / "charting-twin-report.txt").read_text(encoding="utf-8").split())
        assert report.count(" ".join(generation.INSIDE_UNCOUNTED_NOTE.split())) == 4
