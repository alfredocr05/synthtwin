"""Lane WBMISS: G6.5a's push asks a column that writes whole numbers twice (plan P4-D193).

A one-decimal measurement read from a workbook is written `53` where its number is whole and `53.6` elsewhere -- a
number cell carries no spelling of its own -- and its Safe Harbor top code is written `90` beside `90.0`, so its
description publishes one spelling more than numbers, and its strata, one a spelling, outnumber its numbers by that
one. The push of G6.5a was asked only where the strata are exactly the numbers, so it stood aside on such a column.
MEASURED on the scale harness's invented `dense` table at 900,000 rows read from a workbook (column n01): after the
walks 768 strata stood on 688 texts, 66 low-tail strata on the four texts 21.3 to 21.6 with free points below them,
and the twin held 689 different numbers of a published 767 -- `validate` MISSED the count, and with it the census of
forms (1,732 cells moved from the bare form to the pointed one). With the push asked, 767.

What this file holds, each clause red on its mutant:

* the push, handed the strata written twice, parts every collision of a number that is not whole until the texts
  number the published count, and leaves the whole number written twice on its two strata (mutant: the strata asked
  to be exactly the numbers, as before -- nothing moves);
* `_apart_enough` hands the push that count on a column the twice-written rule reads, and on no other (mutant: the
  count never handed).

Every table is built by seeded neutral code at runtime (plan D13); no value comes from a real table.
"""

from __future__ import annotations

import json
import pathlib
import random
import sys
import types

import pytest

from synthtwin import generation
from tests.test_generation import _described

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools" / "reference"))


def _crowded() -> "tuple[object, ...]":
    """Nine strata on a one-decimal grid of a column writing some cells bare: 5.0 first and 40.0 last, the whole 20
    on two strata (the number written twice), four strata on the text 30.3, and 31.1: eight numbers published."""
    values = [5.0, 20.0, 20.0, 30.27, 30.3, 30.31, 30.33, 31.1, 40.0]
    texts = [generation._grid_text(value, 1) for value in values]
    held: "dict[str, int]" = {}
    for text in texts:
        held[text] = held.get(text, 0) + 1
    facts = types.SimpleNamespace(
        n_distinct_values=8, empty_edges=(), kept_stand_ins=(), integer_valued=False,
        numeric_styles={"decimal": 40, "plain": 20},
    )
    layout = types.SimpleNamespace(bands=("positive",) * len(values))
    return facts, layout, (values[0], values[-1]), values, texts, held, 1, True


def test_the_push_parts_a_twice_written_columns_collisions() -> None:
    facts, layout, rungs, moved, texts, held, figures, keep_whole = _crowded()
    assert held["30.3"] == 4 and held["20.0"] == 2 and len(held) == 5
    # As it stood: strata one more than the numbers, so the push stood aside and four strata kept one text.
    _moved, _texts, before = generation._pushed_apart(
        facts, layout, rungs, list(moved), list(texts), dict(held), figures, keep_whole
    )
    assert len(before) == 5
    # Handed the one whole number written twice, it parts the four and stops at the published eight.
    after_moved, after_texts, after = generation._pushed_apart(
        facts, layout, rungs, list(moved), list(texts), dict(held), figures, keep_whole, surplus=1
    )
    assert len(after) == 8
    assert after["20.0"] == 2 and all(count == 1 for text, count in after.items() if text != "20.0")
    # Every stratum moved by whole grid points along its own kind, the pinned ends and the whole pair kept.
    assert after_moved[0] == 5.0 and after_moved[-1] == 40.0 and after_moved[1] == after_moved[2] == 20.0
    assert sorted(after_moved) == after_moved
    assert all(float(text) != int(float(text)) for text in after_texts[3:8])


def _twice_written_text(rows: int = 3000) -> str:
    """One-decimal readings, whole ones written bare, and the whole 60 written with its point too on 40 rows."""
    draw = random.Random(11)
    cells = []
    for _row in range(rows):
        value = round(draw.gauss(50.0, 8.0), 1)
        cells.append(f"{value:.0f}" if value == int(value) else f"{value:.1f}")
    cells += ["60.0"] * 40 + ["60"] * 40
    return "reading\n" + "\n".join(cells) + "\n"


def test_apart_hands_the_push_the_whole_numbers_written_twice(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    loaded = _described(tmp_path, _twice_written_text(), floor=11)
    column = loaded.columns[0]
    facts = column.facts
    assert column.n_distinct == facts.n_distinct_values + 1  # type: ignore[union-attr]
    shipped = generation._pushed_apart
    handed: "list[int]" = []

    def recorded(*arguments, surplus: int = 0):  # type: ignore[no-untyped-def]
        handed.append(surplus)
        return shipped(*arguments, surplus=surplus)

    monkeypatch.setattr(generation, "_pushed_apart", recorded)
    generation.generate(loaded, 0)
    assert handed and set(handed) == {1}
    # ...and on the same readings written one way only (every cell with its point) nothing is handed.
    handed.clear()
    one_way = "reading\n" + "\n".join(
        f"{float(cell):.1f}" for cell in _twice_written_text().splitlines()[1:]
    ) + "\n"
    (tmp_path / "one-way").mkdir()
    loaded = _described(tmp_path / "one-way", one_way, floor=11)
    assert loaded.columns[0].n_distinct == loaded.columns[0].facts.n_distinct_values  # type: ignore[union-attr]
    generation.generate(loaded, 0)
    assert handed and set(handed) == {0}


def test_the_oracle_pushes_a_twice_written_column_as_the_product_does(tmp_path: pathlib.Path) -> None:
    """The oracle (tools/reference/make_generation_reference_vectors.py, `pushed_apart` and `twice_written_surplus`,
    from the method's amended statement) and the product agree: on 300 generated columns of strata on a one-decimal
    grid -- whole numbers written twice on neighbouring strata, numbers that are not whole crowded on one text, free
    points around them -- the same strata move to the same points (mutant: the oracle's push asked only where the
    strata are exactly the numbers); and on the two columns above, the strata written twice are read alike."""
    import make_generation_reference_vectors as oracle

    draw = random.Random(5)
    for _case in range(300):
        units = sorted(draw.sample(range(10, 400), draw.randint(8, 30)))
        units = [unit * 10 if draw.random() < 0.3 else unit for unit in units]
        units = sorted(set(units))
        if len(units) < 6:
            continue
        values = [unit / 10.0 for unit in units]
        wholes = [place for place in range(1, len(values) - 1) if values[place] == int(values[place])]
        twice = draw.sample(wholes, min(len(wholes), draw.randint(0, 2)))
        for place in sorted(twice, reverse=True):
            values.insert(place, values[place])
        crowded = [place for place in range(2, len(values) - 2) if values[place] != int(values[place])]
        for place in draw.sample(crowded, min(len(crowded), draw.randint(1, 4))):
            values[place] = values[place - 1] if values[place - 1] != int(values[place - 1]) else values[place]
        values.sort()
        texts = [generation._grid_text(value, 1) for value in values]
        held: "dict[str, int]" = {}
        for text in texts:
            held[text] = held.get(text, 0) + 1
        surplus = len(twice)
        wanted = len(values) - surplus
        facts = types.SimpleNamespace(
            n_distinct_values=wanted, empty_edges=(), kept_stand_ins=(), integer_valued=False,
            numeric_styles={"decimal": 40, "plain": 20},
        )
        layout = types.SimpleNamespace(bands=("positive",) * len(values))
        ours = generation._pushed_apart(
            facts, layout, (values[0], values[-1]), list(values), list(texts), dict(held), 1, True, surplus=surplus
        )[0]
        theirs = oracle.pushed_apart(
            wanted, 1, list(values), list(texts), dict(held), ("positive",) * len(values), (values[0], values[-1]),
            (), True, False, True, (), surplus,
        )
        assert [generation._grid_text(value, 1) for value in ours] == [
            generation._grid_text(value, 1) for value in theirs
        ], (values, surplus)
    # The strata written twice, read by both from the description of the column above, and none on the column
    # written one way.
    one_way = "reading\n" + "\n".join(f"{float(cell):.1f}" for cell in _twice_written_text().splitlines()[1:]) + "\n"
    for name, text, twice in (("twice", _twice_written_text(), True), ("one-way", one_way, False)):
        (tmp_path / name).mkdir()
        column = _described(tmp_path / name, text, floor=11).columns[0]
        block = json.loads((tmp_path / name / "table-profile.json").read_text())["columns"][0]
        total = column.n_distinct
        written_twice = total - column.facts.n_distinct_values  # type: ignore[union-attr]
        assert (generation._twice_written_grid(column, column.facts, total) >= 1) is twice  # type: ignore[arg-type]
        assert oracle.twice_written_surplus(block, total, False, column.n_numeric) == (written_twice if twice else 0)
