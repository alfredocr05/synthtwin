"""Gate file of lane STATS-E: a count of few values drawn by its own log-linear model in the relations zone.

THE CLASS. A count's latent fit (`inside_relations._tied_refit`) reads it as a normal latent cut at its values: one
shift a row and one spread. A count of events grows by a factor and its spread grows with its mean, which one shift
and one spread do not carry: on the battery's cohort at 20,000 rows the zone alone (four draws) read the medicines'
Poisson age term 0.113 against a real 0.118, hypertension's 0.235 against 0.259 and diabetes' 0.337 against 0.363
(each further short at 100,000 rows, where the analyses' errors are smaller). The zone now also fits a negative
binomial log-linear model of such a count on the same terms and orders its present rows by a count drawn from it
(`COUNT_DRAWS`); the column's own cells are dealt as before.

WHAT IT HOLDS, each clause red on its mutant (lane STATS-E's report):

* A Poisson fit gives back the log-rate's coefficients of a table drawn from them (mutant: the working response's
  correction left out).
* A negative binomial's draw by its distribution's inverse has the distribution's mean and variance, and a draw from
  a least value never falls under it (mutants: the shape not read; the least value not read).
* The twin drawn from the zone alone keeps the medicines' Poisson terms within six per cent of the real table's on
  average over four draws, where the latent fit read them five to ten per cent short (mutant: `COUNT_DRAWS` off).
* Only a count whose noughts its negative binomial bears out is so drawn: a plain one is, a score of nought to ten is
  not, and a count with seven in ten rows that never count is drawn in two parts instead (lane STATS-F's gate file,
  tests/test_inside_count_parts.py; mutant: the noughts not read).
* Nor a count that spreads less about its parents' means than a Poisson's count: a score of a few steps from its mean,
  whose noughts a Poisson's would hold (the methods table's risk score; mutant: the spread not read).

Every table here is drawn by the standard library's `random` from a seed, at run time; nothing is committed.
"""

from __future__ import annotations

import math
import random

import pytest

from synthtwin import chain_walk, inside_relations as R, twinstore
from test_inside_event_times import _columns, _encoded, _profile


def test_a_poisson_fit_gives_back_its_log_rate() -> None:
    draw = random.Random(4)
    rows = 6000
    first = [draw.gauss(0.0, 1.0) for _row in range(rows)]
    second = [1.0 if draw.random() < 0.4 else 0.0 for _row in range(rows)]
    outcome: "list[float]" = []
    for a, b in zip(first, second):
        mean = math.exp(0.5 + 0.3 * a - 0.4 * b)
        # a Poisson draw by inversion (the test's own, not the zone's)
        u, k, p = draw.random(), 0, math.exp(-mean)
        total = p
        while u > total:
            k += 1
            p *= mean / k
            total += p
        outcome += [float(k)]
    beta = R.poisson_fit([[1.0] * rows, first, second], outcome)
    assert beta is not None
    assert abs(beta[0] - 0.5) < 0.05 and abs(beta[1] - 0.3) < 0.03 and abs(beta[2] + 0.4) < 0.05, beta


def test_a_negative_binomial_is_drawn_with_its_mean_and_variance() -> None:
    count = 20_000
    values = [R._count_drawn(2.5, 2.0, 0.0, (at + 0.5) / count) for at in range(count)]
    mean = math.fsum(values) / count
    variance = math.fsum([(value - mean) * (value - mean) for value in values]) / count
    assert abs(mean - 2.5) < 0.03, mean
    assert abs(variance - (2.5 + 2.5 * 2.5 / 2.0)) < 0.15, variance
    poisson = [R._count_drawn(2.5, 0.0, 0.0, (at + 0.5) / count) for at in range(count)]
    assert abs(math.fsum(poisson) / count - 2.5) < 0.03
    above = [R._count_drawn(2.5, 2.0, 1.0, (at + 0.5) / count) for at in range(count)]
    assert min(above) == 1.0
    # ...from one on, the distribution's shares above nought, in their proportions
    zero = chain_walk.exponential(2.0 * chain_walk.natural_log(2.0 / 4.5))
    ones = sum(1 for value in above if value == 1.0) / count
    one = zero * 2.0 * (2.5 / 4.5)
    assert abs(ones - one / (1.0 - zero)) < 0.002, (ones, one / (1.0 - zero))


def _medicine_terms(columns: "dict[str, list[str]]") -> "dict[str, float]":
    pandas = pytest.importorskip("pandas")
    smf = pytest.importorskip("statsmodels.formula.api")
    sm = pytest.importorskip("statsmodels.api")
    data = pandas.DataFrame({
        "n": [float(cell) for cell in columns["n_medicines"]],
        "a": [(float(cell) - 57) / 10 for cell in columns["age"]],
        "d": [1 if cell == "Y" else 0 for cell in columns["diabetes"]],
        "h": [1 if cell == "Y" else 0 for cell in columns["hypertension"]],
    })
    fit = smf.glm("n ~ a + d + h", data=data, family=sm.families.Poisson()).fit()
    return {"age": float(fit.params["a"]), "diabetes": float(fit.params["d"]), "hypertension": float(fit.params["h"])}


def test_the_twin_keeps_the_medicines_terms() -> None:
    columns = _columns(20000, 1)
    encoded, sample = _encoded(columns)
    zone = R.fit_zone(encoded, len(sample), len(sample))
    models = {entry["name"]: entry for entry in zone["columns"]}  # type: ignore[union-attr]
    assert "count" in models["n_medicines"]["value"]
    real = _medicine_terms(columns)
    found: "dict[str, list[float]]" = {name: [] for name in real}
    for seed in (0, 1, 2, 3):
        shuffle = random.Random(f"strict-{seed}")
        held = {}
        for name, cells in columns.items():
            mixed = list(cells)
            shuffle.shuffle(mixed)
            held[name] = twinstore.held_column(mixed)
        drawn = R.draw_columns(zone, _profile(columns), held, seed)  # type: ignore[arg-type]
        twin = {name: twinstore.column_cells(column) for name, column in drawn.items()}
        for name, value in _medicine_terms(twin).items():
            found[name] += [value]
    for name in real:
        mean = math.fsum(found[name]) / len(found[name])
        assert abs(mean - real[name]) <= 0.06 * abs(real[name]), (name, found[name], real[name])


def _count_zone(values: "list[int]", predictor: "list[float]") -> "dict[str, object]":
    sample = R.sample_rows(len(values))
    encoded = [
        R.encode(R.ColumnSpec("x", 0, R.NUMBER, 0, (), ""), [f"{value:.3f}" for value in predictor], sample, None),
        R.encode(R.ColumnSpec("n", 1, R.NUMBER, 0, (), ""), [f"{value}" for value in values], sample, None),
    ]
    zone = R.fit_zone([one for one in encoded if one is not None], len(sample), len(sample))
    return {entry["name"]: entry for entry in zone["columns"]}["n"]  # type: ignore[union-attr,index]


def _negative_binomial(draw: random.Random, mean: float, shape: float) -> int:
    rate = draw.gammavariate(shape, mean / shape)
    u, k, p = draw.random(), 0, math.exp(-rate)
    total = p
    while u > total and k < 1000:
        k += 1
        p *= rate / k
        total += p
    return k


def test_only_a_count_of_events_whose_noughts_a_negative_binomial_bears_out_is_drawn_so() -> None:
    """A plain negative binomial count takes the model; a score of nought to ten (fewer noughts than a count of its mean)
    keeps its latent fit, and a count with noughts past a negative binomial's (seven in ten rows that never count) is
    drawn in two parts (mutant: the noughts not read, which fits it on every row)."""
    draw = random.Random(21)
    rows = 20_000
    predictor = [draw.gauss(0.0, 1.0) for _row in range(rows)]
    plain = [_negative_binomial(draw, math.exp(0.9 + 0.3 * value), 2.0) for value in predictor]
    assert "count" in _count_zone(plain, predictor)["value"]
    score = [min(10, max(0, int(round(4.0 + 1.2 * value + draw.gauss(0.0, 1.6))))) for value in predictor]
    assert "count" not in _count_zone(score, predictor)["value"]
    extra = [0 if draw.random() < 0.7 else _negative_binomial(draw, math.exp(0.5 + 0.3 * value), 1.5)
             for value in predictor]
    # ...the last is drawn in two parts since lane STATS-F (tests/test_inside_count_parts.py): its model is fitted on
    # its rows above nought (the intercept the second part's 0.5, not the whole column's, about -0.4)
    two_parts = _count_zone(extra, predictor)["value"]
    assert "count" in two_parts and two_parts["count"]["coefficients"][0] > 0.2, two_parts.get("count")


def test_a_score_spread_less_than_a_count_of_events_keeps_its_latent_fit() -> None:
    """A score of nought to ten a few steps from its mean, drawn as the methods table's risk score is: its noughts as a
    Poisson's would hold them, its spread about its parents' means short of a Poisson's (mutant: the spread not read)."""
    draw = random.Random(4)
    rows = 20_000
    predictor = [draw.gauss(0.0, 1.0) for _row in range(rows)]
    score = [int(round(min(10.0, max(0.0, 4.4 + 0.9 * value + draw.gauss(0.0, 1.6))))) for value in predictor]
    found: "list[bool]" = []
    original = R._noughts_borne_out

    def noughts(means: "list[float]", shape: float, outcome: "list[float]") -> bool:
        found.append(original(means, shape, outcome))
        return found[-1]

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(R, "_noughts_borne_out", noughts)
        entry = _count_zone(score, predictor)
    assert found == [True]  # the premise: its noughts alone would let it through
    assert "count" not in entry["value"]
    # ...a spread a Poisson's holds is borne out, one short of it is not
    assert R._spread_borne_out([2.0] * 999, [0.0, 2.0, 4.0] * 333)
    assert not R._spread_borne_out([4.4] * 1000, [4.0, 5.0] * 500)
