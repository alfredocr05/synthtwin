"""Gate file of plan P4-D776 (version 0.1.1): what the last check calls chance, of a patient's whole list, is never more than a little above the chance.

THE FAULT, found by the fifth outside reading. C3 lets a twin's patient hold a real patient's whole list of values where another
person would come to that list by chance. It worked the chance out as the chances of each value, multiplied, as if a row spent on one
value were still there for the next: a patient of thirty laboratory tests, once each, beside 2,000 of ten rows was met a million times
too often, and their copy under a new number passed all five checks. The other way to come by a list, as another person's with a few
values changed, was read as loosely. And a pair of real patients with one list, one patient registered twice, excused eleven copies of
any other.

WHAT IT HOLDS, each red without the condition it names:
* a list drawn row by row: never below the exact chance, worked out in whole numbers, and at most 2.6 times it;
* a list met as the people like someone hold its values: the chance of the law that is stated, whole, so that all lists together are
  met no more often than there are people; an honest twin of a table where the patients of one operation share its usual values passes;
* a copied course of 10 to 60 different items is refused, one copy or ten, but where chance or a routine makes it;
* a list one to ten real people hold is asked like one person's; a patient registered twice excuses nobody;
* numbers that stand close together, as weights after each dialysis: an honest twin holds a few real lists of them and passes; a
  patient registered twice, and one patient's list on three stays, raise nothing; the steps are the real column's;
* the days of visits, held to the others' a week on: a patient registered twice, and a patient's own stays a week apart, raise
  nothing there either.
Every table is invented here, at run time.
"""

from __future__ import annotations

import collections
import csv
import datetime
import fractions
import itertools
import math
import pathlib
import random
import typing

import pytest

from synthtwin import twin_checks

Side = typing.Tuple[typing.List[int], typing.List[int], typing.List[int]]


def _side(lists: "list[list[int]]", people: "list[int] | None" = None) -> Side:
    """A column as the check reads it: each row's patient or stay (or, by ``people``, whose), its item, its person."""
    units = [unit for unit, items in enumerate(lists) for _item in items]
    return units, [item for items in lists for item in items], units if people is None else [people[unit] for unit in units]


def _let_go(real: Side, twin: Side, numbers: "dict[int, float] | None" = None) -> bool:
    given: "tuple[typing.Any, ...]" = ({},) if numbers is None else (numbers, False, True)
    return twin_checks._check_lists("patients", "assay", real, twin, *given)[0]


# -- the chance itself ------------------------------------------------------------------------------------------------


def _exactly(counts: "list[int]", others: int, rows: int) -> fractions.Fraction:
    """So many rows drawn from values that stand ``counts`` times and ``others`` rows of other values: how likely they fall on the first
    alone and leave none out. In whole numbers: every way to leave some out, added and taken away in turn."""
    kinds = sorted(collections.Counter(counts).items())
    total = 0
    for out in itertools.product(*(range(many + 1) for _count, many in kinds)):
        ways = math.prod(math.comb(many, left) for (_count, many), left in zip(kinds, out))
        total += (-1) ** sum(out) * ways * sum(count * (many - left) for (count, many), left in zip(kinds, out)) ** rows
    return fractions.Fraction(total, (sum(counts) + others) ** rows)


@pytest.mark.parametrize("counts, others, rows", [
    ([1] * 30, 0, 30), ([1] * 30, 0, 31), ([1] * 30, 10, 45), ([1] * 60, 0, 60), ([1] * 60, 0, 75), ([1] * 60, 0, 240), ([1] * 3, 0, 3),
    ([5] * 10 + [1] * 20, 3, 34), ([9] * 3 + [2] * 5, 100, 12), ([40] * 2 + [1] * 8, 0, 11), ([3] * 4, 1, 400), ([7] * 12, 5, 40),
])
def test_the_chance_of_a_whole_list_is_not_put_too_high(counts: "list[int]", others: int, rows: int) -> None:
    """MUTANTS: the chances of each value multiplied (a million times too high for thirty of thirty); the second limit without how seldom
    the counts come to just so many rows (up to 23 times)."""
    exact = _exactly(counts, others, rows)
    shares = sorted(count / (sum(counts) + others) for count in counts)
    found = fractions.Fraction(twin_checks._just_these(shares, rows))
    assert 1 - fractions.Fraction(1, 10 ** 9) <= found / exact <= fractions.Fraction(26, 10), float(found / exact)
    # ...read no closer than asked, it is never below the chance either.
    slight = twin_checks._just_these(shares, rows, float(exact) * 1e4)
    assert fractions.Fraction(slight) >= exact * (1 - fractions.Fraction(1, 10 ** 9))
    assert twin_checks._just_these(shares, len(counts) - 1) == 0.0 and twin_checks._just_these([0.0, *shares], rows) == 0.0


def test_the_logarithms_are_right() -> None:
    draw = random.Random(4)
    for value in [draw.random() ** 9 + 1e-300 for _ in range(2000)] + [1.0, 2.0, 3.0, 1e300]:
        assert abs(twin_checks._ln(value) - math.log(value)) < 1e-12
    for value in [-draw.random() * 700 for _ in range(2000)] + [0.0, -1e-12]:
        assert abs(twin_checks._exp(value) / math.exp(value) - 1.0) < 1e-12
    assert twin_checks._exp(-5000.0) == 0.0
    for count in (0, 1, 2, 20, 29, 30, 31, 32, 171, 500, 100000):
        assert abs(twin_checks._ln_of_orders(count) - math.lgamma(count + 1)) < 1e-14 * max(1000.0, math.lgamma(count + 1))
    for mean in (1e-9, 0.01, 0.0625, 0.5, 3.0, 40.0, 900.0):
        assert abs(twin_checks._one_or_more(mean) / -math.expm1(-mean) - 1.0) < 1e-12


def _fallen_on(shares: "list[fractions.Fraction]", rows: int) -> fractions.Fraction:
    """So many rows, each on a value by its share: how likely they fall on these alone and leave none out."""
    return sum(((-1) ** len(out) * (sum(shares) - sum(out)) ** rows for many in range(len(shares) + 1)
                for out in itertools.combinations(shares, many)), fractions.Fraction(0))


def _stated(mine: "dict[int, int]", everybody: "list[dict[int, int]]", wanted: "set[int]") -> "tuple[fractions.Fraction, fractions.Fraction]":
    """The law as it is written, for one person (``mine``, their values and rows) among ``everybody``; and with 2.6 times the chance of their rows."""
    one = fractions.Fraction(1)
    every = sorted({item for other in everybody for item in other})
    share = {item: fractions.Fraction(sum(item in other for other in everybody), len(everybody) + 1) for item in every}
    falls = {item: fractions.Fraction(sum(other.get(item, 0) for other in everybody), sum(sum(other.values()) for other in everybody)) for item in every}
    like = [other for other in everybody if 2 * len(other.keys() & mine.keys()) >= max(len(other), len(mine))]
    chance = fractions.Fraction(0)
    for rate in twin_checks.WRITTEN_RATES:
        has = {item: max(fractions.Fraction(sum(item in other for other in like), len(like) + 1), fractions.Fraction(rate) * share[item]) for item in every}
        chance += math.prod((has[item] if item in wanted else 1 - has[item] for item in every), start=one) / len(twin_checks.WRITTEN_RATES)
    rows = sum(mine.values())
    if rows == len(mine):
        # ...each value on one row: as many of all people as have so many, or one fewer, or the rows for it.
        reach = [sum(other.values()) if sum(other.values()) > len(other) else len(other) + 1 for other in everybody]
        chance *= fractions.Fraction(sum(most >= len(wanted) for most in reach), len(everybody))
        return chance, chance
    if rows < len(wanted):
        return fractions.Fraction(0), fractions.Fraction(0)
    drawn = sum(sum(other.values()) for other in like)
    fallen = _fallen_on([(sum(other.get(item, 0) for other in like) + falls[item] * drawn / len(like)) / (drawn + fractions.Fraction(drawn, len(like)))
                         for item in sorted(wanted)], rows)
    return min(chance, fallen), min(chance, fallen * fractions.Fraction(26, 10))


def test_a_list_met_as_those_like_a_person_hold_its_values_has_the_chance_of_the_law_stated(monkeypatch: pytest.MonkeyPatch) -> None:
    """Every list there can be of seven values, for a dozen people of two to eight rows; then all of them together. MUTANTS: the values
    a list has not left out of the account (all lists together are met far more often than there are people); the rows of who has a
    value twice no limit; who has each value once taken to come to any number of them."""
    monkeypatch.setattr(twin_checks, "LIST_CHANCE_SLIGHT", 10 ** 15)
    draw = random.Random(6)
    lines = [[draw.choice((1, 1, 1, 2, 2, 3, 4, 5, 6, 7)) for _row in range(rows)] for rows in (2, 3, 4, 4, 5, 5, 6, 6, 7, 8, 8)] + [[2, 3, 5, 6, 7]]
    own = {unit: dict(collections.Counter(items)) for unit, items in enumerate(lines)}
    everybody = [own[unit] for unit in sorted(own)]
    assert {sum(one.values()) == len(one) for one in everybody} == {True, False}
    held = collections.Counter(item for unit in own for item in own[unit])
    fallen = collections.Counter(item for items in lines for item in items)
    share = {item: held[item] / (len(own) + 1) for item in held}
    falls = {item: fallen[item] / sum(fallen.values()) for item in held}
    assert set(held) == set(range(1, 8))
    lists = {at: set(wanted) for at, wanted in enumerate(
        wanted for size in range(1, 8) for wanted in itertools.combinations(range(1, 8), size))}
    found = {at: 0.0 for at in lists}
    rows = {unit: len(items) for unit, items in enumerate(lines)}
    twin_checks._from_people_alike(found, lists, own, (share, falls), rows, {at: set() for at in lists}, {unit: unit for unit in own}, 1000.0)
    for at in lists:
        # ...who has none of its values is not counted.
        stated = [_stated(own[unit], everybody, lists[at]) for unit in own if lists[at] & own[unit].keys()]
        least, most = (float(sum(one[side] for one in stated)) for side in (0, 1))
        assert least * (1 - 1e-9) - 1e-14 <= found[at] <= most * (1 + 1e-9) + 1e-14, (lists[at], found[at], least, most)
    assert 0.2 * len(own) < math.fsum(found.values()) <= len(own)
    # ...the people who hold the list are no chance of it, nor do they show how others are.
    alone = {0: 0.0}
    twin_checks._from_people_alike(alone, {0: set(own[4])}, own, (share, falls), rows, {0: {4}}, {unit: unit for unit in own}, 1000.0)
    assert 0.0 < alone[0] < found[next(at for at in lists if lists[at] == set(own[4]))]


def test_the_people_beyond_the_nearest_are_counted(monkeypatch: pytest.MonkeyPatch) -> None:
    """Three hundred patients of five usual values, most with one or two of their own besides: asked one by one, and only the nearest of
    them. MUTANT: those beyond the nearest left out (nine in ten of the chance)."""
    draw = random.Random(8)
    own = {unit: {item: 1 for item in {1, 2, 3, 4, 5} | {draw.randrange(6, 40) for _own in range(draw.randrange(1, 3))}} for unit in range(300)}
    held = collections.Counter(item for unit in own for item in own[unit])
    share = {item: held[item] / 301 for item in held}
    falls = {item: held[item] / sum(held.values()) for item in held}
    asked = []
    for nearest in (300, twin_checks.LIST_NEAR_MOST):
        monkeypatch.setattr(twin_checks, "LIST_NEAR_MOST", nearest)
        found = {0: 0.0}
        twin_checks._from_people_alike(
            found, {0: {1, 2, 3, 4, 5}}, own, (share, falls), {unit: len(own[unit]) for unit in own}, {0: set()}, {unit: unit for unit in own}, 1000.0)
        asked += [found[0]]
    assert asked[0] > 1.0 and 0.95 * asked[0] < asked[1] < 2.0 * asked[0], asked


# -- copied courses ---------------------------------------------------------------------------------------------------


def _courses(seed: int, rows: int, catalogue: int, extra: "list[list[int]]", people: int = 2000) -> Side:
    """So many patients of ``rows`` rows, each row one of the catalogue's items, and the patients of ``extra``."""
    draw = random.Random(seed)
    return _side([[draw.randrange(1, catalogue + 1) for _row in range(rows)] for _who in range(people)] + extra)


def _usual(seed: int, people: int, size: int, left_out: float, operations: int = 20) -> "list[list[int]]":
    """Patients of twenty operations, each with its usual values, of which a patient lacks one now and then, half of them with one value
    of their own besides: one row a value, as diagnoses stand."""
    draw = random.Random(seed)
    usual = [random.Random(900 + at).sample(range(1, 301), size) for at in range(operations)]
    return [sorted({item for item in usual[draw.randrange(operations)] if draw.random() >= left_out}
                   | {draw.randrange(1, 301) for _own in range(draw.randrange(2))}) for _who in range(people)]


@pytest.mark.parametrize("size, left_out", [(5, 0.25), (8, 0.25), (12, 0.1), (12, 0.25)])
def test_the_usual_values_of_an_operation_are_no_ones_own(size: int, left_out: float) -> None:
    """Six honest twins of 900 patients hold lists that one to ten real ones hold, and pass; one patient's own ten diagnoses beside them
    are found in every one. MUTANTS: each value held as often as among all people; no list asked but by its own rows."""
    own = random.Random(3).sample(range(1, 301), 10)
    real = _side(_usual(1, 900, size, left_out) + [own])
    for seed in range(2, 8):
        assert _let_go(real, _side(_usual(seed, 900, size, left_out)))
        assert not _let_go(real, _side(_usual(seed, 900, size, left_out) + [own]))


def test_a_patient_s_own_rows_say_nothing_of_how_often_others_come_to_a_value() -> None:
    """Two thousand patients of ten rows, and one of three hundred, a hundred of them on an assay nobody else has. A patient of three
    hundred rows of the OTHERS' would never come to it. MUTANT: the holders' rows left among the others'."""
    own = [at % 30 + 1 for at in range(200)] + [31] * 100
    real = _courses(1, 10, 30, [own])
    assert _let_go(real, _courses(2, 10, 30, [])) and not _let_go(real, _courses(2, 10, 30, [own]))


@pytest.mark.parametrize("different, refused", [(10, True), (15, True), (30, True)])
def test_a_course_longer_than_anybody_elses_is_refused_where_no_value_stands_twice(different: int, refused: bool) -> None:
    """Two thousand patients have five different assays of thirty, one row each, and one has ten, or fifteen, or all. MUTANT: who has each
    value once taken to come to any number of them."""
    def five(seed: int) -> "list[list[int]]":
        draw = random.Random(seed)
        return [draw.sample(range(1, 31), 5) for _who in range(2000)]

    course = random.Random(9).sample(range(1, 31), different)
    assert _let_go(_side(five(1) + [course]), _side(five(2)))
    assert _let_go(_side(five(1) + [course]), _side(five(2) + [course])) is not refused


@pytest.mark.parametrize("different, times, catalogue, rows, refused", [
    (10, 1, 30, 10, False), (15, 1, 30, 10, True), (20, 1, 30, 10, True), (30, 1, 30, 10, True), (30, 1, 30, 30, True), (40, 1, 40, 20, True),
    (40, 3, 60, 30, True), (60, 1, 60, 10, True), (60, 1, 90, 30, True), (30, 3, 30, 10, False), (12, 1, 12, 30, False),
], ids=lambda value: f"{value}")
def test_a_copied_course_is_refused_but_where_chance_makes_it(different: int, times: int, catalogue: int, rows: int, refused: bool) -> None:
    """One, three and ten copies alike. Let go: ten items of thirty in ten rows, for though only one honest twin in 80,000 holds just that
    list, 2,000 patients have one as likely, and one twin in forty holds one of theirs; all thirty, for a patient of ninety rows, as
    nearly one patient in four of as many rows holds; and all twelve, which hundreds of real patients hold. MUTANT: the chances of each
    value multiplied."""
    course = random.Random(9).sample(range(1, catalogue + 1), different) * times
    real = _courses(1, rows, catalogue, [course])
    assert _let_go(real, _courses(2, rows, catalogue, []))
    assert [not _let_go(real, _courses(2, rows, catalogue, [course] * copies)) for copies in (1, 3, 10)] == [refused] * 3


def test_a_patient_registered_twice_excuses_no_other(monkeypatch: pytest.MonkeyPatch) -> None:
    """Two real numbers hold one course of twenty-five assays, or one of them one assay more. A twin with the thirty of another patient
    is refused, one copy or eleven; so is one with the twenty-five. MUTANT: as many allowed as chance makes where two real people share
    such a list."""
    all_thirty, twice = list(range(1, 31)), list(range(1, 26))
    for second in (twice, [*twice, 26]):
        real = _courses(1, 10, 30, [all_thirty, twice, second])
        assert _let_go(real, _courses(2, 10, 30, []))
        assert not any(_let_go(real, _courses(2, 10, 30, [course] * copies)) for course in (all_thirty, twice) for copies in (1, 11))


@pytest.mark.parametrize("people, refused", [(1, True), (2, True), (10, True), (11, False)])
def test_a_list_of_ten_people_or_fewer_is_theirs(people: int, refused: bool) -> None:
    """The course of a rare treatment: eleven real people on it make it a routine. MUTANT: only the list of exactly one person asked."""
    course = random.Random(5).sample(range(1, 41), 25)
    real = _courses(1, 10, 40, [course] * people)
    assert _let_go(real, _courses(2, 10, 40, []))
    assert _let_go(real, _courses(2, 10, 40, [course])) is not refused


def test_the_work_grows_with_the_rows(monkeypatch: pytest.MonkeyPatch) -> None:
    """Each number of rows is asked once a list, however many people have it; and once more each number of different values that people
    have, of these lists and of a hundred more beside them (plan P4-D787)."""
    asked: "list[int]" = []
    kept = twin_checks._just_these
    monkeypatch.setattr(twin_checks, "_just_these", lambda shares, rows, slight=0.0: asked.append(rows) or kept(shares, rows, slight))
    counts = []
    held = []
    for people in (1000, 4000):
        copied = [random.Random(at).sample(range(1, 61), 30) for at in range(20)]
        asked.clear()
        real = _courses(1, 10, 60, copied, people)
        assert not _let_go(real, _courses(2, 10, 60, copied, people))
        counts += [len(asked)]
        first = twin_checks._runs(real[0], twin_checks._each_once(real[0], real[1]))
        held += [len({len(first[unit]) for unit in first})]
    assert max(held) <= 8
    assert all(20 * 2 < many <= 20 * 2 + (20 + twin_checks.LISTS_ASKED_MOST) * each for many, each in zip(counts, held))


# -- numbers that stand close together --------------------------------------------------------------------------------


def _weights(seed: int, people: int = 1200, visits: int = 14, finer: bool = False) -> "list[list[int]]":
    """The weight after each dialysis, in tenths of a kilogram (in hundredths where ``finer``): each patient's own, and a tenth or two away from it."""
    draw = random.Random(seed)
    return [[(base + round(draw.gauss(0, 1.6))) * (10 if finer else 1) + (draw.randrange(10) if finer else 0) for _visit in range(visits)]
            for base in (draw.randrange(420, 1100) for _who in range(people))]


def _numbers(*sides: Side) -> "dict[int, float]":
    return {item: item / 10 for side in sides for item in side[1]}


def test_honest_weights_are_no_copy_and_a_copied_course_of_them_is() -> None:
    """Six honest twins hold a few lists of one real patient each, whose seven weights stand side by side. A patient whose weight fell by
    five kilograms is found. MUTANTS: no list allowed that rows drawn one by one do not make; the lists of numbers never asked."""
    fell = [900 - step for step in (0, 3, 7, 12, 14, 19, 23, 30, 31, 38, 42, 47, 50, 51)]
    real = _side(_weights(1) + [fell])
    met = []
    for seed in range(2, 8):
        twin = _side(_weights(seed))
        numbers = _numbers(real)
        assert _let_go(real, twin, numbers)
        met += [_let_go(real, twin)]
        assert not _let_go(real, _side(_weights(seed) + [fell]), numbers)
    assert not all(met), "without the yardstick of numbers these honest twins were refused"


def _met(lists: "list[list[int]]", people: "list[int] | None" = None) -> "dict[tuple[int, ...], float]":
    real = _side(lists, people)
    held = twin_checks._lists(real[0], real[1])
    return twin_checks._a_step_on(real[0], real[1], held, twin_checks._people_listed(held, real[0], real[2]), _numbers(real))[1]


def test_one_patient_met_twice_raises_nothing() -> None:
    """What the real table shows of numbers close together counts people: the same with fifty patients registered twice, and with one
    patient's lists of five stays, a tenth of a kilogram apart, as with one. Two people of one list, and no other near it, show nothing.
    MUTANTS: each list counted as often as it is held; a person's stays as other people's."""
    lists = _weights(3)
    everybody = list(range(len(lists)))
    once = _met(lists)
    assert sum(once.values()) > 20 and _met(lists + lists[:50]) == once
    near = [[item + step for item in lists[7]] for step in range(1, 5)]
    stays = _met(lists + near, everybody + [7] * 4)
    several = {shape: stays[shape] for shape in stays if stays[shape] != once[shape]}
    others = _met([one for at, one in enumerate(lists) if at != 7] + near)
    shape = tuple(sorted({item - min(lists[7]) for item in lists[7]}))
    # ...of that one shape it may meet neighbours of the other stays, each once.
    assert set(several) <= {shape} and others[shape] >= stays[shape]
    alone = [[100, 104, 109, 111], [100, 104, 109, 111], [500, 501, 502]]
    assert set(_met(alone).values()) == {0.0} and _met(alone, [0, 0, 1]) == _met(alone)
    assert _met([[100, 104, 109, 111], [101, 105, 110, 112], [500, 501, 502]])[(0, 4, 9, 11)] == 1 / twin_checks.LIST_STEPS_MOVED


def test_the_steps_are_the_real_columns(monkeypatch: pytest.MonkeyPatch) -> None:
    """A twin written in hundredths changes nothing of what is allowed. MUTANT: the twin's lists handed to the yardstick."""
    asked: "list[tuple[list[int], list[int]]]" = []
    kept = twin_checks._a_step_on

    def seen(units: "list[int]", items: "list[int]", *more: typing.Any) -> typing.Any:
        asked.append((units, items))
        return kept(units, items, *more)

    monkeypatch.setattr(twin_checks, "_a_step_on", seen)
    fell = [900 - step for step in (0, 3, 7, 12, 14, 19, 23, 30, 31, 38, 42, 47, 50, 51)]
    real = _side(_weights(1) + [fell])
    finer = _side([[item + 100000 for item in one] for one in _weights(2, finer=True)] + [fell])
    numbers = {**{item: (item - 100000) / 100 for item in finer[1]}, **_numbers(real)}
    assert not _let_go(real, finer, numbers) and asked == [(real[0], real[1])]


# -- the days of visits -----------------------------------------------------------------------------------------------


DAY = 86400.0


def _days(seed: int, people: int = 600, visits: int = 8) -> "list[list[int]]":
    """Each patient's visits, on days of their own within a year and a month."""
    draw = random.Random(seed)
    return [[begun + day for day in draw.sample(range(1, 400), visits)] for begun in (draw.randrange(700) for _who in range(people))]


def _met_a_week_on(lists: "list[list[int]]", people: "list[int] | None" = None) -> "dict[tuple[int, ...], tuple[int, int]]":
    """Of each course of days, how often one of its patients has another's when moved, and how many of these rest on one patient."""
    whose = {unit: unit if people is None else people[unit] for unit in range(len(lists))}
    units = [unit for unit, days in enumerate(lists) for _day in days]
    courses = twin_checks._courses(units, [[day * DAY for days in lists for day in days]], set(whose))
    found = twin_checks._a_week_on(courses, whose)[0]
    return {tuple(sorted(day - min(days) for day in set(days))): found[courses[unit][0]][:2] for unit, days in enumerate(lists)}


def test_the_same_dates_of_a_few_people_are_no_meeting() -> None:
    """Three patients registered twice change nothing of what the visits a week on say; nor do one patient's five stays, a week apart;
    two patients whose visits stand a week apart do, and so do eleven on the very same days, as of one camp. MUTANTS: two people of
    the same dates counted as a meeting; a person's own stays counted as others'."""
    lists = _days(3)
    once = _met_a_week_on(lists)
    assert set(once.values()) == {(0, 0)} and _met_a_week_on(lists + lists[:3]) == once
    stays = [[day + 7 * week for day in lists[7]] for week in range(1, 5)]
    assert _met_a_week_on(lists + stays, list(range(len(lists))) + [7] * 4) == once
    course = tuple(sorted(day - min(lists[7]) for day in lists[7]))
    assert _met_a_week_on(lists + stays[:1])[course] == (2, 2)
    assert _met_a_week_on(lists + [lists[7]] * 9)[course] == (0, 0) and _met_a_week_on(lists + [lists[7]] * 10)[course] == (11, 0)


def test_visits_of_a_patient_registered_twice_are_no_leave_to_copy() -> None:
    """Three patients of six hundred stand under two numbers each. The honest twin passes; one copy of the visits of such a patient is
    refused, and one of any other's. MUTANT: two people of the same dates counted as a meeting (both pass)."""
    lists = _days(1)
    for twice in (0, 1, 3):
        real = _side(lists + lists[:twice])
        for copied, refused in (([], False), ([lists[0]], True), ([lists[50]], True)):
            twin = _side(_days(2) + copied)
            days = {item: item * DAY for side in (real, twin) for item in side[1]}
            assert twin_checks._check_lists("patients", "seen_on", real, twin, days, True)[0] is not refused, (twice, len(copied))


# -- the whole way ----------------------------------------------------------------------------------------------------


HEAD = ("patient_id", "assay", "result", "drawn_on")


def _table(path: pathlib.Path, seed: int, mark: str, results: bool, copied: bool) -> str:
    """The table of the fifth outside reading: 2,000 patients of ten assays of thirty, and one of all thirty, once each; every result
    and every day drawn anew."""
    draw = random.Random(seed)
    lines = [[f"{mark}{100000 + who}", f"assay {draw.randrange(1, 31):02d}"] for who in range(2000) for _row in range(10)]
    lines += [[f"{mark}{990000}", f"assay {one:02d}"] for one in range(1, 31)] if copied else []
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(HEAD if results else HEAD[:2])
        writer.writerows([[*line, f"{draw.gauss(50, 9):.1f}", f"2021-{draw.randrange(1, 13):02d}-{draw.randrange(1, 29):02d}"] if results else line
                          for line in lines])
    return f"{path}"


@pytest.mark.parametrize("results", [False, True], ids=["assays", "assays, results and days"])
def test_the_course_of_the_one_patient_of_thirty_assays_is_refused(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, results: bool) -> None:
    """20,030 rows of 2,001 patients through the whole check: that patient's thirty assays under a new number are refused, by C3 alone;
    the same twin without them passes. Red on 0.1.1 before plan P4-D776, whose five checks accepted it, and on 0.1.0, which read no
    list of codes. MUTANT: the chances of each value multiplied."""
    monkeypatch.setattr(twin_checks, "QUERY_ROWS", 200)
    real = _table(tmp_path / "t.csv", 1, "P", results, True)
    said = []
    for copied in (False, True):
        outcome = twin_checks.run_checks(
            real, _table(tmp_path / "t-twin.csv", 2, "T", results, copied), person="patient_id", persons=("patient_id",),
            identifiers=("patient_id",), small_tables_refused=False)
        said += [[check.code for check in outcome.checks if not check.passed]]
    assert said == [[], ["C3"]], said


@pytest.mark.parametrize("twice, copied", [(1, 0), (3, 50)], ids=["of the patient registered twice", "of another patient"])
def test_a_copy_of_the_visits_beside_a_patient_registered_twice_is_refused(
        tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, twice: int, copied: int) -> None:
    """Two thousand patients of eight visits, with a pressure each time; one or three stand under two numbers. A twin that gives one
    patient the visit days of a real one, with pressures of its own, is refused by C3; the same twin without it passes. Before plan
    P4-D776 both copies passed; version 0.1.0 refused the first and let the second go."""
    monkeypatch.setattr(twin_checks, "QUERY_ROWS", 200)
    lists = _days(1, 2000)

    def written(name: str, mark: str, patients: "list[list[int]]") -> str:
        draw = random.Random(mark)
        path = tmp_path / name
        with path.open("w", encoding="utf-8", newline="\n") as handle:
            writer = csv.writer(handle, lineterminator="\n")
            writer.writerow(["patient_id", "seen_on", "pressure"])
            for who, days in enumerate(patients):
                writer.writerows([f"{mark}{100000 + who}", f"{datetime.date(2020, 1, 1) + datetime.timedelta(days=day)}",
                                  f"{draw.gauss(130, 18):.0f}"] for day in days)
        return f"{path}"

    real = written("t.csv", "P", lists + lists[:twice])
    said = []
    for more in ([], [lists[copied]]):
        outcome = twin_checks.run_checks(
            real, written("t-twin.csv", "T", _days(2, 2000) + more), person="patient_id", persons=("patient_id",),
            identifiers=("patient_id",), small_tables_refused=False)
        said += [[check.code for check in outcome.checks if not check.passed]]
    assert said == [[], ["C3"]], said
