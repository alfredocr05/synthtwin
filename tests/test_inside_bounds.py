"""The bounds between numbers of a row (lane CLOCK-1, `inside_bounds`): one number never past another, a count on one side of a cut.

A monitored series written as its summary (the first and last reading,
the lowest and the highest, the minutes under a threshold) obeys rules on
every real row: the first and the last lie between the lowest and the
highest, and minutes are counted under 65 exactly where the lowest is
under 65. The zone finds each such rule on the protected computer and the
twin holds it by exchanging cells between rows, so every column keeps
every value it had.

THE SWEEP. `_summary` writes one invented table a layout: readings to
the unit or to one decimal, empty summaries, a mean among the members, a
count under a low cut or over a high one, a flag of two levels set by a
cut. On a twin whose columns are each dealt at random over the rows -- a
twin that kept no rule at all -- every rule the real table holds must
hold after `held`, and each column must keep its cells. A pair whose
order only its two ranges make, and an order the real table breaks on one
row, are no rules. Every table here is built from a seed.
"""

from __future__ import annotations

import random

import pytest

from synthtwin import inside_bounds, inside_dates

ROWS = 3000
SEED = 20261202


def _summary(decimals: int = 0, empty: float = 0.0, mean: bool = False, over: bool = False, flag: bool = False,
             seed: int = SEED) -> "tuple[list[str], list[list[str]]]":
    """One invented table: a case, its minutes, a pressure series' first, last, lowest, highest (and mean), the minutes
    under 65 (or over 100 by the highest), and a flag set where the lowest fell under 60."""
    draw = random.Random(seed)
    header = ["case_ref", "minutes", "first", "last", "lowest", "highest"] + (["mean"] if mean else []) + [
        "minutes_over" if over else "minutes_under"] + (["low_flag"] if flag else [])
    rows: "list[list[str]]" = []
    for place in range(ROWS):
        minutes = max(20, int(draw.lognormvariate(4.5, 0.5)))
        level = draw.gauss(82, 9)
        series = [level]
        for _ in range(minutes - 1):
            series += [0.85 * series[-1] + 0.15 * 82 + draw.gauss(0, 4)]
        readings = [round(value, decimals) for value in series]
        lowest, highest = min(readings), max(readings)
        count = sum(1 for value in readings if (value > 100 if over else value < 65))
        written = [f"{value:.{decimals}f}" for value in (readings[0], readings[-1], lowest, highest)]
        if mean:
            written += [f"{sum(readings) / len(readings):.{decimals}f}"]
        cells = [f"K{100000 + place}", str(minutes)] + written + [str(count)]
        if flag:
            cells += ["Y" if lowest < 60 else "N"]
        if empty and draw.random() < empty:
            cells = cells[:2] + [""] * (len(cells) - 3) + [cells[-1]] if not flag else cells[:2] + [""] * (
                len(cells) - 4) + cells[-2:]
        rows += [cells]
    return header, rows


def _sources(header: "list[str]", rows: "list[list[str]]") -> "list[inside_dates.TieSource]":
    """The ties' sources the profile step hands the zone: each number held as values, each label as its levels."""
    at = inside_dates.tie_rows(len(rows))
    sources: "list[inside_dates.TieSource]" = []
    for k, name in enumerate(header):
        if name == "case_ref":
            continue
        cells = [row[k] for row in rows]
        if name == "low_flag":
            levels = sorted(set(cell for cell in cells if cell), key=lambda level: -cells.count(level))
            sources += [inside_dates.TieSource(name, "label", inside_dates.tie_held(cells, at, "label"), [], levels, k)]
        else:
            sources += [inside_dates.TieSource(name, "number", inside_dates.tie_held(cells, at, "number"), [], [], k)]
    return sources


def _columns(header: "list[str]", rows: "list[list[str]]") -> "dict[str, list[str]]":
    return {name: [row[k] for row in rows] for k, name in enumerate(header)}


def _value(cell: str) -> "float | None":
    return float(cell) if cell.strip() else None


def _broken(zone: "dict[str, object]", columns: "dict[str, list[str]]") -> int:
    """The rows breaking any order or cut of the zone, read from the cells as written."""
    rows = len(next(iter(columns.values())))
    broken = 0
    for row in range(rows):
        bad = False
        for first, second in zone["orders"]:  # type: ignore[union-attr]
            a, b = _value(columns[first][row]), _value(columns[second][row])
            if a is not None and b is not None and a > b:
                bad = True
        for cut in zone["cuts"]:  # type: ignore[union-attr]
            by = _value(columns[cut["by"]][row])
            cell = columns[cut["column"]][row]
            if by is None or not cell.strip():
                continue
            state = cell == cut["level"] if cut["level"] else float(cell) > 0
            past = by < cut["cut"] if cut["side"] == "below" else by > cut["cut"]
            if state != past:
                bad = True
        broken += bad
    return broken


def _shuffled(columns: "dict[str, list[str]]", names: "list[str]", seed: int = 7) -> "dict[str, list[str]]":
    draw = random.Random(seed)
    out = dict(columns)
    for name in names:
        cells = list(columns[name])
        draw.shuffle(cells)
        out[name] = cells
    return out


LAYOUTS = (
    {},
    {"decimals": 1},
    {"empty": 0.1},
    {"mean": True},
    {"over": True},
    {"flag": True},
)


@pytest.mark.parametrize("layout", LAYOUTS, ids=["units", "decimal", "empty", "mean", "over", "flag"])
def test_each_summary_layout_is_found_and_held_on_a_twin_that_kept_no_rule(layout: "dict[str, object]") -> None:
    header, rows = _summary(**layout)  # type: ignore[arg-type]
    zone = inside_bounds.zone_of(_sources(header, rows), len(rows))
    assert zone is not None
    orders = {tuple(pair) for pair in zone["orders"]}  # type: ignore[union-attr]
    # ...a series' mean stands far inside its lowest and highest: an order of the ranges, kept by the two distributions.
    for member in ("first", "last"):
        assert ("lowest", member) in orders and (member, "highest") in orders, orders
    cuts = {(cut["column"], cut["by"], cut["side"]) for cut in zone["cuts"]}  # type: ignore[union-attr]
    count = "minutes_over" if layout.get("over") else "minutes_under"
    assert (count, "highest" if layout.get("over") else "lowest", "above" if layout.get("over") else "below") in cuts
    if layout.get("flag"):
        assert ("low_flag", "lowest", "below") in cuts, cuts
    real = _columns(header, rows)
    assert _broken(zone, real) == 0
    names = inside_bounds.columns_of(zone)
    twin = _shuffled(real, names)
    assert _broken(zone, twin) > 0.2 * ROWS
    cells = {name: twin[name] for name in names}
    moved = inside_bounds.held(zone, cells, ROWS)
    after = dict(twin)
    after.update(moved)
    assert _broken(zone, after) == 0
    if layout.get("mean"):
        # ...a series' mean stands far inside its lowest and highest, never on them: an order of the two ranges, which a
        # twin dealt at random over the rows crosses on a few rows only.
        outside = [row for row in range(ROWS) if after["mean"][row] and not float(after["lowest"][row]) <= float(
            after["mean"][row]) <= float(after["highest"][row])]
        assert len(outside) <= 0.01 * ROWS, len(outside)
    # ...every column of an order keeps every cell it had: only the rows change; a count of a cut keeps every cell but
    # on the rows its two sides' numbers differ by (a twin dealt at random: a few dozen of 3,000).
    for name in moved:
        if name in [cut["column"] for cut in zone["cuts"]]:  # type: ignore[union-attr]
            changed = sum(1 for a, b in zip(sorted(moved[name]), sorted(twin[name])) if a != b)
            assert changed <= 0.05 * ROWS, (name, changed)
        else:
            assert sorted(moved[name]) == sorted(twin[name]), name


def test_an_order_only_its_two_ranges_make_and_one_broken_on_a_row_are_no_rules() -> None:
    header, rows = _summary()
    # ...a weight near 300 above every pressure: an order of the two ranges, no rule of the rows, which a twin keeps by
    # its two distributions alone; and the lowest above the first on one row whose last stands well above both.
    draw = random.Random(5)
    header = header + ["weight"]
    rows = [row + [f"{draw.gauss(300, 10):.0f}"] for row in rows]
    first, last, lowest = header.index("first"), header.index("last"), header.index("lowest")
    row = [k for k in range(ROWS) if float(rows[k][last]) >= float(rows[k][first]) + 2.0][0]
    rows[row][lowest] = str(float(rows[row][first]) + 1.0)
    zone = inside_bounds.zone_of(_sources(header, rows), len(rows))
    assert zone is not None
    orders = {tuple(pair) for pair in zone["orders"]}  # type: ignore[union-attr]
    assert not [pair for pair in orders if "weight" in pair], orders
    assert ("lowest", "first") not in orders, orders
    assert ("lowest", "last") in orders, orders


def test_the_exchanges_move_the_fewest_rows_and_the_nearest_values() -> None:
    header, rows = _summary()
    zone = inside_bounds.zone_of(_sources(header, rows), len(rows))
    assert zone is not None
    real = _columns(header, rows)
    # ...a twin that breaks the rules on a few rows only (900 rows' lowest values dealt among them again, so the column
    # keeps its cells): the rows the exchanges move are few beside them.
    twin = dict(real)
    lowest = list(real["lowest"])
    draw = random.Random(3)
    spoiled = draw.sample(range(ROWS), 900)
    dealt = [lowest[row] for row in spoiled]
    draw.shuffle(dealt)
    for at, row in enumerate(spoiled):
        lowest[row] = dealt[at]
    twin["lowest"] = lowest
    past = [row for row in range(ROWS)
            if float(lowest[row]) > min(float(real["first"][row]), float(real["last"][row]))]
    assert len(past) > 10
    moved = inside_bounds.held(zone, {name: twin[name] for name in inside_bounds.columns_of(zone)}, ROWS)
    after = dict(twin)
    after.update(moved)
    assert _broken(zone, after) == 0
    # ...each row out of order exchanged with one other row: two rows moved for each, no more.
    changed = [row for row in range(ROWS) if after["lowest"][row] != twin["lowest"][row]]
    assert len(changed) <= 2 * len(past), (len(changed), len(past))


def test_the_twin_is_the_same_for_the_same_zone_and_cells() -> None:
    header, rows = _summary(mean=True)
    zone = inside_bounds.zone_of(_sources(header, rows), len(rows))
    assert zone is not None
    twin = _shuffled(_columns(header, rows), inside_bounds.columns_of(zone))
    one = inside_bounds.held(zone, {name: list(twin[name]) for name in inside_bounds.columns_of(zone)}, ROWS)
    two = inside_bounds.held(zone, {name: list(twin[name]) for name in inside_bounds.columns_of(zone)}, ROWS)
    assert one == two


def test_a_row_no_exchange_mends_takes_its_bound_in_the_later_column() -> None:
    header, rows = _summary()
    zone = inside_bounds.zone_of(_sources(header, rows), len(rows))
    assert zone is not None
    real = _columns(header, rows)
    # ...three first readings past every highest reading the twin holds: no row's highest can be traded to them.
    twin = dict(real)
    first = list(real["first"])
    for row in (5, 50, 500):
        first[row] = "200"
    twin["first"] = first
    moved = inside_bounds.held(zone, {name: twin[name] for name in inside_bounds.columns_of(zone)}, ROWS)
    after = dict(twin)
    after.update(moved)
    assert _broken(zone, after) == 0
    assert [after["highest"][row] for row in (5, 50, 500)] == ["200", "200", "200"]
    assert after["first"] == first


def test_the_orders_switch_off_keeps_the_cuts(monkeypatch: pytest.MonkeyPatch) -> None:
    header, rows = _summary()
    monkeypatch.setattr(inside_bounds, "ORDERS_HELD", False)
    zone = inside_bounds.zone_of(_sources(header, rows), len(rows))
    assert zone is not None and zone["orders"] == [] and zone["cuts"]
    twin = _shuffled(_columns(header, rows), inside_bounds.columns_of(zone))
    moved = inside_bounds.held(zone, {name: twin[name] for name in inside_bounds.columns_of(zone)}, ROWS)
    assert sorted(moved) == ["minutes_under"]


def test_the_switch_off_finds_nothing_and_moves_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    header, rows = _summary()
    zone = inside_bounds.zone_of(_sources(header, rows), len(rows))
    assert zone is not None
    monkeypatch.setattr(inside_bounds, "BOUNDS_HELD", False)
    assert inside_bounds.zone_of(_sources(header, rows), len(rows)) is None
    assert inside_bounds.columns_of(zone) == []
    assert inside_bounds.held(zone, {}, ROWS) == {}


def test_the_zone_is_a_model_never_a_value_of_a_row() -> None:
    header, rows = _summary(flag=True)
    zone = inside_bounds.zone_of(_sources(header, rows), len(rows))
    assert zone is not None
    assert sorted(zone) == ["cuts", "order", "orders", "version"]
    for cut in zone["cuts"]:  # type: ignore[union-attr]
        assert sorted(cut) == ["by", "column", "cut", "level", "other", "side"]
        # ...a cut is the middle of the two real values either side of it, never a value of a row.
        values = {float(row[header.index(cut["by"])]) for row in rows}
        assert cut["cut"] not in values


def test_three_rows_trade_around_where_no_two_can() -> None:
    # ...row 0 holds 10 in a room up to 5; row 1's 4 fits it, but row 1's room (up to 6) cannot take 10; row 2's room
    # takes 10 and its 6 fits row 1: row 0 takes 4, row 1 takes 6, row 2 takes 10.
    cells = ["10", "4", "6"]
    values: "list[float | None]" = [10.0, 4.0, 6.0]
    highs: "list[list[float | None]]" = [[5.0, 6.0, 100.0]]
    moved = inside_bounds._exchanged(cells, values, [], highs)
    assert moved == 1 and cells == ["4", "6", "10"], (moved, cells)


def test_two_rows_exchange_where_each_takes_the_other_s_value() -> None:
    # ...row 0 holds 10 in a room up to 5; row 1 holds 4 in a room up to 20: the two exchange, nothing else moves.
    cells = ["10", "4", "7"]
    values: "list[float | None]" = [10.0, 4.0, 7.0]
    highs: "list[list[float | None]]" = [[5.0, 20.0, 7.0]]
    moved = inside_bounds._exchanged(cells, values, [], highs)
    assert moved == 1 and cells == ["4", "10", "7"], (moved, cells)


def test_a_column_each_person_holds_one_value_of_is_never_exchanged() -> None:
    header, rows = _summary()
    zone = inside_bounds.zone_of(_sources(header, rows), len(rows))
    assert zone is not None
    twin = _shuffled(_columns(header, rows), inside_bounds.columns_of(zone))
    cells = {name: twin[name] for name in inside_bounds.columns_of(zone)}
    moved = inside_bounds.held(zone, cells, ROWS, exclude={"lowest", "highest"})
    assert "lowest" not in moved and "highest" not in moved and "minutes_under" in moved, sorted(moved)


def test_an_order_is_a_rule_of_the_rows_where_they_reach_its_edge_or_would_cross_it() -> None:
    # ...the methods-like cohort: an age never above a systolic pressure on 20,000 rows, no row equal, one pair in about
    # 1,400 drawn apart crossing: an order of the two ranges. A summary's lowest equal to its first on 600 rows, and a
    # pair drawn apart crossing on 60 of 20,000 rows: rules of the rows.
    assert not inside_bounds._a_rule(20_000, 0, 0.0007)
    assert inside_bounds._a_rule(20_000, 600, 0.036)
    assert inside_bounds._a_rule(20_000, 12, 0.0)
    assert inside_bounds._a_rule(20_000, 0, 0.003)


def test_the_generate_step_reads_the_relations_zone_s_own_row_level() -> None:
    from synthtwin import cli, inside_relations

    assert cli._ROW_LEVEL == inside_relations.ROW
