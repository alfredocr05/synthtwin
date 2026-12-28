"""The final check reads two numbers in one cell as numbers, and a code many patients share as nobody's own (plan P4-D738).

THE FINDING. The twin holds the real table's own pairs (plan P4-D711), and
the readers of a person's details take an Apgar score `8/9`, or two nodes of
thirteen `2/13`, for a month and a day: the good twins of an invented table of
births and of one of cancers were refused for the pairs few patients hold, of
a column the person had answered a measurement. The good twin of a table of
exercise sessions was refused for its therapists, `PT03`, answered a code and
each shared by some 60 patients.

Every table is invented, every good twin a second draw of the same
population. Each case names the line of `synthtwin.twin_checks` that turns it
red when put back.
"""

from __future__ import annotations

import pathlib
import random

import check_tables as made
import pytest

from synthtwin import taxonomy, twin_checks

BIRTHS_HEAD = ["patient_no", "apgar", "nodes", "weight_g", "born_on"]
SESSIONS_HEAD = ["patient_no", "therapist", "flexion", "minutes"]
MEASURED = {"patient_no": "identifier", "apgar": "measurement", "nodes": "measurement", "weight_g": "measurement", "born_on": "no"}
CODED = {"patient_no": "identifier", "therapist": "code", "flexion": "measurement", "minutes": "measurement"}


@pytest.fixture(autouse=True)
def few_rows_sought(monkeypatch: pytest.MonkeyPatch) -> None:
    """C2 seeks 400 rows' nearest records, not 20,000: these cases are of C4."""
    monkeypatch.setattr(twin_checks, "QUERY_ROWS", 400)


def births(seed: int, prefix: str, people: int = 3000) -> made.Rows:
    """One row a birth: the score one and five minutes after it, the nodes found among those looked at, a weight, a day."""
    rng = random.Random(seed)
    rows: made.Rows = []
    for at in range(people):
        first = min(10, max(0, round(rng.gauss(7.9, 1.2))))
        looked = max(1, round(rng.gauss(13, 6)))
        rows += [[f"{prefix}{seed}{at:05d}", f"{first}/{min(10, first + rng.choice((0, 1, 1, 2)))}",
                  f"{min(looked, int(rng.expovariate(0.6)))}/{looked}", f"{round(rng.gauss(3300, 450))}", made.day(rng, 1500)]]
    return rows


def sessions(seed: int, prefix: str, people: int = 1000, staff: int = 16) -> made.Rows:
    """Three sessions of exercise a patient, all with one therapist."""
    rng = random.Random(seed)
    rows: made.Rows = []
    for at in range(people):
        who = f"PT{rng.randrange(staff) + 1:02d}"
        for _ in range(3):
            rows += [[f"{prefix}{seed}{at:05d}", who, f"{round(rng.gauss(90, 14))}", f"{rng.choice((20, 30, 45, 60))}"]]
    return rows


def of(outcome: twin_checks.Outcome) -> str:
    return made.lines_of(outcome, "C4")


def test_two_numbers_in_one_cell_show_no_day(tmp_path: pathlib.Path) -> None:
    """A good twin passes, its rare pairs the real table's own. Red without ``pairs`` in `_things_held`: C4 counts every `3/5` and `1/4` few people hold."""
    real, twin = births(1, "P"), births(2, "T")
    held = [row[2] for row in real]
    rare = {cell for cell in held if held.count(cell) <= twin_checks.RARE_HOLDERS_MOST and taxonomy.identifier_words_form(cell)}
    assert len([row for row in twin if row[2] in rare]) > 20
    outcome = made.checked(tmp_path, BIRTHS_HEAD, real, twin, MEASURED)
    assert "C4" not in made.failed(outcome), of(outcome)


def test_days_without_a_year_stay_days_whatever_was_answered(tmp_path: pathlib.Path) -> None:
    """Birthdays `3/14` answered a measurement, two of them real ones' in each hundred: refused. Red without the calendar in `_two_numbers_a_cell`."""
    real, twin = births(1, "P"), births(2, "T")
    rng = random.Random(3)
    for rows in (real, twin):
        for row in rows:
            row[1] = f"{rng.randint(1, 12)}/{rng.randint(1, 28 + rng.randint(0, 2))}"
    outcome = made.checked(tmp_path, BIRTHS_HEAD, real, twin, MEASURED)
    assert "C4" in made.failed(outcome), of(outcome)


def test_a_remark_among_the_pairs_is_still_read(tmp_path: pathlib.Path) -> None:
    """A telephone number typed where a score belongs, and the twin repeats it: refused, in words of its own too."""
    real, twin = births(1, "P"), births(2, "T")
    real[7][1] = "call the mother 319-555-0142"
    twin[9][1] = "319-555-0142"
    outcome = made.checked(tmp_path, BIRTHS_HEAD, real, twin, MEASURED)
    assert "C4" in made.failed(outcome), of(outcome)


def test_pairs_nobody_answered_about_are_read_as_before(tmp_path: pathlib.Path) -> None:
    """With no answer the reading stands: a rare `2/13` may be a day of a patient's."""
    real, twin = births(1, "P"), births(2, "T")
    outcome = made.checked(tmp_path, BIRTHS_HEAD, real, twin, {"patient_no": "identifier"})
    assert "C4" in made.failed(outcome), of(outcome)


@pytest.mark.parametrize(("cell", "both"), [("8/9", (8, 9)), (" 2/13 ", (2, 13)), ("38+4", (38, 4)), ("120/80", (120, 80)),
                                            ("8/9/10", None), ("8", None), ("8/", None), ("/9", None), ("8a9", None), ("12345/9", None)])
def test_what_two_numbers_in_a_cell_are(cell: str, both: "tuple[int, int] | None") -> None:
    assert twin_checks._two_numbers(cell) == both


def test_a_code_of_the_staff_is_no_patients(tmp_path: pathlib.Path) -> None:
    """Sixteen therapists, each of some 60 patients, answered a code: a good twin passes. Red without `_a_staffs_code` in `_kind_of`."""
    outcome = made.checked(tmp_path, SESSIONS_HEAD, sessions(1, "P"), sessions(2, "T"), CODED)
    assert "C4" not in made.failed(outcome), of(outcome)


def with_codes(rows: made.Rows, seed: int, most: int, stray: int = 0) -> made.Rows:
    """The sessions with a code of a letter and six figures in the therapist's place, out of ``most`` codes, the last ones rare; ``stray`` rows hold a record number of seven figures instead."""
    rng = random.Random(seed)
    weights = made.tailed(most, 1.3)
    out = [[row[0], f"Q{12000 + 37 * rng.choices(range(most), weights)[0]:06d}", *row[2:]] for row in rows]
    for at in range(stray):
        out[at * 11][1] = f"{4400000 + 13 * at}"
    return out


def test_codes_of_a_letter_and_six_figures_are_a_lists(tmp_path: pathlib.Path) -> None:
    """Three hundred codes, each written as a serial number is, most of them shared and the last ones rare, answered a code: a good twin passes. Red without `_forms_of_codes`."""
    head = ["patient_no", "treatment_code", "flexion", "minutes"]
    said = {"patient_no": "identifier", "treatment_code": "code", "flexion": "measurement", "minutes": "measurement"}
    real, twin = with_codes(sessions(1, "P"), 5, 300), with_codes(sessions(2, "T"), 6, 300)
    outcome = made.checked(tmp_path, head, real, twin, said)
    assert "C4" not in made.failed(outcome), of(outcome)


def test_a_record_number_typed_among_such_codes_is_refused(tmp_path: pathlib.Path) -> None:
    """Forty of the rows hold a number of seven figures, as long as the codes, and the twin repeats it: refused, for it is written otherwise. Red where the forms are read by their length alone."""
    head = ["patient_no", "treatment_code", "flexion", "minutes"]
    said = {"patient_no": "identifier", "treatment_code": "code", "flexion": "measurement", "minutes": "measurement"}
    real, twin = with_codes(sessions(1, "P"), 5, 300, 40), with_codes(sessions(2, "T"), 6, 300, 40)
    outcome = made.checked(tmp_path, head, real, twin, said)
    assert "C4" in made.failed(outcome), of(outcome)


@pytest.mark.parametrize("share", [1, 4])
def test_a_number_few_patients_share_under_a_staffs_heading_is_refused(tmp_path: pathlib.Path, share: int) -> None:
    """The same heading, and a number of each patient's own, or one four patients share as a household does: refused. The second red without `_shared_as_codes` in `_a_staffs_code`."""
    real, twin = sessions(1, "P"), sessions(2, "T")
    for rows in (real, twin):
        for at in range(len(rows)):
            rows[at][1] = f"PT{1000 + at // (3 * share)}"
    outcome = made.checked(tmp_path, SESSIONS_HEAD, real, twin, CODED)
    assert "C4" in made.failed(outcome), of(outcome)


def test_the_name_of_a_therapist_is_refused_whatever_was_answered(tmp_path: pathlib.Path) -> None:
    """Sixteen therapists by their names, answered a code: refused as before."""
    names = [f"{made.GIVEN[at]} {made.FAMILY[at]}" for at in range(16)]
    real, twin = sessions(1, "P"), sessions(2, "T")
    for rows in (real, twin):
        for row in rows:
            row[1] = names[int(row[1][2:]) - 1]
    outcome = made.checked(tmp_path, SESSIONS_HEAD, real, twin, CODED)
    assert "C4" in made.failed(outcome), of(outcome)


@pytest.mark.parametrize(("name", "staff"), [("THERAPIST", True), ("surgeon_id", True), ("PRIMARYSURGEON", True), ("ordering_provider_no", True),
                                             ("RESIDENT_ID", False), ("employee_no", False), ("patient_provider", False),
                                             ("surgeon_name", False), ("insurance_provider", False), ("DEVICE_ID", False)])
def test_which_headings_say_the_staff_alone(name: str, staff: bool) -> None:
    assert taxonomy.named_for_the_staff(name) is staff
