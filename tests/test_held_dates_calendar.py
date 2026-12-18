"""Held date columns keep a usable calendar on the route that writes the inside record (lane DATES).

THE DEFECT (release 40d, the health data zoo at 20,000 rows on the shipped
route): a date column the description holds as record numbers -- a birth
date, a birth year, a case date written as an Excel day count or a day
count from 1840, a two-figure-year birth date -- was skipped by the inside
record's dates zone, so its twin kept the description's own twin: made-up
dates in years no date of the table takes (2028 to 2173, 9010 to 9999 for
a birth year) or blank cells. Every age computed on the twin was below
nought and every interval nonsense.

THE RULE (`inside_dates`, `HELD_DATES_ON_THE_CALENDAR`, `BIRTH_YEARS_KEPT`).
A held column of births keeps the real distribution of its YEARS alone,
counted in people, pooled into blocks each held by the floor, every year
that shows an age of 90 or more written as one cohort year; its month and
day are made up evenly over the year; each person takes one birth; a birth
never follows a date of its person the real table never puts before it;
a second spelling of the same birth writes the same day. Any other held
column of dates is read and written as every date column is (the real
weekday and clock, the day of the month made up), back in its own counts.

These cases check VALUES -- ages, intervals, years, persons -- not only that
the twin parses. The tables are invented here, drawn from their seeds.
"""

from __future__ import annotations

import datetime
import json
import random

import pytest

from synthtwin import inside_dates, parsing, taxonomy

PERSONS = 1500
VISITS = 3
REFERENCE = datetime.date(2024, 1, 1)
EXCEL_NOUGHT = datetime.date(1899, 12, 30)
CUT = taxonomy.year_cutoff(taxonomy.SAFE_HARBOR_REFERENCE_YEAR)


def _table(seed: int, persons: int = PERSONS) -> "dict[str, list[str]]":
    """Persons born 1925 to 2005, three visits each in 2019 to 2023, an Excel day count of each visit."""
    draw = random.Random(seed)
    out: "dict[str, list[str]]" = {"pid": [], "dob": [], "dob_us": [], "visit": [], "visit_serial": [], "age": []}
    for person in range(persons):
        born = datetime.date(1925, 1, 1) + datetime.timedelta(days=draw.randint(0, 29_200))
        for _visit in range(VISITS):
            seen = datetime.date(2019, 1, 1) + datetime.timedelta(days=draw.randint(0, 1800))
            while seen.weekday() >= 5:
                seen = seen + datetime.timedelta(days=1)
            out["pid"] += [f"P{person:05d}"]
            out["dob"] += [born.isoformat()]
            out["dob_us"] += [f"{born.month:02d}/{born.day:02d}/{born.year}"]
            out["visit"] += [seen.isoformat()]
            out["visit_serial"] += [f"{(seen - EXCEL_NOUGHT).days}"]
            out["age"] += [f"{_years(born, REFERENCE)}"]
    return out


def _years(born: datetime.date, at: datetime.date) -> int:
    return at.year - born.year - (1 if (at.month, at.day) < (born.month, born.day) else 0)


HELD = {"dob": inside_dates.Reading("text", "iso-date"), "dob_us": inside_dates.Reading("text", "month-first-date"),
        "visit_serial": inside_dates.Reading("count", "excel-1900")}


def _zone(table: "dict[str, list[str]]", held: "dict[str, inside_dates.Reading] | None" = None,
          floor: int = 11) -> "dict[str, object]":
    zone = inside_dates.build_zone(table, "pid", {"visit": "iso-date"}, ("pid", "dob", "dob_us", "visit_serial"),
                                   True, (), HELD if held is None else held, {}, floor)
    # The record is written and read back as JSON, as the inside record is.
    return json.loads(json.dumps(zone))


def _room(rows: int, form: str) -> "list[str]":
    """The description's own twin of a held birth column: made-up dates in years no date of the table takes."""
    out = []
    for row in range(rows):
        day = datetime.date(2030 + row % 70, 1 + row % 12, 1 + row % 28)
        out += [day.strftime(form)]
    return out


def _births(zone: "dict[str, object]", table: "dict[str, list[str]]", seed: int = 7,
            given: "dict[str, list[str]] | None" = None) -> "dict[str, list[str]]":
    """The twin's dates and births written as the generate step writes them, the persons as in ``table``."""
    rows = len(table["pid"])
    written = inside_dates.write_dates(zone, rows, table["pid"], seed=seed)
    births = inside_dates.births_begun(zone, rows, table["pid"], seed)
    rooms = given if given is not None else {"dob": _room(rows, "%Y-%m-%d"), "dob_us": _room(rows, "%m/%d/%Y")}
    out = dict(written)
    for name in inside_dates.birth_columns(zone):
        for other in inside_dates.birth_before(zone, name):
            inside_dates.birth_bound_by(births, name, other, out[other])
        out[name] = inside_dates.birth_written(births, name, rooms[name])
    return out


def _ks(first: "list[int]", second: "list[int]") -> float:
    one, two = sorted(first), sorted(second)
    i = j = 0
    best = 0.0
    while i < len(one) and j < len(two):
        if one[i] <= two[j]:
            i += 1
        else:
            j += 1
        best = max(best, abs(i / len(one) - j / len(two)))
    return best


@pytest.fixture(scope="module")
def real() -> "dict[str, list[str]]":
    return _table(20261205)


@pytest.fixture(scope="module")
def zone(real: "dict[str, list[str]]") -> "dict[str, object]":
    return _zone(real)


@pytest.fixture(scope="module")
def twin(zone: "dict[str, object]", real: "dict[str, list[str]]") -> "dict[str, list[str]]":
    return _births(zone, real)


# -- what the record keeps ------------------------------------------------------------------------------------------


def test_the_zone_keeps_a_births_years_alone_never_a_month_or_a_day(zone: "dict[str, object]",
                                                                      real: "dict[str, list[str]]") -> None:
    """The births part holds blocks of years, each at least the floor of people, the cohort at the cut first; no real
    birth's day, month or full date stands anywhere in it. Mutant: the floor ignored (every year its own block)."""
    births = zone["births"]
    assert isinstance(births, dict) and births["order"] == ["dob", "dob_us"]
    entry = births["columns"]["dob"]
    assert set(entry) == {"reading", "century", "rows", "present", "persons", "persons_all", "one_a_person", "cut",
                          "years", "before", "same_as", "spellings", "age"}
    blocks = entry["years"]
    assert all(people >= 11 for _first, _last, people in blocks)
    assert sum(people for _first, _last, people in blocks) == PERSONS
    assert blocks[0][0] == CUT and all(first >= CUT for first, _last, _people in blocks)
    text = json.dumps(births)
    for cell in set(real["dob"]) | set(real["dob_us"]):
        assert cell not in text
    assert entry["one_a_person"] is True and entry["before"] == ["visit", "visit_serial"]
    assert births["columns"]["dob_us"]["same_as"] == "dob"


def test_a_year_few_people_hold_is_pooled_with_its_neighbours() -> None:
    """Five people born in 1960 and twenty in 1961: 1960 never stands alone. Mutant: the floor ignored."""
    blocks = inside_dates._floored_years({1937: 30, 1960: 5, 1961: 20, 1990: 40}, 11)
    assert blocks == [[1937, 1937, 30], [1960, 1961, 25], [1990, 1990, 40]]
    assert inside_dates._floored_years({1950: 4, 1951: 3}, 11) == []
    assert inside_dates._floored_years({1950: 40, 1951: 3}, 11) == [[1950, 1951, 43]]


# -- what the twin writes: values, not only parsing ------------------------------------------------------------------


def test_no_twin_age_is_negative_and_the_ages_keep_their_distribution(twin: "dict[str, list[str]]",
                                                                        real: "dict[str, list[str]]") -> None:
    """Ages at 2024-01-01 from the twin's births, one a person: none below nought, none past the cohort's, and the
    distribution of the real ages below 85 within the two-sample Kolmogorov-Smirnov distance a fresh sample of as many
    persons passes 99 times in 100 (1.63 times the root of 2 over the persons). Mutant: the room's years kept."""
    real_ages = [_years(datetime.date.fromisoformat(cell), REFERENCE) for cell in real["dob"][::VISITS]]
    twin_ages = [_years(datetime.date.fromisoformat(cell), REFERENCE) for cell in twin["dob"][::VISITS]]
    assert min(twin_ages) >= 0
    assert max(twin_ages) <= REFERENCE.year - CUT
    young_real = [age for age in real_ages if age < REFERENCE.year - CUT - 1]
    young_twin = [age for age in twin_ages if age < REFERENCE.year - CUT - 1]
    assert _ks(young_real, young_twin) < 1.63 * (2 / PERSONS) ** 0.5
    assert abs(len(young_twin) - len(young_real)) <= 0.03 * len(real_ages)


def test_every_age_of_90_or_more_is_one_cohort_year(twin: "dict[str, list[str]]") -> None:
    """No twin birth falls before the cut year (1937 for a reference year of 2027), so no twin age shows 90 or more in
    the reference year; the cohort holds the persons the real table holds at or before it. Mutant: the cut dropped."""
    years = [int(cell[:4]) for cell in twin["dob"]]
    assert min(years) == CUT
    assert all(year >= CUT for year in years)


def test_each_person_takes_one_birth_on_every_row(twin: "dict[str, list[str]]", real: "dict[str, list[str]]") -> None:
    """A person's rows all write one birth, as every real person's do. Mutant: a birth drawn a row."""
    by_person: "dict[str, set[str]]" = {}
    for person, cell in zip(real["pid"], twin["dob"]):
        by_person.setdefault(person, set()).add(cell)
    assert all(len(cells) == 1 for cells in by_person.values())


def test_no_birth_follows_a_visit_of_its_person(twin: "dict[str, list[str]]", real: "dict[str, list[str]]") -> None:
    """Age at a visit is never below nought on any row. Mutant: the bound by the visits ignored."""
    for born, seen in zip(twin["dob"], twin["visit"]):
        assert born <= seen


def test_two_spellings_of_one_birth_write_one_day(twin: "dict[str, list[str]]") -> None:
    """`dob_us` writes the day `dob` writes on every row, in its own spelling. Mutant: `same_as` ignored."""
    for iso, us in zip(twin["dob"], twin["dob_us"]):
        assert datetime.datetime.strptime(us, "%m/%d/%Y").date() == datetime.date.fromisoformat(iso)


def test_a_birth_takes_its_month_and_day_evenly_over_the_year(twin: "dict[str, list[str]]") -> None:
    """The month of the twin's births spreads over the twelve months (each within 3 points of 1/12 of the persons):
    made up, nothing of the real months. Mutant: every birth on the first of January."""
    firsts: "dict[str, str]" = {}
    for person_row, cell in enumerate(twin["dob"]):
        firsts.setdefault(f"{person_row // VISITS}", cell)
    months = [int(cell[5:7]) for cell in firsts.values()]
    for month in range(1, 13):
        assert abs(months.count(month) / len(months) - 1 / 12) < 0.03


def test_the_births_are_a_function_of_the_seed(zone: "dict[str, object]", real: "dict[str, list[str]]") -> None:
    first = _births(zone, real, seed=7)
    assert _births(zone, real, seed=7)["dob"] == first["dob"]
    assert _births(zone, real, seed=8)["dob"] != first["dob"]


def test_a_cell_the_description_twin_does_not_date_is_written_back(zone: "dict[str, object]",
                                                                    real: "dict[str, list[str]]") -> None:
    """A placeholder and a blank of the description's twin stand where it wrote them."""
    rows = len(real["pid"])
    given = _room(rows, "%Y-%m-%d")
    given[0], given[1] = "pending", ""
    made = _births(zone, real, given={"dob": given, "dob_us": _room(rows, "%m/%d/%Y")})
    assert made["dob"][0] == "pending" and made["dob"][1] == ""
    assert all(made["dob"][row][:2] in ("19", "20") for row in range(2, rows))


# -- a held column of dates that is no birth: the calendar, back in its counts --------------------------------------


def test_a_held_excel_count_keeps_its_calendar_and_is_written_as_counts(zone: "dict[str, object]",
                                                                         twin: "dict[str, list[str]]",
                                                                         real: "dict[str, list[str]]") -> None:
    """The visits written as Excel day counts: read as every date column is, in their real years 2019 to 2024, on
    weekdays as every real one, written back as five figures, and -- as on every real row -- the very day the same
    row's ISO visit names (a chain of no gap). Mutant: `HELD_DATES_ON_THE_CALENDAR` off."""
    assert "visit_serial" in zone["order"] and zone["held_dates"] == ["visit_serial"]
    days = [EXCEL_NOUGHT + datetime.timedelta(days=int(cell)) for cell in twin["visit_serial"]]
    assert all(len(cell) == 5 and cell.isdigit() for cell in twin["visit_serial"])
    assert min(day.year for day in days) >= 2019 and max(day.year for day in days) <= 2024
    assert all(day.weekday() < 5 for day in days)
    for cell, iso in zip(twin["visit_serial"], twin["visit"]):
        assert EXCEL_NOUGHT + datetime.timedelta(days=int(cell)) == datetime.date.fromisoformat(iso)
    assert sorted({cell for cell in real["visit_serial"]}) != sorted({cell for cell in twin["visit_serial"]})


# -- two-figure years, a column of years, and the switches ----------------------------------------------------------


def test_a_two_figure_birth_is_read_in_its_window_and_pools_at_the_cut() -> None:
    """Births written `02/03/62` in the window 1900-1999: read as 1962 (not 2062), the twin's two figures in that window,
    every age of 90 or more at `37`. Mutant: the window ignored (no year before the cut pools)."""
    draw = random.Random(5)
    table: "dict[str, list[str]]" = {"pid": [], "dob_short": []}
    for person in range(2000):
        born = datetime.date(1925, 1, 1) + datetime.timedelta(days=draw.randint(0, 27_000))
        table["pid"] += [f"C{person}"]
        table["dob_short"] += [f"{born.day:02d}/{born.month:02d}/{born.year % 100:02d}"]
    held = {"dob_short": inside_dates.Reading("text", "two-digit-day-first-date")}
    zone = json.loads(json.dumps(inside_dates.build_zone(table, "", {}, ("pid", "dob_short"), True, (), held,
                                                         {"dob_short": 1900}, 11)))
    entry = zone["births"]["columns"]["dob_short"]
    assert entry["years"][0][0] == CUT and entry["century"] == 1900
    births = inside_dates.births_begun(zone, 2000, None, 3)
    made = inside_dates.birth_written(births, "dob_short", [""] * 2000)
    years = [1900 + int(cell[6:]) for cell in made]
    assert all(cell and len(cell) == 8 for cell in made)
    assert min(years) == CUT and max(years) <= 1999


def test_a_column_of_birth_years_keeps_its_real_years() -> None:
    """Four-figure birth years: the twin's years from the real ones, the cohort at the cut, never the room's 9010 to
    9999. Mutant: the year column skipped."""
    draw = random.Random(9)
    table = {"ref": [f"S{row}" for row in range(3000)],
             "birth_year": [f"{2024 - draw.randint(18, 104)}" for _row in range(3000)]}
    held = {"birth_year": inside_dates.Reading(inside_dates.YEAR_READING, inside_dates.YEAR_READING)}
    zone = json.loads(json.dumps(inside_dates.build_zone(table, "", {}, ("ref", "birth_year"), True, (), held, {}, 11)))
    births = inside_dates.births_begun(zone, 3000, None, 1)
    made = inside_dates.birth_written(births, "birth_year", [f"{9010 + row % 900}" for row in range(3000)])
    years = [int(cell) for cell in made]
    assert min(years) == CUT and max(years) <= 2006
    real_young = sorted(int(cell) for cell in table["birth_year"] if int(cell) > CUT + 1)
    twin_young = sorted(year for year in years if year > CUT + 1)
    assert _ks(real_young, twin_young) < 0.05


def test_the_names_that_say_births() -> None:
    for name in ("dob", "DOB", "dob_iso", "pat_birth_dt", "BirthDate", "date_of_birth", "DateOfBirth", "birth_day",
                 "pat_birth_dt", "yob"):
        assert inside_dates.names_births(name), name
    for name in ("visit_date", "admit_dt", "zip5", "dobbin_count", "reborn"):
        assert not inside_dates.names_births(name), name
    assert inside_dates.names_birth_years("birth_year") and inside_dates.names_birth_years("yob")
    assert not inside_dates.names_birth_years("birth_place") and not inside_dates.names_birth_years("dob")


def test_the_two_switches_each_restore_the_column_as_before(real: "dict[str, list[str]]",
                                                            monkeypatch: pytest.MonkeyPatch) -> None:
    """`BIRTH_YEARS_KEPT` off: no births part, the birth columns skipped as before; `HELD_DATES_ON_THE_CALENDAR` off: the
    held count skipped as before. Each alone leaves the other's columns as they are."""
    monkeypatch.setattr(inside_dates, "BIRTH_YEARS_KEPT", False)
    zone = _zone(real)
    assert "births" not in zone and zone["held_dates"] == ["visit_serial"]
    monkeypatch.setattr(inside_dates, "BIRTH_YEARS_KEPT", True)
    monkeypatch.setattr(inside_dates, "HELD_DATES_ON_THE_CALENDAR", False)
    zone = _zone(real)
    assert "held_dates" not in zone and "visit_serial" not in zone["order"] and zone["births"]["order"]
    monkeypatch.setattr(inside_dates, "BIRTH_YEARS_KEPT", False)
    both_off = _zone(real)
    plain = json.loads(json.dumps(inside_dates.build_zone(real, "pid", {"visit": "iso-date"},
                                                          ("pid", "dob", "dob_us", "visit_serial"), True)))
    assert both_off == plain


def test_a_birth_column_too_few_people_hold_is_left_as_before() -> None:
    """Ten persons' births: fewer than the floor in all, so no births part and the column keeps the description's
    twin."""
    table = _table(3, persons=10)
    zone = _zone(table)
    assert "births" not in zone
    assert parsing.DEFAULT_SMALL_CELL_FLOOR == 11


# -- the age its row writes ----------------------------------------------------------------------------------------


def test_a_birth_tied_to_its_age_column_gives_back_the_twins_own_age(zone: "dict[str, object]",
                                                                     real: "dict[str, list[str]]") -> None:
    """The real ages are counted at 2024-01-01 from the birth on every row, so the zone ties the birth to the age
    column; the twin's births then give back the twin's own ages (here the real ages dealt to other persons) on every
    row below the cohort, and the cohort for every age that shows 90 or more. Mutant: the tie dropped."""
    entry = zone["births"]["columns"]["dob"]
    assert entry["age"]["column"] == "age" and entry["age"]["year"] == REFERENCE.year
    rows = len(real["pid"])
    draw = random.Random(4)
    person_ages = [real["age"][row] for row in range(0, rows, VISITS)]
    draw.shuffle(person_ages)
    twin_ages = [person_ages[row // VISITS] for row in range(rows)]
    written = inside_dates.write_dates(zone, rows, real["pid"], seed=7)
    births = inside_dates.births_begun(zone, rows, real["pid"], 7)
    for other in inside_dates.birth_before(zone, "dob"):
        inside_dates.birth_bound_by(births, "dob", other, written[other])
    assert inside_dates.birth_age_inputs(zone, "dob") == ("age", "")
    inside_dates.birth_aged_by(births, "dob", twin_ages)
    made = inside_dates.birth_written(births, "dob", _room(rows, "%Y-%m-%d"))
    agree = 0
    young = 0
    for cell, age in zip(made, twin_ages):
        computed = _years(datetime.date.fromisoformat(cell), REFERENCE)
        if int(age) < REFERENCE.year - CUT - 1:
            young += 1
            agree += 1 if computed == int(age) else 0
        else:
            assert computed <= REFERENCE.year - CUT
    assert agree >= 0.99 * young


def test_a_birth_tied_to_the_age_at_its_visit() -> None:
    """Ages counted at each row's visit: the twin's birth gives back the twin's age at the twin's visit on every row of
    a person's first visit; a visit the twin writes as the placeholder day 1 January 1900 (no value) neither dates the
    age nor bounds the birth, which is then drawn from the years as any other. Mutants: the tie dropped; the
    placeholder read as the visit's day, for the age or for the bound."""
    draw = random.Random(11)
    table: "dict[str, list[str]]" = {"pid": [], "dob": [], "visit": [], "age_at_visit": []}
    for person in range(1200):
        born = datetime.date(1940, 1, 1) + datetime.timedelta(days=draw.randint(0, 25_000))
        seen = datetime.date(2019, 1, 1) + datetime.timedelta(days=draw.randint(0, 1800))
        table["pid"] += [f"V{person}"]
        table["dob"] += [born.isoformat()]
        table["visit"] += [seen.isoformat()]
        table["age_at_visit"] += [f"{_years(born, seen)}"]
    zone = json.loads(json.dumps(inside_dates.build_zone(
        table, "", {"visit": "iso-date"}, ("pid", "dob"), True, (), {"dob": HELD["dob"]}, {}, 11)))
    entry = zone["births"]["columns"]["dob"]
    assert entry["age"] == {"column": "age_at_visit", "event": "visit"}
    written = inside_dates.write_dates(zone, 1200, None, seed=2)
    ages = list(table["age_at_visit"])
    random.Random(3).shuffle(ages)
    visits = ["1900-01-01" if row % 10 == 0 else cell for row, cell in enumerate(written["visit"])]
    births = inside_dates.births_begun(zone, 1200, None, 2)
    for other in inside_dates.birth_before(zone, "dob"):
        inside_dates.birth_bound_by(births, "dob", other, visits if other == "visit" else written[other])
    inside_dates.birth_aged_by(births, "dob", ages, visits)
    made = inside_dates.birth_written(births, "dob", _room(1200, "%Y-%m-%d"))
    for cell, seen, age in zip(made, visits, ages):
        born = datetime.date.fromisoformat(cell)
        if seen == "1900-01-01":
            assert born.year > CUT
        elif born.year > CUT:
            assert _years(born, datetime.date.fromisoformat(seen)) == int(age)


# -- dates known to the month alone --------------------------------------------------------------------------------


def _registry(seed: int, rows: int = 4000) -> "list[str]":
    draw = random.Random(seed)
    cells = []
    for _row in range(rows):
        year, month, day = draw.randint(1995, 2023), draw.randint(1, 12), draw.randint(1, 28)
        known = draw.random()
        cells += [f"{year}" if known < 0.2 else f"{month:02d}/{year}" if known < 0.45 else
                  f"{year}-{month:02d}-{day:02d}"]
    return cells


def test_month_only_cells_are_written_in_their_layout_where_the_twin_wrote_stand_ins() -> None:
    """A registry's dates to the year, the month or the day: the stand-ins the description's twin wrote for the
    month-only cells become `MM/YYYY` dates of the real years, each different stand-in one date, and a reader of mixed
    formats parses every twin cell. Mutants: `MONTH_ONLY_DATES_KEPT` off; each stand-in row drawn alone."""
    cells = _registry(21)
    zone = json.loads(json.dumps(inside_dates.build_zone({"dx": cells}, "", {}, (), True, (), {}, {}, 11)))
    assert "dx" not in zone["order"]
    census = inside_dates.census("", {}, (), True, (), {}, {}, 11, ("dx",))
    inside_dates.take_column(census, "dx", cells)
    zone = json.loads(json.dumps(inside_dates.zone_of(census)))
    assert inside_dates.partial_columns(zone) == ("dx",)
    entry = zone["partial"]["dx"]
    months_only = [cell for cell in cells if "/" in cell]
    assert entry["count"] == len(months_only)
    for cell in set(months_only):
        assert cell not in json.dumps(entry)
    twin = [cell if "/" not in cell else f"text-{len(cell) + row % 400}" for row, cell in enumerate(cells)]
    stand_ins = [row for row, cell in enumerate(twin) if cell[:5] == "text-"]
    made = inside_dates.partial_written(zone, "dx", twin, stand_ins, seed=5)
    assert made is not None
    for row in range(len(cells)):
        if row not in stand_ins:
            assert made[row] == twin[row]
    written = [made[row] for row in stand_ins]
    assert all(len(cell) == 7 and cell[2] == "/" and 1 <= int(cell[:2]) <= 12 and 1995 <= int(cell[3:]) <= 2023
               for cell in written)
    by_stand_in: "dict[str, set[str]]" = {}
    for row in stand_ins:
        by_stand_in.setdefault(twin[row], set()).add(made[row])
    assert all(len(values) == 1 for values in by_stand_in.values())
    pandas = pytest.importorskip("pandas")
    pandas.to_datetime(pandas.Series(made), format="mixed")


def test_a_birth_never_follows_a_visit_of_its_person_where_births_and_visits_overlap() -> None:
    """Children seen from birth on: births of 2015 to 2022, each person's visits within 400 days after the birth, so
    the years of births and visits overlap. No twin birth follows a visit of its person (no age below nought), and a
    birth the bound moved keeps a year the real births take. Mutant: the bound by the visits ignored."""
    draw = random.Random(17)
    table: "dict[str, list[str]]" = {"pid": [], "dob": [], "visit": []}
    for person in range(1500):
        born = datetime.date(2015, 1, 1) + datetime.timedelta(days=draw.randint(0, 2900))
        for _visit in range(VISITS):
            table["pid"] += [f"K{person}"]
            table["dob"] += [born.isoformat()]
            table["visit"] += [(born + datetime.timedelta(days=draw.randint(0, 400))).isoformat()]
    zone = json.loads(json.dumps(inside_dates.build_zone(
        table, "pid", {"visit": "iso-date"}, ("pid", "dob"), True, (), {"dob": HELD["dob"]}, {}, 11)))
    assert zone["births"]["columns"]["dob"]["before"] == ["visit"]
    made = _births(zone, table, seed=4, given={"dob": _room(len(table["pid"]), "%Y-%m-%d")})
    assert all(born <= seen for born, seen in zip(made["dob"], made["visit"]))
    assert min(int(cell[:4]) for cell in made["dob"]) >= 2015


def test_a_held_column_of_text_dates_that_is_no_birth_is_read_as_every_date_column(real: "dict[str, list[str]]") -> None:
    """A held column of ISO visit dates, named as no birth and with no year that shows an age of 90 or more, joins the
    zone's date columns (its calendar, its chain to the visit it copies) and is named a held date. Mutant:
    `HELD_DATES_ON_THE_CALENDAR` off."""
    table = dict(real)
    table["seen_again"] = list(real["visit"])
    held = dict(HELD)
    held["seen_again"] = inside_dates.Reading("text", "iso-date")
    zone = json.loads(json.dumps(inside_dates.build_zone(
        table, "pid", {"visit": "iso-date"}, ("pid", "dob", "dob_us", "visit_serial", "seen_again"), True, (), held,
        {}, 11)))
    assert zone["held_dates"] == ["visit_serial", "seen_again"]
    assert "seen_again" in zone["order"] and "seen_again" not in zone["births"]["columns"]
    made = inside_dates.write_dates(zone, len(table["pid"]), table["pid"], seed=3)
    assert made["seen_again"] == made["visit"]


# -- a birth tied to the other columns of its row --------------------------------------------------------------------


def test_a_birth_keeps_how_the_other_columns_of_its_row_place_its_year() -> None:
    """Persons born before 1960 are mostly in ward A and in ward B otherwise, and their weight falls with their year: the
    zone ties the birth's year to the ward and the weight (the chains' tie, read on the year), and the twin's births,
    dealt again among the twin's persons by the score of their own ward and weight, keep the older persons in ward A
    and the heavier. Mutant: `BIRTH_TIED` off (the births drawn apart: the ward's years the same)."""
    draw = random.Random(31)
    rows = 4000
    table: "dict[str, list[str]]" = {"pid": [], "dob": [], "ward": [], "weight": []}
    for person in range(rows):
        born = datetime.date(1935, 1, 1) + datetime.timedelta(days=draw.randint(0, 25_000))
        older = born.year < 1960
        table["pid"] += [f"W{person}"]
        table["dob"] += [born.isoformat()]
        table["ward"] += ["A" if (draw.random() < 0.9) == older else "B"]
        table["weight"] += [f"{60 + (2000 - born.year) * 0.4 + draw.gauss(0, 6):.1f}"]
    census = inside_dates.census("", {}, ("pid", "dob"), True, (), {"dob": HELD["dob"]}, {}, 11)
    for name in table:
        inside_dates.take_column(census, name, table[name])
    zone = inside_dates.zone_of(census)
    every = list(range(rows))
    weights = sorted(float(cell) for cell in table["weight"])
    sources = [inside_dates.TieSource("ward", "label", inside_dates.tie_held(table["ward"], every, "label"), [],
                                      ["A", "B"], 2),
               inside_dates.TieSource("weight", "number", inside_dates.tie_held(table["weight"], every, "number"),
                                      inside_dates.tie_grid([weights[(k * (rows - 1)) // 200] for k in range(201)]),
                                      [], 3)]
    assert inside_dates.tie_births(zone, census, every, sources) == 1
    zone = json.loads(json.dumps(zone))
    assert set(inside_dates.birth_tie_columns(zone, "dob")) == {"ward", "weight"}
    # The twin's ward and weight: the real ones dealt to other persons in pairs (each pair kept, the births drawn anew).
    order = list(range(rows))
    random.Random(8).shuffle(order)
    twin_ward = [table["ward"][at] for at in order]
    twin_weight = [table["weight"][at] for at in order]
    births = inside_dates.births_begun(zone, rows, None, 6)
    inside_dates.birth_scored_by(births, "dob", "ward", twin_ward)
    inside_dates.birth_scored_by(births, "dob", "weight", twin_weight)
    made = inside_dates.birth_written(births, "dob", _room(rows, "%Y-%m-%d"))

    def mean_year(births_of: "list[str]", wards: "list[str]", ward: str) -> float:
        years = [int(cell[:4]) for cell, held in zip(births_of, wards) if held == ward]
        return sum(years) / len(years)

    real_gap = mean_year(table["dob"], table["ward"], "B") - mean_year(table["dob"], table["ward"], "A")
    twin_gap = mean_year(made, twin_ward, "B") - mean_year(made, twin_ward, "A")
    assert real_gap > 15 and abs(twin_gap - real_gap) < 0.35 * real_gap


def test_ages_counted_in_the_middle_of_a_year_are_given_back_exactly() -> None:
    """Ages counted on 1 July 2026 (about half the persons not yet at that year's birthday): the twin's births give back
    the twin's ages counted on that same day, on every row below the cohort. Mutant: the later birthdays drawn apart
    from the made-up day."""
    draw = random.Random(23)
    counted_on = datetime.date(2026, 7, 1)
    table: "dict[str, list[str]]" = {"pid": [], "dob": [], "age": []}
    for person in range(3000):
        born = datetime.date(1940, 1, 1) + datetime.timedelta(days=draw.randint(0, 24_000))
        table["pid"] += [f"M{person}"]
        table["dob"] += [born.isoformat()]
        table["age"] += [f"{_years(born, counted_on)}"]
    zone = json.loads(json.dumps(inside_dates.build_zone(table, "", {}, ("pid", "dob"), True, (), {"dob": HELD["dob"]},
                                                         {}, 11)))
    assert zone["births"]["columns"]["dob"]["age"]["year"] == 2026
    ages = list(table["age"])
    random.Random(5).shuffle(ages)
    births = inside_dates.births_begun(zone, 3000, None, 9)
    inside_dates.birth_aged_by(births, "dob", ages)
    made = inside_dates.birth_written(births, "dob", _room(3000, "%Y-%m-%d"))
    young = [(cell, int(age)) for cell, age in zip(made, ages) if int(age) < counted_on.year - CUT - 1]
    agree = sum(1 for cell, age in young if _years(datetime.date.fromisoformat(cell), counted_on) == age)
    assert agree >= 0.97 * len(young)


def test_a_person_column_holding_several_births_weighs_the_years_by_rows() -> None:
    """A column of names declared as the person, each name several persons' births (300 names over 6,000 rows, births
    around 1960): the twin draws a birth a row, so the years weigh by rows, the floor read in the names; the twin's
    years keep the real ones' spread (Kolmogorov-Smirnov within 0.04). Mutant: the years weighed by the names holding
    them (a year most names hold flattened against one a few hold)."""
    draw = random.Random(41)
    table: "dict[str, list[str]]" = {"name": [], "dob": []}
    for _row in range(6000):
        year = min(2004, max(1938, int(draw.gauss(1960, 12))))
        born = datetime.date(year, 1, 1) + datetime.timedelta(days=draw.randint(0, 364))
        table["name"] += [f"N{draw.randint(0, 299)}"]
        table["dob"] += [born.isoformat()]
    zone = json.loads(json.dumps(inside_dates.build_zone(table, "name", {}, ("name", "dob"), True, (),
                                                         {"dob": HELD["dob"]}, {}, 11)))
    entry = zone["births"]["columns"]["dob"]
    assert entry["one_a_person"] is False
    assert sum(people for _first, _last, people in entry["years"]) == 6000
    births = inside_dates.births_begun(zone, 6000, table["name"], 2)
    made = inside_dates.birth_written(births, "dob", _room(6000, "%Y-%m-%d"))
    assert _ks([int(cell[:4]) for cell in table["dob"]], [int(cell[:4]) for cell in made]) < 0.04


def test_the_drawn_twins_report_names_what_a_birth_keeps_only_where_births_are_kept() -> None:
    """The report's opening lines say a birth keeps its years alone where the record wrote births into the twin; a twin
    with none (or with the switch off, which writes none) opens with the lines release 40d wrote. Mutant: the sentence
    written into every drawn twin's report."""
    from synthtwin import cli

    assert "a birth keeps the real years\nalone, its month and day made up" in cli._inside_report_head(["dob"], True)
    head = cli._inside_report_head(["dob"])
    assert "birth" not in head and "clock with the day of the month made up. Every other column is the\n" in head
    assert cli._drawn_in_report(cli._inside_report_head(["dob", "visit"], True)) == {"dob", "visit"}


def test_births_the_description_twin_left_blank_are_written_a_whole_person_at_a_time() -> None:
    """Two-figure births of a long table (three rows a person, a tenth of the persons with no birth) that the
    description's twin wrote blank: the twin writes a birth on every row of as many persons as the real share, and on no
    row of the others. Mutant: rows chosen one at a time."""
    draw = random.Random(13)
    table: "dict[str, list[str]]" = {"pid": [], "dob_short": []}
    for person in range(1500):
        born = datetime.date(1940, 1, 1) + datetime.timedelta(days=draw.randint(0, 20_000))
        known = draw.random() >= 0.1
        for _visit in range(VISITS):
            table["pid"] += [f"T{person}"]
            table["dob_short"] += [f"{born.day:02d}/{born.month:02d}/{born.year % 100:02d}" if known else ""]
    held = {"dob_short": inside_dates.Reading("text", "two-digit-day-first-date")}
    zone = json.loads(json.dumps(inside_dates.build_zone(table, "pid", {}, ("pid", "dob_short"), True, (), held,
                                                         {"dob_short": 1900}, 11)))
    births = inside_dates.births_begun(zone, len(table["pid"]), table["pid"], 4)
    made = inside_dates.birth_written(births, "dob_short", [""] * len(table["pid"]))
    by_person: "dict[str, set[str]]" = {}
    for person, cell in zip(table["pid"], made):
        by_person.setdefault(person, set()).add(cell)
    assert all(len(cells) == 1 for cells in by_person.values())
    dated = sum(1 for cells in by_person.values() if "" not in cells)
    real = sum(1 for at in range(0, len(table["pid"]), VISITS) if table["dob_short"][at])
    assert abs(dated - real) <= 2


def test_a_placeholder_day_of_a_held_column_is_no_date_and_stays_as_written() -> None:
    """1 January 1900, written for no value in a held birth column and in a held column of visit dates: no birth of
    1900 is counted, the visits are not taken for births by that year, and the twin writes the placeholder back on the
    rows where the description's twin wrote it and on no other row, never a birth of 1900 or a visit in 1900. Mutant:
    placeholder days read as dates."""
    draw = random.Random(19)
    table: "dict[str, list[str]]" = {"pid": [], "dob": [], "seen_again": []}
    known = 0
    for person in range(1500):
        born = datetime.date(1940, 1, 1) + datetime.timedelta(days=draw.randint(0, 20_000))
        unknown = draw.random() < 0.2
        known += 0 if unknown else 1
        for _visit in range(VISITS):
            seen = datetime.date(2019, 1, 1) + datetime.timedelta(days=draw.randint(0, 1800))
            table["pid"] += [f"Q{person}"]
            table["dob"] += ["1900-01-01" if unknown else born.isoformat()]
            table["seen_again"] += ["1900-01-01" if draw.random() < 0.1 else seen.isoformat()]
    held = {"dob": inside_dates.Reading("text", "iso-date"), "seen_again": inside_dates.Reading("text", "iso-date")}
    zone = json.loads(json.dumps(inside_dates.build_zone(table, "pid", {}, ("pid", "dob", "seen_again"), True, (),
                                                         held, {}, 11)))
    assert zone["held_dates"] == ["seen_again"] and zone["births"]["order"] == ["dob"]
    assert sum(people for _first, _last, people in zone["births"]["columns"]["dob"]["years"]) == known
    rows = len(table["pid"])
    room = _room(rows, "%Y-%m-%d")
    given_dob = ["1900-01-01" if cell == "1900-01-01" else room[row] for row, cell in enumerate(table["dob"])]
    given_seen = ["1900-01-01" if cell == "1900-01-01" else room[row] for row, cell in enumerate(table["seen_again"])]
    # ...the description's twin's cells give the rows a date stands on; a held column publishes no months.
    written = inside_dates.write_dates(zone, rows, table["pid"], seed=5, months={"seen_again": given_seen},
                                       months_held=frozenset())
    births = inside_dates.births_begun(zone, rows, table["pid"], 5)
    for other in inside_dates.birth_before(zone, "dob"):
        inside_dates.birth_bound_by(births, "dob", other, written[other])
    made = inside_dates.birth_written(births, "dob", given_dob)
    for row in range(rows):
        assert (made[row] == "1900-01-01") == (given_dob[row] == "1900-01-01")
        assert (written["seen_again"][row] == "1900-01-01") == (given_seen[row] == "1900-01-01")
    assert min(int(cell[:4]) for cell in made if cell != "1900-01-01") >= 1937
    assert min(int(cell[:4]) for cell in written["seen_again"] if cell != "1900-01-01") >= 2019
