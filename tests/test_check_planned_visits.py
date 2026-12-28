"""Visits planned a day, two days or a week apart, and the check that looks for a copied patient (C3; lane CHECK, plan P4-D748).

A course of treatment or a trial fixes its visits: every Monday, thirty days
in a row. Two patients who begin on one day then have the same dates by
chance, and so have the honest twin's patient and a real one. Drafts of 0.1.1
compared whole lists of dates and refused every honest twin of three weekly
visits a patient; 0.1.0 passed those and refused as many of others. The second
yardstick moves the real patients' own dates by whole weeks: as often as the
patients of one course then meet another of that course, a twin's patient may.

What a course does not tell of one patient no check can see: three weekly
visits are known by their first day. What does -- thirty visits with the
missed ones among them, the longest course of the table, days at no fixed
step -- is refused as before. Courses drawn at random stand in
`test_check_designs_at_random`.
"""

from __future__ import annotations

import datetime
import pathlib
import random
import typing

import check_tables as made
import pytest

from synthtwin import twin_checks

HEAD = ["patient_no", "seen_on", "weight", "side"]
# Patients, the days among which their first visits fall, the days from one visit to the next (0: any days), the share
# missed, and the visits of each (0: three and more, seven on average).
Plan = typing.Tuple[int, int, int, float, int]
PLANNED: "dict[str, Plan]" = {
    "three weekly visits": (1200, 1200, 7, 0.1, 3),
    "five weekly visits": (1500, 1500, 7, 0.2, 5),
    "every day": (700, 420, 1, 0.2, 0),
    "every second day": (700, 900, 2, 0.2, 0),
}


@pytest.fixture(autouse=True)
def few_rows_sought(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(twin_checks, "QUERY_ROWS", 200)


def _visits(seed: int, first: int, people: int, begun_in: int, step: int, missed: float, visits: int) -> made.Rows:
    """Each patient's visits, as `PLANNED` says them: begun Monday to Friday where they are not daily, and one in twenty or so a day early or late."""
    rng = random.Random(seed)
    monday = datetime.date(2031, 1, 6)
    rows: made.Rows = []
    for person in range(people):
        begun = rng.randrange(begun_in)
        begun -= max(0, begun % 7 - 4) if step > 1 else 0
        most = visits or 3 + int(rng.expovariate(0.25))
        turn = held = 0
        while held < most:
            if held == 0 or rng.random() >= missed:
                day = begun + step * turn if step else rng.randrange(begun_in)
                day += rng.choice((-1, 1)) if step > 1 and rng.random() < missed / 2 else 0
                rows += [[f"{first + person}", (monday + datetime.timedelta(days=day)).isoformat(), f"{rng.gauss(81, 13):.2f}", rng.choice(("left", "right"))]]
                held += 1
            turn += 1
    return rows


def _with_the_dates_of(real: made.Rows, twin: made.Rows, patients: int, longest: bool) -> made.Rows:
    """The twin with the whole dates of so many real patients, drawn or those with the most visits, in the place of those of its patients with as many."""
    dates: "dict[str, list[str]]" = {}
    for row in real:
        dates.setdefault(row[0], []).append(row[1])
    rows_of: "dict[str, list[int]]" = {}
    for at, row in enumerate(twin):
        rows_of.setdefault(row[0], []).append(at)
    free: "dict[int, list[str]]" = {}
    for person in rows_of:
        free.setdefault(len(rows_of[person]), []).append(person)
    order = sorted(dates, key=lambda person: -len(dates[person])) if longest else random.Random(5).sample(sorted(dates), len(dates))
    given = [person for person in order if free.get(len(dates[person]))]
    copied = [list(row) for row in twin]
    done = 0
    for person in given:
        if done < patients and free[len(dates[person])]:
            for at, day in zip(rows_of[free[len(dates[person])].pop()], dates[person]):
                copied[at][1] = day
            done += 1
    assert done == patients
    return copied


@pytest.mark.parametrize("plan", list(PLANNED))
def test_a_good_twin_of_planned_visits_is_not_refused(tmp_path: pathlib.Path, plan: str) -> None:
    """A second sample of the same clinic, two draws: some of its patients begin on a real one's day and have their dates. It passes, and C3 says what it asked of the courses of visits, but for three visits: they are too few to be read as one course. Red with the first yardstick alone."""
    real = _visits(1, 100000, *PLANNED[plan])
    for seed in (2, 3):
        outcome = made.checked(tmp_path, HEAD, real, _visits(seed, 900000, *PLANNED[plan]))
        said = made.lines_of(outcome, "C3")
        assert made.failed(outcome) == [], said
        asked = "Visits may stand a week apart" in said and "the twin has no more than chance gives" in said
        assert asked == (PLANNED[plan][4] != 3), said


@pytest.mark.parametrize("plan, patients, longest", [
    pytest.param((300, 400, 7, 0.05, 30), 1, False, id="one patient of thirty weekly visits"),
    pytest.param((700, 600, 7, 0.3, 0), 1, True, id="the patient with the most weekly visits"),
    pytest.param((700, 1000, 0, 0.0, 0), 5, False, id="five patients seen on any days"),
])
def test_a_real_patient_s_whole_dates_are_refused(tmp_path: pathlib.Path, plan: Plan, patients: int, longest: bool) -> None:
    """The same second sample passes, and is refused once it holds the whole dates of so few real patients, whose course no chance gives. Red with every course judged by how often any course meets another."""
    real, twin = _visits(1, 100000, *plan), _visits(2, 900000, *plan)
    outcome = made.checked(tmp_path, HEAD, real, twin)
    assert made.failed(outcome) == [], made.lines_of(outcome, "C3")
    outcome = made.checked(tmp_path, HEAD, real, _with_the_dates_of(real, twin, patients, longest))
    assert "C3" in made.failed(outcome), made.lines_of(outcome, "C3")


def test_the_real_table_is_read_again_only_where_a_patient_holds_a_real_one_s_dates(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Visits on any days: no patient of the twin holds a real one's dates, it passes at once and no course is worked out, so that the check costs what it did."""
    plan = (700, 1000, 0, 0.0, 0)

    def _never(*_given: object) -> None:
        raise AssertionError("a course was worked out")

    monkeypatch.setattr(twin_checks, "_courses", _never)
    assert made.failed(made.checked(tmp_path, HEAD, _visits(1, 100000, *plan), _visits(2, 900000, *plan))) == []
