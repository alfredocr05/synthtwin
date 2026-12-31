"""A code keeps its own name, at an item with many rows and where names are left blank (plan P4-D788).

A long table of results has a column that says what each row is about, the item, and beside it a room, a monitor, a
specimen's code and that specimen's name. The private record holds for each item which cells of the other columns stand in
one row, as long as these make 500 different sets or fewer. Past that it held each column alone, and the twin dealt them
alone: on an invented table of 20,000 results the code stood beside its own name on 6 to 11 rows in 100, in version 0.1.0
too. And at every item the step that takes apart what few patients hold (P4-D783) read a blank as one more name: with 10
names in 100 left blank, the rarer codes stood beside their own on 72 rows in 100, in version 0.1.0 on all. A study by
specimen, by department or by reaction then counts a code under one heading and its name under another.

What is asked here, each clause red on the program before, or on the change named in the case:

* a code stands beside its own name, and beside what else it settles, for common and rare codes alike, whether the room and
  the monitor go with the item or not, and no column's count of a cell at an item moves;
* the room and the monitor stay alone: what one patient has is put together no more often than chance does it;
* names or codes left blank do not undo it, at any item, and each is blank as often as it was, alone and together;
* but where a blank means something -- the kind of isolation that a bed is for, filled for few patients -- a kind that one
  patient alone shows does not stay beside his bed;
* a few mistyped cells do not undo it either, and all large items are judged together, or one with two of them more than
  its share would lose its names; columns that go together on 98 rows in 100 stay apart, and so do those that repeat each
  other on a part of the rows alone;
* a code, its name and what it settles may make more than 500 sets where one or another is left blank, and stay joined; a
  column that is the same on every row of an item is not written with them there;
* an item that fewer than eleven people have joins nothing;
* an order's number, one to a row, repeats nothing, though it stands beside one cell of every other column;
* many codes may share one name, and the code leads though mistyped names are more in number;
* what few people hold there is taken apart as at every smaller item: a mistyped name stays beside its code, one fact, and
  the name of another code changes places, and neither comes out beside a room of that patient;
* names asked in one ward alone, or typed in two of them each in its way, stand beside their codes, and in their wards where
  codes and wards make 500 pairs or fewer, and no ward of the one patient who has a code there is tied to it;
* through the commands, on a table of 20,000 results.
"""

from __future__ import annotations

import collections
import csv
import io
import pathlib
import random
import typing

import pytest

import reliability_battery as B
import reliability_tables as T
import test_what_few_patients_hold_together as few
from synthtwin import inside, inside_keyed

Columns = dict[str, list[str]]
READINGS = {"heart rate": ("bpm", 82, 10), "systolic pressure": ("mmHg", 128, 16), "breathing rate": ("/min", 17, 3),
            "oxygen": ("%", 96, 2), "temperature": ("C", 37, 1), "pain score": ("points", 3, 1), "glucose": ("mg/dL", 130, 30),
            "urine output": ("mL", 320, 60), "diastolic pressure": ("mmHg", 74, 9), "sedation score": ("points", 1, 0.5)}
CULTURES = tuple(f"{what} culture" for what in ("blood", "urine", "wound", "sputum", "throat", "stool", "nasal", "catheter"))
CODES = {f"S{100 + 7 * at}": f"{place} {what}" for at, (place, what) in enumerate(
    (place, what) for place in ("left hand", "right hand", "left arm", "right arm", "central line", "port", "midstream", "foot",
                                "thigh", "neck", "scalp", "groin") for what in ("swab", "fluid", "tissue", "tube", "bottle"))}
VESSELS = ("plain", "with gel", "with broth", "sterile", "dark")
VESSEL_OF = {code: VESSELS[at * 3 % 5] for at, code in enumerate(CODES)}
TOLD = ["code", "name", "vessel"]
TOGETHER = "together"  # the record's word for the columns that an item with many different sets still holds joined


def _results(rows: int = 20000, seed: int = 1, cultures: float = 0.6, people: int = 1000, leaning: float = 0.0) -> Columns:
    """Readings, and cultures of a specimen: its code, the code's own name and the vessel that the code settles. The room
    and the monitor stand beside each by chance; on so many rows as ``leaning`` says the monitor is one of the item's own."""
    draw = random.Random(f"specimen-{seed}")
    codes = list(CODES)
    draw.shuffle(codes)
    often = [1 / (at + 4) for at in range(len(codes))]
    out: Columns = {name: [] for name in ("subject", "item", "reading", "unit", "room", "monitor", *TOLD)}
    for row in range(rows):
        if draw.random() < cultures:
            item, code = CULTURES[min(7, int(draw.expovariate(0.45)))], draw.choices(codes, often)[0]
            unit, reading = "CFU/mL", str(draw.randrange(4000))
        else:
            item, code = draw.choices(list(READINGS), (28, 22, 14, 10, 6, 5, 4, 3, 2, 2))[0], ""
            unit, middle, spread = READINGS[item]
            reading = f"{draw.gauss(middle, spread):.1f}"
        monitor = draw.randrange(120)
        if draw.random() < leaning:
            monitor = len(item) * 7 % 100 + draw.randrange(20)
        for name, cell in (("subject", f"P{row % people:05d}"), ("item", item), ("reading", reading), ("unit", unit),
                           ("room", f"room {draw.randrange(120)}"), ("monitor", f"monitor {monitor}"), ("code", code),
                           ("name", CODES.get(code, "")), ("vessel", VESSEL_OF.get(code, ""))):
            out[name] += [cell]
    return out


def _specimens(table: Columns) -> "list[int]":
    return [row for row, code in enumerate(table["code"]) if code]


def _mistyped(table: Columns, many: int, column: str = "name", seed: int = 3) -> Columns:
    """The table with a letter lost in so many cells of a column, each on a row of its own."""
    cells = list(table[column])
    for row in random.Random(f"typing-{seed}").sample(_specimens(table), many):
        cells[row] = cells[row][:2] + cells[row][3:]
    return {**table, column: cells}


def _own(table: Columns, twin: Columns, column: str = "name", of: "dict[str, str] | None" = None) -> "list[float]":
    """Of the twin's rows with a code and a cell in ``column``, the share on which the cell is the code's own: for the
    commonest third of the codes, the middle one and the rarest."""
    says = CODES if of is None else of
    often = collections.Counter(code for code in table["code"] if code in says)
    rank = [code for code, _rows in often.most_common()]
    third = {code: 3 * at // len(rank) for at, code in enumerate(rank)}
    right, every = [0, 0, 0], [0, 0, 0]
    for code, cell in zip(twin["code"], twin[column]):
        if code in third and cell:
            every[third[code]] += 1
            right[third[code]] += says[code] == cell
    return [right[at] / every[at] for at in range(3)]


def _together(zone: "dict[str, typing.Any]") -> "list[list[str]]":
    """The columns written joined at the items past 500 sets, each list once."""
    return sorted({tuple(each["labels"]): list(each["labels"]) for level in zone["levels"]
                   for each in level.get(TOGETHER, ())}.values())


def _counts_kept(zone: "dict[str, typing.Any]", table: Columns) -> None:
    """Every label column holds at each item each cell on as many rows as the table does."""
    for level in zone["levels"]:
        rows = [row for row, item in enumerate(table["item"]) if item == level["level"]]
        for name in level["labels"]:
            assert inside_keyed._label_counts(level, name) == collections.Counter(table[name][row] for row in rows), name


# -- the name, the vessel, the counts ----------------------------------------------------


@pytest.mark.parametrize("rows, cultures, leaning", [(20000, 0.6, 0.0), (40000, 0.06, 0.4)],
                         ids=["results", "readings, the monitor with the item"])
def test_a_code_stands_beside_its_own_name(rows: int, cultures: float, leaning: float) -> None:
    table = _results(rows, cultures=cultures, leaning=leaning)
    zone = few._zone(table)
    apart = [level for level in zone["levels"] if "apart" in level and any(
        cell for cell, _rows in (level["apart"].get("code") or [["", 0]])) or TOGETHER in level]
    assert apart and _together(zone) == [TOLD]
    assert all(set(level["apart"]) == set(level["labels"]) - set(TOLD) for level in apart)
    _counts_kept(zone, table)
    twin = few._twin(zone, table)
    assert _own(table, twin) == [1.0, 1.0, 1.0]
    assert _own(table, twin, "vessel", VESSEL_OF) == [1.0, 1.0, 1.0]
    for name in ("room", "monitor", "code", "name", "vessel"):
        if name in zone["levels"][0]["labels"]:
            assert collections.Counter(zip(twin["item"], twin[name])) == collections.Counter(zip(table["item"], table[name]))


def test_the_room_and_the_monitor_stay_alone() -> None:
    table = _results()
    twin = few._twin(few._zone(table), table)
    other = _results(seed=2)
    for names in (("item", "room", "monitor"), ("item", "code", "room"), ("item", "name", "monitor"),
                  ("item", "code", "name", "room", "monitor")):
        sets = few._of_few(table, names)
        assert few._on(twin, names, sets) <= 1.3 * few._on(other, names, sets) + 25, names


def test_a_code_with_all_it_says_may_make_more_than_500_sets() -> None:
    """180 codes at four items, every one of them past 500 sets, so that no other item shows which column tells which; names and
    vessels each left blank on 30 rows in 100. At one item every vessel is the same."""
    table = _results()
    rows = [row for row, item in enumerate(table["item"]) if item not in CULTURES[4:]]
    table = {name: [table[name][row] for row in rows] for name in table}
    draw = random.Random("three ways")
    names = {code + way: f"{CODES[code]} {way}" for code in CODES for way in "ABC"}
    table["code"] = [code and code + draw.choice("ABC") for code in table["code"]]
    table["name"] = [names[code] if code and draw.random() < 0.7 else "" for code in table["code"]]
    table["vessel"] = ["plain" if item == CULTURES[1] else vessel if draw.random() < 0.7 else ""
                       for item, vessel in zip(table["item"], table["vessel"])]
    zone = few._zone(table)
    joined = {level["level"]: level[TOGETHER] for level in zone["levels"] if TOGETHER in level}
    assert set(joined) == set(CULTURES[:4])
    assert [sorted(each["labels"]) for each in joined[CULTURES[0]]] == [TOLD] and len(joined[CULTURES[0]][0]["tuples"]) > 500
    assert [sorted(each["labels"]) for each in joined[CULTURES[1]]] == [["code", "name"]]
    assert min(_own(table, few._twin(zone, table), of=names)) >= 0.998


def test_an_item_few_people_have_joins_nothing() -> None:
    """Every item has its unit and its range; a second machine writes both in its own way, on one row in twenty. Eight people
    have a further item on 90 rows each, with a room and a monitor of its own on nearly every one."""
    table = _results()
    draw = random.Random("machines")
    for row in range(720):
        for name, cell in (("subject", f"R{row % 8}"), ("item", "a rare item"), ("reading", f"{draw.gauss(900, 9):.1f}"), ("unit", "drops"),
                           ("room", f"room {draw.randrange(120)}"), ("monitor", f"monitor {draw.randrange(120)}"), ("code", ""),
                           ("name", ""), ("vessel", "")):
            table[name] += [cell]
    second = [draw.random() < 0.05 for _row in table["item"]]
    table["range"] = [f"{len(item)} to 90" if other else f"{len(item)}-90" for item, other in zip(table["item"], second)]
    table["unit"] = [unit.upper() if other else unit for unit, other in zip(table["unit"], second)]
    levels = {level["level"]: level for level in few._zone(table)["levels"]}
    assert set(levels["a rare item"]["apart"]) == {"range", "unit"} and TOGETHER not in levels["a rare item"]
    assert any({"range", "unit"} <= set(each["labels"]) for each in levels["heart rate"][TOGETHER])


# -- mistyped cells, blanks, and the line ------------------------------------------------


@pytest.mark.parametrize("typed, rows, cultures, least", [(5, 20000, 0.6, 0.99), (20, 20000, 0.6, 0.98), (10, 40000, 0.08, 0.97)],
                         ids=["ten mistyped", "forty mistyped", "twenty at items with few rows"])
def test_mistyped_cells_do_not_undo_it(typed: int, rows: int, cultures: float, least: float) -> None:
    """The last case has one in 160 of its codes or names mistyped, and an item or two hold a few more than their share."""
    table = _mistyped(_mistyped(_results(rows, cultures=cultures, leaning=0.4), typed), typed, "code", 4)
    zone = few._zone(table)
    assert _together(zone) and all(sorted(names) == TOLD for names in _together(zone))
    twin = few._twin(zone, table)
    assert min(_own(table, twin)) >= least, _own(table, twin)


def _blanked(table: Columns, names: float, codes: float) -> Columns:
    """The table with so large a share of the names and of the codes left out, each on rows of its own."""
    draw = random.Random("blank")
    out = dict(table)
    for column, share in (("name", names), ("code", codes)):
        out[column] = ["" if draw.random() < share else cell for cell in table[column]]
    return out


@pytest.mark.parametrize("rooms", [False, True], ids=["500 sets or fewer", "more"])
@pytest.mark.parametrize("names, codes", [(0.06, 0.0), (0.1, 0.0), (0.3, 0.0), (0.6, 0.0), (0.0, 0.1), (0.3, 0.3), (0.6, 0.6)])
def test_a_blank_says_nothing_against_the_code_beside_it(rooms: bool, names: float, codes: float) -> None:
    table = _blanked(_results(), names, codes)
    if not rooms:
        table = {name: table[name] for name in table if name not in ("room", "monitor")}
    zone = few._zone(table)
    assert any("apart" in level for level in zone["levels"]) is rooms
    twin = few._twin(zone, table)
    assert min(_own(table, twin)) >= 0.998, _own(table, twin)
    assert min(_own(table, twin, "vessel", VESSEL_OF)) >= 0.998
    # ...and at each item code and name are blank as often as they were, alone and together.
    for one, other in ((True, False), (False, True), (True, True)):
        count = [collections.Counter(item for item, vessel, code, name in zip(each["item"], each["vessel"], each["code"], each["name"])
                                     if vessel and (not code) is one and (not name) is other) for each in (table, twin)]
        assert count[0] == count[1], (one, other)


def test_a_cell_that_one_patient_shows_beside_a_blank_is_no_fact_of_the_two() -> None:
    beds = [f"bed {row % 40}" for row in range(4000)]
    whose = [row // 4 for row in range(4000)]
    kinds = [f"kind {row % 40 % 3}" if row % 7 == 0 else "" for row in range(4000)]
    # Bed 5: one patient alone; bed 6: one, on two of his rows; bed 7: two; bed 8: nobody; bed 9: two kinds.
    alone = {5: [5], 6: [6, 6], 7: [7, 47], 8: [], 9: [9, 49]}
    for bed, rows in alone.items():
        for row in range(bed, 4000, 40):
            kinds[row] = ""
            whose[row] = whose[6] if bed == 6 else whose[row]
        for row in rows:
            kinds[row] = "kind 1"
    kinds[49] = "kind 2"
    laws = {"bed": {"kind": True}}
    says = inside_keyed._says({"bed": beds, "kind": kinds}, inside_keyed._Told(laws, {}, whose), "bed", "kind")
    assert says["bed 7"] == "kind 1" and says["bed 8"] == "" and says["bed 10"] == "kind 1"
    assert not {"bed 5", "bed 6", "bed 9"} & set(says)
    # ...of a bed that is never blank there one patient is enough, as of a code that one patient has.
    kinds = [kind if bed != "bed 5" else "kind 1" for bed, kind in zip(beds, kinds)]
    whose = [person if bed != "bed 5" else 1 for bed, person in zip(beds, whose)]
    says = inside_keyed._says({"bed": beds, "kind": kinds}, inside_keyed._Told(laws, {}, whose), "bed", "kind")
    assert says["bed 5"] == "kind 1"


def _isolated(table: Columns) -> Columns:
    """Every patient has one bed at his readings and one at his cultures, some beds hardly used; one patient in four is in
    isolation, which stands beside his cultures, and the bed settles of which kind."""
    draw = random.Random("beds")
    kind = {bed: draw.choice(("contact", "droplet", "airborne")) for bed in range(190)}
    here, there = [1 / (bed + 2) for bed in range(190)], [1 / ((bed + 60) % 190 + 2) for bed in range(190)]
    people = sorted(set(table["subject"]))
    bed = {(who, at): draw.choices(range(190), there if at else here)[0] for who in people for at in (True, False)}
    apart = {who: draw.random() < 0.25 for who in people}
    at = [(who, bool(code)) for who, code in zip(table["subject"], table["code"])]
    return {**table, "bed": [f"bed {bed[each]}" for each in at],
            "isolation": [kind[bed[each]] if each[1] and apart[each[0]] else "" for each in at]}


def test_a_blank_that_means_something_ties_no_patient_to_his_bed() -> None:
    table = _isolated(_results(people=1500))
    zone = few._zone(table)
    assert ["bed", "isolation"] in _together(zone)
    held: "dict[tuple[str, str], set[str]]" = collections.defaultdict(set)
    for who, bed, kind in zip(table["subject"], table["bed"], table["isolation"]):
        if kind:
            held[bed, kind].add(who)
    own = {pair for pair in held if len(held[pair]) == 1}
    real = sum(1 for pair in zip(table["bed"], table["isolation"]) if pair in own)
    assert real >= 150
    for seed in (7, 8):
        twin = few._twin(zone, table, seed)
        # ...of these rows chance alone, over the beds as the items have them, gives about one in five.
        assert sum(1 for pair in zip(twin["bed"], twin["isolation"]) if pair in own) <= 0.4 * real
        # The kind stands beside a bed for it all the same, but for those.
        kind = {pair[0]: pair[1] for pair in held if len(held[pair]) > 1}
        right = [kind[bed] == cell for bed, cell in zip(twin["bed"], twin["isolation"]) if cell and bed in kind]
        assert sum(right) >= 0.9 * len(right)


def _repeats(first: "list[str]", second: "list[str]", whose: "list[int]", everywhere: "tuple[int, int]" = (100, 1)) -> bool:
    """Whether at an item the second column only repeats the first; ``everywhere``: all such items together, here one row in
    100 against it."""
    return inside_keyed._only_repeats(inside_keyed._against(first, second, whose), everywhere)


def test_columns_that_merely_go_together_stay_apart() -> None:
    first = [f"S{row % 40}" for row in range(4000)]
    whose = [row // 4 for row in range(4000)]
    for odd, alone, with_others in ((0, True, True), (18, True, True), (24, False, True), (40, False, False), (80, False, False)):
        second = ["another" if row % 50 == 0 and row < 50 * odd else f"name {row % 40}" for row in range(4000)]
        assert inside_keyed._against(first, second, whose)[:2] == (4000, odd)
        assert _repeats(first, second, whose) is alone, odd
        # ...and where at all such items together 995 rows in 1,000 hold the right name, as nearly as chance allows.
        assert _repeats(first, second, whose, (40000, 200)) is with_others, odd
    # The table's own rows, 98 in 100 of them right.
    table = _results()
    draw = random.Random("98")
    table["name"] = [draw.choice(list(CODES.values())) if name and draw.random() < 0.02 else name for name in table["name"]]
    assert _together(few._zone(table)) == [["code", "vessel"]]


def test_columns_that_repeat_only_in_the_rows_read_stay_apart(monkeypatch: pytest.MonkeyPatch) -> None:
    """Which column tells which is read off a part of an item's rows, whether it repeats it there off all of them."""
    table = _results()
    monkeypatch.setattr(inside_keyed, "TELLS_ENTRIES", 4000)
    far = [level["level"] for level in few._zone(table)["levels"] if "apart" in level]
    assert len(far) >= 4
    for item in far:
        rows = [row for row, each in enumerate(table["item"]) if each == item]
        for at in inside_keyed._spread_rows(len(rows), 4000 // len(far)):
            table["monitor"][rows[at]] = f"monitor {table['room'][rows[at]][5:]}"
    zone = few._zone(table)
    assert [level["level"] for level in zone["levels"] if "apart" in level] == far and _together(zone) == [TOLD]


# -- what repeats nothing ----------------------------------------------------------------


def test_a_number_of_its_own_on_every_row_repeats_nothing() -> None:
    rows = 4000
    whose = [row // 4 for row in range(rows)]
    rooms = [f"room {row * 7 % 120}" for row in range(rows)]
    orders = [f"A{row:05d}" for row in range(rows)]
    assert not _repeats(orders, rooms, whose, (rows, 0))
    # ...on a few rows only, the others blank; a number on two rows of one patient; and one that few rows share.
    assert not _repeats([order if row % 25 == 0 else "" for row, order in enumerate(orders)], rooms, whose, (rows, 0))
    pairs = [f"A{row // 2:05d}" for row in range(rows)]
    assert not _repeats(pairs, [rooms[row // 2] for row in range(rows)], whose, (rows, 0))
    assert _repeats([f"A{row % 50}" for row in range(rows)], [f"room {row % 50 % 7}" for row in range(rows)], whose, (rows, 0))
    # In a table: the number stands at one item only, on fewer rows than a label may have spellings; at the others a word.
    table = _results()
    left = iter(orders[:190])
    table["order"] = [("by a machine" if not code else next(left, "") if item == CULTURES[0] else "")
                      for item, code in zip(table["item"], table["code"])]
    zone = few._zone(table)
    level = next(each for each in zone["levels"] if each["level"] == CULTURES[0])
    assert "order" in level["labels"] and "order" in level["apart"] and _together(zone) == [TOLD]


def test_a_column_nearly_the_same_everywhere_ties_no_others() -> None:
    table = _results()
    table["method"] = [("by hand" if row % 400 == 0 else "machine") if not code else "by disk" if row % 400 == 0 else "plate"
                       for row, code in enumerate(table["code"])]
    zone = few._zone(table)
    assert not any("room" in names or "monitor" in names for names in _together(zone))
    twin = few._twin(zone, table)
    assert _own(table, twin) == [1.0, 1.0, 1.0]
    sets = few._of_few(table, ("item", "room", "monitor"))
    assert few._on(twin, ("item", "room", "monitor"), sets) <= 1.3 * few._on(_results(seed=2), ("item", "room", "monitor"), sets)


def _lists(cells: Columns, laws: "dict[str, tuple[str, ...]]") -> "list[list[str]]":
    whose = [row // 6 for row in range(6000)]
    says = {first: [second for second in sorted(laws.get(first, ())) if _repeats(cells[first], cells[second], whose)] for first in cells}
    many = {name: len(set(cells[name])) for name in cells}
    return [table.names for table in inside_keyed._told_tables(cells, list(range(6000)), whose, many, says)]


def test_many_codes_share_one_name_and_the_code_leads() -> None:
    draw = random.Random("lead")
    codes = [f"S{draw.randrange(30)}" for _row in range(6000)]
    names = [f"name {int(code[1:]) % 10}" for code in codes]
    wards = [f"ward {int(name[5:]) % 3}" for name in names]
    for row in range(0, 6000, 240):
        names[row] = f"nme {row}"
    assert len(set(names)) > len(set(codes))
    laws: "dict[str, tuple[str, ...]]" = {"code": ("name", "ward"), "name": ("ward",)}
    assert _lists({"name": names, "code": codes, "ward": wards}, laws) == [["code", "name", "ward"]]
    # ...through the name, too, where the code by itself falls short of the line for the ward.
    assert _lists({"name": names, "code": codes, "ward": wards}, {"code": ("name",), "name": ("ward",)}) == [["code", "name", "ward"]]
    # ...and a column that two others tell goes with one of them alone.
    rooms, nurses = [f"room {row % 60}" for row in range(6000)], [f"nurse {row % 12}" for row in range(6000)]
    wards = [f"ward {row % 6}" for row in range(6000)]
    assert _lists({"nurse": nurses, "room": rooms, "ward": wards}, {"room": ("ward", "nurse"), "nurse": ("ward",)}) == [
        ["room", "nurse", "ward"]]
    nurses = [f"nurse {row % 6 + 6 * (row // 60 % 2)}" for row in range(6000)]
    assert _lists({"nurse": nurses, "room": rooms, "ward": wards}, {"room": ("ward",), "nurse": ("ward",)}) == [["room", "ward"]]


# -- what few people hold ----------------------------------------------------------------


def test_a_mistyped_name_stays_beside_its_code_and_no_room_of_the_patient() -> None:
    table = _mistyped(_results(), 20)
    typed = {(code, name) for code, name in zip(table["code"], table["name"]) if name and name not in CODES.values()}
    assert len(typed) >= 15
    zone = few._zone(table)
    for seed in (7, 8, 9):
        twin = few._twin(zone, table, seed)
        assert {(code, name) for code, name in zip(twin["code"], twin["name"]) if name and name not in CODES.values()} == typed
        for beside in ("room", "monitor"):
            real = {(name, other) for name, other in zip(table["name"], table[beside]) if name and name not in CODES.values()}
            assert sum(1 for pair in zip(twin["name"], twin[beside]) if pair in real) <= 3, (seed, beside)


@pytest.mark.parametrize("blank", [0.0, 0.3], ids=["every row with a code", "code and name blank on three rows in ten"])
def test_the_name_of_another_code_comes_out_beside_no_room_of_the_patient(blank: float) -> None:
    table = _results()
    draw = random.Random("another")
    for row in _specimens(table):
        if draw.random() < blank:
            table["code"][row] = table["name"][row] = ""
    rows = draw.sample(_specimens(table), 30)
    for row in rows:
        table["name"][row] = draw.choice([name for name in CODES.values() if name != CODES[table["code"][row]]])
    zone = few._zone(table)
    assert _together(zone) and all(sorted(names) == TOLD for names in _together(zone))
    _counts_kept(zone, table)
    for seed in (7, 8, 9):
        twin = few._twin(zone, table, seed)
        for beside in ("room", "monitor"):
            real = {(table["code"][row], table["name"][row], table[beside][row]) for row in rows}
            assert sum(1 for each in zip(twin["code"], twin["name"], twin[beside]) if each in real) <= 3, (seed, beside)
        # ...such a name changes places with that of a row of its code, or of a few codes where its own has too few people:
        # no more than three rows for each on which the name is not the code's own.
        assert sum(1 for code, name in zip(twin["code"], twin["name"]) if code and CODES[code] != name) <= 90
        # ...and never with a blank one that stands beside a blank code: as many rows as before hold neither.
        assert not [name for code, name in zip(twin["code"], twin["name"]) if name and not code]


# -- names that one ward asks for, or each ward in its own way ----------------------------


WARDS = ("intensive care", "surgery", "medicine", "maternity", "children", "oncology", "heart", "emergency", "eyes", "burns",
         "kidney", "nerves", "lungs", "elderly")


def _in_wards(table: Columns, wards: int, named: int) -> Columns:
    """The table with a ward, intensive care the commonest one at the cultures; a specimen has its name in the first
    ``named`` wards only, typed in each in that ward's own way."""
    draw = random.Random("wards")
    here, there = [30] + [70 / (at + 2) for at in range(1, wards)], [4] + [70 / (wards + 1 - at) for at in range(1, wards)]
    out = {**table, "ward": [draw.choices(WARDS[:wards], here if code else there)[0] for code in table["code"]]}
    way = {WARDS[at]: ("", " (S)")[at] for at in range(named)}
    out["name"] = [name + way[ward] if name and ward in way else "" for name, ward in zip(table["name"], out["ward"])]
    return out


def _lone_wards(table: Columns) -> "set[tuple[str, str]]":
    """The codes with a ward in which one patient alone has them."""
    held: "dict[tuple[str, str], set[str]]" = collections.defaultdict(set)
    for who, code, ward in zip(table["subject"], table["code"], table["ward"]):
        if code:
            held[code, ward].add(who)
    return {pair for pair in held if len(held[pair]) == 1}


@pytest.mark.parametrize("rooms, wards, named", [(True, 8, 1), (False, 8, 1), (True, 8, 2), (True, 12, 1), (True, 12, 2)],
                         ids=["one ward", "one ward, 500 sets or fewer", "two wards", "one ward of many", "two wards of many"])
def test_names_asked_in_a_ward_stay_in_it_and_tie_no_patient_to_his(rooms: bool, wards: int, named: int) -> None:
    table = _in_wards(_results(), wards, named)
    if not rooms:
        table = {name: table[name] for name in table if name not in ("room", "monitor")}
    other = _in_wards(_results(seed=2), wards, named)
    zone = few._zone(table)
    assert any("apart" in level for level in zone["levels"]) is rooms
    _counts_kept(zone, table)
    alone = _lone_wards(table)
    chance = sum(1 for pair in zip(other["code"], other["ward"]) if pair in alone)
    # ...codes and wards of more than 500 pairs at an item are not written joined: there the names are right, not their wards.
    joined = {len(names) for names in _together(zone) if "ward" not in names}
    assert joined <= {3} and bool(joined) is (wards > 8)
    for seed in (7, 8):
        twin = few._twin(zone, table, seed)
        read = [(CODES[code], name.replace(" (S)", "")) for code, name in zip(twin["code"], twin["name"]) if code and name]
        assert len(read) >= 1000 and sum(own == name for own, name in read) >= 0.99 * len(read)
        way = [ward == WARDS[name.endswith(" (S)")] for name, ward in zip(twin["name"], twin["ward"]) if name]
        assert wards > 8 or sum(way) >= 0.99 * len(way), sum(way) / len(way)
        assert sum(1 for pair in zip(twin["code"], twin["ward"]) if pair in alone) <= 1.3 * chance + 5, (seed, chance)


def test_a_few_names_typed_in_another_ward_do_not_part_the_names_from_theirs() -> None:
    """One name in 200, and only at items past 500 sets, so that no other item shows which column tells which."""
    table = _in_wards(_results(), 8, 1)
    rows = [row for row, item in enumerate(table["item"]) if item not in CULTURES[4:]]
    table = {name: [table[name][row] for row in rows] for name in table}
    for row in random.Random("elsewhere").sample([row for row, name in enumerate(table["name"]) if table["code"][row] and not name], 12):
        table["name"][row] = CODES[table["code"][row]]
    zone = few._zone(table)
    assert any("ward" in names for names in _together(zone))
    twin = few._twin(zone, table)
    own = [ward == WARDS[0] for name, ward in zip(twin["name"], twin["ward"]) if name]
    assert sum(own) >= 0.98 * len(own)


# -- through the commands ----------------------------------------------------------------


def _written(table: Columns) -> str:
    """The table as a file, each patient's rows together. No day and no age beside them, as the other files of these tests have:
    with those the commands take the specimen's code itself for the item, and ask nothing of this rule."""
    order = sorted(range(len(table["item"])), key=lambda row: table["subject"][row])
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["pid" if name == "subject" else name for name in table])
    writer.writerows([table[name][row] for name in table] for row in order)
    return out.getvalue()


def test_twenty_thousand_results_through_the_commands(tmp_path: pathlib.Path) -> None:
    """Ten cells mistyped, and one name in ten left blank."""
    table = _blanked(_mistyped(_mistyped(_results(), 5), 5, "code", 4), 0.1, 0.0)
    knows = {"pid": "identifier", "reading": "measurement", "unit": "keep",
             **{name: "no" for name in ("item", "room", "monitor", *TOLD)}}
    with few._installed(tmp_path) as places, pytest.MonkeyPatch.context() as patch:
        patch.setitem(T.KNOWS, "FEW", knows)
        patch.setitem(T.AGES, "FEW", ())
        product = B.make_twins(tmp_path / "product", "FEW", _written(table), (0,), False)
        assert product.twins, product.errors
        record = inside.load_record(sorted(places.private.glob(f"*{inside.SUFFIX}"))[-1])
        zone = typing.cast("dict[str, typing.Any]", typing.cast("dict[str, typing.Any]", record["zones"])["keyed"])
        assert zone["key"] == "item"
        assert _together(zone) and all(sorted(names) == TOLD for names in _together(zone))
        twin = few._read(product.twins[0])
    assert min(_own(table, twin)) >= 0.99, _own(table, twin)
    assert min(_own(table, twin, "vessel", VESSEL_OF)) >= 0.99
    assert abs(sum(1 for code, name in zip(twin["code"], twin["name"]) if code and not name)
               - sum(1 for code, name in zip(table["code"], table["name"]) if code and not name)) <= 40
    sets = few._of_few(table, ("item", "room", "monitor"))
    assert few._on(twin, ("item", "room", "monitor"), sets) <= 1.3 * few._on(_results(seed=2), ("item", "room", "monitor"), sets)
