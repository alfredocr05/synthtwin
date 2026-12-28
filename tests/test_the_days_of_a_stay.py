"""The days between the dates of a stay, and of a patient, where a third date stands between or beside them (plan P4-D744).

Three dates of one stay follow each other -- admission, operation, discharge. The writer draws the operation and the
discharge each from the admission; an operation drawn past the discharge moved the discharge behind it, and the stay got
longer. A public table of 65,728 operations: median stay 2 days, 4 in the twin, and 10 same-day discharges in 100 for 27.
Version 0.1.0 placed the discharge by the stored length of the stay; the writer of a stay's dates now does the same.
Where no number stores the length, the days to the date drawn last are dealt among the stays under the limit the other
sets, so both keep their days and their order.

A death most patients do not have is written last, from the dates every patient has, wherever its column stands."""

from __future__ import annotations

import datetime
import itertools
import random
import statistics
import typing

import pytest

from synthtwin import inside_dates as I
from synthtwin import inside_levels as L
from test_dates_by_level import _census, _day, _drawn, _iso, _one_each, _zones

Columns = typing.Dict[str, typing.List[str]]


def _operated(patients: int, seed: int) -> "Columns":
    """Stays with an operation inside them, some written on two rows: 27 in 100 end on the day they begin; four in a
    thousand have not ended, and their status says so."""
    r = random.Random(f"operated-{seed}")
    out: "Columns" = {name: [] for name in ("patient", "stay", "admission", "discharge", "operation", "nights", "status", "urgent")}
    number = 0
    for who in range(patients):
        day = datetime.date(2019, 1, 1) + datetime.timedelta(days=r.randrange(700))
        for _stay in range(r.choice([1, 1, 1, 2, 3])):
            number += 1
            urgent = r.random() < 0.3
            nights = 0 if r.random() < (0.05 if urgent else 0.36) else 1 + int(r.expovariate(1 / (14 if urgent else 6)))
            operation = 0 if r.random() < 0.55 else r.randrange(nights + 1)
            ended = r.random() >= 0.004
            for _row in range(1 if r.random() < 0.9 else 2):
                for name, cell in (("patient", f"P{100000 + who}"), ("stay", f"S{500000 + number}"), ("admission", _iso(day)),
                                   ("discharge", _iso(day + datetime.timedelta(days=nights)) if ended else ""),
                                   ("operation", _iso(day + datetime.timedelta(days=operation))),
                                   ("nights", f"{nights}" if ended else ""), ("status", "closed" if ended else "open"),
                                   ("urgent", "yes" if urgent else "no")):
                    out[name].append(cell)
            day += datetime.timedelta(days=nights + 20 + r.randrange(200))
    return out


def _apart(table: "Columns", first: str, second: str, unit: str) -> "list[int]":
    """The days between two dates, one of each unit that holds both."""
    seen: "dict[str, int]" = {}
    for key, a, b in zip(table[unit], table[first], table[second]):
        if a and b and key not in seen:
            seen[key] = _day(b) - _day(a)
    return list(seen.values())


def _dealt_among_stays(table: "Columns", name: str, seed: int) -> "list[str]":
    """The column's cells dealt again among the stays that hold one, one a stay: the number of a twin, drawn beside its
    urgency and before its dates."""
    first: "dict[str, tuple[str, str]]" = {}
    for stay, cell, urgent in zip(table["stay"], table[name], table["urgent"]):
        first.setdefault(stay, (cell, urgent))
    out: "dict[str, str]" = {stay: "" for stay in first}
    for urgent in ("yes", "no"):
        holding = [stay for stay in first if first[stay][0] and first[stay][1] == urgent]
        out.update(zip(holding, random.Random(f"{name}-{seed}-{urgent}").sample([first[stay][0] for stay in holding], len(holding))))
    return [out[stay] for stay in table["stay"]]


@pytest.mark.parametrize("seed", [0, 1])
def test_the_stored_length_of_a_stay_places_its_discharge(seed: int) -> None:
    """The nights the twin's row holds are the nights between its dates, as many same-day discharges and as long a
    median stay as in the table, one discharge a stay, and the operation inside it.

    MUTANTS: `inside_levels._placed_by_numbers` returning at once -- the operation moves the discharge, the number
    follows it, and the median stay is a third longer; `inside_levels._drawn_after` not asking how many units hold the
    date -- the discharge, blank on four stays in a thousand, is written after the operation, with the same end."""
    real = _operated(1500, 7)
    handed = _dealt_among_stays(real, "nights", seed)
    twin = _drawn(real, "stay", words=("status", "urgent"), numbers=("nights",), others={"nights": handed}, seed=seed, tied=True)
    was, now = (_apart(table, "admission", "discharge", "stay") for table in (real, twin))
    assert len(now) == len(was)
    assert statistics.median(now) == statistics.median(was)
    assert abs(sum(1 for days in now if days == 0) / len(now) - sum(1 for days in was if days == 0) / len(was)) < 0.02
    assert abs(statistics.fmean(now) - statistics.fmean(was)) < 0.05 * statistics.fmean(was)
    alike = [cell == given for cell, given in zip(twin["nights"], handed) if given]
    assert sum(alike) / len(alike) > 0.99
    held = [(int(cell), _day(b) - _day(a)) for cell, a, b in zip(twin["nights"], twin["admission"], twin["discharge"]) if b]
    assert all(stored == between for stored, between in held)
    assert _one_each(twin, "stay", "discharge") == 1.0
    inside = [a <= b <= c for a, b, c in zip(twin["admission"], twin["operation"], twin["discharge"]) if c]
    assert all(inside)


@pytest.mark.parametrize("seed", [0, 1])
def test_an_operation_and_a_discharge_drawn_from_one_admission_keep_their_order_and_their_days(seed: int) -> None:
    """With no stored length: every operation inside its stay, as many of the stays ended on the day they began, as many
    operations on the first day and on the last, and as long a wait for the others, as in the table; and the urgent stay
    is the longer one, by as much: 5 of a hundred urgent stays end on their first day, 37 of the others.

    MUTANTS: `inside_dates._kept_in_order` returning at once -- a late operation moves the discharge behind it, 17
    same-day discharges in 100 for 27; the limits left out of `inside_dates.tied_again` -- a stay whose order breaks keeps
    its old dates, and half the days of waiting are lost; no trade before `inside_dates._under_limits` -- a short stay takes
    the longest wait that fits, 41 operations in 100 on the last day for 33; `inside_dates._dealt_by_one` answering the
    entries as given -- the operation and the discharge each deal the urgency again, the second undoes the first: 23 of a
    hundred urgent stays end on their first day, 29 of the others."""
    real = _operated(3000, 7)
    del real["nights"]
    twin = _drawn(real, "stay", words=("status", "urgent"), seed=seed, tied=True)
    for first, second in (("admission", "discharge"), ("admission", "operation"), ("operation", "discharge")):
        was, now = (_apart(table, first, second, "stay") for table in (real, twin))
        assert len(now) == len(was) and min(now) >= 0, (first, second)
        assert abs(statistics.fmean(now) - statistics.fmean(was)) < 0.09 * statistics.fmean(was), (first, second)
        assert abs(sum(1 for days in now if days == 0) / len(now) - sum(1 for days in was if days == 0) / len(was)) < 0.025
    for urgent in ("yes", "no"):
        held = [{name: [cell for cell, word in zip(cells, table["urgent"]) if word == urgent] for name, cells in table.items()}
                for table in (real, twin)]
        first_day = [sum(1 for days in nights if days == 0) / len(nights)
                     for nights in (_apart(table, "admission", "discharge", "stay") for table in held)]
        assert abs(first_day[0] - first_day[1]) < 0.05, urgent


def _in_theatre(patients: int, seed: int) -> "Columns":
    """Stays with the hours of their operation: one patient in three is home on the day of the admission, some admitted late
    in the day; an evening operation may end past midnight, and that stay ends the next day or later. One stay in nine
    writes no hour of its operation; of six operations the beginning was never written, the end was."""
    r = random.Random(f"theatre-{seed}")
    names = ("patient", "stay", "admission", "discharge", "surgery", "into", "out", "urgent")
    out: "Columns" = {name: [] for name in names}

    def at(day: datetime.date, minute: int) -> str:
        return f"{day + datetime.timedelta(days=minute // 1440)} {minute % 1440 // 60:02d}:{minute % 60:02d}"

    number = 0
    for who in range(patients):
        day = datetime.date(2019, 1, 1) + datetime.timedelta(days=r.randrange(700))
        for _stay in range(r.choice([1, 1, 2])):
            number += 1
            urgent = r.random() < 0.3
            nights = 0 if r.random() < (0.08 if urgent else 0.45) else 1 + int(r.expovariate(1 / (9 if urgent else 4)))
            length = r.randrange(40, 200)
            begins = r.randrange(330, 1290 - length) if nights == 0 else r.randrange(330, 1200)
            operation = 0 if nights == 0 or r.random() < 0.6 else r.randrange(nights)
            into = begins + r.randrange(20, 60) if nights == 0 else max(begins + 30 if operation == 0 else 0, r.randrange(420, 1430))
            ends = into + length + r.randrange(20, 1435 - into - length) if nights == 0 else r.randrange(540, 1140)
            for _row in range(1 if r.random() < 0.9 else 2):
                for name, cell in (("patient", f"P{100000 + who}"), ("stay", f"S{500000 + number}"), ("admission", at(day, begins)),
                                   ("discharge", at(day + datetime.timedelta(days=nights), ends)),
                                   ("surgery", f"{day + datetime.timedelta(days=operation)}"),
                                   ("into", at(day + datetime.timedelta(days=operation), into) if number % 397 and number % 9 else ""),
                                   ("out", at(day + datetime.timedelta(days=operation), into + length) if number % 9 else ""),
                                   ("urgent", "yes" if urgent else "no")):
                    out[name].append(cell)
            day += datetime.timedelta(days=nights + 20 + r.randrange(200))
    return out


@pytest.mark.parametrize("seed", [0, 1])
def test_the_hours_of_a_stay_stand_in_order_and_cost_it_no_night(seed: int) -> None:
    """Ways a stay got longer than it was drawn: a same-day discharge past the midnight after a late admission; an operation
    dealt to a stay that ends before it does, or a discharge that came onto the day of the admission with the hour of a
    morning after, for which the whole row kept its old dates; a time set by another, the operation's end carried past the
    midnight and the discharge behind it. And the hours themselves: the operation after the admission, neither at its very
    minute nor a stay of no minute.

    MUTANTS: `inside_dates._held_by_the_day` answering the interval drawn whatever the hour; `inside_dates._hours_dealt`
    answering none; `inside_dates._row_stands` lifting no time; the orders of the dates that hang on a date moved left out
    of its room (``crossing`` in `inside_dates._links_applied`), or a time set apart from another taken as first drawn --
    same-day discharges are lost each time; `inside_dates._unseen` answering none -- stays of years;
    `inside_levels._times_linked` returning at once -- one operation in fifteen begins at the minute of the admission.

    NOT SHOWN HERE: the limits of the distances counted in minutes (`inside_dates._kept_in_order`, `inside_dates.tied_again`).
    Without them this table stays as it is, and one stay in a hundred of a public table of operations loses its first day."""
    real = _in_theatre(2400, 5)
    twin = _drawn(real, "stay", words=("urgent",), seed=seed, tied=True)
    was, now = (_apart(table, "admission", "discharge", "stay") for table in (real, twin))
    assert len(now) == len(was) and min(now) >= 0
    assert abs(sum(1 for days in now if days == 0) / len(now) - sum(1 for days in was if days == 0) / len(was)) < 0.012
    assert statistics.median(now) == statistics.median(was)
    # ...three times what chance makes of two means of so many stays.
    assert abs(statistics.fmean(now) - statistics.fmean(was)) < 0.08 * statistics.fmean(was)
    hours = [(a, i, o, d) for a, i, o, d in zip(twin["admission"], twin["into"], twin["out"], twin["discharge"]) if i and o]
    assert all(a <= i <= o <= d for a, i, o, d in hours)
    assert sum(1 for a, i, _o, _d in hours if a == i) / len(hours) < 0.02
    assert all(a < d for a, d in zip(twin["admission"], twin["discharge"]))


def _by_the_hour(stays: int, seed: int) -> "Columns":
    """Stays of two a patient and ten rows each, their length stored in whole hours: one in three lasts four to eight hours
    of one day, the others one to nine days more; the operation begins within three hours of the admission or on a later
    day."""
    r = random.Random(f"hours-{seed}")
    out: "Columns" = {name: [] for name in ("patient", "stay", "admission", "operation", "discharge", "hours", "urgent")}
    for stay in range(stays):
        begins = datetime.datetime(2019 + stay % 2, 1, 1, r.randrange(6, 13), r.randrange(60)) + datetime.timedelta(days=r.randrange(300))
        days, hours = 0 if r.random() < 0.33 else r.randint(1, 9), r.randint(4, 8)
        operation = begins + datetime.timedelta(minutes=r.randrange(20, 180), days=r.randrange(days + 1) if r.random() < 0.4 else 0)
        for _row in range(10):
            for name, cell in (("patient", f"P{100000 + stay // 2}"), ("stay", f"S{500000 + stay}"), ("admission", f"{begins:%Y-%m-%d %H:%M}"),
                               ("operation", f"{operation:%Y-%m-%d %H:%M}"),
                               ("discharge", f"{begins + datetime.timedelta(days=days, hours=hours):%Y-%m-%d %H:%M}"),
                               ("hours", f"{24 * days + hours}"), ("urgent", "yes" if days > 4 else "no")):
                out[name].append(cell)
    return out


@pytest.mark.parametrize("seed", [0, 1])
def test_a_length_stored_in_hours_is_the_time_between_its_two_dates(seed: int) -> None:
    """The step that sets the times of one day apart leaves the two dates a stored number places: a stay of four hours
    lasts four hours, and none of a length no stay has.

    MUTANT: `inside_levels._times_linked` called without the numbers that place the dates -- the discharge moves for the
    hours of that day, 39 rows in 100 still hold the hours between their dates, and there are stays of 9 and of 22 hours."""
    real = _by_the_hour(1500, 5)
    handed = _dealt_among_stays(real, "hours", seed)
    twin = _drawn(real, "stay", words=("urgent",), numbers=("hours",), others={"hours": handed}, seed=seed, tied=True)
    between = [(datetime.datetime.fromisoformat(b) - datetime.datetime.fromisoformat(a)).total_seconds() / 3600
               for a, b in zip(twin["admission"], twin["discharge"])]
    assert all(float(cell) == apart for cell, apart in zip(twin["hours"], between))
    assert {*twin["hours"]} <= {*real["hours"]}


@pytest.mark.parametrize("seed", [0, 1, 2, 3])
def test_the_end_of_an_operation_whose_beginning_is_blank_stays_with_its_stay(seed: int) -> None:
    """Too few beginnings are blank for a distance of their own: the blank one is drawn, never shown, and the end drawn
    from it.

    MUTANT: `inside_dates._unseen` answering none -- the operation ends on any day of the whole table, and the discharge
    is moved behind it: stays of years."""
    real = _in_theatre(1500, 5)
    names = ("admission", "discharge", "surgery", "into", "out")
    zone = I.zone_of(_census(real, {}, ()))
    twin = I.write_dates(zone, len(real["stay"]), real["patient"], months={name: real[name] for name in names}, seed=seed)
    blank = [at for at, cell in enumerate(twin["into"]) if not cell and twin["out"][at]]
    assert len(blank) >= 4 and blank == [at for at, cell in enumerate(real["into"]) if not cell and real["out"][at]]
    assert all(_day(twin["admission"][at]) <= _day(twin["out"][at]) <= _day(twin["discharge"][at]) for at in blank)
    longest = max(_day(b) - _day(a) for a, b in zip(real["admission"], real["discharge"]))
    assert max(_day(twin["discharge"][at]) - _day(twin["admission"][at]) for at in blank) <= longest


def test_a_row_is_mended_only_by_a_time_that_no_other_gave() -> None:
    """The last look at a row dealt new distances. A discharge that came onto the day of the admission with an earlier hour
    is lifted to it. An anesthesia's end, drawn by the minutes after its beginning, is not: it would last no minute, so the
    row keeps the dates it had, as it does where a day is wrong. An operation written by its day alone stands on the day of
    its admission, whatever the hour of that.

    MUTANTS, all in `inside_dates._row_stands`: ``hanging[1]`` not asked -- an anesthesia of no minute; the days not
    compared -- a discharge is lifted a day; the later date never lifted -- a row is put back for an hour."""
    hour = I.DAY_TICKS // 24
    rooms = {"later": (0, 1000)}
    for later, by_minutes, stands, now in (((100, 9 * hour), False, True, (100, 15 * hour)),   # lifted
                                           ((100, 9 * hour), True, False, (100, 9 * hour)),    # hangs by minutes
                                           ((99, 20 * hour), False, False, (99, 20 * hour)),   # a day too early
                                           ((100, 16 * hour), True, True, (100, 16 * hour)),   # in order
                                           ((100, -1), False, True, (100, -1))):  # no clock
        clock = later[1] >= 0
        original = {"earlier": ([100], [15 * hour]), "later": ([101], [9 * hour if clock else -1])}
        current = {"later": ([later[0]], [later[1]])}
        found = I._row_stands(0, [("earlier", "later", False)], current, original, rooms, (), ({}, {"later": by_minutes}))
        assert (found, (current["later"][0][0], current["later"][1][0])) == (stands, now), (later, by_minutes)


def test_a_row_whose_day_moved_for_an_hour_takes_its_dates_back() -> None:
    """The step that sets the times of one day apart may move no date drawn by whole days: where it did (one row in some
    thousands), the row takes back all its dates, and the other rows of its patient with it, whose dates may be the same
    ones. A date drawn by minutes may pass a midnight, and a time alone may change.

    MUTANTS, all in `inside_dates._days_as_they_came`: returning at once -- a discharge a day late; the patient's other rows
    left out -- one stay with two discharges; the dates drawn by minutes read too -- no operation ends past midnight."""
    entries: "dict[str, object]" = {"admission": {"chain": None}, "discharge": {"chain": {"scale": "day"}}, "out": {"chain": {"scale": "minute"}}}
    came = {"admission": ([10, 10, 20, 30], [5, 5, 5, 5]), "discharge": ([12, 12, 21, 33], [7, 7, 7, 7]), "out": ([10, 10, 20, 30], [8, 8, 8, 8])}
    moved = {"admission": ([10, 10, 20, 30], [6, 5, 5, 6]), "discharge": ([13, 12, 21, 33], [7, 7, 7, 7]), "out": ([10, 10, 21, 30], [8, 9, 1, 8])}
    I._days_as_they_came(entries, moved, came, ["a", "a", "b", "c"])
    assert moved == {"admission": ([10, 10, 20, 30], [5, 5, 5, 6]), "discharge": ([12, 12, 21, 33], [7, 7, 7, 7]),
                     "out": ([10, 10, 21, 30], [8, 8, 1, 8])}


def test_the_times_of_one_day_are_set_apart_without_moving_a_day(monkeypatch: pytest.MonkeyPatch) -> None:
    """Every date drawn by whole days leaves the step on the times of one day on the day it came in with.

    MUTANT: the call of `inside_dates._days_as_they_came` left out of `inside_dates.clocks_linked` -- on this table one
    discharge is a day later."""
    plain, moved = I.clocks_linked, []

    def watched(zone: "dict[str, object]", cells: "dict[str, list[str]]", *more: typing.Any) -> "dict[str, list[str]]":
        out = plain(zone, cells, *more)
        for name in out:
            entry = typing.cast("dict[str, dict[str, dict[str, object]]]", zone["columns"])[name]
            if entry["chain"] is None or entry["chain"]["scale"] != "minute":
                moved.extend([(name, a, b) for a, b in zip(cells[name], out[name]) if a[:10] != b[:10]])
        return out

    monkeypatch.setattr(I, "clocks_linked", watched)
    twin = _drawn(_in_theatre(1500, 21), "stay", words=("urgent",), seed=1, tied=True)
    assert len(twin["stay"]) > 2000 and moved == []


def test_distances_dealt_under_limits_all_stand_and_break_no_order_that_can_be_kept() -> None:
    """Against every arrangement of up to five distances, with the trades at random before the exact dealing and without:
    none is lost; where the limits lie on one side and any arrangement keeps them all, this one does; where nothing binds,
    the row that asks for the longest has the longest, and in the exact dealing a row has less than one that asks for less
    only where its own limit, or that one's, will have it so.

    MUTANTS: the rows served from the first to the last -- the longest waits go to those that ask for the shortest;
    the lower limits not turned round -- a discharge stands before the operation; the exact dealing left out -- a row no
    trade was found for stands outside its limits."""
    r = random.Random(11)
    state = I._stream(3, "operation", "test")
    far = 10 ** 6
    for _case in range(1500):
        count = r.randint(1, 5)
        values = sorted(r.randint(0, 6) for _row in range(count))
        upper = r.random() < 0.5
        limits = [r.randint(0, 7) if r.random() < 0.7 else (far if upper else -far) for _row in range(count)]
        lows, highs = ([-far] * count, limits) if upper else (limits, [far] * count)
        can = any(all(low <= value <= high for low, value, high in zip(lows, way, highs)) for way in itertools.permutations(values))
        for dealt in (I._under_limits(list(values), lows, highs), I._dealt_in_order(list(values), lows, highs, state)):
            assert sorted(dealt) == values
            if can:
                assert all(low <= value <= high for low, value, high in zip(lows, dealt, highs)), (values, lows, highs, dealt)
            if all(low <= value <= high for low, value, high in zip(lows, values, highs)):
                assert dealt == values
        exact = I._under_limits(list(values), lows, highs)
        assert not [1 for less, more in itertools.combinations(range(count), 2) if can and exact[less] > exact[more]
                    and exact[less] <= highs[more] and exact[more] >= lows[less]]


def test_distances_between_two_limits_keep_as_many_rows_as_any_way_of_dealing_them() -> None:
    """Limits on both sides at once -- an operation after its admission and before a discharge a number placed: no way of
    dealing the distances leaves fewer rows outside, and none is lost. `2, 4, 5` for rows that may hold 5 to 8, 2 to 3 and
    4 to 8: no two of them can trade, the three can.

    MUTANTS: `inside_dates._most_inside` never asked -- 21 of the 1,500 cases leave a row outside that need not be;
    the rows served by their lower limit; the longest distance that fits taken for the shortest."""
    r = random.Random(5)
    state = I._stream(3, "operation", "test")
    far = 10 ** 6
    assert I._dealt_in_order([2, 4, 5], [5, 2, 4], [8, 3, 8], state) == [5, 2, 4]
    for _case in range(1500):
        count = r.randint(2, 5)
        values = sorted(r.randint(0, 6) for _row in range(count))
        limits = [sorted((r.randint(-1, 7), r.randint(-1, 7))) for _row in range(count)]
        lows = [low if r.random() < 0.8 else -far for low, _high in limits]
        highs = [high if r.random() < 0.8 else far for _low, high in limits]
        fewest = min(sum(1 for low, value, high in zip(lows, way, highs) if not low <= value <= high)
                     for way in itertools.permutations(values))
        dealt = I._dealt_in_order(list(values), lows, highs, state)
        assert sorted(dealt) == values
        assert sum(1 for low, value, high in zip(lows, dealt, highs) if not low <= value <= high) == fewest, (values, lows, highs)


def test_a_few_rows_outside_their_limits_do_not_deal_every_row_anew(monkeypatch: pytest.MonkeyPatch) -> None:
    """A row brought inside its limits may move twenty others and no more: to serve 2 of 772 operations, the waits of all
    of them were dealt by their limits and no longer by what they go with, and the stays of no night fell by one in a
    hundred.

    MUTANT: `inside_dates._ORDER_WORTH` not asked -- 47 of 80 rows move for one of them, and 210 of 300."""
    whole, offered = I._most_inside, [0]

    def seen(dealt: "list[int]", lows: "list[int]", highs: "list[int]") -> "tuple[int, list[int]]":
        fewest, better = whole(dealt, lows, highs)
        offered[0] = fewest
        return fewest, better

    r = random.Random(8)
    taken = left = 0
    for _case in range(120):
        count = r.choice((12, 40, 80, 160))
        values = sorted(r.randint(0, 60) for _row in range(count))
        lows = [max(0, value - r.randint(0, 6)) for value in values]
        highs = [value + r.randint(0, 6) for value in values]
        for row in (r.randrange(count), r.randrange(count)):
            lows[row] = max(0, values[row] + r.choice((-1, 1)) * r.randint(1, 8) - 1)
            highs[row] = lows[row] + r.randint(0, 2)
        ways = []
        for step in (lambda dealt, _lows, _highs: (len(dealt) + 1, dealt), seen):
            monkeypatch.setattr(I, "_most_inside", step)
            ways += [I._dealt_in_order(list(values), lows, highs, I._stream(3, "operation", "test"))]
        assert sorted(ways[1]) == values
        before, after = [sum(not low <= value <= high for low, value, high in zip(lows, way, highs)) for way in ways]
        moved = sum(one != other for one, other in zip(*ways))
        assert moved <= 20 * (before - after), (values, lows, highs)
        taken += moved > 0
        left += before > 0 and not moved and offered[0] < before
    assert taken and left > 3, (taken, left)


def _tested(patients: int) -> "Columns":
    """A visit and a test, one row each: nine visits in twenty late at night, their test a week before; nine in the
    morning, their test a week after; two in the morning, their test two hours later. Why it was asked for says which."""
    r = random.Random(21)
    out: "Columns" = {name: [] for name in ("patient", "visit", "test", "asked")}
    for who in range(patients):
        turn = who % 20
        visit = datetime.datetime(2021, 1, 4, 23 if turn < 9 else 8, r.randrange(60)) + datetime.timedelta(days=r.randrange(700))
        test = visit + (datetime.timedelta(days=-7) if turn < 9 else datetime.timedelta(days=7) if turn < 18 else datetime.timedelta(hours=2))
        for name, cell in (("patient", f"P{100000 + who}"), ("visit", f"{visit:%Y-%m-%d %H:%M}"), ("test", f"{test:%Y-%m-%d %H:%M}"),
                           ("asked", "before" if turn < 9 else "after")):
            out[name].append(cell)
    return out


@pytest.mark.parametrize("tied", [False, True])
def test_a_late_hour_bars_its_own_day_and_not_the_days_before_it(tied: bool) -> None:
    """No test two hours after a visit fits on the day of a visit at eleven at night; one a week before does. The first
    draft of 0.1.1 brought every test of a late visit behind it: none of 1,350 stood before, for 1,350 in the table.

    MUTANT: `inside_dates._off_its_day` answering the days after for every row."""
    real = _tested(3000)
    rows = len(real["patient"])
    gathered = _census(real)
    zone = I.zone_of(gathered)
    if tied:
        assert I.tie_chains(zone, gathered, list(range(rows)), [I.TieSource("asked", "label", real["asked"], [], ["after", "before"], 9)])
    twin = {**real, **I.write_dates(zone, rows, real["patient"], given={"asked": real["asked"]}, seed=0)}
    twin.update(I.tied_again(zone, twin, rows, 0) if tied else {})
    late = [(_day(test) - _day(visit)) for visit, test in zip(twin["visit"], twin["test"]) if visit[11:13] == "23"]
    assert len(late) > 1200 and 0 not in late
    # ...drawn apart from the hour, as many as in the whole table (45 in 100); with why it was asked for, nearly all.
    assert sum(1 for days in late if days < 0) / len(late) > (0.9 if tied else 0.38)
    days = [[_day(test) - _day(visit) for visit, test in zip(table["visit"], table["test"])] for table in (real, twin)]
    for side in (-7, 0, 7):
        assert abs(days[0].count(side) - days[1].count(side)) < 0.04 * rows, side


def test_a_date_most_stays_hold_keeps_its_turn() -> None:
    """The discharge, held by all but a few stays, is not one of the dates written after the others; a transfer a third
    of the stays have, told by a label, still is."""
    real = _operated(1500, 7)
    r = random.Random(5)
    moved: "dict[str, str]" = {}
    for stay, a, b in zip(real["stay"], real["admission"], real["discharge"]):
        if stay not in moved:
            moved[stay] = _iso(datetime.date.fromordinal(r.randint(_day(a), _day(b)))) if b and r.random() < 0.33 else ""
    real["transfer"] = [moved[stay] for stay in real["stay"]]
    real["moved"] = ["yes" if cell else "no" for cell in real["transfer"]]
    dates, levels = _zones(real, "stay", words=("status", "urgent", "moved"), numbers=("nights",), tied=True)
    assert levels is not None and typing.cast("dict[str, object]", levels["filled_by"])["discharge"]
    assert L._drawn_after(levels, dates, L.STAY) == ["transfer"]


CONTACTS = ("visit", "diagnosis", "death", "contact")


def _followed(patients: int, seed: int, order: "tuple[str, ...]") -> "Columns":
    """A registry: visits between a diagnosis and a last contact, and a death within weeks of that contact for one
    patient in four."""
    r = random.Random(f"followed-{seed}")
    out: "Columns" = {name: [] for name in ("patient", *CONTACTS, "stage")}
    for who in range(patients):
        found = datetime.date(2015, 1, 1) + datetime.timedelta(days=r.randrange(1500))
        stage = r.randrange(1, 5)
        last = found + datetime.timedelta(days=int(r.expovariate(stage / 900)) + 30)
        died = last + datetime.timedelta(days=r.choice([0, 0, 0, 5, 20, 60])) if r.random() < 0.1 * stage else None
        for _visit in range(r.choice([1, 2, 3, 4, 6])):
            seen = found + datetime.timedelta(days=int((last - found).days * r.random()))
            for name, cell in (("patient", f"P{100000 + who}"), ("visit", _iso(seen)), ("diagnosis", _iso(found)),
                               ("death", _iso(died) if died else ""), ("contact", _iso(last)), ("stage", f"{stage}")):
                out[name].append(cell)
    return {name: out[name] for name in ("patient", *order, "stage")}


@pytest.mark.parametrize("order", [CONTACTS, ("death", "contact", "diagnosis", "visit"), ("visit", "diagnosis", "contact", "death")])
def test_a_death_is_drawn_from_the_last_contact_wherever_its_column_stands(order: "tuple[str, ...]") -> None:
    """The dead are lost to follow-up within days of their last contact, in the twin as in the table, whichever of the two
    columns the table writes first.

    MUTANT: `inside_levels._most_hold_first` answering the names as they stand -- the death, drawn from the last visit and
    moved behind the contact, stands four times as long after it."""
    real = _followed(1200, 3, order)
    dates, levels = _zones(real, words=("stage",), tied=True)
    assert levels is not None
    drawn = typing.cast("list[str]", typing.cast("dict[str, object]", levels["patients"])["order"])
    assert drawn.index("contact") < drawn.index("death")
    twin = _drawn(real, words=("stage",), tied=True)
    was, now = (_apart(table, "contact", "death", "patient") for table in (real, twin))
    assert len(now) == len(was) and min(now) >= 0
    assert abs(statistics.fmean(now) - statistics.fmean(was)) < 5
    assert abs(sum(1 for days in now if days == 0) / len(now) - sum(1 for days in was if days == 0) / len(was)) < 0.08
