"""Release 38's outside review, item 8, carried to lane CAT-D: a merged identity written anew stays one person.

A record number the description's twin writes in two spellings of one
merged key (`M62000` beside `m62000`: one person, `parsing.merged_key`),
one of which another record-number column's filter may hold, was written
anew spelling by spelling, so `M62000` and `m62000` came out `M69219` and
`m65229`: 1,000 persons read 1,001. The group is now written anew as one:
its commonest spelling takes a new key and every other spelling takes that
key in its own case, marks and leading noughts (`inside_text._variant_of`).
"""

from __future__ import annotations

import pytest

from synthtwin import inside_text, parsing

ROWS = 20_000
FLOOR = 11


def _aliased(start: int) -> "tuple[list[str], list[int]]":
    """1,000 persons of 20 rows each, every person's key written `M6xxxx` on half its rows and `m6xxxx` on the rest."""
    cells: "list[str]" = []
    persons: "list[int]" = []
    for row in range(ROWS):
        person = row % 1000
        key = f"M{start + person}"
        cells += [key if (row // 1000) % 2 == 0 else key.lower()]
        persons += [person]
    return cells, persons


def test_a_merged_identity_written_anew_stays_one_person() -> None:
    real, persons = _aliased(60000)
    entry = inside_text.entry_of(real, inside_text.MODE_IDENTIFIER, [], persons, FLOOR)
    assert entry is not None and "filter" in entry
    other = [f"M{62000 + row % 50}" for row in range(ROWS)]
    guard = inside_text.entry_of(other, inside_text.MODE_IDENTIFIER, [], list(range(ROWS)), FLOOR, None, False)
    assert guard is not None and "guard" in guard
    described, _persons = _aliased(62000)
    for seed in (5, 6, 7):
        twin = inside_text.write_column(inside_text.zone_of({"c": entry, "d": guard}), "c", described, seed)
        assert twin is not None
        assert len({parsing.merged_key(cell) for cell in twin}) == 1000
        assert len(set(twin)) == len(set(described))
        held = {reading for cell in other for reading in inside_text.key_readings(cell)}
        assert not [cell for cell in twin if set(inside_text.key_readings(cell)) & held]


def test_mutant_each_spelling_written_alone_splits_a_person(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(inside_text, "_variant_of", lambda new, old: new + "9")
    with pytest.raises(AssertionError):
        test_a_merged_identity_written_anew_stays_one_person()


# -- release 38's outside review, item 2, under lane CAT-D's rare layouts of a held key block ------------------


def _lettered(rows: int) -> "list[str]":
    """A key block every layout of which keeps a run of letters as written and fewer than eleven people wear: `RX`
    and two runs of figures (1,600 shapes of a few rows each), `M` and two runs (30 shapes of a row each), and
    `M60201` on ten rows -- its `M` forty people write, so no layout of the block is one of figures and marks alone."""
    out = ["M60201"] * 10 + [f"M{'3' * (1 + at % 6)}-{'4' * (1 + at // 6)}" for at in range(30)]
    at = 0
    while len(out) < rows:
        out += [f"RX{'1' * (1 + (at // 40) % 40)}-{'2' * (1 + at % 40)}"]
        at = at + 1
    return out[:rows]


def test_a_held_key_block_no_layout_is_kept_for_still_guards_its_keys() -> None:
    keys = ["alpha" if row % 2 == 0 else "gamma" for row in range(ROWS)]
    gamma = _lettered(ROWS // 2)
    cells = [f"M{60000 + (row // 2) % 200}" if row % 2 == 0 else gamma[row // 2] for row in range(ROWS)]
    entry = inside_text.keyed_entry(cells, keys, {"alpha", "gamma"}, [], list(range(ROWS)), FLOOR)
    assert entry is not None
    levels = entry["levels"]
    assert isinstance(levels, dict) and "filter" in levels["alpha"] and "guard" in levels["gamma"]
    described = [f"{9000000 + (row // 2) % 200}" if row % 2 == 0 else cells[row] for row in range(ROWS)]
    for seed in range(6):
        twin = inside_text.write_keyed(inside_text.zone_of({"v": entry}), "v", described, keys, seed)
        assert twin is not None
        assert "M60201" not in [twin[row] for row in range(ROWS) if keys[row] == "alpha"]
