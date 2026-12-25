"""The numbers that rise from one row of a patient to the next as the dates do (lane PACE, plan P4-D721).

A mother's age at each birth, the week of a study, the months since enrolment, an age beside a birth the description
keeps hidden: `inside_dates.paces_of` finds each number whose change from one row of a patient to another is the time
between their dates, `inside_dates.followers_of` the columns read off one (the age group off the age), and
`inside_dates.paces_written`, last of the steps that write a number, deals the column's own numbers again between the
rows so that a patient's rise with its dates, and the columns read off them after. The years since a patient's first
diagnosis are counted from that date, which is placed by one of the patient's own rows first.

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
from synthtwin import inside_dates, inside_relations

PATIENTS = 1500
SEED = 20261225
START = datetime.date(2016, 1, 1)


def _years(born: datetime.date, day: datetime.date) -> int:
    return day.year - born.year - ((day.month, day.day) < (born.month, born.day))


def _visits(patients: int = PATIENTS, seed: int = SEED, yearly: bool = False, oldest: int = 88) -> "dict[str, list[str]]":
    """An invented clinic: a patient's visits weeks to months apart (`yearly`: a year, give or take ten days), the age by
    a birthday no column shows, the week of the study since the first visit, the months since a day of enrolment before
    it to one decimal, the visit's number, a pressure that rises with the age, and a score with no order; one row in
    forty without an age, one in sixty without a date, and (but for `yearly`) one patient in ten seen twice on one day."""
    draw = random.Random(seed)
    names = ("patient", "seen", "age", "week", "months_in", "visit", "pressure", "score", "years_since", "first_found")
    out: "dict[str, list[str]]" = {name: [] for name in names}
    for person in range(patients):
        day = START + datetime.timedelta(draw.randrange(700))
        age = min(oldest, max(20, round(draw.gauss(60, 13))))
        born = day - datetime.timedelta(round(age * 365.25) + draw.randrange(1, 364))
        enrolled = day - datetime.timedelta(draw.randrange(200))
        found = day - datetime.timedelta(draw.randrange(200, 4000))
        first, twice = day, not yearly and draw.random() < 0.1
        for visit in range(1 + min(8, round(draw.expovariate(0.4)))):
            years = _years(born, day)
            cells = (f"P{10000 + person}", "" if draw.random() < 1 / 60 else f"{day}", "" if draw.random() < 1 / 40 else f"{years}",
                     f"{(day - first).days // 7}", f"{math.floor((day - enrolled).days / 30.44 * 10 + 0.5) / 10:.1f}",
                     f"{visit + 1}", f"{round(95 + 0.55 * years + draw.gauss(0, 9))}", f"{draw.randrange(40)}",
                     f"{math.floor((day - found).days / 365.25 * 10 + 0.5) / 10:.1f}", f"{found}")
            for name, cell in zip(names, cells):
                out[name] += [cell]
            if not (twice and visit == 0):
                day += datetime.timedelta(draw.randint(355, 375) if yearly else draw.randint(20, 260))
    return out


def _people(columns: "dict[str, list[str]]") -> "tuple[list[int], int]":
    number: "dict[str, int]" = {}
    for cell in columns["patient"]:
        number.setdefault(cell, len(number))
    return [number[cell] for cell in columns["patient"]], len(number)


def _zone_of(columns: "dict[str, list[str]]", dates: "tuple[str, ...]" = ("seen",),
             labels: "tuple[str, ...]" = ()) -> "dict[str, object]":
    """The dates zone of a table with the numbers that keep pace and the columns read off them, as the profile step builds
    it; ``labels`` names the columns of words."""
    gathered = inside_dates.census("patient", {}, ("patient",))
    for name in columns:
        inside_dates.take_column(gathered, name, columns[name])
    zone = inside_dates.zone_of(gathered)
    at = inside_dates.tie_rows(len(columns["patient"]))
    names = [name for name in columns if name != "patient" and name not in gathered.days_of]
    kind = {name: "label" if name in labels else "number" for name in names}
    sources = [inside_dates.TieSource(name, kind[name], inside_dates.tie_held(columns[name], at, kind[name]), [],
                                      sorted(set(columns[name])) if name in labels else [], k) for k, name in enumerate(names)]
    rules = inside_dates.durations_of(zone, gathered, at, sources)
    if rules:
        zone["durations"] = rules
    people, count = _people(columns)
    rows = inside_dates.pace_rows(people, count)
    paces = inside_dates.paces_of(gathered, [name for name in dates if name in gathered.days_of], [people[row] for row in rows], rows, [
        inside_dates.TieSource(name, "number", inside_dates.tie_held(columns[name], rows, "number"), [], [], k)
        for k, name in enumerate(names) if name not in labels])
    once = [name for name in names if inside_relations.never_twice(columns[name], people)]
    followers = inside_dates.followers_of(paces, [], sources, len(at), once)
    paces = inside_dates.paces_alone(paces, followers, sources, len(at))
    if paces:
        zone["paces"] = paces
        zone["followers"] = [rule for rule in followers if rule["by"] in [pace["column"] for pace in paces] and "once" not in rule]
    return zone


def _apart(columns: "dict[str, list[str]]", names: "tuple[str, ...]", seed: int = 3) -> "dict[str, list[str]]":
    """The table with each of some columns a little off on every row, as a twin draws a patient's rows alike and not in
    order: a row in two changes its cell with another of the patient's rows, one in ten with any row, so that every column
    keeps its cells."""
    draw = random.Random(seed)
    people, _count = _people(columns)
    rows_of: "dict[int, list[int]]" = {}
    for row, person in enumerate(people):
        rows_of.setdefault(person, []).append(row)
    out = dict(columns)
    for name in names:
        cells = list(columns[name])
        for row, person in enumerate(people):
            other = draw.choice(rows_of[person]) if draw.random() < 0.5 else draw.randrange(len(people)) if draw.random() < 0.1 else row
            if cells[row] and cells[other]:
                cells[row], cells[other] = cells[other], cells[row]
        out[name] = cells
    return out


def _written(zone: "dict[str, object]", twin: "dict[str, list[str]]", own: "tuple[str, ...]" = (),
             topped: "tuple[str, ...]" = (), seed: int = 0) -> "dict[str, list[str]]":
    people, count = _people(twin)
    order = typing.cast("list[str]", zone["order"])
    cells = {name: twin[name] for name in inside_dates.pace_columns(zone, own) + order}
    return {**twin, **inside_dates.paces_written(zone, own, cells, people, count, seed, topped)}


def _in_pace(columns: "dict[str, list[str]]", name: str, unit: float, step: float, least: float = 0.0) -> float:
    """The share of pairs of a patient's rows, each and the next by date, on which a number changes by the time between."""
    lines: "dict[str, list[tuple[int, float]]]" = {}
    for person, day, cell in zip(columns["patient"], columns["seen"], columns[name]):
        if day and cell:
            lines.setdefault(person, []).append((datetime.date.fromisoformat(day).toordinal(), float(cell)))
    read = [(b[1] - a[1], (b[0] - a[0]) / unit) for line in lines.values()
            for a, b in zip(sorted(line), sorted(line)[1:]) if (b[0] - a[0]) / unit >= least]
    return sum(abs(change - time) <= step + 1e-9 for change, time in read) / len(read)


def _quantiles(cells: "list[str]") -> "list[float]":
    values = sorted(float(cell) for cell in cells if cell)
    return [values[int(part * (len(values) - 1))] for part in (0.05, 0.25, 0.5, 0.75, 0.95)]


def test_the_numbers_that_rise_with_the_dates_are_found_and_no_other() -> None:
    """The age in years, the week of the study counted from the first visit, the months since a day before it: each with
    its unit and decimals, and the numbers the patients begin at, those seen once among them. The visit's number, the
    pressure and the score keep pace with nothing, and no column is read off another.

    MUTANT: `paces_of` answering [] (version 0.1.0)."""
    zone = _zone_of(_visits())
    rules = {typing.cast(str, rule["column"]): rule for rule in typing.cast("list[dict[str, object]]", zone["paces"])}
    found = {name: (rule["date"], rule["unit"], rule["places"], rule.get("fewest")) for name, rule in rules.items()}
    assert set(found) == {"age", "week", "months_in", "years_since"} and zone["followers"] == []
    assert found["age"] == ("seen", "year of 365.25 days", 0, None) and "begin" not in rules["age"]
    assert found["week"] == ("seen", "week", 0, 1) and set(typing.cast("list[float]", rules["week"]["begin"])) == {0.0}
    assert found["months_in"] in {("seen", unit, 1, 1) for unit in ("month of 30.4375 days", "month of 30.44 days")}
    begin = typing.cast("list[float]", rules["months_in"]["begin"])
    assert begin == sorted(begin) and len(begin) == inside_dates.PACE_BLOCKS and 0.0 < begin[0] < 1.0 and 5.5 < begin[-1] < 7.0


@pytest.mark.parametrize("visits, turn", [(20, 11), (60, 52)])
def test_a_number_that_rises_and_falls_late_in_a_course_keeps_no_pace(visits: int, turn: int, monkeypatch: pytest.MonkeyPatch) -> None:
    """A dose that rises as the days go for a patient's first twelve visits and falls as fast after: over the whole course it
    keeps no pace, and no cell of it changes. So does one that turns at the fifty-third of sixty visits, where so many rows
    are not all read. The day since the first visit beside it is found.

    MUTANT: `_pace_lasts` answering True (0.1.1 before the outside reading) -- the dose keeps pace, and none of its falls is
    left."""
    monkeypatch.setattr(inside_dates, "PACE_READ", 9000)
    draw = random.Random(31)
    real: "dict[str, list[str]]" = {"patient": [], "seen": [], "day": [], "dose": []}
    for person in range(300):
        first = START + datetime.timedelta(draw.randrange(600))
        for at in range(visits):
            dose = 30 + person % 30 + 3 * (at if at <= turn else 2 * turn - at)
            for name, cell in zip(real, (f"P{person}", f"{first + datetime.timedelta(3 * at)}", f"{3 * at}", f"{dose}")):
                real[name] += [cell]
    zone = _zone_of(real)
    dose = _written(zone, real)["dose"]
    assert sum(a != b for a, b in zip(real["dose"], dose)) == 0
    assert [rule["column"] for rule in typing.cast("list[dict[str, object]]", zone["paces"])] == ["day"]
    people, count = _people(real)
    read = inside_dates.pace_rows(people, count)
    assert len(read) == min(9000, len(people)) and visits - 1 in read and list(range(12)) == read[:12]


def test_a_visit_stamped_with_an_offset_is_dated_the_day_it_shows() -> None:
    """Twenty daily visits stamped two hours east of UTC, at midnight and at noon by turns: midnight there is the day before
    in UTC. The day of the course and the whole months since a first diagnosis agree with the days as they are written,
    and a table that is right already keeps every cell.

    MUTANT: `_offsets_shown` answering [] (0.1.1 before the outside reading) -- half the days of the course change."""
    draw = random.Random(32)
    real: "dict[str, list[str]]" = {"patient": [], "seen": [], "day": [], "months_since": [], "first_found": []}
    for person in range(400):
        first, start = START + datetime.timedelta(1000 + draw.randrange(600)), draw.randrange(200)
        found = first - datetime.timedelta(draw.randrange(40, 900))
        for at in range(20):
            day = first + datetime.timedelta(at)
            months = 12 * (day.year - found.year) + day.month - found.month - (day.day < found.day)
            for name, cell in zip(real, (f"P{person}", f"{day}T{12 * (at % 2):02d}:00:00+02:00", f"{start + at}", f"{months}", f"{found}")):
                real[name] += [cell]
    zone = _zone_of(real)
    assert [rule["column"] for rule in typing.cast("list[dict[str, object]]", zone["paces"])] == ["day"]
    assert [rule["column"] for rule in typing.cast("list[dict[str, object]]", zone["durations"])] == ["months_since"]
    twin = _written(zone, real, ("first_found",))
    changed = {name: sum(a != b for a, b in zip(real[name], twin[name])) for name in real}
    assert changed == {name: 0 for name in real}


def test_a_first_number_is_kept_as_the_mean_of_eleven_patients_or_more() -> None:
    """The months of the patients' first rows are kept as means of blocks of patients and never as one patient's: 25 patients
    give two means, of 12 and of 13 of them, and ten give none.

    MUTANT: `PACE_LEAST_PEOPLE` of 1 -- twenty numbers for 25 patients, most of them one patient's own."""
    draw = random.Random(2)
    for patients, blocks in ((25, 2), (10, 0)):
        firsts = [round(draw.random() * 3, 1) for _patient in range(patients)]
        values = [value for first in firsts for value in (first, first + 20.0, first + 40.0)]
        lines = [inside_dates._PaceLine((3 * at, 3 * at + 1, 3 * at + 2), (0, 600, 1200), True) for at in range(patients)]
        kept = inside_dates._pace_begin(lines, values, 2)
        ranked = sorted(firsts)
        means = [math.fsum(ranked[:12]) / 12, math.fsum(ranked[12:]) / 13]
        assert len(kept) == blocks and all(abs(a - b) < 1e-9 for a, b in zip(kept, means)), (kept, means)


def test_a_visit_s_number_at_yearly_visits_counts_visits_and_not_years() -> None:
    """Visits a year apart, give or take ten days: the visit's number rises by one a year as the age does, and is left; the
    age is found. A number that stays as it is (a stature) keeps no pace with visits exactly a year apart, though it is
    never further from it than one year.

    MUTANTS: `_counts_visits` answering False -- the visit's number is written from the dates; one whole step allowed in
    the place of less than one -- the stature is taken for an age."""
    real = _visits(yearly=True)
    zone = _zone_of(real)
    found = [rule["column"] for rule in typing.cast("list[dict[str, object]]", zone["paces"])]
    assert "age" in found and "visit" not in found and zone["followers"] == []
    twice: "dict[str, list[str]]" = {"patient": [], "seen": [], "stature": []}
    for person in range(400):
        for days in (0, 365):
            for name, cell in (("patient", f"P{person}"), ("seen", f"{START + datetime.timedelta(person % 300 + days)}"),
                               ("stature", f"{150 + person % 40}")):
                twice[name] += [cell]
    assert "paces" not in _zone_of(twice)


def _group(cell: str) -> str:
    return "" if not cell else "young" if int(cell) < 45 else "middle" if int(cell) < 60 else "old" if int(cell) < 75 else "oldest"


def test_the_columns_read_off_an_age_follow_it() -> None:
    """The year of the visit rises by the time too, but it is the date's own and no patient's. An age group and a yes for 65
    and over, each a column of its own, are found with the age, their words in its order, and stand beside it as they do
    in the real table once the ages are dealt, every word as often as it stood. A column read off the age out of its order
    (a word for every second ten years) cannot follow, so that age is left.

    MUTANTS: `_of_the_calendar` answering False -- the year is dealt too; `followers_of` answering [] -- the age is left with
    its group; `_followers_dealt` giving the cells back -- the group of the age that stood there before on two rows in ten;
    `paces_alone` answering all -- an age dealt past a word that cannot follow."""
    real = _visits()
    real["year"] = [day[:4] for day in real["seen"]]
    real["group"] = [_group(cell) for cell in real["age"]]
    real["over"] = ["" if not cell else "yes" if int(cell) >= 65 else "no" for cell in real["age"]]
    zone = _zone_of(real, labels=("group", "over"))
    assert "age" in [rule["column"] for rule in typing.cast("list[dict[str, object]]", zone["paces"])]
    assert "year" not in [rule["column"] for rule in typing.cast("list[dict[str, object]]", zone["paces"])]
    assert zone["followers"] == [{"column": "group", "by": "age", "words": ["young", "middle", "old", "oldest"]},
                            {"column": "over", "by": "age", "words": ["no", "yes"]}]
    before = _apart(real, ("age", "group", "over"))
    twin = _written(zone, before)
    assert _in_pace(twin, "age", 365.25, 1.0) >= 0.98
    for name in ("age", "group", "over"):
        assert sorted(twin[name]) == sorted(before[name]), name
    beside = [(cell, group) for cell, group in zip(twin["age"], twin["group"]) if cell]
    assert sum(_group(cell) == group for cell, group in beside) >= 0.98 * len(beside)
    assert sum(_group(cell) == group for cell, group in zip(before["age"], before["group"]) if cell) < 0.9 * len(beside)
    real["second"] = ["" if not cell else "yes" if int(cell) // 10 % 2 else "no" for cell in real["age"]]
    left = _zone_of(real, labels=("group", "over", "second"))
    assert "age" not in [rule["column"] for rule in typing.cast("list[dict[str, object]]", left["paces"])]
    assert "months_in" in [rule["column"] for rule in typing.cast("list[dict[str, object]]", left["paces"])]


def test_a_value_that_stands_once_a_patient_keeps_the_number_beside_it() -> None:
    """At yearly visits the visit's number stands in the order of the weeks and the months, in a trial of planned visits
    the visit's name in that of the study day: each stands once a patient, and dealt again it would stand twice in one.
    Those numbers are left as drawn, and the names and numbers of the visits with them.

    MUTANT: `once` not read in `followers_of` -- a visit's number twice in one patient of every six."""
    real = _visits(yearly=True)
    zone = _zone_of(real)
    found = [rule["column"] for rule in typing.cast("list[dict[str, object]]", zone["paces"])]
    assert "age" in found and "week" not in found and "months_in" not in found
    draw = random.Random(8)
    last: "dict[str, datetime.date]" = {}
    seen: "list[str]" = []
    for person, day in zip(real["patient"], real["seen"]):
        last[person] = last[person] + datetime.timedelta(draw.randint(200, 500)) if person in last else START
        seen += [f"{last[person]}" if day else ""]
    twin = {**_apart(real, ("age", "week", "months_in")), "seen": seen}
    written = _written(zone, twin)
    assert written["age"] != twin["age"] and all(written[name] == twin[name] for name in ("visit", "week", "months_in"))
    planned: "dict[str, list[str]]" = {"patient": [], "seen": [], "study_day": [], "visit": []}
    for person in range(600):
        begun = START + datetime.timedelta(draw.randrange(400))
        for name, planned_day in (("Baseline", 0), ("Week 2", 14), ("Week 4", 28), ("Week 12", 84))[:draw.randint(2, 4)]:
            days = planned_day + (draw.randint(-2, 2) if planned_day else 0)
            for column, cell in zip(planned, (f"P{person}", f"{begun + datetime.timedelta(days)}", f"{days}", name)):
                planned[column] += [cell]
    assert "paces" not in _zone_of(planned, labels=("visit",))
    del planned["visit"]
    assert [rule["column"] for rule in typing.cast("list[dict[str, object]]", _zone_of(planned)["paces"])] == ["study_day"]


def test_a_week_beside_the_day_of_the_study_says_what_the_day_says() -> None:
    """The day of the study and its week, both columns, both counted from the patient's first visit: each is written from
    the dates, so that the two say the same on 98 rows in 100 of a twin where they were drawn apart.

    MUTANT: a number counted from the first row taken for a follower -- the week in the order of the day, its own cells."""
    real = _visits()
    first: "dict[str, datetime.date]" = {}
    days: "list[str]" = []
    for person, day in zip(real["patient"], real["seen"]):
        begun = first.setdefault(person, datetime.date.fromisoformat(day)) if day else None
        days += [f"{(datetime.date.fromisoformat(day) - begun).days + 1}" if begun is not None else ""]
    real = {**{name: real[name] for name in ("patient", "seen", "age")}, "study_day": days,
            "study_week": [f"{(int(cell) - 1) // 7}" if cell else "" for cell in days]}
    zone = _zone_of(real)
    assert [rule["column"] for rule in typing.cast("list[dict[str, object]]", zone["paces"])] == ["age", "study_day", "study_week"]
    assert zone["followers"] == []
    before = _apart(_apart(real, ("study_day",)), ("study_week",), 5)
    before["seen"] = [f"{datetime.date.fromisoformat(day) + datetime.timedelta(row % 11)}" if day else ""
                      for row, day in enumerate(before["seen"])]
    twin = _written(zone, before)
    pairs = [(int(day), int(week)) for day, week in zip(twin["study_day"], twin["study_week"]) if day and week]
    assert sum((day - 1) // 7 == week for day, week in pairs) >= 0.98 * len(pairs)
    begun_at = [cell for cells in _by_patient(twin, "study_day").values() for cell in cells[:1] if cell]
    assert sum(cell == "1" for cell in begun_at) >= 0.97 * len(begun_at)


def test_ages_typed_wrong_on_some_rows_are_left_as_they_are() -> None:
    """One age in twenty typed wrong: the ages keep pace on nine pairs in ten, fewer than 98 in 100, and are left to the
    steps that drew them; the months beside them are found.

    MUTANT: `PACE_LEAST_SHARE` of 0.8 -- the wrong ages are written away."""
    real = _visits()
    draw = random.Random(4)
    real["age"] = [f"{draw.randint(20, 88)}" if cell and draw.random() < 0.05 else cell for cell in real["age"]]
    found = [rule["column"] for rule in typing.cast("list[dict[str, object]]", _zone_of(real)["paces"])]
    assert "months_in" in found and "age" not in found


def test_a_patient_s_numbers_rise_with_the_dates_and_the_column_keeps_its_numbers() -> None:
    """On a twin whose numbers go up and down inside a patient, the age, the week and the months rise by the time between
    the dates on 97 pairs in 100 or more. The age and the months are the column's own numbers, each as often as it stood,
    blank where they were blank; the week is counted from the patient's first visit, inside the column's ends, with as
    many noughts and as many different weeks as before. Two rows of one day write one age, but for the few that stand
    where one age ends; and the age keeps its bond with the pressure.

    MUTANTS: `paces_written` answering {} (version 0.1.0) -- the age in pace on 54 pairs in 100; `PACE_CARRY` of 0 and
    `PACE_MOVE` of 1 -- the months on 90."""
    real = _visits()
    zone = _zone_of(real)
    before = _apart(real, ("age", "week", "months_in"))
    twin = _written(zone, before)
    for name, unit, step in (("age", 365.25, 1.0), ("week", 7.0, 1.0), ("months_in", 30.44, 0.1)):
        assert _in_pace(before, name, unit, step) < 0.8, name
        assert _in_pace(twin, name, unit, step) >= 0.97, (name, _in_pace(twin, name, unit, step))
        assert [cell == "" for cell in twin[name]] == [cell == "" for cell in before[name]]
        assert name == "week" or sorted(twin[name]) == sorted(before[name]), name
    assert max(int(cell) for cell in twin["week"]) <= max(int(cell) for cell in before["week"])
    assert twin["week"].count("0") == before["week"].count("0") and len(set(twin["week"])) == len(set(before["week"]))
    assert max(abs(a - b) for a, b in zip(_quantiles(twin["week"]), _quantiles(before["week"]))) <= 2.0
    assert _bond(twin, "age", "pressure") >= _bond(before, "age", "pressure") - 0.01
    same: "dict[tuple[str, str], list[str]]" = {}
    for person, day, cell in zip(twin["patient"], twin["seen"], twin["age"]):
        if day and cell:
            same.setdefault((person, day), []).append(cell)
    twice = [cells for cells in same.values() if len(cells) > 1]
    assert len(twice) > 50 and sum(len(set(cells)) > 1 for cells in twice) <= 0.03 * len(twice)
    for name in before:
        assert name in ("age", "week", "months_in", "years_since") or twin[name] == before[name], name


def test_the_counts_of_a_number_written_from_the_dates_are_the_column_s() -> None:
    """A week the dates give two noughts too many and one different number too few: the two rows seen latest in their
    first week stand at one, the one of the highest number that several rows share a step above it. Two noughts too few:
    the two soonest rows stand at nought. The first row of a patient stays, and no row passes the end of the column.

    MUTANT: `_stepped` moving nothing -- three noughts and four numbers in the place of one and five."""
    ends = 0.0, 8.0, False
    values: "list[float | None]" = [0.0, 1.0, 1.0, 2.0, 7.0, 8.0, 7.0, None, 2.0]
    told = {0: (0.0, -1.0), 1: (0.0, 0.2), 2: (0.0, 0.9), 3: (2.0, 2.1), 4: (7.0, 7.2), 5: (7.0, 7.9), 6: (7.0, 7.4), 8: (2.0, 2.6)}
    cells = ["" if value is None else f"{value:.0f}" for value in values]
    assert inside_dates._numbers_written(told, values, cells, 0, ends) == ["0", "1", "1", "2", "7", "8", "7", "", "2"]
    noughts: "list[float | None]" = [0.0, 0.0, 0.0, 2.0, 7.0, 7.0, 7.0, None, 3.0]
    told = {**told, 1: (2.0, 2.4), 2: (3.0, 3.3)}
    assert inside_dates._numbers_written(told, noughts, cells, 0, ends) == ["0", "0", "3", "0", "7", "7", "7", "", "2"]


def test_a_patient_near_the_top_code_keeps_its_ages() -> None:
    """A column the description top-codes at 90: a patient who holds the code on one row, or whose ages would reach it, keeps
    every number as it was, and no number of the column passes under or over the code.

    MUTANT: `topped` not read -- patients of 89 are written 90."""
    real = _visits(oldest=97)
    real["age"] = [f"{min(90, int(cell))}" if cell else "" for cell in real["age"]]
    zone = _zone_of(real)
    before = _apart(real, ("age",))
    twin = _written(zone, before, topped=("age",))
    assert [cell == "90" for cell in twin["age"]] == [cell == "90" for cell in before["age"]]
    coded = {person for person, cell in zip(before["patient"], before["age"]) if cell == "90"}
    assert coded and all(a == b for person, a, b in zip(before["patient"], before["age"], twin["age"]) if person in coded)
    rest = {name: [cell for person, cell in zip(twin["patient"], twin[name]) if person not in coded] for name in twin}
    assert _in_pace(rest, "age", 365.25, 1.0) >= 0.97


def test_the_years_since_a_first_diagnosis_are_counted_from_it() -> None:
    """A date one a patient and the years since it on every row: the date is placed by one of the patient's own rows, one
    date a patient still, and the years of every row are the time from it.

    MUTANT: the date left where it was drawn -- the years of every row change with a date that knows nothing of them, and
    their middle half with it."""
    real = _visits()
    zone = _zone_of(real)
    rules = typing.cast("list[dict[str, object]]", zone["durations"])
    assert [(rule["column"], rule["start"], rule["end"]) for rule in rules] == [("years_since", "first_found", "seen")] or [
        (rule["column"], rule["end"], rule["start"]) for rule in rules] == [("years_since", "first_found", "seen")]
    before = _apart(real, ("years_since",))
    draw = random.Random(9)
    people = list(dict.fromkeys(real["patient"]))
    dates = dict(zip(real["patient"], real["first_found"]))
    dealt = [dates[person] for person in people]
    draw.shuffle(dealt)
    given = dict(zip(people, dealt))
    before["first_found"] = [given[person] for person in before["patient"]]
    twin = _written(zone, before, own=("first_found",))
    assert max(len(set(cells)) for cells in _by_patient(twin, "first_found").values()) == 1
    right = [abs((datetime.date.fromisoformat(day) - datetime.date.fromisoformat(found)).days / 365.25 - float(cell)) <= 0.0501
             for day, found, cell in zip(twin["seen"], twin["first_found"], twin["years_since"]) if day]
    assert sum(right) >= 0.97 * len(right), sum(right) / len(right)
    assert max(abs(a - b) for a, b in zip(_quantiles(twin["years_since"]), _quantiles(before["years_since"]))) <= 0.4


def test_a_first_visit_the_months_count_from_keeps_its_weekday() -> None:
    """A first visit held on Tuesdays alone, one a patient, and the months since it on every row. On a twin whose other visits
    know nothing of it the date is placed on a Tuesday, one a patient still, and the months of every row are the time from
    it.

    MUTANT: `_long_day` answering the first day of a stretch that holds no Tuesday -- half of the first visits on another
    weekday."""
    draw = random.Random(35)
    real: "dict[str, list[str]]" = {"patient": [], "seen": [], "months_in": [], "first_found": []}
    tuesday = START + datetime.timedelta((1 - START.weekday()) % 7)
    for person in range(600):
        found = tuesday + datetime.timedelta(7 * draw.randrange(150))
        day = found + datetime.timedelta(draw.randrange(10, 900))
        for _visit in range(draw.randint(2, 5)):
            months = f"{math.floor((day - found).days / 30.4 * 10 + 0.5) / 10:.1f}"
            for name, cell in zip(real, (f"P{person}", f"{day}", months, f"{found}")):
                real[name] += [cell]
            day += datetime.timedelta(draw.randint(20, 200))
    zone = _zone_of(real)
    assert [rule["column"] for rule in typing.cast("list[dict[str, object]]", zone["durations"])] == ["months_in"]
    dates = dict(zip(real["patient"], real["first_found"]))
    dealt = list(dates.values())
    draw.shuffle(dealt)
    given = dict(zip(dates, dealt))
    later = {person: datetime.timedelta(draw.randrange(30)) for person in dates}
    before = {**real, "first_found": [given[person] for person in real["patient"]],
              "seen": [f"{datetime.date.fromisoformat(day) + later[person]}" for day, person in zip(real["seen"], real["patient"])]}
    twin = _written(zone, before, own=("first_found",))
    assert max(len(set(cells)) for cells in _by_patient(twin, "first_found").values()) == 1
    assert {datetime.date.fromisoformat(cell).weekday() for cell in twin["first_found"]} == {1}
    assert sum(a != b for a, b in zip(before["first_found"], twin["first_found"])) > 0.5 * len(before["patient"])
    right = [abs((datetime.date.fromisoformat(day) - datetime.date.fromisoformat(found)).days / 30.4 - float(cell)) <= 0.0501
             for day, found, cell in zip(twin["seen"], twin["first_found"], twin["months_in"])]
    assert sum(right) >= 0.97 * len(right), sum(right) / len(right)
    assert max(abs(a - b) for a, b in zip(_quantiles(twin["months_in"]), _quantiles(before["months_in"]))) <= 0.4


def _bond(columns: "dict[str, list[str]]", one: str, other: str) -> float:
    """The correlation of two numbers of a row."""
    read = [(float(a), float(b)) for a, b in zip(columns[one], columns[other]) if a and b]
    a, b = sum(x for x, _y in read) / len(read), sum(y for _x, y in read) / len(read)
    return sum((x - a) * (y - b) for x, y in read) / math.sqrt(
        sum((x - a) ** 2 for x, _y in read) * sum((y - b) ** 2 for _x, y in read))


def _by_patient(columns: "dict[str, list[str]]", name: str) -> "dict[str, list[str]]":
    out: "dict[str, list[str]]" = {}
    for person, cell in zip(columns["patient"], columns[name]):
        out.setdefault(person, []).append(cell)
    return out


def test_a_zone_without_such_a_number_writes_nothing() -> None:
    """A record of version 0.1.0, or a table whose numbers keep pace with nothing: no column is written."""
    real = {name: cells for name, cells in _visits(400).items() if name in ("patient", "seen", "visit", "pressure", "score")}
    zone = _zone_of(real)
    assert "paces" not in zone and inside_dates.pace_columns(zone, ("seen",)) == []
    assert _written(zone, real) == real


def test_the_whole_way_an_age_rises_with_a_patient_s_visits(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """`synthtwin twin` on the clinic, its private record written and read, every finishing step run: from one visit of a
    patient to the next the age rises by the time between them, and so do the week and the months; the age group stands
    beside its age, and every column has the numbers it had.

    MUTANTS: `cli._paces_held` left out (version 0.1.0) -- 88 pairs in 100 of the ages, fewer of the others; the followers
    not kept in the record -- the group of the age that stood there before; the week dealt as the others are."""
    real = _visits(1100)
    del real["years_since"], real["first_found"]
    real["group"] = [_group(cell) for cell in real["age"]]
    made, zones = W._made(tmp_path / "run", monkeypatch, real,
                          {name: "measurement" for name in ("age", "week", "months_in", "pressure", "score", "visit")})
    twin = W._read(made)
    dates = typing.cast("dict[str, object]", zones["dates"])
    assert "paces" in dates and [rule["column"] for rule in typing.cast("list[dict[str, object]]", dates["followers"])] == ["group"]
    for name, unit, step, least in (("age", 365.25, 1.0, 0.98), ("week", 7.0, 1.0, 0.97), ("months_in", 30.44, 0.1, 0.9)):
        assert _in_pace(twin, name, unit, step) >= least, (name, _in_pace(twin, name, unit, step))
        assert _in_pace(twin, name, unit, 3 * step) >= 0.98, (name, _in_pace(twin, name, unit, 3 * step))
        assert max(abs(a - b) for a, b in zip(_quantiles(twin[name])[1:4], _quantiles(real[name])[1:4])) <= max(
            2.0, 0.15 * _quantiles(real[name])[3]), (name, _quantiles(twin[name]), _quantiles(real[name]))
        assert twin[name].count("0") == real[name].count("0"), name
    assert len(set(twin["week"])) == len(set(real["week"])) and len(set(twin["months_in"])) == len(set(real["months_in"]))
    beside = [(cell, group) for cell, group in zip(twin["age"], twin["group"]) if cell and group]
    assert sum(_group(cell) == group for cell, group in beside) >= 0.95 * len(beside), sum(
        _group(cell) == group for cell, group in beside) / len(beside)


def test_the_whole_way_the_planned_weeks_of_a_trial_stay_the_planned_ones(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A trial of fourteen planned visits, weeks 0 to 48, each up to two days late, with no name of a visit in the table: the
    week goes with the dates, and it is the plan's. The twin's dates do not keep the plan, so the weeks are left as they
    were drawn: every patient holds the first weeks of the plan, none twice, in the order of its visits.

    MUTANT: `whole_sequences` not read in `cli._inside_record_written` -- 382 of the 500 patients hold a week twice."""
    draw = random.Random(11)
    planned = [0, 1, 2, 4, 6, 8, 12, 16, 20, 24, 30, 36, 42, 48]
    real: "dict[str, list[str]]" = {"patient": [], "seen": [], "week": [], "score": []}
    for person in range(500):
        begun = START + datetime.timedelta(draw.randrange(400))
        for week in planned[:draw.randint(2, len(planned))]:
            day = begun + datetime.timedelta(7 * week + (draw.randint(0, 2) if week else 0))
            for column, cell in zip(real, (f"P{10000 + person}", f"{day}", f"{week}", f"{round(30 - 0.4 * week + draw.gauss(0, 5))}")):
                real[column] += [cell]
    made, zones = W._made(tmp_path / "run", monkeypatch, real, {name: "measurement" for name in ("week", "score")})
    twin = W._read(made)
    lines: "dict[str, list[tuple[str, int]]]" = {}
    for person_cell, seen, week_cell in zip(twin["patient"], twin["seen"], twin["week"]):
        lines.setdefault(person_cell, []).append((seen, int(week_cell)))
    weeks = [[week for _day, week in sorted(line)] for line in lines.values()]
    kept = sum(line == planned[:len(line)] for line in weeks)
    assert kept >= 0.99 * len(weeks), (kept, len(weeks))
    assert "paces" not in typing.cast("dict[str, object]", zones["dates"])
