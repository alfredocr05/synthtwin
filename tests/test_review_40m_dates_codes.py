"""The outside review of release 40m, items 1 and 11 (lane FIXI1's codes no dates and fillers kept; landing 40m).

ITEM 1 (HIPAA). Lane FIXI1's shape rule (`date_counts.SHAPES_READ`) frees the dates as text of a shape fewer than
half of whose cells read as dates, so that laboratory codes written `2028-9`, a few of which read as a year and a
month, are no dates. A date column whose other cells of the same shape are placeholders that read as no date passed it
too: 15,000 cells `0000-00-00` beside 5,000 real dates `2021-03-14` -- a quarter of the shape -- and every real date
was freed, the column read as two labels, and the twin wrote the 5,000 real dates. A placeholder of nought or of one
figure repeated says nothing of what its column holds, and a code system's other values are many different codes, each
on about as many cells as the codes that read as dates. So the shape frees its dates only where, its placeholders set
aside, fewer than half of its cells read as dates, its cells that do not are `SHAPE_CODES_LEAST` different values or
more, none of them on half of those cells, more different values than its dates, and its dates stand no denser on
their values than `SHAPE_DENSER_MOST` times the others (`date_counts._dates_by_chance`, switch
`date_counts.SHAPE_CODES_READ`).

ITEM 11. Lane FIXI1's fillers (`inside_relations.FILLERS_KEPT`, `inside_keyed.FILLERS_KEPT`) are written as the
source spells them -- after the column's top code: an age column the description top-codes at 90, ages 20 to 80 and
twenty cells `7777`, wrote all twenty `7777`, an age past 89. Under the top code every value past the mark is the
mark, and the description read `7777` as 90; so a filler past a top code's mark is written as the mark, in the
column's own form, on the filler's rows (`inside_relations._fills_written`, `inside_keyed._numbers_dealt`).

Every table here is drawn by the standard library's `random` from a seed, at run time; nothing is committed.
"""

from __future__ import annotations

import random

from synthtwin import date_counts, inside_keyed, inside_relations

# -- item 1: placeholders never free a date ------------------------------------------------------------------------------


def test_the_review_s_column_placeholders_beside_real_dates_holds_every_real_date() -> None:
    """15,000 `0000-00-00` and 5,000 `2021-03-14`: every real date is held (release 40m's merged head freed all 5,000).
    MUTANT: `date_counts.SHAPE_CODES_READ` off -- the shape's share alone frees them."""
    cells = ["0000-00-00"] * 15000 + ["2021-03-14"] * 5000
    random.Random(1).shuffle(cells)
    blanked = date_counts.dated_values_blanked(cells)
    assert blanked is not None
    assert sum(1 for at in range(len(cells)) if cells[at] == "2021-03-14" and blanked[at] != "") == 0


def test_placeholders_of_several_spellings_beside_dates_of_many_days_hold_every_date() -> None:
    """Three placeholder spellings (`0000-00-00`, `9999-99-99`, `0000-00-01`) on 12,000 cells beside 4,000 dates over a
    year of days: every date held."""
    draw = random.Random(2)
    cells = [draw.choice(("0000-00-00", "9999-99-99", "0000-00-01")) for _row in range(12000)]
    cells += [f"2021-{draw.randint(1, 12):02d}-{draw.randint(1, 28):02d}" for _row in range(4000)]
    draw.shuffle(cells)
    blanked = date_counts.dated_values_blanked(cells)
    assert blanked is not None
    assert all(blanked[at] == "" for at in range(len(cells)) if date_counts.date_in_disguise(cells[at]))


def test_impossible_dates_of_many_spellings_beside_dates_of_many_days_hold_every_date() -> None:
    """A messy date column: 12,000 impossible dates of twelve spellings (`2021-02-30` and the like, none on half of
    them) beside 6,000 real dates over 300 days -- more different real dates than impossible ones: every date held."""
    draw = random.Random(3)
    impossible = [f"20{year}-02-{day}" for year in (19, 20, 21, 22) for day in (30, 31)] + [
        f"2021-{month:02d}-31" for month in (4, 6, 9, 11)]
    cells = [draw.choice(impossible) for _row in range(12000)]
    days = [f"2021-{1 + day // 28:02d}-{1 + day % 28:02d}" for day in range(300)]
    cells += [draw.choice(days) for _row in range(6000)]
    draw.shuffle(cells)
    blanked = date_counts.dated_values_blanked(cells)
    assert blanked is not None
    assert all(blanked[at] == "" for at in range(len(cells)) if date_counts.date_in_disguise(cells[at]))


def test_a_few_real_dates_crowded_beside_spread_impossible_ones_stay_held() -> None:
    """Twelve impossible spellings on 1,250 cells each beside ONE real date on 5,000 cells: the date stands four times
    denser on its value than the others on theirs, so it is no code read as a date by chance: held."""
    draw = random.Random(4)
    impossible = [f"20{year}-02-{day}" for year in (16, 17, 18, 19, 20, 21) for day in (30, 31)]
    cells = [spelling for spelling in impossible for _copy in range(1250)] + ["2021-03-14"] * 5000
    draw.shuffle(cells)
    blanked = date_counts.dated_values_blanked(cells)
    assert blanked is not None
    assert sum(1 for at in range(len(cells)) if cells[at] == "2021-03-14" and blanked[at] != "") == 0


def test_ten_placeholder_spellings_spread_beside_dates_of_three_days_stay_held() -> None:
    """Every one-figure placeholder of the shape (`0000-00-00` to `9999-99-99`, ten spellings, 1,200 cells each) beside
    real dates of three days (1,300 cells each): spread like codes and more than the dates, but placeholders say
    nothing of the column, so the dates are judged against no code at all: held. MUTANT: placeholders counted as codes."""
    draw = random.Random(8)
    cells = [f"{figure * 4}-{figure * 2}-{figure * 2}" for figure in "0123456789" for _copy in range(1200)]
    cells += [day for day in ("2021-03-14", "2021-05-02", "2021-07-19") for _copy in range(1300)]
    draw.shuffle(cells)
    blanked = date_counts.dated_values_blanked(cells)
    assert blanked is not None
    assert all(blanked[at] == "" for at in range(len(cells)) if date_counts.date_in_disguise(cells[at]))


def test_five_impossible_spellings_beside_two_real_days_stay_held() -> None:
    """Five impossible dates (1,600 cells each) beside two real days (1,500 cells each): too few different values to be a
    code system's (`SHAPE_CODES_LEAST`), so the dates stay held. MUTANT: the least number of codes not read."""
    draw = random.Random(9)
    cells = [spelling for spelling in ("2021-02-30", "2021-02-31", "2021-04-31", "2021-06-31", "2021-09-31")
             for _copy in range(1600)] + ["2021-03-14"] * 1500 + ["2021-08-01"] * 1500
    draw.shuffle(cells)
    blanked = date_counts.dated_values_blanked(cells)
    assert blanked is not None
    assert all(blanked[at] == "" for at in range(len(cells)) if date_counts.date_in_disguise(cells[at]))


def _lab_codes(count: int, seed: int) -> "list[str]":
    """Codes of a laboratory catalogue: twenty codes of four figures, a dash and a check figure (`1234-5`), three of
    which read as a year and a month (`2028-9`), each code on about as many rows -- the perioperative record's shape:
    17 codes that read as no date and 3 that do, 14 per cent of the cells."""
    draw = random.Random(seed)
    vocabulary = [f"{draw.randint(4000, 9999)}-{draw.randint(0, 9)}" for _code in range(17)] + [
        "2028-9", "1975-2", "1996-8"]
    return [draw.choice(vocabulary) for _row in range(count)]


def test_codes_of_a_catalogue_a_few_of_which_read_as_dates_are_still_freed() -> None:
    """Lane FIXI1's intent stands: a catalogue's codes, three of twenty of which read as a year and a month, are no
    dates (nothing held)."""
    codes = _lab_codes(20000, 5)
    assert sum(1 for cell in codes if date_counts.date_in_disguise(cell)) >= 2000
    assert date_counts.dated_values_blanked(codes) is None


def test_a_catalogue_led_by_one_code_is_held_as_before_the_shape_rule() -> None:
    """A catalogue one code of which is on more than half of the cells that read as no date reads as a placeholder's:
    its codes that read as dates are held, as on release 40l (HIPAA first; such a code column's dates question is put
    as it was)."""
    draw = random.Random(6)
    codes = ["4321-0"] * 12000 + _lab_codes(8000, 6)
    draw.shuffle(codes)
    blanked = date_counts.dated_values_blanked(codes)
    assert blanked is not None
    assert all(blanked[at] == "" for at in range(len(codes)) if date_counts.date_in_disguise(codes[at]))


# -- item 11: a filler past a top code's mark is written as the mark ------------------------------------------------------


def _words(count: int, seed: int) -> "list[int]":
    draw = random.Random(f"words-{seed}")
    return [draw.getrandbits(64) for _ in range(count)]


def _ages_with_filler(rows: int, fillers: int, top: int) -> "tuple[dict[str, object], list[str]]":
    """Ages 20 to 80 and `fillers` cells `7777`, drawn by the relations zone with the column's top code `top`."""
    draw = random.Random("ages-filler")
    cells = [f"{draw.randint(20, 80)}" for _row in range(rows - fillers)] + ["7777"] * fillers
    draw.shuffle(cells)
    sample = inside_relations.sample_rows(rows)
    found = inside_relations.encode(inside_relations.ColumnSpec("age", 0, inside_relations.NUMBER, top, (), ""),
                                    cells, sample, None)
    assert found is not None
    zone = inside_relations.fit_zone([found], rows, rows)
    entry = zone["columns"][0]  # type: ignore[index]
    drawn = inside_relations.draw_number(entry, {}, rows, _words(2 * rows, 13))  # type: ignore[arg-type]
    return entry, [cell for cell in drawn.cells if cell]  # type: ignore[return-value]


def test_the_relations_zone_writes_a_filler_past_the_top_code_as_the_mark() -> None:
    """A top-coded age column (90): no cell past 90 is written, and the filler's twenty rows are written `90`, give or
    take two (release 40m's merged head wrote `7777` on twenty rows). Without a top code the filler is written as the
    source spells it, as lane FIXI1 made it. MUTANT: the filler written before the cap (the merged head's
    `_fills_written`)."""
    entry, cells = _ages_with_filler(4000, 20, 90)
    assert entry[inside_relations.FILL] == [["7777", 20]]
    assert [cell for cell in cells if float(cell) > 90] == []
    assert abs(cells.count("90") - 20) <= 2, cells.count("90")
    _entry, plain = _ages_with_filler(4000, 20, 0)
    assert abs(plain.count("7777") - 20) <= 2


def test_the_keyed_zone_writes_a_filler_past_the_top_code_as_the_mark() -> None:
    """A key block the description top-codes at 90 (ages 20 to 80 and twenty `7777`): its rows planned a filler are
    written `90`, never `7777`; a block without a top code keeps the filler as the source spells it. MUTANT: the
    filler written before the cap (the merged head's `_numbers_dealt`)."""
    draw = random.Random(7)
    cells = [f"{draw.randint(20, 80)}" for _row in range(380)] + ["7777"] * 20
    drawn = inside_keyed._drawn_of(inside_keyed._marginal(cells))
    assert drawn.fill == [("7777", 20)]
    have = [f"{draw.randint(20, 80)}" for _row in range(40)]
    for cap, written in ((inside_keyed.TOP_CODE, "90"), (0, "7777")):
        wants = [inside_keyed._Want(row, None, float(row), float(row), drawn, True, cap, (row + 0.5) / 40,
                                    "7777" if row < 10 else None) for row in range(40)]
        out = inside_keyed._numbers_dealt(wants, have, {row: row for row in range(40)})
        assert [out[row] for row in range(10)] == [written] * 10, (cap, [out[row] for row in range(10)])
        assert all(inside_keyed.plain_number(out[row]) is not None for row in range(40))
        if cap:
            assert all(float(out[row]) <= cap for row in range(40))
