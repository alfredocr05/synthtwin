"""Gate file of lane STATS-E: a date column's months are the description's twin's only where the description publishes them.

WHAT WAS BROKEN. The dates zone moves every date column heading its own chain by whole weeks so its months hold the
months of the description's twin's cells (lane IN-2b). At 20,000 rows the battery's cohort's admissions are
described by the month, so that twin's months are the published counts and holding them is exact. At 100,000 rows
every day holds eleven rows or more and the column is described by the day: its months are then nowhere published,
and the description's twin draws them from a ladder of eleven day-level rungs that cannot carry a rise inside a
quarter. Holding them lost the cohort's rise at July 2021 (June to July 1,388 -> 1,382 and 1,388 -> 1,378 on two
twins, real 1,471 -> 1,827, the zone's own calendar keeping it) and doubled the monthly growth (lane STATS-D's run).

WHAT IS HELD (each clause red on its mutant):

* The writer holds the months it is given for the columns `months_held` names, and for no other: those take their
  months from the zone's own calendar, which keeps the rise (mutant: `months_held` not read).
* Through the shipped commands, a table of one row a person whose admissions are described by the day keeps the rise
  of its admissions in July in the twin, and its months' counts near the real ones (mutant: every column's months
  held, as before).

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
from synthtwin import inside, inside_dates, installation

START = datetime.date(2021, 1, 1)
DAYS = 730
STEP = datetime.date(2021, 7, 1)


def _admissions(count: int, seed: int) -> "list[str]":
    """Admission days over two years, a third more of them a day from 1 July 2021 on (drawn by rejection)."""
    draw = random.Random(seed)
    out: "list[str]" = []
    while len(out) < count:
        day = START + datetime.timedelta(days=draw.randrange(DAYS))
        if draw.random() * 1.35 < (1.35 if day >= STEP else 1.0):
            out += [day.isoformat()]
    return out


def _months(cells: "list[str]") -> "collections.Counter[str]":
    return collections.Counter(cell[:7] for cell in cells if cell)


def _rise(cells: "list[str]") -> float:
    """July 2021's rows over June's."""
    counted = _months(cells)
    return counted["2021-07"] / counted["2021-06"]


def test_the_writer_holds_only_the_months_it_is_told_to() -> None:
    real = _admissions(20000, 3)
    zone = inside_dates.build_zone({"admitted": real})
    # the description's twin of a column described by the day: the same span, no rise
    draw = random.Random(9)
    flat = [(START + datetime.timedelta(days=draw.randrange(DAYS))).isoformat() for _row in range(20000)]
    held = inside_dates.write_dates(zone, 20000, seed=1, months={"admitted": flat})["admitted"]
    own = inside_dates.write_dates(zone, 20000, seed=1, months={"admitted": flat},
                                   months_held=frozenset())["admitted"]
    assert _months(held) == _months(flat)
    assert 1.25 <= _rise(real) <= 1.45
    assert abs(_rise(flat) - 1.0) < 0.1
    assert 1.2 <= _rise(own), _rise(own)
    real_months, own_months = _months(real), _months(own)
    for month in real_months:
        assert abs(own_months[month] - real_months[month]) <= 0.12 * real_months[month], month
    # ...and a column named is held as before
    named = inside_dates.write_dates(zone, 20000, seed=1, months={"admitted": flat},
                                     months_held=frozenset({"admitted"}))["admitted"]
    assert named == held


def _table(rows: int, seed: int) -> str:
    """One row a person: a record number, the admission day, an age and an outcome of the age."""
    draw = random.Random(f"months-{seed}")
    days = _admissions(rows, seed)
    numbers = draw.sample(range(1_000_000, 10_000_000), rows)
    lines = ["record_no,admitted,age,outcome"]
    for row in range(rows):
        age = int(min(90.0, max(18.0, draw.gauss(57.0, 16.0))))
        outcome = "Y" if draw.random() < 0.1 + 0.004 * (age - 18) else "N"
        lines += [f"P{numbers[row]},{days[row]},{age},{outcome}"]
    return "\n".join(lines) + "\n"


@pytest.fixture(scope="module")
def made(tmp_path_factory: pytest.TempPathFactory) -> "tuple[str, dict[str, object], str]":
    """The table through the shipped commands, the battery's truthful answers (route S): the real text, the admission
    column's block of the description, and the twin.

    The test's folder lies in the system's temporary folder, where the record's guard writes no record and the twin
    would be the description's alone; so its private folder is the test's own, with no temporary folder named (as
    the forms gate does), and the premise that the record was written and drew the twin is asked."""
    folder = tmp_path_factory.mktemp("months") / "product"
    real = _table(24000, 5)
    places = inside.Places(folder / "installation" / "synthtwin" / "inside", (), (), installation.system_name(), ())
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr("synthtwin.cli._INSIDE_RECORD_SHIPPED", True)
        patch.setattr(inside, "default_places", lambda: places)
        patch.setitem(T.FILES, "TM", "admissions.csv")
        patch.setitem(T.KNOWS, "TM", {"record_no": "identifier"})
        patch.setitem(T.AGES, "TM", ("age",))
        patch.setitem(T.PERSON, "TM", "")
        product = B.make_twins(folder, "TM", real, (0,), False)
    assert product.twins, product.errors
    assert sorted(places.private.glob(f"*{inside.SUFFIX}")), "no inside record was written"
    document = json.loads((folder / "out" / "admissions-profile.json").read_text(encoding="utf-8"))
    block = next(column for column in document["columns"] if column["name"] == "admitted")
    return real, block, product.twins[0]


def _column(text: str, name: str) -> "list[str]":
    rows = list(csv.reader(io.StringIO(text)))
    at = rows[0].index(name)
    return [row[at] for row in rows[1:] if row]


def test_a_column_described_by_the_day_keeps_its_rise_in_the_twin(made) -> None:  # type: ignore[no-untyped-def]
    real, block, twin = made
    # the premise: every day holds eleven rows or more, so the column is described by the day (no coarser grain)
    assert block["role"] == "datetime" and "time_grain" not in block, block.get("time_grain")
    real_days, twin_days = _column(real, "admitted"), _column(twin, "admitted")
    assert 1.25 <= _rise(real_days) <= 1.45
    assert _rise(twin_days) >= 1.2, _rise(twin_days)
    real_months, twin_months = _months(real_days), _months(twin_days)
    for month in real_months:
        assert abs(twin_months[month] - real_months[month]) <= 0.12 * real_months[month], month
