"""Gate file of lane FIXB1, item 4: a label target's designs are made a level at a time, the same values, one held at once.

ROUND 2 OF THE PUBLIC-DATA TRIALS (release 40i): the careful answers to a discharge table of 282,569 rows and 33
columns modelled 31 columns in the private model, and its fit grew to 7,984 MB at the 16th and was stopped by the
memory bound of two machine slots; on an 8 GB computer the table could not be twinned at all. A label target's
baseline-category fits each read the rows of their level and of the reference level, and `inside_relations._design`
made every level's design at once, the reference level's rows copied into each: a label of 30 modelled levels whose
reference holds 60 per cent of the rows held about 30 copies of those rows, a list of pointers a term.

THE RULE. `inside_relations.LevelDesigns` holds the whole design once and makes a level's design -- the same lists of
the same values -- when it is read (`_level_design`), letting the last one go: one level's design stands at a time.
A label of at most `EXTRA_LEVELS_CAP` levels, whose extras read every level for each block, has every level's
design made at once, as before (a few copies), and the whole design let go.
Every fit and statistic reads the values it read before, so the zone is the same bits (measured on the planning
record's stand-in: FIXB-1).

Each test is red on its mutant, named in its docstring. Every table is invented here, at run time; nothing is
committed.
"""

from __future__ import annotations

import random
import tracemalloc

from synthtwin import inside_relations as R


def _label_target(rows: int, levels: int, reference_share: float, seed: int) -> "tuple[R.Target, dict[str, R.Frame]]":
    """A label target of ``levels`` codes, its reference (code 0) on ``reference_share`` of the rows, and two label
    parents of twenty levels each, as frames of the fit."""
    draw = random.Random(seed)
    codes = [0 if draw.random() < reference_share else 1 + draw.randrange(levels - 1) for _row in range(rows)]
    target = R.Target(R.LABEL, [], list(range(rows)), codes, levels)
    frames = {
        "first": R.fit_frame(R.LABEL, [], [], [(code * 7 + draw.randrange(3)) % 20 for code in codes]),
        "second": R.fit_frame(R.LABEL, [], [], [draw.randrange(20) for _row in range(rows)]),
    }
    return target, frames


def _blocks(frames: "dict[str, R.Frame]") -> "list[R.Block]":
    found: "list[R.Block]" = []
    for name in sorted(frames):
        block = R.main_block(name, frames[name])
        if block is not None:
            found += [block]
    return found


def test_each_level_s_design_is_the_slice_of_the_whole_design() -> None:
    """A level's design is the whole design's columns read on that level's rows (its own and the reference's), the
    reference level none; a number target's one design its present rows. MUTANT: a level read on its own rows alone
    (the reference's left out) -- the slices differ."""
    target, frames = _label_target(3000, 8, 0.5, 1)
    blocks = _blocks(frames)
    design = R._design(target, blocks, frames, 3000)
    whole: "list[list[float]]" = [[1.0 for _row in range(3000)]]
    for block in blocks:
        whole += R._evaluated(block, frames, 3000, None)
    assert R._level_design(design, 0) == [] and R._design_width(design, 0) == 0
    for level in range(1, 8):
        keep = [row for row in range(3000) if target.codes[row] in (0, level)]
        assert R._level_design(design, level) == [[column[row] for row in keep] for column in whole]
        assert R._design_width(design, level) == len(whole)


def test_reading_every_level_in_turn_holds_one_level_s_design_not_every_level_s() -> None:
    """Every level's design read in turn, as `_fits` and a block's statistic read them, for a label of 30 levels whose
    reference holds 60 per cent of 20,000 rows beside two label parents of twenty levels: the traced peak stays under a
    third of what every level's design at once takes. MUTANT: every level's design made at once and kept (`_design`
    as before lane FIXB1) -- the peak about thirty times one level's design."""
    target, frames = _label_target(20000, 30, 0.6, 3)
    blocks = _blocks(frames)
    tracemalloc.start()
    try:
        design = R._design(target, blocks, frames, 20000)
        widths = 0
        for level in range(1, 30):
            widths += len(R._level_design(design, level))
        _current, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    terms = R._design_width(design, 1)
    assert widths == 29 * terms and terms > 20
    reference = len([code for code in target.codes if code == 0])
    every_level = 29 * terms * reference * 8
    assert peak < every_level / 3, (peak, every_level)


def test_the_fits_are_the_same_bits_level_by_level() -> None:
    """The fits made a level at a time are the fits of the designs made at once, coefficient for coefficient. MUTANT:
    a level's design read on another level's rows -- the coefficients move."""
    target, frames = _label_target(1600, 8, 0.4, 4)
    blocks = _blocks(frames)[:1]
    lazy = R._fits(target, R._design(target, blocks, frames, 1600))
    whole: "list[list[float]]" = [[1.0 for _row in range(1600)]]
    for block in blocks:
        whole += R._evaluated(block, frames, 1600, None)
    for level in range(1, 8):
        keep = R._label_rows(target, level)
        columns = [[column[row] for row in keep] for column in whole]
        response = [1.0 if target.codes[row] == level else 0.0 for row in keep]
        fit = lazy[level - 1]
        if fit is None:
            continue
        assert fit.beta == R.logistic(columns, response).beta


def test_a_target_of_few_levels_holds_every_level_s_design_at_once() -> None:
    """A label of at most `EXTRA_LEVELS_CAP` levels, whose extras read every level for each block they try, has every
    level's design made at once -- the same slices -- and the whole design let go: a few copies of the reference rows,
    as before lane FIXB1, and no level made again for each block. MUTANT: the few levels' rule left out -- every
    level's design made again each time another is read."""
    target, frames = _label_target(1200, R.EXTRA_LEVELS_CAP, 0.4, 5)
    blocks = _blocks(frames)
    design = R._design(target, blocks, frames, 1200)
    whole: "list[list[float]]" = [[1.0 for _row in range(1200)]]
    for block in blocks:
        whole += R._evaluated(block, frames, 1200, None)
    assert design.whole == [] and len(design.every) == R.EXTRA_LEVELS_CAP
    for level in range(1, R.EXTRA_LEVELS_CAP):
        keep = R._label_rows(target, level)
        assert design.every[level] == [[column[row] for row in keep] for column in whole]
        assert R._level_design(design, level) is design.every[level]
        assert R._design_width(design, level) == len(whole)
    assert R._level_design(design, 0) == [] and R._design_width(design, 0) == 0
