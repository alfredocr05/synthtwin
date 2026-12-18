"""A column of few whole numbers written as a code list: offered `code` beside the question that names it first, and
its twin written only with values the floor's people hold (lane L, plan P4-D612).

THE GAP. A coding system written in figures is written exactly as a count is, so it is read as a count wherever no
answer says it holds codes; the question that offers `code` (the checklist of number columns, NUMBER COLUMNS:
MEASUREMENTS OR CODES?) left out every column another question had named first. Release 40m's rerun of the public
perioperative record measured it on the surgeries' discharge code, values `3` to `109`: the ages question names it
first (some values past 89), the careful physician types it "not an age", and no screen offers `code` -- read as a
count, its twin drawn from the inside record along its quantile function wrote 1,638 cells of 2 codes fewer than 11
patients hold (one code a single real row holds, on 1,394 twin rows) and 1,670 cells of codes the real column does not hold.
`--code DISCH_DISP_C` on the first command gave 0 and 0, and one more of 69 conclusions the same as the real table's.

THE RULE, two parts, neither deciding anything for the person:

1. THE QUESTION. A column of figures whose values are few whole numbers with an empty stretch among values many rows
   share (`asking.codes_written_in_figures`: at most `inside_text.FEW_VALUES_MOST` different whole numbers, a value at
   least the floor's rows hold on each side of a missing one) keeps its checklist entry beside the question of an age
   over 89 or of values that read as dates (`cli._code_shaped_beside`), under its own reason
   (`asking.BECAUSE_LISTED_CODE_SHAPED`), and is put at the number columns' list of the same round, with a line
   saying what was seen. Its reading is the person's answer: `code` reads it
   as codes; the list's [1] keeps it a count.

2. THE TWIN. Wherever it is read as a number, such a column is written only with values at least the floor's people
   (rows, where no column names the person) hold: the inside record keeps those values and their rows
   (`inside_text.few_values_entry`), and the finished twin's cells holding any other number take the nearest of them
   its twin column holds on fewer rows than the real share asks (`inside_text.few_values_replaced`,
   `cli._few_values_held`, switch `cli.FEW_VALUES_GUARDED`). Guarded only where the code list's shape stands (a
   count's rare values are its tail: a stay's days guarded wherever few, measured, moved two of 25 conclusions), and
   never where the column publishes its own list of numbers (lane GG), which the person's answer released.

Every table is invented at run time from a seed; nothing is committed. Counts only.
"""

from __future__ import annotations

import collections
import contextlib
import csv
import dataclasses
import io
import json
import pathlib
import random

import pytest

import keyboard  # noqa: F401
import rare_values_shapes as S
import test_q_flow_one_round as flow
from synthtwin import asking, cli, generation, inside, inside_text, parsing, taxonomy

FLOOR = 11


# -- 1. the shape: a code list's, and not an age's, a score's or a count's tail ---------------------------------------


def _cells(counts: "dict[str, int]") -> "list[str]":
    return [value for value in counts for _row in range(counts[value])]


def test_a_code_list_s_shape_is_taken_and_a_scale_s_or_a_tail_s_is_not() -> None:
    """A discharge code's few values with an empty stretch between two common ones is taken; consecutive ages, a score
    of 0 to 10 and a count whose empty stretches lie only among its rare tail values are not; a column with a number
    that is not whole, or more than `FEW_VALUES_MOST` different whole numbers, is not one of few whole numbers.
    MUTANT: `code_shaped` taking any empty stretch (a count's tail taken); MUTANT: the census reading `15.5` as 15."""
    codes = _cells({"3": 40, "6": 300, "15.0": 2000, "20": 500, "100": 60, "104": 1, "66": 2})
    assert asking.codes_written_in_figures(codes, FLOOR)
    ages = _cells({f"{age}": 30 for age in range(18, 90)})
    assert not asking.codes_written_in_figures(ages, FLOOR)
    score = _cells({f"{value}": 50 for value in range(0, 11)})
    assert not asking.codes_written_in_figures(score, FLOOR)
    tail = _cells({**{f"{day}": 200 - 5 * day for day in range(0, 31)}, "38": 2, "45": 1, "61": 1, "90": 1})
    assert not asking.codes_written_in_figures(tail, FLOOR)
    assert inside_text.few_values_census(codes + ["15.5"], None, FLOOR) is None
    many = _cells({f"{value * 3}": 20 for value in range(inside_text.FEW_VALUES_MOST + 1)})
    assert inside_text.few_values_census(many, None, FLOOR) is None
    assert inside_text.few_values_census(_cells({"1": 50, "2": 50}), None, FLOOR) is None


def _shape(kind: str) -> "list[str]":
    """Invented columns of the shapes the public tables showed (lane L's measurement), 20,000 cells each."""
    draw = random.Random(kind)
    if kind == "survey answers 1, 2 and 7 to 9":
        return [draw.choice(["1"] * 600 + ["2"] * 380 + ["7"] * 5 + ["8"] * 5 + ["9"] * 10) for _row in range(20_000)]
    if kind == "days 0 to 30 beside 97 to 99":
        return [draw.choice([f"{day}" for day in range(31) for _w in range(30)] + ["97"] * 9 + ["98"] * 6 + ["99"] * 12)
                for _row in range(20_000)]
    if kind == "a discharge code":
        return [draw.choice(["3"] * 15 + ["6"] * 70 + ["15"] * 700 + ["20"] * 120 + ["30"] * 12 + ["100"] * 17
                            + ["105"] * 3) for _row in range(20_000)]
    if kind == "a medicine code of 1,027 values":
        return [f"{draw.randrange(1027) * 37 + 4}" for _row in range(20_000)]
    if kind == "an age 18 to 90":
        return [f"{draw.randint(18, 90)}" for _row in range(20_000)]
    if kind == "a weight in kilograms":
        return [f"{draw.gauss(78, 14):.1f}" for _row in range(20_000)]
    if kind == "a laboratory value":
        return [f"{draw.gauss(4.1, 0.5):.2f}" for _row in range(20_000)]
    if kind == "a stay's days":
        return [f"{min(int(draw.expovariate(0.25)), 240)}" for _row in range(20_000)]
    raise AssertionError(kind)


@pytest.mark.parametrize(
    ("kind", "shaped"),
    [
        ("survey answers 1, 2 and 7 to 9", True),
        ("days 0 to 30 beside 97 to 99", True),
        ("a discharge code", True),
        ("a medicine code of 1,027 values", False),
        ("an age 18 to 90", False),
        ("a weight in kilograms", False),
        ("a laboratory value", False),
        ("a stay's days", False),
    ],
)
def test_the_shapes_the_public_tables_showed(kind: str, shaped: bool) -> None:
    """The brief's generated check, in small: a survey's answer codes beside their reserve codes, a count of days beside
    97 to 99 and a discharge code are listed beside their question and guarded (counted in rows); a code list of more
    than 100 values, an age, a weight, a laboratory value and a stay's days are neither -- no measurement is turned
    into a code, and none is moved. MUTANT: `code_shaped` taking any gap (a stay's days taken)."""
    cells = _shape(kind)
    assert asking.codes_written_in_figures(cells, FLOOR) is shaped
    assert (inside_text.few_values_entry(cells, None, FLOOR) is not None) is shaped


def test_the_shape_beside_the_ages_question_says_nothing_of_the_ages_past_89() -> None:
    """`K-S3-64`'s comparison: ages 18 to 89 beside 95 and 101 on 30 rows each show an empty stretch from 90 to 94 as
    written, and none once every age from 90 is written 90; read as the ages question's open column is read -- every
    number from the top code up as the top code -- the two tables give the same answer, so whether the entry stays
    beside the question says nothing of the ages past 89. MUTANT: the mark not handed to the shape (`cli` reading the
    cells as written)."""
    ages = _cells({f"{age}": 40 for age in range(18, 90)})
    real = ages + ["95"] * 30 + ["101"] * 30
    capped = ages + ["90"] * 60
    assert asking.codes_written_in_figures(real, FLOOR)
    assert not asking.codes_written_in_figures(capped, FLOOR)
    assert asking.codes_written_in_figures(real, FLOOR, False, taxonomy.TOP_CODE) is \
        asking.codes_written_in_figures(capped, FLOOR, False, taxonomy.TOP_CODE) is False
    assert cli._CODE_SHAPED_BESIDE == (asking.BECAUSE_SAFE_HARBOR_AGES,)


def test_the_entry_counts_in_people_and_keeps_the_values_the_floor_holds_with_their_rows() -> None:
    """Counted in people, `88` on 12 rows of 2 patients is no value the floor holds; counted in rows it is. Words and
    blanks are passed over. The entry holds each value the floor holds with its real rows, never a row. MUTANT: the
    people taken as rows (`88` kept)."""
    cells = _cells({"3": 40, "6": 300, "15": 2000, "20": 500, "100": 60}) + ["88"] * 12 + ["", "unknown"]
    owners: "list[object]" = list(range(len(cells)))
    for row in range(len(cells) - 14, len(cells) - 2):
        owners[row] = 900000 + row % 2
    entry = inside_text.few_values_entry(cells, [owners], FLOOR)
    assert entry == {"held": [["3", 40], ["6", 300], ["15", 2000], ["20", 500], ["100", 60]], "comma": False,
                     "absent": [], "unit": ""}
    in_rows = inside_text.few_values_entry(cells, None, FLOOR)
    assert in_rows is not None and ["88", 12] in in_rows["held"]  # type: ignore[operator]
    assert inside_text.few_values_entry(_cells({f"{age}": 30 for age in range(18, 90)}), None, FLOOR) is None


def test_a_value_is_held_only_where_every_person_column_counts_the_floor_s_people() -> None:
    """Codex's review of lane L, item 1: `66` on 120 rows of twelve patients but six of a second person column (a
    record of the stay, a payer's member) is no value the floor holds; counted in the first person column alone it
    was, and the twin wrote back what the description's bands had taken. MUTANT: the fewest people read from the
    first column alone."""
    cells = _cells({"3": 4000, "6": 4000, "15": 4000}) + ["66"] * 120
    first: "list[object]" = [row // 10 for row in range(len(cells))]
    second: "list[object]" = [row // 10 for row in range(len(cells))]
    for row in range(len(cells) - 120, len(cells)):
        second[row] = 900000 + (row % 6)
    one = inside_text.few_values_entry(cells, [first], FLOOR)
    both = inside_text.few_values_entry(cells, [first, second], FLOOR)
    assert one is not None and ["66", 120] in one["held"]  # type: ignore[operator]
    assert both is not None and [pair[0] for pair in both["held"]] == ["3", "6", "15"]  # type: ignore[union-attr]


def test_a_spelling_of_nothing_is_passed_over_and_stands() -> None:
    """Codex's item 2: a declared `-9` (missing) on twenty rows of one patient is no value of the census, its entry
    names it, and the twin's `-9` cells stand -- they were written as codes, twenty missing cells turned measurements;
    a declared `-9.9` no longer keeps the whole column out of the class. MUTANT: the spellings of nothing not read."""
    cells = _cells({"3": 8000, "6": 8000, "15": 3980}) + ["-9"] * 20
    entry = inside_text.few_values_entry(cells, None, FLOOR, absent=frozenset({"-9"}))
    assert entry is not None and entry["absent"] == ["-9"]
    assert [pair[0] for pair in entry["held"]] == ["3", "6", "15"]  # type: ignore[union-attr]
    zone = inside_text.few_zone_of({"code": entry})
    out = inside_text.few_values_replaced(zone, "code", ["3", "-9", "-9", "7", "6"])
    assert out is not None and out[1:3] == ["-9", "-9"] and out[3] in ("3", "6", "15")
    fraction = _cells({"3": 8000, "6": 8000, "15": 3980}) + ["-9.9"] * 20
    assert inside_text.few_values_entry(fraction, None, FLOOR, absent=frozenset({"-9.9"})) is not None
    assert inside_text.few_values_entry(fraction, None, FLOOR) is None


def test_a_decimal_comma_column_has_its_shape_read() -> None:
    """Codex's item 5: `3,0` to `105,0` with a decimal comma (declared or inferred) is a code list's shape, read with its
    comma; read with a point the cells are no plain numbers. MUTANT: the comma not handed on."""
    codes = _cells({"3,0": 600, "6,0": 600, "15,0": 600, "100,0": 600, "105,0": 600})
    assert asking.codes_written_in_figures(codes, FLOOR, True)
    assert not asking.codes_written_in_figures(codes, FLOOR)


# -- 2. the finished twin's cells ------------------------------------------------------------------------------------


def _zone(held: "list[list[object]]", comma: bool = False) -> "dict[str, object]":
    return inside_text.few_zone_of({"code": {"held": held, "comma": comma}})


def test_a_number_the_entry_does_not_hold_takes_the_nearest_held_value_its_twin_lacks() -> None:
    """The surgeries' shape: the real column holds 100 on 1,000 rows, 103 on 60 and 105 on 200 (and 104 on one row);
    the twin, drawn along the quantile function, wrote 104 on 1,000 rows and 100 on none. Each 104 takes the nearest
    held value its column still lacks of its real share -- 103 and 105 up to their shares, then 100 -- so the twin's
    counts come back near the real ones; a cell holding a held value never moves; a made-up 7 between 6 and 8 takes a
    held value. MUTANT: the nearest held value whatever the twin holds (every 104 written 103, 100 on no row);
    MUTANT: a held value's cells moved too."""
    held = [["6", 1000], ["8", 1000], ["100", 1000], ["103", 60], ["105", 200]]
    cells = ["6"] * 1000 + ["8"] * 1000 + ["104"] * 1260 + ["7"] * 10
    out = inside_text.few_values_replaced(_zone(held), "code", cells)
    assert out is not None
    counts = collections.Counter(out)
    assert set(counts) <= {"6", "8", "100", "103", "105"}
    assert out[:2000] == cells[:2000]
    assert counts["100"] >= 900 and 50 <= counts["103"] <= 70 and 190 <= counts["105"] <= 215
    assert sum(counts.values()) == len(cells)


def test_a_cell_keeps_its_own_form_and_a_word_or_a_blank_stands() -> None:
    """`104.0` is written `105.0` (its decimals), a space before it kept; a comma's column keeps its comma; a word, a
    blank and a held value stand. MUTANT: the value written bare (`105`)."""
    out = inside_text.few_values_replaced(_zone([["3", 10], ["105", 10]]), "code",
                                          [" 104.0", "unknown", "", "3", "3.0"])
    assert out == [" 105.0", "unknown", "", "3", "3.0"]
    comma = inside_text.few_values_replaced(_zone([["3", 10], ["105", 10]], True), "code", ["104,0", "3"])
    assert comma == ["105,0", "3"]
    assert inside_text.few_values_replaced(_zone([["3", 10], ["105", 10]]), "code", ["3", "105"]) is None
    assert inside_text.few_values_replaced(_zone([["3", 10], ["105", 10]]), "other", ["104"]) is None


def test_a_patient_s_cells_of_one_number_are_written_together() -> None:
    """Codex's item 3: ten rows a person, each person one value; the twin's band value `67` on twelve persons' rows,
    which the real column does not hold, is written again a person at a time, so every person keeps one value, where row quotas
    split person 8 between two codes. MUTANT: the units not handed on (row by row)."""
    held: "list[list[object]]" = [["3", 6630], ["6", 6630], ["15", 6620]]
    cells = ["3"] * 6630 + ["6"] * 6630 + ["15"] * 6620 + ["67"] * 120
    units = [f"P{row // 10}" for row in range(len(cells))]
    out = inside_text.few_values_replaced(_zone(held), "code", cells, units)
    assert out is not None
    values: "dict[str, set[str]]" = collections.defaultdict(set)
    for unit, value in zip(units, out):
        values[unit].add(value)
    assert all(len(each) == 1 for each in values.values())
    assert set(out) <= {"3", "6", "15"}


def test_a_column_of_mostly_different_numbers_is_written_in_one_pass() -> None:
    """Codex's item 6: the twin's column may hold far more different numbers than the 100 its entry can hold; each is
    placed at its nearest held value by a search among them, never sorted with the others: 100,000 different numbers
    over 100 held values come back held values, in their form. MUTANT: none here -- the case pins the result the
    search must give (`_few_slot`)."""
    held: "list[list[object]]" = [[f"{value * 10}", 50] for value in range(100)]
    cells = [f"{value}" for value in range(100_000)]
    out = inside_text.few_values_replaced(_zone(held), "code", cells)
    assert out is not None and set(out) <= {f"{value * 10}" for value in range(100)}
    places = [value * 10 for value in range(100)]
    assert [inside_text._few_slot(places, at) for at in (-5, 0, 4, 5, 6, 994, 2_000)] == [0, 0, 0, 0, 1, 99, 99]


def test_a_damaged_or_other_zone_is_refused() -> None:
    """A zone of another version or a damaged entry raises `TextError`, so the twin keeps its cells. MUTANT: an entry
    whose values are out of order read as it stands."""
    with pytest.raises(inside_text.TextError):
        inside_text.few_columns({"version": 99, "columns": {}})
    with pytest.raises(inside_text.TextError):
        inside_text.few_values_replaced(_zone([["5", 10], ["3", 10]]), "code", ["4"])
    with pytest.raises(inside_text.TextError):
        inside_text.few_values_replaced(_zone([["5", 0]]), "code", ["4"])


# -- 3. through the commands ----------------------------------------------------------------------------------------


def _discharges(folder: pathlib.Path, rows: int = 2400) -> pathlib.Path:
    """Discharges of about 400 patients: a discharge code written in figures (`15.0`) whose values reach past 89, so the
    ages question names it first; its common codes 1 to 105, a code `88` on 12 rows of 2 patients, `104` on one row and
    `66` on two; a count of days beside it. The patient is named at WHO IS EACH ROW ABOUT?."""
    draw = random.Random(5)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "discharges.csv"
    weights = [(1, 300), (2, 120), (3, 900), (6, 500), (15, 3000), (20, 800), (30, 150), (100, 200), (105, 60)]
    pool = [code for code, weight in weights for _one in range(weight)]
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["patient_nbr", "disp_code", "stay_days"])
        for row in range(rows):
            patient = f"{135 + 1777 * draw.randint(0, 400)}"
            code = pool[draw.randrange(len(pool))]
            if row < 12:
                patient, code = f"{135 + 1777 * (500 + row % 2)}", 88
            elif row < 13:
                code = 104
            elif row < 15:
                code = 66
            writer.writerow([patient, f"{code}.0", f"{draw.randint(0, 20)}"])
    return path


@pytest.fixture()
def _small(monkeypatch: pytest.MonkeyPatch, tmp_path: pathlib.Path) -> pathlib.Path:
    """The owner's two floors lowered for this invented table (1,000 rows, 100 people), its inside record in the case's
    own folder."""
    monkeypatch.setattr(parsing, "TABLE_ROW_FLOOR", 1000)
    monkeypatch.setattr(parsing, "TABLE_PEOPLE_FLOOR", 100)
    monkeypatch.setattr(inside, "default_places", lambda: S.places(tmp_path))
    return tmp_path


def test_the_code_list_is_put_at_the_number_columns_beside_the_ages_question(_small: pathlib.Path) -> None:
    """The ages question names the discharge code first; the number columns' list puts it all the same, with what was
    seen, and `code` typed there reads it as codes. MUTANT: `cli._code_shaped_beside` finding nothing (the entry leaves
    the round, as release 40m3 left it)."""
    table = _discharges(_small / "coded")
    plan = {"WHO IS EACH ROW ABOUT": "patient_nbr", "AGES OVER 89": "disp_code",
            "MEASUREMENTS OR CODES": "disp_code code"}
    result, said, _keys = flow._twin(table, plan)
    assert result.verdict in ("no-miss", "missed"), said[-3000:]
    listed = " ".join(flow._section(said, "NUMBER COLUMNS: MEASUREMENTS OR CODES?").split())
    assert "What synthtwin saw: disp_code holds few whole numbers with an empty stretch among values many rows share" \
        in listed, listed
    assert flow._block(table, "disp_code")["role"] == "categorical"


def test_kept_a_count_the_code_list_s_twin_holds_no_value_few_patients_hold_and_none_made_up(
    _small: pathlib.Path
) -> None:
    """The list's [1] keeps the code a count; its twin, drawn from the inside record, holds no value fewer than 11
    patients hold and no value the real column does not hold, and its report says why. MUTANT: the switch off (the twin writes
    made-up codes between the real ones)."""
    table = _discharges(_small / "kept")
    plan = {"WHO IS EACH ROW ABOUT": "patient_nbr", "AGES OVER 89": "disp_code", "MEASUREMENTS OR CODES": "1"}
    result, said, _keys = flow._twin(table, plan)
    assert result.verdict in ("no-miss", "missed"), said[-3000:]
    assert flow._block(table, "disp_code")["role"] == "count"
    real = flow._column(table, "disp_code")
    people = flow._column(table, "patient_nbr")
    holders: "dict[float, set[str]]" = collections.defaultdict(set)
    for cell, who in zip(real, people):
        holders[float(cell)].add(who)
    twin = [float(cell) for cell in flow._column(flow._out(table, "-twin.csv"), "disp_code") if cell.strip()]
    assert twin
    assert [value for value in twin if value not in holders] == []
    assert [value for value in twin if len(holders[value]) < FLOOR] == []
    report = flow._out(table, "-twin-report.txt").read_text(encoding="utf-8")
    assert " ".join(generation.INSIDE_FEW_NOTE.split()[:9]) in " ".join(report.split())


def test_with_the_guard_off_the_kept_count_s_twin_writes_numbers_no_real_row_holds(
    _small: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The control: with the switch off the same twin holds values the real column does not hold (the draw along the quantile
    function), so the case above measures the guard and not the table."""
    monkeypatch.setattr(cli, "FEW_VALUES_GUARDED", False)
    table = _discharges(_small / "off")
    plan = {"WHO IS EACH ROW ABOUT": "patient_nbr", "AGES OVER 89": "disp_code", "MEASUREMENTS OR CODES": "1"}
    result, said, _keys = flow._twin(table, plan)
    assert result.verdict in ("no-miss", "missed"), said[-3000:]
    real = {float(cell) for cell in flow._column(table, "disp_code")}
    twin = [float(cell) for cell in flow._column(flow._out(table, "-twin.csv"), "disp_code") if cell.strip()]
    assert [value for value in twin if value not in real]


def test_the_record_holds_the_entry_and_the_twin_is_the_same_twice(_small: pathlib.Path) -> None:
    """The record's few-values zone holds the code's values the floor's patients hold, and no row; drawn again from the
    same description, record and seed, the twin is the same bytes (no draw in the guard). MUTANT: the zone not written
    into the record."""
    table = _discharges(_small / "twice")
    plan = {"WHO IS EACH ROW ABOUT": "patient_nbr", "AGES OVER 89": "disp_code", "MEASUREMENTS OR CODES": "1"}
    flow._twin(table, plan)
    found = sorted(pathlib.Path(_small, "installation", "synthtwin", "inside").glob("*.synthtwin-inside"))
    assert found
    zones = inside.load_record(found[-1])["zones"]
    assert isinstance(zones, dict) and inside_text.FEW_ZONE in zones
    held = zones[inside_text.FEW_ZONE]["columns"]["disp_code"]["held"]
    assert [pair[0] for pair in held] == ["1", "2", "3", "6", "15", "20", "30", "100", "105"]
    twin = flow._out(table, "-twin.csv")
    first = twin.read_bytes()
    profile = flow._out(table, "-profile.json")
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        exit_code = cli.main(["generate", f"{profile}", "--out-dir", f"{twin.parent}", "--seed", "0", "--replace"])
    assert exit_code in (0, 3)
    assert twin.read_bytes() == first
    assert json.loads(profile.read_text(encoding="utf-8"))["columns"]


def test_a_number_a_later_step_writes_is_written_again_last(_small: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Codex's item 4: the bounds' repair runs after the zone's first pass and can copy another column's number or
    compute one into the guarded column; the pass after the last step writes it again, and the record's unit (the
    patient) keeps each patient's cells of one number together (item 3). Here the repair is made to write `7` -- a
    number the real column does not hold -- on every row of every fifth patient, and `synthtwin generate` draws the
    twin again from the description and the inside record the product wrote. MUTANT: the pass after the last step
    taken out; MUTANT: the twin's patients not handed to the rewrite (row quotas split a patient)."""
    from synthtwin import twinstore

    table = _discharges(_small / "late")
    plan = {"WHO IS EACH ROW ABOUT": "patient_nbr", "AGES OVER 89": "disp_code", "MEASUREMENTS OR CODES": "1"}
    flow._twin(table, plan)
    found = sorted(pathlib.Path(_small, "installation", "synthtwin", "inside").glob("*.synthtwin-inside"))
    record = inside.load_record(found[-1])
    held = {pair[0] for pair in record["zones"][inside_text.FEW_ZONE]["columns"]["disp_code"]["held"]}  # type: ignore[index]

    def late(twin: object, loaded: object, record: object) -> object:
        names = list(twin.names)  # type: ignore[attr-defined]
        place = names.index("disp_code")
        cells = twinstore.column_cells(twin.held_columns[place])  # type: ignore[attr-defined]
        patients = twinstore.column_cells(twin.held_columns[names.index("patient_nbr")])  # type: ignore[attr-defined]
        order: "dict[str, int]" = {}
        for row in range(len(cells)):
            order.setdefault(patients[row], len(order))
            if order[patients[row]] % 5 == 0:
                cells[row] = "7.0"
        columns = list(twin.held_columns)  # type: ignore[attr-defined]
        columns[place] = twinstore.held_column(cells)
        return dataclasses.replace(twin, held_columns=tuple(columns))  # type: ignore[type-var]

    monkeypatch.setattr(cli, "_bounds_held", late)
    again = _small / "late" / "again"
    again.mkdir()
    exit_code = cli.main(["generate", f"{flow._out(table, '-profile.json')}", "--out-dir", f"{again}", "--seed", "0"])
    assert exit_code in (0, 3)
    twin = again / f"{table.stem}-twin.csv"
    cells = flow._column(twin, "disp_code")
    assert {f"{int(float(cell))}" for cell in cells if cell.strip()} <= held
    patients = flow._column(twin, "patient_nbr")
    order: "dict[str, int]" = {}
    each: "dict[str, set[str]]" = collections.defaultdict(set)
    for row in range(len(cells)):
        order.setdefault(patients[row], len(order))
        if order[patients[row]] % 5 == 0:
            each[patients[row]].add(cells[row])
    assert each and all(len(values) == 1 for values in each.values())


def test_a_column_listing_its_own_numbers_is_not_guarded() -> None:
    """A column that publishes its own list of numbers (lane GG, released by the person's `no`) is written as that list
    by its own rule, so the zone reads it not; a top-coded column neither. MUTANT: the guard reading every count."""
    assert cli._few_guarded({"name": "a", "role": "count", "few_values": ["1", "2", "9"]}, {}) is None
    assert cli._few_guarded({"name": "a", "role": "count", "top_coded": 90}, {}) is None
    assert cli._few_guarded({"name": "a", "role": "categorical"}, {}) is None
    assert cli._few_guarded({"name": "a", "role": "count"}, {"forced_decimal_commas": ["a"]}) is True
    assert cli._few_guarded({"name": "a", "role": "continuous"}, {}) is False
