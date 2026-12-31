"""Amounts of four figures in the texts a twin makes up, and the record numbers that look like them (plan P4-D785).

`in 2200 out 1800` is typed by thousands of nurses a day, and nothing in the text says that 2200 is no record number. Since plan
P4-D745 a number of four figures that one to ten patients have was drawn again within a tenth of itself, and, where every
number of that tenth was somebody's, a figure longer: of 5,000 such notes the mean intake rose from 2,194 to 2,752, its spread from
400 to 6,175, and the relation of what went in to what came out was gone. Every table here is invented, from a seed.
"""

from __future__ import annotations

import collections
import random
import re
import statistics
import typing

import pytest

from synthtwin import inside_text

FLOOR = 11
PEOPLE = 1000
ROWS = 20
PHRASES = ("stable", "no change", "seen today", "eating well", "slept well", "pain controlled")
MODES = (inside_text.MODE_TAIL, inside_text.MODE_FREE)

Typed = typing.Callable[[random.Random, float, int, int], str]


def _amount(draw: random.Random, mean: float, spread: float, least: int, most: int) -> int:
    return max(least, min(most, round(draw.gauss(mean, spread))))


def _fluids(draw: random.Random, severity: float, _patient: int, _note: int) -> str:
    """What went in and what came out: the two of one note go together, and a patient's own change from day to day."""
    return (f"in {_amount(draw, 2200 + 200 * severity, 350, 1000, 5000)} "
            f"out {_amount(draw, 1800 + 250 * severity, 300, 1000, 4500)}")


def _notes(typed: Typed, notes: int, seed: int = 5) -> "tuple[list[str], list[int]]":
    """A column of remarks and whose row each is: ``notes`` of a patient's rows hold what ``typed`` writes, the rest a phrase."""
    draw = random.Random(seed)
    cells: "list[str]" = []
    people: "list[int]" = []
    asked: "list[tuple[int, float, int]]" = []
    for patient in range(PEOPLE):
        severity = draw.gauss(0, 1)
        held = set(draw.sample(range(ROWS), notes))
        for row in range(ROWS):
            if row in held:
                asked += [(len(cells), severity, patient)]
            cells += [draw.choice(PHRASES)]
            people += [patient]
    draw.shuffle(asked)
    for note, (row, severity, patient) in enumerate(asked):
        cells[row] = typed(draw, severity, patient, note)
    return cells, people


def _written(cells: "list[str]", people: "list[int]", mode: str) -> "list[str]":
    """The column a twin writes from the record of these cells: a text that eleven patients share stands, every other is made up."""
    held: "dict[str, set[int]]" = collections.defaultdict(set)
    for cell, person in zip(cells, people):
        held[cell] |= {person}
    keep = [cell for cell in held if len(held[cell]) >= FLOOR]
    entry = inside_text.entry_of(cells, mode, keep, people, FLOOR)
    assert entry is not None
    names: "dict[str, str]" = {}
    described = [cell if cell in keep else names.setdefault(cell, f"group-{len(names) + 1}") for cell in cells]
    made = inside_text.write_column(inside_text.zone_of({"note": entry}), "note", described, 7, people)
    assert made is not None
    return made


def _pairs(cells: "list[str]") -> "list[tuple[int, int]]":
    found = [re.fullmatch(r"in (\d+) out (\d+)", cell) for cell in cells]
    return [(int(each.group(1)), int(each.group(2))) for each in found if each]


def _relation(pairs: "list[tuple[int, int]]") -> float:
    return statistics.correlation([float(first) for first, _second in pairs], [float(second) for _first, second in pairs])


def _the_same_study(real: "list[tuple[int, int]]", made: "list[tuple[int, int]]", spread: float) -> None:
    """Mean, spread and relation of the two amounts as the real ones have them, within what one table differs from another by."""
    assert len(made) >= 0.99 * len(real)
    for which in (0, 1):
        asked, got = [pair[which] for pair in real], [pair[which] for pair in made]
        assert abs(statistics.fmean(got) - statistics.fmean(asked)) <= 45, which
        assert abs(statistics.pstdev(got) / statistics.pstdev(asked) - 1) <= spread, which
    assert abs(_relation(made) - _relation(real)) <= 0.1


@pytest.mark.parametrize("mode", MODES)
@pytest.mark.parametrize("notes", [2, 5, 20])
def test_what_went_in_and_what_came_out_keep_their_mean_their_spread_and_their_relation(notes: int, mode: str) -> None:
    """Red before plan P4-D785: of 5 notes a patient the spread was twelve to twenty-four times the real one, and the relation nought."""
    cells, people = _notes(_fluids, notes)
    _the_same_study(_pairs(cells), _pairs(_written(cells, people, mode)), 0.06)


@pytest.mark.parametrize("mode", MODES)
def test_a_note_copied_on_the_next_three_days_is_an_amount_still(mode: str) -> None:
    """A note carried forward stands the same on a patient's next rows; the patient's amounts change all the same."""
    cells, people = _notes(_fluids, 8)
    asked = [row for row in range(len(cells)) if cells[row][:3] == "in "]
    for place, row in enumerate(asked):
        first = asked[place - place % 4]
        cells[row] = cells[first] if people[first] == people[row] else cells[row]
    _the_same_study(_pairs(cells), _pairs(_written(cells, people, mode)), 0.06)


@pytest.mark.parametrize("mode", MODES)
@pytest.mark.parametrize("alone", [False, True])
def test_where_nobody_has_two_such_notes_no_number_is_real_and_the_study_holds(alone: bool, mode: str) -> None:
    """One note a patient, or one row a patient: nothing tells an amount from a record number, so each of few people is another,
    near enough for the study: hidden among eleven, and no longer anywhere within a tenth of itself or a figure longer."""
    cells, people = _notes(_fluids, 5 if alone else 1)
    people = list(range(len(cells))) if alone else people
    made = _pairs(_written(cells, people, mode))
    _the_same_study(_pairs(cells), made, 0.09)
    held: "dict[int, set[int]]" = collections.defaultdict(set)
    for cell, person in zip(cells, people):
        for pair in _pairs([cell]):
            held[pair[0]] |= {person}
            held[pair[1]] |= {person}
    # ...a number that reads as a year is a label's own (plan P4-D745).
    told = [each for pair in made for each in pair if each in held and len(held[each]) < FLOOR and not 1900 <= each <= 2099]
    assert told == []


def _folder(patient: int) -> str:
    return f"folder {1000 + (patient * 7919) % 9000} lost"


IDENTIFIERS: "dict[str, Typed]" = {
    "an order's, another on each row": lambda draw, _severity, _patient, note: f"order {2100 + note} sent",
    "a folder's, one a patient": lambda _draw, _severity, patient, _note: _folder(patient),
    "a folder's, two a patient": lambda draw, _severity, patient, _note: _folder(patient + PEOPLE * draw.randrange(2)),
    "a family's, of two patients": lambda _draw, _severity, patient, _note: _folder(patient // 2),
    "a family's, in a row": lambda _draw, _severity, patient, _note: f"folder {2100 + patient // 2} lost",
}


@pytest.mark.parametrize("mode", MODES)
@pytest.mark.parametrize("whose", sorted(IDENTIFIERS))
def test_a_record_number_of_four_figures_never_comes_back(whose: str, mode: str) -> None:
    """A number that stays with a patient, or that one patient alone has, is no amount: none the twin writes is a real one, though a pain
    score and a time beside it make every text another."""
    typed = IDENTIFIERS[whose]
    cells, people = _notes(lambda draw, severity, patient, note: typed(draw, severity, patient, note)
                           + f", pain {draw.randrange(11)} at {draw.randrange(24)}:{draw.randrange(60):02d}", 2)
    real = {re.findall(r"\d+", cell)[0] for cell in cells if cell[:6] in ("order ", "folder")}
    made = [re.findall(r"\d+", cell)[0] for cell in _written(cells, people, mode) if cell[:6] in ("order ", "folder")]
    assert len(made) >= 1980
    assert [each for each in made if each in real and not 1900 <= int(each) <= 2099] == []


def test_a_number_typed_as_an_amount_and_as_a_record_s_is_a_record_s() -> None:
    """`folder 2203` beside `in 2203` in one column: the number is somebody's own, wherever it stands."""
    def typed(draw: random.Random, severity: float, patient: int, note: int) -> str:
        return f"folder {2100 + patient} lost" if note % 4 == 0 else _fluids(draw, severity, patient, note)

    cells, people = _notes(typed, 8)
    few = _few_of(cells, people)
    count: "dict[str, set[int]]" = collections.defaultdict(set)
    folders: "set[str]" = set()
    for cell, person in zip(cells, people):
        for each in re.findall(r"\d{4}", cell):
            count[each] |= {person}
        folders |= set(re.findall(r"folder (\d{4})", cell))
    own = [each for each in folders if len(count[each]) < FLOOR]
    assert len(own) > 500 and all(inside_text._filter_holds(few, each) for each in own)
    # ...while the amounts that are no folder's stay.
    plain = [each for each in count if each not in folders and len(count[each]) < FLOOR and not 1900 <= int(each) <= 2099]
    assert len(plain) > 500 and sum(inside_text._filter_holds(few, each) for each in plain) <= len(plain) // 100


def _few_of(cells: "list[str]", people: "list[int]") -> "dict[str, object]":
    return inside_text._numbers_of_few(cells, [inside_text._tokens_read(cell) for cell in cells], people, FLOOR, True)


def test_a_text_that_types_one_number_as_both_makes_it_a_record_s() -> None:
    """`record 2203 lost, in 2203`: the word that names a record says whose the number is, though it stands behind `in` as well."""
    cells, people = _notes(_fluids, 5)
    first = next(row for row in range(len(cells)) if cells[row][:3] == "in ")
    alone = next(number for number in range(3000, 9000) if not any(f"{number}" in cell for cell in cells))
    cells[first] = f"in {alone} out 1800"
    assert not inside_text._filter_holds(_few_of(cells, people), f"{alone}")
    cells[first] = f"record {alone} lost, in {alone} out 1800"
    assert inside_text._filter_holds(_few_of(cells, people), f"{alone}")


def test_past_so_many_different_words_a_number_is_taken_for_somebody_s_own(monkeypatch: pytest.MonkeyPatch) -> None:
    """The words are followed up to a bound, so that a column of long notes stays in memory; what stands behind the words past it is
    treated as a record's number is."""
    cells, people = _notes(_fluids, 5)
    outs = [cell.split(" ")[3] for cell in cells if cell[:3] == "in "]
    rare = [each for each in outs if outs.count(each) == 1 and not 1900 <= int(each) <= 2099][:40]
    before = _few_of(cells, people)
    assert not [each for each in rare if inside_text._filter_holds(before, each)]
    monkeypatch.setattr(inside_text, "RARE_PARTS_MEMO", 1)
    after = _few_of(cells, people)
    assert [each for each in rare if inside_text._filter_holds(after, each)] == rare


def _told(numbers_of: "dict[int, list[str]]") -> bool:
    """Whether the numbers that people (each with theirs, a row each) type behind one word are amounts."""
    amounts: "dict[str, tuple[dict[str, list[int]], dict[int, tuple[str, int]]]]" = {}
    for person in numbers_of:
        for number in numbers_of[person]:
            inside_text._amount_add(amounts, "in", number, person, FLOOR)
    return inside_text._amounts_of_many(amounts["in"][0], amounts["in"][1], FLOOR)


def test_each_condition_of_the_rule_counts_people() -> None:
    """Eleven people with one there on two rows; two in three of them with another on some row; and more than half of those who have a
    number there share it. A person counts once, however many rows they have."""
    shared = {person: ["2200", "2300"] for person in range(11)}
    assert _told(shared)
    assert not _told({person: shared[person] for person in range(10)})
    # ...one row more a person says nothing of whether theirs changes.
    assert not _told({**{person: shared[person] for person in range(10)}, **{person: ["2200"] for person in range(10, 40)}})
    assert _told({person: ["2200", "2300" if person < 14 else "2200"] for person in range(21)})
    assert not _told({person: ["2200", "2300" if person < 13 else "2200"] for person in range(21)})
    # ...the one who has the same on a hundred rows is one of the twenty-one.
    assert _told({person: ["2200", "2300"] if person < 14 else ["2200"] * 100 for person in range(21)})
    # ...twenty-two who share a number with one other, beside twenty-two who have one alone, are not more than half; one more is.
    pairs = {person: [f"{2200 + person // 2}", f"{3000 + person}"] for person in range(22)}
    assert not _told(pairs)
    assert _told({**pairs, 22: ["2200", "2200"]})
    # ...and a number that everybody has counts for eleven people: a hundred beside it, each with their own, are more.
    assert not _told({person: ["2200", f"{3000 + person}"] for person in range(100)})


def test_a_number_is_told_by_the_words_it_is_typed_behind() -> None:
    """The last two words since the number before it, or the word after it where the text opens with it; a year, a number that a word names, an
    amount with its unit and one of another length are not asked about."""
    def behind(text: str) -> "list[tuple[str, str]]":
        tokens = inside_text._tokens_read(text)
        return inside_text._typed_behind(tokens, inside_text._numbers_said(tokens, {}, False)[1])

    assert behind("in 2200 out 1800") == [("in", "2200"), ("out", "1800")]
    assert behind("Total fluids IN: 2200, out 1800") == [("fluids in", "2200"), ("out", "1800")]
    assert behind("2200 in, 1800 out") == [(" #in", "2200"), ("in", "1800")]
    assert behind("in 2200 then in 1850") == [("in", "2200"), ("then in", "1850")]
    assert behind("in 2200, in 1850") == [("in", "2200"), ("in #", "1850")]
    for text in ("seen 1987 again", "in 220 out 180", "in 22000", "given 2200 ml", "chart 2200 lost", "in 0220", "nothing"):
        assert behind(text) == [], text


def test_what_stands_in_is_near_hidden_among_eleven_and_never_the_number_itself() -> None:
    """Where one number in three is somebody's the stand-in lies within some seventeen steps, where one in a hundred within a tenth; where
    all around are somebody's it is one of the six nearest that is free; and where none is near, nothing."""
    def near(held: "list[int]", value: int, tries: int = 300) -> "list[int]":
        free = inside_text._free_of_four(inside_text._filter_of([f"{each}" for each in held]))
        state = [11]
        return sorted({int(inside_text._near_the_few(value, free, state) or "0") for _try in range(tries)})

    third = near(list(range(3000, 9000, 3)), 4500)
    assert 4500 not in third and all(each % 3 for each in third) and 4480 <= third[0] and third[-1] <= 4520 and len(third) > 15
    thin = near(list(range(3000, 9000, 100)), 4500)
    assert 4500 not in thin and 4050 <= thin[0] < 4150 and 4850 < thin[-1] <= 4950
    assert near([each for each in range(4000, 5001) if each % 60], 4529) == [4380, 4440, 4500, 4560, 4620, 4680]
    assert near(list(range(4000, 5001)), 4950) == [5001, 5002, 5003, 5004, 5005, 5006]
    assert near(list(range(4000, 5001)), 4500) == [0]
    # ...a year stands in for nothing, and hides nothing.
    assert not [each for each in near([1890, 1895], 1895) if 1900 <= each <= 2099]
    assert near([1890, 1895], 1895)[0] < 1750
