"""The stored durations of the dates zone (lane CLOCK-1): a number of the row equal to the gap between two of its dates.

An anaesthesia record writes its clocks and beside them the minutes it
computed from two of them; a stay writes its two days and the days it
lasted. The zone finds each such number on the protected computer
(`inside_dates.durations_of`) and the twin places the later date by the
twin's own number (`inside_dates.durations_held`), so the stored number and
the gap recomputed from the clocks agree on the twin wherever they agree on
the real table, and the number itself is never written.

THE SWEEP. `_layout` writes one invented table a layout: the unit
(minutes, seconds, hours to two decimals, days of date-only columns, a
stay counted with both its ends, calendar days of clocked dates), the
rounding (clocks to the second, minutes rounded or cut down), the path
(the end chained straight to the start, through a date between them, two
dates chained to a planned time but not to each other, the number written
start less end), cells left empty, and a share of stale numbers. Each
layout's rule must be found with its unit, rounding and one; on a twin
whose numbers are dealt at random against the clocks -- the hardest case,
a twin that kept nothing of the rule -- the rule must hold on the share of
rows the real table holds it on, every ordering of the real table kept and
the number untouched. Every table here is built from a seed; no value
comes from any table.
"""

from __future__ import annotations

import datetime
import random

import pytest

from synthtwin import inside_dates

ROWS = 3000
SEED = 20261201


def _stamp(moment: datetime.datetime, seconds: bool) -> str:
    return moment.strftime("%Y-%m-%d %H:%M:%S" if seconds else "%Y-%m-%d %H:%M")


def _layout(unit: str, path: str = "direct", empty: float = 0.0, stale: float = 0.0, after: bool = False,
            no_end: float = 0.0, disorder: float = 0.0, seed: int = SEED) -> "tuple[list[str], list[list[str]]]":
    """One invented table: an anchor, a start, a date between, an end, the stored number, and an unrelated number.

    `unit`: "minute" (clocks to the minute), "floor" or "round" (clocks to
    the second, whole minutes cut down or rounded), "second", "hour" (hours
    to two decimals), "day" (date-only columns), "both_ends" (days plus
    one), "calendar" (clocked dates, their days apart). `path`: "direct"
    (the end chained to the start), "between" (through a date between
    them), "siblings" (start and end each chained to the anchor, not to
    each other), "reversed" (the number written start less end). `empty`:
    the share of rows whose number is empty. `stale`: the share whose
    number is off by one to five units (a number not computed again after
    a clock was corrected). `after`: a date chained after the end (the
    patient out of recovery after out of room). `no_end`: the share of rows
    whose end clock is empty (an event never timed). `disorder`: the share
    of rows whose date between is written before the start (clocks the
    source does not keep in order)."""
    draw = random.Random(seed)
    seconds = unit in ("floor", "round", "second")
    dated_only = unit in ("day", "both_ends")
    header = ["case_ref", "anchor", "start", "between", "end", "stored", "age"]
    rows: "list[list[str]]" = []
    for place in range(ROWS):
        day = datetime.datetime(2023, 1, 2) + datetime.timedelta(days=draw.randrange(600))
        anchor = day.replace(hour=draw.choice((7, 8, 9, 12)), minute=draw.choice((0, 15, 30)))
        if dated_only:
            anchor = day
            start = anchor + datetime.timedelta(days=draw.randrange(0, 3))
            between = start + datetime.timedelta(days=draw.randrange(0, 4))
            end = between + datetime.timedelta(days=max(0, int(draw.lognormvariate(1.0, 0.8))))
        else:
            jitter = datetime.timedelta(seconds=draw.randrange(60)) if seconds else datetime.timedelta(0)
            start = anchor + datetime.timedelta(minutes=max(1, int(draw.gauss(15, 8)))) + jitter
            between = start + datetime.timedelta(minutes=max(2, int(draw.gauss(20, 6))),
                                                 seconds=draw.randrange(60) if seconds else 0)
            longer = 60 * 24 * 3 if unit == "calendar" else 0
            end = between + datetime.timedelta(minutes=max(5, int(draw.lognormvariate(4.3, 0.6))) + draw.randrange(
                longer + 1), seconds=draw.randrange(60) if seconds else 0)
        if disorder and draw.random() < disorder and not dated_only:
            between = start - datetime.timedelta(minutes=draw.randint(1, 30))
        if path == "siblings":
            # ...the end chained to the anchor (its gap to the anchor tighter than to the start), not to the start.
            end = anchor + (end - start) // 8 + datetime.timedelta(minutes=30)
            if end <= start:
                end = start + datetime.timedelta(minutes=1)
        gap = end - start
        if unit in ("minute", "floor"):
            value = str(int(gap.total_seconds() // 60))
        elif unit == "round":
            value = str(int(gap.total_seconds() / 60 + 0.5))
        elif unit == "second":
            value = str(int(gap.total_seconds()))
        elif unit == "hour":
            value = f"{gap.total_seconds() / 3600:.2f}"
        elif unit == "day":
            value = str(gap.days)
        elif unit == "both_ends":
            value = str(gap.days + 1)
        else:
            value = str((end.date() - start.date()).days)
        if path == "reversed":
            value = value[1:] if value.startswith("-") else ("-" + value if value not in ("0", "0.00") else value)
        if stale and draw.random() < stale:
            value = str(int(float(value)) + draw.randint(1, 5))
        if empty and draw.random() < empty:
            value = ""
        no_end_here = bool(no_end) and draw.random() < no_end
        if dated_only:
            cells = [anchor.strftime("%Y-%m-%d"), start.strftime("%Y-%m-%d"), between.strftime("%Y-%m-%d"),
                     end.strftime("%Y-%m-%d")]
        else:
            cells = [_stamp(anchor, False), _stamp(start, seconds), _stamp(between, seconds), _stamp(end, seconds)]
        if no_end_here:
            cells[3] = ""
        extra: "list[str]" = []
        if after:
            later = end + datetime.timedelta(minutes=max(10, int(draw.gauss(60, 20))))
            extra = [later.strftime("%Y-%m-%d") if dated_only else _stamp(later, seconds)]
        rows += [[f"C{100000 + place}"] + cells + [value, str(int(draw.gauss(60, 14)))] + extra]
    if after:
        header = header + ["recovered"]
    if path == "between":
        return header, rows
    # ...every other path leaves the date between out, so the end is chained straight to the start.
    keep = [0, 1, 2, 4, 5, 6] + ([7] if after else [])
    return [header[k] for k in keep], [[row[k] for k in keep] for row in rows]


def _zone_of(header: "list[str]", rows: "list[list[str]]") -> "tuple[dict[str, object], list[dict[str, object]]]":
    """The dates zone of a table (the census, its zone and its stored durations), as the profile step builds it."""
    columns = {name: [row[k] for row in rows] for k, name in enumerate(header)}
    gathered = inside_dates.census("", {}, ("case_ref",))
    for name in header:
        inside_dates.take_column(gathered, name, columns[name])
    zone = inside_dates.zone_of(gathered)
    at = inside_dates.tie_rows(len(rows))
    sources = [inside_dates.TieSource(name, "number", inside_dates.tie_held(columns[name], at, "number"), [], [], k)
               for k, name in enumerate(header) if name not in gathered.days_of and name != "case_ref"]
    rules = inside_dates.durations_of(zone, gathered, at, sources)
    if rules:
        zone["durations"] = rules
    return zone, rules


def _gap_in(rule: "dict[str, object]", start: str, end: str) -> "float | None":
    """A row's gap in the rule's unit as a reader recomputes it from the two cells as written."""
    forms = ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d")
    moments = []
    for cell in (start, end):
        found = None
        for form in forms:
            try:
                found = datetime.datetime.strptime(cell, form)
                break
            except ValueError:
                continue
        if found is None:
            return None
        moments += [found]
    unit = rule["unit"]
    if unit == "calendar":
        return float((moments[1].date() - moments[0].date()).days)
    ticks = {"minute": 60, "second": 1, "hour": 3600, "day": 86400}[unit]  # type: ignore[index]
    return (moments[1] - moments[0]).total_seconds() / ticks


def _agreement(rule: "dict[str, object]", columns: "dict[str, list[str]]") -> "tuple[int, int]":
    """(rows whose number the rule reads back from its two dates, rows holding the number and both dates)."""
    held = read = 0
    first, second = (rule["start"], rule["end"]) if rule["sign"] == 1 else (rule["end"], rule["start"])
    for value_cell, start, end in zip(columns[rule["column"]], columns[first], columns[second]):  # type: ignore[index]
        if not value_cell.strip() or not start or not end:
            continue
        gap = _gap_in(rule, start, end)
        if gap is None:
            continue
        read += 1
        held += inside_dates._held_as(float(value_cell), gap, rule["mode"], rule["places"], rule["offset"])  # type: ignore[arg-type]
    return held, read


def _twin_of(header: "list[str]", rows: "list[list[str]]", zone: "dict[str, object]",
             seed: int = 5) -> "tuple[dict[str, list[str]], dict[str, list[str]]]":
    """A twin that kept nothing of the rule (the stored numbers dealt at random over the rows), and the same twin
    after `durations_held`: (before, after), each every column's cells."""
    columns = {name: [row[k] for row in rows] for k, name in enumerate(header)}
    shuffled = list(columns["stored"])
    random.Random(seed).shuffle(shuffled)
    columns["stored"] = shuffled
    cells = {name: list(columns[name]) for name in inside_dates.duration_columns(zone) if name in columns}
    moved = inside_dates.durations_held(zone, cells, len(rows), seed)
    after = dict(columns)
    after.update(moved)
    return columns, after


def _ordered(zone: "dict[str, object]", columns: "dict[str, list[str]]") -> int:
    """The rows breaking an ordering the real table never breaks (the zone's `orders`)."""
    broken = 0
    for first, second in zone["orders"]:  # type: ignore[union-attr]
        for a, b in zip(columns[first], columns[second]):
            if a and b and a > b:
                broken += 1
    return broken


LAYOUTS = (
    ("minute", "direct", "minute", "round", 0, 1),
    ("floor", "direct", "minute", "floor", 0, 1),
    ("round", "direct", "minute", "round", 0, 1),
    ("second", "direct", "second", "round", 0, 1),
    ("hour", "direct", "hour", "round", 0, 1),
    ("day", "direct", "day", "round", 0, 1),
    ("both_ends", "direct", "day", "round", 1, 1),
    ("calendar", "direct", "calendar", "round", 0, 1),
    ("minute", "between", "minute", "round", 0, 1),
    ("minute", "siblings", "minute", "round", 0, 1),
    ("minute", "reversed", "minute", "round", 0, -1),
)


@pytest.mark.parametrize("unit,path,read_unit,mode,offset,sign", LAYOUTS)
def test_each_layout_of_a_stored_duration_is_found_and_held_on_a_twin_that_kept_nothing_of_it(
        unit: str, path: str, read_unit: str, mode: str, offset: int, sign: int) -> None:
    header, rows = _layout(unit, path)
    zone, rules = _zone_of(header, rows)
    stored = [rule for rule in rules if rule["column"] == "stored"]
    assert len(stored) == 1, rules
    rule = stored[0]
    assert (rule["unit"], rule["offset"], rule["sign"]) == (read_unit, offset, sign), rule
    if unit in ("floor", "round"):
        assert rule["mode"] == mode, rule
    assert rule["share"] == 1_000_000, rule
    assert not [other for other in rules if other["column"] == "age"], rules
    before, after = _twin_of(header, rows, zone)
    held_before, read_before = _agreement(rule, before)
    held_after, read_after = _agreement(rule, after)
    # ...a twin that kept nothing of it (a stay of a few calendar days agrees by chance on a quarter of its rows).
    assert held_before < 0.4 * read_before, (held_before, read_before)
    assert held_after == read_after > 0.9 * ROWS, (held_after, read_after)
    # ...the number never written, the start never moved, and no ordering of the real table broken.
    assert after["stored"] == before["stored"]
    assert after[rule["start"]] == before[rule["start"]]  # type: ignore[index]
    assert _ordered(zone, after) == 0


def test_the_path_through_a_date_between_moves_the_link_whose_gaps_spread_most() -> None:
    header, rows = _layout("minute", "between")
    zone, rules = _zone_of(header, rows)
    rule = [each for each in rules if each["column"] == "stored"][0]
    assert rule["path"] == ["start", "between", "end"], rule
    # ...the end's gap (minutes of an operation, spread wide) takes the difference, not the short step before it.
    assert rule["absorber"] == 1, rule
    before, after = _twin_of(header, rows, zone)
    # ...the date between moves only on the rows where the operation would fall under its shortest real length: the
    # rest is spread there over the step before it.
    kept = sum(1 for a, b in zip(after["between"], before["between"]) if a == b)
    assert kept > 0.97 * ROWS, kept
    assert sum(1 for a, b in zip(after["end"], before["end"]) if a != b) > 0.8 * ROWS
    # ...and no link falls under the shortest gap the zone draws for it, where the other link has room to take it.
    floors = rule["floors"]
    short = [row for row in range(ROWS)
             if _minutes_apart(after["start"][row], after["between"][row]) * 60e9 < floors[0]  # type: ignore[index]
             or _minutes_apart(after["between"][row], after["end"][row]) * 60e9 < floors[1]]  # type: ignore[index]
    assert not short, len(short)


def test_a_number_empty_on_some_rows_is_held_on_every_row_that_holds_it() -> None:
    header, rows = _layout("minute", "direct", empty=0.1)
    zone, rules = _zone_of(header, rows)
    rule = [each for each in rules if each["column"] == "stored"][0]
    _before, after = _twin_of(header, rows, zone)
    held, read = _agreement(rule, after)
    assert held == read and 0.85 * ROWS < read < 0.95 * ROWS, (held, read)


def test_a_rule_the_real_table_breaks_on_some_rows_is_held_on_as_many_twin_rows() -> None:
    header, rows = _layout("minute", "direct", stale=0.05)
    zone, rules = _zone_of(header, rows)
    rule = [each for each in rules if each["column"] == "stored"][0]
    real_share = int(rule["share"]) / 1_000_000  # type: ignore[call-overload]
    assert 0.93 < real_share < 0.97, rule
    _before, after = _twin_of(header, rows, zone)
    held, read = _agreement(rule, after)
    assert abs(held / read - real_share) < 0.02, (held, read, real_share)


def test_a_number_the_dates_do_not_give_is_no_stored_duration() -> None:
    header, rows = _layout("minute", "direct", stale=0.6)
    _zone, rules = _zone_of(header, rows)
    assert not [rule for rule in rules if rule["column"] == "stored"], rules
    assert not [rule for rule in rules if rule["column"] == "age"], rules


def test_the_twin_is_the_same_for_the_same_zone_cells_and_seed() -> None:
    header, rows = _layout("minute", "between")
    zone, _rules = _zone_of(header, rows)
    _one_before, one = _twin_of(header, rows, zone, seed=5)
    _two_before, two = _twin_of(header, rows, zone, seed=5)
    assert one == two


def test_the_switch_off_finds_nothing_and_moves_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    header, rows = _layout("minute", "direct")
    zone, rules = _zone_of(header, rows)
    assert rules
    monkeypatch.setattr(inside_dates, "DURATIONS_HELD", False)
    _zone_off, rules_off = _zone_of(header, rows)
    assert rules_off == []
    assert inside_dates.duration_columns(zone) == []
    assert inside_dates.durations_held(zone, {}, ROWS, 5) == {}


def test_the_rule_is_a_model_never_a_value_of_a_row() -> None:
    header, rows = _layout("hour", "between")
    zone, rules = _zone_of(header, rows)
    rule = [each for each in rules if each["column"] == "stored"][0]
    assert sorted(rule) == ["absorber", "ceilings", "column", "end", "floors", "free", "mode", "offset", "path",
                            "places", "share", "sign", "start", "step", "unit"], sorted(rule)
    # ...each link's range is two points of the zone's own quantile function of that link's gaps, nothing else.
    columns = zone["columns"]
    for at, name in enumerate(rule["path"][1:]):  # type: ignore[index]
        grid = columns[name]["chain"]["grid"]  # type: ignore[index]
        assert rule["floors"][at] == grid[0] * 1  # type: ignore[index]
        assert rule["ceilings"][at] == grid[-1] * 1  # type: ignore[index]


def _minutes_apart(first: str, second: str) -> float:
    form = "%Y-%m-%d %H:%M"
    return (datetime.datetime.strptime(second, form) - datetime.datetime.strptime(first, form)).total_seconds() / 60


def test_a_date_chained_after_the_placed_one_moves_with_it_its_own_gap_kept() -> None:
    header, rows = _layout("minute", "direct", after=True)
    zone, rules = _zone_of(header, rows)
    assert [rule for rule in rules if rule["column"] == "stored"]
    assert zone["columns"]["recovered"]["chain"]["reference"] == "end"  # type: ignore[index]
    before, after = _twin_of(header, rows, zone)
    assert sum(1 for a, b in zip(after["end"], before["end"]) if a != b) > 0.8 * ROWS
    gaps_before = [_minutes_apart(e, r) for e, r in zip(before["end"], before["recovered"])]
    gaps_after = [_minutes_apart(e, r) for e, r in zip(after["end"], after["recovered"])]
    assert gaps_after == gaps_before


def test_a_row_whose_placed_date_would_break_an_ordering_or_leave_its_months_keeps_its_dates() -> None:
    header, rows = _layout("minute", "siblings")
    zone, rules = _zone_of(header, rows)
    rule = [each for each in rules if each["column"] == "stored"][0]
    assert rule["path"] == ["anchor", "end"] and rule["start"] == "start", rule
    assert ["start", "end"] in zone["orders"], zone["orders"]  # type: ignore[operator]
    columns = {name: [row[k] for row in rows] for k, name in enumerate(header)}
    stored = list(columns["stored"])
    # ...a number that would put the end before its start (an ordering the real table never breaks), and one that would
    # put it two years on, past the column's last month: those rows keep their dates; every other row is placed.
    for row in range(0, 40):
        stored[row] = "-30"
    for row in range(40, 80):
        stored[row] = "1000000"
    columns["stored"] = stored
    cells = {name: list(columns[name]) for name in inside_dates.duration_columns(zone)}
    moved = inside_dates.durations_held(zone, cells, ROWS, 5)
    after = dict(columns)
    after.update(moved)
    assert after["end"][:80] == columns["end"][:80]
    assert _ordered(zone, after) == 0
    held, read = _agreement(rule, after)
    assert held == read - 80, (held, read)


def test_an_empty_clock_stays_empty_and_the_rule_is_read_only_where_both_clocks_are_written() -> None:
    header, rows = _layout("minute", "direct", no_end=0.15)
    zone, rules = _zone_of(header, rows)
    rule = [each for each in rules if each["column"] == "stored"][0]
    assert rule["share"] == 1_000_000, rule
    before, after = _twin_of(header, rows, zone)
    assert [cell == "" for cell in after["end"]] == [cell == "" for cell in before["end"]]
    held, read = _agreement(rule, after)
    assert held == read and 0.8 * ROWS < read < 0.9 * ROWS, (held, read)


def test_clocks_the_source_writes_out_of_order_are_never_put_in_order() -> None:
    header, rows = _layout("minute", "between", disorder=0.3)
    zone, rules = _zone_of(header, rows)
    rule = [each for each in rules if each["column"] == "stored"][0]
    assert ["start", "between"] not in zone["orders"], zone["orders"]  # type: ignore[operator]
    real = {name: [row[k] for row in rows] for k, name in enumerate(header)}
    before, after = _twin_of(header, rows, zone)
    held, read = _agreement(rule, after)
    assert held == read, (held, read)

    def backwards(columns: "dict[str, list[str]]") -> float:
        return sum(1 for a, b in zip(columns["start"], columns["between"]) if b < a) / ROWS

    # ...the share of rows whose date between stands before the start stays the real table's (the twin here is the real
    # table's own clocks, its numbers dealt at random), never pushed to nought.
    assert abs(backwards(after) - backwards(real)) < 0.02, (backwards(after), backwards(real))


def test_a_date_another_zone_writes_is_never_moved() -> None:
    header, rows = _layout("minute", "direct", after=True)
    zone, _rules = _zone_of(header, rows)
    columns = {name: [row[k] for row in rows] for k, name in enumerate(header)}
    shuffled = list(columns["stored"])
    random.Random(5).shuffle(shuffled)
    columns["stored"] = shuffled
    cells = {name: list(columns[name]) for name in inside_dates.duration_columns(zone)}
    # ...the date chained after the placed one written by another zone's rule (a keyed table's clock): the rule stands.
    assert inside_dates.durations_held(zone, cells, ROWS, 5, exclude={"recovered"}) == {}
    assert sorted(inside_dates.durations_held(zone, cells, ROWS, 5)) == ["end", "recovered"]


def test_calendar_days_of_stamps_written_with_offsets_are_read_on_the_days_as_written() -> None:
    import health_zoo

    # ...the zoo's encounters export: admissions and discharges written with their offsets across daylight saving, and
    # the stay's days counted on the days as written (an instant's own day would differ near midnight).
    table = [each for each in health_zoo.catalogue() if each.name == "encounters"][0]
    header, rows = table.build(ROWS, health_zoo.seed_of(table))
    columns = {name: [row[k] for row in rows] for k, name in enumerate(header)}
    gathered = inside_dates.census(table.person, {}, (header[0],))
    for name in header:
        inside_dates.take_column(gathered, name, columns[name])
    zone = inside_dates.zone_of(gathered)
    at = inside_dates.tie_rows(ROWS)
    source = inside_dates.TieSource("stay_days", "number", inside_dates.tie_held(columns["stay_days"], at, "number"),
                                    [], [], header.index("stay_days"))
    rules = inside_dates.durations_of(zone, gathered, at, [source])
    assert [(rule["column"], rule["unit"], rule["share"]) for rule in rules] == [("stay_days", "calendar", 1_000_000)]
    zone["durations"] = rules

    def written_days(cells: "dict[str, list[str]]") -> float:
        return sum(1 for a, b, n in zip(cells["admit_ts"], cells["discharge_ts"], cells["stay_days"])
                   if (datetime.date.fromisoformat(b[:10]) - datetime.date.fromisoformat(a[:10])).days == int(n)) / ROWS

    twin = dict(columns)
    shuffled = list(columns["stay_days"])
    random.Random(4).shuffle(shuffled)
    twin["stay_days"] = shuffled
    moved = inside_dates.durations_held(zone, {name: list(twin[name]) for name in inside_dates.duration_columns(zone)},
                                        ROWS, 3)
    twin.update(moved)
    assert written_days(twin) > 0.995, written_days(twin)


def test_two_durations_on_one_chain_each_hold_the_shorter_first() -> None:
    import across_rows_zoo

    # ...the case's minutes in room (in room to out of room) and its anaesthesia minutes (anaesthesia start to out of
    # room): the shorter path is placed first and its links held; the longer takes the one link left to it, so placing
    # it moves the anaesthesia start and every clock after it alike, the anaesthesia minutes kept.
    header, rows = across_rows_zoo.case_clocks(ROWS, SEED)
    stamp = "%Y-%m-%d %H:%M"
    at_start, at_out = header.index("anaesthesia_start"), header.index("out_room")
    header = header + ["anaesthesia_min"]
    rows = [row + [str(int((datetime.datetime.strptime(row[at_out], stamp)
                            - datetime.datetime.strptime(row[at_start], stamp)).total_seconds() // 60))]
            for row in rows]
    zone, rules = _zone_of(header, rows)
    found = {rule["column"]: rule for rule in rules}
    assert {"case_min", "anaesthesia_min", "late_start_min"} <= set(found), sorted(found)
    assert found["case_min"]["free"] == [0] and found["case_min"]["absorber"] == 0, found["case_min"]
    columns = {name: [row[k] for row in rows] for k, name in enumerate(header)}
    # ...a twin whose two numbers were dealt together over the rows (their own relation kept, not the clocks').
    order = list(range(ROWS))
    random.Random(9).shuffle(order)
    for name in ("case_min", "anaesthesia_min"):
        columns[name] = [columns[name][k] for k in order]
    cells = {name: list(columns[name]) for name in inside_dates.duration_columns(zone)}
    moved = inside_dates.durations_held(zone, cells, ROWS, 5)
    after = dict(columns)
    after.update(moved)
    for name in ("case_min", "anaesthesia_min", "late_start_min"):
        held, read = _agreement(found[name], after)
        assert held == read == ROWS, (name, held, read)
    assert _ordered(zone, after) == 0


@pytest.mark.parametrize("unit", ["minute", "second", "day"])
def test_a_moved_date_is_written_as_the_whole_column_s_spelling_would_write_it(unit: str,
                                                                              monkeypatch: pytest.MonkeyPatch) -> None:
    # ...a column of one plain layout writes only its moved rows again; the column spelled again whole writes the
    # same cells, byte for byte.
    header, rows = _layout(unit, "between", after=True)
    zone, _rules = _zone_of(header, rows)
    columns = {name: [row[k] for row in rows] for k, name in enumerate(header)}
    shuffled = list(columns["stored"])
    random.Random(5).shuffle(shuffled)
    columns["stored"] = shuffled
    quick = inside_dates.durations_held(zone, {name: list(columns[name]) for name in
                                               inside_dates.duration_columns(zone)}, ROWS, 5)
    assert quick
    monkeypatch.setattr(inside_dates, "_moved_in_layout", lambda cells, original, moved: None)
    whole = inside_dates.durations_held(zone, {name: list(columns[name]) for name in
                                               inside_dates.duration_columns(zone)}, ROWS, 5)
    assert quick == whole


def test_a_count_of_few_values_is_never_read_as_a_gap_of_days() -> None:
    import across_rows_zoo

    # ...the case table's minutes under 65 (nought on half its rows, one or two on many) beside clocks hours apart:
    # read in days or calendar days every gap is nought or one, and the count agrees with it by chance on most rows.
    # It is no stored duration, and the search reads it on every row of no pair.
    header, rows = across_rows_zoo.case_clocks(ROWS, SEED)
    calls: "list[int]" = []
    original = inside_dates._decimals_of

    def counted(values: "list[float]") -> int:
        calls.append(len(values))
        return original(values)

    inside_dates._decimals_of = counted
    try:
        _zone, rules = _zone_of(header, rows)
    finally:
        inside_dates._decimals_of = original
    assert sorted(rule["column"] for rule in rules) == ["case_min", "late_start_min"], rules
    assert len(calls) <= 4, len(calls)


def test_hours_of_a_short_operation_written_to_the_quarter_are_found() -> None:
    # ...hours to two decimals of operations of 35 to 80 minutes: every whole hour is one, and the
    # different numbers (0.55, 1.25 ...) are what the screen reads.
    draw = random.Random(SEED)
    header = ["case_ref", "start", "end", "hours"]
    rows: "list[list[str]]" = []
    for place in range(ROWS):
        start = datetime.datetime(2023, 1, 2, 7) + datetime.timedelta(days=draw.randrange(600),
                                                                       minutes=draw.randrange(600))
        end = start + datetime.timedelta(minutes=draw.randint(35, 80))
        rows += [[f"C{100000 + place}", _stamp(start, False), _stamp(end, False),
                  f"{(end - start).total_seconds() / 3600:.2f}"]]
    _zone, rules = _zone_of(header, rows)
    assert [(rule["column"], rule["unit"], rule["share"]) for rule in rules] == [("hours", "hour", 1_000_000)], rules
