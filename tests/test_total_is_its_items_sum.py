"""Gate file of lane VALUES, item 3: a score total stays equal to the sum of its items on a twin drawn from the inside record.

THE DEFECT (release 40c's catalogue, kind `promis_phq9`, 20,000 rows on the
shipped route). The nine PHQ-9 items and their total are drawn by the relations
zone, the total from its fitted relation to the items: every distribution and
the correlation with the sum (0.996) were kept, but the total was not the sum
of its items on 1,380 rows (6.9 %). A script that asserts the total against its
items stopped on the twin.

THE FIX (`inside_bounds._sums`, `_sums_held`; the bounds zone of lane CLOCK-1):
the record keeps, as a rule naming columns and never a value, a whole-number
column equal on every row to the sum of the whole-number columns written right
beside it; the twin exchanges the total's cells among the rows apart, then an
item's cells between a row above its sum and one below, and writes a sum only
on a row no exchange mends. Measured on the catalogue's table: 0 rows apart
(was 1,380), every item's counts exact, the total's counts moved on 2 rows.

WHAT IT HOLDS, each case red on its mutant (the lane's report lists each run):

* the rule is read for nine items scored 0 to 3 as labels and a total, in
  the table's order; a total off by one on one row, subtotals beside their
  grand total, or no total at all keep none (mutants: the rule read on the
  screen's rows alone; a rule kept for a column two rules name);
* on a twin whose total stands apart from its items, every row holding them
  all is mended, every item keeps every cell, the total writes a value of its
  own only where no exchange can mend a row, and a row with an item missing
  is left as it stands (mutants: the switch off; no exchange of the totals);
* a zone with no total is written as before, and the last hold of the
  relations zone leaves a total and its items as they stand.
"""

from __future__ import annotations

import collections
import pathlib
import random

import pytest

from synthtwin import cli, inside_bounds, inside_dates

ITEMS = tuple(f"item_{k}" for k in range(1, 10))
ROWS = 3000


def _table(rows: int, seed: int) -> "tuple[list[str], list[list[str]]]":
    """An invented questionnaire: a score beside nine items scored 0 to 3 and their total."""
    draw = random.Random(seed)
    header = ["score", *ITEMS, "total", "after"]
    table: "list[list[str]]" = []
    for _row in range(rows):
        items = [draw.choices(("0", "1", "2", "3"), (45, 30, 15, 10))[0] for _item in ITEMS]
        table += [[f"{draw.gauss(50, 10):.1f}", *items, f"{sum(int(item) for item in items)}", f"{draw.randint(1, 9)}"]]
    return header, table


def _sources(header: "list[str]", rows: "list[list[str]]") -> "list[inside_dates.TieSource]":
    """The ties' sources the profile step hands the zone: the items as labels (four levels each), the rest numbers."""
    at = inside_dates.tie_rows(len(rows))
    sources: "list[inside_dates.TieSource]" = []
    for k, name in enumerate(header):
        cells = [row[k] for row in rows]
        kind = "label" if name in ITEMS else "number"
        levels = sorted(set(cells)) if kind == "label" else []
        sources += [inside_dates.TieSource(name, kind, inside_dates.tie_held(cells, at, kind), [], levels, k)]
    return sources


def _apart(columns: "dict[str, list[str]]") -> int:
    """The rows holding every item and the total whose total is not their sum."""
    count = 0
    for row in range(len(columns["total"])):
        cells = [columns[item][row] for item in ITEMS] + [columns["total"][row]]
        if all(cell for cell in cells) and sum(int(columns[item][row]) for item in ITEMS) != int(columns["total"][row]):
            count += 1
    return count


def test_the_rule_is_read_for_nine_items_and_their_total() -> None:
    """Nine items drawn as labels and their total: one rule, the items in the table's order (mutant: no rule kept)."""
    header, rows = _table(ROWS, 1)
    zone = inside_bounds.zone_of(_sources(header, rows), len(rows))
    assert zone is not None
    assert inside_bounds.sum_rules(zone) == [("total", list(ITEMS))]
    assert inside_bounds.sum_columns(zone) == [*ITEMS, "total"]
    assert set(inside_bounds.columns_of(zone)) >= {"total", *ITEMS}


def test_a_total_off_on_one_row_or_nested_totals_keep_no_rule() -> None:
    """A total one point off on a single row (the screen does not hold it), an item written 1.5 on such a row,
    subtotals beside their grand total, and a table of no total keep none (mutants: the rule read on the screen alone;
    a number read as its whole part; a column two rules name kept)."""
    header, rows = _table(ROWS, 2)
    screened = set(range(0, ROWS, max(1, ROWS // inside_bounds.SCREEN)))
    off = next(row for row in range(ROWS) if row not in screened)
    rows[off][header.index("total")] = f"{int(rows[off][header.index('total')]) + 1}"
    zone = inside_bounds.zone_of(_sources(header, rows), len(rows))
    assert zone is None or inside_bounds.sum_rules(zone) == []
    # ...and an item written 1.5 on one such row, the total still the sum of the others' whole numbers and its 1.
    header, rows = _table(ROWS, 9)
    rows[off][header.index("item_1")] = "1.5"
    rows[off][header.index("total")] = f"{sum(int(rows[off][header.index(item)]) for item in ITEMS[1:]) + 1}"
    zone = inside_bounds.zone_of(_sources(header, rows), len(rows))
    assert zone is None or inside_bounds.sum_rules(zone) == []
    draw = random.Random(3)
    # ...a subtotal that is an item of the total after it (a = a1 + a2, grand = a + b1): two rules name `a`.
    nested_header = ["a1", "a2", "a", "b1", "grand"]
    nested: "list[list[str]]" = []
    for _row in range(ROWS):
        a1, a2, b1 = (draw.randint(0, 4) for _k in range(3))
        nested += [[f"{a1}", f"{a2}", f"{a1 + a2}", f"{b1}", f"{a1 + a2 + b1}"]]
    zone = inside_bounds.zone_of(
        [inside_dates.TieSource(name, "number", inside_dates.tie_held([row[k] for row in nested],
                                                                      inside_dates.tie_rows(ROWS), "number"), [], [], k)
         for k, name in enumerate(nested_header)], ROWS)
    rules = inside_bounds.sum_rules(zone) if zone is not None else []
    named = [name for total, items in rules for name in [total, *items]]
    assert len(named) == len(set(named)) and "a" not in named, rules
    plain_header = ["score", "after", "other"]
    plain = [[f"{draw.randint(0, 9)}", f"{draw.randint(0, 9)}", f"{draw.randint(0, 9)}"] for _row in range(ROWS)]
    assert inside_bounds._sums(
        [inside_dates.TieSource(name, "number", inside_dates.tie_held([row[k] for row in plain],
                                                                      inside_dates.tie_rows(ROWS), "number"), [], [], k)
         for k, name in enumerate(plain_header)], ROWS) == []


def test_the_twin_is_mended_by_exchanges_and_keeps_every_items_cells() -> None:
    """A twin whose totals stand apart from their items (each column drawn with its own cells): every row holding them
    all is mended, every item keeps every cell, the total keeps every cell but on the rows it had to write, a row
    with an item missing stands (mutant: the switch off)."""
    header, rows = _table(ROWS, 4)
    zone = inside_bounds.zone_of(_sources(header, rows), len(rows))
    assert zone is not None
    twin = {name: [row[k] for row in rows] for k, name in enumerate(header)}
    draw = random.Random(5)
    for name in ("total", "item_3", "item_7"):
        draw.shuffle(twin[name])
    twin["item_5"][0] = ""
    before = _apart(twin)
    assert before > ROWS // 2
    moved = inside_bounds.held(zone, twin, ROWS)
    after = {name: moved[name] if name in moved else twin[name] for name in twin}
    assert _apart(after) == 0
    for item in ITEMS:
        assert collections.Counter(after[item]) == collections.Counter(twin[item]), item
    assert after["total"][0] == twin["total"][0] and after["item_5"][0] == ""
    made = collections.Counter(twin["total"]) - collections.Counter(after["total"])
    assert sum(made.values()) <= ROWS // 20


def test_totals_that_are_only_dealt_apart_are_mended_with_no_value_made() -> None:
    """Totals shuffled among the rows, the items untouched: exchanging the totals alone mends every row, and the total
    holds exactly its own cells (mutant: no exchange of the totals, each row given its sum)."""
    header, rows = _table(ROWS, 6)
    zone = inside_bounds.zone_of(_sources(header, rows), len(rows))
    assert zone is not None
    twin = {name: [row[k] for row in rows] for k, name in enumerate(header)}
    random.Random(7).shuffle(twin["total"])
    moved = inside_bounds.held(zone, twin, ROWS)
    assert _apart({name: moved[name] if name in moved else twin[name] for name in twin}) == 0
    assert collections.Counter(moved["total"]) == collections.Counter(twin["total"])
    assert [name for name in moved if name in ITEMS] == []


def test_a_row_takes_the_total_cell_equal_to_its_sum_before_the_cells_are_dealt_by_rank() -> None:
    """Two rows apart, totals 1 and 5, sums 5 and 9: the row whose sum is 5 takes the cell 5 (no value made there), and
    only the other row, whose sum no total cell holds, is written (mutant: the cells dealt by rank alone, which leaves
    both rows apart and writes both)."""
    out, parts, written = inside_bounds._sums_held(["1", "5"], [["2", "4"], ["3", "5"]], [True, True])
    assert out == ["5", "9"] and written == 1
    assert parts == [["2", "4"], ["3", "5"]]


def test_a_zone_with_no_total_is_written_as_before_and_the_last_hold_leaves_a_total_be() -> None:
    """No total, no entry; the relations zone's last hold leaves a total and its items as they stand (mutant: the sum
    columns not handed to it)."""
    header, rows = _table(ROWS, 8)
    without = [[row[0], row[-1]] for row in rows]
    zone = inside_bounds.zone_of(
        [inside_dates.TieSource(name, "number", inside_dates.tie_held([row[k] for row in without],
                                                                      inside_dates.tie_rows(ROWS), "number"), [], [], k)
         for k, name in enumerate(["score", "after"])], ROWS)
    assert zone is None or inside_bounds.SUM_KEY not in zone
    held = inside_bounds.zone_of(_sources(header, rows), len(rows))
    assert held is not None
    frozen = cli._held_by_the_clock_zones({"zones": {inside_bounds.ZONE: held}}, set(header))
    assert frozen >= {"total", *ITEMS}


def test_through_the_commands_the_phq9_total_is_its_items_sum(tmp_path: pathlib.Path) -> None:
    """The catalogue's patient-reported table at the table floor (20,000 rows) through the commands, the inside record
    written and the twin drawn from it: the total is the sum of its nine items on every row, every item keeps its counts (mutant: the
    last hold of the relations zone trades a total again; the bounds zone not held)."""
    import csv

    import dataclasses

    import health_zoo as zoo
    from synthtwin import inside

    shipped = inside.default_places

    def places() -> inside.Places:
        # The run's own data folder (the zoo makes one in the system's temporary folder), no temporary root refused:
        # the record is written (at the table floor and above) and the twin drawn from it, as on a person's computer.
        return dataclasses.replace(shipped(), temporary=())

    table = zoo.table_named("pro_scales")
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(inside, "default_places", places)
        result = zoo.run_table(table, tmp_path / "pro", zoo.KPI_ROWS, zoo.seed_of(table), small_tables_refused=True)
    assert result["steps"]["generate"]["exit"] == 0, result["steps"]
    report = (tmp_path / "pro" / "pro_scales-twin-report.txt").read_text(encoding="utf-8")
    assert report.startswith(cli._INSIDE_REPORT_HEAD)
    items = [f"phq9_{k}" for k in range(1, 10)]
    counted = {}
    for name in ("pro_scales.csv", "pro_scales-twin.csv"):
        with open(tmp_path / "pro" / name, encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))
        assert all(sum(int(row[item]) for item in items) == int(row["phq9_total"]) for row in rows), name
        counted[name] = [collections.Counter(row[item] for row in rows) for item in items]
    assert counted["pro_scales.csv"] == counted["pro_scales-twin.csv"]
