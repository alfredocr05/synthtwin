"""Gate file of lane STATS-G: an event's time's kinds of rows take the products its label's own model holds.

THE CLASS. An event's time is fitted apart on the event's rows and on the others' (lane STATS-E), each kind of rows
taking the parents of the label's own model (lane STATS-F). The label's model can hold a product -- the treatment's
effect changing with age -- and the times did not: on the battery's methods table (a treatment whose benefit fades
with age) the event's rows' log days fell with the treatment by age at -0.052 a decade (error 0.013) in the real table
at 100,000 rows and at -0.014 to -0.030 on the four shipped twins, and the Cox model's treatment-by-age term read
0.233 to 0.260 against 0.267. `inside_relations._label_products` makes the interaction block of each pair of columns a
product term of the label's model reads, and `fit_number` takes it (`taken`) before weighing its own extras, wherever
both columns are among the model's parents (`STRATA_LABEL_PRODUCTS`). On the methods table at 20,000 rows, the
zone alone: the event's rows' treatment-by-age -0.067 against -0.057 over twelve draws (-0.028 before), the Cox
model's treatment-by-age term 0.240 against 0.238 over six (0.232 before); the cohort's and the operations table's
zones draw the same twins as before (their labels' models hold no product).

WHAT IT HOLDS, each red on its mutant (lane STATS-G's report):

* The event's rows' model holds the product of the treatment and the age that its label's model holds (mutant: the
  products not taken).
* On the methods table at 20,000 rows, over six draws of the zone alone, the event's rows' log days fall with the
  treatment by age within 0.02 of the real table's on average (mutant: the products not taken).

Every table here is drawn by the standard library's `random` from a seed, at run time; nothing is committed.
"""

from __future__ import annotations

import csv
import functools
import io
import random

import numpy

import reliability_tables as T
from synthtwin import inside_relations as R, twinstore
from test_inside_event_times import _profile


@functools.lru_cache(maxsize=1)
def _fitted() -> "tuple[dict[str, list[str]], dict[str, object]]":
    """The battery's methods table at 20,000 rows through the relations zone alone, each column read as the
    battery's truthful answers would read it (the identifier left out)."""
    rows = list(csv.reader(io.StringIO(T.text("T9", 20000, 1))))
    columns = {name: [row[at] for row in rows[1:]] for at, name in enumerate(rows[0])}
    sample = R.sample_rows(len(rows) - 1)
    encoded = []
    for place, name in enumerate(rows[0]):
        known = T.KNOWS["T9"].get(name, "")
        if known == "identifier":
            continue
        filled = [cell for cell in columns[name] if cell.strip()]
        numeric = sum(1 for cell in filled if R.number_of(cell) is not None)
        kind = R.NUMBER if filled and numeric >= 0.9 * len(filled) and len(set(filled)) > 2 else R.LABEL
        spellings = tuple(sorted(set(columns[name]))) if kind == R.LABEL else ()
        found = R.encode(R.ColumnSpec(name, place, kind, 90 if name in T.AGES["T9"] else 0, spellings, ""),
                         columns[name], sample, None)
        if found is not None:
            encoded.append(found)
    return columns, R.fit_zone(encoded, len(sample), len(sample))


def _products(model: "dict[str, object]") -> "list[list[str]]":
    found = []
    for term in model["terms"]:  # type: ignore[union-attr]
        if isinstance(term, list) and term and term[0] == "prod":
            found += [sorted(R._names_in(term))]
    return found


def _treated_by_age(columns: "dict[str, list[str]]") -> float:
    """The event's rows' log days on the treatment, the age (a decade) and their product: the product's term."""
    rows = [row for row in range(len(columns["age"])) if columns["outcome"][row] == "Y"]
    treated = numpy.array([1.0 if columns["treated"][row] == "Y" else 0.0 for row in rows])
    age = numpy.array([(float(columns["age"][row]) - 62) / 10 for row in rows])
    days = numpy.log(numpy.array([float(columns["outcome_days"][row]) for row in rows]))
    design = numpy.column_stack([numpy.ones(len(rows)), treated, age, treated * age])
    beta = numpy.linalg.lstsq(design, days, rcond=None)[0]
    return float(beta[3])


def test_the_event_s_rows_take_the_product_its_label_s_model_holds() -> None:
    _columns, zone = _fitted()
    entries = {entry["name"]: entry for entry in zone["columns"]}  # type: ignore[index, union-attr]
    label = entries["outcome"]["value"]
    assert ["age", "treated"] in _products(label), label["terms"]
    timed = entries["outcome_days"]
    assert "value_event" in timed
    assert ["age", "treated"] in _products(timed["value_event"]["model"]), timed["value_event"]["model"]["terms"]


def test_the_event_s_timing_follows_the_treatment_by_age() -> None:
    columns, zone = _fitted()
    real = _treated_by_age(columns)
    drawn = []
    for seed in range(6):
        shuffle = random.Random(f"held-{seed}")
        held = {}
        for name, cells in columns.items():
            mixed = list(cells)
            shuffle.shuffle(mixed)
            held[name] = twinstore.held_column(mixed)
        out = R.draw_columns(zone, _profile(columns), held, 40 + seed)
        twin = {name: twinstore.column_cells(out[name]) if name in out else columns[name] for name in columns}
        drawn += [_treated_by_age(twin)]
    mean = sum(drawn) / len(drawn)
    assert abs(mean - real) <= 0.02, (drawn, real)
