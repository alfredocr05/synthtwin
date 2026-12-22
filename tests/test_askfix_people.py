"""Lane ASKFIX: the people of a table are its patient column, never a code column of a handful of values.

MEASURED ON A PUBLIC TABLE (the public diabetes table of 101,766
encounters, lane PUBDATA, 2026-12-07), described with nobody at the
keyboard: three admission and discharge code columns of 8, 26 and 17
values, put the person question because their names end in `id`, were
taken as the people every other value is counted in, so a value fewer than
eleven of those "people" held was held -- 34 of 50 columns became made-up
record numbers; the real patient column, `patient_nbr` (1.42 rows a
patient), was put no person question and read as a count of things; and a
count of laboratory tests was read as a possible age.

Three rules, each red on its own mutant:

- a column only OFFERED as the person counts the other columns in its
  people only where it holds the owner's floor of people
  (`profile._subject_floor`);
- a column whose name says the person, of keys some of which repeat, is put
  the person question whatever its average (`asking._named_person_repeats`);
- a name that opens with "number of" names a count, no age, by its name
  (`taxonomy.named_as_a_measurement`); since the owner's rulings of
  2026-12-12 and 2026-12-14 its values decide whether it holds ages
  (`taxonomy.named_as_a_measurement_of`), so a count of laboratory tests
  shaped like a people's ages is capped until answered `no`.

The table is invented here: an encounters extract of 20,000 rows, most
patients on one row and some on many.
"""

from __future__ import annotations

import csv
import json
import pathlib
import random
import re

import pytest

from synthtwin import asking, cli, parsing, profile, results, taxonomy

ROWS = 20000


def test_a_column_only_offered_as_the_person_needs_the_owner_s_floor_of_people() -> None:
    """At the table floor an open candidate counts the others in its people from 1,000 values; a said person from 11.

    MUTANT: `_subject_floor` returning the smallest group size whatever the
    column -- a code column of 26 values put the person question counts
    every other column in its 26 "people" again.
    """
    plain = taxonomy.Settings()
    said = taxonomy.Settings(person_columns=("patient_nbr",))
    assert profile._subject_floor("admission_source_id", plain, ROWS) == parsing.TABLE_PEOPLE_FLOOR
    assert profile._subject_floor("patient_nbr", said, ROWS) == plain.small_cell_floor
    # ...under the row floor every subject counts at the smallest group size, as before (the library's small tables).
    assert profile._subject_floor("admission_source_id", plain, parsing.TABLE_ROW_FLOOR - 1) == plain.small_cell_floor


def _keys(count: int, average: float, seed: int) -> "list[str]":
    """Patient keys for `count` rows, about `average` rows a patient: most on one row, some on many."""
    draw = random.Random(seed)
    patients = int(count / average)
    weights = [0.0 if draw.random() < 0.7 else draw.paretovariate(1.5) for _ in range(patients)]
    order = list(range(patients)) + draw.choices(range(patients), weights, k=count - patients)
    return [f"{1000003 + 37 * place}" for place in order[:count]]


@pytest.mark.parametrize(
    ("name", "cells", "asked"),
    [
        ("patient_nbr", _keys(4000, 1.4, 1), True),
        ("PatientID", [f"P{one}" for one in _keys(4000, 1.3, 2)], True),
        ("subject_no", _keys(4000, 1.2, 3), True),
        # ...its keys written with spaces around them (the final review's item 11)
        ("patient_nbr", [f" {one} " for one in _keys(4000, 1.4, 8)], True),
        # a key of one row each is left to the questions that ask it
        ("patient_nbr", [f"{1000003 + place}" for place in range(4000)], False),
        # a name that says no person, or a record of the person
        ("encounter_id", _keys(4000, 1.4, 4), False),
        ("patient_visit_id", _keys(4000, 1.4, 5), False),
        # a person's names are no keys
        ("patient", [f"Name {one}" for one in _keys(4000, 1.4, 6)], False),
        # placeholders on half of the cells or more
        ("patient_nbr", ["-1"] * 2000 + _keys(2000, 1.4, 7), False),
        # two different keys are no register of people
        ("patient_nbr", ["1000003", "1000040"] * 2000, False),
    ],
)
def test_a_column_named_as_the_person_whose_keys_repeat_is_asked(name: str, cells: "list[str]", asked: bool) -> None:
    """`patient_nbr` of 1.4 rows a patient is put the person question; a key of one row each, or a name saying no
    person, is not by this route.

    MUTANT: `_named_person_repeats` asking two rows a key on average, as
    routes one to four do -- `patient_nbr` of 1.4 rows a patient is put no
    person question.
    """
    assert asking._named_person_repeats(name, cells, taxonomy.ROLE_COUNT) is asked


@pytest.mark.parametrize(
    ("name", "counted"),
    [
        ("num_lab_procedures", True),
        ("number_inpatient", True),
        ("n_visits", True),
        ("NumTests", True),
        ("no_of_children", True),
        # ...and a filtration rate, normal from 90 up (lane PUBDATA: eGFR read as a possible age)
        ("eGFR", True),
        # a number word after another word names a key; a number word alone names nothing
        ("patient_no", False),
        ("record_number", False),
        ("number", False),
        # a name that says age is an age, HIPAA first; and so is a number of years, months or days
        ("num_age", False),
        ("number_age_in_years", False),
        ("number_of_years", False),
        ("n_years_since_birth", False),
        ("n_months_old", False),
    ],
)
def test_a_name_opening_with_number_of_names_a_count_and_no_age(name: str, counted: bool) -> None:
    """The name alone (its values are read beside it since the owner's rulings of 2026-12-12 and 2026-12-14,
    `taxonomy.named_as_a_measurement_of`). MUTANTS: the rule taken out of `named_as_a_measurement` -- every name above
    marked counted is read as a possible age by its name; the time words taken out (`COUNT_OF_TIME_WORDS`, the outside
    review's item 4) -- `number_of_years` of ages 20 to 100 loses its cap."""
    assert taxonomy.named_as_a_measurement(name) is counted


def _encounters(folder: pathlib.Path) -> "tuple[pathlib.Path, set[str]]":
    """An invented encounters extract shaped as the public diabetes table: an encounter number a row, a patient
    number of about 1.4 rows a patient, three code columns named as keys (8, 26 and 17 values), a five-level
    category, a binary, a count of laboratory tests from 1 to 132, the length of stay and an outcome whose rare level
    falls under two discharge codes alone; and the real patient numbers."""
    draw = random.Random(17)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "encounters.csv"
    patients = _keys(ROWS, 1.42, 19)
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow([
            "encounter_id", "patient_nbr", "origin_group", "gender", "admission_kind_id", "discharge_disposition_id",
            "admission_source_id", "time_in_hospital", "num_lab_procedures", "readmitted", "outcome",
        ])
        for place in range(ROWS):
            discharge = draw.choices(range(1, 27), [60] + [2] * 25)[0]
            writer.writerow([
                f"{2000000 + place * 13}",
                patients[place],
                draw.choices(("Caucasian", "AfricanAmerican", "Hispanic", "Other", "Asian", "?"),
                             (75, 19, 2, 1.5, 0.7, 1.8))[0],
                draw.choice(("Female", "Male")),
                f"{draw.choices(range(1, 9), (53, 18, 18, 1, 5, 5, 0.3, 0.3))[0]}",
                f"{discharge}",
                f"{draw.choices(range(1, 18), [57, 29] + [1] * 15)[0]}",
                f"{draw.randint(1, 14)}",
                f"{max(1, min(132, int(draw.gauss(43, 20))))}",
                draw.choices(("NO", ">30", "<30"), (54, 35, 11))[0],
                # ...an outcome one in a hundred stays have, all of them under two discharge codes: held by
                # 2 of the 26 code "people" while 200 patients hold it.
                "relapse" if discharge in (2, 3) and draw.random() < 0.25 else draw.choice(("well", "better")),
            ])
    return path, set(patients)


def test_an_encounters_table_counts_its_values_in_its_patients_not_in_its_code_columns(tmp_path: pathlib.Path) -> None:
    """Nobody at the keyboard, 20,000 encounters: `patient_nbr` is put the person question and held (no real patient
    number in any file the run writes) -- not taken by its name (ruling Q1), as the three code columns' own person
    questions stay open -- the code columns are held while their question is open but count no other column, the
    category, binary and counts are described as themselves, and the count of tests, shaped like a people's ages (1
    to 132 around 43, as the public diabetes table's), is capped at 90 until its age question is answered `no`: the
    owner's ruling of 2026-12-14 reads `num_` with its values, as `n_` (release 40j read it by its name, a count).

    MUTANTS: `_subject_floor` at the smallest group size (the outcome, whose
    rare level two discharge codes hold, is held as record numbers); `_named_person_repeats` returning
    False (`patient_nbr` is a count whose mode and percentiles are real
    patient numbers); `num_` read by its name alone again (release 40j: the
    count of tests is not top-coded).
    """
    table, patients = _encounters(tmp_path / "enc")
    screen: "list[tuple[str, str]]" = []
    result = cli.run(["profile", f"{table}"], screen=screen, small_tables_refused=True)
    assert result.verdict == results.NO_MISS, result.refusal
    folder = table.parent
    document = json.loads((folder / "encounters-profile.json").read_text(encoding="utf-8"))
    blocks = {block["name"]: block for block in document["columns"]}
    roles = {name: blocks[name]["role"] for name in blocks}
    assert roles["patient_nbr"] == taxonomy.ROLE_IDENTIFIER, roles
    for name in ("origin_group", "readmitted", "outcome"):
        assert roles[name] == taxonomy.ROLE_CATEGORICAL, (name, roles)
    levels = [level["label"] for level in blocks["outcome"]["levels"]]
    assert "relapse" in levels, levels
    assert roles["gender"] == taxonomy.ROLE_BINARY, roles
    for name in ("time_in_hospital", "num_lab_procedures"):
        assert roles[name] == taxonomy.ROLE_COUNT, (name, roles)
    assert "top_coded" in blocks["num_lab_procedures"]
    questions = json.loads((folder / "encounters-questions.json").read_text(encoding="utf-8"))
    # ...its question left open, nobody at the keyboard: ruling Q1 takes the patient by its name only where no other
    # column's person question stays open (cli._the_patient_unasked), and the three code columns' do.
    person_asked = [entry["column"] for entry in questions["asked"] if entry.get("column") == "patient_nbr"]
    assert person_asked, "patient_nbr was put no question"
    assert document["settings"]["person_columns"] == []
    written = "".join(
        (folder / name).read_text(encoding="utf-8")
        for name in ("encounters-profile.json", "encounters-profile.txt", "encounters-questions.json")
    ) + "".join(text for _stream, text in screen)
    # Each run of figures in the files and on the screen, whole (a key is never a piece of a longer number).
    leaked = sorted({one for one in re.findall(r"(?<![0-9])[0-9]{7}(?![0-9])", written) if one in patients})
    assert leaked == [], leaked[:5]


@pytest.mark.parametrize(
    ("name", "free"),
    [
        ("SBP", True), ("cvd_time", True), ("eGFR", True), ("followup_years", True), ("stay_hours", True),
        # a name that says a coordinate, or nothing, is read from its cells as before
        ("latitude", False), ("home_lat", False), ("geo_long", False), ("x", False), ("value", False), ("Age", False),
        # ...and a word that only says when (the final review's item 4: where a patient lived at follow-up)
        ("followup_x", False), ("fu_y", False),
    ],
)
def test_a_name_saying_a_measurement_or_a_span_of_time_names_no_coordinate(name: str, free: bool) -> None:
    """MUTANT: the time words taken out (`COORDINATE_FREE_WORDS` empty) -- a follow-up time is read as a possible
    longitude again."""
    assert taxonomy.named_as_no_coordinate(name) is free


def test_measurements_written_with_fifteen_decimals_are_no_place(tmp_path: pathlib.Path) -> None:
    """The public PRIME-CVD table writes every measurement with fifteen decimals (lane PUBDATA): one row a person,
    the systolic pressure, the estimated filtration rate and the follow-up time are described as numbers -- none held
    as a possible latitude or longitude, none read as an age (eGFR runs past 90) -- while two unnamed columns of such
    decimals are still held as a place.

    MUTANT: the name reading taken out of the pair walk (`profile.build_document` asking no
    `taxonomy.named_as_no_coordinate`) -- the measurements are held as coordinates.
    """
    draw = random.Random(71)
    folder = tmp_path / "decimals"
    folder.mkdir()
    path = folder / "cohort.csv"
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["SBP", "eGFR", "cvd_time", "v1", "v2"])
        for _row in range(ROWS):
            writer.writerow([
                f"{draw.gauss(128, 15):.15f}", f"{min(140.0, max(5.0, draw.gauss(85, 20))):.15f}",
                f"{draw.uniform(0, 10):.15f}", f"{draw.uniform(-40, 60):.15f}", f"{draw.uniform(-120, 150):.15f}",
            ])
    screen: "list[tuple[str, str]]" = []
    result = cli.run(["profile", f"{path}"], screen=screen, small_tables_refused=True)
    assert result.verdict == results.NO_MISS, result.refusal
    document = json.loads((folder / "cohort-profile.json").read_text(encoding="utf-8"))
    blocks = {block["name"]: block for block in document["columns"]}
    for name in ("SBP", "eGFR", "cvd_time"):
        assert blocks[name]["role"] == taxonomy.ROLE_CONTINUOUS, (name, blocks[name]["role"])
        assert "top_coded" not in blocks[name], name
    assert blocks["v1"]["role"] == taxonomy.ROLE_IDENTIFIER and blocks["v2"]["role"] == taxonomy.ROLE_IDENTIFIER


def test_the_coordinates_question_says_which_reading_held_the_column() -> None:
    """The question put to a column held as a possible map position says what held it: its name, where the name
    says a coordinate; else its values beside another column's, and that a measurement written with many decimals
    looks the same (lane PUBDATA: a column of systolic pressures was told its name says it holds a latitude).

    MUTANT: the name's reading taken out (`asking._coordinates_seen` saying the name whatever it is) -- the column
    of measurements is told its name says a latitude.
    """
    reason = asking.BECAUSE_SAFE_HARBOR_COORDINATES
    measured = asking._safe_harbor_question("v1", taxonomy.ROLE_CONTINUOUS, reason)
    named = asking._safe_harbor_question("home_lat", taxonomy.ROLE_CONTINUOUS, reason)
    assert "its name says no place" in measured.shape, measured.shape
    assert "a measurement written with many decimals looks the same" in measured.shape
    assert "its name says it holds a latitude" not in measured.shape
    assert "its name says it holds a latitude" in named.shape, named.shape
    assert "its name says no place" not in named.shape


def test_a_glycated_haemoglobin_written_short_is_a_measurement_and_leaves_its_neighbour_no_partner(
    tmp_path: pathlib.Path,
) -> None:
    """Lane PUBDATA's PRIME-CVD: a glycated haemoglobin whose usual name opens with `Hb`, written with fifteen decimals
    beside one other column of such decimals whose name says nothing, was held with it as a possible map position, and
    Enter made both up (the twin's hazard ratio 1.015 against 2.01). `Hb` names a measurement now, so it is read as
    numbers, and the other column, left with no partner, is read as numbers too.

    MUTANT: `hb` and `hgb` taken out of `taxonomy.MEASUREMENT_NAME_WORDS` -- the two are held as a place again.
    """
    assert taxonomy.named_as_a_measurement("Hb_A1c") and taxonomy.named_as_a_measurement("hgb")
    draw = random.Random(73)
    folder = tmp_path / "glycated"
    folder.mkdir()
    path = folder / "cohort.csv"
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["Hb_A1c", "w1", "outcome"])
        for _row in range(ROWS):
            writer.writerow([f"{draw.gauss(6, 1):.15f}", f"{draw.gauss(28, 5):.15f}", draw.choice(("0", "1"))])
    screen: "list[tuple[str, str]]" = []
    result = cli.run(["profile", f"{path}"], screen=screen, small_tables_refused=True)
    assert result.verdict == results.NO_MISS, result.refusal
    document = json.loads((folder / "cohort-profile.json").read_text(encoding="utf-8"))
    blocks = {block["name"]: block for block in document["columns"]}
    for name in ("Hb_A1c", "w1"):
        assert blocks[name]["role"] == taxonomy.ROLE_CONTINUOUS, (name, blocks[name]["role"])
