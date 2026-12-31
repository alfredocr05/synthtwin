"""No made-up cell gives the street address of a few real people (version 0.1.1, plan P4-D782).

A street address is an identifier (45 CFR 164.514(b)(2)(i)(B)), and no number in it tells that it is one person's: many live at a
number 28 and many in Oak Lane, and one family at 28 Oak Lane. So `lives at 28 Oak Lane` was made up from the numbers of Oak Lane's own
houses, and every one was a real patient's home. An address is now read whole, whatever words stand around it, by the writer of
a twin (`inside_text._addresses`) and by the last check (`twin_checks._homes_met`). Every address here is invented, from a seed.
"""

from __future__ import annotations

import collections
import contextlib
import csv
import io
import json
import pathlib
import random
import re
import typing

import check_tables as made
import pytest

from synthtwin import cli, inside, inside_text, installation, twin_checks

FLOOR = 11
STREETS = ("Oak Lane", "Mill Road", "Elm Street", "Lake Avenue", "Cedar Lane", "Amber Road")
SAID = ("lives with daughter", "uses a walker", "needs a ride", "no stairs")
Say = typing.Callable[[int, str, int, int], str]
# An address as this file reads it by itself: the house's number, its street, and a dwelling's number behind it or before.
STREET = re.compile(r"(\d+) ([a-z]+ (?:lane|road|street|avenue|ln|rd|st|ave|drive))\b|([a-z]+ (?:lane|road|street|avenue)) (\d+)", re.IGNORECASE)
DWELLING = re.compile(r"(?:apt |unit |#|room )(\d+)")
LONG = {"Ln": "Lane", "Rd": "Road", "St": "Street", "Ave": "Avenue"}
FORMS: "dict[str, Say]" = {
    "with a dwelling": lambda house, street, dwelling, visit: f"{house} {street} apt {dwelling}",
    "in items": lambda house, street, dwelling, visit: f"{house} {street} / Harborview / apt {dwelling}",
    "a dwelling first": lambda house, street, dwelling, visit: f"apt {dwelling}, {house} {street}",
    "a number sign": lambda house, street, dwelling, visit: f"{house} {street} #{dwelling}",
    "in a remark": lambda house, street, dwelling, visit: f"lives at {house} {street} unit {dwelling}, {SAID[visit % 4]}, seen {visit + 1} times",
    "the house alone": lambda house, street, dwelling, visit: f"{house} {street}, Harborview",
    "the number behind": lambda house, street, dwelling, visit: f"{street} {house}",
    "a house in a remark": lambda house, street, dwelling, visit: f"lives at {house} {street}, {SAID[visit % 4]}, seen {visit + 1} times",
    "in capitals": lambda house, street, dwelling, visit: f"{house} {_short(street).upper()} HARBORVIEW",
}
ALONE = ("the house alone", "the number behind", "a house in a remark", "in capitals")


def _short(street: str) -> str:
    for short, long in LONG.items():
        street = street.replace(f" {long}", f" {short}")
    return street


def _home(text: str) -> "tuple[str, str, str] | None":
    """The house, the street and the dwelling a text says (`FORMS`)."""
    found = STREET.search(text)
    if found is None:
        return None
    house, street = (found.group(1), found.group(2)) if found.group(1) else (found.group(4), found.group(3))
    name, _space, kind = street.title().rpartition(" ")
    inside_it = DWELLING.search(text)
    return house, f"{name} {LONG.get(kind, kind)}", inside_it.group(1) if inside_it else ""


def _people(alone: bool, seed: int = 1, people: int = 300) -> "list[tuple[int, str, int]]":
    """A home of their own for each of the first patients: every house number, every street and every dwelling's number is fifteen patients' or
    more, and the whole address is one's."""
    numbers = people // 15
    streets = [f"{name} {kind}" for name in ("Oak", "Mill", "Elm", "Lake", "Cedar") for kind in ("Lane", "Road", "Street", "Avenue")] if alone else list(STREETS)
    own = [(10 + one % numbers, streets[(one // numbers + one) % len(streets)], 0 if alone else 1 + (7 * one + one // numbers) % numbers) for one in range(people)]
    random.Random(seed).shuffle(own)
    return own


def _column(say: Say, own: "list[tuple[int, str, int]]", people: int = 600, rows: int = 4) -> "tuple[list[str], list[int]]":
    cells = [say(*own[person], visit) if person < len(own) else "routine follow up" for person in range(people) for visit in range(rows)]
    return cells, [person for person in range(people) for _visit in range(rows)]


def _keep(cells: "list[str]", people: "list[int]") -> "list[str]":
    held: "dict[str, set[int]]" = {}
    for cell, person in zip(cells, people):
        held.setdefault(cell, set()).add(person)
    return sorted(cell for cell in held if len(held[cell]) >= FLOOR)


def _entry(cells: "list[str]", people: "list[int]", mode: str = inside_text.MODE_TAIL) -> "dict[str, typing.Any]":
    entry = inside_text.entry_of(cells, mode, _keep(cells, people), people, FLOOR)
    assert entry is not None, "the column is learned"
    return entry


def _written(entry: "dict[str, typing.Any]", cells: "list[str]", people: "list[int]", seed: int = 7) -> "list[str]":
    """The cells made up for the texts that few people hold."""
    keep, names = set(_keep(cells, people)), dict[str, str]()
    stand_in = [cell if cell in keep else names.setdefault(cell, f"group-{len(names) + 1}") for cell in cells]
    twin = inside_text.write_column(inside_text.zone_of({"note": entry}), "note", stand_in, seed, people)
    assert twin is not None
    return [cell for cell in twin if cell not in keep]


def _of_few(cells: "list[str]", people: "list[int]") -> "set[typing.Any]":
    """The addresses 1 to 10 people have, and the houses of theirs."""
    held: "dict[typing.Any, set[int]]" = {}
    for cell, person in zip(cells, people):
        home = _home(cell)
        if home is not None:
            held.setdefault(home, set()).add(person)
            held.setdefault(home[:2], set()).add(person)
    return {home for home in held if len(held[home]) < FLOOR}


def _real_homes(made_up: "list[str]", few: "set[typing.Any]") -> "list[str]":
    return [cell for cell in made_up for home in [_home(cell)] if home is not None and (home in few or home[:2] in few)]


@pytest.mark.parametrize("mode", [inside_text.MODE_TAIL, inside_text.MODE_FREE])
@pytest.mark.parametrize("form", sorted(FORMS))
def test_no_patient_s_home_is_made_up(form: str, mode: str) -> None:
    """Three hundred patients with a home of their own of numbers and streets that many share, whatever words stand around it. Mutant: an
    address not read at all (`_addresses` empty), by which all 1,200 cells of `the house alone` were real homes."""
    cells, people = _column(FORMS[form], _people(form in ALONE))
    few = _of_few(cells, people)
    assert len(_real_homes(cells, few)) == 1200, "the table's own"
    entry = _entry(cells, people, mode)
    for seed in (3, 7):
        twin = _written(entry, cells, people, seed)
        assert _real_homes(twin, few) == []
        # ...and the column still holds addresses, of the streets it had.
        assert sum(_home(cell) is not None for cell in twin) > 0.9 * len(twin) > 1000
        assert {home[1] for cell in twin for home in [_home(cell)] if home} <= {home[1] for home in map(_home, cells) if home}


def test_a_list_of_the_parts_of_an_address_gives_none(monkeypatch: pytest.MonkeyPatch) -> None:
    """The house, the town and the dwelling as items of a list, drawn apart and in any order: a house twelve patients share, and a dwelling of its number in twelve houses. Mutants:
    `_addresses` empty; a made-up address not asked (`_tells_of_few`)."""
    own = [(20 + person % 6, STREETS[person // 6 % 4], 1 + person // 24) for person in range(300)]
    cells, people = _column(lambda house, street, dwelling, visit: f"{house} {street};Harborview;apt {dwelling}", own)
    few = _of_few(cells, people)
    entry = _entry(cells, people)
    assert "list" in entry
    twin = [cell for seed in range(4) for cell in _written(entry, cells, people, seed)]
    assert _real_homes(twin, few) == [] and sum(_home(cell) is not None for cell in twin) > 2000
    monkeypatch.setattr(inside_text, "_addresses", lambda _tokens: [])
    assert _real_homes([cell for seed in range(4) for cell in _written(_entry(cells, people), cells, people, seed)], few)


@pytest.mark.parametrize("form", ["with a dwelling", "in a remark"])
def test_a_held_column_s_blank_cells_give_none(form: str) -> None:
    """The cells that the description left blank are filled with texts made up as any other. Mutant: `_addresses` empty, by which 2,034 of 2,400 held a real patient's home."""
    cells, people = _column(FORMS[form], _people(False))
    keep = set(_keep(cells, people))
    entry = inside_text.entry_of(cells, inside_text.MODE_HELD, sorted(keep), people, FLOOR, [cell not in keep for cell in cells])
    assert entry is not None
    for seed in (3, 7):
        filled = inside_text.write_column(inside_text.zone_of({"note": entry}), "note", [cell if cell in keep else "" for cell in cells], seed, people)
        assert filled is not None and sum(_home(cell) is not None for cell in filled) == 1200
        assert _real_homes(filled, _of_few(cells, people)) == []


def test_the_number_put_in_place_is_nobody_s_house() -> None:
    """A street whose ninety houses of two figures are a patient's each: the made-up ones have three figures, for no number of two is free. Mutants:
    `_another_house` takes the first number it draws; it does not draw a longer one."""
    own = [(10 + person % 90, ("Oak Lane", "Mill Road")[person // 90], 0) for person in range(180)]
    cells, people = _column(FORMS["the house alone"], own)
    twin = _written(_entry(cells, people), cells, people)
    assert _real_homes(twin, _of_few(cells, people)) == []
    assert {len(home[0]) for cell in twin for home in [_home(cell)] if home} == {3}


def test_in_a_town_full_of_houses_the_numbers_stay_as_long_as_they_are() -> None:
    """Two streets that have nine in ten of the numbers of four figures between them, each its own: a made-up house takes a number of the other street, which is nobody's house on this one, rather than
    one of five figures. Mutant: a house's number asked alone, whatever its street (`_asked`), by which three made-up houses in four had five figures and learning took four times as long."""
    own = [(number, ("Oak Lane", "Mill Road")[number % 2], 0) for number in range(1000, 10000) if number % 10]
    cells, people = _column(FORMS["the house alone"], own, len(own), 1)
    twin = _written(_entry(cells, people), cells, people)
    homes = [home for home in map(_home, twin) if home]
    # ...every free number of a street is wanted here: the last house or two may find none, and keep the description's stand-in.
    assert len(own) - 3 <= len(homes) == len(set(homes)) and _real_homes(twin, _of_few(cells, people)) == []
    assert sum(len(home[0]) == 4 for home in homes) > 0.9 * len(own)


def test_two_houses_of_a_street_stay_two() -> None:
    """As many different addresses as in the table, or nearly. Mutant: the numbers already `given` on a street not asked, so that every fourth house became another's."""
    cells, people = _column(FORMS["the house alone"], _people(True))
    twin = _written(_entry(cells, people), cells, people)
    assert len({_home(cell) for cell in twin if _home(cell)}) > 0.93 * 300


def test_a_house_that_eleven_patients_share_keeps_its_number() -> None:
    """A nursing home's address says nobody's name; the room in it says one patient's. Mutants: the number of every house changed; the dwelling's number not
    read with its house, or left because the house is many people's."""
    own = [(100, "Hill Road", 200 + person) for person in range(60)] + [(300, "Hill Road", 200 + 3 * person) for person in range(60)]
    cells, people = _column(lambda house, street, room, visit: f"{house} {street}, room {room}", own)
    twin = _written(_entry(cells, people), cells, people)
    assert {_home(cell)[0] for cell in twin if _home(cell)} == {"100", "300"}  # type: ignore[index]
    real = {_home(cell) for cell in cells}
    assert sum(_home(cell) is not None for cell in twin) > 400 and not {_home(cell) for cell in twin if _home(cell)} & real


def test_a_house_of_many_towns_is_one_family_s_with_its_town() -> None:
    """`12 Main Street` stands in forty towns and is many people's; `12 Main Street Corvale` is one family's. Mutant: `_words_beside` empty, by which 99 cells in 100 were a real
    patient's whole address."""
    draw = random.Random(4)
    towns = [first + last for first in ("Cor", "Bel", "Dun", "Fen", "Gil", "Hol", "Kes", "Mar") for last in ("vale", "wick", "mont", "stead", "ford")]
    own = [(1 + draw.randrange(20), draw.choice(("Main Street", "Church Road")), draw.choice(towns)) for _person in range(1000)]
    cells = [f"{house} {street} {town}" for house, street, town in own for _visit in range(2)]
    people = [person for person in range(1000) for _visit in range(2)]
    houses = collections.Counter((house, street) for house, street, _town in own)
    assert min(houses.values()) >= FLOOR, "no house alone is a few people's"
    held = collections.Counter(own)
    few = {f"{house} {street} {town}" for house, street, town in held if held[(house, street, town)] < FLOOR}
    twin = _written(_entry(cells, people), cells, people)
    assert not few & set(twin) and sum(_home(cell) is not None for cell in twin) > 1500


def test_a_record_that_read_no_address_keeps_the_described_cells() -> None:
    """The entry of a record of version 0.1.0, which counted no numbers of few people: its street addresses are not written. Mutant: `_points_in_words` without the addresses."""
    cells, people = _column(FORMS["the house alone"], _people(True))
    entry = _entry(cells, people)
    del entry[inside_text.NUMBERS_OF_FEW]
    keep = set(_keep(cells, people))
    stand_in = [cell if cell in keep else "group-1" for cell in cells]
    twin = inside_text.write_column(inside_text.zone_of({"note": entry}), "note", stand_in, 7, people)
    assert twin is None or twin == stand_in


# -- what is an address and what is none ------------------------------------------------------------------------------------


ADDRESSES = {
    "oak lane 28": "28 Oak Lane|28 Oak Ln|28 OAK LANE|28 oak lane|Oak Lane 28|lives at Oak Lane 28|address:28 Oak Lane|lives at 28 Oak Lane, uses a walker|28 Oak Lane\nHarborview|seen 10:30; 28 Oak Lane|"
                   "28, Oak Lane, Harborview|28;Oak Lane;Harborview|Oak Lane;28;Harborview|routine|28|Oak Ln|28 / Oak Lane / Harborview",
    "oak lane b 28": "28b Oak Lane|28B Oak Ln, Harborview",
    "oak lane 28 22": "28 Oak Lane apt 22|28 Oak Lane, Apt. 22|28 Oak Ln #22|28 Oak Lane 22|apt 22, 28 Oak Lane|28 Oak Lane / Harborview / apt 22|28 Oak Lane;Harborview;unit 22|28 Oak Lane, room 22",
    "oak drive 28": "28 Oak Dr|28 Oak Drive|28 OAK DR|lives at 28 oak dr with his wife|28 Oak Dr, Harborview NY 10001|28 OAK DR HARBORVIEW",
    "oak street 28": "28 Oak St|28 Oak St.|28 oak st|28 OAK ST HARBORVIEW NY 10001|28 OAK ST HARBORVIEW|28 oak st harborview|Oak Street No. 28",
    "king court 28": "28 King's Ct|28 King\u2019s Court, Harborview",
    "avenue b 28": "28 Avenue B|lives at 28 Avenue B",
    "mill court 28": "28 Mill Ct|28 Mill Court|12-28 Mill Ct",
    "3rd avenue 1234": "1234 3rd Ave|1234 3rd Avenue, Harborview",
    "highway 6 88": "88 Highway 6|lives at 88 Highway 6",
    "route 9 88": "88 Route 9|lives at 88 Route 9",
    "state route 88 9": "88 State Route 9, Harborview",
    "po box 123": "PO Box 123|P.O. Box 123|Post Office Box 123",
}
NONE = (
    "room 4 bed 2|unit 3|lot 12|Dr Lee|seen by Dr Lee at 10|2 Dr Lee|4 North Dr Lee|ST elevation|ST elevation 2 mm|1 ST elevation|CT head 2|2 CT head|"
    "respiratory drive|poor respiratory drive 2|2 way|3 way stopcock|place 2 drains|2 drains in place|1 court date|1 missed court date|IV line 2|Foley 16 Fr|"
    "T4 way|stage 2|level 3|seen 3, Mill Road clinic|BP 120/80, HR 72, Mill Road clinic|2034, Mill Road clinic|10/3/2034, Mill Road clinic|2 oral route|given 2 route 3|60 DULOXETINE DR CAPSULES|1 URGENT CT ABDOMEN|20 leave one row blank|3 cm alveolar ridge|take 1 tablet nightly, do not drive|2 hour drive|64 SLICE CT|3 D CT|5000 UNITS SQ|1 ST VISIT|4 times a row|"
    "Age 40 Dr Lee|visit 3 Mill Road|fell on Elm Street 28 days ago|hit by car on Mill Road 2 days ago|walked 2 up the road|10:30 Mill Road clinic|"
    "used 2 bags street clothes|1. low libido 2. poor drive|2 x 2 cm square|Billing on the 1st and the 15th|100-50-75 GRAN PK SQ|12 lead ECG with ST elevation|"
    "2 old street clothes|2 Prior Ct Scans|1 New Ct Order"
).split("|")


@pytest.mark.parametrize("whole", sorted(ADDRESSES))
def test_an_address_is_read_whole_whatever_way_it_is_written(whole: str) -> None:
    """Mutants: a street's short word read as another street's; the number behind the name, a dwelling before the house or a mark between them not read."""
    for text in ADDRESSES[whole].replace("routine|28|Oak Ln", "routine~28~Oak Ln").split("|"):
        text = text.replace("~", "|")
        assert whole in [said for said, _kind in inside_text.addresses_said(text)], text


def test_a_ward_a_doctor_and_a_measure_are_no_address() -> None:
    """Mutants: each list of words that say another thing left out (`_IN_NO_STREETS_NAME`, `_NO_HOUSE_BEHIND`, `_ANOTHER_WORD`, `_GOES_ON`), or a street's short word that is one of
    medicine too taken as it stands (`_closes`)."""
    assert [text for text in NONE if inside_text.addresses_said(text)] == []
    assert not any(inside_text.addresses_said(text) for text in ("", "Oak Lane", "seen 3, Mill Road", "2034; Mill Road", "2, left ct", "dose 88 route 9"))
    with pytest.raises(TypeError):
        inside_text.addresses_said(typing.cast(str, 28))


@pytest.mark.parametrize("mode", [inside_text.MODE_TAIL, inside_text.MODE_FREE])
def test_a_column_without_addresses_is_written_as_before(mode: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """Byte for byte the twin that is written with no address read at all. Mutants: `_dwellings` read where no street stands (`room 4 bed 2`); any of the words above read as a street."""
    draw = random.Random(8)
    cells = [f"{draw.choice(NONE)} {draw.randrange(1, 20)}" if row % 2 else "routine follow up" for row in range(1600)]
    cells[1::8] = [f"room {draw.randrange(1, 90)} bed {draw.randrange(1, 5)}" for _row in range(200)]
    people = list(range(1600))
    twin = _written(_entry(cells, people, mode), cells, people)
    monkeypatch.setattr(inside_text, "_addresses", lambda _tokens: [])
    assert _written(_entry(cells, people, mode), cells, people) == twin


def test_the_work_grows_with_the_rows(monkeypatch: pytest.MonkeyPatch) -> None:
    """Twice the patients, twice the texts whose addresses are read: one or two of each cell learned, one of each different text written. Mutant: a text that was written already asked again
    (`_fresh`), by which 300 addresses were read 7,575 times."""
    asked = [0]
    whole = inside_text._addresses

    def counted(tokens: "list[tuple[str, str]]") -> "list[tuple[str, int, int]]":
        asked[0] += 1
        return whole(tokens)

    monkeypatch.setattr(inside_text, "_addresses", counted)
    for people in (300, 600):
        cells, who = _column(FORMS["the house alone"], _people(True, people=people), people=2 * people)
        asked[0] = 0
        entry = _entry(cells, who)
        learned, asked[0] = asked[0], 0
        different = len(set(_written(entry, cells, who)))
        assert learned <= 2 * len(cells) and asked[0] <= 2 * different and different > 0.9 * people, (learned, asked[0], different)


# -- the last check ---------------------------------------------------------------------------------------------------------


REMARK = made.ASKED_HEAD.index("remark")
ANSWERS = {"asked": "no", "patient_name": "identifier", "patient_no": "identifier"}


TOWN = tuple(f"{name} {kind}" for name in ("Oak", "Mill", "Elm", "Lake") for kind in ("Lane", "Road", "Street"))


def _town(seed: int, people: int = 600, names: "typing.Sequence[str]" = TOWN, houses: int = 400) -> "list[tuple[int, str, int]]":
    """A home for each patient, drawn from the same town for every seed: some two have one house, as chance or a family has it."""
    draw = random.Random(seed)
    return [(1 + draw.randrange(houses), draw.choice(names), 0) for _person in range(people)]


def _rows(seed: int, texts: "list[str]") -> made.Rows:
    rows = made.asked_infusions(seed, 100000 if seed == 1 else 900000, "bcdaeiou" if seed == 1 else "fghkaeio", len(texts) // 4)
    for row, text in zip(rows, texts):
        row[REMARK] = text
    return rows


def _said_by(own: "list[tuple[int, str, int]]", say: Say) -> "list[str]":
    """Two rows of each patient's four say where he lives."""
    return [say(*home, visit) if visit % 2 else "routine follow up" for home in own for visit in range(4)]


def _c4(folder: pathlib.Path, real: made.Rows, twin: made.Rows, answer: str = "no") -> "tuple[list[str], str]":
    outcome = made.checked(folder, made.ASKED_HEAD, real, twin, {**ANSWERS, "remark": answer} if answer else ANSWERS)
    return made.failed(outcome), made.lines_of(outcome, "C4")


USUAL: Say = lambda house, street, _dwelling, visit: f"lives at {house} {street}, uses a walker"  # noqa: E731
OTHERWISE: Say = lambda house, street, _dwelling, visit: f"moved to {_short(street)} {house}; needs a ride"  # noqa: E731


@pytest.mark.parametrize("answer", ["no", "code", ""])
def test_the_last_check_refuses_the_homes_of_the_table_in_other_words(tmp_path: pathlib.Path, answer: str) -> None:
    """Every patient's home written with a short word, its number behind and other words around it, whatever was answered of the column; an honest second sample of the same town passes. Mutants:
    the addresses not read (all five checks passed in 0.1.0); no chance allowed, which refused the second sample; the answer `code` freed."""
    real = _rows(1, _said_by(_town(1), USUAL))
    refused, said = _c4(tmp_path, real, _rows(2, _said_by(_town(2), OTHERWISE)), answer)
    assert "street address" not in said or "which chance may make" in said, said
    assert "C4" not in refused, said
    refused, said = _c4(tmp_path, real, _rows(2, _said_by(_town(1)[1:] + _town(1)[:1], OTHERWISE)), answer)
    assert refused == ["C4"] and "600 street address(es) of the twin's people are one that 1 to 10 real people have" in said, said
    assert "Oak" not in said and "Lane" not in said, "no address is said"


def test_one_patient_s_home_is_refused_where_chance_makes_none(tmp_path: pathlib.Path) -> None:
    """Where no street of the twin is one of the real table's, one real address is one too many. Mutant: a few always allowed."""
    county = [f"{first}{last} {kind}" for first in ("Cor", "Bel", "Dun", "Fen", "Gil", "Hol", "Kes", "Mar", "Nor", "Pel") for last in ("vale", "wick", "mont", "stead", "ford")
              for kind in ("Lane", "Road", "Street", "Avenue")]
    own, others = _town(1, names=county[:100], houses=9000), _town(2, names=county[100:], houses=9000)
    real = _rows(1, _said_by(own, USUAL))
    refused, said = _c4(tmp_path, real, _rows(2, _said_by(others, OTHERWISE)))
    assert refused == [] and "street address" not in said, said
    refused, said = _c4(tmp_path, real, _rows(2, _said_by([own[0]] + others[1:], OTHERWISE)))
    assert refused == ["C4"] and "1 street address(es) of the twin's people are one that 1 to 10 real people have, in whatever words; none is allowed" in said, said


def test_the_twin_the_tool_writes_passes(tmp_path: pathlib.Path) -> None:
    """Mutant: the writer and the check reading an address in two ways."""
    cells = _said_by(_town(1), FORMS["a house in a remark"])
    people = [row // 4 for row in range(len(cells))]
    keep = set(_keep(cells, people))
    made_up = iter(_written(_entry(cells, people, inside_text.MODE_FREE), cells, people))
    twin = [cell if cell in keep else next(made_up) for cell in cells]
    assert sum(_home(cell) is not None for cell in twin) > 1000
    refused, said = _c4(tmp_path, _rows(1, cells), _rows(2, twin))
    assert refused == [] and "street address" not in said, said


def test_how_many_chance_may_make() -> None:
    """What `_homes_met` allows, on a town's homes alone: the second sample of a full town passes, a copy does not; families that live together widen it only as far as the houses next door
    do. Mutants: the sharing of the real table alone (a table of couples let every copy go); the houses next door alone (a second sample of even numbers was refused)."""
    def met(real: "list[str]", twin: "list[str]") -> "tuple[int, int]":
        cells = [twin_checks._read_cells(twin_checks.ColumnPlan("note", twin_checks.KIND_TEXT), texts, False) for texts in (real, twin)]
        homes = twin_checks._homes_held(real, cells[0], list(range(len(real))))
        return twin_checks._homes_met(twin, cells[1], list(range(len(twin))), homes)

    def homes(seed: int, number: "typing.Callable[[random.Random], int]", together: int = 1) -> "list[str]":
        draw = random.Random(seed)
        return [text for _home in range(1200 // together) for text in [f"{number(draw)} {draw.choice(TOWN)}"] * together]

    for number in (lambda draw: 10 + draw.randrange(190), lambda draw: 2 * (5 + draw.randrange(95)), lambda draw: 10 * (1 + draw.randrange(90))):
        real = homes(1, number)
        some, allowed = met(real, homes(2, number))
        assert 0 < some <= allowed < 1200, (some, allowed)
        some, allowed = met(real, real[1:] + real[:1])
        assert some == 1200 > allowed, (some, allowed)
    couples = homes(1, lambda draw: 1 + draw.randrange(4000), together=2)
    some, allowed = met(couples, homes(2, lambda draw: 1 + draw.randrange(4000), together=2))
    assert some <= allowed < 400, (some, allowed)
    assert met(couples, couples)[0] == 1200
    assert met(couples, ["routine follow up"] * 1200) == (0, 0)


# -- the shipped commands ----------------------------------------------------------------------------------------------------


def _answered(questions: pathlib.Path) -> None:
    """Each open question of the file answered: a text names nobody, a number is a measurement."""
    document = json.loads(questions.read_text(encoding="utf-8"))
    stack = [document]
    while stack:
        each = stack.pop()
        if isinstance(each, dict):
            offered = [a["answer"] if isinstance(a, dict) else a for a in each.get("answers_you_can_give", [])]
            if "column" in each and not each.get("your_answer") and offered:
                each["your_answer"] = next((word for word in ("no", "measurement", "keep") if word in offered), offered[0])
            if isinstance(each.get("all_at_once"), dict) and not each["all_at_once"].get("your_answer"):
                each["all_at_once"]["your_answer"] = "yes"
            stack += list(each.values())
        elif isinstance(each, list):
            stack += each
    questions.write_text(json.dumps(document), encoding="utf-8", newline="\n")


def test_a_twin_of_the_shipped_commands_gives_no_home_and_passes(tmp_path: pathlib.Path) -> None:
    """The whole road on 1,020 patients of twenty rows: describe, answer that the column names nobody, make the twin, check it. It says where 600 of them live, every second one with the dwelling.
    Mutant: `_addresses` empty, by which all 6,000 made-up cells of the houses alone held a real patient's home and the check said PASS."""
    table, folder = tmp_path / "visits.csv", tmp_path / "out"
    folder.mkdir()
    draw = random.Random(2)
    alone, flats = _people(True), _people(False)
    own = [home for pair in zip(alone, flats) for home in pair]
    cells, people = _column(lambda house, street, dwelling, visit: FORMS["in a remark" if dwelling else "a house in a remark"](house, street, dwelling, visit), own, people=1020, rows=20)
    with table.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["patient_id", "visit", "score", "remark"])
        writer.writerows([f"P{100000 + 7 * person}", row % 20 + 1, round(draw.gauss(50, 12), 1), cells[row]] for row, person in enumerate(people))
    questions, twin = folder / "visits-questions.json", folder / "visits-twin.csv"
    call = [str(table), "--out-dir", str(folder), "--person", "patient_id"]
    places = inside.Places(tmp_path / "installation" / "synthtwin" / "inside", (), (), installation.system_name(), ())
    said = io.StringIO()
    with pytest.MonkeyPatch.context() as patch, contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
        patch.setattr(cli, "_INSIDE_RECORD_SHIPPED", True)
        patch.setattr(inside, "default_places", lambda: places)
        described = cli.main(["profile", *call, "--replace"])
        made = -1
        for _turn in range(6):
            if questions.exists():
                _answered(questions)
            made = cli.main(["twin", *call, "--replace", "--replace-description", "--seed", "7", *(["--answers", str(questions)] if questions.exists() else [])])
            if twin.exists():
                break
        # ...the table is described, and the last turn, with every question answered, writes the twin (3: its report names a fact that it misses).
        assert described == 0 and made in (0, 3), (described, made, said.getvalue()[-3000:])
        assert twin.exists() and sorted(places.private.glob(f"*{inside.SUFFIX}")), said.getvalue()[-3000:]
        ended = cli.main(["check", *call])
    published = set(_keep(cells, people))
    made_up = [row["remark"] for row in csv.DictReader(twin.open(encoding="utf-8", newline="")) if row["remark"] not in published]
    assert _real_homes(made_up, _of_few(cells, people)) == []
    assert sum(_home(cell) is not None for cell in made_up) > 11000
    assert sum(home[2] != "" for home in map(_home, made_up) if home) > 5000
    assert ended == 0, said.getvalue()[-3000:]
