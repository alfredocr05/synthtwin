"""Release 40l's outside review, items 7 to 9: lane FIXF1's rank link and its straggler pools (landing 40l, plan P4-D607).

* ITEM 7: the dates zone read a standalone date column's rank link on every k-th row once the column held more than
  `inside_dates.LINK_PROBE` dates, so a table whose rows repeat a kind every k rows set a link the whole table does
  not have (the reviewer's table: 100,000 reports, every fifth one received about two months after its event, the
  others against it; the whole table's rank correlation about nought, the stored link 0.58 and the twin's +0.58).
  The probe now takes rows by a hash of their number, which no period of the rows aliases.
* ITEM 8: a pool counted in people whose cells read as numbers out of range gave that class ONE level, whatever its
  rows, and split its other levels over the rows left -- 99 levels over one row, where 99 codes too large to hold
  filled 1,980 of the pool's 1,981 rows: the twin wrote 4 different values of the 102 the description published. The
  levels the numbers and the words cannot hold now go to the classes of stragglers, each up to its rows, written in
  method G10.3's next free spellings (`parsing.pool_straggler_split`, `pool_straggler_spellings`), so the twin writes
  every level the description publishes.
* ITEM 9: where every spelling method G10.3 writes for a class (`1e999`, `2e999`, ...) is a published level, the
  straggler spelling was empty and the pool wrote empty cells the table does not have. Such a pool is refused too, by
  the profiler and by the loader.

Every table is invented at run time from a seed; counts only.
"""

from __future__ import annotations

import collections
import datetime
import json
import math
import pathlib
import random

import pytest

import test_levels_few_people_hold as pl
from synthtwin import errors, inside_dates, parsing, profile


# -- item 7: a period of the rows sets no rank link ---------------------------------------------------------------------


def _periodic_reports(rows: int, seed: int) -> "dict[str, list[str]]":
    """The reviewer's table: a report's event date over two years; on every fifth row (row 0, 5, 10, ...) its receipt
    about two months after the event, give or take ten months, on the other rows about two months after a date that
    runs AGAINST the event, `365 - 0.25 (event - 365)`; rounded to days. The whole table's rank correlation is about
    nought; every fifth row's alone about 0.58."""
    draw = random.Random(seed)
    first = datetime.date(2021, 1, 1)
    event: "list[str]" = []
    receipt: "list[str]" = []
    for row in range(rows):
        day = draw.randint(0, 729)
        if row % 5 == 0:
            later = day + round(draw.gauss(60, 300))
        else:
            later = round(365 - 0.25 * (day - 365) + draw.gauss(60, 300))
        event += [(first + datetime.timedelta(days=day)).isoformat()]
        receipt += [(first + datetime.timedelta(days=later)).isoformat()]
    return {"event_dt": event, "receipt_dt": receipt}


def _days(cells: "list[str]") -> "list[int]":
    return [datetime.date.fromisoformat(cell).toordinal() for cell in cells]


def test_a_period_of_the_rows_sets_no_rank_link() -> None:
    """100,000 reports whose every fifth row alone ties receipt to event: the link the zone keeps is the whole table's
    (about nought, so none is kept), and the twin's rank correlation stays the whole table's.

    RED on the merged head's code (the probe read rows 0, 5, 10, ...: link 0.58, twin +0.58). MUTANT: the probe by
    stride again (`inside_dates._scattered_rows` taking every k-th row) -- red."""
    columns = _periodic_reports(100_000, 71)
    real = inside_dates._rank_correlation(_days(columns["event_dt"]), _days(columns["receipt_dt"]))
    every_fifth = inside_dates._rank_correlation(_days(columns["event_dt"][::5]), _days(columns["receipt_dt"][::5]))
    assert abs(real) < 0.03 and every_fifth > 0.5, (real, every_fifth)
    zone = json.loads(json.dumps(inside_dates.build_zone(columns)))
    entry = zone["columns"]["receipt_dt"]  # type: ignore[index]
    assert entry["chain"] is None
    link = entry["link"] if "link" in entry else None
    assert link is None or abs(link["rho"] / inside_dates.PER - real) <= 0.05, (link, real)
    written = inside_dates.write_dates(zone, 100_000, seed=0)
    twin = inside_dates._rank_correlation(_days(written["event_dt"]), _days(written["receipt_dt"]))
    assert abs(twin - real) <= 0.05, (twin, real)


def test_the_scattered_probe_takes_every_period_alike() -> None:
    """The probe's rows, read by their remainder on division by every period from 2 to 60: each remainder holds its
    share within five times the spread a fair draw of that share has (every k-th row puts the whole probe on one
    remainder of k), and the probe holds about `LINK_PROBE` rows, a fixed function of the rows' numbers."""
    present = list(range(100_000))
    probe = inside_dates._scattered_rows(present, inside_dates.LINK_PROBE)
    assert probe == inside_dates._scattered_rows(present, inside_dates.LINK_PROBE)
    assert abs(len(probe) - inside_dates.LINK_PROBE) < 0.03 * inside_dates.LINK_PROBE, len(probe)
    assert probe == sorted(probe) and len(set(probe)) == len(probe)
    for period in range(2, 61):
        counts = collections.Counter(row % period for row in probe)
        share = len(probe) / period
        worst = max(abs(counts[remainder] - share) for remainder in range(period))
        assert worst <= 5.0 * math.sqrt(share), (period, worst, share)


# -- items 8 and 9: a straggler pool that cannot hold its levels, or has no spelling, is refused --------------------


def _out_of_range_heavy(seed: int) -> "dict[str, list[str]]":
    """The reviewer's table of item 8: 2,000 patients of ten rows; two common procedure codes; 99 codes written as a
    figure, `E` and five figures (each read as a number too large to hold), each on all the rows of two patients
    (twenty rows); and one rare word on one row. The pool holds 100 levels and 1,981 rows, 1,980 of them out of
    range."""
    draw = random.Random(seed)
    person: "list[str]" = []
    codes: "list[str]" = []
    for who in range(2000):
        for row in range(10):
            person += [f"P{100000 + who}"]
            if who < 198:
                codes += [f"{who // 2 % 9 + 1}E{10000 + who // 2}"]
            elif who == 198 and row == 0:
                codes += ["zq word"]
            else:
                codes += [draw.choice(("A10.1", "B20.2"))]
    return {"patient_key": person, "proc_codes": codes}


def _old_straggler_split(
    levels: int, rows: int, numbers_owed: int, out_of_range_owed: int, contradictory_owed: int
) -> "tuple[int, int, int, int, int, int] | None":
    """`parsing.pool_straggler_split` as the merged head wrote it, before item 8: a pool the profiler then wrote."""
    out_of_range = max(out_of_range_owed, 0)
    contradictory = max(contradictory_owed, 0)
    straggling = (1 if out_of_range else 0) + (1 if contradictory else 0)
    left = rows - out_of_range - contradictory
    numbers = min(max(numbers_owed, 0), max(left, 0))
    words = left - numbers
    if left < 0 or levels - straggling < (1 if numbers else 0) + (1 if words else 0):
        return None
    if left == 0 and levels != straggling:
        return None
    number_levels, word_levels = parsing.pool_levels_split(levels - straggling, left, numbers) if left else (0, 0)
    return number_levels, word_levels, 1 if out_of_range else 0, 1 if contradictory else 0, numbers, words


def test_a_straggler_class_of_many_values_takes_as_many_levels(tmp_path: pathlib.Path) -> None:
    """Item 8: the pool is made and its twin writes every one of the 102 values the description publishes -- the 99
    codes too large to hold as 99 of method G10.3's spellings (`1e999` to `99e999`), twenty rows each, the word as its
    stand-in -- no cell empty, no real code of the pool named or written.

    RED on the merged head's code: 4 different values of 102 (one spelling for the 99 codes, the word's 99 levels on
    its one row). MUTANT: the levels the numbers and the words cannot hold left with them (`parsing.
    pool_straggler_split` as the merged head wrote it) -- red."""
    columns = _out_of_range_heavy(8)
    document = pl._described(columns, forced_codes=["proc_codes"])
    block = pl._block_of(document, "proc_codes")
    assert "pool_in_people" in block, block["role"]
    assert (block["suppressed_levels"], block["suppressed_rows"]) == (100, 1981)
    said = json.dumps(block)
    rare = {code for code in set(columns["proc_codes"]) if code not in ("A10.1", "B20.2")}
    assert len(rare) == 100 and not [code for code in rare if code in said]
    (tmp_path / "twin").mkdir()
    twin = pl._twin_column(document, tmp_path / "twin", "proc_codes")
    assert len(twin) == len(columns["proc_codes"]) and "" not in twin
    assert len(set(twin)) == len(block["levels"]) + block["suppressed_levels"] == 102, len(set(twin))
    assert not rare & set(twin)
    huge = collections.Counter(cell for cell in twin if parsing.classify_number(cell) == parsing.NUMBER_OUT_OF_RANGE)
    assert len(huge) == 99 and set(huge.values()) == {20}, huge.most_common(3)


def test_the_split_gives_the_straggler_classes_the_levels_the_others_cannot_hold() -> None:
    """`parsing.pool_straggler_split`: a pool whose numbers and words hold their levels splits as before (each class
    of stragglers one level); one whose do not gives the rest to the classes of stragglers, the out-of-range first,
    each up to its rows; and none where the levels outnumber the rows."""
    for given in ((10, 100, 0, 5, 0), (40, 300, 120, 7, 3), (3, 9, 2, 1, 1)):
        assert parsing.pool_straggler_split(*given) == _old_straggler_split(*given), given
    assert parsing.pool_straggler_split(100, 1981, 0, 1980, 0) == (0, 1, 99, 0, 0, 1)
    assert parsing.pool_straggler_split(50, 50, 10, 20, 15) == (10, 5, 20, 15, 10, 5)
    assert parsing.pool_straggler_split(12, 12, 0, 6, 6) == (0, 0, 6, 6, 0, 0)
    assert parsing.pool_straggler_split(13, 12, 0, 6, 6) is None
    for given in ((100, 1981, 0, 1980, 0), (50, 50, 10, 20, 15), (8019, 8048, 0, 200, 0)):
        split = parsing.pool_straggler_split(*given)
        assert split is not None and sum(split[:4]) == given[0], (given, split)
        assert split[0] <= split[4] and split[1] <= split[5] and split[2] <= given[3] and split[3] <= given[4]


def _every_spelling_published(seed: int) -> "dict[str, list[str]]":
    """Item 9 at a small size (method G10.3's spellings tried cut to three, `parsing.STRAGGLER_TRIES`): 2,000 patients
    of ten rows; `1e999`, `2e999` and `3e999` each on all the rows of twelve patients (published, read as numbers too
    large to hold); `7e1000` on twenty rows of one patient, so the count in people holds it (the pool), and a rare
    word on one row; the rest two common codes."""
    draw = random.Random(seed)
    person: "list[str]" = []
    codes: "list[str]" = []
    for who in range(2000):
        for row in range(20 if who == 36 else 10):
            person += [f"P{100000 + who}"]
            if who < 36:
                codes += [f"{who // 12 + 1}e999"]
            elif who == 36:
                codes += ["7e1000"]
            elif who == 37 and row == 0:
                codes += ["zq word"]
            else:
                codes += [draw.choice(("A10.1", "B20.2"))]
    return {"patient_key": person, "proc_codes": codes}


def test_a_straggler_class_with_no_free_spelling_is_refused(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Item 9: where every spelling of the stragglers' class is a published level, the profiler holds the column (no
    pool, no rare code named) and the loader refuses a description that carries the pool (B4e) -- never a twin with
    empty cells the table does not have.

    RED on the merged head's code: the pool was made and its twin wrote ten empty cells. MUTANT: the profiler's and the
    loader's checks of the spelling taken out -- red."""
    monkeypatch.setattr(parsing, "STRAGGLER_TRIES", 3)
    columns = _every_spelling_published(9)
    assert parsing.pool_straggler_spelling(True, frozenset({"1e999", "2e999", "3e999"})) == ""
    document = pl._described(columns, forced_codes=["proc_codes"])
    block = pl._block_of(document, "proc_codes")
    if "pool_in_people" in block:
        (tmp_path / "twin").mkdir()
        twin = pl._twin_column(document, tmp_path / "twin", "proc_codes")
        assert "" not in twin, collections.Counter(twin)[""]
    assert "7e1000" not in json.dumps(block) and "zq word" not in json.dumps(block)
    # ...and the loader refuses the pool a profiler without the check wrote.
    with monkeypatch.context() as patch:
        patch.setattr(profile, "_a_straggler_is_real", lambda *_given: False)
        held_back = pl._described(columns, forced_codes=["proc_codes"])
    assert "pool_in_people" in pl._block_of(held_back, "proc_codes")
    (tmp_path / "load").mkdir()
    with pytest.raises(errors.ProfileError) as raised:
        pl._load(held_back, tmp_path / "load")
    assert "B4e" in f"{raised.value}"
