"""Gate file of plan P4-D787 (version 0.1.1): each different value of a patient is drawn once, however many of his rows say it.

THE FAULT, found by judging version 0.1.1 on ordinary tables. C3 lets a twin's patient hold a few real patients' whole list of values
where another person would come to it by chance, and counted every ROW as one more value drawn. A pulse copied forward onto the next
rows, the four medicines of a chart given day after day, the diagnosis that every visit is coded with: each row says again what is
known. Read as twenty draws, such a list looks like nobody's by chance, while many patients of a thousand share one: honest twins were
refused, of a medicine chart and of a list of long-standing diagnoses nearly all.

WHAT IT HOLDS, each red without the condition it names:
* honest twins pass where a value stands on 1, 2, 4, 5 and 8 rows on end, where values fall, where the same few come back day after day
  or visit after visit, and where the rows of the real table stand in no order;
* a real patient's whole run laid on a made-up patient is refused where he has many values, and where he has five in their order; his
  rows in another order where he has ten or more; the whole course of a long illness, whose visits no round foretells;
* a list of seldom codes is refused in any order: the lists are ranked by how improbable they are;
* where chance makes such a list in every table, as of three values among a thousand patients, it is no copy;
* how often chance makes an order is read off the real table's own pairs of patients: two stays of one patient are no pair, and
  patients registered twice excuse no copy;
* rows that name nobody count for nobody; dates are read as before.
Every table is invented here, at run time.
"""

from __future__ import annotations

import csv
import math
import pathlib
import random
import typing

import pytest

from synthtwin import twin_checks

Side = typing.Tuple[typing.List[int], typing.List[int], typing.List[int]]
Lists = typing.List[typing.List[int]]

PEOPLE = 1000
ROWS = 20
# Of twenty copies of pulses that stand on four rows on end, as many at most hold five so common that no list of them was ever
# one patient's own: the check let these go before plan P4-D787 as well (two of twenty, and three of twenty stays).
COMMON = 4
MANY = 40  # the medicines, or diagnoses, of a list, the first ones much the commonest
SELDOM = 1000  # ...and from here on those that a handful of patients have


def _pulses(seed: int, stands: int, people: int = PEOPLE) -> Lists:
    """Each patient's pulse on twenty rows, written anew on every so manieth and copied on the next."""
    draw = random.Random(seed)
    lists = []
    for _who in range(people):
        own = draw.gauss(82, 6)
        fresh = [max(40, min(170, round(draw.gauss(own, 11)))) for _anew in range(ROWS // stands + 1)]
        lists += [[fresh[row // stands] for row in range(ROWS)]]
    return lists


def _falling(seed: int, stands: int) -> Lists:
    """Each patient's creatinine in tenths, high at first and lower at every new value: whoever has the same values has them in the
    same order."""
    draw = random.Random(f"falling-{seed}")
    lists = []
    for _who in range(PEOPLE):
        first = draw.gauss(30, 3)
        fresh = [max(4, round(first * 0.8 ** anew + draw.gauss(0, 1))) for anew in range(ROWS // stands + 1)]
        lists += [[fresh[row // stands] for row in range(ROWS)]]
    return lists


def _few_of_many(draw: random.Random, many: int) -> "list[int]":
    """So many different ones of a list of forty, a common one much sooner."""
    mine: "list[int]" = []
    while len(mine) < many:
        one = draw.choices(range(1, MANY + 1), [1 / (place + 2) for place in range(MANY)])[0]
        if one not in mine:
            mine += [one]
    return mine


def _chart(seed: int) -> Lists:
    """Each patient the same three to six medicines every day, one after the other."""
    draw = random.Random(f"chart-{seed}")
    lists = []
    for _who in range(PEOPLE):
        mine = _few_of_many(draw, draw.choice((3, 4, 4, 5, 6)))
        lists += [[mine[row % len(mine)] for row in range(ROWS)]]
    return lists


def _more_a_day(seed: int) -> Lists:
    """A chart of four or five days in which one medicine is given three times a day and another twice."""
    draw = random.Random(f"more a day-{seed}")
    lists = []
    for _who in range(PEOPLE):
        first, second, third, *others = _few_of_many(draw, draw.choice((3, 4, 5)))
        lists += [[first, second, third, first, *others, second, first] * draw.choice((4, 5))]
    return lists


def _short_and_long(seed: int) -> Lists:
    """Four patients in five stay for a day, each medicine given once; one in five stays for five."""
    draw = random.Random(f"short and long-{seed}")
    return [_few_of_many(draw, draw.choice((3, 4, 4, 5, 6))) * (5 if who % 5 == 0 else 1) for who in range(PEOPLE)]


def _three_of_five(seed: int) -> Lists:
    """Three of five medicines every day, two of the five seldom: of the ten such lists one or two are a handful of patients' own."""
    draw = random.Random(f"few sets-{seed}")
    lists = []
    for _who in range(PEOPLE):
        mine: "list[int]" = []
        while len(mine) < 3:
            one = draw.choices(range(1, 6), (10, 9, 8, 3, 1.2))[0]
            if one not in mine:
                mine += [one]
        lists += [[mine[row % 3] for row in range(ROWS)]]
    return lists


def _visits(seed: int, rows: int = ROWS, seldom: int = 0) -> Lists:
    """Each patient three to six diagnoses, every visit coded with one of them, the first the most often; so many of each patient's
    are of four hundred that a handful of patients have."""
    draw = random.Random(f"visits-{seed}")
    lists = []
    for _who in range(PEOPLE):
        many = draw.choice((3, 4, 4, 5, 6))
        mine = [*_few_of_many(draw, many - min(many, seldom)), *(SELDOM + one for one in draw.sample(range(400), min(many, seldom)))]
        lists += [draw.choices(mine, [1 / (place + 1) for place in range(many)], k=rows)]
    return lists


def _side(lists: Lists, stays: int = 1) -> Side:
    """One patient, or stay, a list; so many stays of one patient after one another."""
    units = [unit for unit, items in enumerate(lists) for _item in items]
    return units, [item for items in lists for item in items], [unit // stays for unit in units]


def _refused(real: Lists, twin: Lists, stays: int = 1) -> bool:
    return not twin_checks._check_lists("patients", "pulse", _side(real, stays), _side(twin, stays), {})[0]


def _some(real: Lists, seed: int, least: int = 5, many: int = 20) -> "list[int]":
    """So many of the real patients who have so many different values or more."""
    return [who for who in random.Random(seed).sample(range(len(real)), len(real)) if len(set(real[who])) >= least][:many]


def _passed(real: Lists, twin: Lists, seed: int, mixed: bool = False, least: int = 5) -> "list[int]":
    """Of twenty real patients, laid one at a time on a made-up one, row by row or with the rows mixed: those the check lets go."""
    draw = random.Random(seed)
    copies = {who: draw.sample(real[who], len(real[who])) if mixed else real[who] for who in _some(real, seed, least)}
    assert len(copies) == 20
    return [who for who in copies if not _refused(real, [*twin[1:], copies[who]])]


# -- honest twins ------------------------------------------------------------------------


@pytest.mark.parametrize("stands", [1, 2, 4, 5, 8, 20])
def test_honest_twins_of_values_copied_forward_pass(stands: int) -> None:
    """Ten twins drawn anew by the same law. Before plan P4-D787 those of four rows on end were refused now and then, those of eight
    nearly always. MUTANT: every row a value drawn. A value that never changes is one draw, makes no list and is never asked."""
    real = _pulses(1, stands)
    assert [seed for seed in range(2, 12) if _refused(real, _pulses(seed, stands))] == []


@pytest.mark.parametrize("stands", [2, 4, 5])
def test_honest_twins_of_values_that_fall_pass(stands: int) -> None:
    """MUTANT: each value taken to be shared as seldom as any two are, whatever came before it (four rows on end)."""
    real = _falling(1, stands)
    assert [seed for seed in range(2, 12) if _refused(real, _falling(seed, stands))] == []


@pytest.mark.parametrize("chart", [_chart, _more_a_day, _short_and_long, _three_of_five])
def test_honest_twins_of_a_medicine_chart_pass(chart: "typing.Callable[[int], Lists]") -> None:
    """The same few medicines day after day: every row another than the one before, and none of them new. MUTANTS: a value drawn anew
    wherever it changes; a whole course held against chance as if no day said what the next one is; only what followed a medicine the
    last time asked, not the round (one of them three times a day); a list ranked among the others, itself not counted (three of
    five: none is as seldom, so chance seems to make none)."""
    real = chart(1)
    assert [seed for seed in range(2, 22) if _refused(real, chart(seed))] == []


@pytest.mark.parametrize("rows", [20, 40])
def test_honest_twins_of_long_standing_diagnoses_pass(rows: int) -> None:
    """Every visit coded with one of the patient's own three to six. MUTANT: a value drawn anew wherever it changes (forty visits)."""
    real = _visits(1, rows)
    assert [seed for seed in range(2, 12) if _refused(real, _visits(seed, rows))] == []


def test_honest_twins_of_a_table_in_no_order_pass() -> None:
    """The real rows as an export without a sort gives them: the pulse of one morning stands among others and changes from row to row."""
    real, passed = _in_no_order(_pulses(1, 4)), []
    for seed in range(2, 12):
        passed += [twin_checks._check_lists("patients", "pulse", real, _side(_pulses(seed, 4)), {})[0]]
    assert all(passed)


def _in_no_order(lists: Lists) -> Side:
    units, items, people = _side(lists)
    order = random.Random("no order").sample(range(len(units)), len(units))
    return [units[row] for row in order], [items[row] for row in order], [people[row] for row in order]


# -- copies ------------------------------------------------------------------------------


@pytest.mark.parametrize("stands, common", [(1, 0), (2, 0), (4, COMMON)])
def test_a_real_patients_whole_run_on_a_made_up_patient_is_refused(stands: int, common: int) -> None:
    """Of patients with five different values or more. MUTANT: the order not asked (on four rows on end nearly all of the copies pass)."""
    real, twin = _pulses(1, stands), _pulses(2, stands)
    assert not _refused(real, twin)
    assert len(_passed(real, twin, stands)) <= common


@pytest.mark.parametrize("stands", [1, 2])
def test_a_real_patients_rows_in_another_order_are_refused(stands: int) -> None:
    """Of patients with ten different values or more. MUTANTS: the improbable lists not asked for, only their order; the chance of each
    list read no finer than the line it is held against (all of these lists then look as likely as one another, and pass)."""
    assert len(_passed(_pulses(1, stands), _pulses(2, stands), stands, mixed=True, least=10)) <= 2


def test_the_whole_course_of_a_long_illness_is_refused() -> None:
    """Twenty visits, each coded with one of the patient's own three diagnoses, a seldom one among them, copied visit for visit. Chance
    makes such a list now and then, and in the order in which the three first come, but hardly all that follows. MUTANT: the rest of a
    course not asked (nearly all of these thirty pass)."""
    real, twin = _visits(1, seldom=1), _visits(2, seldom=1)
    assert not _refused(real, twin)
    three = [who for who in range(PEOPLE) if len(set(real[who])) == 3][:30]
    assert len(three) == 30
    assert sum(1 for who in three if not _refused(real, [*twin[1:], real[who]])) <= 15


def test_a_list_of_seldom_codes_is_refused_in_any_order() -> None:
    """Every patient's diagnoses of those that a handful have, four or more; and two such beside common ones, which chance makes in one
    table of a thousand. MUTANT: one line for all lists, the seldom and the common alike (two seldom ones pass)."""
    real, twin = _visits(1, seldom=6), _visits(2, seldom=6)
    assert not _refused(real, twin)
    assert _passed(real, twin, 1, mixed=True, least=4) == []
    real, twin = _visits(1, seldom=2), _visits(2, seldom=2)
    assert not _refused(real, twin)
    assert len(_passed(real, twin, 1, mixed=True, least=4)) <= 12


def test_a_list_is_ranked_beside_a_hundred_that_stand_for_all(monkeypatch: pytest.MonkeyPatch) -> None:
    """Of the thousand lists that a few patients hold a hundred are read, each for ten of them. Which of sixty are too improbable comes
    out nearly as if all were read. MUTANT: each stands for itself alone (eighteen more of the sixty are called nobody's by chance)."""
    asked = []
    plain = twin_checks._lists_of_one

    def heard(*given: typing.Any) -> "set[int]":
        asked.append(given)
        return plain(*given)

    real, twin = _visits(1, seldom=2), _visits(2, seldom=2)
    with monkeypatch.context() as patch:
        patch.setattr(twin_checks, "_lists_of_one", heard)
        _refused(real, [*twin[1:], real[_some(real, 1)[0]]])
    units, drawn, held, person, holders, _alone, numbers, _ranked = asked[-1]
    few = [one for one in holders if len(holders[one]) <= twin_checks.RARE_HOLDERS_MOST]
    sixty = set(random.Random(3).sample(few, 60))
    by_a_hundred = plain(units, drawn, held, person, holders, sixty, numbers, True)
    monkeypatch.setattr(twin_checks, "LISTS_ASKED_MOST", len(few))
    by_all = plain(units, drawn, held, person, holders, sixty, numbers, True)
    assert len(few) > 900 and 20 <= len(by_all) <= 40 and len(by_a_hundred ^ by_all) <= 6


def test_where_chance_makes_such_runs_none_is_called_a_copy() -> None:
    """Three pulses in twenty rows: ten of a thousand made-up patients have a real one's, in his order, in any honest twin."""
    real, twin = _pulses(1, 8), _pulses(2, 8)
    theirs = {tuple(one) for one in real}
    assert 3 <= sum(1 for one in twin if tuple(one) in theirs) <= 30
    assert len(_passed(real, twin, 8, least=3)) >= 15


def test_patients_registered_twice_excuse_no_copy() -> None:
    """Twenty patients stand in the real table under two numbers. MUTANT: two runs the same to their end counted as chance's."""
    lists, twin = _pulses(1, 4), _pulses(2, 4)
    real = [*lists, *lists[:20]]
    assert not _refused(real, twin)
    assert len(_passed(real, twin, 4)) <= COMMON


def test_two_stays_of_one_patient_are_no_pair() -> None:
    """Every patient has two stays, the same pulses in both but for the last. MUTANT: any two stays a pair."""
    def stays(lists: Lists) -> Lists:
        return [one if stay == 0 else [*one[:-4], *([one[-1] + 1] * 4)] for one in lists for stay in range(2)]

    real, twin = stays(_pulses(1, 4)), stays(_pulses(2, 4))
    assert not _refused(real, twin, stays=2)
    # ...the copy of one stay takes the place of a made-up patient's last.
    assert sum(1 for who in _some(real, 5) if not _refused(real, [*twin[:-1], real[who]], stays=2)) <= COMMON


# -- what counts as one draw, and as a pair -----------------------------------------------


def test_a_value_counts_where_a_patient_first_has_it() -> None:
    units = [0, 0, 0, 0, 1, 1, -1, -1, 0, 1, 0]
    items = [7, 7, 0, 7, 7, 8, 7, 7, 9, 8, 7]
    assert twin_checks._each_once(units, items) == [7, 0, 0, 0, 7, 8, 7, 7, 9, 0, 0]
    assert twin_checks._runs(units, items) == {0: (7, 9, 7), 1: (7, 8)}
    assert twin_checks._runs(units, twin_checks._each_once(units, items)) == {0: (7, 9), 1: (7, 8)}


def test_pairs_part_where_their_values_do() -> None:
    runs = {0: (5, 6, 7), 1: (5, 6, 8), 2: (5, 9), 3: (5, 6, 7), 4: (5, 6)}
    alone = {unit: unit for unit in runs}
    # Ten pairs: all share the first; six the second, of which one shares all; the one that ends early parts there.
    assert twin_checks._parted(runs, alone) == [0, 4, 5, 0]
    assert twin_checks._parted(runs, {**alone, 1: 0}) == [0, 4, 4, 0]


def test_what_so_many_pairs_share_is_counted_and_longer_runs_go_by_the_same_step() -> None:
    parted = [480000, 9000, 200, 4]
    assert math.isclose(twin_checks._ln_of_pairs(parted, 2), math.log(204), abs_tol=1e-9)
    step = 204 / 9200
    assert math.isclose(twin_checks._ln_of_pairs(parted, 5), math.log(200 / (1 - step)) + 3 * math.log(step), abs_tol=1e-9)
    # ...where all begin with the same values, from the place at which most part; and where nearly none share even one.
    assert twin_checks._ln_of_pairs([0, 3, *parted], 7) == twin_checks._ln_of_pairs(parted, 5)
    lone = 1 / 499501
    assert math.isclose(twin_checks._ln_of_pairs([499500], 3), math.log(499500 / (1 - lone)) + 3 * math.log(lone), abs_tol=1e-9)
    # Of a handful of people nothing can be said: chance may do anything.
    assert twin_checks._ln_of_pairs([6, 0], 4) > 0


def test_what_comes_back_is_foretold_by_the_round_before() -> None:
    def rest(*course: int) -> float:
        return twin_checks._ln_of_the_rest(course)

    # A chart in rounds says nothing new after its first, one of them three times a day or the last day not to its end as well.
    assert rest(1, 2, 3, 4, 5) == rest(*[1, 2, 3] * 6) == rest(*[1, 2, 3, 1, 4, 1] * 4, 1, 2) == rest(1, 2, 3, 4, 5, 1, 2, 3) == 0.0
    # One value that comes back is no round: any of the patient's others might.
    assert math.isclose(rest(1, 2, 3, 1, 4), -math.log(3), abs_tol=1e-9)
    # A dose left out: of the 47 that come back 43 stand as a round before, and four do not.
    said = 43 * math.log(43 / 47) + 4 * math.log(4 / 47) - 4 * math.log(3)
    assert math.isclose(rest(*[1, 2, 3, 4] * 6, 1, 2, 4, *[1, 2, 3, 4] * 6), said, abs_tol=1e-9)
    # Visits coded with any of the patient's three.
    assert rest(1, 2, 1, 3, 2, 1, 3, 2, 1, 2, 1) < -3


def test_dates_are_read_as_before(monkeypatch: pytest.MonkeyPatch) -> None:
    def never(*_all: object) -> "list[int]":
        raise AssertionError("asked of dates")

    monkeypatch.setattr(twin_checks, "_drawn_once", never)
    real = [[100 + who * 40 + 7 * (row // 4) for row in range(ROWS)] for who in range(300)]
    twin = [*[[day + 3 for day in one] for one in real[1:]], real[5]]
    numbers = {day: float(day) for one in [*real, *twin] for day in one}
    assert not twin_checks._check_lists("patients", "seen", _side(real), _side(twin), numbers, dated=True)[0]


# -- through the whole check -------------------------------------------------------------


def _written(path: pathlib.Path, lists: Lists, mark: str, say: "typing.Callable[[int], str]") -> str:
    """The lists as a table of twenty rows a patient, a score of its own on every row."""
    draw = random.Random(mark)
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["patient_id", "visit", "score", "said"])
        for who, items in enumerate(lists):
            own = draw.gauss(50, 8)
            writer.writerows([f"{mark}{100000 + who}", f"{row + 1}", f"{draw.gauss(own, 6):.2f}", say(item)] for row, item in enumerate(items))
    return f"{path}"


def _failed(tmp_path: pathlib.Path, real: Lists, twin: Lists, say: "typing.Callable[[int], str]") -> "list[str]":
    outcome = twin_checks.run_checks(
        _written(tmp_path / "t.csv", real, "P", say), _written(tmp_path / "t-twin.csv", twin, "T", say), person="patient_id",
        persons=("patient_id",), identifiers=("patient_id",), small_tables_refused=False)
    return [check.code for check in outcome.checks if not check.passed]


def _pulse_said(item: int) -> str:
    return f"HR {item}"


def _medicine_said(item: int) -> str:
    return f"medicine {item}"


def test_the_whole_check_lets_the_honest_twin_go_and_refuses_the_copy(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """20,000 rows of a thousand patients through the five checks: `HR 82` typed every fourth day and copied on the next three. The
    honest twin passes, which C3 refused before plan P4-D787; the same twin with one patient's whole run is refused by C3."""
    monkeypatch.setattr(twin_checks, "QUERY_ROWS", 200)
    lists = _pulses(1, 4)
    honest = next(twin for twin in (_pulses(seed, 4) for seed in range(2, 40)) if {frozenset(one) for one in twin} & {frozenset(one) for one in lists})
    assert _failed(tmp_path, lists, honest, _pulse_said) == []
    assert _failed(tmp_path, lists, [lists[3], *honest[1:]], _pulse_said) == ["C3"]


def test_the_whole_check_lets_a_medicine_chart_go_and_refuses_a_patients_seldom_medicines(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """20,000 rows of a chart through the five checks. The honest twin passes, which C3 refused; one patient's six medicines, two of
    them his and one other patient's alone, are refused on a made-up patient, whatever their order."""
    monkeypatch.setattr(twin_checks, "QUERY_ROWS", 200)
    lists = _chart(1)
    own = [[one, *(SELDOM + 1 + one % 3, SELDOM + 7 - one % 3), 2, 5, 11] for one in (17, 23)]
    real = [*lists[:-2], *[[mine[row % 6] for row in range(ROWS)] for mine in own]]
    honest = _chart(2)
    assert _failed(tmp_path, real, honest, _medicine_said) == []
    theirs = random.Random(3).sample(real[-1], ROWS)
    assert _failed(tmp_path, real, [*honest[:-1], theirs], _medicine_said) == ["C3"]
