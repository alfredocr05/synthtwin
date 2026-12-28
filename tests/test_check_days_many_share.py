"""A day many of the twin's people share is nobody's own (plan P4-D739).

THE FINDING. The good twin of an invented cancer registry was refused by the
last check, version 0.1.0's and this one's. The registry closes on one day,
and 7,733 of its 21,000 patients were last seen on it. A twin writes no real
date, so the peak comes out spread over the days of its month, some 300
patients on each; and most of those days 1 to 10 real patients hold, those
last seen just before the end. Each of the 300 was counted as a copy.

SUCH A DAY IS READ ONCE, NOT DROPPED. One real patient's day of a rare event
given to sixty of the twin's is that patient's still; and in a busy table
every day is crowded, so an exact time must be read whoever came that day.

Every table is invented. Each case names the line of `synthtwin.twin_checks`
that turns it red when put back.
"""

from __future__ import annotations

import datetime
import pathlib
import random

import check_tables as made
import pytest

from synthtwin import twin_checks

HEAD = ["patient_no", "stage", "months", "last_contact"]
ANSWERS = {"patient_no": "identifier", "stage": "no", "months": "measurement", "last_contact": "no"}
CLOSED = datetime.date(2022, 12, 30)


@pytest.fixture(autouse=True)
def few_rows_sought(monkeypatch: pytest.MonkeyPatch) -> None:
    """C2 seeks 400 rows' nearest records, not 20,000: these cases are of C4."""
    monkeypatch.setattr(twin_checks, "QUERY_ROWS", 400)


def registry(seed: int, prefix: str, spread: bool, days: int = 2900, people: int = 6000) -> made.Rows:
    """One row a patient: a third last seen on the day the registry closed -- in a twin on any day of that month --, the others on one of the ``days`` before."""
    rng = random.Random(seed)
    rows: made.Rows = []
    for at in range(people):
        if rng.random() < 0.36:
            day = datetime.date(2022, 12, rng.randint(1, 31)) if spread else CLOSED
        else:
            day = CLOSED - datetime.timedelta(days=int(days * rng.random() ** 1.5))
        rows += [[f"{prefix}{seed}{at:05d}", rng.choice(("I", "II", "III", "IV")), f"{rng.expovariate(1 / 30):.1f}", day.isoformat()]]
    return rows


def test_a_peak_spread_over_its_month_copies_nobody(tmp_path: pathlib.Path) -> None:
    """The good twin passes. Red without ``crowded`` in `_walk_twin`."""
    outcome = made.checked(tmp_path, HEAD, registry(1, "P", False), registry(2, "T", True), ANSWERS)
    assert "C4" not in made.failed(outcome), made.lines_of(outcome, "C4")


@pytest.mark.parametrize(("one_in", "refused"), [(0, False), (4, True)])
def test_copied_days_beside_such_a_peak_are_refused(tmp_path: pathlib.Path, one_in: int, refused: bool) -> None:
    """A registry of forty years. The good twin passes; the same twin in which one in four of the patients seen before the last month holds the day of a real patient of their own is refused."""
    real, twin = registry(1, "P", False, 14600), registry(2, "T", True, 14600)
    own = [row[3] for row in real if row[3] < "2022-12"]
    before = [at for at in range(len(twin)) if twin[at][3] < "2022-12"]
    for place, at in enumerate(before[:: one_in] if one_in else []):
        twin[at][3] = own[place]
    outcome = made.checked(tmp_path, HEAD, real, twin, ANSWERS)
    assert ("C4" in made.failed(outcome)) is refused, made.lines_of(outcome, "C4")


def events(seed: int, prefix: str, years: float, held: int, clock: bool = False, people: int = 3000) -> made.Rows:
    """One row a patient, the first ``held`` of them with the day, or the second, of an event within so many years."""
    rng = random.Random(seed)
    rows: made.Rows = []
    for at in range(people):
        moment = datetime.datetime(1985, 1, 1) + datetime.timedelta(seconds=rng.randrange(int(years * 365) * 86400))
        said = f"{moment:%Y-%m-%d %H:%M:%S}" if clock else f"{moment:%Y-%m-%d}"
        rows += [[f"{prefix}{seed}{at:05d}", rng.choice(("I", "II", "III", "IV")), f"{rng.expovariate(1 / 30):.1f}", said if at < held else ""]]
    return rows


@pytest.mark.parametrize(("copied", "refused"), [(0, False), (1, True), (3, True)])
def test_one_real_day_given_to_sixty_is_refused(tmp_path: pathlib.Path, copied: int, refused: bool) -> None:
    """45 patients have the day of a rare event, over forty years; one real patient's day, or three, each stand on sixty twin patients. Refused, as 0.1.0 does. Red where a day many of the twin's people share is dropped and not read once (`_crowded_met`)."""
    real, twin = events(1, "P", 40, 45), events(2, "T", 40, 200)
    for at in range(60 * copied):
        twin[at][3] = real[7 + at % copied][3]
    outcome = made.checked(tmp_path, HEAD, real, twin, ANSWERS)
    assert made.failed(outcome) == (["C4"] if refused else []), made.lines_of(outcome, "C4")
    assert not refused or f"{copied} of the {copied} days that 50 or more" in made.lines_of(outcome, "C4")


def test_a_crowded_day_is_a_rare_real_one_by_chance_in_a_dense_column(tmp_path: pathlib.Path) -> None:
    """Operations over five years, most days those of 1 to 10 patients: sixty of the twin's on one day meet a real one as every day does, and copy nobody."""
    real, twin = events(1, "P", 5, 3000), events(2, "T", 5, 3000)
    for at in range(60):
        twin[at][3] = real[7][3]
    outcome = made.checked(tmp_path, HEAD, real, twin, ANSWERS)
    assert made.failed(outcome) == [], made.lines_of(outcome, "C4")
    assert "1 of the 1 days that 50 or more" in made.lines_of(outcome, "C4")


@pytest.mark.parametrize(("every", "refused"), [(0, False), (30, True)])
def test_exact_times_are_read_in_a_busy_table(tmp_path: pathlib.Path, every: int, refused: bool) -> None:
    """A hundred patients a day, each at a second of it: one twin row in thirty with a real patient's exact time is refused, as 0.1.0 does. Red where a crowded day hides the times on it, as it did for a night: one row in two passed."""
    real, twin = events(1, "P", 0.17, 6000, True, 6000), events(2, "T", 0.17, 6000, True, 6000)
    for at in range(0, len(twin) if every else 0, max(every, 1)):
        twin[at][3] = real[at][3]
    outcome = made.checked(tmp_path, HEAD, real, twin, ANSWERS)
    assert made.failed(outcome) == (["C4"] if refused else []), made.lines_of(outcome, "C4")


def test_which_days_are_crowded() -> None:
    """Fifty people on one day, not one person on fifty rows of it. Red where rows are counted for people."""
    days = [11] * 60 + [22] * 60 + [33] * 49
    units = list(range(60)) + [7] * 60 + list(range(49))
    cells = twin_checks._Cells(digests=days, values=[None] * len(days), spellings=[], numbers=0, many_decimals=0, days=days, clocked=0)
    assert twin_checks._crowded_days(cells, units) == {11}
