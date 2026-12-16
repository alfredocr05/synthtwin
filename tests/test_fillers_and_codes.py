"""Gate file of lane FIXI1 (classes G6 and G9 of the third public-data round): a filler number is written as the source
writes it, and a code is no date because a few of its kind read as one.

WHAT WAS BROKEN (release 40l, measured on the public tables of rounds 1 to 3):

* A source writes "no value" as a number of nines -- the perioperative record's laboratory results `9999999` ("not
  reported", 1,175 cells in 21 tests, a median 0.12 per cent of each), a survey's `99999`, `9999` and its reserve
  codes `9997`, `9998` -- and the description's stand-in numbers are its contract's three, judged only where frequent,
  so every other one was a number of the column's tail: drawn from a quantile function reaching up to it, the twin
  wrote 583 laboratory results between 2,388 and 9,999,999 where the real table holds none.
* The dates-in-disguise rule reads each cell alone: 7,209 laboratory codes written `2028-9` (a code and its check
  figure) were read as a year and a month and 3,703 five-figure billing codes as days counted from 1900, held as dates
  and asked about at the Safe Harbor question.

WHAT IS HELD (each clause red on release 40l's code and on its mutant):

* the figures of a filler: one of 7, 8, 9 repeated, or nines ending in 7 or 8, four figures or more;
* the keyed zone keeps a filler standing far outside its test's numbers as its spelling and count, out of its quantile
  function (mutant: `inside_keyed.FILLERS_KEPT` off);
* the relations zone writes a filler on its share of the rows as the source spells it and draws no number between the
  column's own and it (mutant: `inside_relations.FILLERS_KEPT` off);
* codes written in a shape most of whose cells read as no date are no dates; a date column of that shape still is
  (mutant: `date_counts.SHAPES_READ` off);
* five-figure numbers of one code system's width are no day counts; a column of day counts still is (mutant:
  `date_counts.CODES_OF_ONE_WIDTH` off);
* HIPAA: dates as text beside codes of another shape stay held, and so do day counts beside a few other numbers; and
  five-figure numbers past the band that do not recur -- a measurement's, a record number's -- are no code system and
  stay held as on release 40l (red only on its mutant: `date_counts.CODES_RECUR_PARTS` 0).

Every table here is drawn by the standard library's `random` from a seed, at run time; nothing is committed.
"""

from __future__ import annotations

import random

import pytest

from synthtwin import date_counts, inside_keyed, inside_relations, parsing


# -- the figures of a filler ---------------------------------------------------------------------------------------------


@pytest.mark.parametrize("cell", ["9999999", "-99999", "9998", "99997.0", "7777", "88888", " 9999 ", "+999999"])
def test_a_filler_s_figures(cell: str) -> None:
    assert parsing.filler_figures(cell)


@pytest.mark.parametrize("cell", ["999", "1999", "9899", "99.5", "8889", "9999.5", "99a9", "", "-", "1111", "9979"])
def test_figures_that_are_no_filler_s(cell: str) -> None:
    assert not parsing.filler_figures(cell)


# -- the keyed zone ------------------------------------------------------------------------------------------------------


def _results(count: int, fillers: int, seed: int) -> "list[str]":
    """A test's results around 140 written to one place, and `fillers` cells of `9999999`."""
    draw = random.Random(seed)
    cells = [f"{draw.gauss(140, 4):.1f}" for _row in range(count)] + ["9999999"] * fillers
    draw.shuffle(cells)
    return cells


def test_the_keyed_zone_keeps_a_filler_as_its_spelling_out_of_its_numbers() -> None:
    """3,000 results and 15 cells of `9999999` (half a per cent): the marginal keeps the filler with its count and its
    quantile function ends among the results (release 40l: its top points reach 9,999,999 and every draw read between
    them wrote a number in the millions). A filler eight cells hold is left out of the numbers and not kept. RED on
    release 40l and with `inside_keyed.FILLERS_KEPT` off."""
    entry = inside_keyed._marginal(_results(3000, 15, 1))
    assert entry[inside_keyed.FILL] == [["9999999", 15]]
    assert entry["plain"] == 3000
    assert max(entry["grid"]) < 1000  # type: ignore[type-var]
    rare = inside_keyed._marginal(_results(3000, 8, 2))
    assert inside_keyed.FILL not in rare
    assert max(rare["grid"]) < 1000  # type: ignore[type-var]
    drawn = inside_keyed._drawn_of(entry)
    assert drawn.fill == [("9999999", 15)]


def test_a_number_inside_its_column_s_reach_is_no_filler() -> None:
    """`9999` among results that reach 12,000 is a result (inside twenty spreads of the quartiles), kept as a number."""
    draw = random.Random(3)
    cells = [f"{draw.randint(5000, 12000)}" for _row in range(2000)] + ["9999"] * 40
    entry = inside_keyed._marginal(cells)
    assert inside_keyed.FILL not in entry
    assert entry["plain"] == 2040


# -- the relations zone -------------------------------------------------------------------------------------------------


def _words(count: int, seed: int) -> "list[int]":
    draw = random.Random(f"words-{seed}")
    return [draw.getrandbits(64) for _ in range(count)]


def _drawn_with_filler(rows: int, fillers: int) -> "tuple[dict[str, object], list[str]]":
    draw = random.Random("filler-numbers")
    cells = [f"{max(1.0, draw.gauss(100, 15)):.1f}" for _row in range(rows - fillers)] + ["9999999"] * fillers
    draw.shuffle(cells)
    sample = inside_relations.sample_rows(rows)
    found = inside_relations.encode(inside_relations.ColumnSpec("result", 0, inside_relations.NUMBER, 0, (), ""),
                                    cells, sample, None)
    assert found is not None
    zone = inside_relations.fit_zone([found], rows, rows)
    entry = zone["columns"][0]  # type: ignore[index]
    drawn = inside_relations.draw_number(entry, {}, rows, _words(2 * rows, 11))  # type: ignore[arg-type]
    return entry, [cell for cell in drawn.cells if cell]  # type: ignore[return-value]


def test_the_relations_zone_writes_a_filler_on_its_share_as_the_source_spells_it() -> None:
    """4,000 numbers around 100 and 16 cells of `9999999` (0.4 per cent, under the description's stand-in share): the
    twin writes `9999999` on 16 rows, give or take two, and no number between the column's own and it (release 40l: a
    quantile function from 100 to 9,999,999, read between its points). RED on release 40l and with
    `inside_relations.FILLERS_KEPT` off."""
    entry, cells = _drawn_with_filler(4000, 16)
    assert entry[inside_relations.FILL] == [["9999999", 16]]
    assert abs(cells.count("9999999") - 16) <= 2, cells.count("9999999")
    between = [cell for cell in cells if cell != "9999999" and float(cell) > 1000]
    assert between == [], between[:5]


def test_with_fillers_off_the_twin_draws_numbers_in_the_millions(monkeypatch: pytest.MonkeyPatch) -> None:
    """The mutant: `inside_relations.FILLERS_KEPT` off reads the filler as a number of the tail, as release 40l."""
    monkeypatch.setattr(inside_relations, "FILLERS_KEPT", False)
    _entry, cells = _drawn_with_filler(4000, 16)
    assert [cell for cell in cells if cell != "9999999" and float(cell) > 1000]


# -- codes are no dates by chance ----------------------------------------------------------------------------------------


def _lab_codes(count: int, seed: int) -> "list[str]":
    """Codes written as figures, a dash and a check figure, the figures three to five wide (`718-7`, `2028-9`,
    `11555-0`), most of four figures from 1000 to 3999: those from 1900 to 2049 with a check figure 1 to 9 read as a
    year and a month."""
    draw = random.Random(seed)
    out: "list[str]" = []
    for _row in range(count):
        width = draw.choice((3, 4, 4, 4, 5))
        low, high = (1000, 3999) if width == 4 else (10 ** (width - 1), 10 ** width - 1)
        out += [f"{draw.randint(low, high)}-{draw.randint(0, 9)}"]
    return out


def test_codes_a_few_of_which_read_as_dates_are_no_dates() -> None:
    """Laboratory codes some of which read as a year and a month (as 7,209 of the perioperative record's did): nothing
    is held as a date (release 40l: every such code held and asked about). RED on release 40l and with
    `date_counts.SHAPES_READ` off."""
    codes = _lab_codes(5000, 4)
    assert sum(1 for cell in codes if date_counts.date_in_disguise(cell)) >= 100
    assert date_counts.dated_values_blanked(codes) is None


def test_a_column_of_months_in_that_shape_is_still_held() -> None:
    """HIPAA first: a column of months written `2021-3` (the same shape as those codes) reads as dates on every cell
    of its shape, and is held."""
    draw = random.Random(5)
    months = [f"{draw.randint(2000, 2024)}-{draw.randint(1, 9)}" for _row in range(3000)]
    blanked = date_counts.dated_values_blanked(months)
    assert blanked is not None and all(cell == "" for cell in blanked)


def test_dates_as_text_beside_codes_of_another_shape_stay_held() -> None:
    """HIPAA first: answers mixing codes (`1234-5`) with dates written `03/14/2021` hold every date."""
    draw = random.Random(6)
    cells = _lab_codes(3000, 7) + [f"{draw.randint(1, 12):02d}/{draw.randint(1, 28):02d}/20{draw.randint(10, 24)}"
                                   for _row in range(60)]
    blanked = date_counts.dated_values_blanked(cells)
    assert blanked is not None
    assert all(blanked[at] == "" for at in range(3000, 3060))


def _procedure_codes(count: int, seed: int) -> "list[str]":
    """Five-figure procedure codes over their whole width, each written on many rows (a vocabulary of 400 codes, the
    first ones the most frequent): anesthesia codes led by a nought, surgery codes, visit codes from 99,202 (past every
    day a count from 1900 reaches)."""
    draw = random.Random(seed)
    vocabulary = ([f"{draw.randint(100, 1999):05d}" for _code in range(60)]
                  + [f"{draw.randint(10021, 69990)}" for _code in range(300)]
                  + [f"{draw.randint(99202, 99499)}" for _code in range(40)])
    draw.shuffle(vocabulary)
    weights = [1.0 / (1 + place) for place in range(len(vocabulary))]
    return draw.choices(vocabulary, weights=weights, k=count)


def test_five_figure_codes_of_one_width_are_no_day_counts() -> None:
    """Procedure codes, half of which fall inside the band of days counted from 1900 (as 3,703 of the perioperative
    record's billing codes did): nothing is held as a day count. RED on release 40l and with
    `date_counts.CODES_OF_ONE_WIDTH` off."""
    codes = _procedure_codes(5000, 8)
    assert sum(1 for cell in codes if date_counts.counted_figures(cell) == date_counts.DAY_FIGURES) >= 1000
    assert date_counts.dated_values_blanked(codes) is None


def test_numbers_past_the_band_that_do_not_recur_are_no_code_system(monkeypatch: pytest.MonkeyPatch) -> None:
    """HIPAA first: a lab time in minutes either side of a stay (-1,440 to 90,000, a sixth of its five-figure numbers past
    the band) and record numbers one a row from 73,557 (most past the band) are no code system: their five-figure
    numbers inside the band stay held, as on release 40l. RED with `date_counts.CODES_RECUR_PARTS` 0."""
    draw = random.Random(10)
    minutes = [f"{round(draw.uniform(-1440.0, 90000.0))}" for _row in range(20000)]
    records = [f"{73557 + row}" for row in range(10000)]
    for cells, least in ((minutes, 10000), (records, 3000)):
        blanked = date_counts.dated_values_blanked(cells)
        assert blanked is not None
        assert sum(1 for cell in blanked if cell == "") >= least
    assert date_counts.dated_values_blanked(_procedure_codes(5000, 8)) is None
    monkeypatch.setattr(date_counts, "CODES_RECUR_PARTS", 0)
    assert date_counts.dated_values_blanked(minutes) is None


def test_a_column_of_day_counts_beside_a_few_other_numbers_is_still_held() -> None:
    """HIPAA first: days counted from 1900 (an Excel export) beside a few numbers past the band are held."""
    draw = random.Random(9)
    cells = [f"{draw.randint(40000, 46000)}" for _row in range(4000)] + [f"{draw.randint(80000, 99999)}"
                                                                         for _row in range(30)]
    blanked = date_counts.dated_values_blanked(cells)
    assert blanked is not None
    assert sum(1 for cell in blanked if cell == "") == 4000
