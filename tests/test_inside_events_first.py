"""Gate file of lane STATS-F: an event's label written after its time is fitted before it, so the time is fitted apart.

THE CLASS. Lane STATS-E fits an event's time apart on the event's rows and the others' (`EVENT_STRATA`) where the
event's label is fitted before its time. A table that writes the time first (the battery's operations table: the days
followed, then whether the patient was readmitted) fitted the label on the time instead, by a logistic model of its
score and curve, and the twin's readmissions came at the wrong times: the frailty model's Weibull shape 1.021 to
1.029 against a real 1.000 (an error of 0.005) on four draws of the zone alone at 100,000 rows, and Cox's
complication 0.59 to 0.63 against 0.57. The zone now fits such a label just before its time
(`inside_relations.events_first`; `EVENTS_FIRST`), so the time is fitted on the two kinds of rows apart.

WHAT IT HOLDS (each clause red on its mutant, lane STATS-F's report):

* The operations table's readmission is fitted before the days followed, and the days are fitted apart.
* The twin drawn from the zone alone keeps a Weibull model's shape of the readmission within 0.008 of the real
  table's on average over three draws at 20,000 rows, where the label fitted after its time read it 0.013 to 0.019
  high (mutant: `EVENTS_FIRST` off).
* Only an event's label next after its time moves: every other column keeps its place (mutant: every label moved).
* Each kind of rows takes the parents the time's fit on every row chooses: the emergency, under the gate on the event's
  rows alone at 20,000 rows, is drawn on both (mutant: `STRATA_POOLED_PARENTS` off; without it the twin's frailty
  model read the emergency 0.17 to 0.26 against a real 0.275, its bar 0.08).

Every table here is drawn by the standard library's `random` from a seed, at run time; nothing is committed.
"""

from __future__ import annotations

import math
import random

import pytest

import reliability_tables as T
from synthtwin import inside_relations as R, twinstore
from test_inside_event_times import _profile


def _operations(rows: int) -> "tuple[dict[str, list[str]], list[R.Encoded], list[int]]":
    text = T.text("T10", rows, 1)
    lines = text.splitlines()
    header = lines[0].split(",")
    columns = {name: [line.split(",")[at] for line in lines[1:]] for at, name in enumerate(header)}
    sample = R.sample_rows(rows)
    encoded = []
    for place, name in enumerate(header):
        known = T.KNOWS["T10"].get(name, "")
        if known == "identifier":
            continue
        filled = [cell for cell in columns[name] if cell.strip()]
        numeric = sum(1 for cell in filled if R.number_of(cell) is not None)
        kind = R.NUMBER if filled and numeric >= 0.9 * len(filled) and len(set(filled)) > 2 else R.LABEL
        if known == "code":
            kind = R.LABEL
        spellings = tuple(sorted(set(columns[name]))) if kind == R.LABEL else ()
        found = R.encode(R.ColumnSpec(name, place, kind, 90 if name == "age" else 0, spellings, ""), columns[name],
                         sample, None)
        if found is not None:
            encoded.append(found)
    return columns, encoded, sample


def _weibull_shape(columns: "dict[str, list[str]]") -> float:
    """A Weibull model of the readmission on the complication, age and emergency (no frailty): its shape."""
    numpy = pytest.importorskip("numpy")
    optimize = pytest.importorskip("scipy.optimize")
    time = numpy.array([float(cell) for cell in columns["followup_days"]])
    status = numpy.array([1.0 if cell == "Y" else 0.0 for cell in columns["readmitted"]])
    x = numpy.array([[1.0 if c == "Y" else 0.0, (float(a) - 60.0) / 10.0, 1.0 if e == "Y" else 0.0]
                     for c, a, e in zip(columns["complication"], columns["age"], columns["emergency"])])

    def minus(values: "list[float]") -> float:
        shape = numpy.exp(values[0])
        eta = values[1] + x @ numpy.asarray(values[2:])
        return float(-numpy.sum(status * (values[0] + (shape - 1.0) * numpy.log(time) + eta)
                                - numpy.exp(eta) * time ** shape))

    found = optimize.minimize(minus, [0.0, -6.0, 0.5, 0.2, 0.3], method="BFGS")
    return float(numpy.exp(found.x[0]))


def test_the_readmission_is_fitted_before_the_days_followed() -> None:
    _columns, encoded, _sample = _operations(6000)
    order = [R._text(column.entry["name"]) for column in R.events_first(R.exposures_first(encoded))]
    assert order.index("readmitted") == order.index("followup_days") - 1, order
    # ...and nothing else moves
    written = [R._text(column.entry["name"]) for column in encoded]
    assert [name for name in order if name != "readmitted"] == [name for name in written if name != "readmitted"]


@pytest.fixture(scope="module")
def fitted() -> "tuple[dict[str, list[str]], dict[str, object]]":
    columns, encoded, sample = _operations(20_000)
    return columns, R.fit_zone(encoded, len(sample), len(sample))


def test_each_kind_of_rows_takes_the_parents_of_the_time_s_fit_on_every_row(fitted) -> None:  # type: ignore[no-untyped-def]
    """The emergency moves the readmission's time through its chance and its timing both, and on the event's rows
    alone it stays under the gate at 20,000 rows; it is a parent of the time's fit on every row, so both kinds of rows
    take it (mutant: the pooled parents not taken)."""
    _columns, zone = fitted
    entry = {entry["name"]: entry for entry in zone["columns"]}["followup_days"]  # type: ignore[union-attr,index]
    emergency = ["level", "emergency", 1]
    assert emergency in entry["value_event"]["model"]["terms"], entry["value_event"]["model"]["terms"]
    assert emergency in entry["value"]["terms"], entry["value"]["terms"]


def test_the_twin_keeps_the_readmission_s_weibull_shape(fitted) -> None:  # type: ignore[no-untyped-def]
    columns, zone = fitted
    assert "value_event" in {entry["name"]: entry for entry in zone["columns"]}["followup_days"]  # type: ignore[union-attr,index,operator]
    real = _weibull_shape(columns)
    found: "list[float]" = []
    for seed in range(3):
        shuffle = random.Random(f"strict-{seed}")
        held = {}
        for name, cells in columns.items():
            mixed = list(cells)
            shuffle.shuffle(mixed)
            held[name] = twinstore.held_column(mixed)
        drawn = R.draw_columns(zone, _profile(columns), held, seed)  # type: ignore[arg-type]
        found += [_weibull_shape({**columns, **{name: twinstore.column_cells(column) for name, column in drawn.items()}})]
    mean = math.fsum(found) / len(found)
    assert abs(mean - real) <= 0.008, (found, real)
