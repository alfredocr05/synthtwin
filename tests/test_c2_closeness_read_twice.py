"""C2 no longer fails a perfect twin by the luck of one split of the real table, and real rows still fail it (lane C2NAME).

THE FINDING. The same invented visits table of 20,000 rows, twinned with
the same key and seed, passed C2 under some file names and failed it
narrowly under others: the file's name keys the description's draws
(contract 4.6b.4), and C2 sat at its limit on that table. Thirty names by
three seeds, 30 of 90 twins failed; 59 SECOND REAL SAMPLES of the same
population -- the visits grammar at other seeds, which never met the
table: perfect twins -- failed it 19 times, with the same figures. Every
failure fell on the one split of the real table into halves the check
makes; read at two other splits, none of the 90 failed.

THE CAUSE. Every real row is sought in the half it is not in, so two real
rows of the two halves that lie close are each the other's nearest and
show one closeness twice (at the 0.1st percentile of that table every
real distance under the cut, 22 of 22; at the 5th, 618 of 1,000): which
people one split puts in which half moved the fresh share by about as
much as the twin's own sampling did, and every twin was read against that
one split. Over 11 such real tables, 3 splits each and 12 second samples
each, the check failed 9 of 396 perfect twins.

THE FIX. C2 is read at `DISTANCE_SPLITS` splits -- the checks' own halves
and the people dealt again under each next seed, each with its own probes,
its own deal of the twin's people and its own real rows sought -- and
every figure of the report is the average over them, each split's
allowance read as before. Perfect twins failing: 0 of 132; the 90 name
twins: 0.

STRICT WHERE IT MATTERS: real rows copied into the twin fail C2 from a
quarter per cent of the rows (a share the checks' own split alone let
through on a twin of that table), real rows moved by a hair so that no row
is an exact copy from half a per cent, and a twin made wholly of real rows
moved by a hair fails by far.

The tables are the reliability battery's invented visits table (table T2
of `tests/reliability_tables.py`), written here from their seeds at the
owner's table floor of 20,000 rows. Each guard names the mutants it is red
on.
"""

from __future__ import annotations

import csv
import datetime
import math
import pathlib

import pytest

import reliability_tables as T
from synthtwin import reading, twin_checks

ROWS = 20000


def _rows(path: pathlib.Path) -> "list[list[str]]":
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.reader(handle))


def _write(path: pathlib.Path, rows: "list[list[str]]") -> pathlib.Path:
    with open(path, "w", encoding="utf-8", newline="") as handle:
        csv.writer(handle, lineterminator="\n").writerows(rows)
    return path


@pytest.fixture(scope="module")
def tables(tmp_path_factory: pytest.TempPathFactory) -> "dict[str, pathlib.Path]":
    folder = tmp_path_factory.mktemp("c2-read-twice")
    real = folder / "visits.csv"
    fresh = folder / "visits-second-sample.csv"
    T.write(real, "T2", ROWS, 1)
    T.write(fresh, "T2", ROWS, 2)
    return {"real": real, "fresh": fresh, "folder": folder}


def _with_real_rows(tables: "dict[str, pathlib.Path]", name: str, share: float, moved: bool) -> pathlib.Path:
    """The second sample with ``share`` of its rows, spread evenly, replaced by real rows taken evenly over the real
    table, each under the sample's own patient key; ``moved``: sbp one higher, a positive blood loss one higher and
    the visit a day later, so no row is an exact copy."""
    real = _rows(tables["real"])
    made = _rows(tables["fresh"])
    head = made[0]
    at = {column: place for place, column in enumerate(head)}
    count = int(round((len(made) - 1) * share)) if share < 1.0 else len(made) - 1
    for k in range(count):
        target = 1 + (k * (len(made) - 1)) // count
        source = list(real[1 + (k * (len(real) - 1)) // count])
        if moved:
            source[at["sbp"]] = str(int(source[at["sbp"]]) + 1)
            if source[at["blood_loss_ml"]] not in ("", "0"):
                source[at["blood_loss_ml"]] = str(int(source[at["blood_loss_ml"]]) + 1)
            day = datetime.date.fromisoformat(source[at["visit_date"]]) + datetime.timedelta(days=1)
            source[at["visit_date"]] = day.isoformat()
        source[at["patient_id"]] = made[target][at["patient_id"]]
        made[target] = source
    return _write(tables["folder"] / f"{name}.csv", made)


def _c2(real: pathlib.Path, twin: pathlib.Path) -> "tuple[twin_checks.Check, twin_checks.Check]":
    outcome = twin_checks.run_checks(f"{real}", f"{twin}", person="patient_id")
    return outcome.checks[1], outcome.checks[0]


def _shares(check: twin_checks.Check) -> "list[float]":
    return [float(line.split("; ")[1].split(" per 10,000")[0]) for line in check.lines[1:]]


def _allowed(check: twin_checks.Check) -> "list[float]":
    return [float(line.split("allowed up to ")[1].rstrip(".")) for line in check.lines[1:]]


def test_a_second_real_sample_of_the_population_passes_c2(tables) -> None:
    """A perfect twin passes C2, its three splits averaged: at the 5th percentile 537.67 per 10,000 against 577.74
    allowed (the checks' own split alone: 580.0 against 578.0, FAIL). Red on: one split read (`DISTANCE_SPLITS` 1);
    every split read at the checks' own halves; the verdict read on the checks' own split alone."""
    c2, _c1 = _c2(tables["real"], tables["fresh"])
    assert c2.passed, c2.lines
    assert "split in two by person 3 ways" in c2.lines[0]
    assert _allowed(c2) == pytest.approx([21.95, 133.88, 577.74], abs=0.01)
    assert _shares(c2) == pytest.approx([16.0, 121.17, 537.67], abs=0.01)


def test_every_figure_is_the_average_of_the_splits(tables) -> None:
    """The report's distances, shares and allowances are the means of `_split_reading` at the checks' seed and the
    two after it, and the verdict is the averaged twin share against the averaged allowance. Red on: one split read;
    every split read at the checks' own halves; the verdict read on the checks' own split alone; the twin's share of
    the checks' own split reported."""
    real_table = twin_checks._read(f"{tables['real']}", reading.FIRST_ROW_NAMES)
    real_side, real = twin_checks._walk_real(real_table, None, "patient_id", twin_checks.DEFAULT_SEED)
    twin_table = twin_checks._read(f"{tables['fresh']}", reading.FIRST_ROW_NAMES)
    chosen = twin_checks._chosen_rows(twin_table.n_rows, twin_checks.QUERY_ROWS, twin_checks.DEFAULT_SEED, 2)
    twin_side, twin = twin_checks._walk_twin(twin_table, real, chosen)
    width = len(real_side.numbers) + len(real_side.labels)
    check = twin_checks._check_distances(real_side, real, twin_side, twin, chosen, twin_checks.DEFAULT_SEED)
    readings = []
    for split in range(twin_checks.DISTANCE_SPLITS):
        seed = twin_checks.DEFAULT_SEED + split
        halves = bytearray(twin_checks._half_of(seed, unit) for unit in real_side.unit)
        if split == 0:
            assert halves == real.halves
        found = twin_checks._split_reading(real_side, halves, twin_side, twin, chosen, seed, width)
        assert found is not None
        readings += [found[0]]
    # the three splits are three: their allowances at the 5th percentile differ
    assert len({one[2][4] for one in readings}) == len(readings)
    for at, line in enumerate(check.lines[1:]):
        mean = [math.fsum(one[at][k] for one in readings) / len(readings) for k in range(5)]
        share, fresh, allowed = (twin_checks._ten_thousandths(mean[k]) for k in (2, 3, 4))
        assert f"a fresh half's distance {mean[0]:.4f}, the twin's {mean[1]:.4f}" in line
        assert f"; {share} per 10,000" in line
        assert f"against {fresh} of the fresh half's; allowed up to {allowed}." in line
    assert check.passed is all(
        math.fsum(r[at][2] for r in readings) <= math.fsum(r[at][4] for r in readings)
        for at in range(len(check.lines) - 1)
    )
    assert check.passed


@pytest.mark.parametrize("moved", [False, True], ids=["copied", "moved-by-a-hair"])
@pytest.mark.parametrize("share", [0.005, 0.01], ids=["half-a-percent", "one-percent"])
def test_real_rows_in_the_twin_still_fail_c2(tables, share: float, moved: bool) -> None:
    """One twin row in two hundred, or in a hundred, a real row copied or moved by a hair: C2 fails (C1 sees only
    the exact copies). Red on: the allowance read three times over; the distance read without its numbers."""
    twin = _with_real_rows(tables, f"real-{share:g}-{'moved' if moved else 'copied'}", share, moved)
    c2, c1 = _c2(tables["real"], twin)
    assert c2.passed is False
    assert c1.passed is moved


def test_a_quarter_per_cent_of_copied_real_rows_fails_c2(tables) -> None:
    """One twin row in four hundred an exact copy of a real row: C2 fails at the 0.1st percentile (28.00 per 10,000
    against 21.95). Red on: the allowance read three times over; the distance read without its numbers."""
    twin = _with_real_rows(tables, "real-0.0025-copied", 0.0025, False)
    c2, c1 = _c2(tables["real"], twin)
    assert c2.passed is False
    assert c1.passed is False
    assert _shares(c2)[0] > _allowed(c2)[0]


def test_a_twin_of_real_rows_moved_by_a_hair_fails_c2_by_far(tables) -> None:
    """Every twin row a real row moved by a hair: no row is an exact copy, and C2 fails at the 1st and 5th
    percentiles many times over the allowance. Red on: the distance read without its numbers."""
    twin = _with_real_rows(tables, "every-row-moved", 1.0, True)
    c2, c1 = _c2(tables["real"], twin)
    assert c1.passed
    assert c2.passed is False
    assert _shares(c2)[1] > 10 * _allowed(c2)[1]
