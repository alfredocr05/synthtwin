"""The weeks, months and years a row writes between two of its dates (lane PACE, plan P4-D720).

A registry writes the months a patient was followed beside the day of diagnosis and the day of the last contact, a record
of births the weeks beside the last period and the delivery, a clinic an age beside a birth. `inside_dates.durations_of`
finds each such number with its unit, its rounding and its decimals; `inside_dates.durations_held` places one of the two
dates by the twin's own number, and where that date would fall out of its column's days the row trades its other date
with one whose number fits. The number stays as it was drawn, so what it says about the patient stays too.

Every table here is invented from a seed. Each test names, in its docstring, the mutant it is red on.
"""

from __future__ import annotations

import datetime
import math
import pathlib
import random
import typing

import pytest

import test_dates_by_level_whole as W
from synthtwin import inside_dates

ROWS = 4000
SEED = 20261224
START = datetime.date(2015, 1, 1)
CLOSED = 2920


def _whole_months(first: datetime.date, second: datetime.date) -> int:
    return 12 * (second.year - first.year) + second.month - first.month - (1 if second.day < first.day else 0)


def _whole_years(first: datetime.date, second: datetime.date) -> int:
    return second.year - first.year - (1 if (second.month, second.day) < (first.month, first.day) else 0)


def _rounded(value: float, places: int) -> str:
    return f"{math.floor(value * 10 ** places + 0.5) / 10 ** places:.{places}f}"


# How each unit is written from two dates, with the unit's name, its rounding, decimals and the one it adds.
WRITTEN: "dict[str, tuple[typing.Callable[[datetime.date, datetime.date], str], tuple[str, str, int, int]]]" = {
    "whole weeks": (lambda a, b: f"{(b - a).days // 7}", ("week", "floor", 0, 0)),
    "the week it is in": (lambda a, b: f"{(b - a).days // 7 + 1}", ("week", "floor", 0, 1)),
    "weeks to one decimal": (lambda a, b: _rounded((b - a).days / 7, 1), ("week", "round", 1, 0)),
    "whole calendar months": (lambda a, b: f"{_whole_months(a, b)}", ("calendar month", "floor", 0, 0)),
    "months of 30.4375 days": (lambda a, b: _rounded((b - a).days / 30.4375, 1), ("month of 30.4375 days", "round", 1, 0)),
    "months of 30.4 days": (lambda a, b: _rounded((b - a).days / 30.4, 1), ("month of 30.4 days", "round", 1, 0)),
    "months of 30 days, cut down": (lambda a, b: f"{(b - a).days // 30}", ("month of 30 days", "floor", 0, 0)),
    "months to two decimals": (lambda a, b: _rounded((b - a).days / 30.44, 2), ("month of 30.44 days", "round", 2, 0)),
    "months by their numbers": (lambda a, b: f"{12 * (b.year - a.year) + b.month - a.month}", ("month number", "floor", 0, 0)),
    "whole years by the birthday": (lambda a, b: f"{_whole_years(a, b)}", ("year by the birthday", "floor", 0, 0)),
    "years to one decimal": (lambda a, b: _rounded((b - a).days / 365.25, 1), ("year of 365.25 days", "round", 1, 0)),
    "years by their numbers": (lambda a, b: f"{b.year - a.year}", ("year number", "floor", 0, 0)),
}


def _registry(way: str = "months of 30.4 days", rows: int = ROWS, seed: int = SEED) -> "dict[str, list[str]]":
    """An invented registry, a patient a row: the day of diagnosis (six years), the last contact (a death, or the day the
    registry closed: a third of them), a return of the disease between the two for one in five, the time followed, the
    size of the tumour (large ones followed for less), whether the patient died and a count that agrees with nothing."""
    draw = random.Random(seed)
    write = WRITTEN[way][0]
    out: "dict[str, list[str]]" = {name: [] for name in ("ref", "found", "returned", "seen_last", "followed", "size",
                                                         "died", "nodes")}
    for row in range(rows):
        first = draw.randrange(2200)
        size = max(3, round(draw.gauss(30, 9)))
        last = max(first + 1, min(CLOSED, first + round(draw.expovariate(1.0) * 42000 / size)))
        a, b = START + datetime.timedelta(first), START + datetime.timedelta(last)
        back = START + datetime.timedelta(draw.randint(first, last)) if draw.random() < 0.2 else None
        for name, cell in zip(out, (f"R{100000 + row}", f"{a}", f"{back}" if back else "", f"{b}", write(a, b), f"{size}",
                                    "Yes" if last < CLOSED else "No", f"{draw.randrange(9)}")):
            out[name] += [cell]
    return out


def _zone_of(columns: "dict[str, list[str]]") -> "tuple[dict[str, object], list[dict[str, object]]]":
    """The dates zone of a table and its stored durations, as the profile step builds them."""
    gathered = inside_dates.census("", {}, ("ref",))
    for name in columns:
        inside_dates.take_column(gathered, name, columns[name])
    zone = inside_dates.zone_of(gathered)
    at = inside_dates.tie_rows(len(columns["ref"]))
    kinds = {name: "label" if set(columns[name]) <= {"Yes", "No"} else "number" for name in columns}
    sources = [inside_dates.TieSource(name, kinds[name], inside_dates.tie_held(columns[name], at, kinds[name]), [], [], k)
               for k, name in enumerate(columns) if name != "ref" and name not in gathered.days_of]
    rules = inside_dates.durations_of(zone, gathered, at, sources)
    if rules:
        zone["durations"] = rules
    return zone, rules


def _apart(columns: "dict[str, list[str]]", seed: int = 7) -> "dict[str, list[str]]":
    """The table with each date column dealt at random against the rest, the dates of a row kept in their order: a twin
    that kept nothing of the rule."""
    draw = random.Random(seed)
    out = dict(columns)
    order = list(range(len(columns["ref"])))
    draw.shuffle(order)
    dates = [name for name in columns if [cell for cell in columns[name] if cell[4:5] == "-"]]
    for name in dates:
        out[name] = [columns[name][row] for row in order]
    return out


def _agree(columns: "dict[str, list[str]]", way: str, first: str = "found", second: str = "seen_last",
           number: str = "followed") -> float:
    """The share of rows whose number is the one their two dates write."""
    write = WRITTEN[way][0]
    read = [(datetime.date.fromisoformat(a), datetime.date.fromisoformat(b), cell)
            for a, b, cell in zip(columns[first], columns[second], columns[number]) if a and b and cell]
    return sum(write(a, b) == cell for a, b, cell in read) / len(read)


def _held(zone: "dict[str, object]", twin: "dict[str, list[str]]", alone: bool = True, seed: int = 0) -> "dict[str, list[str]]":
    wanted = {name: twin[name] for name in inside_dates.duration_columns(zone) + inside_dates.duration_words(zone)}
    return {**twin, **inside_dates.durations_held(zone, wanted, len(twin["ref"]), seed, alone=alone)}


@pytest.mark.parametrize("way", list(WRITTEN))
def test_each_way_of_counting_weeks_months_and_years_is_found_and_held(way: str) -> None:
    """The unit, the rounding, the decimals and the one it adds are read off the table, and on a twin whose dates know
    nothing of the number 97 rows in 100 hold it (1 in 10 or fewer before), the numbers as they were drawn but where
    their second decimal falls between two days.

    MUTANTS: `LONG_DURATIONS` off (version 0.1.0) -- no rule is found; the family's units tried in the wrong order, or a
    tie given to the later one -- another unit's name."""
    real = _registry(way)
    zone, rules = _zone_of(real)
    unit, mode, places, offset = WRITTEN[way][1]
    assert [(rule["column"], rule["unit"], rule["mode"], rule["places"], rule["offset"]) for rule in rules] == [
        ("followed", unit, mode, places, offset)]
    assert _agree(real, way) == 1.0 and rules[0]["share"] == inside_dates.PER
    before = _apart(real)
    twin = _held(zone, before)
    assert _agree(before, way) < 0.35 and _agree(twin, way) >= 0.97, (_agree(before, way), _agree(twin, way))
    moved = max(abs(float(a) - float(b)) for a, b in zip(twin["followed"], before["followed"]))
    assert moved <= (0.02 if places == 2 else 0.0)


def test_the_first_dates_stay_the_same_days_and_every_order_holds() -> None:
    """A patient diagnosed late with a long follow-up trades the day of diagnosis with another: the days of diagnosis are
    the same ones as before, each date stands in its column's months, a return of the disease between the two others, and
    the size keeps its bond with the time followed.

    MUTANTS: `_long_dealt` left out -- one row in five keeps two dates that disagree; the dates between left where they
    stood -- one row in fifty keeps them."""
    real = _registry()
    zone, _rules = _zone_of(real)
    before = _apart(real)
    twin = _held(zone, before)
    assert _agree(twin, "months of 30.4 days") >= 0.97
    assert sorted(twin["found"]) == sorted(before["found"]) and twin["followed"] == before["followed"]
    assert twin["size"] == before["size"] and twin["returned"].count("") == before["returned"].count("")
    for first, back, last in zip(twin["found"], twin["returned"], twin["seen_last"]):
        assert first <= last and (not back or first <= back <= last)
    assert min(twin["seen_last"]) >= min(real["seen_last"])[:7] and max(twin["seen_last"])[:7] <= max(real["seen_last"])[:7]
    # ...a table where a patient has several rows keeps every row's first date where it stands.
    kept = _held(zone, before, alone=False)
    assert kept["found"] == before["found"] and 0.6 < _agree(kept, "months of 30.4 days") < 0.95


def _bond(columns: "dict[str, list[str]]") -> "tuple[float, float, float]":
    """The share of rows last seen in the registry's last month, the dead among them, and how many times as many died a
    month followed among the patients found in its last two years as among those of its first two."""
    last = [cell[:7] == "2022-12" for cell in columns["seen_last"]]
    dead = [cell == "Yes" for cell in columns["died"]]
    rate = []
    for years in (("2015", "2016"), ("2019", "2020")):
        of = [row for row in range(len(last)) if columns["found"][row][:4] in years]
        rate += [sum(dead[row] for row in of) / sum(float(columns["followed"][row]) for row in of)]
    return sum(last) / len(last), sum(a and b for a, b in zip(last, dead)) / max(1, sum(last)), rate[1] / rate[0]


def test_the_living_are_last_seen_when_the_registry_closes_and_survival_does_not_change_with_the_years() -> None:
    """The column that says who was still followed when the registry closed is found (whether the patient died), and the
    days of diagnosis are dealt so that the last contacts fall over the months as they do in the real table for the dead
    and for the living: the share last seen in the last month within three in a hundred of the real one, hardly a dead
    patient among them, and as many dead a month followed among those found late as among those found early, within a
    third.

    MUTANTS: `_long_dealt` left out, or `ends` without its column -- four times as many dead a month in the last years
    as in the first; `ends` left out -- a third of those last seen in the last month are dead."""
    real = _registry(rows=8000)
    zone, rules = _zone_of(real)
    ends = typing.cast("dict[str, object]", rules[0]["ends"])
    assert ends["column"] == "died" and [pair[0] for pair in typing.cast("list[list[object]]", ends["words"])] == ["No", "Yes"]
    twin = _held(zone, _apart(real))
    asked, found = _bond(real), _bond(twin)
    assert _agree(twin, "months of 30.4 days") >= 0.97
    assert abs(found[0] - asked[0]) <= 0.03 and found[1] <= asked[1] + 0.05, (asked, found)
    assert 0.67 <= found[2] / asked[2] <= 1.5, (asked, found)


def test_a_date_another_column_is_read_off_is_left_where_its_row_has_it() -> None:
    """The year of diagnosis stands in a column of its own: the days of diagnosis are not dealt between the rows, so that the
    two do not part, and no rule is kept. The column of the dead, read off the last contact, goes with its date and stops
    nothing.

    MUTANT: `_tells` answering False -- the rule is found, and the year beside a date is another row's."""
    real = _registry()
    assert _zone_of(real)[1]
    real["year_found"] = [day[:4] for day in real["found"]]
    assert _zone_of(real)[1] == []


def _ages(rows: int = ROWS, seed: int = 5) -> "dict[str, list[str]]":
    """An invented registry with a birth, the diagnosis and the age between them, one in thirty aged 90 or more."""
    draw = random.Random(seed)
    out: "dict[str, list[str]]" = {name: [] for name in ("ref", "born", "found", "age", "size")}
    for row in range(rows):
        found = START + datetime.timedelta(draw.randrange(2200))
        age = draw.randint(90, 97) if draw.random() < 0.03 else min(89, max(20, round(draw.gauss(63, 12))))
        born = found - datetime.timedelta(math.floor(age * 365.25) + draw.randrange(1, 365))
        for name, cell in zip(out, (f"R{100000 + row}", f"{born}", f"{found}", f"{_whole_years(born, found)}",
                                    f"{round(age / 3 + draw.gauss(10, 4))}")):
            out[name] += [cell]
    return out


def test_an_age_beside_a_birth_places_the_birth_and_no_age_of_ninety_does() -> None:
    """Six years of diagnoses leave no room for ages of twenty to ninety, so the birth is the date the age places: its own
    month and day, in the year that gives the age. The ages and the diagnoses stay, and the birth of a row that writes 90
    or more stays where it was drawn: nothing is moved to show such an age.

    MUTANTS: the later date moved whatever its room -- 3 rows in 100 hold their age; `LONG_DAYS_MOST` left out -- the
    births of those of 90 and more are placed by their ages."""
    real = _ages()
    zone, rules = _zone_of(real)
    assert [(rule["column"], rule["unit"]) for rule in rules] == [("age", "year by the birthday")]
    before = _apart(real)
    draw = random.Random(3)
    draw.shuffle(before["born"])
    twin = _held(zone, before)
    assert twin["found"] == before["found"] and twin["age"] == before["age"]
    young = [row for row in range(ROWS) if int(before["age"][row]) < 90]
    part = {name: [twin[name][row] for row in young] for name in twin}
    assert _agree(part, "whole years by the birthday", "born", "found", "age") >= 0.97
    assert [twin["born"][row] for row in range(ROWS) if int(before["age"][row]) >= 90] == [
        before["born"][row] for row in range(ROWS) if int(before["age"][row]) >= 90]
    births = [(datetime.date.fromisoformat(a), datetime.date.fromisoformat(b)) for a, b in zip(twin["born"], before["born"])]
    assert sum((now.month, now.day) == (drawn.month, drawn.day) for now, drawn in births) >= 0.98 * ROWS


def _on_weekdays(moves: str, way: str, seed: int = 21) -> "dict[str, list[str]]":
    """An invented table of operations and last contacts with the time between them. `moves` "operation": the operations
    Monday to Friday over six years, every last contact in the registry's last month. "contact": the operations on any
    day, the last contacts Monday to Friday over the years after them; "seldom": three in ten of those due on a weekend
    held on it."""
    draw = random.Random(seed)
    out: "dict[str, list[str]]" = {name: [] for name in ("ref", "found", "seen_last", "followed")}
    for row in range(ROWS):
        a = START + datetime.timedelta(draw.randrange(2200))
        b = START + datetime.timedelta(CLOSED - draw.randrange(28)) if moves == "operation" else a + datetime.timedelta(
            draw.randrange(20, 1500))
        weekly = a if moves == "operation" else b
        stays = weekly.weekday() < 5 or (moves == "seldom" and draw.random() < 0.3)
        weekly += datetime.timedelta(0 if stays else 7 - weekly.weekday())
        a, b = (weekly, b) if moves == "operation" else (a, weekly)
        for name, cell in zip(out, (f"R{100000 + row}", f"{a}", f"{b}", WRITTEN[way][0](a, b))):
            out[name] += [cell]
    return out


@pytest.mark.parametrize("moves, way", [("operation", "whole years by the birthday"), ("operation", "months of 30.4 days"),
                                        ("contact", "months of 30.4 days"), ("seldom", "months of 30.4 days")])
def test_a_date_that_follows_the_week_is_brought_to_no_day_off(moves: str, way: str) -> None:
    """Operations from Monday to Friday whose last contacts all stand in one month: the operation is the date the time
    followed places, over a stretch of a year for whole years, of three days for months to one decimal. A last contact
    from Monday to Friday, the date the months place. None of them falls on a Saturday or a Sunday, those held there now
    and then as often as before, and the number says what the two dates say.

    MUTANT: `_week_held` answering () -- 1,146 of 3,988 operations moved on a day off, real none."""
    real = _on_weekdays(moves, way)
    zone, rules = _zone_of(real)
    assert [rule["column"] for rule in rules] == ["followed"]
    before = _apart(real)
    draw = random.Random(4)
    draw.shuffle(before["followed"])
    twin = _held(zone, before)
    weekly = "found" if moves == "operation" else "seen_last"
    off = [sum(datetime.date.fromisoformat(cell).weekday() > 4 for cell in table[weekly]) for table in (before, twin)]
    moved = sum(a != b for a, b in zip(before[weekly], twin[weekly]))
    assert abs(off[1] - off[0]) <= (0.03 * ROWS if moves == "seldom" else 0) and moved > 0.5 * ROWS, (off, moved)
    assert moves == "seldom" or off[0] == 0
    assert _agree(twin, way) >= 0.95, _agree(twin, way)


@pytest.mark.parametrize("alone", [True, False])
def test_a_schedule_of_two_weekdays_keeps_them(alone: bool) -> None:
    """Visits on Mondays and Wednesdays alone, the first and the last with the months between them, and an operation on a
    Tuesday between the two on every second row. Placed by the months, no visit and no operation falls on another
    weekday, whether or not the rows may trade their dates; where they may, the months agree on 95 rows in 100.

    MUTANT: `_week_held` asking only the two rarest weekdays against the middle one (0.1.1 before the outside reading) --
    seven visits in ten land on a weekday the table never has."""
    draw = random.Random(33)
    real: "dict[str, list[str]]" = {name: [] for name in ("ref", "found", "operated", "seen_last", "followed")}
    monday = START + datetime.timedelta(7 - START.weekday())
    for row in range(ROWS):
        a = monday + datetime.timedelta(7 * draw.randrange(300) + draw.choice((0, 2)))
        b = a + datetime.timedelta(7 * draw.randrange(3, 200))
        between = monday + datetime.timedelta(7 * draw.randrange((a - monday).days // 7 + 1, (b - monday).days // 7) + 1)
        for name, cell in zip(real, (f"R{100000 + row}", f"{a}", f"{between}" if row % 2 else "", f"{b}", WRITTEN["months of 30.4 days"][0](a, b))):
            real[name] += [cell]
    zone, rules = _zone_of(real)
    assert [rule["column"] for rule in rules] == ["followed"]
    before = dict(real, followed=list(real["followed"]))
    draw.shuffle(before["followed"])
    twin = _held(zone, before, alone)
    for name in ("found", "operated", "seen_last"):
        held = {datetime.date.fromisoformat(cell).weekday() for cell in real[name] if cell}
        off = sum(datetime.date.fromisoformat(cell).weekday() not in held for cell in twin[name] if cell)
        assert off == 0, (name, off)
    assert sum(a != b for a, b in zip(before["seen_last"], twin["seen_last"])) > 0.4 * ROWS
    assert _agree(twin, "months of 30.4 days") >= (0.95 if alone else 0.5), _agree(twin, "months of 30.4 days")


@pytest.mark.parametrize("days", [(0, 1, 2, 3, 4), (0, 2)])
def test_a_patient_s_visits_keep_their_weekdays_and_the_months_between_them(days: "tuple[int, ...]") -> None:
    """Visits on Mondays to Fridays, or on Mondays and Wednesdays, three to eight weeks apart, the months between the two
    to two decimals, and patients of several rows, whose dates are never traded. One row in four or more draws months that
    end on a day off: it takes the nearest day the clinic is open and the months of that day, at most three days from the
    drawn and never fewer or more than the table holds. 98 rows in 100 agree, and no visit falls on a day off.

    MUTANTS: `_long_beside` giving nothing -- one row in four keeps months its dates do not say; the ends of the column
    not asked -- 1.97 months are written where the most is 1.94."""
    draw = random.Random(35)
    real: "dict[str, list[str]]" = {name: [] for name in ("ref", "found", "seen_last", "followed")}
    monday = START + datetime.timedelta(7 - START.weekday())
    while len(real["ref"]) < ROWS:
        a = monday + datetime.timedelta(7 * draw.randrange(300) + draw.choice(days))
        b = a + datetime.timedelta(draw.randrange(20, 60))
        if b.weekday() in days:
            for name, cell in zip(real, (f"R{100000 + len(real['ref']) // 4}", f"{a}", f"{b}", WRITTEN["months to two decimals"][0](a, b))):
                real[name] += [cell]
    zone, rules = _zone_of(real)
    assert [rule["column"] for rule in rules] == ["followed"]
    before = dict(real, followed=list(real["followed"]))
    draw.shuffle(before["followed"])
    twin = _held(zone, before, alone=False)
    for name in ("found", "seen_last"):
        off = sum(datetime.date.fromisoformat(cell).weekday() not in days for cell in twin[name])
        assert off == 0, (name, off)
    assert _agree(twin, "months to two decimals") >= 0.98, _agree(twin, "months to two decimals")
    drawn, held = [[float(cell) for cell in columns["followed"]] for columns in (before, twin)]
    assert min(held) >= min(drawn) and max(held) <= max(drawn), (min(held), max(held))
    changed = [abs(a - b) for a, b in zip(drawn, held) if a != b]
    assert len(changed) > 0.2 * ROWS and max(changed) < 0.12, (len(changed), max(changed))


@pytest.mark.parametrize("alone", [True, False])
def test_a_number_no_day_gives_changes_with_its_date_or_not_at_all(alone: bool) -> None:
    """Weeks to two decimals between two dates seven to nine days apart; every hundredth row says 0.03 and every twentieth
    9.05, which no whole day gives. 9.05 is written 9.00, 63 days, where the later date can stand 63 days on; where it
    cannot, both stay. 0.03 stays, for the nearest number, nought, is less than any the table holds.

    MUTANTS: `_long_nearest` taken wherever it stands -- noughts in a column whose least number is 0.03; the number
    written before its date has a place -- 9.00 beside dates eight days apart."""
    draw = random.Random(34)

    def write(a: datetime.date, b: datetime.date) -> str:
        return _rounded((b - a).days / 7, 2)

    real: "dict[str, list[str]]" = {name: [] for name in ("ref", "found", "seen_last", "followed")}
    for row in range(ROWS):
        a = START + datetime.timedelta(row % 700)
        b = a + datetime.timedelta(draw.randint(7, 9))
        said = "0.03" if row % 100 == 0 else "9.05" if row % 20 == 1 else write(a, b)
        for name, cell in zip(real, (f"R{100000 + row}", f"{a}", f"{b}", said)):
            real[name] += [cell]
    zone, rules = _zone_of(real)
    assert [(rule["column"], rule["unit"], rule["places"]) for rule in rules] == [("followed", "week", 2)]
    before = dict(real, followed=list(real["followed"]))
    draw.shuffle(before["followed"])
    twin = _held(zone, before, alone)
    now = [float(cell) for cell in twin["followed"]]
    assert min(now) == 0.03 and max(now) <= 9.05
    changed = [row for row in range(ROWS) if twin["followed"][row] != before["followed"][row]]
    assert len(changed) > 100 and {twin["followed"][row] for row in changed} == {"9.00"}
    wrong = sum(write(datetime.date.fromisoformat(twin["found"][row]), datetime.date.fromisoformat(twin["seen_last"][row]))
                != twin["followed"][row] for row in changed)
    assert wrong == 0, (wrong, len(changed))


def test_a_number_that_agrees_with_two_dates_by_accident_is_left() -> None:
    """The number of a visit a year apart, a count that is nearly always nought beside two dates of one year, a number of
    two values: none of them is the time between two dates, and the table keeps the zone it had.

    MUTANT: the share asked of the rows off the commonest number left out -- the count is taken for whole years."""
    draw = random.Random(11)
    columns: "dict[str, list[str]]" = {name: [] for name in ("ref", "asked", "seen", "refusals", "arm")}
    for row in range(ROWS):
        asked = START + datetime.timedelta(draw.randrange(900))
        seen = asked + datetime.timedelta(draw.randrange(300) if draw.random() < 0.9 else draw.randrange(1200))
        for name, cell in zip(columns, (f"R{100000 + row}", f"{asked}", f"{seen}",
                                        f"{draw.choice((1, 2, 3)) if draw.random() < 0.06 else 0}", f"{draw.randrange(2)}")):
            columns[name] += [cell]
    zone, rules = _zone_of(columns)
    assert rules == [] and "durations" not in zone


def test_a_share_of_ages_typed_wrong_stays_a_share() -> None:
    """Five ages in a hundred typed wrong: the rule is still the birthday, its share the real one, and the twin holds it on
    as many rows, not on more.

    MUTANT: the share not drawn a row -- every row of the twin holds the rule."""
    real = _ages()
    draw = random.Random(8)
    real["age"] = [f"{int(cell) + draw.choice((-10, 10))}" if draw.random() < 0.05 and int(cell) < 80 else cell
                   for cell in real["age"]]
    zone, rules = _zone_of(real)
    share = typing.cast(int, rules[0]["share"]) / inside_dates.PER
    assert rules[0]["unit"] == "year by the birthday" and 0.94 < share < 0.97
    before = _apart(real)
    twin = _held(zone, before)
    young = [row for row in range(ROWS) if int(before["age"][row]) < 90]
    part = {name: [twin[name][row] for row in young] for name in twin}
    assert abs(_agree(part, "whole years by the birthday", "born", "found", "age") - share) < 0.03


def test_a_table_without_such_a_number_keeps_its_zone_and_its_twin(monkeypatch: pytest.MonkeyPatch) -> None:
    """Days between the two dates are the short units' rule still, the same with this lane's reading on and off, and so
    are the twin's dates; and past the search's bound nothing is read at all.

    MUTANT: the long units read first -- days found as weeks to two decimals."""
    real = _registry()
    real["followed"] = [f"{(datetime.date.fromisoformat(b) - datetime.date.fromisoformat(a)).days}"
                        for a, b in zip(real["found"], real["seen_last"])]
    zone, rules = _zone_of(real)
    assert [rule["unit"] for rule in rules] == ["day"] and "basis" not in rules[0]
    twin = _held(zone, _apart(real))
    monkeypatch.setattr(inside_dates, "LONG_DURATIONS", False)
    assert _zone_of(real) == (zone, rules) and _held(zone, _apart(real)) == twin
    monkeypatch.setattr(inside_dates, "LONG_DURATIONS", True)
    monkeypatch.setattr(inside_dates, "DURATION_CANDIDATES_MOST", 10)
    assert _zone_of(_registry())[1] == []


def test_the_whole_way_a_registry_s_months_are_the_time_between_its_two_dates(tmp_path: pathlib.Path,
                                                                              monkeypatch: pytest.MonkeyPatch) -> None:
    """`synthtwin twin` on the registry, its private record written and read, every finishing step run: 97 rows in 100
    hold the months between their two dates, every order stands, and the size keeps its bond with the months.

    MUTANTS: `cli._durations_placed` left out, or `LONG_DURATIONS` off (version 0.1.0) -- 1 row in 100."""
    real = _registry(rows=2600)
    real = {"patient": real.pop("ref"), **real}
    made, zones = W._made(tmp_path / "run", monkeypatch, real, {name: "measurement" for name in ("followed", "size", "nodes")})
    twin = W._read(made)
    rules = typing.cast("dict[str, list[dict[str, object]]]", zones["dates"])["durations"]
    assert [(rule["column"], rule["unit"]) for rule in rules] == [("followed", "month of 30.4 days")]
    assert _agree(twin, "months of 30.4 days") >= 0.97, _agree(twin, "months of 30.4 days")
    for first, back, last in zip(twin["found"], twin["returned"], twin["seen_last"]):
        assert first <= last and (not back or first <= back <= last)
    short = [[float(size) for size, months in zip(table["size"], table["followed"]) if float(months) < 12]
             for table in (real, twin)]
    long = [[float(size) for size, months in zip(table["size"], table["followed"]) if float(months) > 48]
            for table in (real, twin)]
    apart = [sum(a) / len(a) - sum(b) / len(b) for a, b in zip(short, long)]
    assert abs(apart[0] - apart[1]) < 1.5, apart
    assert abs(_bond(real)[0] - _bond(twin)[0]) <= 0.06, (_bond(real), _bond(twin))
