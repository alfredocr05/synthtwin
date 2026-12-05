"""Gate file of lane STATS-E: an event's time fitted apart on the event's rows and on the others' in the relations zone.

THE CLASS. A time beside its event (`inside_relations.event_pairs`: the days followed beside the death) holds two kinds
of rows -- the day the event happened and the day a patient was last seen -- that the row's other columns move
differently. Fitted once for both, the event a term among the others, the twin's patients died early: on the battery's
cohort at 100,000 rows the median day of death 513 and 516 against a real 532 without a complication, 352 and 360
against 378 with one, and the share alive at a year 0.927 and 0.928 against 0.931, 0.747 and 0.756 against 0.760, on
both twins and again at 250,000 rows (outside the bar each time, a fresh sample inside). The zone now fits the time
twice, on the event's rows and on the others' (`EVENT_STRATA`), and draws each row by the model of the event it drew.

WHAT IT HOLDS, each clause red on its mutant (lane STATS-E's report):

* The cohort's days followed are fitted apart by the death, the death's label read before them, and every other
  column fitted once (mutant: nothing fitted apart).
* The twin drawn from the zone alone keeps, over four draws, the share of complication patients dead within a year
  within 0.006 of the real table's and their median day of death within 12 days, where one fit read them 0.015 high
  and 30 days early; and those without a complication within 0.003 and 12 days (mutants: the draw reads the event's
  rows by the others' model; the event's code read as the other level).

Every table here is drawn by the standard library's `random` from a seed, at run time; nothing is committed.
"""

from __future__ import annotations

import random
import statistics

from synthtwin import inside_relations as R, twinstore
from test_inside_event_times import _columns, _encoded, _profile


def _read(columns: "dict[str, list[str]]", flag: str) -> "tuple[float, float]":
    """The share of the patients of a complication flag dead within a year, and their median day of death."""
    rows = [at for at, cell in enumerate(columns["complication"]) if cell == flag]
    dead = [at for at in rows if columns["died"][at] == "1"]
    early = sum(1 for at in dead if int(columns["fu_days"][at]) <= 365)
    return early / len(rows), float(statistics.median(int(columns["fu_days"][at]) for at in dead))


def _zone() -> "tuple[dict[str, list[str]], dict[str, object]]":
    columns = _columns(20000, 2)
    encoded, sample = _encoded(columns)
    return columns, R.fit_zone(encoded, len(sample), len(sample))


def test_the_days_followed_are_fitted_apart_by_the_death() -> None:
    _columns_, zone = _zone()
    models = {entry["name"]: entry for entry in zone["columns"]}  # type: ignore[union-attr]
    followed = models["fu_days"]
    assert followed["value_event"]["column"] == "died", followed.keys()
    # ...the event's code is the death's level `1` (a yes), never the other
    assert models["died"]["levels"][followed["value_event"]["code"]] == "1"
    # ...and neither model reads the death itself: it is constant on each one's rows
    for model in (followed["value"], followed["value_event"]["model"]):
        assert not [term for term in model["terms"] if "died" in str(term)], model["terms"]
    names = [name for name in models if "value_event" in models[name]]
    assert names == ["fu_days"], names


def test_the_twin_keeps_when_its_patients_died() -> None:
    columns, zone = _zone()
    real = {flag: _read(columns, flag) for flag in "NY"}
    found: "dict[str, list[tuple[float, float]]]" = {"N": [], "Y": []}
    for seed in (0, 1, 2, 3):
        shuffle = random.Random(f"strict-{seed}")
        held = {}
        for name, cells in columns.items():
            mixed = list(cells)
            shuffle.shuffle(mixed)
            held[name] = twinstore.held_column(mixed)
        drawn = R.draw_columns(zone, _profile(columns), held, seed)  # type: ignore[arg-type]
        twin = {name: twinstore.column_cells(column) for name, column in drawn.items()}
        for flag in "NY":
            found[flag] += [_read(twin, flag)]
    for flag, share_bar in (("N", 0.003), ("Y", 0.006)):
        share = statistics.fmean(each[0] for each in found[flag])
        day = statistics.fmean(each[1] for each in found[flag])
        assert abs(share - real[flag][0]) <= share_bar, (flag, found[flag], real[flag])
        assert abs(day - real[flag][1]) <= 12.0, (flag, found[flag], real[flag])
