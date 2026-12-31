"""No made-up cell gives a number that is one person's own beside its words (version 0.1.1, plan P4-D784).

A licence plate, a study number, a precinct of a county, the number of a health plan: its letters are many people's and so are its figures, and
the two together are one person's. Each word was kept and its number drawn from the real ones that stand beside it, so 9,000 of 9,000
made-up `KVB 401` were a real patient's plate. No word is named beforehand as one that stands before somebody's number: the real table says
beside which words, and beside which other numbers, a number is mostly one person's own or one household's and stays the same from visit to
visit (`inside_text.own_forms`). There no real number of one to ten people is written, by the twin's writer, and none let go, by the last
check (`twin_checks._homes_met`, `_parts_met`), however the two are typed: `site 12 subject 104`, `subject 104 at site 12`. What medicine measures, counts or
numbers things by tells nobody (`BP 136`, `tooth 14`, `BRAF V600E`) and is written as before. Every number here is invented.
"""

from __future__ import annotations

import contextlib
import csv
import io
import itertools
import json
import math
import pathlib
import random
import re
import statistics
import typing

import check_tables as made
import pytest

from synthtwin import cli, generation, inside, inside_text, installation, taxonomy, twin_checks

FLOOR = 11
SAID = ("uses a walker", "needs a ride", "walks well", "no stairs")
LETTERS = tuple(first + second + third for first in "KLP" for second, third in ("VB", "RT", "MD", "ZQ", "TX", "BC", "QF"))[:16]
COUNTIES = tuple(first + last for first in ("Al", "Bel", "Cor", "Dun") for last in ("der", "ford", "vale", "wick"))
# Each kind by the two parts of its number: sixteen of the first, fifteen of the second, so that fifteen patients or sixteen share each, and one
# has the whole.
KINDS: "dict[str, typing.Callable[[int, int], str]]" = {
    "a plate": lambda a, b: f"{LETTERS[a]} {401 + b}",
    "a precinct": lambda a, b: f"{COUNTIES[a]} County precinct {1 + b}",
    "a study number": lambda a, b: f"site {10 + a} subject {101 + b}",
    "a health plan": lambda a, b: f"KX{401 + b}-{10 + a}",
    "a device": lambda a, b: f"PM {401 + b} {10 + a}",
    "an account": lambda a, b: f"{4001 + a} {2201 + b}",
    "a photograph": lambda a, b: f"IMG_{400 + b}_{10 + a}.jpg",
    "a licence": lambda a, b: f"{LETTERS[a][:1]}{401 + b}-{10 + a}",
    "a place": lambda a, b: f"{40 + a / 100:.2f}, -{73 + b / 100:.2f}",
}
# The same numbers as a clerk types them another day: marks and words between their parts, or the parts the other way round.
TYPED: "dict[str, typing.Callable[[int, int], str]]" = {
    "site, subject": lambda a, b: f"site {10 + a}, subject {101 + b}",
    "Site: Subject:": lambda a, b: f"Site: {10 + a} Subject: {101 + b}",
    "subject at site": lambda a, b: f"subject {101 + b} at site {10 + a}",
    "site / subject": lambda a, b: f"site {10 + a} / subject {101 + b}",
    "site with subject number": lambda a, b: f"site {10 + a} with subject number {101 + b}",
    "lat long": lambda a, b: f"lat {40 + a / 100:.2f} long -{73 + b / 100:.2f}",
    "N, W": lambda a, b: f"{40 + a / 100:.2f} N, {73 + b / 100:.2f} W",
    "degrees": lambda a, b: f"{40 + a / 100:.2f}\u00b0, -{73 + b / 100:.2f}\u00b0",
    "a slash": lambda a, b: f"{40 + a / 100:.2f}/-{73 + b / 100:.2f}",
    "in precinct": lambda a, b: f"{COUNTIES[a]} County, in precinct {1 + b}",
    "voting precinct": lambda a, b: f"{COUNTIES[a]} County voting precinct number {1 + b}",
    "precinct in": lambda a, b: f"precinct {1 + b} in {COUNTIES[a]} County",
    "Pct": lambda a, b: f"{COUNTIES[a]} County Pct {1 + b}",
    "an account's comma": lambda a, b: f"account {4001 + a}, {2201 + b}",
    "two bare groups": lambda a, b: f"locker {4010 + a} {2260 + b}",
}
PLACES: "dict[str, typing.Callable[[str, int], str]]" = {
    "alone": lambda whole, visit: whole,
    "in a remark": lambda whole, visit: f"car or file {whole}, {SAID[visit % 4]}",
    "beside a number": lambda whole, visit: f"car or file {whole}, {SAID[visit % 4]}, seen {visit + 1} times",
    "an item": lambda whole, visit: f"{whole};stable;followup",
}
USUAL = "routine follow up"
OWNERS = 240


def _words(text: str) -> "tuple[str, ...]":
    return tuple(re.findall(r"[A-Za-z]+|\d+", text))


def _own(kind: str, people: int = OWNERS, seed: int = 1) -> "list[str]":
    return _own_of(KINDS[kind], people, seed)


def _own_of(write: "typing.Callable[[int, int], str]", people: int = OWNERS, seed: int = 1) -> "list[str]":
    own = [write(one % 16, one // 16) for one in range(people)]
    random.Random(seed).shuffle(own)
    return own


def _column(own: "list[str]", place: str, people: int = 0, rows: int = 4) -> "tuple[list[str], list[int]]":
    """A column of so many people, those with a number of their own first, the others with the usual remark."""
    people = people or 2 * len(own)
    cells = [PLACES[place](own[person], visit) if person < len(own) else USUAL for person in range(people) for visit in range(rows)]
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


def _twin(cells: "list[str]", people: "list[int]", mode: str = inside_text.MODE_TAIL, seed: int = 7) -> "list[str]":
    return _written(_entry(cells, people, mode), cells, people, seed)


def _holding(texts: "list[str]", own: "list[str]") -> int:
    """How many of the texts hold one of these numbers whole, whatever stands around it."""
    held = {_words(one) for one in own}
    lengths = {len(one) for one in held}
    return sum(any(words[at:at + size] in held for size in lengths for at in range(len(words) - size + 1)) for words in map(_words, texts))


def _left(twin: "list[str]") -> int:
    """How many cells kept the description's stand-in, for no text was found for them."""
    return sum(cell.startswith("group-") for cell in twin)


@pytest.mark.parametrize("place", sorted(PLACES))
@pytest.mark.parametrize("kind", sorted(KINDS))
def test_no_number_of_one_s_own_is_made_up(kind: str, place: str) -> None:
    """Two hundred and forty patients with a number of their own whose parts many share, on all their visits; every pair of parts is somebody's, so
    the free numbers lie beyond them. Mutants: no form read at all (`own_forms` empty), by which all 960 plates and precincts were real ones;
    a made-up text not asked (`_tells_of_few`), by which chance put the halves of real places together where a comma parts them as it does the items of a list; the words of a form of decimals
    read as words (`_own_words_of`), by which every pair of degrees was real."""
    own = _own(kind)
    cells, people = _column(own, place)
    assert _holding(cells, own) == 960, "the table's own"
    for mode in (inside_text.MODE_TAIL, inside_text.MODE_FREE):
        entry = _entry(cells, people, mode)
        for seed in (3, 7):
            twin = _written(entry, cells, people, seed)
            assert _holding(twin, own) == 0
            # ...and as many texts are written as before, nearly as many different ones: no stand-in is left in their place.
            assert len(twin) == 960 and _left(twin) == 0
            assert len(set(twin)) > 0.9 * len(set(cells) - {USUAL})


@pytest.mark.parametrize("kind", ["a health plan", "a place", "a plate", "a precinct", "a study number", "an account"])
def test_no_number_of_one_s_own_is_made_up_among_a_person_s_details(kind: str) -> None:
    """A column that names people is written in templates of its own, with made-up words (`MODE_DETAIL`), and an old one held for its record numbers fills the
    cells that the description left blank (`MODE_HELD`): the same last look. Mutant: the forms not looked for there, by which every account and every place
    was a real one."""
    own = _own(kind)
    cells, people = _column(own, "in a remark")
    assert _holding(_twin(cells, people, inside_text.MODE_DETAIL), own) == 0
    keep = set(_keep(cells, people))
    entry = inside_text.entry_of(cells, inside_text.MODE_HELD, sorted(keep), people, FLOOR, [cell not in keep for cell in cells])
    assert entry is not None
    filled = inside_text.write_column(inside_text.zone_of({"note": entry}), "note", [cell if cell in keep else "" for cell in cells], 7, people)
    assert filled is not None and _holding(filled, own) == 0 and sum(bool(cell) and cell != USUAL for cell in filled) > 900


@pytest.mark.parametrize("kind", sorted(TYPED))
def test_a_number_is_one_s_own_however_it_is_typed(kind: str) -> None:
    """With a comma, a colon, a slash or words between its parts, or with the second part first, the number is the same. Mutants: only parts side by side read, by which one cell in
    four was a real patient's; the words between counted as part of the form."""
    own = _own_of(TYPED[kind])
    cells, people = _column(own, "in a remark")
    for mode in (inside_text.MODE_TAIL, inside_text.MODE_FREE):
        assert _holding(_twin(cells, people, mode), own) == 0


# Each pair is one number written in two ways, half of the notes in each.
TWICE: "dict[str, tuple[typing.Callable[[int, int], str], typing.Callable[[int, int], str]]]" = {
    "site and subject turned round": (KINDS["a study number"], TYPED["subject at site"]),
    "a chart by two names": (lambda a, b: f"chart {40100 + 15 * a + b}", lambda a, b: f"record {40100 + 15 * a + b}"),
    "a badge by two names": (lambda a, b: f"badge {40100 + 15 * a + b}", lambda a, b: f"locker {40100 + 15 * a + b}"),
    "a precinct and a pct": (KINDS["a precinct"], TYPED["Pct"]),
    "a room of a house": (lambda a, b: f"{COUNTIES[a]} House room {201 + b}", lambda a, b: f"rm {201 + b} {COUNTIES[a]} House"),
}


@pytest.mark.parametrize("pair", sorted(TWICE))
def test_one_number_under_two_names_is_one_number(pair: str) -> None:
    """Half of a patient's notes write his number one way and half the other: each way is a form of its own, and neither leaves the numbers of the other. Mutant: one form of a column kept (`_own_telling`), by
    which the numbers written the other way were real."""
    ways = TWICE[pair]
    own = [(one % 16, one // 16) for one in range(OWNERS)]
    random.Random(5).shuffle(own)
    cells = [f"note says {ways[visit % 2](*own[person])}, {SAID[visit]}" if person < OWNERS else USUAL for person in range(2 * OWNERS) for visit in range(4)]
    people = [person for person in range(2 * OWNERS) for _visit in range(4)]
    twin = _twin(cells, people)
    assert _holding(twin, [ways[0](*one) for one in own]) == _holding(twin, [ways[1](*one) for one in own]) == 0


@pytest.mark.parametrize("kind", ["a health plan", "a plate", "a precinct", "a study number", "an account"])
def test_a_couple_or_a_mother_and_her_child_have_one_number(kind: str) -> None:
    """Each number is two patients', so none is one person's alone: none is written. Mutant: `_OWN_HOUSE` 1, by which all were real."""
    each = _own(kind)
    own = [each[person // 2] for person in range(2 * OWNERS)]
    cells, people = _column(own, "in a remark", 3 * OWNERS)
    for mode in (inside_text.MODE_TAIL, inside_text.MODE_FREE):
        twin = _twin(cells, people, mode)
        assert _holding(twin, own) == 0 and _left(twin) == 0


@pytest.mark.parametrize("left_out", [0, 2, 50])
@pytest.mark.parametrize("house", [1, 2])
def test_a_series_that_is_written_whole_goes_on_beyond_its_end(house: int, left_out: int) -> None:
    """The subjects of a study from 101 on, each number a patient's or a couple's, or one in fifty or half of them nobody's: as many texts are made up, none of a real subject and no cell left with the description's
    stand-in. Mutants: `_own_onward` '' (up to 3,500 of 20,000 cells were left); a number of more figures not taken for one of the series."""
    units = 1000
    numbers = [number for number in range(101, 101 + 2 * units + units) if not left_out or number % left_out][:units] if left_out != 2 else [
        *range(101, 101 + 2 * units, 2)]
    random.Random(2).shuffle(numbers)
    cells = [f"subject {numbers[person // house]}, {SAID[visit]}" for person in range(units * house) for visit in range(4)]
    people = [person for person in range(units * house) for _visit in range(4)]
    twin = _twin(cells, people)
    real = {str(number) for number in numbers}
    assert not [cell for cell in twin if _words(cell)[1] in real] and _left(twin) == 0 and len(twin) == 4 * units * house
    assert len(set(twin)) == len(set(cells))


def test_the_number_that_stands_in_is_a_near_one() -> None:
    """Of the free numbers one of the nearest is taken, inside the least and the largest real one of its name, so what a study works out from a number that looks like one's own hardly moves. Mutant: any free
    number of the length, by which a systolic pressure of 130 (17) became 182 (168)."""
    draw = random.Random(4)
    first = [round(min(5000, max(1000, draw.gauss(2300, 450)))) for _person in range(1000)]
    second = [round(min(4500, max(1000, 0.7 * one + draw.gauss(200, 300)))) for one in first]
    cells = [f"tally {one} against {two}, {SAID[visit]}" for one, two in zip(first, second) for visit in range(4)]
    people = [person for person in range(1000) for _visit in range(4)]
    assert inside_text.own_forms(cells, people, FLOOR), "each pair is one patient's, on all visits"
    pairs = {(str(one), str(two)) for one, two in zip(first, second)}
    twin = [(_words(cell)[1], _words(cell)[3]) for cell in _twin(cells, people)]
    assert not set(twin) & pairs
    for real, made_up in ((first, [int(one) for one, _two in twin]), (second, [int(two) for _one, two in twin])):
        assert abs(statistics.fmean(made_up) - statistics.fmean(real)) < 0.02 * statistics.fmean(real)
        assert abs(statistics.stdev(made_up) - statistics.stdev(real)) < 0.05 * statistics.stdev(real)
        # ...the largest amount of all is one patient's, and gives place to one beyond it (plan P4-D745): forty cells of 12,000, as before.
        assert sum(not min(real) <= one <= max(real) for one in made_up) < 0.01 * len(made_up)
    links = [statistics.correlation([float(a) for a, _b in both], [float(b) for _a, b in both]) for both in (list(zip(first, second)), twin)]
    assert abs(links[0] - links[1]) < 0.05


def test_a_number_that_stands_in_lies_between_the_real_ones() -> None:
    """Twenty numbers by fifty, each pair one patient's and two places in three free: where the last number of a name gives its place, the one that stands in lies below it, for one is free there. Mutant: the range of the names not
    kept (`_own_another`), by which 140 of 4,000 cells held a number below the first or beyond the last."""
    own = [(10 + one % 20, 101 + 3 * (one // 20)) for one in range(1000)]
    random.Random(2).shuffle(own)
    cells, people = [f"tally {first} against {second}, {SAID[visit]}" for first, second in own for visit in range(4)], [person for person in range(1000) for _visit in range(4)]
    for mode in (inside_text.MODE_TAIL, inside_text.MODE_FREE):
        twin = [(int(words[1]), int(words[3])) for words in map(_words, _twin(cells, people, mode))]
        assert len(twin) == 4000 and not set(twin) & set(own) and all(101 <= second <= 248 for _first, second in twin)


# -- where a number is one's own, and where it is not -------------------------------------------------------------------------


def _forms(texts: "list[str]", people: "list[int] | None" = None) -> "set[str]":
    return set(inside_text.own_forms(texts, people if people is not None else list(range(len(texts))), FLOOR))


def _visits(people: int, write: "typing.Callable[[int, int], str]", rows: int = 4) -> "tuple[list[str], list[int]]":
    """A cell for each visit of each person."""
    return [write(person, visit) for person in range(people) for visit in range(rows)], [person for person in range(people) for _visit in range(rows)]


def test_what_stays_from_a_visit_to_the_next_is_told() -> None:
    """Of two visits of a patient that follow each other two in three or more say the same number, each patient with one vote: a study number stays, a result changes. Mutants: nine in ten asked, or one
    in two; the visits counted and not the patients, by which one patient of 400 visits decides; the first visits compared alone."""
    def kept(by: int) -> "typing.Callable[[int, int], str]":
        return lambda person, visit: f"kvb {10000 + 10 * person + (visit if person >= by else 0)}"

    assert _forms(*_visits(30, kept(20))) >= {"kvb #5"}, "20 of 30 keep theirs"
    assert _forms(*_visits(30, kept(19))) == set(), "19 of 30"
    cells, people = _visits(30, kept(30))
    busy = [f"kvb {20000 + visit}" for visit in range(400)]
    assert _forms(cells + busy, people + [30] * 400) >= {"kvb #5"}
    # Moved house once in ten visits: each patient's next visit is the same eight times in nine.
    assert _forms(*_visits(30, lambda person, visit: f"kvb {10000 + 10 * person + visit // 5}", 10)) >= {"kvb #5"}


def test_a_household_shares_a_number_and_more_people_do_not() -> None:
    """Two in three of the numbers are held by four patients or fewer: a mother's and her newborns' are one's own, a ward's are not. Mutants: `_OWN_HOUSE` 3 or 5; the commonest number counted, by which a text of many
    with a number in it speaks for all; the rows counted and not the people; the people of a number counted form by form (`_own_counted`)."""
    for size, own in ((1, True), (2, True), (4, True), (5, False)):
        assert bool(_forms(*_visits(120, lambda person, _visit: f"kvb {401 + person // size}"))) == own, size
    # Eighty patients in households, twenty in a ward's one bed: that commonest number is set aside; of 40 more, in beds of eight, 80 of 120 are left.
    in_beds = [401 + person // 4 for person in range(80)] + [900] * 20
    assert _forms(*_visits(100, lambda person, _visit: f"kvb {in_beds[person]}")) >= {"kvb #3"}
    in_beds += [901 + person // 8 for person in range(40)]
    assert _forms(*_visits(140, lambda person, _visit: f"kvb {in_beds[person]}")) >= {"kvb #3"}, "80 of 120"
    in_beds += [911] * 5
    assert _forms(*_visits(145, lambda person, _visit: f"kvb {in_beds[person]}")) == set(), "80 of 125"
    # A patient counts once for his number, however often he comes: forty have one each, and two wards of eleven, seen twenty times, share theirs.
    cells, people = _visits(40, lambda person, _visit: f"kvb {401 + person}", 2)
    wards, theirs = _visits(22, lambda person, _visit: f"kvb {801 + person // 11}", 20)
    assert _forms(cells + wards, people + [100 + person for person in theirs]) >= {"kvb #3"}
    # ...and he counts for what the number says, not for how it is written: three patients write `precinct 12` and three others `pct 12` of one county, which makes six.
    assert _forms(*_visits(960, lambda person, _visit: f"{COUNTIES[person // 6 % 4]} County {('precinct', 'pct')[person % 2]} {1 + person // 24}")) == set()
    # Ten patients on two visits cannot say what stays; eleven can. Alone, no number of a couple is one's own.
    for twice, own in ((10, False), (11, True)):
        people = [*range(40), *range(twice)]
        assert bool(_forms([f"kvb {401 + person // 2}" for person in people], people)) == own, twice


def test_the_numbers_beside_a_word_are_many_or_they_are_values() -> None:
    """A few patients share a stage, a grade or a strength by chance, as a household shares a plate: so many different numbers must be in use, the commonest aside, as if fifteen were as common. Mutants: `_OWN_IN_USE` 14 or 16;
    the numbers counted and not how evenly they are shared."""
    def shared(numbers: int) -> "tuple[list[str], list[int]]":
        return _visits(4 * numbers, lambda person, _visit: f"tent {10 + person // 4}")

    assert _forms(*shared(15)) >= {"tent #2"} and _forms(*shared(14)) == set()
    # Forty numbers, but three patients in four have one of the same four: few values, and stragglers.
    uneven = [10 + person % 4 if person % 4 else 20 + person // 4 for person in range(160)]
    assert _forms(*_visits(160, lambda person, _visit: f"tent {uneven[person]}")) == set()
    # Seven numbers of a household of four each and eight of one patient are fifteen, but as if ten or eleven were as common.
    crowded = [10 + person // 4 for person in range(28)] + [50 + person for person in range(8)]
    assert _forms(*_visits(36, lambda person, _visit: f"tent {crowded[person]}")) == set()


# WHY FIFTEEN: what `_OWN_IN_USE` was read off, on the text columns of 24 public tables. As if each were as common, so many small numbers that a patient keeps
# stand beside one word there, at the most; and so many are in use where they are a precinct's, a room's or a plate's.
OF_MEDICINE = {"a stage": 5, "a grade": 5, "a tablet's amount": 6, "a dose's count": 7}
OF_PEOPLE = {"a county's precincts": 60, "a house's rooms": 40, "a plate's figures": 900}


def test_fifteen_parts_the_values_of_medicine_from_the_numbers_of_people() -> None:
    """The figure is stated here so that no later change moves it for one table's sake: what medicine writes stays, what is dealt out to people is moved. A county of twelve precincts is a stated limit. Mutant: `_OWN_IN_USE` 5, by
    which the stages of a public table's diagnoses were moved."""
    assert max(OF_MEDICINE.values()) < inside_text._OWN_IN_USE <= min(OF_PEOPLE.values())
    for what, numbers in [*OF_MEDICINE.items(), *OF_PEOPLE.items(), ("a county of twelve precincts", 12)]:
        told = _forms(*_visits(3 * numbers, lambda person, _visit: f"tent {100 + person % numbers}"))
        assert bool(told) == (numbers >= 15), what


def test_two_small_numbers_side_by_side_are_a_household_s_or_a_measure_s() -> None:
    """Two numbers of three figures or fewer: nineteen in twenty of the pairs are held by four patients at most, for a household shares its number with nobody else, where two measures of notes copied forward meet in five by chance;
    longer ones two in three. Mutants: two in three asked of the small ones too, by which a drip's rate copied forward (87 in 100) went to its neighbour and spread by half; nineteen in twenty of all."""
    def pairs(crowds: int, long: int) -> "tuple[list[str], list[int]]":
        # A hundred households of four, and so many crowds of five.
        its = [person // 4 for person in range(400)] + [100 + person // 5 for person in range(5 * crowds)]
        return _visits(len(its), lambda person, _visit: f"tent {30 + its[person] % 20} kvb {long + its[person]}")

    assert "tent #, kvb #2 3" in _forms(*pairs(4, 200)), "400 of 420"
    assert "tent #, kvb #2 3" not in _forms(*pairs(6, 200)), "400 of 430"
    assert "tent #, kvb #2 4" in _forms(*pairs(6, 2200))


def test_one_row_a_patient_asks_who_has_the_number_alone() -> None:
    """Eleven people or more with a number close beside the word, thirty where it has one or two figures; two in three of them alone, nine in ten of the short ones; and the commonest number is not counted. Mutants: each
    limit moved by one, or left out."""
    assert _forms([f"kvb {401 + one}" for one in range(11)]) == {"~kvb #3"}
    assert _forms([f"kvb {401 + one}" for one in range(10)]) == set()
    assert _forms([f"tent {10 + one}" for one in range(30)]) == {"~tent #2"}
    assert _forms([f"tent {10 + one}" for one in range(29)]) == set()
    # Thirty people: twenty with a number each, five pairs; then nineteen, and eleven who share theirs.
    shared = [f"kvb {401 + one}" for one in range(20)] + [f"kvb {501 + one // 2}" for one in range(12)]
    assert _forms(shared) == {"~kvb #3"}, "20 of 30 alone, one pair the commonest"
    assert _forms(shared[1:]) == set(), "19 of 29"
    pairs = [f"tent {10 + one}" for one in range(35)] + [f"tent {60 + one // 2}" for one in range(6)]
    assert _forms(pairs) == set() and _forms(pairs[:39]) == {"~tent #2"}, "35 of 39, and of 37"
    # The number most people have stands for none.
    assert "~kvb #3" in _forms([f"kvb {401 + one}" for one in range(11)] + ["kvb 000"] * 500)
    assert _forms([f"kvb {401 + one}" for one in range(10)] + ["kvb 000"] * 500) == set()
    # Forty rows of one person are one person, and a number one person writes ten times is still his alone.
    assert _forms([f"kvb {401 + one}" for one in range(40)], [0] * 40) == set()
    assert _forms(*_visits(10, lambda person, _visit: f"kvb {401 + person}")) == set()
    assert _forms(*_visits(11, lambda person, _visit: f"kvb {401 + person}")) >= {"kvb #3"}


def test_a_word_of_few_people_goes_with_the_other_words_of_its_place() -> None:
    """Sixteen counties of fifteen patients: of a precinct's number of one or two figures each county alone says nothing, the sixteen together do. A word fewer than eleven people write is none, or every rare
    word's number would be one's own; and one many people write (`county`) decides for itself. Mutants: the pool left out; a word of ten people let in; the words of many counted into it."""
    texts = _own("a precinct")
    named = {f"~{county.lower()} .. precinct #2" for county in COUNTIES}
    assert _forms(texts) == named
    assert _forms([text for one in texts for text in [one] * 4], [row // 4 for row in range(4 * OWNERS)]) == {form[1:] for form in named}
    assert _forms([f"{COUNTIES[one % 16]} County precinct {1 + one // 48}" for one in range(240)]) == set(), "three patients or more in each"
    assert _forms([f"{COUNTIES[one % 16]} County precinct {1 + one // 16}" for one in range(160)]) == set(), "ten patients of each county"
    assert _forms([f"{COUNTIES[one % 16]} County precinct {1 + one // 16}" for one in range(176)]) == named, "eleven"
    # A word that ten patients write names no number: theirs goes with the others that have no name.
    assert _forms(*_visits(160, lambda person, _visit: f"{LETTERS[person % 16]} {401 + person}")) == {": #3"}
    rare = [f"{word} {number}" for number, word in enumerate(random.Random(5).sample([a + b + c for a in "bdfgklm" for b in "aeiou" for c in "nrst"], 100), 101)]
    assert _forms(rare + [f"bed {1 + one % 12}" for one in range(400)]) == set()


def test_a_county_s_precincts_above_a_hundred_go_with_those_below() -> None:
    """Four counties of 110 precincts, two patients in each: the eleven precincts from 100 on are too few numbers in use to say anything apart, and those below say it for them. Mutant: each length judged by itself (`_own_stays` without the
    whole form), by which the precincts from 100 on stood real."""
    cells, people = _visits(880, lambda person, visit: f"{COUNTIES[person % 4]} County precinct {1 + person // 4 % 110}, {SAID[visit]}")
    assert _forms(cells, people) >= {f"{county.lower()} .. precinct #{figures}" for county in COUNTIES[:4] for figures in (2, 3)}


# -- how a text is read ----------------------------------------------------------------------------------------------------------------


def _read(text: str) -> "list[tuple[str, str]]":
    """What the numbers of a text say, each with the form that says it."""
    numbers = inside_text._own_numbers(inside_text.dated(inside_text.word_tokens(text)), {})
    return [(reading[0] + reading[2], reading[3]) for reading in inside_text._own_readings(numbers)]


def _paired(text: str) -> bool:
    """Whether two numbers of a text are read together where a column is learned from it."""
    numbers = inside_text._own_numbers(inside_text.dated(inside_text.word_tokens(text)), {})
    return any(reading[6] == inside_text._WITH_A_NUMBER for reading in inside_text._own_readings(numbers, set()))


def test_two_numbers_and_a_word_and_its_number_are_read_whatever_stands_between() -> None:
    """The number with most figures, of two as long the larger, is said last, whichever is written first, under the names of the two. A list says no pair, nor do two codes, nor the numbers of two sentences. Mutants: the order kept as
    written; three words between them and no more; a pair of a longer list learned from; the pair of codes read."""
    pair = ("site #, subject #2 3", "12 104")
    for text in ("site 12 subject 104", "Site: 12, Subject: 104", "subject 104 at site 12", "site 12 / subject 104", "site 12 seen again today by the nurse, subject 104"):
        assert pair in _read(text), text
    assert ("alder .. precinct #2", "alder 12") in _read("Alder County voting precinct number 12")
    assert ("alder .. precinct #2", "alder 12") in _read("precinct 12 in Alder County")
    words = "alder bel cor dun fen gor hal iva".split()
    assert ("kvb .. iva #3", "kvb 401") in _read(" ".join(["kvb", *words[1:], "401"])) and not [form for form, _said in _read(" ".join(["kvb", *words, "401"])) if form[:3] == "kvb"]
    for text in ("4019, 25000, 2724", "E119 N183", "4019;25000", "4019|25000", "4019\n25000", "site 12 seen by the nurse. Subject to change 104 now"):
        assert not _paired(text), text
    assert _paired("4010 2260") and _paired("4010, 2260") and _paired("555-1234")
    # ...a code stands with the number right beside it alone.
    assert _paired("KX401 10") and _paired("22 KVB401") and not any(_paired(text) for text in ("KX401 PM12", "KX401-10 and 22", "KVB401 seen 22"))
    assert ("#-#2 2 4", "41 17 2201") in _read("41-17-2201")
    # A code is read whole, by how its parts open: those of a catalogue are so judged together, the common ones with the rare.
    assert ("aa0-0 code #3", "kx#-10 401") in _read("KX401-10") and ("a0 code #3", "s#a 72001") in _read("S72001A")
    # The word that another number is called by says of this one no more than its place.
    assert {("in #4", "in 2350"), ("out #4", "out 1990"), ("in .. out #4", "in .. out 1990")} <= set(_read("in 2350 out 1990"))
    assert not [said for _form, said in _read("in 2350 out 1990") if said in ("in 1990", "out 2350")]


# What stands in none of these is read: a day, a time, an address, an amount, a measure, a counting of medicine, a catalogue's code, a gene's change, the name of a cell or a vertebra, a line of vital signs.
NOT_READ = (
    "vancomycin {} mg every 12 hours", "{} mL of saline", "Dose: {}, Unit: mg", "gave {} units", "{}%", "{} tablets a day", "{} milligram 1 every 8 hours", "0.{} g/kg an hour", "walked {} feet",
    "NDC {}-461-50", "HCPCS code {}", "DRG {}", "BP {}/82", "BP {} 82", "weight {} length 169", "weight was {}", "age: {}, EF 52", "glucose {}", "SpO2 {}", "CD4 {}", "B12 {}",
    "T 36.8 P {} R 16 BP 136/80", "R 16 HR 82 P {} T 37", "born 12 March 19{}", "lives at {} Oak Lane", "p.Arg{}His", "BRAF V{}E", "c.{}T>A", "EGFR T{}M", "rs{}", "NM_007294.3:c.{}dupC",
    "4.{}x10^9/L", "4.{} x 10^9/L", "{} x10E9/L", "{} 10*9/L", "{} x10^3/uL", "{} x 10(3)/uL", "{} X10E3", "7,{} \u00d7 10\u2079/L", "{} x1000/uL", "{} K/uL", "{} g/dL", "{} K/\u00b5L", "{} L/min",
)
# ...and of one or two figures.
NOT_READ_SMALL = (
    "stage {}", "grade {}", "tooth {}", "teeth {} and 15", "{} weeks", "{}+4 weeks", "{} Fr", "size {} Fr catheter", "NYHA {}", "GCS {}", "APACHE II {}", "HLA-B {}", "HLA-DR {}", "chromosome {}", "exon {}", "trisomy {}",
    "L{}", "T{} vertebra", "CD{}", "E{}", "C{}", "Ki-{}", "HPV-{}", "46,XX,t(9;{})", "week {}", "gravida {}", "level {}",
)
# These are read: a number of the same look where nothing says that it is medicine's.
READ = ("kvb {}", "KVB{}", "plate {}, unit 3", "subject {} week 3", "locker {}", "test {}", "exam {}", "chart {}", "A{}B", "initials KP born {}", "crate {} x 10", "unit x{}", "12x{}", "tag {} K", "KVB {} x10")


def test_what_tells_nobody_is_not_read() -> None:
    """Kept on every visit of its patient, one number each, as a note copied forward keeps it. Mutants: `_own_amount`, `_own_measure`, `_own_signs`, `_own_powers`, `_own_variants` or `_own_codes` finding none; the unit asked behind a number that is the unit's own (`401, unit 3`);
    a day, a time or an address not left out; the words of medicine's countings asked of long numbers too."""
    for text in NOT_READ:
        cells, people = _visits(60, lambda person, _visit: text.format(41 + person if "19{}" in text else 101 + person))
        assert _forms(cells, people) == set(), text
    for text in NOT_READ_SMALL:
        cells, people = _visits(80, lambda person, _visit: text.format(11 + person))
        assert _forms(cells, people) == set(), text
    for text in READ:
        cells, people = _visits(60, lambda person, _visit: text.format((1930 if "born" in text else 401) + person))
        assert _forms(cells, people), text
    days = [f"{1 + one % 12:02d}/{1 + one % 28:02d}/{1950 + one}" for one in range(40)]
    for text in ("born {}", "catheter {} 14", "seen {} 0915", "{}, {}"):
        assert _forms(*_visits(40, lambda person, _visit: text.format(days[person], days[-1]))) == set(), text
    assert _forms(*_visits(40, lambda person, _visit: f"time out at {8 + person // 6:02d}:{person % 6}{person % 10}")) == set()


def test_a_letter_alone_says_no_vital_sign() -> None:
    """`P 82` stands for a pulse in a line of vital signs, two letters of one or more beside a pressure with a stroke or a sign by its name; alone it may stand for a plan, a pew or a parish. Mutants: one letter enough; the sign by its name not asked."""
    for text, read in (("T 36.8 P {} R 16 BP 136/80", False), ("P {} R 16 SpO2 98", False), ("BP 136/80, R 16, P {}", False), ("P {}", True), ("plan P {}", True), ("P {} R 16", True), ("P {} BP 136/80", True)):
        assert bool(_forms(*_visits(80, lambda person, _visit: text.format(101 + person)))) == read, text


def test_the_words_that_name_a_measure_or_a_counting() -> None:
    """The guard: a number right behind a word for what is read off a person, or, of one or two figures, for what medicine counts and numbers, is nobody's own; but `test`, `exam`, `level`, `total`, `count` and `volume` stand before the
    number of a record too, `level 3` alone is a counting. One and many are one word. Mutants: the six words read as measures; the word of length and `age` left out; the plural not known; the guard asked of a long number behind a short one."""
    assert all(taxonomy.read_off_a_person(word) for word in ("bp", "hr", "weight", "heigh" + "t", "ht", "age", "glucose", "ef"))
    assert not any(taxonomy.read_off_a_person(word) for word in ("test", "exam", "level", "total", "count", "volume", "kvb", "site", "chart", ""))
    assert all(taxonomy.counted_in_medicine(word) for word in ("stage", "stages", "grade", "tooth", "teeth", "week", "weeks", "exon", "exons", "chromosome", "nyha", "gcs", "level"))
    assert not any(taxonomy.counted_in_medicine(word) for word in ("kvb", "site", "subject", "precinct", "chart", "room", "plate", ""))
    for word in ("test", "exam", "level", "stage"):
        assert _forms(*_visits(60, lambda person, _visit: f"{word} {48201 + 7 * person}")), word
    assert ("bp: #5", "48213") in _read("BP 136 48213") and _read("BP 136 82") == []
    for ask in (taxonomy.read_off_a_person, taxonomy.counted_in_medicine):
        with pytest.raises(TypeError):
            ask(typing.cast(str, 7))


def test_a_change_of_a_gene_never_moves() -> None:
    """Twenty thousand rows of genes' changes, forty common ones and a long tail of rare ones, kept on their patient's rows: `p.Arg176His` moved to a neighbour is a change that does not exist. In a column of such alone `V600E` is one;
    in a remark `A123B` with no gene beside it is a person's code, and moves. Mutants: `_own_variants` finding none; a gene's name not asked; a column of codes taken for one of changes."""
    draw = random.Random(8)
    three, one = ("Arg", "His", "Gly", "Val", "Leu", "Ser", "Pro", "Ala"), "RHGVLSPAEKDN"
    genes = ("BRAF", "TP53", "EGFR", "KRAS", "BRCA2", "PIK3CA", "CFTR")
    written: "dict[str, typing.Callable[[int], str]]" = {
        "protein": lambda at: f"{genes[at % 7]} p.{three[at % 8]}{at}{three[(at + 3) % 8]}", "letter": lambda at: f"{genes[at % 7]} {one[at % 12]}{at}{one[(at + 5) % 12]}", "base": lambda at: f"c.{at}{'ACGT'[at % 4]}>{'ACGT'[(at + 1) % 4]}",
        "alone": lambda at: f"{one[at % 12]}{at}{one[(at + 5) % 12]}", "known": lambda at: f"rs{1000000 + 7919 * at}", "gone": lambda at: f"{genes[at % 7]} c.{at}_{at + 3}del",
    }
    for how, write in written.items():
        common, rare = [write(draw.randrange(12, 1500)) for _each in range(40)], [write(at) for at in range(100, 1600)]
        own = [draw.choice(common) if draw.random() < 0.7 else draw.choice(rare) for _person in range(2000)]
        cells, people = _visits(2000, lambda person, _visit: own[person], 10)
        assert _forms(cells, people) == set(), how
    codes = [f"{'ABCDFGHJ'[person % 8]}{101 + person // 8}{'BJOUXZ'[person % 6]}" for person in range(400)]
    assert _forms(*_visits(400, lambda person, _visit: codes[person])) and _forms(*_visits(400, lambda person, visit: f"badge {codes[person]}, {SAID[visit]}"))


def test_no_code_of_a_catalogue_moves_for_being_rare() -> None:
    """Twenty thousand rows of codes of diagnoses, procedures and medicines, sixty common ones and 1,500 that a patient or two have, new at each visit or kept: read by how they open, the rare ones are judged with the common ones, and none changes. Mutant: each
    number of a code read by the word before it."""
    draw = random.Random(3)
    letters = "STVWYEIJKMZ"
    codes: "dict[str, typing.Callable[[], str]]" = {
        "with a point": lambda: f"{draw.choice(letters)}{draw.randrange(10, 99)}.{draw.randrange(100, 1000)}A", "without": lambda: f"{draw.choice(letters)}{draw.randrange(10, 99)}{draw.randrange(1, 1000)}",
        "short": lambda: f"{draw.choice(letters)}{draw.randrange(10, 99)}", "of procedures": lambda: f"{draw.randrange(0, 10)}{draw.choice('SRTDF')}{draw.choice('RSG')}{draw.randrange(1000, 9999)}",
        "of supplies": lambda: f"{draw.choice('GJQ')}{draw.randrange(1000, 9999)}", "of medicines": lambda: f"{draw.choice('ABCJN')}0{draw.randrange(1, 9)}{draw.choice('ABC')}{draw.choice('ABCX')}{draw.randrange(10, 60)}",
    }
    for how, write in codes.items():
        common, rare = [write() for _each in range(60)], [write() for _each in range(1500)]
        dealt = [draw.choice(rare) if draw.random() < 0.15 else draw.choice(common) for _row in range(20000)]
        assert _forms(dealt, [row // 10 for row in range(20000)]) == set(), how
        assert _forms(*_visits(2000, lambda person, _visit: dealt[person], 10)) == set(), how
# -- a year beside a number ------------------------------------------------------------------------------------------------------


# A case, a study or a specimen as a clerk numbers it, by its year and its number of that year: sixteen years, fifteen numbers in use in each.
CASES: "dict[str, typing.Callable[[int, int], str]]" = {
    "a year, a stroke": lambda a, b: f"{2006 + a}/{1 + b}",
    "a dash, noughts": lambda a, b: f"{2006 + a}-{41 + b:03d}",
    "a space": lambda a, b: f"{2006 + a} {41 + b}",
    "a space, as a month": lambda a, b: f"{2006 + a} {1 + b}",
    "letters, strokes": lambda a, b: f"BRV/{2006 + a}/{101 + b}",
    "letters, dashes": lambda a, b: f"BRV-{2006 + a}-{1 + b:04d}",
    "letters joined": lambda a, b: f"BRV{2006 + a}/{41 + b}",
    "the year behind": lambda a, b: f"{101 + b}/{2006 + a}",
}


@pytest.mark.parametrize("place", ["alone", "an item", "in a remark"])
@pytest.mark.parametrize("kind", sorted(CASES))
def test_no_case_of_a_year_is_made_up(kind: str, place: str) -> None:
    """The year is many people's and so is the number, the two together one patient's: no real case is made up, no cell keeps its stand-in, and the year of each is one of the table's, for the number gives place and not the year.
    Mutants: the larger of the two moved, be it the year, and years are nobody's own, by which 5,340 of 9,000 made-up cases were a real patient's, in 0.1.0 too; a year and a number taken for the day they may be, by
    which those of three figures were; a case like a month whose neighbours are all somebody's not counted, by which its number came back (`2015 11`); the letters joined to a year taken for the
    name of its number when it is asked and not when it is learned, by which half of `BRV2006/41` in a list were real."""
    own = _own_of(CASES[kind])
    cells, people = _column(own, place)
    for mode in (inside_text.MODE_TAIL, inside_text.MODE_FREE):
        twin = _twin(cells, people, mode)
        assert _holding(twin, own) == 0 and _left(twin) == 0 and len(twin) == 960
        years = {word for cell in twin for word in _words(cell) if len(word) == 4 and word.isdigit() and not word.startswith("0")}
        # ...eight figures behind a dash are one number besides, which another rule draws anew whole.
        assert years <= {f"{2006 + a}" for a in range(16)} or kind == "letters, dashes"


@pytest.mark.parametrize("kind", ["a year, a stroke", "letters joined", "the year behind"])
def test_a_case_of_a_year_is_known_where_each_patient_has_one_row(kind: str) -> None:
    """With one row a patient nobody can say what stays, and two numbers with a stroke between them are not read, for so a pressure is written (`136/80`). A year and a number are none: alone or as an item no real case is made up, and the
    last check, which asks the same forms, knows a copy of one. Mutant: the stroke a pressure's there too, by which 5,469 of 10,000 made-up cases were a real patient's and a full copy was let go."""
    own = _own_of(CASES[kind])
    for place in ("alone", "an item"):
        cells, people = _column(own, place, rows=1)
        assert any("y" in form.split("#")[-1] for form in _forms(cells, people)), place
        for mode in (inside_text.MODE_TAIL, inside_text.MODE_FREE):
            twin = _twin(cells, people, mode)
            assert _holding(twin, own) == 0 and _left(twin) == 0 and len(twin) == 240
    draw = random.Random(4)
    assert _forms([f"{round(draw.gauss(132, 18))}/{round(draw.gauss(78, 11))}" for _person in range(900)]) == set()


def test_which_of_two_numbers_gives_place() -> None:
    """The longer or the larger, as ever; but a year stays beside a number that is none, be it a week of it. Not where a telephone's last four figures look like a year. Mutants: the year moved; the last four figures left, by which the
    exchange moved."""
    def moved(*written: str) -> str:
        return written[inside_text._own_gives_place(list(written))]

    assert [moved("12", "104"), moved("104", "12"), moved("4010", "2260"), moved("7", "7")] == ["104", "104", "4010", "7"]
    assert [moved("2016", "0042"), moved("42", "2016"), moved("2016", "48213"), moved("2014", "2019"), moved("12", "2016", "42")] == ["0042", "42", "48213", "2019", "42"]
    assert moved("212", "555", "2016") == "2016"


# A week as infections and vaccinations are recorded.
WEEKS: "dict[str, typing.Callable[[int, int], str]]" = {
    "2016-W42": lambda year, week: f"{year}-W{week:02d}",
    "2016W42": lambda year, week: f"{year}W{week:02d}",
    "W42 2016": lambda year, week: f"W{week} {year}",
    "week 42 of 2016": lambda year, week: f"week {week} of {year}",
    "2016-42": lambda year, week: f"{year}-{week:02d}",
}


def _seasonal(people: int) -> "list[tuple[int, int]]":
    """So many people's weeks of twenty years, most of them in the cold ones."""
    draw = random.Random(3)
    weights = [1 + 0.8 * math.cos(2 * math.pi * (week - 3) / 52) for week in range(1, 53)]
    return [(draw.randrange(2006, 2026), draw.choices(range(1, 53), weights)[0]) for _person in range(people)]


@pytest.mark.parametrize("place", ["alone", "an item", "in a remark"])
@pytest.mark.parametrize("kind", sorted(WEEKS))
def test_a_week_keeps_its_year(kind: str, place: str) -> None:
    """Of 300 patients over twenty years a week is mostly one patient's: it moves where it is told, inside the year's 52, and its year never does. Of 900 nearly every week is some patient's, so it is written as version 0.1.0 wrote it, the
    cold weeks as common as they are. Mutants: the year moved beside its week, by which 2,890 of 9,000 were years no patient has; a week judged as a household's number, by which it went beyond the last; the range of the
    numbers beside a year taken from the years too, or a week asked whether few patients have it anywhere, by which 760 of 3,000 were weeks 53 to 99."""
    cold = {*range(1, 13), *range(40, 53)}
    for people in (300, 900):
        own = _seasonal(people)
        cells, persons = _column([WEEKS[kind](*one) for one in own], place)
        by_its_writing = kind not in ("W42 2016", "week 42 of 2016")
        assert any("y" in form.split("#")[-1] for form in _forms(cells, persons)) == (by_its_writing and people == 300)
        for mode in (inside_text.MODE_TAIL, inside_text.MODE_FREE):
            twin = _twin(cells, persons, mode)
            said = [sorted((int(word) for word in _words(cell) if word.isdigit()), reverse=True)[:2] for cell in twin if not cell.startswith("group-")]
            assert len(said) == 4 * people and {year for year, _week in said} <= {year for year, _week in own}
            assert all(1 <= week <= 52 for _year, week in said)
            alone = {one for one in own if own.count(one) == 1}
            assert sum((year, week) in alone for year, week in said) <= len(said) * (0.1 if by_its_writing and people == 300 else 0.55)
            if people == 900 and kind != "2016-42":
                assert abs(sum(week in cold for _year, week in said) / len(said) - sum(week in cold for _year, week in own) / people) < 0.08


def test_what_is_asked_of_a_year_and_its_part() -> None:
    """A year and its week, quarter or month are read together alone; the year of a whole day is asked as before, and one that shows an age of 90, of a birth or of anything else. A year is counted in every row it stands in, also where it is not asked. Couples who
    share a study number still tell, whatever its number looks like. Mutants: any two numbers of a day taken for a year and its month, by which columns of days changed; the old year not asked, by which a made-up cell and the private record said it; a year counted
    only beside numbers no week has, by which many people's was taken for few people's and moved (`BRV2006/41` among numbers up to 55); every code with a year and a number up to 53 judged as a week."""
    def asked(text: str, labels: bool = False) -> "list[str]":
        tokens = inside_text.dated(inside_text.word_tokens(text))
        return [tokens[at][1] for at in inside_text._own_one_by_one(tokens, inside_text._numbers_said(tokens, {}, labels)[1], labels)]

    parts = ("2016-W42", "2016W42", "W42 2016", "week 42 of 2016", "wk 42, 2016", "2016-Q3", "2016-42", "42/2016", "seen 2016-05", "seen 05/2016", "seen 2016-M05")
    assert [asked(text) for text in parts] == [[]] * len(parts)
    assert [asked(text) for text in ("seen 2016-05-12", "born 1931-05", "infarct 2016, graded 45", "2016-0042", "week 42", "week 60 of 2016", "tent 42 in 2016")] == [
        ["2016"], ["1931"], ["2016", "45"], ["2016", "0042"], ["42"], ["60", "2016"], ["42", "2016"]]
    first = inside_text._first_year_kept()
    assert [asked(f"moved in {year}-03 there") for year in (1912, first - 1, first)] == [["1912"], [f"{first - 1}"], []]
    cells = [f"tent 2016-{41 + one % 16}, {('blue', 'green')[one % 2]}" for one in range(40)]
    few = inside_text._numbers_of_few(cells, [inside_text.dated(inside_text.word_tokens(cell)) for cell in cells], None, FLOOR, False)
    assert few and [inside_text._filter_holds(few, number) for number in ("2016", "42", "55")] == [False, False, True]
    shared = [f"BRV-{2006 + one % 16}-{21 + one // 16}" for one in range(450)]
    assert any(" code #" in form for form in _forms(*_visits(900, lambda person, _visit: shared[person // 2])))


def test_a_number_is_a_year_where_years_stand() -> None:
    """A subject's number 1984 among those from 1850 to 2748, and an intake of 2010 among those up to 2900, are no years: what is read with one is judged as beside any other number, so that a couple's is told too and the numbers in use are
    counted together. Mutants: every number from 1900 to 2099 taken for a year, by which couples' were a real one again as often as chance has it; the pairs in which it looks like one counted by themselves, by which ten outputs were too few
    in use to tell and 156 of 2,000 made-up cells were a real patient's."""
    couples = [f"{10 + one % 20} {1850 + 2 * one}" for one in range(450)]
    random.Random(5).shuffle(couples)
    cells, people = _visits(900, lambda person, _visit: couples[person // 2])
    assert {" #,  #y 2", " #,  #2 4"} <= _forms(cells, people)
    for mode in (inside_text.MODE_TAIL, inside_text.MODE_FREE):
        twin = _twin(cells, people, mode)
        assert _holding(twin, couples) == 0 and _left(twin) < len(twin) // 50
    amounts = [f"in {2000 + 10 * (one % 25)} out {1800 + 10 * (one // 25)}" for one in range(500)]
    assert {"out #, in #y 4", "out #, in #4 4"} <= _forms(*_visits(500, lambda person, _visit: amounts[person]))


def test_what_was_measured_in_a_year_is_nobody_s_own() -> None:
    """Beside a year a number tells where two in three of the pairs are one patient's alone: a year's cases are numbered one by one, while the few years in use share out what was measured then as a scale does. Months, seasons and the
    weeks a child was born at tell nothing. Mutants: a household of four asked, as of other numbers, by which the ejection fractions of 900 patients ran out of free places (47.8 (10.9) became 56.3 (34.0)); two in three
    held by two; the month of a birth, which other rules read, taken for a case."""
    def shared(couples: int) -> "tuple[list[str], list[int]]":
        # A hundred patients with a case of their own, and so many couples who share one; the commonest pair is not counted.
        its = [*range(100), *(100 + one // 2 for one in range(2 * couples))]
        return _visits(len(its), lambda person, _visit: f"tent {2006 + its[person] % 5} kvb {21 + its[person] // 5}")

    assert "kvb #, tent #y 2" in _forms(*shared(26)), "100 of 150"
    assert not any("y" in form.split("#")[-1] for form in _forms(*shared(27))), "100 of 152"
    draw = random.Random(4)
    for write in (lambda: f"infarct {draw.randrange(2006, 2026)} graded {min(75, max(15, round(draw.gauss(48, 11))))}", lambda: f"{draw.randrange(2006, 2026)}/{draw.randrange(1, 13):02d}",
                  lambda: "season {0}/{1:02d}".format(*(lambda year: (year, year % 100 + 1))(draw.randrange(2006, 2026))), lambda: f"born {draw.randrange(2006, 2026)} at {draw.randrange(24, 43)}"):
        kept = [write() for _person in range(900)]
        assert _forms(*_visits(900, lambda person, _visit: kept[person])) == set(), kept[0]
    # ...of a hundred patients few share a year of birth, and by its word it would tell: with the month it is a day of theirs.
    kept = [f"born {draw.randrange(1, 13):02d}/{draw.randrange(1945, 2010)}" for _person in range(100)]
    assert _forms(*_visits(100, lambda person, _visit: kept[person])) == set()


@pytest.mark.parametrize("place", ["alone", "an item", "in a remark"])
def test_the_last_check_refuses_a_case_of_a_year(tmp_path: pathlib.Path, place: str) -> None:
    """The tool's own twin passes, and one in which every patient has another's case is refused. Mutant: the larger number, the year, taken for the one that tells, by which both passed."""
    own = _own_of(CASES["a year, a stroke"])
    cells, people = _column(own, place)
    keep, real = set(_keep(cells, people)), _rows(1, cells)
    made_up = iter(_written(_entry(cells, people, inside_text.MODE_FREE), cells, people))
    refused, said = _c4(tmp_path, real, _rows(2, [cell if cell in keep else next(made_up) for cell in cells]), "no")
    assert "C4" not in refused and "mostly one person's own" not in said, said
    copied, _people = _column(own[1:] + own[:1], place)
    refused, said = _c4(tmp_path, real, _rows(2, copied), "no")
    assert "C4" in refused, said




def test_a_text_is_read_once_for_all_that_are_written_as_it_is() -> None:
    """Remarks copied forward and the draws of a template differ in little but their numbers: the first of each frame is read and the others take its reading (`_own_frame`), and a text without the words of a telling form is not read at all
    (`_own_silent`). Both are quick ways and change nothing. Mutants: the length of a number left out of the frame, or which of two is larger; the figures behind a form's `#` taken for words (`_own_words_of`), by which no pair of decimals
    was looked for and every real one was written."""
    draw = random.Random(12)
    shapes = ("site {} subject {}", "{} {}", "kvb {}, plate {}", "in {} out {} bp {}", "site {} seen {} by {}", "gave {} units at {}", "{};{};{}", "lat {}.{} long -{}.{}", "KX{}-{}", "born {} at {} Oak Lane", "tooth {} plate {}")
    met: "dict[str, list[typing.Any]]" = {}
    for _text in range(4000):
        shape = draw.choice(shapes)
        text = shape.format(*[draw.choice((draw.randrange(1, 32), draw.randrange(10, 100), draw.randrange(100, 1000), draw.randrange(1900, 2100), draw.randrange(1000, 100000))) for _hole in range(shape.count("{}"))])
        tokens = inside_text.dated(inside_text.word_tokens(text))
        assert inside_text._own_numbers_met(tokens, {}, met) == inside_text._own_numbers(tokens, {}), text
    assert 0 < len(met) < 2600, "a text is read for each frame, not for each text"
    forms = frozenset(("site #, subject #2 3", "kvb #3", " #,  #.2 .2", " #,  #4 4", "~alder .. precinct #2", "out #, in #4 4", "aa0-0 code #3"))
    for form, text in (("site #, subject #2 3", "subject 104 at site 12"), ("kvb #3", "KVB 401"), (" #,  #.2 .2", "44.05, -73.12"), (" #,  #4 4", "4010 2260"), ("~alder .. precinct #2", "Alder County precinct 12"), ("out #, in #4 4", "in 2350 out 1990")):
        assert inside_text.own_said(text, frozenset({form})), "the text says something in this form"
        assert not inside_text._own_silent(text, inside_text._own_asked({form})), (form, text)
        assert not inside_text._own_silent(text, inside_text._own_asked(forms))
    assert inside_text._own_silent("needs a ride", inside_text._own_asked(frozenset(("site #, subject #2 3", "kvb #3"))))


def test_the_search_for_a_free_text_passes_over_those_refused_before() -> None:
    """Counting through the texts of a template nearly used up, a text refused once is not asked again, so that the time grows with the texts and not with the texts times the values; and what is found is what counting through all of them finds. Mutants:
    the places refused not remembered (45 million looks where 60,000 do); a place given back without being asked."""
    draw = random.Random(4)
    refused: "dict[int, int]" = {}
    gone: "set[int]" = set()
    for _turn in range(3000):
        start = draw.randrange(500)
        place = inside_text._next_left(refused, start)
        assert place == next(at for at in range(start, 1000) if at not in gone)
        if place < 500 and draw.random() < 0.6:
            refused[place] = place + 1
            gone |= {place}
    assert len(gone) > 400
    # Two hundred patients' notes, each made of one of twenty words and one of twenty: nearly every pair is somebody's.
    asked: "list[str]" = []
    fresh = inside_text._fresh
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(inside_text, "_fresh", lambda writer, text: bool(asked.append(text)) or fresh(writer, text))  # type: ignore[func-returns-value]
        own = [f"in {2000 + 10 * (one % 25)} out {1800 + 10 * (one // 25)}" for one in range(500)]
        cells = [f"{own[person]}" for person in range(500) for _visit in range(4)]
        twin = _twin(cells, [person for person in range(500) for _visit in range(4)])
    assert _left(twin) == 0 and _holding(twin, own) == 0 and len(asked) < 60 * len(own)


# -- what medicine writes stays as it was --------------------------------------------------------------------------------------------


def _once(draw: random.Random, write: "typing.Callable[[random.Random], str]") -> "typing.Callable[[int, int], str]":
    """A text on one visit of each patient, the usual one on the others."""
    return lambda person, visit: write(draw) if visit == person % 4 else USUAL


def _always(draw: random.Random, write: "typing.Callable[[random.Random], str]") -> "typing.Callable[[int, int], str]":
    """One text on all visits of each patient, copied forward."""
    texts: "dict[int, str]" = {}
    return lambda person, _visit: texts.setdefault(person, write(draw))


SHARED: "dict[str, typing.Callable[[random.Random], str]]" = {
    "beds and grades": lambda draw: f"Bed {draw.randrange(1, 25)}, grade {draw.randrange(1, 5)} at L{draw.randrange(1, 6)}",
    "scores": lambda draw: f"NYHA {draw.choice((1, 2, 2, 3, 3, 4))}, NIHSS {min(42, int(draw.expovariate(1 / 7)))}",
    "a strength with its unit": lambda draw: f"vancomycin {250 * draw.randrange(2, 9)} mg every {draw.choice((8, 12, 24))} hours",
    "vital signs": lambda draw: f"HR {round(draw.gauss(82, 14))} BP {round(draw.gauss(128, 20))}/{round(draw.gauss(74, 12))}",
    "a line of vital signs": lambda draw: f"T {draw.gauss(36.8, 0.4):.1f} P {round(draw.gauss(82, 14))} R {round(draw.gauss(16, 3))} BP {round(draw.gauss(128, 20))}/{round(draw.gauss(74, 12))}",
    "two vital signs": lambda draw: f"HR {round(draw.gauss(82, 14))} BP {round(draw.gauss(128, 20))}",
    "a pressure with a space": lambda draw: f"BP {round(draw.gauss(128, 20))} {round(draw.gauss(74, 12))}",
    "an age and a heart": lambda draw: f"age {round(draw.gauss(62, 12))} EF {round(draw.gauss(52, 10))}",
    "a size": lambda draw: f"weight {round(draw.gauss(80, 16))} length {round(draw.gauss(169, 9))}",
    "weeks and visits": lambda draw: f"week {draw.randrange(0, 53)} visit {draw.randrange(1, 9)}",
    "times and dates in words": lambda draw: f"seen on {draw.randrange(1, 29)} March at {draw.randrange(7, 19)}:{draw.randrange(0, 60):02d}",
    "codes of diagnosis": lambda draw: f"{draw.choice('EIJKMRSZ')}{int(10 + draw.expovariate(1 / 12)) % 90 + 10}.{draw.randrange(0, 10)}",
    "names of diagnoses": lambda draw: draw.choice((f"Chronic kidney disease, stage {draw.randrange(1, 6)}", f"Fracture of T{draw.randrange(1, 13)} vertebra", f"Obesity, class {draw.randrange(1, 4)}",
                                                     f"Pressure ulcer, grade {draw.randrange(1, 5)}", f"{draw.randrange(20, 42)} weeks gestation")),
    "a glucose": lambda draw: f"glucose {round(draw.gauss(143, 40))}, insulin {draw.randrange(0, 30)}",
}
TIMES = {"at every visit": lambda draw, write: lambda _person, _visit: write(draw), "once a patient": _once, "copied forward": _always}


@pytest.mark.parametrize("times", sorted(TIMES))
@pytest.mark.parametrize("kind", sorted(SHARED))
def test_what_many_patients_share_is_written_as_before(kind: str, times: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """Whether typed at each visit, once a patient or copied forward: byte for byte the twin that is written with no form read at all, so every mean, spread and correlation is the one of before. Mutants: the guard
    left out, by which an ejection fraction copied forward spread by half more; the short numbers of a few patients judged as a household's."""
    cells, people = _visits(1000, TIMES[times](random.Random(8), SHARED[kind]))
    assert _forms(cells, people) == set()
    entries = [inside_text.entry_of(cells, mode, _keep(cells, people), people, FLOOR) for mode in (inside_text.MODE_TAIL, inside_text.MODE_FREE)]
    monkeypatch.setattr(inside_text, "own_forms", lambda *_given: frozenset())
    assert [inside_text.entry_of(cells, mode, _keep(cells, people), people, FLOOR) for mode in (inside_text.MODE_TAIL, inside_text.MODE_FREE)] == entries


def test_the_other_numbers_of_a_note_stay_as_they_are() -> None:
    """A note of a whole sentence with a patient's study number, his stage, his cell count and his pressure in it: the study number is nobody's in the twin, the stages and the names are the real ones, and the pressures have their mean and spread. Mutant: any free number
    of the length put in for one that few patients have, by which the pressures' mean of 129 became 313. Mean and spread are read of three tables together, for
    the pressures of one table's patients, drawn once more, differ in their spread by that much by chance."""
    own = _own("a study number")
    for mode in (inside_text.MODE_TAIL, inside_text.MODE_FREE):
        means: "list[float]" = []
        spreads: "list[float]" = []
        for seed in (6, 16, 26):
            draw = random.Random(seed)
            stages, pressures = [draw.randrange(1, 5) for _one in own], [round(draw.gauss(128, 18)) for _one in own]
            cells, people = _visits(OWNERS, lambda person, visit: f"{own[person]} seen today, stage {stages[person]}, CD4 count stable, B12 given, BP {pressures[person]}/80, {SAID[visit]}")
            twin = _twin(cells, people, mode)
            assert _holding(twin, own) == 0 and _left(twin) == 0
            words = [_words(cell) for cell in twin]
            named = {(first, second) for each in words for first, second in zip(each, each[1:]) if first in ("CD", "B", "stage")}
            assert named <= {("CD", "4"), ("B", "12"), *(("stage", f"{stage}") for stage in range(1, 5))}, named
            shown = [int(second) for each in words for first, second in zip(each, each[1:]) if first == "BP"]
            means += [statistics.fmean(shown) / statistics.fmean(pressures)]
            spreads += [statistics.stdev(shown) / statistics.stdev(pressures)]
        assert abs(statistics.fmean(means) - 1) < 0.02, means
        assert abs(statistics.fmean(spreads) - 1) < 0.05, spreads


# -- a long table ------------------------------------------------------------------------------------------------------------


def test_a_long_table_is_counted_over_every_row(monkeypatch: pytest.MonkeyPatch) -> None:
    """What looks one person's own in the rows a column is learned from may be many people's in the whole table, and eleven people of the whole may be three there. Mutants: the rows learned from
    alone; the forms found there taken as they are; the counting that sifts keeping no form of few numbers."""
    monkeypatch.setattr(inside_text, "SAMPLE_CAP", 400)
    many = [f"ward {100 + row * 7 % 1000}" for row in range(12000)]
    assert _forms(many[:400]) >= {"~ward #3"} and _forms(many) == set()
    few = [f"kvb {401 + row // 100}" if row % 100 == 0 else USUAL for row in range(1200)]
    assert _forms(few[:400]) == set() and _forms(few) >= {"~kvb #3"}
    mixed = random.Random(4).sample(many + [f"file {20001 + row} {row % 7}" for row in range(12000)], 24000)
    found = _forms(mixed)
    assert found >= {"~file #5"} and not any("ward" in form for form in found)
    monkeypatch.setattr(inside_text, "_OWN_HELD", 50)
    assert _forms(mixed) == found
    # ...also where the files stand first and a thousand wards behind them: what was counted before a sifting stays counted.
    assert _forms([f"file {20001 + row} {row % 7}" for row in range(12000)] + many) >= {"~file #5"}
    # Patients of six visits: their rows are read together, and what stays is known of a long table too.
    monkeypatch.undo()
    monkeypatch.setattr(inside_text, "SAMPLE_CAP", 2400)
    assert _forms(*_visits(1200, lambda person, _visit: f"kvb {10001 + person // 2}", 6)) >= {"kvb #5"}
    assert _forms(*_visits(1200, lambda person, visit: f"kvb {10001 + 6 * person + visit}", 6)) == set()


# -- one number stays one, and an older record ----------------------------------------------------------------------------------


def test_one_number_stays_one_wherever_it_stands() -> None:
    """Before a column is learned, each number of few people gives its place to one near it, the same in every text, and no two to one. Mutants: another drawn at every text; the
    numbers already given not asked."""
    own = _own("a plate")
    cells, people = _column(own, "in a remark")
    forms = inside_text.own_forms(cells, people, FLOOR)
    read = [inside_text._tokens_read(cell) for cell in cells]
    few = inside_text._numbers_of_few(cells, read, people, FLOOR, True, "", forms)
    after = ["".join(written for _kind, written in tokens) for tokens in inside_text._numbers_stood_in(read, few, {}, True, forms)]
    became: "dict[str, set[str]]" = {}
    for cell, other in zip(cells, after):
        if cell != USUAL:
            became.setdefault(" ".join(_words(cell)[3:5]), set()).add(" ".join(_words(other)[3:5]))
    assert len(became) == OWNERS and all(len(others) == 1 for others in became.values())
    assert len({other for others in became.values() for other in others}) == OWNERS and not set(became) & {other for others in became.values() for other in others}
    apart = [abs(int(one.split()[1]) - int(other.split()[1])) for one, others in became.items() for other in others]
    assert max(apart) < 40, "a near one"


def test_a_record_that_looked_for_none_keeps_the_described_cells() -> None:
    """A record of version 0.1.0, or of an earlier trial of 0.1.1, does not say that the numbers of one's own were looked for: a column that may write one keeps the description's cells and is
    named (`not_counted`), any other is written. Mutants: such a record read as one that found none; every column of it left."""
    own = _own("a plate")
    for place in PLACES:
        for mode in (inside_text.MODE_TAIL, inside_text.MODE_FREE):
            cells, people = _column(own, place)
            entry = _entry(cells, people, mode)
            zone = inside_text.zone_of({"note": entry})
            assert not inside_text.not_counted(zone, "note")
            del zone[inside_text.OWN_COUNTED]
            entry.pop(inside_text.OWN_FORMS, None)
            assert inside_text.not_counted(zone, "note") and inside_text.write_column(zone, "note", cells, 7, people) is None, place
    draw = random.Random(6)
    cells = [f"{draw.choice(('left', 'right', 'both'))} {draw.choice(('knee', 'hip', 'ankle', 'wrist'))} {draw.choice(('sore', 'stiff', 'swollen', 'warm', 'weak'))} {draw.choice(SAID)}" for _row in range(1200)]
    entry = _entry(cells, list(range(1200)), inside_text.MODE_FREE)
    plain = {"version": inside_text.VERSION, "columns": {"note": entry}}
    assert inside_text.OWN_FORMS not in entry and not inside_text.not_counted(plain, "note")


# -- the last check ---------------------------------------------------------------------------------------------------------------


REMARK = made.ASKED_HEAD.index("remark")
ANSWERS = {"asked": "no", "patient_name": "identifier", "patient_no": "identifier"}


def _rows(seed: int, texts: "list[str]") -> made.Rows:
    rows = made.asked_infusions(seed, 100000 if seed == 1 else 900000, "bcdaeiou" if seed == 1 else "fghkaeio", len(texts) // 4)
    for row, text in zip(rows, texts):
        row[REMARK] = text
    return rows


def _c4(folder: pathlib.Path, real: made.Rows, twin: made.Rows, answer: str, described: bool = True) -> "tuple[list[str], str]":
    outcome = made.checked(folder, made.ASKED_HEAD, real, twin, ({**ANSWERS, "remark": answer} if answer else ANSWERS) if described else None)
    return made.failed(outcome), made.lines_of(outcome, "C4")


@pytest.mark.parametrize("answer", ["no", "code", ""])
@pytest.mark.parametrize("kind", ["a plate", "a precinct", "a study number", "a health plan", "a device", "an account", "a place"])
def test_the_last_check_refuses_the_numbers_of_the_table_in_other_words(tmp_path: pathlib.Path, kind: str, answer: str) -> None:
    """Every patient's own number given to another patient with other words around it, whatever was answered of the column (of a number without a word of its own, the word it stands behind is the table's); the tool's own twin of the
    same column passes. Mutant: the numbers not read (`own_forms` empty in the check), by which all five checks let the copy go, in 0.1.0 too."""
    own = _own(kind)
    cells, people = _column(own, "in a remark")
    real = _rows(1, cells)
    keep = set(_keep(cells, people))
    made_up = iter(_written(_entry(cells, people, inside_text.MODE_FREE), cells, people))
    refused, said = _c4(tmp_path, real, _rows(2, [cell if cell in keep else next(made_up) for cell in cells]), answer)
    assert "C4" not in refused and "mostly one person's own" not in said, said
    others = own[1:] + own[:1]
    behind = "file" if kind in ("an account", "a place") else "now"
    copied = [USUAL if cell == USUAL else f"{SAID[row % 4]}; {behind} {others[person]}" for row, (cell, person) in enumerate(zip(cells, people))]
    refused, said = _c4(tmp_path, real, _rows(2, copied), answer)
    assert "C4" in refused and f"{OWNERS} number(s) that the twin's people have beside the same words, or beside another number, are one that 1 to 10 real people have" in said, said
    assert not any(one in said for one in own), "no number is said"


@pytest.mark.parametrize("pair", ["a chart by two names", "site and subject turned round"])
def test_the_last_check_knows_a_number_under_another_name(tmp_path: pathlib.Path, pair: str) -> None:
    """The table writes each number two ways, the copy the other one: refused all the same. Mutant: a number's people counted form by form in the check."""
    ways = TWICE[pair]
    own = [(one % 16, one // 16) for one in range(OWNERS)]
    cells = [f"note says {ways[visit % 2](*own[person])}, {SAID[visit]}" if person < OWNERS else USUAL for person in range(2 * OWNERS) for visit in range(4)]
    copied = [f"{SAID[visit]}, says {ways[(visit + 1) % 2](*own[(person + 7) % OWNERS])}" if person < OWNERS else USUAL for person in range(2 * OWNERS) for visit in range(4)]
    refused, said = _c4(tmp_path, _rows(1, cells), _rows(2, copied), "no")
    assert "C4" in refused and "are one that 1 to 10 real people have" in said, said


def test_an_honest_second_sample_passes(tmp_path: pathlib.Path) -> None:
    """A measure that no word tells from a number of one's own, kept on every row of its patient and two in three patients' alone, and drawn again for others: as many of the second sample's are a real one's as
    chance has it, and it passes. Mutant: none allowed."""
    def weights(seed: int) -> "list[str]":
        draw = random.Random(seed)
        return [text for _person in range(300) for text in [f"scan showed {round(draw.gauss(3300, 520))} today"] * 4] + [USUAL] * 1200

    assert "showed #4" in inside_text.own_forms(weights(1), [row // 4 for row in range(2400)], FLOOR)
    refused, said = _c4(tmp_path, _rows(1, weights(1)), _rows(2, weights(2)), "no")
    assert "C4" not in refused and "which chance may make" in said, said
    refused, said = _c4(tmp_path, _rows(1, weights(1)), _rows(2, weights(1)[4:1200] + weights(1)[:4] + weights(1)[1200:]), "no")
    assert "C4" in refused, said


# Each kind of record number by the part of it that is one patient's: how it is written, and the block of which nine in ten are in use.
RECORD_NUMBERS: "dict[str, tuple[typing.Callable[[int, int, int], str], range]]" = {
    "an ending": (lambda front, four, own: f"call 212-{front}-{own}", range(1000, 2000)),
    "an extension": (lambda front, four, own: f"call 212-{front}-{four} ext {own}0", range(100, 1000)),
}


@pytest.mark.parametrize(("read", "described"), [(20000, True), (400, True), (20000, False)])
@pytest.mark.parametrize("kind", RECORD_NUMBERS)
def test_a_part_of_a_record_number_may_be_somebody_s(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, kind: str, read: int, described: bool) -> None:
    """The twin keeps a record number off the real ones as a whole; its parts are drawn, and of a thousand endings nine in ten are somebody's. Drawn at random they pass, and a copy of all the real endings behind other fronts is refused:
    none of its numbers is one of the hundred that are nobody's. Mutants: parts judged as wholes, by which the tool's own twins of 10,000 telephone numbers were refused; as many allowed as the twin has different numbers, by which the copy
    passes; the last figure alone changed for the share in use, by which extensions that end in 0 are refused; some of a longer table's numbers read and no more allowed for it; the description asked for where none stands beside the twin."""
    monkeypatch.setattr(twin_checks, "_HOMES_READ", read)
    draw = random.Random(9)
    write, block = RECORD_NUMBERS[kind]
    held = draw.sample(block, len(block) * 9 // 10)

    def cells(front: int, own: "list[int]") -> "list[str]":
        return [text for one in own for text in [write(front + draw.randrange(100), draw.randrange(1000, 10000), one)] * 4]

    real = _rows(1, cells(200, held))
    refused, said = _c4(tmp_path, real, _rows(2, cells(600, [draw.choice(block) for _one in held])), "identifier", described)
    assert "C4" not in refused and "which chance may make" in said, said
    refused, said = _c4(tmp_path, real, _rows(2, cells(600, held[1:] + held[:1])), "identifier", described)
    assert "C4" in refused and "beside the same words" in said, said


def _cells_read(cells: "list[str]") -> twin_checks._Cells:
    """A column of texts as the last check reads it."""
    return twin_checks._Cells([twin_checks._digest(cell) for cell in cells], [], [], 0, 0, [], 0)


def _parts_of_theirs(real: "list[str]", twin: "list[str]", rows: int) -> "tuple[int, int]":
    """How many different parts of the record numbers of a column (`twin_checks._parts_met`), so many rows a patient, a twin shares with few of the table's people, and how many it may."""
    people = [row // rows for row in range(len(real))]
    forms = inside_text.own_forms(real, people, FLOOR)
    return twin_checks._parts_met(twin, _cells_read(twin), twin_checks._homes_held(real, _cells_read(real), people, forms), forms)


def _telephone(draw: random.Random, own: int, front: int = 200) -> str:
    """A telephone number that ends with a patient's ``own`` four figures; two in five have an extension of three figures behind it, their own as well."""
    return f"call 212-{draw.randrange(front, front + 300)}-{own:04d}" + (f" ext {own % 1000:03d}" if own % 5 < 2 else "")


# A telephone's last four figures, a number of four before one that all share, a series with figures of its own behind it, telephones of which some have an extension: how a cell is written, and how the tool writes its own.
DEALT: "dict[str, tuple[typing.Callable[[random.Random, int], str], tuple[str, ...]]]" = {
    "a telephone": (lambda draw, own: f"call 212-{draw.randrange(200, 500)}-{own:04d}", ("call 212-%%%-%%%%",)),
    "a plan before a number that all share": (lambda draw, own: f"plan {draw.randrange(100, 1000)}-{own:04d}-55120", ("plan %%%-%%%%-55120",)),
    "a series before figures of its own": (lambda draw, own: f"file {own:04d}-{draw.randrange(1000):03d}", ("file %%%%-%%%",)),
    "two kinds of endings": (_telephone, ("call 212-%%%-%%%%", "call 212-%%%-%%%% ext %%%", "call 212-%%%-%%%%")),
}


@pytest.mark.parametrize(("kind", "people"), [("a telephone", 2000), ("a telephone", 4000), ("a telephone", 9900), ("a plan before a number that all share", 4000), ("a series before figures of its own", 4000),
                                              ("a series before figures of its own", 9900), ("two kinds of endings", 4000)])
def test_record_numbers_that_the_tool_deals_out_evenly_are_no_copy(kind: str, people: int) -> None:
    """The tool steps through the numbers a layout has, evenly: 4,000 telephones have 3,700 different endings where figures drawn at random have 3,300, and a series all there are; more of them are somebody's, as many as chance has it for so
    many different ones, also where a tenth of the cells are blank. Its own twins of 4,000 patients and more were refused for that. So were numbers whose last part is one that all share: no other last part is anybody's. Mutants: as many
    allowed as figures drawn at random would meet; the last part alone changed for the share that is in use; the share in use taken for the smallest that a place has."""
    write, layouts = DEALT[kind]
    draw = random.Random(4)
    held = draw.sample(range(10000), people)
    real = [text for own in held for text in [write(draw, own)] * 2]
    made_up = [text for step in range(people) for text in [generation._filled_layout(layouts[step % len(layouts)], step + 1)] * 2]
    met, allowed = _parts_of_theirs(real, made_up, 2)
    assert 0 < met <= allowed, (met, allowed)
    met, allowed = _parts_of_theirs(*([text if draw.random() < 0.9 else "" for text in texts] for texts in (real, made_up)), 2)
    assert 0 < met <= allowed, (met, allowed)


COPIES: "dict[str, typing.Callable[[random.Random, list[int]], list[tuple[int, int]]]]" = {
    "all": lambda draw, held: [(own, own) for own in held],
    "three quarters": lambda draw, held: [(own, own) if at % 4 else (draw.randrange(10000),) * 2 for at, own in enumerate(held)],
    "half": lambda draw, held: [(own, own) if at % 2 else (draw.randrange(10000),) * 2 for at, own in enumerate(held)],
    "a quarter": lambda draw, held: [(draw.randrange(10000),) * 2 if at % 4 else (own, own) for at, own in enumerate(held)],
    "each by two patients": lambda draw, held: [(held[at // 2],) * 2 for at in range(len(held))],
    "and a second one for half of them": lambda draw, held: [(own, draw.randrange(10000)) if at % 2 else (own, own) for at, own in enumerate(held)],
}


@pytest.mark.parametrize(("kind", "copied"), [("a telephone", one) for one in COPIES] + [("two kinds of endings", one) for one in ("all", "a quarter", "each by two patients")])
def test_a_copy_of_the_parts_of_record_numbers_is_refused_however_many_it_has(kind: str, copied: str) -> None:
    """The last four figures of 4,000 patients, of all or of a quarter of them, behind other fronts, with fewer different ones than the table has or with more: of a twin's different numbers more are real than of those one figure away, also
    where a tenth of the cells are blank. Mutant: the share in use taken for the largest a place can have."""
    draw = random.Random(8)
    held = draw.sample(range(10000), 4000)
    write = _telephone if kind == "two kinds of endings" else lambda draw, own, front = 200: f"call 212-{draw.randrange(front, front + 300)}-{own:04d}"
    real = [text for own in held for text in [write(draw, own)] * 2]
    twin = [write(draw, own, 500) for pair in COPIES[copied](draw, held) for own in pair]
    met, allowed = _parts_of_theirs(real, twin, 2)
    assert met > allowed, (met, allowed)
    met, allowed = _parts_of_theirs(*([text if draw.random() < 0.9 else "" for text in texts] for texts in (real, twin)), 2)
    assert met > allowed, (met, allowed)


def test_a_copy_is_refused_where_nearly_every_number_is_somebody_s() -> None:
    """Of a thousand extensions 990 are in use, behind telephone numbers of which few are. A twin with all of them, and one more drawn for each patient, holds as many as chance would give it but for the ten that are nobody's: it has fewer of
    those than one that did not look. Mutants: the count left to stray as if each number were met by itself; numbers of three figures and of four judged together."""
    draw = random.Random(8)
    held = draw.sample(range(1000), 990)
    real = [text for own in held for text in [f"call 212-{draw.randrange(200, 500)}-{draw.randrange(1000, 10000)} ext {own:03d}"] * 2]
    pairs = [(own, draw.randrange(1000)) for own in held]
    met, allowed = _parts_of_theirs(real, [f"call 212-{draw.randrange(500, 1000)}-{draw.randrange(1000, 10000)} ext {own:03d}" for pair in pairs for own in pair], 2)
    assert met > allowed, (met, allowed)
    blind = [step * 618 % 1000 for step in range(1980)]
    met, allowed = _parts_of_theirs(real, [f"call 212-{draw.randrange(500, 1000)}-{draw.randrange(1000, 10000)} ext {own:03d}" for own in blind], 2)
    assert met <= allowed, (met, allowed)


def test_an_ending_that_many_people_have_is_none_of_the_few_s() -> None:
    """A hundred of a column's 1,100 endings are a switchboard's, of eleven patients or twelve: how many are few people's, by which a twin's count may stray the wider the more there are, is counted without them. Mutant: a number still
    counted when an eleventh person has it."""
    draw = random.Random(3)
    endings = draw.sample(range(10000), 1100)
    real = [text for at, own in enumerate(endings) for _patient in range(11 + at % 2 if at < 100 else 1) for text in [f"call 212-{draw.randrange(200, 500)}-{own:04d}"] * 2]
    people = [row // 2 for row in range(len(real))]
    homes = twin_checks._homes_held(real, _cells_read(real), people, inside_text.own_forms(real, people, FLOOR))
    counted = [(len(each.held), sum(each.held.values()), sum(each.few.values())) for each in homes]
    assert max(every - theirs for every, theirs, _few in counted) == 100 and all(theirs == few for _every, theirs, few in counted), counted


def test_a_whole_record_number_is_nobody_s_by_chance(tmp_path: pathlib.Path) -> None:
    """A chart number is the whole of its cell, so one of the table's is refused in other words however full its numbers are. Mutant: every number of a column of record numbers judged as a part."""
    draw = random.Random(9)
    held = draw.sample(range(1000, 2000), 1000)
    real = _rows(1, [f"chart {one}" for one in held for _visit in range(4)])
    refused, said = _c4(tmp_path, real, _rows(2, [f"chart no. {one}" for one in [draw.randrange(1000, 2000) for _one in held] for _visit in range(4)]), "identifier")
    assert "C4" in refused and "beside the same words" in said, said
# -- a long table's people are followed ------------------------------------------------------------------------------------------


def _long(monkeypatch: pytest.MonkeyPatch, rows: int) -> None:
    """A table of so many rows is a long one already, and a column is learned from no more of them."""
    monkeypatch.setattr(inside_text, "SAMPLE_CAP", rows)


def _learned(rows: int) -> "list[int]":
    return inside_text._rows_read(rows)


def _told(cells: "list[str]", forms: "set[str]") -> "set[str]":
    """The openings of the cells, up to their comma, that say in one of these forms whose they are."""
    return {cell.split(",")[0] for cell in set(cells) if inside_text.own_said(cell, frozenset(forms))}


def test_a_number_typed_at_any_visit_of_a_long_table_is_met_twice(monkeypatch: pytest.MonkeyPatch) -> None:
    """Six hundred patients of forty visits, one row in forty read: a number typed at the first and the thirtieth visit alone, or in the last ten with vital signs on the thirty before, is met once a patient among them, and nobody could say
    that it stays; so, each number being a couple's and no one person's alone, the patients are followed to the rows that look as if they held it again: by its words, by how long its numbers are, by letters and figures that touch. Mutants: no patient followed; followed to his next rows; any row
    with a number, or any with the words, taken for one that holds it, so that the thirty rows before used up the three."""
    _long(monkeypatch, 600)
    couples = 240
    plates, studies = _own("a plate", couples), _own("a study number", couples)
    written: "dict[str, typing.Callable[[int], str]]" = {
        "beside its word": lambda person: f"car or file {plates[person]}", "alone": lambda person: plates[person].replace(" ", ""), "in two groups": lambda person: f"{4001 + person % 16} {2201 + person // 16}",
        "in other words": lambda person: f"{studies[person]} was asked", "of a ward's word": lambda person: f"unit {40122 + 3 * person}",
    }
    before: "dict[str, typing.Callable[[int, int], str]]" = {"of a ward's word": lambda person, visit: f"unit {1 + (person + visit) % 4}, seen"}
    vital = lambda person, visit: f"BP {110 + visit}/{60 + person % 30}, pulse {60 + (person + visit) % 40}"  # noqa: E731
    for how, write in written.items():
        for visits in ((0, 29), tuple(range(30, 40))):
            cells, people = _visits(600, lambda person, visit: write(person // 2) if person < 2 * couples and visit in visits else before.get(how, vital)(person, visit), 40)
            # ...the rows learned from: one of each patient's, and one that holds the number, as an even stride may fall.
            found = _forms_from(cells, people, [40 * person + visits[person % len(visits)] for person in range(600)])
            assert _told(cells, found) == {write(one).split(",")[0] for one in range(couples)}, (how, visits, sorted(found)[:5])


def _forms_from(cells: "list[str]", people: "list[int]", learned: "list[int]") -> "set[str]":
    return set(inside_text.own_forms(cells, people, FLOOR, "", learned))


def test_a_long_table_sorted_by_place_shows_every_writing_of_a_number(monkeypatch: pytest.MonkeyPatch) -> None:
    """Of `site 112 with subject number 107` the site's number is the larger one, and at the first sites of a table sorted by site it never is. Patients are followed for each writing of a number, and taken from the whole table. Mutants: the first
    patients of the table followed, for a word whatever its number's length, by which 6,460 of 12,496 patients' numbers were not known; each of the two by itself."""
    _long(monkeypatch, 1500)
    its = [(1 + person // 12, 101 + 7 * person % 46) for person in range(1500)]
    cells, people = _visits(1500, lambda person, visit: f"site {its[person][0]} with subject number {its[person][1]}, {SAID[visit]}")
    found = _forms_from(cells, people, _learned(6000))
    assert {"site #, subject #2 3", "site #, subject #3 3", "subject #, site #3 3"} <= found, sorted(found)
    # At the first place the word stands before the number of a visit, at the others before a couple's: the first patients are not asked for all.
    cells, people = _visits(1500, lambda person, visit: f"file {20001 + 7 * (4 * person + visit)}" if person < 300 else f"file {60001 + 3 * (person // 2)}")
    assert _forms_from(cells, people, _learned(6000)) >= {"file #5"}
    # A ward of four beds is written with the word that stands before some couples' records.
    _long(monkeypatch, 3000)
    draw = random.Random(3)
    beds, records = [draw.randrange(1, 5) for _row in range(12000)], {person: 4012 + 3 * (person // 150) for person in range(3000) if person % 150 < 2}
    cells, people = _visits(3000, lambda person, visit: f"unit {records[person] if person in records else beds[4 * person + visit]}")
    found = _forms_from(cells, people, _learned(12000))
    assert "unit #4" in found and _told(cells, found) == _told(cells, _forms_short(monkeypatch, cells, people)) == {f"unit {record}" for record in records.values()}


def _forms_short(monkeypatch: pytest.MonkeyPatch, cells: "list[str]", people: "list[int]") -> "set[str]":
    """The telling forms of the same column where every row is read."""
    with monkeypatch.context() as patch:
        patch.setattr(inside_text, "SAMPLE_CAP", len(cells))
        return _forms(cells, people)


def test_the_people_of_a_long_table_are_counted_in_any_order(monkeypatch: pytest.MonkeyPatch) -> None:
    """A table sorted by day has each patient's rows far apart: he counts once all the same. Mutants: people counted by the change from a row to the next, by which the twelve patients of a ward's
    number were forty-eight; the rows learned from counted twice, by which fifteen numbers, eight of them met there, were as many as thirteen."""
    _long(monkeypatch, 1200)
    order = random.Random(5).sample(range(4800), 4800)
    # Fifteen numbers of each letters, each a couple's; then thirty couples' numbers of one word and two wards', of twelve patients each.
    couples = [f"{LETTERS[person % 8]} {401 + person // 16}" if person < 240 else ("KVB 000", "PRT 999", USUAL, USUAL)[person % 4] for person in range(1200)]
    wards = [f"KVB {401 + person // 2}" if person < 60 else f"KVB {801 + person % 2}" for person in range(84)]
    for write, owners, shown in ((lambda person, _visit: couples[person], 240, 128), (lambda person, visit: f"{wards[person]}, seen" if person < 84 else f"ward {1 + visit}", 60, 60)):
        cells, people = _visits(1200, write)
        shuffled, whose = [cells[row] for row in order], [people[row] for row in order]
        every = _told(cells, _forms_short(monkeypatch, cells, people))
        assert every >= {cells[4 * person].split(",")[0] for person in range(owners)}
        for texts, theirs in ((cells, people), (shuffled, whose)):
            met: "set[int]" = set()
            learned = [row for row, person in enumerate(theirs) if person < shown or person >= owners if person not in met and not met.add(person)]  # type: ignore[func-returns-value]
            assert _told(cells, _forms_from(texts, theirs, learned)) == every


def test_the_last_check_chooses_rows_of_its_own(monkeypatch: pytest.MonkeyPatch) -> None:
    """Where every patient has forty visits, one row in forty at an even stride is always the same visit, and a number typed at two others is never seen. Mutant: an even stride for the check too."""
    _long(monkeypatch, 600)
    own = _own("a study number", 300, 2)
    cells, people = _visits(600, lambda person, visit: f"file {own[person]}, {SAID[visit % 4]}" if person < 300 and visit in (6, 18, 27) else f"seen {visit} times, {SAID[visit % 4]}", 40)
    assert {row % 40 for row in _learned(24000)} == {0}
    rows = inside_text._rows_scattered(24000)
    assert len(rows) == 600 == len(set(rows)) and rows == sorted(rows) and {row % 40 for row in rows} == set(range(40))
    assert inside_text._rows_scattered(600) == list(range(600)) and inside_text._rows_scattered(601)[-1] in (599, 600)
    assert "site #, subject #2 3" in _forms(cells, people)


def test_a_long_table_s_rare_items_of_a_list_are_asked_too(monkeypatch: pytest.MonkeyPatch) -> None:
    """The items of a list are counted in every row, so that one may be written that fifteen patients of 12,000 have and no row learned from holds. The numbers beside its words are looked for in rows that hold it. Mutant: the rows learned from
    alone, by which a county and the precinct that one patient has there were written side by side."""
    _long(monkeypatch, 400)
    own = [f"{COUNTIES[one % 16]} County;precinct {1 + one // 16}" for one in range(240)]
    random.Random(1).shuffle(own)
    where = {30 * one + 7: own[one] for one in range(240)}
    draw = random.Random(9)
    cells = [f"{where[row]};stable" if row in where else ";".join(draw.sample(("cough", "fever", "grade 2", "stage 3", "asthma"), 3)) for row in range(12000)]
    people = list(range(12000))
    assert not set(_learned(12000)) & set(where)
    entry = inside_text.entry_of(cells, inside_text.MODE_TAIL, [], people, FLOOR)
    assert entry is not None and "list" in entry
    assert set(entry.get(inside_text.OWN_FORMS, [])) == {f"~{county.lower()} .. precinct #2" for county in COUNTIES}
    twin = inside_text.write_column(inside_text.zone_of({"note": entry}), "note", [f"group-{row}" for row in range(12000)], 7, people)
    assert twin is not None and not [cell for cell in twin if any(each in cell for each in own)]
    assert sum(county in cell for cell in twin for county in COUNTIES) > 60, "the counties are written"




# -- the shipped commands ----------------------------------------------------------------------------------------------------------


def _answered(questions: pathlib.Path) -> int:
    """Each open question of the file answered: a text names nobody, a number is a measurement; how many were open."""
    if not questions.exists():
        return 0
    opened = 0
    document = json.loads(questions.read_text(encoding="utf-8"))
    stack = [document]
    while stack:
        each = stack.pop()
        if isinstance(each, dict):
            offered = [a["answer"] if isinstance(a, dict) else a for a in each.get("answers_you_can_give", [])]
            if "column" in each and not each.get("your_answer") and offered:
                each["your_answer"] = next((word for word in ("no", "measurement", "keep") if word in offered), offered[0])
                opened += 1
            if isinstance(each.get("all_at_once"), dict) and not each["all_at_once"].get("your_answer"):
                each["all_at_once"]["your_answer"] = "yes"
            stack += list(each.values())
        elif isinstance(each, list):
            stack += each
    questions.write_text(json.dumps(document), encoding="utf-8", newline="\n")
    return opened


def _shipped(folder: pathlib.Path, patch: pytest.MonkeyPatch, head: "list[str]", rows: "list[list[object]]") -> "tuple[list[str], pathlib.Path, inside.Places]":
    """A table described, its questions answered and its twin written by the commands; what they are called with, the folder of what they write and the places of the private records."""
    table, out = folder / "visits.csv", folder / "out"
    out.mkdir()
    with table.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(head)
        writer.writerows(rows)
    questions, twin = out / "visits-questions.json", out / "visits-twin.csv"
    places = inside.Places(folder / "installation" / "synthtwin" / "inside", (), (), installation.system_name(), ())
    patch.setattr(cli, "_INSIDE_RECORD_SHIPPED", True)
    patch.setattr(inside, "default_places", lambda: places)
    call = [str(table), "--out-dir", str(out), "--person", "patient_id"]
    described = cli.main(["profile", *call, "--replace"])
    ended = -1
    # ...a first answer may open a second question, and a twin written before that is answered holds record numbers there.
    for turn in range(8):
        if not _answered(questions) and turn and twin.exists():
            break
        ended = cli.main(["twin", *call, "--replace", "--replace-description", "--seed", "7", *(["--answers", str(questions)] if questions.exists() else [])])
    # ...the table is described, and the last turn, with every question answered, writes the twin (3: its report names a fact that it misses).
    assert described == 0 and ended in (0, 3) and twin.exists(), (described, ended)
    return call, out, places


def _made_up(twin: pathlib.Path, name: str, cells: "list[str]", people: "list[int]") -> "list[str]":
    """The cells of the twin that are none of the texts eleven patients share."""
    published = set(_keep(cells, people))
    return [row[name] for row in csv.DictReader(twin.open(encoding="utf-8", newline="")) if row[name] not in published]


def test_a_twin_of_the_shipped_commands_gives_none_and_passes(tmp_path: pathlib.Path) -> None:
    """The whole road on 1,020 patients of twenty rows, which is a long table already: describe, answer that the columns name nobody, make the twin, check it. One column holds plates in remarks, one study numbers alone, one cases of a year. Then every patient is given
    another's plate, in other words, and the check refuses it. Then the same description with a record that looked for no number of one's own: the twin holds no text of either, and its report says to describe the table again. Mutants:
    `own_forms` empty, by which all 4,800 made-up remarks held a real plate and the check said PASS; the rows a column is learned from counted twice, by which 4,500 did; the older record's texts written."""
    draw = random.Random(2)
    plates, numbers, cases = _own("a plate"), _own("a study number", seed=4), _own_of(CASES["a year, a stroke"], seed=5)
    remarks, people = _column(plates, "beside a number", people=1020, rows=20)
    enrolled, _people = _column(numbers, "alone", people=1020, rows=20)
    filed, _people = _column(cases, "alone", people=1020, rows=20)
    rows: "list[list[object]]" = [[f"P{100000 + 7 * person}", row % 20 + 1, round(draw.gauss(50, 12), 1), remarks[row], enrolled[row], filed[row]] for row, person in enumerate(people)]
    said = io.StringIO()
    with pytest.MonkeyPatch.context() as patch, contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
        call, out, places = _shipped(tmp_path, patch, ["patient_id", "visit", "score", "remark", "enrolled", "filed"], rows)
        twin = out / "visits-twin.csv"
        checked = cli.main(["check", *call])
        texts = [_made_up(twin, name, cells, people) for name, cells in (("remark", remarks), ("enrolled", enrolled), ("filed", filed))]
        written = twin.read_text(encoding="utf-8")
        lines = list(csv.DictReader(io.StringIO(written)))
        copied, others = set(texts[0]), itertools.cycle(plates)
        with twin.open("w", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, list(lines[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows([{**line, "remark": f"seen today, file {next(others)} asked"} if line["remark"] in copied else line for line in lines])
        said.truncate(said.seek(0))
        refused = cli.main(["check", *call])
        why = said.getvalue()
        twin.write_text(written, encoding="utf-8", newline="")
        kept = sorted(places.private.glob(f"*{inside.SUFFIX}"))[-1]
        record = json.loads(json.dumps(inside.load_record(kept)))
        for entry in record["zones"][inside_text.ZONE]["columns"].values():
            entry.pop(inside_text.OWN_FORMS, None)
        del record["zones"][inside_text.ZONE][inside_text.OWN_COUNTED]
        inside.write_record(record, kept, places)
        older = cli.main(["generate", str(out / "visits-profile.json"), "--out-dir", str(out), "--seed", "7", "--replace"])
    assert checked == 0, said.getvalue()[-3000:]
    for cells, own in zip(texts, (plates, numbers, cases)):
        assert _holding(cells, own) == 0 and len(cells) == 20 * OWNERS and not any(cell.startswith("group-") for cell in cells)
    assert refused == 3 and "are one that 1 to 10 real people have" in why, why[-3000:]
    assert not any(plate in why for plate in plates), "no plate is said"
    assert older in (0, 3), said.getvalue()[-3000:]
    for name, cells in (("remark", remarks), ("enrolled", enrolled)):
        assert all(cell.startswith("group-") for cell in _made_up(twin, name, cells, people))
    # ...the description's own stand-in for a case is figures like it, of no year of the table; a case made up from the record has one.
    years = {case.split("/")[0] for case in cases}
    assert all(cell.split("/")[0] in years for cell in texts[2])
    assert sum(cell.split("/")[0] in years for cell in _made_up(twin, "filed", filed, people)) < len(texts[2]) // 20
    report = " ".join((out / "visits-twin-report.txt").read_text(encoding="utf-8").split())
    assert report.count(" ".join(generation.INSIDE_OLD_TEXTS_NOTE.split())) == 3


def test_no_number_of_one_s_own_is_made_up_in_a_long_table(tmp_path: pathlib.Path) -> None:
    """Of 25,000 rows 20,000 are learned from, two thousand patients' of 2,500; a hundred letters of twelve patients each stand in enough of them to be written, and in one patient's rows of each more than eleven to be looked at. Mutant: the
    numbers of one's own looked for in some patients' rows alone, by which every one of 12,480 made-up remarks held a real plate."""
    draw = random.Random(3)
    # ...no letters that are a measure's own name, as `FVC` is: a stated limit.
    letters = [first + second + third for first in "BDGHJKLMNPR" for second in "VZXQK" for third in "BCD"]
    plates = [f"{letters[one % 104]} {draw.randrange(4) * 12 + 401 + one // 104}" for one in range(1248)]
    draw.shuffle(plates)
    remarks, people = _column(plates, "in a remark", people=2500, rows=10)
    rows: "list[list[object]]" = [[f"P{100000 + 7 * person}", row % 10 + 1, round(draw.gauss(50, 12), 1), remarks[row]] for row, person in enumerate(people)]
    said = io.StringIO()
    with pytest.MonkeyPatch.context() as patch, contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
        call, out, _places = _shipped(tmp_path, patch, ["patient_id", "visit", "score", "remark"], rows)
        checked = cli.main(["check", *call])
    texts = _made_up(out / "visits-twin.csv", "remark", remarks, people)
    assert len(texts) == 12480 and _holding(texts, plates) == 0 and checked == 0, said.getvalue()[-3000:]
