"""Gate file of lane STATS-F: the other parents' slopes where a number is empty (lane STATS-D's finding 1k).

THE CLASS. A number missing on some rows enters a later column's fit by its score and its empty state: one shift where
it is empty. The later column still depends on the number's unseen value there, and the parents correlated with it
stand in for it on those rows alone, so one slope a parent over every row reads it wrong where the number IS written.
On the battery's operations table, albumin missing more after a complication and its markers sharing two factors,
the twins' complete-case model read C-reactive protein high at 100,000 rows (0.90 and 0.91 against a real 0.77; the
lasso's 0.455 and 0.466 against 0.380). Each chosen number parent with an empty state now offers the block of that
state times every other chosen number parent's score (`inside_relations.ABSENT_SLOPES`), entering by its score
statistic at the gate as any extra does.

WHAT IT HOLDS (each clause red on its mutant, lane STATS-F's report):

* A marker missing on fifteen rows in a hundred, two markers sharing a factor with it, an outcome of all three: the
  outcome's model takes the empty state's slopes, and the twin drawn from the zone alone keeps the complete cases'
  logistic coefficients within 0.05 of the real table's on average over three draws, where one slope a marker read
  the missing marker 0.12 short and its neighbour half its size (mutant: the block not offered).
* A number with no empty rows offers none, and a block holds the empty state times the other numbers' scores only
  (mutant: the empty state read as any state).

Every table here is drawn by the standard library's `random` from a seed, at run time; nothing is committed.
"""

from __future__ import annotations

import math
import random

import pytest

from synthtwin import inside_relations as R, twinstore
from test_inside_event_times import _profile


def _markers(rows: int, seed: int) -> "dict[str, list[str]]":
    draw = random.Random(seed)
    out: "dict[str, list[str]]" = {"age": [], "albumin": [], "crp": [], "lactate": [], "outcome": []}
    for _row in range(rows):
        shared = draw.gauss(0.0, 1.0)
        a = 0.8 * shared + 0.6 * draw.gauss(0.0, 1.0)
        b = 0.8 * shared + 0.6 * draw.gauss(0.0, 1.0)
        c = 0.5 * shared + 0.866 * draw.gauss(0.0, 1.0)
        ill = draw.random() < 1.0 / (1.0 + math.exp(1.0 + 1.0 * a - 0.3 * b - 0.3 * c))
        out["age"] += [str(int(min(90, max(18, draw.gauss(60, 14)))))]
        out["albumin"] += ["" if draw.random() < 0.15 else f"{40 + 4 * a:.1f}"]
        out["crp"] += [f"{10 + 3 * b:.2f}"]
        out["lactate"] += [f"{2 + c:.3f}"]
        out["outcome"] += ["Y" if ill else "N"]
    return out


def _zone(columns: "dict[str, list[str]]") -> "dict[str, object]":
    sample = R.sample_rows(len(columns["age"]))
    encoded = []
    for place, name in enumerate(columns):
        kind = R.LABEL if name == "outcome" else R.NUMBER
        spellings = tuple(sorted(set(columns[name]))) if kind == R.LABEL else ()
        found = R.encode(R.ColumnSpec(name, place, kind, 90 if name == "age" else 0, spellings, ""), columns[name],
                         sample, None)
        assert found is not None
        encoded.append(found)
    return R.fit_zone(encoded, len(sample), len(sample))


def _complete_cases(columns: "dict[str, list[str]]") -> "list[float]":
    numpy = pytest.importorskip("numpy")
    sm = pytest.importorskip("statsmodels.api")
    keep = [at for at in range(len(columns["albumin"])) if columns["albumin"][at]]
    x = numpy.array([[float(columns[name][at]) for name in ("albumin", "crp", "lactate")] for at in keep])
    x = (x - x.mean(0)) / x.std(0)
    y = numpy.array([1.0 if columns["outcome"][at] == "Y" else 0.0 for at in keep])
    return [float(value) for value in sm.GLM(y, sm.add_constant(x), family=sm.families.Binomial()).fit().params[1:]]


def test_the_twin_keeps_the_complete_cases_terms_where_a_marker_is_missing() -> None:
    columns = _markers(20_000, 3)
    zone = _zone(columns)
    model = {entry["name"]: entry for entry in zone["columns"]}["outcome"]["value"]  # type: ignore[union-attr,index]
    assert ["prod", ["state", "albumin", R.EMPTY], ["z", "crp"]] in model["terms"], model["terms"]
    real = _complete_cases(columns)
    found: "list[list[float]]" = []
    for seed in range(3):
        shuffle = random.Random(f"strict-{seed}")
        held = {}
        for name, cells in columns.items():
            mixed = list(cells)
            shuffle.shuffle(mixed)
            held[name] = twinstore.held_column(mixed)
        drawn = R.draw_columns(zone, _profile(columns), held, seed)  # type: ignore[arg-type]
        found += [_complete_cases({name: twinstore.column_cells(column) for name, column in drawn.items()})]
    for place in range(3):
        mean = math.fsum([terms[place] for terms in found]) / len(found)
        assert abs(mean - real[place]) <= 0.05, (place, found, real)


def test_a_block_holds_the_empty_state_times_the_other_numbers_scores() -> None:
    rows = 400
    states = [R.EMPTY if row % 5 == 0 else R.PRESENT for row in range(rows)]
    scores = [0.0 if state == R.EMPTY else (row % 17) / 17.0 - 0.5 for row, state in enumerate(states)]
    frames = {
        "a": R.Frame(R.NUMBER, scores, states, []),
        "b": R.Frame(R.NUMBER, [(row % 13) / 13.0 for row in range(rows)], [R.PRESENT] * rows, []),
        "c": R.Frame(R.NUMBER, [(row % 7) / 7.0 for row in range(rows)], [R.PRESENT] * rows, []),
        "d": R.Frame(R.LABEL, [], [], [row % 2 for row in range(rows)]),
        # ...a number with a spike at its low end (a state of its own) and no empty row
        "e": R.Frame(R.NUMBER, [(row % 11) / 11.0 for row in range(rows)],
                     [R.LOW if row % 4 == 0 else R.PRESENT for row in range(rows)], []),
    }
    chosen = [block for block in (R.main_block(name, frames[name]) for name in ("a", "b", "c", "d", "e"))
              if block is not None]
    blocks = R._absent_blocks(chosen, frames)
    assert len(blocks) == 1, [block.terms for block in blocks]
    assert list(blocks[0].terms) == [["prod", ["state", "a", R.EMPTY], ["z", "b"]],
                                     ["prod", ["state", "a", R.EMPTY], ["z", "c"]],
                                     ["prod", ["state", "a", R.EMPTY], ["z", "e"]]]
    # ...a number with no empty rows offers none
    assert R._absent_blocks([block for block in chosen if block.parent != "a"], frames) == []
