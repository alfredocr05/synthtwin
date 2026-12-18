"""A blood pressure is two numbers at every size: rule 9c is read before the long tail (lane STATS-E).

WHAT WAS BROKEN. Rule 9c (plan P4-D40) read a column of slashed pairs
`128/79` as two numbers only after the long-tail rule (9b) had declined
it, and 9b claims a column as soon as one whole reading repeats in eleven
rows -- a property of the sample, not of the column. On the battery's
charting table read per measurement (lane STATS-D's run at 100,000 rows)
the pressures were a long tail: 623 readings published, 6,811 rows held
back, and the twin wrote those rows as stand-ins counting down from
`8888/88` (a systolic mean of 3,458 against 125, the parts' correlation
0.55 against 0.85). At 20,000 rows the long tail held back nearly every
row, so the block was put a question and the truthful answer read it as
two numbers; at 100,000 it was asked nothing. No test at 20,000 rows saw
it.

WHAT IS HELD (each clause red on a mutant of `taxonomy._decide`):

* a wide column of pressures whose commonest reading repeats in eleven
  rows or more is read as joined numbers, its twin writes every cell as
  two plain whole numbers inside the real parts' range, and validate
  passes the twin and the real table (mutant: rule 9c read after 9b);
* the same with one cell that is no pair: the parse line, not every
  cell, decides (mutant: the first look counts every cell);
* a long table's pressure block past the line is put its own question
  and released as joined numbers by `measurement`, as a block under the
  line always was (mutant: rule 9c read after 9b);
* a column declared `--code` stays the long tail it was (mutant: rule 9c
  read under the code declaration).

Every table is built by seeded neutral code at runtime (plan D13).
"""

from __future__ import annotations

import collections
import csv
import io
import pathlib
import random

import keyboard

import fixtures
from synthtwin import profile, reading, taxonomy
from tests.test_stage2_round_trip import _round_trip

FLOOR = 11
VALUE = "item_value"
KEY = "item_key"


def _even_pressures(count: int, seed: int) -> "list[str]":
    """Pressures charted to the nearest even number, as many charts write them: the commonest reading repeats."""
    draw = random.Random(seed)
    out: "list[str]" = []
    for _each in range(count):
        upper = 2 * int(draw.gauss(128, 17) / 2)
        out += [f"{upper}/{2 * int((0.55 * upper + draw.gauss(12, 7)) / 2)}"]
    return out


def _parts(cell: str) -> "tuple[int, int] | None":
    pieces = cell.split("/")
    if len(pieces) != 2 or not pieces[0].isdigit() or not pieces[1].isdigit():
        return None
    return int(pieces[0]), int(pieces[1])


def _described(folder: pathlib.Path, cells: "list[str]", codes: "tuple[str, ...]" = ()) -> "dict[str, object]":
    path = fixtures.write(folder, "bp.csv", "bp\n" + "".join(cell + "\n" for cell in cells))
    table = reading.read_table(str(path))
    document = profile.build_document(table, taxonomy.Settings(), [], list(codes))
    block = document["columns"][0]  # type: ignore[index]
    assert isinstance(block, dict)
    return block


def test_a_pressure_past_the_long_tail_line_is_two_numbers_and_its_twin_writes_no_stand_in(
    tmp_path: pathlib.Path, monkeypatch
) -> None:  # type: ignore[no-untyped-def]
    keyboard.every_reading_kept(monkeypatch)
    cells = _even_pressures(3000, 5)
    # The premise: one whole reading repeats in eleven rows or more, so rule 9b would claim the column.
    assert collections.Counter(cells).most_common(1)[0][1] >= FLOOR
    first, second, written, twin_exit, real_exit = _round_trip(tmp_path / "trip", cells, seed="3", header="bp")
    assert first["role"] == "joined_numbers", first["role"]
    assert second["role"] == "joined_numbers", second["role"]
    assert (first["n_joined"], first["n_unparsed"]) == (3000, 0)
    real = [_parts(cell) for cell in cells]
    highest = max(pair[0] for pair in real if pair is not None)
    lowest = min(pair[1] for pair in real if pair is not None)
    assert len(written) == 3000
    for cell in written:
        pair = _parts(cell)
        assert pair is not None, cell
        # A stand-in counts down from a run of eights wider than any real reading; a twin reading stays in the
        # real parts' range (each position's tails are described as groups, so a little past each end).
        assert lowest - 30 <= pair[1] and pair[0] <= highest + 30, cell
    assert twin_exit == 0
    assert real_exit == 0


def test_the_parse_line_decides_and_not_every_cell(tmp_path: pathlib.Path) -> None:
    cells = _even_pressures(2999, 8) + ["unclear"]
    assert collections.Counter(cells).most_common(1)[0][1] >= FLOOR
    block = _described(tmp_path, cells)
    assert block["role"] == "joined_numbers", block["role"]
    assert (block["n_joined"], block["n_unparsed"]) == (2999, 1)


def test_a_declared_code_written_as_two_slashed_figures_stays_a_long_tail(tmp_path: pathlib.Path) -> None:
    cells = _even_pressures(3000, 5)
    assert _described(tmp_path, cells, ("bp",))["role"] == "long_tail_labels"


def _long_table(people: int, seed: int) -> "list[list[str]]":
    """The key block questions' invented long table (`tests/test_key_block_questions.long_table`'s columns: a pulse,
    pressures, a three-figure salt result, six-figure chart sequence numbers, a key named as an account number), its
    pressures a mixture: three in ten charted to even numbers near one reading (so some readings repeat in many rows,
    as a ward's do), the rest spread wide (so the block is past the categories ceiling)."""
    draw = random.Random(seed)
    rows: "list[list[str]]" = [["person_id", KEY, VALUE]]
    sequence = 400000
    for place in range(people):
        person = f"Q{7000 + 3 * place}"
        level = draw.gauss(0, 5)
        for _visit in range(4):
            rows += [[person, "pulse", f"{max(40, round(draw.gauss(78 + level, 9)))}"]]
            if draw.random() < 0.3:
                upper, lower = 2 * int(draw.gauss(124, 3) / 2), 2 * int(draw.gauss(78, 2) / 2)
            else:
                upper = int(draw.gauss(125 + level, 18))
                lower = int(0.55 * upper + draw.gauss(12, 8))
            rows += [[person, "press", f"{upper}/{lower}"]]
            rows += [[person, "salt", f"{min(152, max(128, round(draw.gauss(140, 3))))}"]]
            sequence += 1 + draw.randrange(7)
            rows += [[person, "chart_seq", f"{sequence}"]]
            rows += [[person, "account_no", f"{min(152, max(128, round(draw.gauss(140, 3))))}"]]
    return rows


def _key_blocks(tmp_path: pathlib.Path, answered: "tuple[tuple[str, str, str], ...]") -> "tuple[dict[str, dict], list]":
    """The value column described key by key as the command describes a long table whose value column's Safe Harbor
    question was answered `no` (the battery's truthful answer), with the blocks' own answers; and the blocks asked."""
    tmp_path.mkdir(parents=True, exist_ok=True)
    out = io.StringIO()
    csv.writer(out, lineterminator="\n").writerows(_long_table(300, 7))
    path = fixtures.write(tmp_path, "long.csv", out.getvalue())
    table = reading.read_table(str(path), small_cell_floor=FLOOR)
    asked: "list[object]" = []
    document = profile.build_document(
        table, taxonomy.Settings(small_cell_floor=FLOOR), ["person_id"], subjects=["person_id"], top_code=True,
        harbor_year=taxonomy.SAFE_HARBOR_REFERENCE_YEAR, keyed_kept=[], keyed_answered=answered, keyed_asked=asked,
        safe_harbor_no=[VALUE],
    )
    for block in document["columns"]:  # type: ignore[union-attr]
        if block["name"] == VALUE:  # type: ignore[index]
            return {f"{e['key']}": e["block"] for e in block["by_key"]["key_blocks"]}, asked  # type: ignore[index]
    raise KeyError(VALUE)


def test_a_long_tables_pressure_past_the_line_is_asked_and_released_as_two_numbers(tmp_path: pathlib.Path) -> None:
    """Under the old order this block was a long tail: some readings published, 936 of its 1,200 rows held back and
    written as stand-ins, and no question put. Now it is two numbers, put its own question as a pressure under the line
    always was, and `measurement` releases it."""
    pressures = [row[2] for row in _long_table(300, 7) if row[1] == "press"]
    # The premise: the block's commonest reading repeats in eleven rows or more.
    assert collections.Counter(pressures).most_common(1)[0][1] >= FLOOR
    blocks, asked = _key_blocks(tmp_path / "open", ())
    assert blocks["press"]["role"] != taxonomy.ROLE_LONG_TAIL
    assert "press" in [one.measurement for one in asked]  # type: ignore[attr-defined]
    blocks, _asked = _key_blocks(tmp_path / "answered", ((VALUE, "press", "measurement"),))
    assert blocks["press"]["role"] == taxonomy.ROLE_JOINED, blocks["press"]["role"]
    assert blocks["pulse"]["role"] in (taxonomy.ROLE_COUNT, taxonomy.ROLE_CONTINUOUS)
