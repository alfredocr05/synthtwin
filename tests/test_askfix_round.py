"""Lane ASKFIX: `synthtwin twin` at the keyboard, Enter at every prompt, gives a twin a clinician can use (since the owner's
ruling of 2026-12-14 Enter answers nothing: the cases below named "Enter" type what Enter did, `keyboard.as_enter_did`).

MEASURED ON A PUBLIC TABLE (the public diabetes table, lane PUBDATA,
2026-12-07), a person pressing Enter at every prompt got a twin whose
patient column was a count with real patient numbers at its points (once
the code columns no longer stood in for the people), three admission and
discharge code columns put "the people the rows are about" -- an answer
that refuses the table -- and, on a long table of questionnaire visits, a
made-up total that no longer equalled its items. Each rule below is red on
its own mutant:

- a column whose name says the patient, the only one, holding the owner's
  floor of people, is taken as the patient by Enter -- at its person
  question (`cli._the_patient_by_its_name`) or at the subject prompt where
  another question holds it (`cli._subject_by_its_name`);
- a column named as a key of fewer different values than that floor is
  listed with the record numbers, and once the patient is named is read as
  it is (`cli._a_key_that_names_no_person`);
- a questionnaire total equal to the sum of its items on every row is read
  as its `no` reads it (`profile._a_total_of_its_neighbours`);
- a patient number some of whose values read as dates is put the person
  question, which holds it, and no question about dates
  (`asking._named_person_repeats`);
- the twin's last lines name the columns it made up, why, and what gets
  them back (`cli._made_up_columns_said`);
- the hold paragraph sends for no question the questions file does not yet
  hold (`cli._HOLD_PERSON_NAMED`).

Every table is invented here, small, with the owner's two floors lowered
by this file alone (as tests/test_people_said.py lowers them).
"""

from __future__ import annotations

import csv
import json
import pathlib
import random

import pytest

import test_q_flow_one_round as flow
from synthtwin import asking, cli, parsing, results, taxonomy

ROW_FLOOR = 1000
PEOPLE_FLOOR = 100


@pytest.fixture(autouse=True)
def _small_floors(monkeypatch: pytest.MonkeyPatch) -> None:
    """The table floor at 1,000 rows and 100 people, for this file's small tables only."""
    monkeypatch.setattr(parsing, "TABLE_ROW_FLOOR", ROW_FLOOR)
    monkeypatch.setattr(parsing, "TABLE_PEOPLE_FLOOR", PEOPLE_FLOOR)


def _keys(count: int, average: float, seed: int) -> "list[str]":
    """Patient keys of three to eight figures for `count` rows, about `average` rows a patient: most on one row."""
    draw = random.Random(seed)
    patients = int(count / average)
    weights = [0.0 if draw.random() < 0.7 else draw.paretovariate(1.5) for _ in range(patients)]
    order = list(range(patients)) + draw.choices(range(patients), weights, k=count - patients)
    return [f"{135 + 1777 * place}" for place in order[:count]]


def _encounters(folder: pathlib.Path, rows: int = 2400) -> "tuple[pathlib.Path, set[str]]":
    """An encounters extract shaped as the public diabetes table, small: an encounter number a row, `patient_nbr` of
    about 1.4 rows a patient, three code columns named as keys (8, 12 and 7 values: no two of them read together
    reach this file's lowered floor of 100 people, as no two of the public table's three reach 1,000), a category
    and a count; and the real patient numbers."""
    draw = random.Random(23)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "encounters.csv"
    patients = _keys(rows, 1.4, 29)
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["encounter_id", "patient_nbr", "admission_kind_id", "discharge_disposition_id",
                         "admission_source_id", "origin_group", "time_in_hospital"])
        for place in range(rows):
            writer.writerow([
                f"{3000000 + place * 17}",
                patients[place],
                f"{draw.choices(range(1, 9), (53, 18, 18, 2, 5, 5, 1, 1))[0]}",
                f"{draw.choices(range(1, 13), [60] + [4] * 11)[0]}",
                f"{draw.choices(range(1, 8), [57, 29, 4, 4, 3, 2, 1])[0]}",
                draw.choices(("Caucasian", "AfricanAmerican", "Hispanic", "Other"), (75, 19, 4, 2))[0],
                f"{draw.randint(1, 14)}",
            ])
    return path, set(patients)


def _questionnaires(folder: pathlib.Path, rows: int = 3000, patients: int = 300) -> pathlib.Path:
    """Visits of a questionnaire: a patient key all six figures wide, a department code, nine items scored 0 to 3 and
    their total, and a weight; a patient's severity sets the items, so the highest totals belong to few patients."""
    draw = random.Random(5)
    level = [draw.gauss(0, 1) for _ in range(patients)]
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "visits.csv"
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["patient_key", "dept_code", *[f"phq{i}" for i in range(1, 10)], "phq_total", "body_weight"])
        for row in range(rows):
            person = row % patients
            items = [max(0, min(3, int(round(draw.gauss(1.0 + 0.7 * level[person], 0.8))))) for _ in range(9)]
            writer.writerow([f"{300000 + person * 11}", draw.choice(["A10", "B20", "C30", "D40"]), *items, sum(items),
                             f"{round(draw.gauss(78, 14), 1)}"])
    return path


def _described(table: pathlib.Path) -> "dict[str, object]":
    folder = table.parent / f"{table.stem}-synthtwin"
    loaded: "dict[str, object]" = json.loads((folder / f"{table.stem}-profile.json").read_text(encoding="utf-8"))
    return loaded


def _roles(document: "dict[str, object]") -> "dict[str, str]":
    blocks = document["columns"]
    assert isinstance(blocks, list)
    return {f"{block['name']}": f"{block['role']}" for block in blocks}


def _settings_named(document: "dict[str, object]") -> "list[str]":
    settings = document["settings"]
    assert isinstance(settings, dict)
    named = settings["person_columns"]
    assert isinstance(named, list)
    return [f"{one}" for one in named]


def test_enter_takes_the_patient_column_by_its_name_and_reads_the_key_named_codes_as_codes(
    tmp_path: pathlib.Path,
) -> None:
    """Enter at every prompt on an encounters extract: `patient_nbr` is the patient; no code column named as a key is
    put the person question; each is listed with the record numbers, and Enter there reads it as codes, a short list
    whose codes 11 or more patients hold (the owner's ruling Q2 of 12-08), said so on the list and on the last
    screen; the category is itself; the last screen counts the patient among the hidden; and no real patient number
    reaches any file or the screen.

    MUTANTS: `_the_patient_by_its_name` returning False (no person column
    is named); `_a_key_that_names_no_person` returning False (the code
    columns are put the person question, whose `identifier` refuses the
    table); Enter's codes for a short list of codes taken out (they stay
    record numbers, made up); the columns put at a prompt not handed to
    `_withheld_notice` (the encounter number Enter kept hidden is said
    answered by nobody).
    """
    table, patients = _encounters(tmp_path / "enc")
    result, said, keyboard = flow._twin(table, {})
    assert result.verdict in (results.NO_MISS, results.MISSED), said[-3000:]
    # ...the screen's sentences cut into short lines since the owner's first trial of 12-10, so read as words; said
    # beside the question as a fact since the owner's ruling of 2026-12-14, the patient typed (Enter's before).
    assert "Its name says it is the patient number, and it holds 1,714 different values (patients if it is)." in " ".join(
        said.split()
    )
    # ...promising no more of a patient's own level than the twin keeps (the final review's item 12): said under the
    # answer Enter gives, marked on its line (the owner's first trial of 12-10), and not again on the Enter line.
    assert (
        "keeps each patient's rows together (visits per patient; how alike one patient's repeated values are is kept "
        "only in part)"
    ) in " ".join(said.split())
    assert not [head for head in keyboard.heads if "admission_kind_id" in head or "discharge_disposition" in head]
    listed = " ".join(flow._section(said, "COLUMN(S) LOOK LIKE ID NUMBERS").split())
    assert "admission_kind_id" in listed
    # ...and, since the owner's rulings of 2026-12-14, the encounter number taken as an ID number by the list's [1],
    # typed, the patient being named (it was kept hidden with its question left open).
    assert (
        "[1] each column as synthtwin reads it, as its lines above say -- the twin takes each one as read: "
        "admission_kind_id, discharge_disposition_id, admission_source_id read as codes" in listed
        and "encounter_id taken as an ID number, kept hidden" in listed
    ), listed
    last = flow._section(said, "BEFORE ANYTHING IS WRITTEN")
    assert "read as codes by your answer at the list of ID numbers" in " ".join(last.split()) and "admission_kind_id" in last
    assert "patient_nbr (the patient: its made-up numbers keep each patient's rows together)" in last
    # ...and the record number Enter kept hidden at its list is said so, in the run's last block, not "nobody has
    # answered" (lane PUBDATA); no notice after the questions asks it again (the coordinator's item 1 of 12-09). Since
    # the owner's ruling of 2026-12-14 Enter answers it `identifier` there, the patient being named.
    assert (
        "Kept hidden as ID numbers by your answer at the list of ID numbers, the patient being known (no other "
        "column is hidden because of them): encounter_id."
    ) in " ".join(said.split())
    # ...and counted among the columns the twin made up (4366192a counted it out: "1 OF THE TWIN'S 7").
    assert "MADE-UP COLUMNS: 2 OF THE TWIN'S 7 COLUMNS HOLD NO VALUE OF YOURS" in said
    assert "Nobody has answered the question about encounter_id" not in said
    document = _described(table)
    assert _settings_named(document) == ["patient_nbr"]
    roles = _roles(document)
    assert roles["patient_nbr"] == taxonomy.ROLE_IDENTIFIER, roles
    for name in ("admission_kind_id", "discharge_disposition_id", "admission_source_id"):
        assert roles[name] == taxonomy.ROLE_CATEGORICAL, (name, roles)
    assert roles["origin_group"] != taxonomy.ROLE_IDENTIFIER, roles
    folder = table.parent / "encounters-synthtwin"
    written = said + "".join(
        (folder / name).read_text(encoding="utf-8")
        for name in ("encounters-profile.json", "encounters-profile.txt", "encounters-questions.json",
                     "encounters-twin.csv")
    )
    numbers = {token for token in written.replace(",", " ").replace('"', " ").split() if token.isdigit()}
    assert numbers & patients == set()
    # ...and the twin's report claims no more than the twin keeps of each patient (lane PUBDATA's D20: the twin of the
    # public diabetes table kept a within-patient correlation of 0.006 of length of stay against 0.265).
    report = " ".join((folder / "encounters-twin-report.txt").read_text(encoding="utf-8").split())
    assert "Each person's repeated readings keep only part of that person's own level and slope" in report


def test_enter_names_a_held_patient_key_at_the_subject_prompt_and_keeps_the_total_equal_to_its_items(
    tmp_path: pathlib.Path,
) -> None:
    """Questionnaire visits whose patient key is all six figures wide (a question about record numbers holds it, so
    no person question is put): Enter at the subject prompt names it, and the total, one of whose values few patients
    hold, is published as its `no` publishes it -- the twin's total the sum of its items on every row.

    The twin is drawn from the inside record, as on a person's computer (the
    suite's temporary folders write none: `inside.default_places` given no
    temporary root, as tests/test_total_is_its_items_sum.py gives it); a twin
    of the description alone writes this total blank whatever the answer,
    release 40e's patient layer emptying its pooled block (measured on
    48c253a2 with the total answered `no`), which this lane does not change.

    MUTANTS: `_subject_by_its_name` returning '' (no person column);
    `_a_total_of_its_neighbours` returning False (the total is held as
    record numbers and made up).
    """
    import dataclasses

    from synthtwin import inside

    shipped = inside.default_places

    def places() -> inside.Places:
        return dataclasses.replace(shipped(), temporary=())

    table = _questionnaires(tmp_path / "phq")
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(inside, "default_places", places)
        result, said, _keyboard = flow._twin(table, {})
    assert result.verdict in (results.NO_MISS, results.MISSED), said[-3000:]
    assert "'patient_key': its name says it is the patient" in " ".join(said.split())
    report = (table.parent / "visits-synthtwin" / "visits-twin-report.txt").read_text(encoding="utf-8")
    assert report.startswith(cli._INSIDE_REPORT_HEAD)
    document = _described(table)
    assert _settings_named(document) == ["patient_key"]
    assert _roles(document)["phq_total"] != taxonomy.ROLE_IDENTIFIER
    with open(table.parent / "visits-synthtwin" / "visits-twin.csv", encoding="utf-8", newline="") as handle:
        twin = list(csv.reader(handle))
    header = twin[0]
    total = header.index("phq_total")
    items = [header.index(f"phq{number}") for number in range(1, 10)]
    # ...every row holding its total and its nine items (the outside review's item 11: a check over no row).
    checked = [row for row in twin[1:] if row[total].isdigit() and all(row[at].isdigit() for at in items)]
    assert len(checked) == len(twin) - 1 == 3000
    assert [row for row in checked if int(row[total]) != sum(int(row[at]) for at in items)] == []


def test_nobody_at_the_keyboard_is_told_last_which_columns_are_made_up_and_how_to_get_them_back(
    tmp_path: pathlib.Path,
) -> None:
    """Nobody at the keyboard, the three code columns named as keys put the question whether they identify the
    person: the patient column is NOT taken by its name (ruling Q1 applies only where no other column's person
    question stays open: `test_nobody_takes_no_patient_while_another_column_s_person_question_stays_open`), every
    such column stays held while its question is open, and the run's last block names them, says why, and gives the
    line that answers them.

    MUTANT: `_made_up_columns_said` returning '' -- no block.
    """
    table, patients = _encounters(tmp_path / "none")
    screen: "list[tuple[str, str]]" = []
    result = cli.run(["twin", f"{table}"], screen=screen)
    said = "".join(text for _stream, text in screen)
    assert result.verdict in (results.NO_MISS, results.MISSED), said[-3000:]
    assert "SO THE PATIENT WAS TAKEN BY ITS NAME" not in said
    assert _settings_named(_described(table)) == []
    block = said[said.index("MADE-UP COLUMNS:"):]
    hidden = block[block.index("Hidden until you answer their question"):]
    hidden = hidden[: hidden.index("\n")]
    for name in ("patient_nbr", "admission_kind_id", "discharge_disposition_id", "admission_source_id"):
        assert name in hidden, (name, hidden)
    with open(table.parent / "encounters-synthtwin" / "encounters-twin.csv", encoding="utf-8", newline="") as handle:
        twin = list(csv.reader(handle))
    at = twin[0].index("patient_nbr")
    assert not {row[at] for row in twin[1:]} & patients
    assert "--answers" in block and "--replace" in block
    # ...and the columns the open question no longer counts in its "people" are themselves.
    roles = _roles(_described(table))
    assert roles["origin_group"] == taxonomy.ROLE_CATEGORICAL and roles["time_in_hospital"] == taxonomy.ROLE_COUNT


def test_a_patient_key_held_at_the_first_prompt_is_put_no_question_about_dates(tmp_path: pathlib.Path) -> None:
    """A patient number of five figures, as day counts are written (the public diabetes table: 12,942 of them read
    as dates), beside a second column whose name says a person, so Enter names neither and the patient number stays
    held while its question is open: the round does not ask whether its values are dates of people, nor say they are
    left blank, and the twin's patient column is blank on no row; taken as the patient instead, it is asked nothing
    about dates either.

    MUTANT: `asking._named_person_repeats` returning False -- the patient
    number is put no person question, so the round asks whether its values
    are dates of people and says they are left blank (the person question,
    open, is the one question its column is put, `asking.safe_harbor_questions`).
    """
    draw = random.Random(41)
    folder = tmp_path / "days"
    folder.mkdir(parents=True)
    table = folder / "encounters.csv"
    # ...a quarter of the patients numbered with five figures, the rest with seven, as the public table's are mixed.
    keys = [
        f"{20000 + 37 * (int(one) // 1777)}" if (int(one) // 1777) % 4 == 0 else f"{1000000 + int(one)}"
        for one in _keys(2400, 1.4, 43)
    ]
    members = [f"M{one}" for one in _keys(2400, 1.5, 47)]
    with open(table, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["encounter_id", "patient_nbr", "member_no", "origin_group", "time_in_hospital"])
        for place in range(2400):
            writer.writerow([f"{3000000 + place * 17}", keys[place], members[place],
                             draw.choice(("Caucasian", "AfricanAmerican", "Other")), f"{draw.randint(1, 14)}"])
    result, said, _keyboard = flow._twin(table, {})
    assert result.verdict in (results.NO_MISS, results.MISSED), said[-3000:]
    assert "Its name says it is the patient number" not in said
    if "NUMBERS THAT MAY BE DATES OF PEOPLE" in said:
        assert "patient_nbr" not in flow._section(said, "NUMBERS THAT MAY BE DATES OF PEOPLE")
    assert "values that read as dates, left blank: none" in flow._section(said, "BEFORE ANYTHING IS WRITTEN")
    with open(folder / "encounters-synthtwin" / "encounters-twin.csv", encoding="utf-8", newline="") as handle:
        twin = list(csv.reader(handle))
    assert [row for row in twin[1:] if not row[1].strip()] == []


def test_the_hold_paragraph_sends_for_no_question_the_file_does_not_hold_yet() -> None:
    """The person question's hold paragraph names the file it is in and promises the between-columns question only
    where the answer leaves it open (lane PUBDATA measured the screen sending for an entry the file did not hold)."""
    for columns in ((), ("admission_kind_id",)):
        said = cli._hold_paragraph(cli._WAITS_FOR_PERSON, "visits-questions.json", columns)
        assert "Both are in" not in said and "both are in" not in said
        assert "visits-questions.json" in said
        assert "Where its answer names no person, the next run asks there" in said


def _ages(folder: pathlib.Path, rows: int = 2000) -> pathlib.Path:
    """One row a person: an age in whole years from 18 to 104 (some past 89), a pressure and a group code."""
    draw = random.Random(53)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "cohort.csv"
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["Age", "sbp", "group_code"])
        for _row in range(rows):
            age = draw.randint(90, 104) if draw.random() < 0.03 else draw.randint(18, 89)
            writer.writerow([f"{age}", f"{int(draw.gauss(128, 18))}", draw.choice(["G1", "G2", "G3"])])
    return path


class _TypedTwice(flow._Planned):
    """The planned keyboard, typing a column's name again where the ages prompt asks it once more."""

    def __init__(self, plan: "dict[str, str]", folder: pathlib.Path, again: str) -> None:
        super().__init__(plan, folder)
        self.again = again
        self.typed_again = False

    def __getitem__(self, place):  # type: ignore[no-untyped-def]
        session = cli._current()
        if isinstance(place, int) and session is not None and isinstance(session.screen, list) and not self.typed_again:
            shown = "".join(text for _stream, text in session.screen)
            # ...the second asking's last words, its sentence cut into short lines since the owner's first trial of
            # 12-10 (and "read as an age" for groups of ages too, which [1] keeps as the table writes them); its [1]
            # typed since the owner's ruling of 2026-12-14 (Enter's before).
            if " ".join(shown.split()).endswith("to keep it read as an age: no age over 89 is shown or written"):
                self.typed_again = True
                return self.again
        return super().__getitem__(place)


def _oldest(table: pathlib.Path) -> int:
    with open(table.parent / f"{table.stem}-synthtwin" / f"{table.stem}-twin.csv", encoding="utf-8", newline="") as handle:
        twin = list(csv.reader(handle))
    return max(int(float(row[0])) for row in twin[1:] if row[0].strip())


def test_a_column_named_as_an_age_typed_as_no_age_is_asked_once_more(tmp_path: pathlib.Path) -> None:
    """`Age` typed at the ages prompt (lane PUBDATA's third person read "type the names" as "name the ages"): the
    prompt asks once more, its [1] typed keeps it capped -- no twin age past 90 (Enter did until the owner's ruling of
    2026-12-14) -- and the name typed again releases it.

    MUTANT: the second asking taken out of `_put_the_ages_prompt` -- `Age`
    typed once releases every age past 89 to the description and the twin.
    """
    capped = _ages(tmp_path / "once")
    keyboard = flow._Planned({"AGES OVER 89": "Age"}, capped.parent / "cohort-synthtwin")
    screen: "list[tuple[str, str]]" = []
    result = cli.run(["twin", f"{capped}"], screen=screen, ask=keyboard)
    said = "".join(text for _stream, text in screen)
    assert result.verdict in (results.NO_MISS, results.MISSED), said[-3000:]
    assert "the name says age" in said
    assert _oldest(capped) <= 90
    released = _ages(tmp_path / "twice")
    typed = _TypedTwice({"AGES OVER 89": "Age"}, released.parent / "cohort-synthtwin", "Age")
    screen = []
    result = cli.run(["twin", f"{released}"], screen=screen, ask=typed)
    assert result.verdict in (results.NO_MISS, results.MISSED)
    assert typed.typed_again
    assert _oldest(released) > 90


def test_not_a_person_typed_at_the_patient_column_is_asked_once_more(tmp_path: pathlib.Path) -> None:
    """`1` ("not a person") typed at `patient_nbr`'s question, the plausible mistake of reading it as "a number, not a
    person": the prompt asks once more, the patient's answer typed there (Enter's before the owner's ruling of
    2026-12-14) takes it as the patient, and no real patient number reaches any file or the screen.

    MUTANT: the second asking taken out -- `1` typed once reads the patient
    numbers as a count, its mode and points along its range real numbers.
    """
    table, patients = _encounters(tmp_path / "mistake")
    result, said, _keyboard = flow._twin(table, {"'patient_nbr'": "1"})
    assert result.verdict in (results.NO_MISS, results.MISSED), said[-3000:]
    assert "its name says it is the patient number" in said
    document = _described(table)
    assert _settings_named(document) == ["patient_nbr"]
    folder = table.parent / "encounters-synthtwin"
    written = said + "".join(
        (folder / name).read_text(encoding="utf-8")
        for name in ("encounters-profile.json", "encounters-profile.txt", "encounters-questions.json",
                     "encounters-twin.csv")
    )
    numbers = {token for token in written.replace(",", " ").replace('"', " ").replace(".0", " ").split() if token.isdigit()}
    assert numbers & patients == set()


def test_two_keys_naming_the_patients_between_them_still_count_the_others_in_their_people(
    tmp_path: pathlib.Path,
) -> None:
    """The outside review's item 1: `patient_a` names half of 120 patients (blank on the others), `patient_b` the
    other half; each falls under the owner's floor of people (lowered here to 100), together they reach it. A label
    five of those patients hold on their 100 rows is never published, as before this lane.

    MUTANT: `_together_name_the_people` returning False -- each key alone
    counts no other column, and the label five patients hold is published.
    """
    draw = random.Random(61)
    folder = tmp_path / "split"
    folder.mkdir()
    path = folder / "visits.csv"
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["patient_a", "patient_b", "outcome", "reading"])
        for row in range(2400):
            person = row % 120
            first = f"A{1000 + person}" if person < 60 else ""
            second = f"B{2000 + person}" if person >= 60 else ""
            outcome = "relapse" if person in (3, 17, 41, 77, 99) else draw.choice(("well", "better"))
            writer.writerow([first, second, outcome, f"{draw.randint(40, 180)}"])
    screen: "list[tuple[str, str]]" = []
    result = cli.run(["profile", f"{path}"], screen=screen)
    assert result.verdict in (results.NO_MISS, results.MISSED), "".join(text for _stream, text in screen)[-2000:]
    written = (folder / "visits-profile.json").read_text(encoding="utf-8") + "".join(text for _stream, text in screen)
    assert "relapse" not in written


def test_a_sum_whose_parts_are_no_scores_is_no_questionnaire_total(tmp_path: pathlib.Path) -> None:
    """The outside review's item 3: `value` beside `part_one` = 10 and `part_two` = value - 10 is the sum of its
    neighbours whatever it holds; the parts are no scores (0 to 10), so it is read as before. Item 6: a neighbour of
    4,301 figures is read as no whole number, and stops nothing.

    MUTANTS: the score range taken out of `_a_total_of_its_neighbours` (the
    serials are read as a total); the figures' bound taken out of
    `_whole_number_of` (the long integer raises).
    """
    from synthtwin import profile, reading

    folder = tmp_path / "sums"
    folder.mkdir()
    path = folder / "parts.csv"
    draw = random.Random(67)
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["long_one", "part_one", "part_two", "value"])
        for row in range(1200):
            serial = draw.choice((60, 200, 300, 400, 500))
            writer.writerow(["9" * 4301 if row == 0 else "0", "10", f"{serial - 10}", f"{serial}"])
    table = reading.read_table(f"{path}")
    assert not profile._a_total_of_its_neighbours(table, 3)
    assert profile._whole_number_of("9" * 4301) is None
    assert profile._whole_number_of("12.0") == 12


def test_a_subject_prompt_names_no_patient_column_answered_as_a_code(tmp_path: pathlib.Path) -> None:
    """The outside review's item 5: the questionnaire visits' six-figure `patient_key`, answered `patient_key code` at
    the record numbers, is not then said at the subject prompt to be the patient by its name (Enter named it until
    the owner's ruling of 2026-12-14), and the run is not refused for two answers that contradict each other.

    MUTANT: the guess kept after another answer (`_Session.people_by_name`
    not cleared) -- the code column is said the patient and, typed so, the
    run is refused.
    """
    table = _questionnaires(tmp_path / "coded")
    result, said, _keyboard = flow._twin(table, {"LOOK LIKE ID NUMBERS": "1, patient_key code"})
    assert result.verdict in (results.NO_MISS, results.MISSED), said[-3000:]
    assert "'patient_key': its name says it is the patient" not in " ".join(said.split())


def test_measurement_typed_at_the_record_numbers_is_taken_for_a_key_named_code_column(tmp_path: pathlib.Path) -> None:
    """The outside review's item 8: the record numbers' list invites `name measurement`; a code column named as a
    key, listed there through its person question (which offers `keep`, no `measurement`), takes it as `keep`.

    MUTANT: the reading of `measurement` as `keep` taken out -- the answer
    the screen invites is refused (and [1], put again, reads the column as
    codes under the owner's ruling Q2, not as the person typed).
    """
    table, _patients = _encounters(tmp_path / "measured")
    result, said, _keyboard = flow._twin(table, {"LOOK LIKE ID NUMBERS": "1, admission_kind_id measurement"})
    assert result.verdict in (results.NO_MISS, results.MISSED), said[-3000:]
    assert "Please type" not in flow._section(said, "COLUMN(S) LOOK LIKE ID NUMBERS")
    assert _roles(_described(table))["admission_kind_id"] != taxonomy.ROLE_IDENTIFIER
    # ...taken as typed, so not among the codes the list's [1] read.
    last = " ".join(flow._section(said, "BEFORE ANYTHING IS WRITTEN").split())
    marker = "read as codes by your answer at the list of ID numbers"
    read = last[last.index(marker):] if marker in last else ""
    assert "admission_kind_id" not in read.split("decided for you")[0].split("Type go")[0], last


def test_the_codes_enter_kept_hidden_are_said_last_with_a_way_back_that_works(tmp_path: pathlib.Path) -> None:
    """What Enter did typed at every prompt (the owner's ruling of 2026-12-14) on visits that hold a device's serials
    under `device_key`, a column named as a key that the list's [1] keeps hidden though the patient is named (the
    owner's ruling Q2 of 12-08 reads no device's serials as codes): it is said in the run's last block apart from the
    record numbers a twin always makes up, with the way back
    in plain words and no file to open (the coordinator's item 1 of 12-09) -- move the twin's folder aside and run
    the line the run's end prints to start again, typing its name and `code` at the list -- and that way works as
    printed: the line says no file of the first twin has left this computer (`--replace-description`), so this
    computer's record makes the changed summary at once (lane FIX-C, the physician review of 40f, second review, item
    13), and the twin reads the column as codes.

    MUTANT: the columns Enter declared never noted (`session.records_at_enter` left empty) -- the last block calls
    them record numbers a twin always makes up, with no way back.
    """
    table, _patients = _wards(tmp_path / "dev", "device_key", [f"{10 + serial}" for serial in range(26)])
    result, said, _keyboard = flow._twin(table, {})
    assert result.verdict in (results.NO_MISS, results.MISSED), (result.verdict, result.refusal)
    last = said[said.rindex("MADE-UP COLUMNS:"):].split("\n")
    kept = [line for line in last if line.startswith("  Kept hidden as ID numbers by your answer at the list")]
    assert len(kept) == 1, last
    assert "device_key" in kept[0], kept
    assert "the line at the end of this run that starts again asks every question again" in kept[0]
    assert "questions file" not in kept[0] and "--" not in kept[0].replace(" -- ", " "), kept
    assert not [line for line in last if line.startswith("  ID numbers") and "device_key" in line]
    # ...and the way back: the folder moved aside, the line the end prints to start again run as printed (lane FIX-C,
    # the physician review of 40f, second review, item 13: the twin run again bare was refused by this computer's
    # record after its first questions), `device_key code` typed at the list and once more where it is asked again.
    lines = said.split("\n")
    start = [place for place in range(len(lines)) if lines[place].startswith("TO START AGAIN")]
    assert start, said[-2500:]
    taught = lines[start[0] + 1].strip()
    assert taught.startswith("synthtwin twin ") and taught.endswith("--replace-description"), taught
    folder = table.parent / "visits-synthtwin"
    folder.rename(table.parent / "visits-synthtwin-first")
    # ...split as the shell it was printed for splits it: on Windows its bare path keeps the backslashes that a POSIX
    # reading takes as escapes (CI run 48770468852, release 40f: "There is no file at C:\UsersrunneradminAppData...").
    import keyboard_answers_measures as measures

    screen: "list[tuple[str, str]]" = []
    again = cli.run(measures.shell_words(taught)[1:], screen=screen,
                    ask=_Again({"LOOK LIKE ID NUMBERS": "1, device_key code"}, folder, "device_key code"))
    assert again.verdict in (results.NO_MISS, results.MISSED), "".join(text for _s, text in screen)[-3000:]
    roles = _roles(_described(table))
    assert roles["device_key"] != taxonomy.ROLE_IDENTIFIER, roles
    assert _settings_named(_described(table)) == ["patient_nbr"]


# The ID list's second asking of a name that says a device, an account or a record (the coordinator's item 2 of 12-09).
_ASKED_AGAIN = "Type the same again only if its values are codes or a measurement"


class _Again(flow._Planned):
    """The planned keyboard, answering the ID list's second asking with ``again`` each time it is put (lane ASKFIX)."""

    def __init__(self, plan: "dict[str, str]", folder: pathlib.Path, again: str) -> None:
        super().__init__(plan, folder)
        self.again = again
        self.seen = 0

    def __getitem__(self, place):  # type: ignore[no-untyped-def]
        if isinstance(place, int):
            session = cli._current()
            shown = ""
            if session is not None and isinstance(session.screen, list):
                shown = "".join(text for _stream, text in session.screen)
            if shown.count(_ASKED_AGAIN) > self.seen:
                self.seen = shown.count(_ASKED_AGAIN)
                return self.again
        return super().__getitem__(place)


@pytest.mark.parametrize(("again", "written"), [("device_key hide", 0), ("device_key code", 26)])
def test_code_typed_for_a_column_named_as_a_device_is_asked_once_more(
    tmp_path: pathlib.Path, again: str, written: int
) -> None:
    """The coordinator's item 2 of 12-09 (the serial risk): `device_key code` typed at the ID list would write into
    the twin every serial 11 or more patients share, so it is asked once more, in plain words; `device_key hide` typed
    there keeps the column hidden (no serial written; Enter did until the owner's ruling of 2026-12-14), and the same
    line again stands (all 26 written: the person's own answer, as `2` at release 40e's question about the same column
    was).

    MUTANT: no second asking (`_identifying_word` reading no word) -- the case typing hide there writes all 26.
    """
    serials = [f"{10 + serial}" for serial in range(26)]
    table, _patients = _wards(tmp_path / "dev", "device_key", serials)
    keyboard = _Again({"LOOK LIKE ID NUMBERS": "1, device_key code"}, table.parent / "visits-synthtwin", again)
    screen: "list[tuple[str, str]]" = []
    result = cli.run(["twin", f"{table}"], screen=screen, ask=keyboard)
    said = "".join(text for _s, text in screen)
    assert result.verdict in (results.NO_MISS, results.MISSED), said[-2000:]
    assert keyboard.seen == 1 and "its name says 'device'" in said, said[-3000:]
    with open(table.parent / "visits-synthtwin" / "visits-twin.csv", encoding="utf-8", newline="") as handle:
        twin = list(csv.reader(handle))
    at = twin[0].index("device_key")
    assert len({row[at] for row in twin[1:]} & set(serials)) == written
    # ...and a bare key's name (`unit_id`) is asked nothing more: its code typed stands at once.
    assert cli._identifying_word("unit_id") == "" and cli._identifying_word("device_key") == "device"


def test_the_second_asking_says_what_any_word_of_the_list_names() -> None:
    """The release review of 40f, item 32: the ID list's second asking is put for any word `_identifying_word` reads --
    a household's, a plan's, a date's, a county code's as well as a device's -- but its sentence said every such name
    was named "as a device's serial number, an account or a record number is named". It now names the word and says
    what such words name under HIPAA's Safe Harbor rule, for every word of the list; the answer's floor and its
    unit are FIX-A's.

    MUTANT: the old sentence (device, account or record for every word) -- red on every name.
    """
    for name, word in (("household_id", "household"), ("plan_code", "plan"), ("visit_date", "date"),
                       ("fips_code", "fips"), ("account_no", "account"), ("device_key", "device")):
        assert cli._identifying_word(name) == word, name
        said = cli._asked_once_more_said(name, word)
        assert f"'{name}': its name says '{word}'" in said, said
        assert "as a device's serial number, an account or a record number is named" not in said, said
        assert "Safe Harbor rule" in said and "a place smaller than a state" in said and "a date" in said, said
        assert _ASKED_AGAIN in said and f"type {name} hide to keep it hidden" in said, said
        assert "Enter" not in said, said
        assert "11 or more rows share" in said, said


def test_the_check_takes_a_key_named_column_answered_codes_as_codes(tmp_path: pathlib.Path) -> None:
    """Lane PUBDATA's D15: the careful user answered the admission and discharge columns -- named `*_id`, a short list
    of codes -- "codes", the description published their codes, and `synthtwin check`'s C4 read each by its name as an
    identifier and counted its twin cells, the published codes, as copies: the twin could never leave the computer.
    The check reads the questions file's answers now, as it reads them for a column named as a place: C4 passes.

    The twin is drawn from the inside record, as on a person's computer (the suite's temporary folders write none,
    and a twin of the description alone writes no code of these columns the check could meet).

    MUTANT: `twin_checks._named_only_as_a_key` returning False -- C4 fails on the code columns again.
    """
    import dataclasses

    from synthtwin import inside

    shipped = inside.default_places

    def places() -> inside.Places:
        return dataclasses.replace(shipped(), temporary=())

    table, _patients = _encounters(tmp_path / "codes")
    plan = {"LOOK LIKE ID NUMBERS": "1, admission_kind_id code discharge_disposition_id code admission_source_id code"}
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(inside, "default_places", places)
        result, said, _keyboard = flow._twin(table, plan)
    assert result.verdict in (results.NO_MISS, results.MISSED), said[-3000:]
    roles = _roles(_described(table))
    for name in ("admission_kind_id", "discharge_disposition_id", "admission_source_id"):
        assert roles[name] != taxonomy.ROLE_IDENTIFIER, (name, roles)
    screen: "list[tuple[str, str]]" = []
    cli.run(["check", f"{table}"], screen=screen)
    shown = "".join(text for _stream, text in screen)
    verdicts = [line.strip() for line in shown.split("\n") if line.strip().endswith(":") is False and " C4:" in line]
    assert verdicts and verdicts[0].startswith(("PASS", "n/a")), (verdicts, shown[-2500:])


def _encounters_with_codes(folder: pathlib.Path, rows: int = 2400) -> pathlib.Path:
    """The encounters extract with a diagnosis code a row, 300 codes written as a letter, two figures, a point and a
    figure (`J45.2`), each on about eight rows: a second column the person question is put to."""
    draw = random.Random(31)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "encounters.csv"
    patients = _keys(rows, 1.4, 37)
    codes = [f"{chr(65 + code % 20)}{10 + code % 89:02d}.{code % 10}" for code in range(300)]
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["encounter_id", "patient_nbr", "dx_code", "origin_group", "time_in_hospital"])
        for place in range(rows):
            writer.writerow([
                f"{3000000 + place * 17}",
                patients[place],
                draw.choice(codes),
                draw.choices(("Caucasian", "AfricanAmerican", "Hispanic", "Other"), (75, 19, 4, 2))[0],
                f"{draw.randint(1, 14)}",
            ])
    return path


def test_enter_keeps_a_second_person_column_hidden_once_the_patient_is_named(tmp_path: pathlib.Path) -> None:
    """The coordinator's ruling Q5 of 12-07: once the patient is named, the answer at another column's person question
    that keeps it hidden ("another ID number of the patient's", typed since the owner's ruling of 2026-12-14; Enter's
    before) makes that column a record number -- held, never published, joining nobody -- instead of leaving the
    question open, which keeps every relation and each patient's rows off. The patient's question is put first.

    MUTANT: the record-number answer taken out (`named_now` empty) -- the diagnosis column's question stays open and
    the description names no patient layer's question as answered.
    """
    table = _encounters_with_codes(tmp_path / "dx")
    result, said, keyboard = flow._twin(table, {})
    assert result.verdict in (results.NO_MISS, results.MISSED), said[-3000:]
    heads = [head for head in keyboard.heads if head.startswith("Column ")]
    assert heads[:2] == ["Column 1 of 2: 'patient_nbr'", "Column 2 of 2: 'dx_code'"], heads
    assert "'patient_nbr' is already named as the patient, so this column is not the patient" in " ".join(said.split())
    assert "another ID number of the patient's -- of one stay, order or test -- or you are not sure" in " ".join(
        said.split()
    )
    document = _described(table)
    assert _settings_named(document) == ["patient_nbr"]
    assert _roles(document)["dx_code"] == taxonomy.ROLE_IDENTIFIER
    settings = document["settings"]
    assert isinstance(settings, dict) and "dx_code" in settings["forced_identifiers"]
    last = flow._section(said, "BEFORE ANYTHING IS WRITTEN")
    assert "kept hidden as an ID number of one stay, order or test, as you answered at its question" in " ".join(
        last.split()
    )


def test_the_subject_prompt_asks_once_more_where_every_row_would_be_its_own_person() -> None:
    """Lane PUBDATA's user (c) typed `encounter_id` at "WHO IS EACH ROW ABOUT?": every row became a person of its own
    and the patients' repeated stays were no longer tied. Typed so beside a column whose name says the patient and
    whose values repeat, the prompt says what it would do and asks once more; the patient column's name typed takes
    it (Enter did until the owner's ruling of 2026-12-14), the same name typed again keeps it. The patient column is
    the one the prompt names beside its question, of the owner's floor of people (`people_by_name`; lane FIX-A, the
    outside review I40F's item 7: tests/test_review_40f.py).

    MUTANT: `cli._stays_unlinked_by` returning '' -- nothing said, `encounter_id` taken.
    """
    counts = {
        "encounter_id": (2400, 2400), "patient_nbr": (1700, 2400), "subject_key": (300, 2400), "origin_group": (4, 2400),
    }
    record = results.Asked(asking.BETWEEN_COLUMNS, 1, "", "", asking.ROWS_PER_PERSON, "", "")
    for typed, taken in (
        (["encounter_id", "patient_nbr"], "patient_nbr"), (["encounter_id", "encounter_id"], "encounter_id"),
        # ...another column typed at the second asking is taken as typed (the final review's item 7)
        (["encounter_id", "subject_key"], "subject_key"),
    ):
        screen: "list[tuple[str, str]]" = []
        session = cli._Session(screen, typed)
        session.held_counts = dict(counts)
        session.subject_columns = ("encounter_id", "patient_nbr", "subject_key")
        session.people_by_name = {"patient_nbr": 1700}
        cli._OPEN.sessions += [session]
        try:
            given = cli._put_the_subject_prompt(record, 1, 1)
        finally:
            del cli._OPEN.sessions[len(cli._OPEN.sessions) - 1]
        said = "".join(text for _stream, text in screen)
        assert given == [(record, taken)], (typed, given)
        assert "'encounter_id' is different on every row" in said and "a patient's repeated stays would not" in said


def test_a_person_different_on_every_row_beside_a_repeating_patient_column_is_said_plainly(
    tmp_path: pathlib.Path,
) -> None:
    """`--person encounter_id` typed on the encounters extract: the run said each row was counted as one person and
    which column repeats (lane EZ-a), and says now, in plain words, that a patient's repeated rows are not linked in
    the twin (lane PUBDATA's user (c)).

    MUTANT: `cli._UNLINKED_SAID` emptied -- the consequence not said.
    """
    table, _patients = _encounters(tmp_path / "rows")
    screen: "list[tuple[str, str]]" = []
    result = cli.run(["twin", f"{table}", "--person", "encounter_id"], screen=screen)
    said = " ".join("".join(text for _stream, text in screen).split())
    assert result.verdict in (results.NO_MISS, results.MISSED), said[-3000:]
    assert "You said encounter_id names the people. Its values are different on every row" in said
    assert "so the twin links none of a patient's repeated rows: visits per patient, readmissions of one patient" in said
    # ...naming the repeating columns to try, patient_nbr among them, in place of the one typed (ruling Q1 takes no
    # patient here: the three code columns' person questions stay open).
    assert "patient_nbr and admission_kind_id and discharge_disposition_id and admission_source_id repeat" in said
    # ...in plain words: the same command, the one column in place of the other (lane FIX-C).
    # ...and the line the end prints that makes the twin again with it as the patient (lane FIX-C).
    assert "the line at the end of this run makes the twin again with patient_nbr as the patient in place of encounter_id" in said
    assert "TO MAKE THE TWIN AGAIN WITH patient_nbr AS THE PATIENT, in place of encounter_id" in said


def test_a_terminal_is_shown_the_private_record_being_built(
    tmp_path: pathlib.Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Lane PUBDATA's D19: the careful user's run on the public diabetes table fitted the private record for 2 h 46
    min while the screen showed only "... writing the files". At a terminal (its counters switched on, as
    `cli._counting_switched_on` switches them there), the stage is said before the fit and the column reached is
    counted on one line written over in place; a captured run still shows nothing of it.

    MUTANT: `progress.fitted` printing nothing -- no count while the record is fitted.
    """
    import dataclasses

    from synthtwin import inside, progress

    shipped = inside.default_places

    def places() -> inside.Places:
        return dataclasses.replace(shipped(), temporary=())

    table = _questionnaires(tmp_path / "progress")
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(inside, "default_places", places)
        patch.setattr(cli, "_counting_switched_on", progress.switch_on)
        result = cli.run(["profile", f"{table}", "--person", "patient_key"], screen=[])
    assert result.verdict in (results.NO_MISS, results.MISSED)
    shown = capsys.readouterr().err
    # ...one name for it, the private model (lane FIX-C, the physician review of 40f, second review, item 11).
    assert "building the private model of your table, which keeps how its columns go together on this computer" in shown
    assert "\r  ... building the private model of your table: column 1 of " in shown
    progress.switch_off()


def test_a_total_read_on_part_of_its_rows_is_no_total(tmp_path: pathlib.Path) -> None:
    """The final review's item 1: the first 400 rows of `value` equal `part_one` plus `part_two`, the parts blank on
    every other row, where `value` holds device numbers: read on its complete rows alone, the whole column was
    published as a total. Every present total must equal the sum of its items now; the same table with every row a
    sum is still a total.

    MUTANT: the present totals' count dropped from `_a_total_of_its_neighbours`'s condition -- the devices pass.
    """
    from synthtwin import profile, reading

    folder = tmp_path / "partial"
    folder.mkdir()
    draw = random.Random(71)
    for name, partial in (("partial.csv", True), ("whole.csv", False)):
        path = folder / name
        with open(path, "w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle, lineterminator="\n")
            writer.writerow(["part_one", "part_two", "value"])
            for row in range(2000):
                if row < 400 or not partial:
                    one, two = draw.randint(0, 3), draw.randint(0, 3)
                    writer.writerow([f"{one}", f"{two}", f"{one + two}"])
                else:
                    writer.writerow(["", "", f"{draw.choice((60, 200, 300, 400, 500))}"])
        table = reading.read_table(f"{path}")
        assert profile._a_total_of_its_neighbours(table, 2) is not partial, name


def test_the_people_floor_of_a_candidate_counts_its_rows_with_no_key_as_the_table_floor_does() -> None:
    """The final review's item 2: 999 keys beside rows naming nobody are 1,000 people to the table floor
    (`taxonomy.people_counted`: every row naming nobody one person more), so they are 1,000 to the candidate's floor
    too, and the candidate counts the other columns in its people.

    MUTANT: the rows naming nobody left out of `profile._reaches_the_people_floor`.
    """
    from synthtwin import profile

    cells = [f"K{key}" for key in range(999)] * 20 + [""] * 20
    assert profile._reaches_the_people_floor(cells, 1000)
    assert not profile._reaches_the_people_floor(cells[: 999 * 20], 1000)
    assert not profile._reaches_the_floor(cells, 1000)


def test_a_patient_key_split_across_three_columns_is_read_together(tmp_path: pathlib.Path) -> None:
    """The final review's item 3: 1,200 patients' keys split across three columns, 400 in each and blank elsewhere --
    no two of them hold 1,000 people -- read together count every other column in their people, so an outcome five
    patients hold on their 100 rows is never published. Item 10: the three are read in one pass.

    MUTANT: `profile._tuples_named` counting nothing AND `profile._could_be_the_person` returning False -- the
    outcome is published. Each part's 400 values are more than a short list of codes, so each could be the person of
    a table under the floor and counts the others on its own too, and the three are read together twice, as a split
    key's parts and as a composite key (lane FIX-A); the reading together alone is red in tests/test_review_40f.py's
    three small parts (the second release review's item 17).
    """
    from synthtwin import parsing as floor

    draw = random.Random(79)
    folder = tmp_path / "split"
    folder.mkdir()
    path = folder / "visits.csv"
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["key_a", "key_b", "key_c", "outcome", "score"])
        for patient in range(1200):
            for _visit in range(20):
                keys = ["", "", ""]
                keys[patient % 3] = f"P{100000 + patient}"
                rare = patient < 5
                writer.writerow([*keys, "relapse" if rare else draw.choice(("well", "ill")), f"{draw.randint(0, 9)}"])
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(floor, "TABLE_ROW_FLOOR", 20000)
        patch.setattr(floor, "TABLE_PEOPLE_FLOOR", 1000)
        screen: "list[tuple[str, str]]" = []
        cli.run(["profile", f"{path}"], screen=screen)
    document = json.loads((folder / "visits-profile.json").read_text(encoding="utf-8"))
    blocks = {block["name"]: block for block in document["columns"]}
    published = json.dumps(blocks["outcome"])
    assert "relapse" not in published, blocks["outcome"]["role"]


def test_a_typed_person_stands_over_the_patient_by_its_name(tmp_path: pathlib.Path) -> None:
    """The final review's item 8: with `--person unit_ref` typed, the column whose name says the patient is not taken
    as the patient by Enter; once a person is named it is one more record of the person, kept hidden as a record
    number (the coordinator's ruling Q5).

    MUTANT: the typed person's precedence taken out of `_put_the_questions_on_screen` -- Enter announces
    `patient_nbr` as the patient beside the person typed.
    """
    draw = random.Random(83)
    folder = tmp_path / "typed"
    folder.mkdir()
    path = folder / "visits.csv"
    patients = _keys(2400, 1.4, 41)
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["unit_ref", "patient_nbr", "origin_group", "time_in_hospital"])
        for row in range(2400):
            writer.writerow([f"U{1000 + row % 300}", patients[row], draw.choice(("A", "B", "C")), f"{draw.randint(1, 9)}"])
    keyboard = flow._Planned({}, folder / "visits-synthtwin")
    screen: "list[tuple[str, str]]" = []
    result = cli.run(["twin", f"{path}", "--person", "unit_ref"], screen=screen, ask=keyboard)
    said = "".join(text for _stream, text in screen)
    assert result.verdict in (results.NO_MISS, results.MISSED), said[-3000:]
    assert "Enter (the default) = this is the patient" not in said
    document = _described(path)
    assert _settings_named(document) == ["unit_ref"]
    assert _roles(document)["patient_nbr"] == taxonomy.ROLE_IDENTIFIER


def test_the_end_of_input_at_a_second_asking_ends_the_round() -> None:
    """The final review's item 9: the end of input at the patient column's second asking, or at the ages', was read
    as Enter -- the patient taken, the ages kept -- and the round went on. It ends the round now, as at any prompt.

    MUTANT: `_a_person_released_again` reading the end of input as Enter.
    """
    question = asking.Question(
        "patient_nbr", taxonomy.ROLE_COUNT, asking.BECAUSE_REPEATS_AND_MANY, "keys", [], asking.ANSWER_KEEP
    )
    for helper, given in ((lambda: cli._a_person_released_again(question, asking.ANSWER_KEEP), None),
                          (lambda: cli._an_age_released_again(["age"]), None)):
        screen: "list[tuple[str, str]]" = []
        session = cli._Session(screen, [])
        cli._OPEN.sessions += [session]
        try:
            assert helper() is given
        finally:
            del cli._OPEN.sessions[len(cli._OPEN.sessions) - 1]


def test_the_check_frees_only_a_short_list_of_codes_answered_about_this_very_table(tmp_path: pathlib.Path) -> None:
    """The final review's item 5: a key-named column answered `code` is freed from C4 only where the questions file is
    bound to this very file (its size and fingerprint) and the real column is a short list; a file bound to another
    file frees nothing, and a number a row stays an identifier.

    MUTANT: the binding not compared in `twin_checks.place_names_answered` -- another file's answers free the
    place-named column.
    """
    from synthtwin import twin_checks

    folder = tmp_path / "bound"
    folder.mkdir()
    real = folder / "encounters.csv"
    real.write_text("visit_key,admission_kind_id,home_county\n1,2,3\n", encoding="utf-8", newline="\n")
    sentence = (
        "synthtwin twin hands these answers back by itself only to the file they were given about: a file of 120 "
        "bytes whose fingerprint is 777, read with the smallest group 11, --missing-value given 0 time(s) and "
        "--keep-value given 0 time(s)."
    )
    document = {
        "table": "encounters.csv",
        "about_your_table": [sentence],
        "asked": [],
        "answered_before": [{"column": column, "your_answer": "code", "answers_you_can_give": [
            {"answer": "keep"}, {"answer": "code"}, {"answer": "identifier"}, {"answer": "measurement"}]}
            for column in ("admission_kind_id", "home_county")],
        "checklist": {"columns": []},
    }
    questions = folder / "encounters-questions.json"
    questions.write_text(json.dumps(document), encoding="utf-8", newline="\n")
    names = ["visit_key", "admission_kind_id", "home_county"]
    assert twin_checks._binding_of(document) == (120, 777)
    # This very file's answers free the key-named codes and the place-named ones alike...
    assert twin_checks.place_names_answered(f"{real}", names, f"{questions}", (120, 777)) == (
        "admission_kind_id", "home_county")
    # ...another file's free nothing, not even the place-named column a file binding nothing frees (lane ZOO-Y)...
    assert twin_checks.place_names_answered(f"{real}", names, f"{questions}", (120, 778)) == ()
    unbound = dict(document, about_your_table=[])
    questions.write_text(json.dumps(unbound), encoding="utf-8", newline="\n")
    assert twin_checks._binding_of(unbound) is None
    assert twin_checks.place_names_answered(f"{real}", names, f"{questions}", (120, 777)) == ("home_county",)
    assert twin_checks._few_valued([f"{row}" for row in range(2400)]) is False
    assert twin_checks._few_valued(["1", "2", "3"] * 800) is True


def test_a_later_round_takes_no_patient_the_person_left_open(tmp_path: pathlib.Path) -> None:
    """Ruling Q1 is for a run nobody answers. The rounds after the files (the path `profile` takes for an entry a
    later description raises, which the suite pins for `profile` at a keyboard) describe the table again with the
    reader set aside while the person is still there: on a table whose only question offering `identifier` is the
    patient's, the patient number they left open with Enter stays open, and only a run with nobody at the keyboard
    takes it by its name.

    MUTANT: `cli._nobody_at_the_keyboard` reading the reader alone -- the later round's description took the patient
    by its name (measured on fd70dde3, where two of lane EZ-a's keyboard cases failed so).
    """
    import keyboard_answers_measures as measures

    assert cli._PROFILE_ONE_ROUND is False, "premise: the suite pins the rounds after the files for `profile`"
    draw = random.Random(61)
    folder = tmp_path / "plain"
    folder.mkdir()
    table = folder / "encounters.csv"
    patients = _keys(2400, 1.4, 43)
    with open(table, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["patient_nbr", "origin_group", "time_in_hospital"])
        for place in range(2400):
            writer.writerow([patients[place], draw.choice(("Caucasian", "AfricanAmerican", "Hispanic", "Other")),
                             f"{draw.randint(1, 14)}"])
    result, screen, _typist = measures.typed_run(["profile", f"{table}"], {"patient_nbr": ""}, person="")
    assert result.verdict == results.NO_MISS, result.refusal
    assert "NOBODY WAS AT THE KEYBOARD" not in screen
    assert json.loads((folder / "encounters-profile.json").read_text(encoding="utf-8"))["settings"]["person_columns"] == []
    said: "list[tuple[str, str]]" = []
    elsewhere = tmp_path / "nobody"
    elsewhere.mkdir()
    nobody = cli.run(["profile", f"{table}", "--out-dir", f"{elsewhere}", "--replace-description"], screen=said)
    assert nobody.verdict == results.NO_MISS, nobody.refusal
    assert "SO THE PATIENT WAS TAKEN BY ITS NAME: 'patient_nbr'" in "".join(text for _stream, text in said)


def test_nobody_takes_no_patient_while_another_column_s_person_question_stays_open(tmp_path: pathlib.Path) -> None:
    """Ruling Q1 takes the patient by its name only where no other column's question about the person stays open:
    K-RU-01's long charting table (its battery's own builder, 3,000 rows) puts that question to `value` too, and with
    the patient taken it was put nowhere again -- the run's last questions are read with the patient named -- so the
    questions file lost it while the column stayed held (K-RU-01 fell from 1.0847 to 0.9967, measured on the final
    head's re-proof). Both questions stay in the file, for a file of answers to answer.

    MUTANT: the other open person question not read in `cli._the_patient_unasked` -- the patient is taken and the
    file asks nothing.
    """
    import reliability_tables

    folder = tmp_path / "charting"
    folder.mkdir()
    path = folder / "charting.csv"
    path.write_text(reliability_tables.text("T3", 3000, 1), encoding="utf-8", newline="\n")
    screen: "list[tuple[str, str]]" = []
    result = cli.run(["profile", f"{path}"], screen=screen, small_tables_refused=False)
    said = "".join(text for _stream, text in screen)
    assert result.verdict == results.NO_MISS, result.refusal
    assert "SO THE PATIENT WAS TAKEN BY ITS NAME" not in said
    document = json.loads((folder / "charting-questions.json").read_text(encoding="utf-8"))
    assert [entry["column"] for entry in document["asked"]] == [reliability_tables.PERSON["T3"], "value"]


def test_nobody_at_the_keyboard_takes_the_patient_where_no_other_person_question_stands(tmp_path: pathlib.Path) -> None:
    """Ruling Q1 of 12-07: with nobody at the keyboard, the one column whose name says the patient, holding the
    floor's people, is taken as the patient by its name where no other column is put a question offering
    `identifier` -- the encounters extract without its encounter number and its three code columns. The screen says
    so, the description names it, and no real patient number reaches the twin; with the encounter number beside it,
    whose question offers `identifier` too, the patient is left to its question.

    MUTANTS: `cli._the_patient_unasked` returning ('', 0) -- no patient, its question left open; the other questions
    offering `identifier` not read there -- the patient taken beside the encounter number.
    """
    draw = random.Random(53)
    folder = tmp_path / "plain"
    folder.mkdir()
    path = folder / "encounters.csv"
    patients = _keys(2400, 1.4, 29)
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["patient_nbr", "origin_group", "time_in_hospital"])
        for place in range(2400):
            writer.writerow([patients[place], draw.choice(("Caucasian", "AfricanAmerican", "Hispanic", "Other")),
                             f"{draw.randint(1, 14)}"])
    screen: "list[tuple[str, str]]" = []
    result = cli.run(["twin", f"{path}"], screen=screen)
    said = "".join(text for _stream, text in screen)
    assert result.verdict in (results.NO_MISS, results.MISSED), said[-3000:]
    assert "NOBODY WAS AT THE KEYBOARD, SO THE PATIENT WAS TAKEN BY ITS NAME: 'patient_nbr'" in said
    # ...in a physician's words: no file to open, no stray word, the way back the run's last block gives (lane FIX-A,
    # the coordinator's item of 12-09).
    notice = " ".join(said[said.index("NOBODY WAS AT THE KEYBOARD"):].split())
    ends = notice.find("that it is not the patient.")
    assert ends > 0, notice[:900]
    notice = notice[:ends]
    assert "questions file" not in notice and "(a how alike" not in notice, notice
    # ...the way back the line at the end of the run that starts again gives, which this computer's record does not
    # refuse partway (lane FIX-C, the physician review of 40f, second review, item 13), and the end prints it.
    assert (
        "(how alike one patient's repeated values are is kept only in part). If it is not the patient, the line at "
        "the end of this run that starts again asks every question again" in notice
    ), notice
    assert "\nTO START AGAIN, every question asked again:" in said, said[-2500:]
    assert _settings_named(_described(path)) == ["patient_nbr"]
    with open(folder / "encounters-synthtwin" / "encounters-twin.csv", encoding="utf-8", newline="") as handle:
        twin = list(csv.reader(handle))
    at = twin[0].index("patient_nbr")
    assert not {row[at] for row in twin[1:]} & set(patients)
    beside = tmp_path / "beside"
    beside.mkdir()
    other = beside / "encounters.csv"
    rows = path.read_text(encoding="utf-8").splitlines()
    other.write_text("\n".join(["encounter_id," + rows[0]] + [f"{3000000 + at * 17}," + line for at, line in enumerate(rows[1:])])
                     + "\n", encoding="utf-8", newline="\n")
    said_beside: "list[tuple[str, str]]" = []
    cli.run(["twin", f"{other}"], screen=said_beside)
    assert "SO THE PATIENT WAS TAKEN BY ITS NAME" not in "".join(text for _stream, text in said_beside)


def test_a_reader_set_aside_is_somebody_at_the_keyboard(monkeypatch: pytest.MonkeyPatch) -> None:
    """Ruling Q1's own reading of who is there: a later round's description inside a keyboard run holds the reader
    aside (`_Session.subject_reader`), and that is somebody at the keyboard; no reader and none set aside is nobody.

    MUTANT: `cli._nobody_at_the_keyboard` reading the reader alone -- a later round's description counted as nobody
    (measured on fd70dde3, where it took the patient the person had left open with Enter).
    """

    class Aside:
        ask = None
        subject_reader = ([], [""])

    class Nobody:
        ask = None
        subject_reader = None

    monkeypatch.setattr(cli, "_current", lambda: Aside())
    assert cli._nobody_at_the_keyboard() is False
    monkeypatch.setattr(cli, "_current", lambda: Nobody())
    assert cli._nobody_at_the_keyboard() is True


def _wards(
    folder: pathlib.Path, column: str, values: "list[str]", rare: str = "", holders: int = 0
) -> "tuple[pathlib.Path, list[str]]":
    """2,400 visits of about 1,700 patients (`_keys`, as `_encounters`), a column named as a key whose value is each
    patient's own -- ``values`` dealt across them in turn, ``rare`` given to the three patients with the most visits
    alone, and where ``holders`` is given only that many patients holding a value, the rest blank -- beside a
    category and a count; and the patients."""
    draw = random.Random(71)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "visits.csv"
    rows = _keys(2400, 1.4, 29)
    visits: "dict[str, int]" = {}
    for key in rows:
        visits[key] = visits[key] + 1 if key in visits else 1
    patients = sorted(visits, key=lambda key: (-visits[key], key))
    own: "dict[str, str]" = {}
    for at, key in enumerate(patients):
        own[key] = rare if rare and at < 3 else values[at % len(values)]
        if holders and at >= holders:
            own[key] = ""
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["patient_nbr", column, "origin_group", "time_in_hospital"])
        for key in rows:
            writer.writerow([key, own[key], draw.choice(("A", "B", "C")), f"{draw.randint(1, 14)}"])
    return path, patients


def test_enter_reads_a_short_list_of_codes_named_as_a_key_pooling_the_codes_few_patients_hold(
    tmp_path: pathlib.Path,
) -> None:
    """The owner's ruling Q2 of 12-08: with the patient named, the list's [1] (Enter's until the owner's ruling of
    2026-12-14, typed now) reads a column named as a key that holds a short list of codes as codes -- each code 11 or more patients hold published as written, the rarer ones pooled and
    never named: `ward_id` of five wards and a sixth three patients alone hold, on their many visits.

    MUTANT: the list's codes for a short list of codes taken out of `_put_the_questions_on_screen` -- `ward_id` stays
    a record number, made up.
    """
    table, _patients = _wards(tmp_path / "wards", "ward_id", ["11", "12", "13", "14", "15"], rare="16")
    result, said, _keyboard = flow._twin(table, {})
    assert result.verdict in (results.NO_MISS, results.MISSED), (result.verdict, result.refusal)
    document = json.loads((table.parent / "visits-synthtwin" / "visits-profile.json").read_text(encoding="utf-8"))
    assert _roles(document)["ward_id"] == taxonomy.ROLE_CATEGORICAL
    block = [one for one in document["columns"] if one["name"] == "ward_id"][0]
    published = sorted(level["label"] for level in block["levels"])
    assert published == ["11", "12", "13", "14", "15"], published
    listed = " ".join(flow._section(said, "COLUMN(S) LOOK LIKE ID NUMBERS").split())
    assert (
        "[1] each column as synthtwin reads it, as its lines above say -- the twin takes each one as read: ward_id "
        "read as codes: its values are a short list of codes"
    ) in listed, listed
    # ...nothing else is kept hidden there, so nothing is said kept hidden.
    assert "kept hidden:" not in listed and "stay hidden:" not in listed, listed


@pytest.mark.parametrize("typed", ["ward_id hide", "ward_id record number"])
def test_record_number_typed_at_the_list_keeps_a_short_list_of_codes_hidden(tmp_path: pathlib.Path, typed: str) -> None:
    """The way the ID numbers' list gives to keep a short list of codes hidden that Enter would read as codes (the
    owner's ruling Q2): `ward_id hide` typed there -- the word the screen offers since the owner's plain-words rule of
    12-08 -- or `ward_id record number`, the word it offered before, the column is held, and no ward is published.

    MUTANT: `hide` taken out of the words the list reads -- the answer the screen invites is refused.
    """
    table, _patients = _wards(tmp_path / "wards", "ward_id", ["11", "12", "13", "14", "15"], rare="16")
    result, said, _keyboard = flow._twin(table, {"LOOK LIKE ID NUMBERS": f"1, {typed}"})
    assert result.verdict in (results.NO_MISS, results.MISSED), (result.verdict, result.refusal)
    assert "Please type" not in flow._section(said, "COLUMN(S) LOOK LIKE ID NUMBERS")
    document = json.loads((table.parent / "visits-synthtwin" / "visits-profile.json").read_text(encoding="utf-8"))
    assert _roles(document)["ward_id"] == taxonomy.ROLE_IDENTIFIER
    # ...and the ward is no person: the patient alone is said to name the people (lane FIX-A, the outside review
    # I40F's item 6; the refusal it caused is tests/test_review_40f.py's, run with the people floor's refusal on).
    assert _settings_named(document) == ["patient_nbr"]
    last = " ".join(flow._section(said, "BEFORE ANYTHING IS WRITTEN").split())
    assert "read as codes at Enter" not in last, last


@pytest.mark.parametrize(
    ("column", "serials", "holders"),
    [
        # A name that says a device (`device` is no bare key word), serials written as short numbers, a code's own
        # shape: each serial shared by some 66 patients, past the floor -- the first outside review's case.
        ("device_key", [f"{10 + serial}" for serial in range(26)], 0),
        # A bare key's name, serials of four to six figures, no short code's shape.
        ("unit_id", [f"{4821 + 7919 * serial}" for serial in range(26)], 0),
        # A bare key's name and a short code's shape, each serial held by four patients alone (the rest blank): the
        # floor holds every one of them.
        ("unit_id", [f"{10 + serial}" for serial in range(26)], 104),
    ],
)
def test_enter_keeps_serials_shared_by_many_patients_hidden(
    tmp_path: pathlib.Path, column: str, serials: "list[str]", holders: int
) -> None:
    """The first outside review's item 2 under the owner's ruling Q2: 26 device serials reused across patients stay
    hidden at Enter. Shared by eleven or more patients each they would pass the floor as codes, so a name that says a
    device, or values no short code's shape, keeps the column a record number; held by fewer than eleven each, Enter
    reads them as codes and the floor holds every one, the column held whole. No serial reaches the description, the
    questions file or the twin's column; and the screen gives no column of the list as an example of `code` (the
    physician's second reading of 12-08: the example `device_key code`, typed, wrote all 26 serials).

    MUTANTS: `taxonomy.key_named_codes` reading no word of the name (the device's 26 serials published) or no value's
    shape (17 of the long serials published); the list's Enter line giving its first column as the example of `code`.
    The floor's case has no one-line mutant: with the first two of its checks taken out (`_levels_many_people_hold`
    and `_described_with_pool`'s count at a floor of 1) no serial is published still (measured 12-08).
    """
    table, _patients = _wards(tmp_path / column, column, serials, holders=holders)
    result, said, _keyboard = flow._twin(table, {})
    assert result.verdict in (results.NO_MISS, results.MISSED), (result.verdict, result.refusal)
    assert f"{column} code" not in said, said[said.find("LOOK LIKE ID NUMBERS"):][:900]
    folder = table.parent / "visits-synthtwin"
    document = json.loads((folder / "visits-profile.json").read_text(encoding="utf-8"))
    role = _roles(document)[column]
    # ...a record number; or, read as codes and every serial held by the floor, the column held whole (whole numbers
    # past 89 as one top category no serial is).
    assert (role == taxonomy.ROLE_IDENTIFIER) if not holders else (role != taxonomy.ROLE_CATEGORICAL), role
    # ...no serial a text of the description or the questions file (a count is a number, never one of them), nor a
    # cell of the twin's column.
    with open(folder / "visits-twin.csv", encoding="utf-8", newline="") as handle:
        twin = list(csv.reader(handle))
    at = twin[0].index(column)
    questions = json.loads((folder / "visits-questions.json").read_text(encoding="utf-8"))
    written = set(_texts(document)) | set(_texts(questions)) | {row[at] for row in twin[1:]}
    assert not written & set(serials)


def _texts(value: object) -> "list[str]":
    """Every text a JSON value holds, keys and values, at any depth."""
    if isinstance(value, str):
        return [value]
    found: "list[str]" = []
    if isinstance(value, dict):
        for key in value:
            found += [f"{key}"] + _texts(value[key])
    elif isinstance(value, list):
        for one in value:
            found += _texts(one)
    return found


def _diagnoses(folder: pathlib.Path, column: str, codes: "list[str]", rare: str) -> pathlib.Path:
    """2,400 visits of about 300 patients (`_keys`), a diagnosis a visit dealt from ``codes`` and ``rare`` on every visit
    of the three patients with the most visits alone, beside a category; nothing typed."""
    draw = random.Random(73)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "visits.csv"
    rows = _keys(2400, 8.0, 83)
    visits: "dict[str, int]" = {}
    for key in rows:
        visits[key] = visits[key] + 1 if key in visits else 1
    few = sorted(visits, key=lambda key: (-visits[key], key))[:3]
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["patient_nbr", column, "origin_group"])
        for key in rows:
            code = rare if key in few else draw.choice(codes)
            writer.writerow([key, code, draw.choice(("A", "B", "C"))])
    return path


def test_a_list_of_diagnosis_codes_is_read_as_codes_unasked_pooling_the_codes_few_patients_hold(
    tmp_path: pathlib.Path,
) -> None:
    """The owner's ruling Q3 (b) of 12-08: with nobody at the keyboard, a column every kept value of which has ICD-9's
    shape -- `428`, `250.01`, `V57`, `E888`, `38` -- is read as codes with nothing asked; the code three patients alone
    hold on their many visits is pooled and never named.

    MUTANT: `levels_read_as_diagnosis_codes` taken out of the description's pool -- the column held whole, made up.
    """
    codes = ["428", "250.01", "V57", "E888", "38", "414.01", "786.05", "427.31"]
    table = _diagnoses(tmp_path / "diag", "diag_1", codes, rare="996.81")
    screen: "list[tuple[str, str]]" = []
    result = cli.run(["profile", f"{table}"], screen=screen)
    assert result.verdict == results.NO_MISS, result.refusal
    document = json.loads((table.parent / "visits-profile.json").read_text(encoding="utf-8"))
    assert _roles(document)["diag_1"] == taxonomy.ROLE_CATEGORICAL
    block = [one for one in document["columns"] if one["name"] == "diag_1"][0]
    published = sorted(level["label"] for level in block["levels"])
    assert "996.81" not in published and len(published) == len(codes), published
    # ...and nothing looser: the column typed a record number stays one.
    other = _diagnoses(tmp_path / "typed", "diag_1", codes, rare="996.82")
    result = cli.run(["profile", f"{other}", "--person", "patient_nbr", "--identifier", "diag_1"], screen=[])
    assert result.verdict == results.NO_MISS, result.refusal
    held = json.loads((other.parent / "visits-profile.json").read_text(encoding="utf-8"))
    assert _roles(held)["diag_1"] == taxonomy.ROLE_IDENTIFIER


def test_three_figures_alone_are_no_diagnosis_codes_unasked(tmp_path: pathlib.Path) -> None:
    """Nothing looser than the owner's ruling Q3 (b): whole numbers of three figures alone are the first figures of a
    ZIP code as often as a diagnosis, so such a column with a value few patients hold keeps its hold and its question;
    and a name that says a record holds a column of diagnosis codes too.

    MUTANT: the point or `V`/`E` code `levels_read_as_diagnosis_codes` asks of one kept value taken out -- the
    three-figure column published unasked.
    """
    table = _diagnoses(tmp_path / "three", "region_three", ["523", "524", "525", "526", "527"], rare="528")
    result = cli.run(["profile", f"{table}"], screen=[])
    assert result.verdict == results.NO_MISS, result.refusal
    document = json.loads((table.parent / "visits-profile.json").read_text(encoding="utf-8"))
    assert _roles(document)["region_three"] == taxonomy.ROLE_IDENTIFIER
    assert taxonomy.levels_read_as_diagnosis_codes("diag_1", ["428", "250.01", "v57"])
    # ...whole numbers alone, kept beside rarer codes that make the column no count, are none either.
    assert not taxonomy.levels_read_as_diagnosis_codes("diag_4", ["428", "250", "38"])
    assert not taxonomy.levels_read_as_diagnosis_codes("record_dx", ["428", "250.01", "v57"])
    assert not taxonomy.levels_read_as_diagnosis_codes("dx", ["j45.2", "250.01"])
    assert taxonomy.key_named_codes("admission_kind_id", ["1", "2", "8"])
    assert not taxonomy.key_named_codes("device_key", ["1", "2", "8"])
    assert not taxonomy.key_named_codes("unit_id", ["sn48210000"])
