"""Held date columns keep a usable calendar, measured through the commands at the owner's floor (lane DATES).

The health data zoo's tables whose date columns the description holds as record numbers -- birth dates in three
spellings beside an age (`patients`), two-figure-year births (`registry_extract`), birth years beside a top-coded age
(`safe_harbor`), case dates as Excel day counts (`perioperative`), births, visits, admissions and discharges as day
counts from 1840 (`day_numbers`) -- and a registry's dates known to the year, the month or the day (`tumor_registry`)
are walked as the zoo walks its catalogue at 20,000 rows, the record written as on a person's computer (in the run's
own private folder, `inside.default_places` replaced as lane IN-7's gate file replaces it), so each twin is drawn from
it. On release 40d every birth here fell in 2028 to 2107 (9010 to 9999 for the years), the two-figure births were
blank, the case dates spread over 2146 to 2173, and the month-only cells were stand-ins no date reader reads.

Each case checks VALUES on the real table and its twin, read with plain Python (`csv`, `datetime`), never the
product's reader: ages below nought, the cohort of 90 or more, the age a row writes beside its birth, one birth a
person, age at a visit, the length of a stay, a visit inside its stay, the case volume by month, the layouts of a
partial date and a mixed-format reader on them.
"""

from __future__ import annotations

import csv
import datetime
import pathlib
import statistics

import pytest

import health_zoo as zoo
from synthtwin import inside, installation, taxonomy

FLOOR_ROWS = 20_000
TABLES = ("patients", "registry_extract", "safe_harbor", "perioperative", "day_numbers", "tumor_registry")
REFERENCE = datetime.date(2024, 1, 1)
EXCEL_NOUGHT = datetime.date(1899, 12, 30)
MUMPS_NOUGHT = datetime.date(1840, 12, 31)
CUT = taxonomy.year_cutoff(taxonomy.SAFE_HARBOR_REFERENCE_YEAR)


@pytest.fixture(scope="module")
def walked(tmp_path_factory: pytest.TempPathFactory) -> "dict[str, dict[str, object]]":
    folder = tmp_path_factory.mktemp("held-dates")
    private = pathlib.Path(folder, "installation", "synthtwin", "inside")
    found: "dict[str, dict[str, object]]" = {}
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(inside, "default_places", lambda: inside.Places(private, (), (), installation.system_name(), ()))
        for name in TABLES:
            table = zoo.table_named(name)
            run = zoo.run_table(table, folder / name, FLOOR_ROWS, zoo.seed_of(table), private_beside=folder / "beside")
            where = folder / name
            found[name] = {"run": run, "real": _rows(where / f"{name}.csv"), "twin": _rows(where / f"{name}-twin.csv"),
                           "report": (where / f"{name}-twin-report.txt").read_text(encoding="utf-8")}
    return found


def _rows(path: pathlib.Path) -> "list[dict[str, str]]":
    with open(path, encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def _years(born: datetime.date, at: datetime.date) -> int:
    return at.year - born.year - (1 if (at.month, at.day) < (born.month, born.day) else 0)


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


def _dated(rows: "list[dict[str, str]]", column: str, form: str) -> "list[datetime.date | None]":
    out: "list[datetime.date | None]" = []
    for row in rows:
        cell = row[column].strip()
        if not cell:
            out += [None]
        elif form == "excel":
            out += [EXCEL_NOUGHT + datetime.timedelta(days=int(float(cell)))]
        elif form == "mumps":
            out += [MUMPS_NOUGHT + datetime.timedelta(days=int(float(cell)))]
        elif form == "dmy1900":
            day, month, year = cell.split("/")
            out += [datetime.date(1900 + int(year), int(month), int(day))]
        else:
            out += [datetime.datetime.strptime(cell, form).date()]
    return out


# THE COUNT A COLUMN BANDED IN PEOPLE GIVES UP (release 40m3, plan P4-D611 amended): the bands zone writes no value the
# description joins into a band, each as a band's value -- its own band's, else one free between the two values the
# column's other cells hold beside it, never past them. The weight of the day numbers holds 145 different values of the
# 155 its description publishes (release 40m: 125): the ten others are free only past values the twin holds, up to ten
# band values away, and release 40m1, which took them so, wrote a visit table's severity 3.6 below its mean. Its three
# counts of different values are the only obligations a twin here may miss; its mean, spread and rungs stand.
GIVEN_UP = {"day_numbers": [["body_mass", "distinct.n_distinct"], ["body_mass", "distinct.n_distinct_folded"],
                            ["body_mass", "distinct.n_distinct_values"]]}


@pytest.mark.parametrize("name", TABLES)
def test_each_twin_is_drawn_from_the_record_and_meets_its_description(walked, name: str) -> None:  # type: ignore[no-untyped-def]
    """MUTANT: the bands zone's matching across the whole column (release 40m1's rule) -- the weight keeps its 155
    and the case is red on a list it no longer misses; the twin's report lists kept as they stood -- the counts given
    up printed inside their range."""
    run = walked[name]["run"]
    assert run["inside_record"] is True
    assert run["steps"]["generate"]["exit"] == 0
    given_up = GIVEN_UP[name] if name in GIVEN_UP else []
    assert run["misses"] == given_up, run["misses"]
    assert run["steps"]["validate"]["exit"] == (3 if given_up else 0), run["misses"]
    # ...and the twin's own report says so: each count it gives up that the report lists is printed OUTSIDE its range.
    for column, fact in given_up:
        block = walked[name]["report"].split(f"\n'{column}'\n")
        assert len(block) >= 2, column
        if fact != "distinct.n_distinct_values":
            found = block[1].split(f"({fact.split('.')[1]})\n")
            assert len(found) >= 2 and found[1].split("\n")[1].endswith("OUTSIDE the range"), (column, fact)


# The tables whose twins hold births the record wrote; the others' reports open as release 40d's did.
BIRTHS_WRITTEN = ("patients", "registry_extract", "safe_harbor", "day_numbers")


@pytest.mark.parametrize("name", TABLES)
def test_the_twins_report_names_what_a_birth_keeps_only_where_it_holds_births(walked, name: str) -> None:  # type: ignore[no-untyped-def]
    """Mutant: the sentence written into every drawn twin's report (or into none)."""
    report = walked[name]["report"]
    assert report.startswith("THIS TWIN WAS DRAWN FROM THE INSIDE RECORD")
    assert ("a birth keeps the real years" in report) == (name in BIRTHS_WRITTEN)


# The zoo's own analyst checks of these columns, every one failing on release 40d, every one holding now.
HELD_DATE_CHECKS = {
    "registry_extract": ("dob_short parses as %d/%m/%y", "birth years read into the 1900s fall from 1930 to 1999"),
    "safe_harbor": ("birth years from 1920 to 2006",),
    "perioperative": ("serial dates read from 1899-12-30",),
    "day_numbers": ("visit days", "birth days"),
    "tumor_registry": ("dates to the year, the month or the day", "some date is known to the month only"),
}


@pytest.mark.parametrize("name", sorted(HELD_DATE_CHECKS))
def test_the_zoos_own_checks_of_these_dates_hold(walked, name: str) -> None:  # type: ignore[no-untyped-def]
    failing = [failure for failure in walked[name]["run"]["analyst"]
               if any(failure[1].startswith(check) for check in HELD_DATE_CHECKS[name])
               or failure[1].endswith(("dob_short", "dx_date"))]
    assert failing == []


def test_birth_dates_give_ages_that_are_never_negative_and_keep_their_distribution(walked) -> None:  # type: ignore[no-untyped-def]
    real, twin = walked["patients"]["real"], walked["patients"]["twin"]
    for column, form in (("dob_iso", "%Y-%m-%d"), ("dob_us", "%m/%d/%Y"), ("dob_text", "%d-%b-%Y")):
        real_ages = [_years(day, REFERENCE) for day in _dated(real, column, form) if day is not None]
        twin_days = [day for day in _dated(twin, column, form) if day is not None]
        twin_ages = [_years(day, REFERENCE) for day in twin_days]
        assert len(twin_days) == len(real_ages)
        assert min(twin_ages) >= 0 and min(day.year for day in twin_days) >= CUT
        young = REFERENCE.year - CUT - 1
        assert _ks([age for age in real_ages if age < young], [age for age in twin_ages if age < young]) < 0.03
    # ...one birth written three ways is one day in the twin, as in the real table, and the age column agrees with it.
    iso = _dated(twin, "dob_iso", "%Y-%m-%d")
    assert iso == _dated(twin, "dob_us", "%m/%d/%Y") == _dated(twin, "dob_text", "%d-%b-%Y")
    young = REFERENCE.year - CUT - 1
    checked = [(born, int(row["age"])) for row, born in zip(twin, iso)
               if born is not None and row["age"].isdigit() and int(row["age"]) < young]
    assert sum(1 for born, age in checked if _years(born, REFERENCE) == age) >= 0.98 * len(checked)
    assert all(born is not None and born.year == CUT for row, born in zip(twin, iso) if row["age"] == "90+")


def test_two_figure_births_are_written_in_their_century(walked) -> None:  # type: ignore[no-untyped-def]
    real, twin = walked["registry_extract"]["real"], walked["registry_extract"]["twin"]
    born = _dated(twin, "dob_short", "dmy1900")
    assert all(day is not None for day in born)
    assert min(day.year for day in born if day is not None) == CUT
    referred = _dated(twin, "seen_date", "%d.%m.%Y")
    twin_ages = [_years(b, r) for b, r in zip(born, referred) if b is not None and r is not None]
    real_ages = [_years(b, r) for b, r in zip(_dated(real, "dob_short", "dmy1900"), _dated(real, "seen_date", "%d.%m.%Y"))
                 if b is not None and r is not None]
    assert min(twin_ages) >= 0
    assert abs(statistics.median(twin_ages) - statistics.median(real_ages)) <= 2


def test_birth_years_agree_with_the_top_coded_age(walked) -> None:  # type: ignore[no-untyped-def]
    twin = walked["safe_harbor"]["twin"]
    years = [int(row["birth_year"]) for row in twin]
    assert min(years) == CUT and max(years) <= 2006
    agree = sum(1 for row in twin if (row["age_top"].isdigit() and 2024 - int(row["birth_year"]) == int(row["age_top"]))
                or (row["age_top"] == "90+" and int(row["birth_year"]) == CUT))
    assert agree >= 0.95 * len(twin)


def test_excel_case_dates_keep_their_calendar(walked) -> None:  # type: ignore[no-untyped-def]
    real, twin = walked["perioperative"]["real"], walked["perioperative"]["twin"]
    serial = zoo.table_named("perioperative").kinds["excel_serial_dates"][0]
    days = [day for day in _dated(twin, serial, "excel") if day is not None]
    assert len(days) == len(real)
    assert min(days).year >= 2023 and max(days).year <= 2024
    by_month: "dict[tuple[int, int], int]" = {}
    for day in days:
        by_month[(day.year, day.month)] = by_month.get((day.year, day.month), 0) + 1
    counts = list(by_month.values())
    assert len(counts) == 24 and statistics.pstdev(counts) / statistics.fmean(counts) < 0.15


def test_day_counts_give_ages_at_a_visit_stays_and_one_birth_a_person(walked) -> None:  # type: ignore[no-untyped-def]
    real, twin = walked["day_numbers"]["real"], walked["day_numbers"]["twin"]
    born = _dated(twin, "birth_day", "mumps")
    seen = _dated(twin, "visit_day_number", "mumps")
    ages = [_years(b, s) for b, s in zip(born, seen) if b is not None and s is not None]
    real_ages = [_years(b, s) for b, s in zip(_dated(real, "birth_day", "mumps"), _dated(real, "visit_day_number",
                                                                                         "mumps"))
                 if b is not None and s is not None]
    assert min(ages) >= 0
    assert abs(statistics.median(ages) - statistics.median(real_ages)) <= 3
    per_person: "dict[str, set[str]]" = {}
    for row in twin:
        per_person.setdefault(row[zoo.table_named("day_numbers").person], set()).add(row["birth_day"])
    assert all(len(cells) == 1 for cells in per_person.values())
    admitted = _dated(twin, "admit_day_fixed", "mumps")
    left = _dated(twin, "discharge_day_text", "mumps")
    stays = [(d - a).days for a, d in zip(admitted, left) if a is not None and d is not None]
    assert min(stays) >= 0 and max(stays) <= 60
    inside_stay = sum(1 for v, a, d in zip(seen, admitted, left) if v and a and d and a <= v <= d)
    assert inside_stay >= 0.9 * sum(1 for v, a, d in zip(seen, admitted, left) if v and a and d)


def test_dates_known_to_the_month_keep_their_layout(walked) -> None:  # type: ignore[no-untyped-def]
    real, twin = walked["tumor_registry"]["real"], walked["tumor_registry"]["twin"]

    def month_only(rows: "list[dict[str, str]]") -> "list[str]":
        return [row["dx_date"] for row in rows if len(row["dx_date"]) == 7 and row["dx_date"][2] == "/"]

    assert abs(len(month_only(twin)) - len(month_only(real))) <= 0.01 * len(real)
    assert not [row for row in twin if row["dx_date"].startswith("text-")]
    pandas = pytest.importorskip("pandas")
    pandas.to_datetime(pandas.Series([row["dx_date"] for row in twin]), format="mixed")
