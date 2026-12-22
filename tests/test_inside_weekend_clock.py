"""Gate file of lane STATS-G: the weekend keeps its own hours beside weekdays that hold most of the stamps.

THE CLASS. The dates zone keeps a clocked column's hours by weekday (`inside_dates._clock`): each kind of day (the
weekdays, the weekend) pulled toward all the hours by a concentration read from Pearson's statistic, and each day
toward its kind. The pooled hours are almost the weekdays' own, and the concentration read them as a known prior, so
a weekend of a few per cent of the stamps was drawn most of the way to the weekdays' hours: the battery's cases table
(a 07:30 first slot on weekdays only) held the weekend's stamps at 07:00 to 07:59 at 0.114 of them against a real
0.057 at 100,000 rows, 0.148 against 0.066 at 20,000. `inside_dates._concentration_pooled` reads groups about their
pooled shares as fitted, and `inside_dates._kinds_pulled` pulls each kind toward the kinds' precision-weighted centre
(`KINDS_CENTRED`): the cases' weekend 0.061 at 100,000 rows, 0.077 at 20,000.

WHAT IT HOLDS, each red on its mutant (lane STATS-G's report):

* A clock of weekdays with a first slot at 07:30 (0.16 of their stamps at 07:00) and a weekend of 3.5 per cent of the
  stamps without one (0.06) keeps the weekend's 07:00 share within 0.012 of its own and the weekdays' within 0.004
  (mutant: `KINDS_CENTRED` off).
* A weekend of one stamp a day (0.8 per cent of the stamps) keeps its 07:00 share within 0.015 of its own (mutant:
  the kinds pulled toward the pooled shares in place of their centre: 0.022 off).
* Two groups of 96,500 and 3,500 counts drawn about one set of shares with a known concentration (200): the
  concentration read about their pooled shares is found within a factor of 1.6 of it over 60 draws, where read as a
  known prior it came out ten times or more (mutant: the pooled shares' fit not allowed for).
* Two groups in exactly the same shares: no departure (-1.0), and both kinds take the pooled shares.

Every sample here is drawn by numpy's generator or the standard library's `random` from a seed, at run time.
"""

from __future__ import annotations

import random
import statistics

import numpy

from synthtwin import inside_dates as D

SECOND = D.TICKS
HOURS = list(range(7, 17))


def _stamps(count: int, at_seven: float, draw: random.Random) -> "list[int]":
    """Seconds of the day: a share `at_seven` at 07:30, the rest spread over 08:00 to 16:59."""
    out = []
    for _stamp in range(count):
        if draw.random() < at_seven:
            out += [7 * 3600 + 30 * 60]
        else:
            out += [draw.randrange(8 * 3600, 17 * 3600) // 60 * 60]
    return out


def _clocked(weekend_counts: "list[int]") -> "tuple[dict[str, object], list[float]]":
    draw = random.Random(5)
    days: "list[int]" = []
    ticks: "list[int]" = []
    real = [[0, 0] for _day in range(D.WEEK)]
    for day in range(20000, 20000 + 7 * 400):
        weekend = D.weekday(day) >= 5
        count = draw.choice(weekend_counts) if weekend else draw.choice([48, 50, 52])
        for second in _stamps(count, 0.06 if weekend else 0.16, draw):
            days += [day]
            ticks += [second * SECOND]
            real[D.weekday(day)][0] += 1 if second // 3600 == 7 else 0
            real[D.weekday(day)][1] += 1
    return D._clock(days, ticks), [seven / max(1, whole) for seven, whole in real]


def _kept_and_real(weekend_counts: "list[int]") -> "tuple[list[float], float, float]":
    clock, real = _clocked(weekend_counts)
    hours = clock["hour"]  # type: ignore[index]
    kept = [hours[day][7] / max(1, sum(hours[day])) for day in range(D.WEEK)]
    return kept, (real[5] + real[6]) / 2, sum(real[0:5]) / 5


def test_the_weekend_keeps_its_own_hours() -> None:
    kept, weekend_real, weekday_real = _kept_and_real([4, 5])
    for day in (5, 6):
        assert abs(kept[day] - weekend_real) <= 0.012, (kept, weekend_real)
    for day in range(5):
        assert abs(kept[day] - weekday_real) <= 0.004, (kept, weekday_real)


def test_a_small_weekend_is_pulled_toward_the_kinds_centre() -> None:
    kept, weekend_real, _weekday_real = _kept_and_real([1])
    for day in (5, 6):
        assert abs(kept[day] - weekend_real) <= 0.015, (kept, weekend_real)


def test_the_concentration_about_pooled_shares_is_read_as_fitted() -> None:
    generator = numpy.random.default_rng(17)
    shares = numpy.array([0.16] + [0.093] * 9)
    shares = shares / shares.sum()
    found = []
    known = []
    for _draw in range(60):
        groups = []
        for size in (96500, 3500):
            drawn = generator.dirichlet(200.0 * shares)
            groups += [[int(count) for count in generator.multinomial(size, drawn)]]
        pooled = [(groups[0][cell] + groups[1][cell]) / 100000 for cell in range(len(shares))]
        found += [D._concentration_pooled([groups], [pooled])]
        known += [D._concentration(groups, [pooled, pooled])]
    middle = statistics.median([alpha if alpha >= 0.0 else float("inf") for alpha in found])
    assert 200.0 / 1.6 <= middle <= 200.0 * 1.6, sorted(found)
    assert statistics.median([alpha if alpha >= 0.0 else float("inf") for alpha in known]) >= 2000.0, sorted(known)


def test_groups_in_the_same_shares_take_the_pooled_shares() -> None:
    kinds = [[0] * 7 + [300, 200, 200, 100] + [0] * 13, [0] * 7 + [30, 20, 20, 10] + [0] * 13]
    pooled = [(kinds[0][cell] + kinds[1][cell]) / 880 for cell in range(24)]
    assert D._concentration_pooled([kinds], [pooled]) == -1.0
    for shares in D._kinds_pulled(kinds, pooled):
        assert all(abs(share - each) < 1e-12 for share, each in zip(shares, pooled)), shares
