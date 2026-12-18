"""Gate file of lane STATS-E: a twin date stays inside its description's window, not only inside its column's months.

WHAT WAS BROKEN. The dates zone keeps every twin date inside its column's real months, the first month's first day
to the last month's last (lane IN-5). A real column whose dates end early in their last month (a table drawn on the
first of a month) left the twin a room past them: the type battery's date table, whose real dates run from 1 January
2021 to 1 January 2024 (19 rows on that last day), held 149 to 211 twin dates in January 2024 on releases 36 and 37,
past the high tail's boundary its description publishes (31 December 2023). Validate's weekday census, counted
between the two boundaries, read every weekday short of the description's, and release 37's twin Saturday 149 short:
past its window, the type battery's impossible_dates lost. The generate step now gives the writer each date column's
window as its description publishes it (`generation.published_windows`: the outermost values its tails publish, on a
column described by the day) and the writer's room is the months narrowed to it (`inside_dates._rooms`).

WHAT IS HELD (each clause red on its mutant, lane STATS-E's report):

* A window is read from the tails' canonical text, an end not published left open (mutant: the window not read).
* The dates zone alone on the type battery's date table, given the window, writes no date past it and puts far fewer
  past the high boundary than its months let it (mutant: `_rooms` not narrowed).
* Through the shipped commands, a table of one row a person whose admissions end on the first of a month writes no
  twin admission past that day (mutant: the generate step gives no window).
* Lane STATS-F: a timeline's persons are placed inside the window itself, so the date table's last week holds no
  pile of persons moved in from past it (62 to 86 twin dates on each of its last seven days against 12 to 19 real
  ones before; mutant: the persons placed in the months alone).

Every table here is drawn by the standard library's `random` from a seed, at run time; nothing is committed.
"""

from __future__ import annotations

import collections
import csv
import datetime
import io
import json
import random

import pytest

import reliability_battery as B
import reliability_tables as T
import types_zoo as Z
from synthtwin import inside, inside_dates, installation, parsing

START = datetime.date(2021, 1, 1)
LAST = datetime.date(2023, 1, 1)


def test_a_window_is_read_from_its_tails_text() -> None:
    first = parsing.days_from_civil(2021, 1, 1)
    last = parsing.days_from_civil(2024, 1, 1)
    assert inside_dates.window_days("2021-01-01", "2024-01-01") == (first, last)
    assert inside_dates.window_days("2021-01-01T00:00:00", None)[0] == first
    low, high = inside_dates.window_days(None, "2024-01-01 06:10")
    assert high == last and low < first - 100_000
    # ...and a text that is no date leaves its end open
    assert inside_dates.window_days("2021-13-01", "2024-02-30") == inside_dates.window_days(None, None)


def _past(cells: "list[str]", boundary: datetime.date) -> "list[datetime.date]":
    days = [datetime.date.fromisoformat(cell) for cell in cells if cell]
    return [day for day in days if day > boundary]


def test_the_zone_writes_no_date_past_its_window() -> None:
    header, body = Z.DATE_TABLE.build(20000, Z.seed_of(Z.DATE_TABLE))
    columns = {name: [row[at] for row in body] for at, name in enumerate(header)}
    zone = inside_dates.build_zone(columns, person="person_key")
    real = [datetime.date.fromisoformat(cell) for cell in columns["iso_day"]]
    low, high = min(real), max(real)
    # the premise: the real dates end on the first day of their last month
    assert high.day == 1 and sum(1 for day in real if day == high) < 40
    windows = {"iso_day": inside_dates.window_days(low.isoformat(), high.isoformat())}
    boundary = high - datetime.timedelta(days=1)
    for seed in (0, 1):
        mixed = list(columns["person_key"])
        random.Random(f"people-{seed}").shuffle(mixed)
        within = inside_dates.write_dates(zone, len(mixed), people=mixed, seed=seed, windows=windows)["iso_day"]
        months = inside_dates.write_dates(zone, len(mixed), people=mixed, seed=seed)["iso_day"]
        assert not [day for day in _past(within, boundary) if day > high]
        assert len(_past(within, boundary)) * 3 < len(_past(months, boundary)), (
            len(_past(within, boundary)), len(_past(months, boundary)))


def test_the_window_s_last_week_holds_no_pile_of_moved_persons() -> None:
    """Lane STATS-F: a timeline's persons are placed in their column's window, not only in its months, so none whose
    dates passed the window's end is moved into its last week by the whole weeks nearest nought: the window's last
    seven days hold under one and a half times their real dates, and its last day under twice (on the months' room
    and the move after it, about four times on each; mutant: the persons placed in the months alone)."""
    header, body = Z.DATE_TABLE.build(20000, Z.seed_of(Z.DATE_TABLE))
    columns = {name: [row[at] for row in body] for at, name in enumerate(header)}
    zone = inside_dates.build_zone(columns, person="person_key")
    assert isinstance(zone["timeline"], dict) and zone["timeline"]["column"] == "iso_day"
    real = [datetime.date.fromisoformat(cell) for cell in columns["iso_day"]]
    low, high = min(real), max(real)
    last_week = [high - datetime.timedelta(days=k) for k in range(7)]
    real_count = collections.Counter(real)
    windows = {name: inside_dates.window_days(low.isoformat(), high.isoformat()) for name in zone["order"]}
    for seed in (0, 1):
        mixed = list(columns["person_key"])
        random.Random(f"people-{seed}").shuffle(mixed)
        written = inside_dates.write_dates(zone, len(mixed), people=mixed, seed=seed, windows=windows)["iso_day"]
        twin_count = collections.Counter(datetime.date.fromisoformat(cell) for cell in written if cell)
        week = sum(twin_count[day] for day in last_week)
        assert week < 1.5 * sum(real_count[day] for day in last_week), (week, [twin_count[day] for day in last_week])
        assert twin_count[high] < 2 * real_count[high], (twin_count[high], real_count[high])


def _table(rows: int, seed: int) -> str:
    """One row a person: a record number, an admission day from 1 January 2021 to 1 January 2023, an age and an
    outcome of the age."""
    draw = random.Random(f"window-{seed}")
    span = (LAST - START).days + 1
    numbers = draw.sample(range(1_000_000, 10_000_000), rows)
    lines = ["record_no,admitted,age,outcome"]
    for row in range(rows):
        day = START + datetime.timedelta(days=draw.randrange(span))
        age = int(min(90.0, max(18.0, draw.gauss(57.0, 16.0))))
        outcome = "Y" if draw.random() < 0.1 + 0.004 * (age - 18) else "N"
        lines += [f"P{numbers[row]},{day.isoformat()},{age},{outcome}"]
    return "\n".join(lines) + "\n"


@pytest.fixture(scope="module")
def made(tmp_path_factory: pytest.TempPathFactory) -> "tuple[str, dict[str, object], str]":
    """The table through the shipped commands with the record written (as the months gate does): the real text, the
    admission column's block of the description, and the twin."""
    folder = tmp_path_factory.mktemp("window") / "product"
    real = _table(24000, 3)
    places = inside.Places(folder / "installation" / "synthtwin" / "inside", (), (), installation.system_name(), ())
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr("synthtwin.cli._INSIDE_RECORD_SHIPPED", True)
        patch.setattr(inside, "default_places", lambda: places)
        patch.setitem(T.FILES, "TW", "admissions.csv")
        patch.setitem(T.KNOWS, "TW", {"record_no": "identifier"})
        patch.setitem(T.AGES, "TW", ("age",))
        patch.setitem(T.PERSON, "TW", "")
        product = B.make_twins(folder, "TW", real, (0,), False)
    assert product.twins, product.errors
    assert sorted(places.private.glob(f"*{inside.SUFFIX}")), "no inside record was written"
    document = json.loads((folder / "out" / "admissions-profile.json").read_text(encoding="utf-8"))
    block = next(column for column in document["columns"] if column["name"] == "admitted")
    return real, block, product.twins[0]


def _column(text: str, name: str) -> "list[str]":
    rows = list(csv.reader(io.StringIO(text)))
    at = rows[0].index(name)
    return [row[at] for row in rows[1:] if row]


def test_a_twin_admission_stays_inside_the_published_window(made) -> None:  # type: ignore[no-untyped-def]
    real, block, twin = made
    # the premise: described by the day, its high tail publishing the last day, a first of the month
    assert "time_grain" not in block
    assert block["high_tail"]["values"] == [LAST.isoformat()], block["high_tail"]
    real_days = [datetime.date.fromisoformat(cell) for cell in _column(real, "admitted")]
    twin_days = [datetime.date.fromisoformat(cell) for cell in _column(twin, "admitted") if cell]
    assert max(real_days) == LAST
    assert max(twin_days) <= LAST, max(twin_days)
    assert min(twin_days) >= START
    # ...and its months still the real ones' (every month within a tenth of its real count)
    real_months = collections.Counter((day.year, day.month) for day in real_days)
    twin_months = collections.Counter((day.year, day.month) for day in twin_days)
    for month in real_months:
        if month != (LAST.year, LAST.month):
            assert abs(twin_months[month] - real_months[month]) <= 0.1 * real_months[month], month
