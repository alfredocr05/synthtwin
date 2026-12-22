"""Enter is safe on ordinary measurements: the age, ZIP and date readings ask for evidence beyond the shape of the numbers (lane PUBFIX-1).

MEASURED on the public tables of round 1 (public head fe98d2b3, every
question left at Enter): a survey's weight, waist, pulse, three diastolic
pressures, HDL, ALT, AST and urine albumin/creatinine were capped at 90 as
possible ages over 89; a long table's mean arterial pressures (and, its key
column hidden, its whole value column) and an intensive-care table's BUN the same; a
year of discharge, a lab time and a discharge time in minutes, every ICD-9
diagnosis and procedure column and a payment were held whole as possible
ZIP codes; a survey's two weights were left blank on three rows in four as
possible dates. Each reading now needs what no measurement has:

- AGES (`taxonomy.safe_harbor_reach`): in a column of bare numbers,
  numbers from 111 to 125 years on at least the floor's rows and on one in
  a hundred of its numbers, seven different numbers among them, a quarter
  of them below 90, say no ages -- where nothing else says ages (its name,
  an answer, a unit, a word, a letter or a band in a cell); and lane
  RX-1's measurement names take a claim's `_AMT` and a long table's `BUN`.
  ONE IN A HUNDRED since release 40h's outside review (item 1, its cases
  in `tests/test_review_40h.py`): one in a thousand freed ages beside
  twenty typing slips, so a survey's diastolic pressures and HDL (one in
  five hundred and fewer) keep their age question again.
- ZIP CODES (`taxonomy.safe_harbor_reach`, `taxonomy.named_as_no_zip`): a
  name saying a year, a time from an event, a code system or an amount.
  The numbers free nothing: not numbers below nought or of six figures,
  which births written as days from 1970 or as month, day and year have,
  and not ten different numbers all multiples of ten, which real ZIP codes
  ending in nought have (release 40h's outside review, item 2).
- DAY COUNTS (`date_counts.dated_values_blanked`,
  `taxonomy.named_as_no_day_count`): a column writing ten different numbers
  of four whole figures, ten of six to eight, none of them a date, and ten
  of five past 60,000 (past every day counted from 1900 before 2064), or
  named for minutes, seconds or a coding system with no date word, holds
  none of its five-figure numbers as days; seconds and milliseconds stay
  held, and a name saying money is left to the twin's screens (decision 5).

HIPAA FIRST, both ways: true ages (18 to 104, 18 to 110, the very old,
beside typing slips and placeholders, named, said, an age word in a cell),
true ZIP codes (five figures, four that lost their nought, ZIP+4 in nine
figures, beside survey codes below nought or typing slips, a name with a
place beside a year, a name saying ZIP beside slips), births written as
plain numbers, and true day counts (beside answers, SAS days of four and
five figures, beside six-figure numbers alone, beside stamps of eight
figures or garbled entries) keep their readings exactly. Each case names the mutant that turns
it red. Every table is invented and drawn from its seed here, at the
owner's table floor (20,000 rows).
"""

from __future__ import annotations

import contextlib
import csv
import datetime
import io
import json
import math
import pathlib
import random

import pytest

from synthtwin import cli, date_counts, taxonomy

ROWS = 20_000
FLOOR = 11


def _reach(cells: "list[str]", **said: bool) -> str:
    return taxonomy.safe_harbor_reach(cells, False, frozenset({""}), FLOOR, **said)


def _weights(seed: int) -> "list[str]":
    """Body weights in kilograms with one decimal, children and adults, a few past 125 (a survey's)."""
    draw = random.Random(seed)
    return [f"{min(242.6, max(3.1, draw.gauss(80.0, 22.0))):.1f}" for _row in range(ROWS)]


def _diastolic(seed: int) -> "list[str]":
    """Diastolic pressures read to the nearest 2 mmHg, 0 to 140."""
    draw = random.Random(seed)
    return [f"{2 * round(min(140.0, max(0.0, draw.gauss(71.0, 13.5))) / 2)}" for _row in range(ROWS)]


def _hdl(seed: int) -> "list[str]":
    """HDL cholesterol in mg/dL, whole, a long right tail."""
    draw = random.Random(seed)
    return [f"{min(226, max(6, round(math.exp(draw.gauss(math.log(52.0), 0.3)))))}" for _row in range(ROWS)]


def _mean_arterial(seed: int) -> "list[str]":
    """Mean arterial pressures of an intensive-care table, whole."""
    draw = random.Random(seed)
    return [f"{min(299, max(20, round(draw.gauss(80.0, 16.0))))}" for _row in range(ROWS)]


def _bun(seed: int) -> "list[str]":
    """Blood urea nitrogen of an intensive-care table in mg/dL, whole, a long right tail."""
    draw = random.Random(seed)
    return [f"{min(212, max(1, round(math.exp(draw.gauss(math.log(22.0), 0.65)))))}" for _row in range(ROWS)]


_MEASURES = {
    "weight": _weights, "diastolic": _diastolic, "hdl": _hdl, "map": _mean_arterial, "bun": _bun,
}


def _ages(seed: int, mean: float = 60.0, spread: float = 18.0, low: int = 18, high: int = 104) -> "list[str]":
    draw = random.Random(seed)
    return [f"{min(high, max(low, round(draw.gauss(mean, spread))))}" for _row in range(ROWS)]


@pytest.mark.parametrize("measure", ["map", "weight"])
def test_a_measurement_whose_numbers_run_past_any_lifetime_is_no_age(measure: str) -> None:
    """Weights and mean arterial pressures under a neutral reading: on the base each was in the age reach (its numbers 0 to 125 but for a few, some past 89); now neither is, one in a hundred of their numbers and more lying from 111 to 125. Red where the rule is switched off (`past_lives` False): each reads `ages`."""
    cells = _MEASURES[measure](20261211)
    beyond = sum(1 for cell in cells if 110 < float(cell) <= 125)
    assert beyond >= FLOOR and 100 * beyond >= len(cells), beyond
    assert _reach(cells) == ""


@pytest.mark.parametrize("measure", ["bun", "diastolic", "hdl"])
def test_a_measurement_few_of_whose_numbers_pass_110_keeps_its_age_question(measure: str) -> None:
    """Diastolic pressures, HDL and BUN under a neutral reading, under one in a hundred of their numbers from 111 to 125: a share a column of ages beside typing slips can have, so each stays in the age reach and is asked (release 40h's outside review, item 1; a name saying `BUN` frees it, below). Red where one in a thousand is asked again."""
    cells = _MEASURES[measure](20261211)
    beyond = sum(1 for cell in cells if 110 < float(cell) <= 125)
    assert beyond >= FLOOR and 100 * beyond < len(cells), beyond
    assert _reach(cells) == taxonomy.SAFE_HARBOR_AGES


def test_what_says_ages_keeps_a_measurement_shaped_column_in_the_reach() -> None:
    """HIPAA first: the same weights whose name or answer says ages (``said``, ``named``), one cell of which names an age (`age 95`) or writes an age's band (`>89`), stay in the age reach: the rule reads bare numbers alone, and a cell with a word, a unit, a letter or a band is the units' rule's to read. Red where the rule reads before what says ages (``said`` and ``named`` ignored), or where it reads cells that are no bare numbers (`bare` not asked)."""
    cells = _weights(7)
    assert _reach(cells) == ""
    assert _reach(cells, said=True) == taxonomy.SAFE_HARBOR_AGES
    assert _reach(cells, named=True) == taxonomy.SAFE_HARBOR_AGES
    for saying in ("age 95", ">89", "90+"):
        worded = list(cells)
        worded[1234] = saying
        assert _reach(worded) == taxonomy.SAFE_HARBOR_AGES, saying


def _uniform_ages(seed: int, low: int, high: int, rows: int = ROWS) -> "list[str]":
    draw = random.Random(seed)
    return [f"{draw.randint(low, high)}" for _row in range(rows)]


def _very_old(seed: int) -> "list[str]":
    """A study of the very old: ages 85 to 115, most past 89."""
    draw = random.Random(seed)
    return [f"{min(115, max(85, round(draw.gauss(97.0, 6.0))))}" for _row in range(ROWS)]


def _with_slips(cells: "list[str]", slips: int, seed: int) -> "list[str]":
    draw = random.Random(seed)
    out = list(cells)
    for place in draw.sample(range(len(out)), slips):
        out[place] = f"{draw.randint(111, 125)}"
    return out


@pytest.mark.parametrize(
    "ages",
    [
        pytest.param(_ages(1), id="ages-18-to-104"),
        pytest.param(_uniform_ages(2, 18, 110), id="ages-18-to-110"),
        pytest.param(_very_old(3), id="the-very-old"),
        # ...on 2,000 rows, where ten slips are one row in two hundred: the floor's rows alone keep it.
        pytest.param(_with_slips(_ages(4)[:2000], FLOOR - 1, 4), id="slips-on-fewer-rows-than-the-floor"),
        pytest.param(_with_slips(_ages(5), 15, 5), id="slips-on-fewer-than-one-row-in-a-thousand"),
        pytest.param(_ages(6)[: ROWS - 600] + ["999"] * 200 + ["888"] * 200 + ["-1"] * 200, id="placeholders"),
        # ...and a registry's ages written `000` to `120` (the orchestrator's ruling R2 of 2026-10-25), a share past 110
        # no population has: a padding nought is a code's or a registry's form, and the rule reads bare numbers alone.
        pytest.param([f"{min(120, int(random.Random(7 + row).expovariate(1 / 40))):03d}" for row in range(ROWS)],
                     id="padded-registry-ages"),
    ],
)
def test_true_ages_keep_their_reach(ages: "list[str]") -> None:
    """Ages from 18 to 104, uniform ages to 110 (lane RX-1's), ages of the very old (85 to 115, a quarter of them or more past 89), typing slips from 111 to 125 on fewer rows than the floor or on fewer than one row in a thousand, placeholders, and a registry's padded ages stay in the age reach with no name read. Red where the quarter below 90 is not asked (the very old), where the floor's rows are not asked (the first slips), where the share is not asked (the second slips) or where a padded number counts as bare (the registry)."""
    # ...a column written mostly with a padding nought is a code's spelling unless a person said it is a
    # measurement (P4-D401's padded question answered, ruling R2): the registry's ages are asked so.
    padded = sum(1 for cell in ages if cell[:1] == "0" and len(cell) > 1) * 2 > len(ages)
    assert taxonomy.safe_harbor_reach(ages, False, frozenset({""}), FLOOR, False, padded) == taxonomy.SAFE_HARBOR_AGES


def test_a_long_tables_age_key_keeps_its_cap_where_its_pressures_leave_theirs() -> None:
    """Key by key, as a long table's value column is described: mean arterial pressures under the key `MAP` read no ages, the same table's ages under the key `Age` (16 to 90) stay top-coded by the key's name. Red where the rule is switched off (MAP reads `ages`, the base's twin wrote every MAP of 90 or more as 90)."""
    pressures = _mean_arterial(11)
    ages = _ages(12, 64.0, 17.0, 16, 90)[:1100]
    assert _reach(pressures) == ""
    named = taxonomy.named_as_an_age("Age")
    assert _reach(ages, named=named, said=named) == taxonomy.SAFE_HARBOR_AGES


def test_an_amount_or_bun_named_so_is_a_measurement_and_no_age() -> None:
    """Lane RX-1's names of a measurement no age is, widened: a claim's amounts written `_AMT` (`CLM_PASS_THRU_PER_DIEM_AMT`, capped at 90 by Enter on the public claims table) and a long table's `BUN` key; a name naming an age too stays an age (`age_amt`). Red where the new words are not in `MEASUREMENT_NAME_WORDS`."""
    for name in ("CLM_PASS_THRU_PER_DIEM_AMT", "NCH_PRMRY_PYR_CLM_PD_AMT", "BUN", "copay_charge", "visit_fee", "drug_cost"):
        assert taxonomy.named_as_a_measurement(name), name
    for name in ("age_amt", "value", "ptage"):
        assert not taxonomy.named_as_a_measurement(name), name


# -- ZIP CODES --------------------------------------------------------------------------------------------------------

_NO_ZIP_NAMES = (
    "hospitaldischargeyear", "OBDATEYR", "SRVY_YR", "birth_year", "labresultoffset", "unitdischargeoffset",
    "ICD9_DGNS_CD_1", "ADMTNG_ICD9_DGNS_CD", "ICD9_PRCDR_CD_3", "CLM_PMT_AMT", "drug_cost", "claim_amount",
)
_ZIP_NAMES = (
    "zip", "ZIPCODE", "residence_zip", "zip_dx", "residence_zip_year", "postal_code", "value", "v12", "c9", "VARSTR", "PSTRAT",
    "stratum", "patient_no", "costume_code", "yearling_zip", "HICOSTR1_A", "dx_date", "payment_date", "procedure_dt",
    "offset_day",
)


def test_names_that_say_no_zip_code() -> None:
    """A year, a time from an event, a code system or an amount, as a word read whole or at the end of a word run together; never a name that says a place too (`zip_dx`, `residence_zip_year`), or a date or a time other than a year (`dx_date`, `payment_date`: dates written as numbers, which the ZIP reach holds whole), a neutral name, a word merely holding one (`costume_code`, `HICOSTR1_A`) or a survey's stratum (which may be drawn by place). Red where the place is not read first (`zip_dx` reads True), where a date's word is not read (`dx_date` reads True) or where the endings are not read (`hospitaldischargeyear` reads False)."""
    for name in _NO_ZIP_NAMES:
        assert taxonomy.named_as_no_zip(name), name
    for name in _ZIP_NAMES:
        assert not taxonomy.named_as_no_zip(name), name


def test_a_years_name_frees_only_years_that_show_no_age_over_89(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """`profile` at Enter on 20,000 rows: a discharge year (2014 and 2015) and a visit's year (2023) under names saying a year are put no ZIP question and published as written, where the base held both whole as possible ZIP codes; years of birth from 1922 to 2008 under a name saying a year (`birth_year`), some showing an age of 90 or more, its fixed-width question answered `measurement` as lane SH2's shapes answer it, stay held whole as possible years or ZIP codes, as before (the years' top code would let the twin write such years: 1,014 at 20,000 rows, measured), and so do the recent years under a neutral name. Red where the year's name frees years of birth too (the age over 89 not asked) or where it frees nothing."""
    for name in ("hospitaldischargeyear", "OBDATEYR", "SRVY_YR", "birth_year"):
        assert taxonomy.named_as_years(name), name
    for name in ("labresultoffset", "ICD9_DGNS_CD_1", "value", "c4"):
        assert not taxonomy.named_as_years(name), name
    monkeypatch.setattr(cli, "_there_is_somebody_to_ask", lambda: False)
    draw = random.Random(81)
    rows = []
    for row in range(ROWS):
        age = draw.randint(18, 104) if draw.random() < 0.3 else draw.randint(18, 89)
        rows += [[f"P{100000 + row}", f"{draw.choice((2014, 2015))}", "2023", f"{2026 - age}", f"{draw.choice((2014, 2015))}"]]
    source = tmp_path / "t.csv"
    _write(source, ["pid", "hospitaldischargeyear", "OBDATEYR", "birth_year", "c4"], rows)
    screen = io.StringIO()
    with contextlib.redirect_stdout(screen), contextlib.redirect_stderr(screen):
        assert cli.main(["profile", f"{source}", "--out-dir", f"{tmp_path}", "--replace", "--measurement", "birth_year",
                         "--measurement", "c4"]) == 0, screen.getvalue()[-2000:]
    asked = {f"{entry.get('column')}": entry.get("read_as_now") for entry in
             json.loads((tmp_path / "t-questions.json").read_text(encoding="utf-8")).get("asked", [])}
    blocks = {f"{block['name']}": block for block in json.loads((tmp_path / "t-profile.json").read_text(encoding="utf-8"))["columns"]}
    for name in ("hospitaldischargeyear", "OBDATEYR"):
        assert name not in asked, (name, asked.get(name))
        assert blocks[name]["role"] != taxonomy.ROLE_IDENTIFIER, name
    assert asked.get("birth_year") == "yes", asked
    assert blocks["birth_year"]["role"] == taxonomy.ROLE_IDENTIFIER
    assert asked.get("c4") == "yes", asked


def _true_zips(seed: int) -> "list[str]":
    """Five-figure ZIP codes of one state, written as numbers, three hundred of them."""
    draw = random.Random(seed)
    codes = [f"{draw.randint(50001, 52809)}" for _code in range(300)]
    return [draw.choice(codes) for _row in range(ROWS)]


def _england_zips(seed: int) -> "list[str]":
    """ZIP codes of New England and New York written as numbers: four figures where the nought was lost, five where none was."""
    draw = random.Random(seed)
    codes = [f"{draw.choice((draw.randint(1001, 6999), draw.randint(10001, 14999)))}" for _code in range(300)]
    return [draw.choice(codes) for _row in range(ROWS)]


def _lab_minutes(seed: int) -> "list[str]":
    """A lab time in minutes from admission to intensive care: a day before to two months after."""
    draw = random.Random(seed)
    return [f"{round(draw.uniform(-1440.0, 90000.0))}" for _row in range(ROWS)]


def _payments(seed: int) -> "list[str]":
    """A claim's payment rounded to ten dollars, mostly four and five figures."""
    draw = random.Random(seed)
    return [f"{10 * round(math.exp(draw.gauss(math.log(9000.0), 0.6)) / 10)}" for _row in range(ROWS)]


def test_numbers_no_zip_code_writes_leave_the_zip_reach() -> None:
    """A name saying no ZIP code (``zip_free``) frees ZIP-shaped numbers -- payments rounded to ten, ZIP-shaped figures; their numbers alone free nothing: payments rounded to ten under a neutral name stay in the ZIP reach, as ten real ZIP codes ending in nought would (release 40h's outside review, item 2). Red where the name is switched off."""
    payments = _payments(23)
    assert _reach(payments) == taxonomy.SAFE_HARBOR_ZIPS
    assert _reach(payments, zip_free=True) == ""
    assert _reach(_true_zips(24), zip_free=True) == ""


def _births_as_numbers(seed: int) -> "dict[str, list[str]]":
    """Births of 1928 to 2005 written as plain numbers: days counted from 1970 (below nought before it), month, day and year run together (`31285`, six figures from October), and seconds from 1970 to the day's midnight or to a minute of it (every one a multiple of ten)."""
    draw = random.Random(seed)
    births = [datetime.date(1928, 1, 1) + datetime.timedelta(days=draw.randint(0, 28500)) for _row in range(ROWS)]
    epoch = datetime.date(1970, 1, 1)
    return {"days-from-1970": [f"{(born - epoch).days}" for born in births],
            "month-day-year": [f"{int(born.strftime('%m%d%y'))}" for born in births],
            "seconds-to-midnight": [f"{(born - epoch).days * 86400}" for born in births],
            "seconds-to-a-minute": [f"{(born - epoch).days * 86400 + 60 * draw.randint(0, 1439)}" for born in births]}


def test_births_written_as_numbers_stay_held_whole() -> None:
    """HIPAA first: births written as days from 1970, as month, day and year run together, or as seconds from 1970 stay in the ZIP reach, held whole as on the base -- numbers below nought or of six figures free nothing, and no count of multiples of ten frees anything. Measured: two signals of this lane's first draft (ten different numbers below nought; ten different whole numbers of six figures) took the first two out of it, and the twin of each, at Enter, wrote 7,124 and 8,158 of its 20,000 cells as a real person's birth date (held: none); its tens, counted on nine figures too, took the seconds out (the suite's counted dates, `test_counted_dates_room.py`, turned red). Red where any of the three comes back."""
    for shape, cells in _births_as_numbers(37).items():
        assert _reach(cells) == taxonomy.SAFE_HARBOR_ZIPS, shape


def test_true_zip_codes_keep_their_reach() -> None:
    """Five-figure ZIP codes; New England's that lost their nought (four figures) beside five; ZIP+4 written in nine figures; ZIP codes beside a survey's five codes below nought on a tenth of the rows; twelve ZIP codes ending in nought among others; and ZIP codes beside typing slips -- a sixth figure typed, or twelve different codes below nought, on one row in two hundred -- stay ZIP codes (release 40h's outside review, item 2, takes ZIP codes every one ending in nought too). Red where numbers below nought or of six figures, or ZIP codes ending in nought, free the reach."""
    assert _reach(_true_zips(31)) == taxonomy.SAFE_HARBOR_ZIPS
    assert _reach(_england_zips(32)) == taxonomy.SAFE_HARBOR_ZIPS
    draw = random.Random(32)
    plus_four = [f"{draw.randint(50001, 52809)}{draw.randint(1000, 9999)}" for _row in range(2000)]
    assert _reach(plus_four) == taxonomy.SAFE_HARBOR_ZIPS
    coded = _true_zips(33)
    for place in range(0, ROWS, 10):
        coded[place] = ("-1", "-7", "-8", "-9", "-15")[place // 10 % 5]
    assert _reach(coded) == taxonomy.SAFE_HARBOR_ZIPS
    tens = [f"{50010 + 10 * place}" for place in range(12)] * 100 + _true_zips(34)[:800]
    assert _reach(tens) == taxonomy.SAFE_HARBOR_ZIPS
    slipped = _true_zips(35)
    for place in range(0, ROWS, 200):
        slipped[place] = f"{slipped[place]}{place // 200 % 10}"
    assert len({cell for cell in slipped if len(cell) == 6}) >= 10
    assert _reach(slipped) == taxonomy.SAFE_HARBOR_ZIPS
    signed = _true_zips(36)
    for place in range(0, ROWS, 200):
        signed[place] = f"-{1 + place // 200 % 12}"
    assert _reach(signed) == taxonomy.SAFE_HARBOR_ZIPS


# -- DAY COUNTS -------------------------------------------------------------------------------------------------------


def _survey_weights(seed: int) -> "list[str]":
    """A survey's sampling weights, 2,500 to 430,000, six decimals."""
    draw = random.Random(seed)
    return [f"{min(433085.0, max(2571.0, math.exp(draw.gauss(math.log(30000.0), 0.8)))):.6f}" for _row in range(ROWS)]


def test_a_measurement_crossing_the_widths_of_day_counts_holds_none_of_them() -> None:
    """Survey weights from four to six figures: none of their five-figure values is held as a day count (the base left 73 per cent of them blank); without their six-figure values they are held as before. Red where the range is not read (`crossed` False)."""
    weights = _survey_weights(41)
    assert date_counts.dated_values_blanked(weights) is None
    lower = [cell for cell in weights if float(cell) < 100000.0]
    held = date_counts.dated_values_blanked(lower)
    assert held is not None
    assert sum(1 for cell in held if not cell) > ROWS // 2


def test_true_day_counts_are_still_held() -> None:
    """HIPAA first: spreadsheet day counts beside a few answers, SAS day counts of four and five figures (births 1930 to 2005, the four-figure ones no rule reads), day counts beside six-figure numbers alone, day counts beside early four-figure counts, dates written year, month and day (`19850312`, stamps of eight figures) and a few five-figure numbers past 60,000, day counts from 1900 to 2005 with a figure typed after one in a hundred of them (six figures, ten different and more, and a few five-figure ones past 60,000), and day counts beside four-figure and six-figure numbers and five different ones past 60,000 keep every five-figure count held. Red where the range is read from one side only, where a date of six to eight figures counts in the range, or where the five figures past every day (from 60,000: ten different, on one in two hundred of the five-figure rows) are not asked."""
    draw = random.Random(51)
    answered = [f"{draw.randint(32874, 45658)}" if draw.random() < 0.6 else f"{draw.randint(1, 5)}" for _row in range(ROWS)]
    held = date_counts.dated_values_blanked(answered)
    assert held is not None
    assert all(not cell for cell, real in zip(held, answered) if len(real) == 5)
    sas = [f"{draw.randint(-10957, 16436)}" for _row in range(ROWS)]
    held = date_counts.dated_values_blanked(sas)
    assert held is not None
    assert all(not cell for cell, real in zip(held, sas) if len(real.lstrip("-")) == 5)
    beside_six = [f"{draw.randint(32874, 45658)}" if draw.random() < 0.6 else f"{draw.randint(100000, 999999)}"
                  for _row in range(ROWS)]
    held = date_counts.dated_values_blanked(beside_six)
    assert held is not None
    assert all(not cell for cell, real in zip(held, beside_six) if len(real) == 5)
    mixed: "list[str]" = []
    for _row in range(ROWS):
        shape = draw.random()
        if shape < 0.1:
            mixed += [f"{draw.randint(1000, 9999)}"]
        elif shape < 0.3:
            mixed += [f"{draw.randint(1930, 2005)}{draw.randint(1, 12):02d}{draw.randint(1, 28):02d}"]
        elif shape < 0.31:
            mixed += [f"{draw.randint(60000, 99999)}"]
        else:
            mixed += [f"{draw.randint(10958, 38717)}"]
    held = date_counts.dated_values_blanked(mixed)
    assert held is not None
    assert all(not cell for cell, real in zip(held, mixed) if len(real) == 5 and real < "60000")
    garbled = [f"{draw.randint(1, 38717)}" for _row in range(ROWS)]
    for place in range(0, ROWS, 100):
        garbled[place] = f"{garbled[place]}{place // 100 % 10}"
    assert len({cell for cell in garbled if len(cell) == 6}) >= 10
    held = date_counts.dated_values_blanked(garbled)
    assert held is not None
    assert all(not cell for cell, real in zip(held, garbled) if len(real) == 5 and real < "60000")
    few = ([f"{draw.randint(10000, 38717)}" for _row in range(1000)] + [f"{1000 + 37 * value}" for value in range(20)]
           + [f"{123457 + 91 * value}" for value in range(20)] + [f"{61000 + 1000 * value}" for value in range(5)] * 2)
    held = date_counts.dated_values_blanked(few)
    assert held is not None
    assert all(not cell for cell, real in zip(held, few) if len(real) == 5 and real < "60000")


_SPAN_NAMES = (
    "labresultoffset", "unitdischargeoffset", "minutes_from_admit", "op_duration", "ICD9_DGNS_CD_1", "ICD9_PRCDR_CD_3",
    "CLM_DRG_CD",
)
_NO_SPAN_NAMES = (
    "days_since_1900", "dx_date", "icd_dt", "dgns_day", "admit_day", "birth_year", "hospitaldischargeyear", "value",
    "SDMVSTRA", "WTINT2YR", "CLM_PMT_AMT", "drug_cost", "offsetting_entry", "offset_date", "dt_offset", "time_minutes",
)


def test_a_name_saying_minutes_or_a_code_frees_its_five_figure_numbers_and_no_second_count() -> None:
    """A lab time in minutes either side of an intensive-care stay: under a name that says a time counted from an event (`labresultoffset`) or a coding system (`ICD9_DGNS_CD_1`) none of its five-figure numbers is held as a day count (once the ZIP hold was lifted, these columns' five-figure values were left blank); seconds since 1970 under such a name stay held; and names saying days, a date beside a code or a time from an event (`dx_date`, `icd_dt`, `offset_date`), a year, money (decision 5's, said on the last screen where the person can undo it) or nothing free nothing. Red where ``spans`` is not read, where it frees seconds too, or where a code's or a time's name frees a date's (the date words not read)."""
    for name in _SPAN_NAMES:
        assert taxonomy.named_as_no_day_count(name), name
    for name in _NO_SPAN_NAMES:
        assert not taxonomy.named_as_no_day_count(name), name
    minutes = _lab_minutes(71)
    held = date_counts.dated_values_blanked(minutes)
    assert held is not None and sum(1 for cell in held if not cell) > ROWS // 10
    assert date_counts.dated_values_blanked(minutes, spans=True) is None
    draw = random.Random(72)
    stamps = [f"{draw.randint(1262304000, 1735689600)}" if draw.random() < 0.3 else cell for cell in minutes]
    held = date_counts.dated_values_blanked(stamps, spans=True)
    assert held is not None
    assert all(not cell for cell, real in zip(held, stamps) if len(real) == 10)
    assert all(cell for cell, real in zip(held, stamps) if len(real.lstrip("-")) == 5)


# -- THROUGH THE COMMANDS ---------------------------------------------------------------------------------------------


def _write(path: pathlib.Path, header: "list[str]", rows: "list[list[str]]") -> None:
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def test_enter_keeps_a_surveys_measurements_and_still_protects_its_ages_and_zip_codes(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`profile` with nobody at the keyboard (every question at Enter) and `generate`, on a survey-shaped table of 20,000 people: its weights are asked no age question and their twin writes values past 90 on about the real share of rows (the base wrote 90 on every one), while its diastolic pressures and HDL, under one in a hundred of their numbers past 110, keep their age question and write none past 90 (release 40h's outside review, item 1); its sampling weights are asked no dates question and none of their twin cells is blank (the base left three in four blank); its year of discharge and its lab time are asked no ZIP question; while a neutral column of ages 18 to 104 beside twenty typing slips of `115` is top-coded at 90 (no twin cell past 90) and a neutral column of ZIP codes is held whole (no twin cell is a real ZIP code). Red where the age rule, the name rule or the day counts' range is switched off, or where one in a thousand frees the ages."""
    monkeypatch.setattr(cli, "_there_is_somebody_to_ask", lambda: False)
    weights, diastolic, hdl = _weights(61), _diastolic(62), _hdl(63)
    sampling, ages, zips = _survey_weights(64), _ages(65), _england_zips(66)
    for place in range(0, 20 * 997, 997):
        ages[place] = "115"
    draw = random.Random(67)
    header = ["SEQN", "BMXWT", "BPXDI1", "LBDHDD", "WTMEC2YR", "col_007", "hospitaldischargeyear", "labresultoffset", "c9"]
    rows = [
        [f"{73557 + row}", weights[row], diastolic[row], hdl[row], sampling[row], ages[row],
         f"{draw.choice((2014, 2015))}", f"{round(draw.uniform(-1440.0, 90000.0))}", zips[row]]
        for row in range(ROWS)
    ]
    source = tmp_path / "t.csv"
    _write(source, header, rows)
    screen = io.StringIO()
    with contextlib.redirect_stdout(screen), contextlib.redirect_stderr(screen):
        assert cli.main(["profile", f"{source}", "--out-dir", f"{tmp_path}", "--replace"]) == 0, screen.getvalue()[-2000:]
        twin_folder = tmp_path / "twin"
        twin_folder.mkdir()
        assert cli.main(["generate", f"{tmp_path / 't-profile.json'}", "--out-dir", f"{twin_folder}", "--seed", "0",
                         "--replace"]) == 0, screen.getvalue()[-2000:]
    asked = {f"{entry.get('column')}": entry for entry in
             json.loads((tmp_path / "t-questions.json").read_text(encoding="utf-8")).get("asked", [])}
    for name in ("BMXWT", "WTMEC2YR", "hospitaldischargeyear", "labresultoffset"):
        assert name not in asked or asked[name].get("read_as_now") not in ("top-coded", "yes"), (name, asked.get(name))
    for name in ("col_007", "BPXDI1", "LBDHDD"):
        assert asked[name].get("read_as_now") == "top-coded", (name, asked.get(name))
    # ...the ZIP codes held whole: by their ZIP question, or by the record numbers' question put first (one a column).
    assert asked["c9"].get("read_as_now") in ("yes", "identifier")
    with open(twin_folder / "t-twin.csv", encoding="utf-8", newline="") as handle:
        twin = list(csv.DictReader(handle))
    high = sum(1 for row in twin if row["BMXWT"] and float(row["BMXWT"]) > 90)
    real_high = sum(1 for cell in weights if float(cell) > 90)
    assert abs(high - real_high) <= 0.03 * ROWS, (high, real_high)
    for name in ("BPXDI1", "LBDHDD"):
        assert max(float(row[name]) for row in twin if row[name]) <= 90, name
    assert all(row["WTMEC2YR"] for row in twin)
    assert max(float(row["col_007"]) for row in twin if row["col_007"]) <= 90
    assert {row["hospitaldischargeyear"] for row in twin} <= {"2014", "2015"}
    real_zips = set(zips)
    assert not [row["c9"] for row in twin if row["c9"] in real_zips]


def test_zip_codes_beside_typing_slips_stay_held_through_the_commands(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """HIPAA first: ZIP codes with a sixth figure typed on one row in fifty (ten different slips and more), under a name saying so (`zip`) and under a neutral one (`c9`), stay in the ZIP reach, and with nobody at the keyboard no twin cell of either is a real ZIP code. Red where six figures free the reach and nothing else holds the column."""
    monkeypatch.setattr(cli, "_there_is_somebody_to_ask", lambda: False)
    zips = _true_zips(71)
    for place in range(0, ROWS, 50):
        zips[place] = f"{zips[place]}{place // 50 % 10}"
    assert _reach(zips) == taxonomy.SAFE_HARBOR_ZIPS
    rows = [[f"{200001 + row}", zips[row], zips[(row * 7) % ROWS]] for row in range(ROWS)]
    source = tmp_path / "z.csv"
    _write(source, ["pid", "zip", "c9"], rows)
    screen = io.StringIO()
    with contextlib.redirect_stdout(screen), contextlib.redirect_stderr(screen):
        assert cli.main(["profile", f"{source}", "--out-dir", f"{tmp_path}", "--replace"]) == 0, screen.getvalue()[-2000:]
        twin_folder = tmp_path / "twin"
        twin_folder.mkdir()
        assert cli.main(["generate", f"{tmp_path / 'z-profile.json'}", "--out-dir", f"{twin_folder}", "--seed", "0",
                         "--replace"]) == 0, screen.getvalue()[-2000:]
    with open(twin_folder / "z-twin.csv", encoding="utf-8", newline="") as handle:
        twin = list(csv.DictReader(handle))
    real_zips = {cell for cell in zips if len(cell) == 5}
    assert len(twin) == ROWS
    assert not [row[name] for row in twin for name in ("zip", "c9") if row[name] in real_zips]
