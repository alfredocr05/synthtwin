"""Gate file of lane CAT-B: the patient layer's KEY test reads no number or clock column of more than 20 readings.

Contract 4.6c.6 (a) reads a number column "at each of its readings (at most 20, by FINE's definition)". A clock
column whose block publishes its counts at a coarser time grain (several rows a person, each clock held by few people:
fourteen blocks of hours) is not FINE by its block while its cells hold hundreds of readings, so no patient holds one
twice by chance, `V` stays under `T`, and the test called it POSITION-LIKE: its block was emptied and its whole
column replaced by modal clocks by position. Measured on the health data zoo's operating-room log at 20,000 rows on
release 36: a twelve-hour incision clock of 878 readings (`V` 45 against `T` 53) was published as three clocks by
position, and its drawn twin wrote 3 values and 4,459 blank cells where the real held 878 values and no blank.

WHAT IT HOLDS (each clause red on its mutant):

* A twelve-hour clock of hundreds of readings beside a person column is REPEATED, never position-like, and no
  position list names it (mutant: the guard removed, as release 36 had it: the clock is position-like with a list
  of five `null` entries).
* A true position-like column of five visit labels beside it keeps its class and its list (mutant: the guard read
  on every column).
* The helper counts different readings, not cells or absent ones (mutant: `>` read as `>=`).
"""

from __future__ import annotations

import dataclasses
import datetime
import fractions
import pathlib
import random

from synthtwin import chain, patient_layer, profile, reading, taxonomy

KEY = bytes(range(32))


def _described(folder: pathlib.Path) -> "dict":
    draw = random.Random(5)
    rows: "list[list[str]]" = []
    for patient in range(1200):
        for visit in range(draw.choice((2, 3, 3, 4, 5))):
            start = datetime.datetime(2024, 1, 1, draw.randint(6, 19), draw.randint(0, 59))
            rows += [[f"P{patient:05d}", f"V{visit + 1}", start.strftime("%I:%M %p"), f"{draw.gauss(80, 12):.0f}"]]
    header = ["pid", "visit_label", "cut_time", "pulse"]
    path = folder / "visits.csv"
    path.write_text(",".join(header) + "\n" + "".join(",".join(row) + "\n" for row in rows), encoding="utf-8",
                    newline="\n")
    settings = dataclasses.replace(taxonomy.Settings(small_cell_floor=11), person_columns=("pid",))
    table = reading.read_table(str(path), small_cell_floor=11)
    document = profile.build_document(table, settings, ["pid"], [], [], subjects=["pid"], top_code=True)
    chained = chain.describe(table, document, settings,
                             chain.ChainSwitch("visits", KEY, rows_per_person=chain.ROWS_PERSON, trajectories=False))
    assert chained.grain is not None
    return chained.grain


def test_a_clock_of_many_readings_is_repeated_and_a_visit_label_stays_position_like(tmp_path: pathlib.Path) -> None:
    grain = _described(tmp_path)
    classes = {entry["column"]: entry["class"] for entry in grain["classes"]}
    assert classes["cut_time"] == "repeated", classes
    assert classes["visit_label"] == "position_like", classes
    listed = {entry["column"]: entry["values"] for entry in grain["positions"]}
    assert "cut_time" not in listed
    assert listed["visit_label"] == ["V1", "V2", "V3", "V4", "V5"]


def test_the_readings_counted_are_different_present_readings() -> None:
    twenty = [fractions.Fraction(at) for at in range(20)]
    assert not patient_layer._more_readings_than(twenty + twenty + [None] * 50, 20)
    assert patient_layer._more_readings_than(twenty + [fractions.Fraction(99)], 20)
