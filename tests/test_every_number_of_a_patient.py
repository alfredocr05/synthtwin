"""EVERY NUMBER OF A PATIENT NAMES THE PATIENT, IN THE DESCRIPTION TOO (plan P4-D772, part 8; version 0.1.1).

THE DEFECT, in version 0.1.0 as well. Where a table holds two numbers of the patient, the description counts who holds a
value under each number by itself, and a row without the one number was the ONE unknown patient there, even where the
other number names the patient. Two record systems in one table, 1,200 patients each under its own number: the wards and
the codes of each system, some 300 patients a ward, looked held by one person, so they were published nowhere and the twin
wrote made-up strings for them; and each column of numbers looked filled by one person, so it was described as empty and
its twin held it on 11 rows of 12,000. With one number on every row and the second on half of the patients, the labels of
the other half were pooled. The private record and the last check already knew better (plan P4-D770).

THE RULE. Where the joined columns are all named as the patient's, a row belongs to whoever ANY of them names on it, and
only a row that none names is the unknown patient's. What fewer than eleven JOINED people hold stays published nowhere. Beside
a column of another name, which may number the stays, a column's keys are merged alone, as before.

Every table is invented here at run time; nothing is committed.
"""

from __future__ import annotations

import collections
import contextlib
import json
import pathlib
import random
import typing

import pytest

import reliability_battery as battery
import reliability_tables as tables
import test_few_rows_a_patient as few
import test_levels_few_people_hold as pl
from synthtwin import asking, inside, installation, parsing, profile, taxonomy

BOTH = ("patient_id", "empi")
FIRST, SECOND = ("north", "south", "east", "west"), ("burns", "eye", "short stay", "day unit")
RARE = "hyperbaric chamber"
Columns = typing.Dict[str, typing.List[str]]


@pytest.fixture()
def small(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(parsing, "TABLE_PEOPLE_FLOOR", 100)


def _numbered(kind: str, who: int, visit: int, half: int) -> "tuple[str, str]":
    """The two numbers of a patient on one visit. chain: both change at every other visit, in turn, so that only the rows of
    both make them one patient."""
    first, second = f"P{100000 + who}", f"E{500000 + who}"
    if kind == "halves":
        return (first, "") if who < half else ("", second)
    if kind == "part":
        return first, second if who < half else ""
    if kind == "chain":
        return f"P{100000 + 10 * who + visit // 2}", f"E{500000 + 10 * who + (visit + 1) // 2}"
    if kind == "halves in chain":
        # ...each system's own number changes at every other visit, and the other's stands on the rows between and joins them
        own, between = f"{100000 + 10 * who + visit // 2}", f"{100000 + 10 * who + (visit + 1) // 2}" if 0 < visit < 5 else ""
        return (f"P{own}", between and f"E{between}") if who < half else (between and f"P{between}", f"E{own}")
    return first, second


def _visits(kind: str, people: int = 480, visits: int = 6, holders: int = 0) -> Columns:
    """Two systems of ``people`` / 2 patients, each with wards of its own; ``holders`` patients, taken from both systems in
    turn, were once in the place `RARE`. kind `one`: the same patients under one number."""
    draw, half = random.Random(8), people // 2
    out: Columns = {name: [] for name in (("patient_id",) if kind == "one" else BOTH)}
    out.update({"ward": [], "place": []})
    rare = {at // 2 if at % 2 else people - 1 - at // 2 for at in range(holders)}
    for who in range(people):
        for visit in range(visits):
            numbers = _numbered(kind, who, visit, half)
            for name, cell in zip(out, (*(numbers[:1] if kind == "one" else numbers), draw.choice(FIRST if who < half else SECOND),
                                        RARE if who in rare and visit < 3 else draw.choice(("clinic", "home")))):
                out[name] += [cell]
    return out


def _described(columns: Columns) -> "dict[str, typing.Any]":
    persons = [name for name in BOTH if name in columns]
    return typing.cast("dict[str, typing.Any]", profile.build_document(
        pl._pool_table(columns), taxonomy.Settings(small_cell_floor=11, person_columns=tuple(sorted(persons))), persons,
        subjects=persons, top_code=True, harbor_year=taxonomy.SAFE_HARBOR_REFERENCE_YEAR))


def _block(document: "dict[str, typing.Any]", name: str) -> "dict[str, typing.Any]":
    return next(block for block in document["columns"] if block["name"] == name)


# -- what the description publishes -----------------------------------------------------------------------------------


@pytest.mark.parametrize("kind", ["halves", "part"])
def test_the_wards_of_each_system_are_published(small: None, kind: str) -> None:
    """MUTANT: the row without a number the unknown patient's, whoever the other number names."""
    two, one = _described(_visits(kind)), _described(_visits("one"))
    assert {level["label"] for level in _block(two, "ward")["levels"]} == {*FIRST, *SECOND}
    assert _block(two, "ward") == {**_block(one, "ward"), "position": _block(two, "ward")["position"]}
    for name in BOTH:
        rows = sum(map(bool, _visits(kind)[name]))
        assert (_block(two, name)["n_present"], _block(two, name)["role"]) == (rows, taxonomy.ROLE_IDENTIFIER), name


@pytest.mark.parametrize("kind", ["one", "both", "halves", "part", "chain", "halves in chain"])
def test_what_ten_joined_patients_hold_is_published_nowhere(small: None, kind: str) -> None:
    """Ten patients, 30 rows: nowhere, whatever numbers they have, where in a chain they have thirty; eleven: published.
    MUTANT: each number named by the row counted without the joining."""
    for holders in (10, 11):
        said = json.dumps(_described(_visits(kind, holders=holders)))
        assert (RARE in said) is (holders == 11), holders


def test_an_unknown_patient_is_still_one_patient(small: None) -> None:
    """Rows that no number names are one patient's together: thirty of them on a place do not publish it."""
    columns = _visits("halves")
    for row in range(30):
        for name, cell in (("patient_id", ""), ("empi", ""), ("ward", FIRST[0]), ("place", RARE)):
            columns[name] += [cell]
    assert RARE not in json.dumps(_described(columns))


@pytest.mark.parametrize("registered", [260, 60])
def test_a_stays_number_answered_as_the_patients_widens_nothing(small: None, registered: int) -> None:
    """The stay's number names no patient whom the patient's own number leaves out: thirteen stays of ONE patient nobody
    registered are one patient's, whether the patient's number stands on two patients in three or on so few that it does not
    put the stay's aside (`asking.patients_columns`). MUTANTS: any answered column names a patient; any named column among
    the joined ones."""
    draw = random.Random(4)
    columns: Columns = {"visit_id": [], "patient_id": [], "place": []}
    for who in range(400):
        for visit in range(13):
            for name, cell in (("visit_id", f"V{700000 + 13 * who + visit}"),
                               ("patient_id", f"P{100000 + who}" if who < registered else ""),
                               ("place", RARE if who == 399 else draw.choice(("clinic", "home")))):
                columns[name] += [cell, cell]
    persons = ("patient_id", "visit_id")
    table = pl._pool_table(columns)
    settings = taxonomy.Settings(small_cell_floor=11, person_columns=persons)
    assert len(asking.patients_columns(list(persons), [profile.subject_keys(columns[name]) for name in persons])) == 1 + (registered < 100)
    for name in persons:
        keys = profile.keys_of_one_person(table, name, settings) or profile.subject_keys(columns[name])
        assert [bool(key) for key in keys] == [bool(cell) for cell in columns[name]], name
    said = profile.build_document(table, settings, list(persons), subjects=list(persons), top_code=True,
                                  harbor_year=taxonomy.SAFE_HARBOR_REFERENCE_YEAR)
    assert RARE not in json.dumps(said)


# -- who is whose, on tables put together at random ------------------------------------------------------------------


@pytest.mark.parametrize("seed", range(60))
def test_each_of_a_patients_columns_counts_the_people_the_record_and_the_check_count(seed: int, monkeypatch: pytest.MonkeyPatch) -> None:
    """One to three numbers, stays, whole groups of patients left out of one of them, blanks, chains and numbers typed for two
    patients. Where the joined columns are all named as the patient's, every one of them says the check's people, row by
    row; where one is not, a column only merges, as before."""
    monkeypatch.setattr(parsing, "TABLE_PEOPLE_FLOOR", 30)
    draw = random.Random(1000 + seed)
    names = draw.sample(("visit_id", "patient_id", "empi", "person_no", "chart_no", "record_key"), draw.randrange(1, 4))
    many = draw.randrange(40, 90)
    out_of = {name: draw.choice((0.0, 0.0, 0.3, 0.5)) for name in names}
    blank, wrong = ({name: draw.choice(shares) for name in names} for shares in ((0.0, 0.0, 0.03, 0.4), (0.0, 0.0, 0.01)))
    split = {name: draw.choice((1, 1, 2, 5)) for name in names}
    columns: Columns = {name: [] for name in names}
    for who in range(many):
        without = {name: draw.random() < out_of[name] for name in names}
        for row in range(draw.randrange(1, 14)):
            for name in names:
                owner = draw.randrange(many) if draw.random() < wrong[name] else who
                number = f"{1000 + owner * 20 + row // split[name] if split[name] > 1 else 9000 + owner}"
                columns[name] += [draw.choice(("", "NA")) if without[name] or draw.random() < blank[name] else number]
    keyed = [profile.subject_keys(columns[name]) for name in names]
    held = asking.patients_columns(names, keyed)
    settings = taxonomy.Settings(person_columns=tuple(sorted(names)))
    table = pl._pool_table({**columns, "note": ["x"] * len(columns[names[0]])})
    beside = dict(asking.people_of([(name, columns[name]) for name in names], settings))
    if not held:
        return
    people = asking.people_joined(names, keyed, held)
    nobody = len(keyed[0])
    named = all(asking.numbers_a_patient(names[at]) for at in held)
    for at in range(len(names)):
        keys = profile.keys_of_one_person(table, names[at], settings) or keyed[at]
        assert keys == beside[names[at]], names[at]
        if at not in held or (len(held) == 1 and not named):
            assert keys == keyed[at], names[at]
            continue
        if named and len(held) > 1:
            assert len(set(zip(keys, people))) == len(set(keys)) == len(set(people)), names[at]
            assert all((key == "") is (who == nobody) for key, who in zip(keys, people)), names[at]
        else:
            assert [bool(key) for key in keys] == [bool(key) for key in keyed[at]] and len(set(keys)) <= len(set(keyed[at]))


def test_a_table_with_one_number_is_never_asked_to_join(small: None, monkeypatch: pytest.MonkeyPatch) -> None:
    """Its description is the one it had, byte for byte: nothing of this rule is reached."""
    before = _described(_visits("one"))

    def refuse(*_given: object, **_named: object) -> "list[str] | None":
        raise AssertionError("a table of one number was joined")

    monkeypatch.setattr(asking, "one_key_a_person", refuse)
    monkeypatch.setattr(asking, "joined_people", refuse)
    assert _described(_visits("one")) == before


# -- the whole way, through the commands ------------------------------------------------------------------------------


def test_the_twin_of_two_systems_keeps_both_numbers_and_every_ward(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """2,040 patients of ten visits, 1,020 under each number. MUTANT: version 0.1.0, whose twin held each number on 11 rows
    and wrote made-up strings for the wards."""
    columns = _visits("halves", 2040, 10)
    columns["pressure"] = [f"{round(random.Random(row).gauss(120, 15))}" for row in range(len(columns["ward"]))]
    folder = tmp_path / "product"
    places = inside.Places(folder / "installation" / "synthtwin" / "inside", (), (), installation.system_name(), ())
    answered = battery.truthful
    monkeypatch.setattr("synthtwin.cli._INSIDE_RECORD_SHIPPED", True)
    monkeypatch.setattr(inside, "default_places", lambda: places)
    monkeypatch.setitem(tables.FILES, "FEW", "systems.csv")
    monkeypatch.setitem(tables.KNOWS, "FEW", {"pressure": "measurement", "ward": "keep", "place": "keep"})
    monkeypatch.setitem(tables.AGES, "FEW", ())
    monkeypatch.setitem(tables.PERSON, "FEW", "patient_id")
    monkeypatch.setattr(battery, "truthful", lambda table, column, choices, people: (
        "identifier" if column in BOTH and "identifier" in choices else answered(table, column, choices, people)))
    text = few._written(",".join(columns), [list(row) for row in zip(*columns.values())])
    product = battery.make_twins(folder, "FEW", text, (0,), False)
    assert product.twins, product.errors
    twin = few._read(product.twins[0])
    assert collections.Counter(twin["ward"]) == collections.Counter(columns["ward"])
    for name in BOTH:
        rows = [cell for cell in twin[name] if cell]
        assert (len(rows), len(set(rows))) == (10200, 1020), name
        assert not set(rows) & set(columns[name]), name
    with contextlib.ExitStack() as held:
        held.enter_context(battery.installed(folder))
        code, said = battery.command(["check", f"{folder / 'table' / 'systems.csv'}", "--out-dir", f"{folder / 'out'}"], False)
    assert code == 0, said
    report = next((folder / "out").glob("*-twin-checks.txt")).read_text(encoding="utf-8")
    assert "Real table: 20400 rows, 2040 people" in report


def test_the_record_and_the_check_ask_the_same_rule_as_the_description(small: None) -> None:
    """A patient's number on the rows of fewer people than the floor, beside a stay's number that leaves some rows out: thirteen
    stays of a patient without a number are no thirteen people to any of the three."""
    patient: "list[str]" = []
    stay: "list[str]" = []
    for who in range(90):
        for visit in range(40):
            patient += [f"P{who}"]
            stay += [f"S{who}-{visit // 2}" if visit < 4 else ""]
    for number in range(13):
        patient += ["", ""]
        stay += [f"T{number}", f"T{number}"]
    names = ["patient_id", "stay_id"]
    keyed = [patient, stay]
    held = asking.patients_columns(names, keyed)
    assert held == [0, 1]
    assert asking.the_widest(keyed, held) == 0
    whose = asking.people_joined(names, keyed, held)
    assert len(set(whose[-26:])) == 1, "the stays that no patient's number reaches are one unknown person's"
    assert len(set(asking.people_joined(["patient_id", "empi"], keyed, held)[-26:])) == 13
    assert not asking.all_number_a_patient(names) and not asking.all_number_a_patient([])


@pytest.mark.parametrize("name, patients", [
    *[(name, True) for name in ("medical_record_number", "MedicalRecordNo", "med_rec_no", "chart_no", "ChartNumber", "nhs_number",
                                "hospital_number", "hospital_no", "pt_id", "patient_hospital_number")],
    *[(name, False) for name in ("hospital_id", "account_no", "unit_no", "record_no", "record_id", "medical_record", "chart_date",
                                 "chart_review_id", "medical_record_visit_id", "visit_no", "health_plan_id", "prn_no")]])
def test_a_hospitals_own_name_for_its_number_names_the_patient(name: str, patients: bool) -> None:
    """MUTANT: `medical_record_number` a name like another. A hospital, an account and a stay number nobody."""
    assert asking.numbers_a_patient(name) is patients


def test_the_wards_of_the_second_system_are_published_under_the_hospitals_own_name(small: None) -> None:
    """MUTANT: the same."""
    columns = {"medical_record_number" if name == "empi" else name: cells for name, cells in _visits("halves").items()}
    persons = ["patient_id", "medical_record_number"]
    said = profile.build_document(pl._pool_table(columns), taxonomy.Settings(small_cell_floor=11, person_columns=tuple(sorted(persons))),
                                  persons, subjects=persons, top_code=True, harbor_year=taxonomy.SAFE_HARBOR_REFERENCE_YEAR)
    assert {level["label"] for level in _block(said, "ward")["levels"]} == {*FIRST, *SECOND}


def _aged(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, ages: "list[int]",
          numbers: "tuple[str, ...]", beside: "tuple[str, ...]" = (),
          visits: "dict[int, int] | None" = None) -> "tuple[battery.Product, Columns, dict[str, typing.Any]]":
    """Three hundred patients of five rows with these ages, or of as many rows as their age has ``visits``, through the shipped
    commands, every question answered as the person would; the file of the last round is handed back once more, as it is and, without a number ``beside`` the patient's, with the
    words version 0.1.0 kept an answer with, and must leave the same description each time."""
    monkeypatch.setattr(parsing, "TABLE_ROW_FLOOR", 1000)
    monkeypatch.setattr(parsing, "TABLE_PEOPLE_FLOOR", 100)
    draw = random.Random(5)
    columns: Columns = {name: [] for name in (*numbers, *beside, "age", "pressure")}
    for who, age in enumerate(ages):
        own = {"patient_id": f"P{100000 + who}", "empi": f"E{500000 + who}" if who % 2 else "", "age": f"{age}",
               "referral_id": f"R{700000 + who // 3}", "household_id": f"H{700000 + who // 2}"}
        for _visit in range((visits or {}).get(age, 5)):
            for name in columns:
                columns[name] += [own[name] if name in own else f"{draw.randrange(90, 150)}"]
    answered = battery.truthful
    folder = tmp_path / "ages"
    places = inside.Places(folder / "installation" / "synthtwin" / "inside", (), (), installation.system_name(), ())
    monkeypatch.setattr("synthtwin.cli._INSIDE_RECORD_SHIPPED", True)
    monkeypatch.setattr(inside, "default_places", lambda: places)
    monkeypatch.setitem(tables.FILES, "FEW", "ages.csv")
    monkeypatch.setitem(tables.KNOWS, "FEW", {"pressure": "measurement", **{name: "identifier" for name in beside}})
    monkeypatch.setitem(tables.AGES, "FEW", ("age",))
    monkeypatch.setitem(tables.PERSON, "FEW", "patient_id")
    monkeypatch.setattr(battery, "truthful", lambda table, column, choices, people: (
        "identifier" if column in numbers and "identifier" in choices else answered(table, column, choices, people)))
    product = battery.make_twins(folder, "FEW", few._written(",".join(columns), [list(row) for row in zip(*columns.values())]), (0,), False)
    assert product.twins and "age=yes" in product.answered, (product.errors, product.answered)
    described = folder / "out" / "ages-profile.json"
    first, questions = described.read_bytes(), folder / "out" / "ages-questions.json"
    for earlier in (False,) if beside else (False, True):
        if earlier:
            document = json.loads(questions.read_text(encoding="utf-8"))
            for entry in document[asking.ANSWERED_BEFORE]:
                if (entry["column"], entry["your_answer"]) == ("age", "yes"):
                    entry["what_synthtwin_saw"] = asking.ANSWERED_BEFORE_SAW
            questions.write_text(json.dumps(document), encoding="utf-8", newline="\n")
        with battery.installed(folder):
            code, said = battery.command(["profile", str(folder / "table" / "ages.csv"), "--out-dir", str(folder / "out"),
                                          "--answers", str(questions)], False)
        assert code == 0 and described.read_bytes() == first, (earlier, said)
    return product, columns, _block(json.loads(first), "age")


@pytest.mark.parametrize("oldest, holders, twins_oldest", [(88, 14, 88), (88, 8, 87), (95, 14, 87), (95, 30, 90)])
def test_ages_answered_yes_stay_ages_whatever_the_round_counts(
        tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, oldest: int, holders: int, twins_oldest: int) -> None:
    """The first round of questions does not know the patient yet and counts under each number alone. Fourteen patients are 88
    years old and seven of them have the second number, so that round finds the oldest age too few people's, top-codes the column
    and asks whether it holds ages; `yes` is the true answer. The next round counts the joined patients and needs no top code:
    the column is one of ages all the same. It was held as record numbers, its twin wrote made-up numbers for ages, and the last
    check refused it. An age that eight joined patients have, and any past 89, still stands in no twin.
    MUTANT: `yes` keeps a column of ages only in a round that top-codes it."""
    draw = random.Random(5)
    ages = [oldest if who < holders else draw.choice((40, 45, 50, 55)) if who % 3 else 87 if who % 2 else 20 for who in range(300)]
    product, columns, block = _aged(tmp_path, monkeypatch, ages, BOTH)
    twins = [int(cell) for cell in few._read(product.twins[0])["age"]]
    assert block["role"] == "count" and max(twins) == twins_oldest and set(twins) <= {20, 40, 45, 50, 55, 87, 88, 90}
    real = [min(int(cell), 90) for cell in columns["age"]]
    assert abs(sum(twins) - sum(real)) < 2 * len(real), "the ages keep their mean"


@pytest.mark.parametrize("beside", ["referral_id", "household_id"])
def test_ages_answered_yes_stay_ages_beside_a_number_that_is_not_the_patients(
        tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, beside: str) -> None:
    """The first rounds count, too, under a number whose question is still open: two or three patients share a referral or a
    household, so fourteen patients of 88 years stand under too few of those and the question on ages is put. Once the
    person says that the number is not the patient's, no end of the ages needs a top code: the column was then held as record
    numbers, in version 0.1.0 as well."""
    draw = random.Random(5)
    ages = [88 if who < 14 else draw.choice((40, 45, 50, 55)) if who % 3 else 87 if who % 2 else 20 for who in range(300)]
    product, _columns, block = _aged(tmp_path, monkeypatch, ages, ("patient_id",), (beside,))
    twins = [int(cell) for cell in few._read(product.twins[0])["age"]]
    assert block["role"] == "count" and max(twins) == 88 and set(twins) <= {20, 40, 45, 50, 55, 87, 88}


@pytest.mark.parametrize("numbers", [("patient_id",), BOTH])
def test_a_yes_to_another_question_of_an_age_column_holds_it_as_it_said(
        tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, numbers: "tuple[str, ...]") -> None:
    """Few different ages with a wide gap among them are asked about as few numbers with a wide gap, and `yes` to THAT question
    says `no value of this column is published, and the twin writes made-up values`: so it is, in every round, though the column is
    named as an age and none of its ages needs a top code. MUTANT: any `yes` keeps a column named as an age."""
    draw = random.Random(5)
    ages = [draw.choice((1, 2, 3, 4, 5, 77)) for _who in range(300)]
    product, _columns, block = _aged(tmp_path, monkeypatch, ages, numbers)
    assert block["role"] == "identifier"
    assert not {"1", "2", "3", "4", "5", "77"} & set(few._read(product.twins[0])["age"])


def test_a_kept_yes_says_which_question_it_answered() -> None:
    """The file of the next round says which question a kept `yes` answered, so the round after reads it as it was given; one
    kept by an earlier version says neither, and is read as saying neither."""
    given = asking.Given(columns=("age", "score"), safe_harbor_yes=("age", "score"), ages_said=("age",))
    for _round in range(3):
        kept = asking.answered_before(given)
        assert [entry["what_synthtwin_saw"] for entry in kept] == [asking.SAFE_HARBOR_AGES_KEPT_SAW, asking.SAFE_HARBOR_YES_KEPT_SAW]
        read = asking.answers_in({"asked": [], "checklist": {"columns": []}, asking.ANSWERED_BEFORE: kept}, "q.json")
        assert set(read.safe_harbor_yes) == {"age", "score"} and read.ages_said == ("age",) and read.ages_unsaid == ()
        given = asking.Given(columns=("age", "score"), safe_harbor_yes=read.safe_harbor_yes, ages_said=read.ages_said)
    for entry in kept:
        entry["what_synthtwin_saw"] = asking.ANSWERED_BEFORE_SAW
    read = asking.answers_in({"asked": [], "checklist": {"columns": []}, asking.ANSWERED_BEFORE: kept}, "q.json")
    assert read.ages_said == () and set(read.ages_unsaid) == {"age", "score"}
