"""Gate file of lane MULTIROW-1: a number few people hold no longer costs its whole column on a table of several rows a person.

THE FINDING (round 1 of the public-data trials, release 40f; measured again on release 40i's sealed head). On every
public table of several rows a person -- surgical laboratory results, intensive-care laboratory results, an intensive
care table of one measurement a row, inpatient claims, office visits -- the count in people (plan P4-D406) held whole
every column of numbers one of whose published values one to ten people held, whatever the physician answered: an age,
a stature, a weight, a body-mass index, an operation's start and end, admission and discharge times, a blood loss, a
laboratory time, severity scores, a stay's length, a survival time, a person's survey weight, a visit count, a year's
spending, a hospital number and three amounts. The values that held them were the points along the range of a column
attached to the person (one value a person), its mode, the values its tails list and the edges of its empty bins; on a
column not attached to the person, a mode or a value of many rows of few people. The twin made every one of them up:
statures averaging 157,647 cm, operations ending before they start.

THE RULE. Under the command's rules (`top_code`), such a column is described from its cells with each value too few
people hold joined into a band of its neighbours that the floor's people hold (`profile._values_banded_in_people`), its
common values as they are, every cell of a band written as one value of its range near the band's mean that no cell
holds or the floor's people hold; where the column so written publishes no value, form, remainder or bin group fewer
people hold, it is published with the evidence `evidence_banded_in_people` (contract NF141), else held as before. The
validator bands a checked file's column the description published so (`validation.banded_here`). Never a column a Safe
Harbor question or hold reaches, a column declared or answered `code`, or dates and times; a top code's own value is
its rule's.

Each test is red on its mutant, named in its docstring. Every table is invented here, at run time; nothing is
committed.
"""

from __future__ import annotations

import contextlib
import csv
import io
import json
import pathlib
import random

import pytest

import test_levels_few_people_hold as pl
from synthtwin import chain, cli, parsing, profile, taxonomy

_FLOOR = 11
_BANDED = taxonomy.rendered(taxonomy.EVIDENCE_BANDED_IN_PEOPLE, ())
_HELD = taxonomy.rendered(taxonomy.EVIDENCE_HELD_IN_PEOPLE, ())


# -- the invented tables -----------------------------------------------------------------------------------------------


def _statures(people: int = 300, rows_each: int = 3, rare: int = 40, seed: int = 7) -> "dict[str, list[str]]":
    """`people` patients of `rows_each` rows, one stature a patient (a column attached to the patient): most patients
    hold one of twenty-one whole statures, each held by ten people or more, and the first `rare` patients hold a stature
    of their own written to a tenth, a few of them far from the rest -- the shape that held VitalDB's statures whole."""
    draw = random.Random(seed)
    person: "list[str]" = []
    stature: "list[str]" = []
    for who in range(people):
        if who < rare:
            value = f"{draw.randint(1400, 1950) / 10:.1f}" if who % 8 else f"{60 + who}.5"
        else:
            value = f"{160 + (who % 21)}.0"
        for _row in range(rows_each):
            person += [f"{100000 + who}"]
            stature += [value]
    return {"patient_key": person, "stature_cm": stature}


def _people_of(cells: "list[str]", persons: "list[str]") -> "dict[str, set[str]]":
    held: "dict[str, set[str]]" = {}
    for cell, who in zip(cells, persons):
        if parsing.folded(cell):
            held.setdefault(f"{parsing.parse_number(cell)}", set()).add(who)
    return held


def _banded(columns: "dict[str, list[str]]", name: str, **more: object) -> "list[str] | None":
    persons = columns["patient_key"]
    return profile._values_banded_in_people(  # type: ignore[arg-type]
        columns[name], frozenset(), False, [persons], None, _FLOOR, **more
    )


def _described(columns: "dict[str, list[str]]", **more: object) -> "dict[str, object]":
    """The table described with `patient_key` named the person, as `--person patient_key` names it."""
    settings = taxonomy.Settings(person_columns=("patient_key",))
    return profile.build_document(  # type: ignore[no-any-return]
        pl._pool_table(columns), settings, ["patient_key"], subjects=["patient_key"], **more  # type: ignore[arg-type]
    )


def _published_numbers(block: "dict[str, object]") -> "list[float]":
    """Every number a column block publishes as a value a cell could be (`profile._published_in`'s reading)."""
    return sorted(profile._published_in(block, True).numbers)


# -- the bands themselves: `profile._values_banded_in_people` --------------------------------------------------------


def test_an_attached_measurement_keeps_its_common_values_and_bands_the_rare() -> None:
    """Every value the banded column holds is held by eleven people or more; every row of a stature eleven people hold
    is written as it was (no common value moves); the mean moves by less than a tenth of a centimetre.

    MUTANTS: `needs_a_band` read as False for every value (nothing banded): None comes back, the column stays held; a
    band written at its mean whatever it holds: rows of common statures move."""
    columns = _statures()
    banded = _banded(columns, "stature_cm")
    assert banded is not None
    persons = columns["patient_key"]
    held = _people_of(banded, persons)
    assert min(len(who) for who in held.values()) >= _FLOOR, sorted(len(who) for who in held.values())[:5]
    common = _people_of(columns["stature_cm"], persons)
    kept = [
        row for row in range(len(banded))
        if len(common[f"{parsing.parse_number(columns['stature_cm'][row])}"]) >= _FLOOR
    ]
    assert kept and all(banded[row] == columns["stature_cm"][row] for row in kept)
    assert any(banded[row] != columns["stature_cm"][row] for row in range(len(banded)))
    real = [float(cell) for cell in columns["stature_cm"]]
    twin = [float(cell) for cell in banded]
    mean = sum(real) / len(real)
    spread = (sum((value - mean) ** 2 for value in real) / (len(real) - 1)) ** 0.5
    assert abs(sum(twin) / len(twin) - mean) < 0.02 * spread


def test_a_band_takes_the_free_value_nearest_a_mean_few_people_hold() -> None:
    """A band whose mean falls on a stature two patients hold is written at the value of its range nearest that mean
    that no cell holds.

    MUTANT: the search for a free value dropped (the band written at its rounded mean whatever holds it): the band
    writes 150.0, which two patients hold in the real table."""
    person: "list[str]" = []
    cells: "list[str]" = []
    # Twelve patients: 149.0 (5), 150.0 (2), 151.0 (5) -- the band's mean is 150.0, held by two patients.
    for who, value in enumerate(["149.0"] * 5 + ["150.0"] * 2 + ["151.0"] * 5):
        for _row in range(3):
            person += [f"p{who}"]
            cells += [value]
    banded = profile._values_banded_in_people(cells, frozenset(), False, [person], None, _FLOOR)
    assert banded is not None
    assert set(banded) == {"149.9"}, set(banded)


def test_a_band_of_whole_numbers_stays_whole() -> None:
    """Whole numbers 5, 6 and 7, each held by four patients: no whole number of the band's range is free, so the band
    is written at its mean, 6 -- held by four patients in the table as written and by the band's twelve in the column
    as described -- never with a decimal the column does not write; 20, held by thirty, stays as written.

    MUTANT: a band with no free value written with one decimal more: `6.1`, a decimal in a column of whole numbers."""
    person: "list[str]" = []
    cells: "list[str]" = []
    for who, value in enumerate(["5"] * 4 + ["6"] * 4 + ["7"] * 4 + ["20"] * 30):
        for _row in range(2):
            person += [f"p{who}"]
            cells += [value]
    banded = profile._values_banded_in_people(cells, frozenset(), False, [person], None, _FLOOR)
    assert banded is not None and set(banded) == {"6", "20"}, set(banded or [])
    assert banded[len(banded) - 1] == "20"


def test_a_spelling_of_nothing_is_never_a_bands_value() -> None:
    """A band spanning -3 to 1, its mean -1, where `-1` is a declared spelling of nothing: written elsewhere.

    MUTANT: the spelling-of-nothing check dropped: the band writes `-1`, which reads as a missing cell."""
    person: "list[str]" = []
    cells: "list[str]" = []
    for who, value in enumerate(["-3"] * 6 + ["1"] * 6):
        for _row in range(2):
            person += [f"p{who}"]
            cells += [value]
    banded = profile._values_banded_in_people(cells, frozenset({"-1"}), False, [person], None, _FLOOR)
    assert banded is not None and "-1" not in banded


def test_a_number_beside_its_unit_is_banded_as_its_bare_number_is() -> None:
    """Cells `NNN.5 mg`: banded on their numbers exactly as the same cells written bare, each banded cell written
    between its own text (`266.5 mg` joined to its neighbour reads `NNN.N mg`), so a unit column and its bare numbers
    publish the same values (plan P4-D443; tests/test_zoo_units_order.py's case of a value two people hold, both ways).

    MUTANT: a number beside its unit not read inside its text (`affixed` ignored): no cell reads as a plain number, so
    nothing is banded and the unit column stays held where its bare numbers are banded."""
    statures = _statures()
    bare = statures["stature_cm"]
    unit = [f"{cell} mg" for cell in bare]
    persons = [statures["patient_key"]]
    banded_bare = profile._values_banded_in_people(bare, frozenset(), False, persons, None, _FLOOR)
    banded_unit = profile._values_banded_in_people(unit, frozenset(), False, persons, None, _FLOOR, None, True)
    assert banded_bare is not None and banded_unit is not None
    assert banded_unit == [f"{cell} mg" for cell in banded_bare]


def test_the_top_code_and_words_stay_as_written() -> None:
    """On a top-coded column (mark 90) the cells `90` and `>89` stay as written, whatever their people.

    MUTANT: the mark not passed (`mark` read as None): the five patients' `90` is joined into a band below it."""
    person: "list[str]" = []
    cells: "list[str]" = []
    for who in range(60):
        value = "90" if who < 5 else (">89" if who < 8 else f"{40 + who % 3}")
        for _row in range(2):
            person += [f"p{who}"]
            cells += [value]
    cells[len(cells) - 1] = "33"
    cells[len(cells) - 2] = "33"
    banded = profile._values_banded_in_people(cells, frozenset(), False, [person], None, _FLOOR, 90)
    assert banded is not None
    assert [cell for cell in banded if cell == "90"] == ["90"] * 10
    assert [cell for cell in banded if cell == ">89"] == [">89"] * 6


def test_a_column_not_attached_bands_only_a_value_of_many_rows_and_few_people() -> None:
    """Laboratory times beside a patient key, a time a row: one time three patients hold on fifteen rows is joined
    into a band; the times one patient holds on one row stay as written (points along the range stand as the floor
    judges them on a table of one row a person).

    MUTANT: every value one to ten people hold read as needing a band (the column read as attached): the rare times
    move too."""
    draw = random.Random(3)
    person: "list[str]" = []
    cells: "list[str]" = []
    for who in range(200):
        for _row in range(5):
            person += [f"p{who}"]
            cells += [f"{draw.randint(-50000, 50000)}"]
    for row in range(15):
        cells[row] = "777"
    banded = profile._values_banded_in_people(cells, frozenset(), False, [person], None, _FLOOR)
    assert banded is not None
    moved = [row for row in range(len(cells)) if cells[row] != banded[row]]
    assert all(cells[row] == "777" or row in moved for row in range(15))
    assert "777" not in banded
    # ...the band takes the times after 777 until eleven patients hold it, so few cells beside them move.
    assert len(moved) < 60, len(moved)


def test_nothing_to_band_and_too_few_people_hand_back_none() -> None:
    """A column every value of which eleven people hold: None (nothing to band). A column eight people fill: None (no
    band can close), so the count in people holds it as before.

    MUTANT: an open band at the end kept as it is (no merge back): eight people's band is written."""
    common = {"patient_key": [f"p{who}" for who in range(300)], "v": [f"{who % 5}" for who in range(300)]}
    assert _banded(common, "v") is None
    few = {"patient_key": [f"p{who % 8}" for who in range(80)], "v": [f"{who % 8}.5" for who in range(80)]}
    assert _banded(few, "v") is None


# -- the description: `build_document` --------------------------------------------------------------------------------


def test_the_command_bands_a_measurement_the_count_in_people_would_hold() -> None:
    """Under the command's rules the stature column is published, continuous, with the banded evidence; no number it
    publishes is held by one to ten patients in the REAL table (every band's range here holds a value no cell holds, so
    no band is written at a mean a few patients hold); the library's own describe holds it as before.

    MUTANTS: no person column drawing bands (`banding_names` left empty): the column is held as a record number; the
    library drawing them too (`top_code` ignored): the library's describe bands it."""
    columns = _statures()
    commanded = pl._block_of(_described(columns, top_code=True), "stature_cm")
    assert commanded["role"] == taxonomy.ROLE_CONTINUOUS, commanded["role"]
    assert commanded["detection_evidence"] == _BANDED
    real = _people_of(columns["stature_cm"], columns["patient_key"])
    for number in _published_numbers(commanded):
        holders = len(real[f"{number}"]) if f"{number}" in real else 0
        assert holders == 0 or holders >= _FLOOR, (number, holders)
    library = pl._block_of(_described(columns), "stature_cm")
    assert library["role"] == taxonomy.ROLE_IDENTIFIER and library["detection_evidence"] == _HELD


def test_a_banded_column_stays_out_of_the_chain() -> None:
    """The chain and the patient layer read a column's cells again (`chain.read_as_described`); a banded column's
    block describes its cells banded, so it is left out of them as a column whose recount disagrees is -- as it was
    while the count in people held it whole -- and its real values never reach the patient table's own description
    (tests/test_patient_own_trajectory.py's visit table: its banded age let into the layer took the arm's slope of
    -0.29 to +0.10 in the twin, past the case's tolerance).

    MUTANT: the banded evidence not read by `chain.ineligible_reason`: the banded block reads as eligible."""
    block = pl._block_of(_described(_statures(), top_code=True), "stature_cm")
    assert block["detection_evidence"] == _BANDED
    assert chain.ineligible_reason(block, False, False, set()) == "recount"
    held = pl._block_of(_described(_statures()), "stature_cm")
    assert chain.ineligible_reason(held, False, False, set()) == "identifier"


def test_the_text_zone_never_deals_a_banded_column_row_by_row() -> None:
    """The inside record's text zone deals a measurement of at most a thousand spellings from the REAL census, row by
    row (`inside_text.MODE_CENSUS`); a banded column is never read by it, so the rest of the record draws it, once a
    person where the record reads the column so. Measured on the public surgical table before this rule: the twin's
    statures were every one of the 454 real values, 185 of them values the bands had joined, and one value an operation
    on 0.31 of operations against 1.0 real.

    MUTANT: the banded evidence not read by `cli._text_zone_mode`: the banded column takes the census mode."""
    from synthtwin import inside_text

    block = pl._block_of(_described(_statures(), top_code=True), "stature_cm")
    assert block["detection_evidence"] == _BANDED
    assert cli._text_zone_mode(block, "", ()) == ("", [])
    plain = dict(block)
    plain["detection_evidence"] = "measured numbers"
    assert cli._text_zone_mode(plain, "", ())[0] == inside_text.MODE_CENSUS


def test_a_column_declared_code_is_never_banded() -> None:
    """Codes `100` to `199`, each held by three patients, declared `code`: read as labels, no code eleven patients
    hold, so lane PL's pool keeps none and the column is held whole -- never banded into codes nobody wrote.

    MUTANT: the banded roles widened to the label roles: the codes are joined into bands of eleven patients."""
    person: "list[str]" = []
    codes: "list[str]" = []
    for who in range(300):
        for _row in range(3):
            person += [f"{100000 + who}"]
            codes += [f"{100 + who // 3}"]
    block = pl._block_of(
        _described({"patient_key": person, "code_col": codes}, top_code=True, forced_codes=["code_col"]), "code_col"
    )
    assert block["role"] == taxonomy.ROLE_IDENTIFIER and block["detection_evidence"] != _BANDED, block["role"]


def test_a_column_an_open_question_holds_is_never_banded() -> None:
    """A stature column whose own question is open (`unanswered`) stays held by it; no band reaches it.

    A GUARD OF THE ORDER, not of a line this lane wrote: a column an open question holds is described as a record
    number from the start and never reaches the count in people, so no single change to the bands reddens it; it turns
    red where the bands are ever tried before that hold."""
    columns = _statures()
    block = pl._block_of(_described(columns, top_code=True, unanswered=["stature_cm"]), "stature_cm")
    assert block["role"] == taxonomy.ROLE_IDENTIFIER and block["detection_evidence"] != _BANDED


# -- the command and the validator --------------------------------------------------------------------------------------


def _write(path: pathlib.Path, columns: "dict[str, list[str]]") -> None:
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(list(columns))
        for row in range(len(columns["patient_key"])):
            writer.writerow([columns[name][row] for name in columns])


def _quiet(*argv: str) -> int:
    screen = io.StringIO()
    asked = cli._there_is_somebody_to_ask
    cli._there_is_somebody_to_ask = lambda: False
    try:
        with contextlib.redirect_stdout(screen), contextlib.redirect_stderr(screen):
            return cli.main(list(argv))
    finally:
        cli._there_is_somebody_to_ask = asked


def test_the_real_table_and_its_twin_meet_a_banded_description(tmp_path: pathlib.Path) -> None:
    """`synthtwin profile --person patient_key` bands the stature column; `synthtwin validate` of the REAL table
    against its own description misses nothing of that column, and the twin made from it validates.

    MUTANT: the validator's hand-over (`banded_only`) dropped from its re-descriptions: the real table's statures are
    read unbanded, and the real table misses the published block's obligations."""
    table = tmp_path / "labs.csv"
    columns = _statures(people=400, rows_each=4)
    _write(table, columns)
    assert _quiet("profile", f"{table}", "--person", "patient_key", "--out-dir", f"{tmp_path}", "--replace") == 0
    described = json.loads((tmp_path / "labs-profile.json").read_text(encoding="utf-8"))
    block = pl._block_of(described, "stature_cm")
    assert block["detection_evidence"] == _BANDED, block["detection_evidence"]
    real_code = _quiet(
        "validate", f"{tmp_path / 'labs-profile.json'}", "--twin", f"{table}", "--out-dir", f"{tmp_path}", "--replace"
    )
    report = (tmp_path / "labs-quality.txt").read_text(encoding="utf-8")
    assert real_code == 0, [line for line in report.splitlines() if "MISSED" in line][:10]
    assert _quiet("generate", f"{tmp_path / 'labs-profile.json'}", "--out-dir", f"{tmp_path}", "--seed", "0", "--replace") == 0
    assert _quiet("validate", f"{tmp_path / 'labs-profile.json'}", "--out-dir", f"{tmp_path}", "--replace") == 0


@pytest.mark.parametrize("floor", (11, 20))
def test_the_floor_in_force_is_the_bands_floor(floor: int) -> None:
    """At `--smallest-group 20` the command bands the statures in bands of twenty patients: no number the published
    block names is held by one to nineteen patients in the real table (every band's range here holds a free value).

    MUTANT: the band's floor read as `parsing.DEFAULT_SMALL_CELL_FLOOR`: bands of eleven to nineteen patients stand,
    and the count in people at twenty holds the column whole again."""
    columns = _statures(people=600, rare=80)
    settings = taxonomy.Settings(person_columns=("patient_key",), small_cell_floor=floor)
    document = profile.build_document(
        pl._pool_table(columns), settings, ["patient_key"], subjects=["patient_key"], top_code=True
    )
    block = pl._block_of(document, "stature_cm")
    assert block["detection_evidence"] == _BANDED, block["role"]
    real = _people_of(columns["stature_cm"], columns["patient_key"])
    for number in _published_numbers(block):
        holders = len(real[f"{number}"]) if f"{number}" in real else 0
        assert holders == 0 or holders >= floor, (number, holders)
