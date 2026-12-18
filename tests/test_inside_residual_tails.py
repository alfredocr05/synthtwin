"""Gate file of lane STATS-E: a residual of the relations zone drawn with its tails.

THE CLASS. The relations zone draws a number's residual from its shape: `RESIDUAL_POINTS` quantiles of the fit's
standardised residuals, read between the two around the drawn share. Past the outer two it was held at them, so no
residual fell further out than 2.25 of the fit's spreads, and a normal's shape was drawn with 0.966 of its variance:
every drawn number stood a little nearer its predictor than the real ones do, and every relation the zone carries
read a little strong once a large table's errors were small (the methods table's two pressures' standard deviation
of differences 6.17 against 6.24, error 0.009, on both twins at 250,000 rows). A residual is now read between its
points on the normal's scale and goes on past the outer points as the normal's quantiles go on.

WHAT IT HOLDS, each clause red on its mutant (lane STATS-E's report):

* A normal's shape is drawn as the normal: its variance over a fine grid of shares within 0.002 of one, and its ends
  past three spreads (mutants: the tails held at the outer points; a tail not started at its outer point).
* At each point's own share a residual is that point, whatever the shape, and between two points it stays between
  them (mutant: the reading started at the next point).
* A shape is read at its own length: 201 points since lane STATS-E, 41 in a record written before (mutant: every
  shape read as one of `RESIDUAL_POINTS`).

Machine-free: the zone's own functions on shares written here.
"""

from __future__ import annotations

import math

from synthtwin import chain_walk, inside_relations as R


def test_a_normal_shape_is_drawn_as_the_normal() -> None:
    shape = [chain_walk.normal_score((2 * k + 1) / (2 * R.RESIDUAL_POINTS)) for k in range(R.RESIDUAL_POINTS)]
    count = 200_000
    drawn = [R._residual(shape, (at + 0.5) / count) for at in range(count)]
    mean = math.fsum(drawn) / count
    variance = math.fsum([(value - mean) * (value - mean) for value in drawn]) / count
    assert abs(variance - 1.0) < 0.002, variance
    assert min(drawn) < -3.0 and max(drawn) > 3.0


def test_each_point_is_drawn_at_its_own_share() -> None:
    shape = [math.exp(chain_walk.normal_score((2 * k + 1) / (2 * R.RESIDUAL_POINTS))) - 1.2
             for k in range(R.RESIDUAL_POINTS)]
    for k in range(R.RESIDUAL_POINTS):
        assert abs(R._residual(shape, (2 * k + 1) / (2 * R.RESIDUAL_POINTS)) - shape[k]) < 1e-12
    # ...and between two points a residual stays between them, rising with its share
    low = R._residual(shape, 10.6 / R.RESIDUAL_POINTS)
    high = R._residual(shape, 10.9 / R.RESIDUAL_POINTS)
    assert shape[10] < low < high < shape[11]


def test_a_record_s_shape_is_read_at_its_own_length() -> None:
    """A record written before lane STATS-E holds shapes of 41 points (201 since): each is read at its own length, its
    points at their own shares (mutant: every shape read as one of `RESIDUAL_POINTS`)."""
    assert R.RESIDUAL_POINTS == 201
    old = [chain_walk.normal_score((2 * k + 1) / 82) for k in range(41)]
    for k in range(41):
        assert abs(R._residual(old, (2 * k + 1) / 82) - old[k]) < 1e-12
    count = 100_000
    drawn = [R._residual(old, (at + 0.5) / count) for at in range(count)]
    mean = math.fsum(drawn) / count
    assert abs(math.fsum([(value - mean) * (value - mean) for value in drawn]) / count - 1.0) < 0.002
