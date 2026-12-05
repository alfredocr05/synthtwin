"""Gate file of lane STATS-G: the links zone's places of a person, read on enough quantiles.

THE CLASS. The links zone (lane W5-F14) gives each person of a linked table's twin a place drawn from its bin's
quantiles of the real persons' places (each bin a twentieth of the fit's linear predictor), and the persons ordered by
their places take the child twin's blocks of rows, the largest first. With 41 quantiles a bin where one person in ten
holds rows kept about four points above its persons of none, and a place drawn past the outermost was held at it, so
no person of a low bin stood past its bin's 98.8th place: the persons of low bins took too few rows and those of high
bins too many. On the battery's cohort and its orders at 100,000 rows the young without diabetes who hold orders held
3.8 to 4.0 of them against a real 5.0, and the Poisson model of each cohort person's orders read its diabetes term at
0.83 to 0.87 against a real 0.74 on the zone alone (family F14's join: 0.80 to 0.82 on the shipped twins, one of two
failing). `inside_links.POINTS` is now 401; a record written with 41 points is read and linked as it was.

WHAT IT HOLDS, each red on its mutant (lane STATS-G's report):

* The zone fitted on the real cohort and orders at 100,000 rows, the real orders' blocks linked again over the real
  cohort's persons at two seeds: the diabetes term of f14's Poisson model within 0.07 of the real one on average, and
  the orders of the young without diabetes who hold any within 0.6 of the real mean (mutant: 41 points).
* A zone of 41 points is read and links (mutant: the reader asks for `POINTS` points in every bin).

Every table here is drawn by the standard library's `random` from a seed, at run time; nothing is committed.
"""

from __future__ import annotations

import functools
import types

import numpy as np
import pytest

import reliability_tables as T
from synthtwin import inside_links

_PERSON = T.PERSON["T5"]  # the orders name their cohort persons by the cohort's own column


def _columns(text: str) -> "dict[str, list[str]]":
    lines = text.splitlines()
    names = lines[0].split(",")
    return {name: [line.split(",")[at] for line in lines[1:]] for at, name in enumerate(names)}


@functools.lru_cache(maxsize=1)
def _tables() -> "tuple[dict[str, list[str]], dict[str, list[str]]]":
    return _columns(T.text("T1", 100000, 1)), _columns(T.text("T5", 100000, 1))


def _zone(cohort: "dict[str, list[str]]", orders: "dict[str, list[str]]") -> "dict[str, object]":
    parents = inside_links.persons_in(cohort[_PERSON])
    sample = inside_links.fit_sample(len(parents.keys))
    wanted = [parents.first[at] for at in sample]
    first_cells = {name: [cohort[name][row] for row in wanted] for name in cohort if name != _PERSON}
    return inside_links.fit_zone(_PERSON, orders[_PERSON], parents, sample, first_cells, list(cohort), "cohort.csv")


def _read(zone: "dict[str, object]") -> inside_links.Zone:
    read = inside_links.zone_of({"zones": {inside_links.ZONE: zone}})
    assert read is not None
    return read


def _scored(sm: types.ModuleType, cohort: "dict[str, list[str]]", keys: "list[str]") -> "tuple[float, float]":
    """f14's Poisson model's diabetes term (statsmodels, ``sm``), and the mean orders of the young without diabetes who hold any."""
    counts: "dict[str, int]" = {}
    for key in keys:
        counts[key] = counts.get(key, 0) + 1
    held = np.array([counts.get(key, 0) for key in cohort[_PERSON]], dtype=float)
    diabetes = np.array([cell == "Y" for cell in cohort["diabetes"]], dtype=float)
    age = (np.array([float(cell) for cell in cohort["age"]]) - 57) / 10
    fit = sm.GLM(held, sm.add_constant(np.column_stack([diabetes, age])), family=sm.families.Poisson()).fit()
    young = (age * 10 + 57 < 40) & (diabetes == 0) & (held > 0)
    return float(fit.params[1]), float(held[young].mean())


def test_a_linked_person_s_rows_follow_its_columns_as_the_real_ones_do() -> None:
    # ...statsmodels is test-only (requirements-dev.in): absent from CI's minimums cell, where this case skips first.
    sm = pytest.importorskip("statsmodels.api", reason="a test-only library: CI's minimums cell installs the declared floors only")
    cohort, orders = _tables()
    zone = _read(_zone(cohort, orders))
    real = _scored(sm, cohort, orders[_PERSON])
    drawn = []
    for seed in (0, 1):
        linked = inside_links.link(zone, list(orders[_PERSON]), dict(cohort), seed, 1, "orders.csv")
        assert not linked.refused, linked.refused
        drawn += [_scored(sm, cohort, linked.cells)]
    term = sum(one[0] for one in drawn) / len(drawn)
    young = sum(one[1] for one in drawn) / len(drawn)
    assert abs(term - real[0]) <= 0.07, (drawn, real)
    assert abs(young - real[1]) <= 0.6, (drawn, real)


def test_a_zone_of_forty_one_points_is_read_and_links() -> None:
    cohort, orders = _tables()
    small = {name: cells[:20000] for name, cells in cohort.items()}
    kept = set(small[_PERSON])
    child = {name: [cell for cell, key in zip(cells, orders[_PERSON]) if key in kept] for name, cells in orders.items()}
    zone = _zone(small, child)
    # a record written before the points grew: each bin's 41 quantiles at (k + 1/2) / 41 of its own 401
    zone["bins"] = [[points[min(len(points) - 1, (2 * k + 1) * len(points) // 82)] for k in range(41)]
                    for points in zone["bins"]]  # type: ignore[union-attr]
    read = _read(zone)
    assert all(len(points) == 41 for points in read.bins)
    linked = inside_links.link(read, list(child[_PERSON]), dict(small), 0, 1, "orders.csv")
    assert not linked.refused and linked.found > 0, (linked.refused, linked.found)
