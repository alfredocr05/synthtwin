"""Gate file of lane STATS-F: a count whose noughts are past its negative binomial's, drawn in two parts.

THE CLASS. Patients who never come back beside those who might and did not: the battery's operations table's
visits after discharge, about six rows in seven nought. A negative binomial fitted on every row holds too few noughts
for it, so the relations zone kept its latent fit (one shift a row and one spread for the rows above nought), and the
twin read the hurdle model's count part short: its complication 0.50 against a real 0.58 at 100,000 rows on both
twins. Such a count's nought is its low spike, so whether a row holds it is the presence model's; the zone now fits the
rows above nought by a negative binomial log-linear model of their own, truncated below their least value
(`inside_relations.COUNT_TWO_PARTS`, `truncated_fit`), and orders them by a count drawn from it.

WHAT IT HOLDS, each clause red on its mutant (lane STATS-F's report):

* A truncated fit gives back the coefficients and the shape of a zero-truncated negative binomial drawn from them,
  where the same rows read as an untruncated count carry the effects short (mutant: the truncation's term of the
  score left out).
* A count with noughts past its negative binomial's, nought its spike, takes the model of two parts, fitted on its
  rows above nought alone (mutant: the two parts off; and the one-part mutant of the noughts check, which fits it on
  every row).
* The twin drawn from the zone alone keeps the zero-truncated Poisson's complication of such a count within 0.03 of
  the real table's on average over six draws, where the latent fit carried it 0.05 to 0.07 short (mutant: the two
  parts off).
* Only where the model bears out the rows at the least value: a count above nought whose ones stand past a negative
  binomial's keeps its latent fit (mutant: those rows not read).
* Nor where the rows above nought spread less about their means than a truncated Poisson's count: a score of a few
  steps beside a spike at nought (mutant: the spread not read).

Every table here is drawn by the standard library's `random` from a seed, at run time; nothing is committed.
"""

from __future__ import annotations

import math
import random

import pytest

from synthtwin import inside_relations as R, twinstore
from test_inside_event_times import _profile


def _negative_binomial(draw: random.Random, mean: float, shape: float) -> int:
    rate = draw.gammavariate(shape, mean / shape)
    u, k, p = draw.random(), 0, math.exp(-rate)
    total = p
    while u > total and k < 1000:
        k += 1
        p *= rate / k
        total += p
    return k


def _truncated_rows(rows: int, seed: int) -> "tuple[list[float], list[float], list[float]]":
    draw = random.Random(seed)
    first: "list[float]" = []
    second: "list[float]" = []
    outcome: "list[float]" = []
    while len(outcome) < rows:
        a = draw.gauss(0.0, 1.0)
        b = 1.0 if draw.random() < 0.3 else 0.0
        value = _negative_binomial(draw, math.exp(-0.3 + 0.25 * a + 0.7 * b), 1.5)
        if value > 0:
            first += [a]
            second += [b]
            outcome += [float(value)]
    return first, second, outcome


def test_a_truncated_fit_gives_back_its_terms_and_shape() -> None:
    rows = 6000
    first, second, outcome = _truncated_rows(rows, 7)
    fitted = R.truncated_fit([[1.0] * rows, first, second], outcome, 1.0)
    assert fitted is not None
    beta, shape, plain = fitted
    assert abs(beta[0] + 0.3) < 0.12 and abs(beta[1] - 0.25) < 0.04 and abs(beta[2] - 0.7) < 0.08, beta
    assert 1.0 < shape < 2.2, shape
    # ...the truncated Poisson's own fit (the hurdle model's second part) carries the complication short of the
    # negative binomial's 0.7, as the real table's analyses read it
    assert plain[2] < beta[2] - 0.05, (plain, beta)
    # ...and a truncated Poisson's rows give back a Poisson's
    draw = random.Random(9)
    xs: "list[float]" = []
    ys: "list[float]" = []
    while len(ys) < rows:
        a = draw.gauss(0.0, 1.0)
        mean = math.exp(0.2 + 0.4 * a)
        u, k, p = draw.random(), 0, math.exp(-mean)
        total = p
        while u > total:
            k += 1
            p *= mean / k
            total += p
        if k > 0:
            xs += [a]
            ys += [float(k)]
    fitted = R.truncated_fit([[1.0] * rows, xs], ys, 1.0)
    assert fitted is not None
    assert abs(fitted[0][0] - 0.2) < 0.06 and abs(fitted[0][1] - 0.4) < 0.04, fitted
    assert fitted[1] == 0.0 or fitted[1] > 20.0, fitted[1]


def _zero_inflated(rows: int, seed: int, effect: float) -> "dict[str, list[str]]":
    """An age, a complication, a marker and a count of visits: about seven patients in ten never come (more so the
    younger), the others' visits a negative binomial of the complication and the marker."""
    draw = random.Random(seed)
    age: "list[str]" = []
    complication: "list[str]" = []
    marker: "list[str]" = []
    visits: "list[str]" = []
    for _row in range(rows):
        years = int(min(90, max(18, draw.gauss(60, 14))))
        ill = draw.random() < 0.2
        z = draw.gauss(0.0, 1.0)
        never = draw.random() < 1.0 / (1.0 + math.exp(-(0.8 - 0.03 * (years - 60))))
        count = 0 if never else _negative_binomial(draw, math.exp(-0.3 + effect * ill + 0.25 * z), 1.5)
        age += [str(years)]
        complication += ["Y" if ill else "N"]
        marker += [f"{math.exp(1.0 + 0.6 * z):.2f}"]
        visits += [str(count)]
    return {"age": age, "complication": complication, "crp": marker, "visits": visits}


def _zone(columns: "dict[str, list[str]]") -> "dict[str, object]":
    sample = R.sample_rows(len(columns["age"]))
    encoded = []
    for place, name in enumerate(columns):
        kind = R.LABEL if name == "complication" else R.NUMBER
        spellings = tuple(sorted(set(columns[name]))) if kind == R.LABEL else ()
        found = R.encode(R.ColumnSpec(name, place, kind, 90 if name == "age" else 0, spellings, ""), columns[name],
                         sample, None)
        assert found is not None
        encoded.append(found)
    return R.fit_zone(encoded, len(sample), len(sample))


def _count_part(columns: "dict[str, list[str]]") -> float:
    """The hurdle model's count part as an analyst fits it: a zero-truncated Poisson of the patients with a visit on
    the complication and the marker's standardised logarithm; its complication."""
    numpy = pytest.importorskip("numpy")
    sm = pytest.importorskip("statsmodels.api")
    truncated = pytest.importorskip("statsmodels.discrete.truncated_model")
    visits = numpy.array([float(cell) for cell in columns["visits"]])
    ill = numpy.array([1.0 if cell == "Y" else 0.0 for cell in columns["complication"]])
    marker = numpy.log(numpy.array([float(cell) for cell in columns["crp"]]))
    marker = (marker - marker.mean()) / marker.std()
    keep = visits > 0
    fit = truncated.TruncatedLFPoisson(visits[keep], sm.add_constant(numpy.column_stack([ill[keep], marker[keep]]))).fit(
        method="newton", maxiter=200, disp=0)
    return float(fit.params[1])


def test_a_count_with_noughts_past_its_negative_binomial_is_drawn_in_two_parts() -> None:
    columns = _zero_inflated(20_000, 3, 0.7)
    entry = {entry["name"]: entry for entry in _zone(columns)["columns"]}["visits"]  # type: ignore[union-attr,index]
    model = entry["value"]
    assert "count" in model, "a count of two parts takes its own model"
    counted = model["count"]
    assert counted["least"] == 1.0 and counted["shape"] > 0.0
    # ...fitted on the rows above nought: its intercept the second part's (-0.3 at the marker's centre, with the
    # complication's one in five), not the whole column's (about -1.7, its noughts among the rows)
    assert counted["coefficients"][0] > -0.8, counted["coefficients"]


def test_the_twin_keeps_the_count_part_of_a_count_of_two_parts() -> None:
    columns = _zero_inflated(40_000, 5, 0.9)
    zone = _zone(columns)
    real = _count_part(columns)
    found: "list[float]" = []
    for seed in range(6):
        shuffle = random.Random(f"strict-{seed}")
        held = {}
        for name, cells in columns.items():
            mixed = list(cells)
            shuffle.shuffle(mixed)
            held[name] = twinstore.held_column(mixed)
        drawn = R.draw_columns(zone, _profile(columns), held, seed)  # type: ignore[arg-type]
        found += [_count_part({name: twinstore.column_cells(column) for name, column in drawn.items()})]
    mean = math.fsum(found) / len(found)
    assert abs(mean - real) <= 0.03, (found, real)


def _above_zone(above: "list[int]", noughts: float, seed: int) -> "dict[str, object]":
    """A count whose share `noughts` of rows are nought regardless, the others' values `above` (in row order)."""
    draw = random.Random(seed)
    rows = len(above)
    predictor = [draw.gauss(0.0, 1.0) for _row in range(rows)]
    values = [0 if draw.random() < noughts else value for value in above]
    sample = R.sample_rows(rows)
    encoded = [
        R.encode(R.ColumnSpec("x", 0, R.NUMBER, 0, (), ""), [f"{value:.3f}" for value in predictor], sample, None),
        R.encode(R.ColumnSpec("n", 1, R.NUMBER, 0, (), ""), [f"{value}" for value in values], sample, None),
    ]
    zone = R.fit_zone([one for one in encoded if one is not None], len(sample), len(sample))
    return {entry["name"]: entry for entry in zone["columns"]}["n"]  # type: ignore[union-attr,index]


def test_the_rows_above_nought_must_bear_out_their_least_value() -> None:
    """Rows above nought whose ones stand past any negative binomial's (half of them one, the rest from four on) keep
    their latent fit, their spread alone letting them through (mutant: the rows at the least value not read)."""
    draw = random.Random(31)
    above = [1 if draw.random() < 0.5 else 4 + _negative_binomial(draw, 3.0, 4.0) for _row in range(20_000)]
    spread: "list[bool]" = []
    original = R._above_spread_borne_out

    def recorded(eta: "list[float]", outcome: "list[float]", least: float) -> bool:
        spread.append(original(eta, outcome, least))
        return True

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(R, "_above_spread_borne_out", recorded)
        entry = _above_zone(above, 0.7, 32)
    assert "count" not in entry["value"]
    assert spread in ([], [True])  # the spread is not what refuses it
    # ...a truncated negative binomial's own rows bear out their ones
    rows = 4000
    first, second, outcome = _truncated_rows(rows, 33)
    fitted = R.truncated_fit([[1.0] * rows, first, second], outcome, 1.0)
    assert fitted is not None
    eta = [fitted[0][0] + fitted[0][1] * a + fitted[0][2] * b for a, b in zip(first, second)]
    assert R._least_borne_out(eta, fitted[1], outcome, 1.0)


def test_a_score_above_a_spike_at_nought_spread_less_than_a_count_keeps_its_latent_fit() -> None:
    """A score of one to nine a few steps from its middle beside a spike at nought keeps its latent fit by its spread
    alone, its least value let through (mutant: the spread not read)."""
    draw = random.Random(41)
    above = [int(min(9, max(1, round(5.0 + draw.gauss(0.0, 1.1))))) for _row in range(20_000)]
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(R, "_least_borne_out", lambda eta, shape, outcome, least: True)
        entry = _above_zone(above, 0.7, 42)
    assert "count" not in entry["value"]
    # ...a spread a truncated Poisson's holds is borne out, one short of it is not
    rows = 4000
    plain: "list[float]" = []
    while len(plain) < rows:
        u, k, p = draw.random(), 0, math.exp(-2.6)
        total = p
        while u > total:
            k += 1
            p *= 2.6 / k
            total += p
        if k > 0:
            plain += [float(k)]
    assert R._above_spread_borne_out([math.log(2.6)] * rows, plain, 1.0)
    narrow = [float(int(min(9, max(1, round(5.0 + draw.gauss(0.0, 1.1)))))) for _row in range(rows)]
    assert not R._above_spread_borne_out([math.log(5.0)] * rows, narrow, 1.0)
