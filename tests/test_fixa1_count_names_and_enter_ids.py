"""Ages under every count word read with their values, and Enter at an ID-number question taken as `identifier` (lane FIX-A1; the owner's rulings of 2026-12-14).

RULING 1. Lane ZIPAGE-1 read a name opening with `n` with its values (the
owner's ruling B of 2026-12-12), and every other count word -- `num_`,
`number_`, `no_`, `nbr_` -- kept lane ASKFIX's reading, a count, which no
age is: a column of real ages named `num_adm` was neither top-coded nor
asked about, and its twin drawn from the inside record wrote every real age
past 89 (release 40j's stated limit). The owner ruled on 2026-12-14 that
such names get the same check as `n_` (`taxonomy.named_as_a_count_alone`
in `taxonomy.named_as_a_measurement_of`): a people's ages are top-coded at
90 and asked about, a count stays a count, and a count whose numbers do
read as a people's ages is capped until its age question is answered `no`.

RULING 2. At the one round's list of ID numbers, Enter left an ID-number
question open: the column was held as record numbers, as it is when
declared, but was also counted as a possible patient, so a value of any
other column that few of its numbers hold made that column up too (CMS
SynPUF's claims kept 26 columns made up beside five such questions, the
beneficiary named). Enter now counts as `identifier`
(`cli._ids_taken_at_enter`): with the patient named -- before the list or
at WHO IS EACH ROW ABOUT? after it -- the column is an ID number, held and
joining nobody; with no column named the patient, the question stays open
as before, since an ID number declared then would be counted as the
patients themselves.

Each case names the mutant that turns it red, or says it is a guard that
release 40j passes too. Every table is invented and drawn from its seed
here: the shipped-route cases at the owner's table floor (20,000 rows),
the keyboard's with the two floors lowered by this file alone (as
tests/test_askfix_round.py lowers them).
"""

from __future__ import annotations

import csv
import json
import pathlib
import random

import pytest

import test_q_flow_one_round as flow
import test_zipage1_zip_and_n_readings as zipage
from synthtwin import parsing, results, taxonomy

ROWS = 20_000
COUNT_WORDS = ("n", "num", "number", "no", "nbr", "numb", "nr")


# RULING 1: every count word.
def _bell_count(seed: int) -> "list[str]":
    """A count shaped as the public diabetes table's laboratory tests of a stay: about 3 in 100 stays at 1, the rest
    around 43 with a spread of 20, from 1 to 132 -- numbers that read as a people's ages."""
    draw = random.Random(seed)
    return [
        "1" if draw.random() < 0.03 else f"{max(1, min(132, round(draw.gauss(43.0, 20.0))))}"
        for _row in range(ROWS)
    ]


@pytest.mark.parametrize("word", COUNT_WORDS)
def test_every_count_word_is_read_with_its_values(word: str) -> None:
    """A people's ages under `<word>_adm` are no measurement and stay in the age reach, for every count word; a count
    of visits with a long right tail under `<word>_visits` stays a measurement. Red where a count word other than `n`
    is read by its name alone (release 40j: `num_adm`'s ages a measurement, never top-coded)."""
    ages = zipage._ages("adults", 7)
    name = f"{word}_adm"
    assert taxonomy.named_as_a_count_alone(name), name
    assert not taxonomy.named_as_a_measurement_of(name, ages, False, frozenset({""})), name
    measured = taxonomy.named_as_a_measurement_of(name, ages, False, frozenset({""}))
    assert taxonomy.safe_harbor_reach(ages, False, frozenset({""}), 11, measured=measured) == taxonomy.SAFE_HARBOR_AGES
    visits = zipage._counts("visits", 8)
    assert taxonomy.named_as_a_measurement_of(f"{word}_visits", visits, False, frozenset({""})), word


def test_a_name_saying_a_measurement_or_a_time_keeps_its_reading() -> None:
    """`num_score`, `number_weight` and `nbr_pulse` stay measurements by their other word, whatever their values;
    `num_years` and `no_of_days` are counted as ages are and stay in the age reach by name; `patient_no` is a key.
    A guard release 40j passes too: red where a count word alone decides."""
    ages = zipage._ages("adults", 9)
    for name in ("num_score", "number_weight", "nbr_pulse"):
        assert not taxonomy.named_as_a_count_alone(name), name
        assert taxonomy.named_as_a_measurement_of(name, ages, False, frozenset({""})), name
    for name in ("num_years", "no_of_days", "patient_no"):
        assert not taxonomy.named_as_a_count_alone(name), name
        assert not taxonomy.named_as_a_measurement(name), name


def test_the_diabetes_tables_count_shape_reads_as_ages_and_its_others_do_not() -> None:
    """The shape of the public diabetes table's laboratory tests (`num_lab_procedures`, 1 to 132 around 43) reads as a
    people's ages by its values, so it is capped at 90 until its age question is answered `no` (the stated price,
    measured on the table itself: 427 of 101,766 values); a count piled at nought (outpatient visits) and a short count
    (procedures, 0 to 6) do not. A guard of `taxonomy.ages_by_their_values`, which release 40j passes too: red where
    the bell's shape stops reading as ages unseen, or the piled counts start."""
    assert taxonomy.ages_by_their_values(_bell_count(11), False, frozenset({""}))
    draw = random.Random(12)
    piled = [f"{0 if draw.random() < 0.8 else draw.randint(1, 42)}" for _row in range(ROWS)]
    short = [f"{draw.choice((0, 0, 0, 1, 1, 2, 3, 4, 5, 6))}" for _row in range(ROWS)]
    assert not taxonomy.ages_by_their_values(piled, False, frozenset({""}))
    assert not taxonomy.ages_by_their_values(short, False, frozenset({""}))


def test_the_shipped_route_top_codes_ages_under_every_count_word(tmp_path: pathlib.Path) -> None:
    """With nobody at the keyboard and the inside record written: ages under `num_adm`, `number_dis`, `no_adm` and
    `nbr_adm` are top-coded, no twin cell past 90 (release 40j wrote every real age past 89 there); a count of visits
    under `num_visits` keeps its values past 90; a count shaped like ages under `num_lab_procedures` is capped at 90,
    the stated price. Red where a count word but `n` is read as a count whatever its values."""
    columns = {
        "num_adm": zipage._ages("probe", 121),
        "number_dis": zipage._ages("adults", 122),
        "no_adm": zipage._ages("elderly", 123),
        "nbr_adm": zipage._ages("people", 124),
        "num_visits": zipage._counts("visits", 125),
        "num_lab_procedures": _bell_count(126),
    }
    draw = random.Random(127)
    header = ["pid", "gender"] + list(columns)
    rows = [[f"P{row:06d}", draw.choice(("F", "M"))] + [columns[name][row] for name in columns] for row in range(ROWS)]
    twin = zipage._twin_of(tmp_path / "ages", header, rows)
    for name in ("num_adm", "number_dis", "no_adm", "nbr_adm"):
        assert sum(1 for cell in columns[name] if float(cell) > 90) > 50, name
        assert max(float(cell) for cell in twin[name] if cell) <= 90, name
    assert sum(1 for cell in twin["num_visits"] if cell and float(cell) > 90) > 0
    assert max(float(cell) for cell in twin["num_lab_procedures"] if cell) <= 90


def test_a_count_shaped_like_ages_answered_no_keeps_its_values(tmp_path: pathlib.Path) -> None:
    """The way back the price names: the same count under `num_lab_procedures`, its age question answered `no`, keeps
    its values past 90 in the twin. A guard release 40j passes too, where such a count was never capped."""
    counts = _bell_count(131)
    draw = random.Random(132)
    rows = [[f"P{row:06d}", draw.choice(("F", "M")), counts[row]] for row in range(ROWS)]
    twin = zipage._twin_of(tmp_path / "no", ["pid", "gender", "num_lab_procedures"], rows,
                           {"num_lab_procedures": ["no"]})
    assert sum(1 for cell in twin["num_lab_procedures"] if cell and float(cell) > 90) > 0


# RULING 2: Enter at the list of ID numbers.
@pytest.fixture()
def _small_floors(monkeypatch: pytest.MonkeyPatch) -> None:
    """The table floor at 1,000 rows and 100 people, for this file's keyboard tables only."""
    monkeypatch.setattr(parsing, "TABLE_ROW_FLOOR", 1000)
    monkeypatch.setattr(parsing, "TABLE_PEOPLE_FLOOR", 100)


_CODES = [f"{chr(65 + code % 20)}{10 + code % 89:02d}.{code % 10}" for code in range(60)]


def _claims(folder: pathlib.Path, person: str = "bene_key", rows: int = 2400) -> "tuple[pathlib.Path, dict[str, set[str]]]":
    """Inpatient claims shaped as CMS SynPUF's, small: a beneficiary on about two claims (``person``: `bene_key` of a
    letter and figures, which only the subject question names, or `patient_nbr` of figures, which its name names), a
    claim number of fifteen figures on each row, an attending physician's number of ten figures (120 physicians, 4 in
    10 written with a leading nought), a diagnosis code a claim -- `Z99.8` written by the first physician alone, on
    about twenty claims of twenty patients --, a payment, the days of care, and a deductible of four figures that is no
    ID number (four amounts); and the real values of the ID-number columns."""
    draw = random.Random(41)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "claims.csv"
    if person == "bene_key":
        people = [f"B{70000 + draw.randrange(1500) * 13:07d}" for _row in range(rows)]
    else:
        people = [f"{135 + 1777 * draw.randrange(1500)}" for _row in range(rows)]
    doctors = [
        f"{draw.randrange(10**9):010d}" if draw.random() < 0.4 else f"{draw.randrange(10**9, 10**10)}"
        for _doctor in range(120)
    ]
    real: "dict[str, set[str]]" = {"claim_no": set(), "at_npi": set(), "ddctbl_amt": set()}
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow([person, "claim_no", "at_npi", "dx1", "pmt_amt", "stay_days", "ddctbl_amt"])
        for place in range(rows):
            doctor = draw.randrange(len(doctors))
            row = [
                people[place],
                f"{542192281063886 + place * 37}",
                doctors[doctor],
                "Z99.8" if doctor == 0 else draw.choice(_CODES),
                f"{round(draw.lognormvariate(8.5, 0.6), 2)}",
                f"{draw.randint(1, 14)}",
                f"{draw.choice((1024, 1068, 1100, 1132))}",
            ]
            writer.writerow(row)
            real["claim_no"].add(row[1])
            real["at_npi"].add(row[2])
            real["ddctbl_amt"].add(row[6])
    return path, real


def _outputs(table: pathlib.Path) -> "tuple[dict[str, object], dict[str, object], dict[str, list[str]]]":
    """The description, the questions file and the twin's columns."""
    folder = table.parent / f"{table.stem}-synthtwin"
    document = json.loads((folder / f"{table.stem}-profile.json").read_text(encoding="utf-8"))
    questions = json.loads((folder / f"{table.stem}-questions.json").read_text(encoding="utf-8"))
    with open(folder / f"{table.stem}-twin.csv", encoding="utf-8", newline="") as handle:
        read = list(csv.reader(handle))
    return document, questions, {name: [row[at] for row in read[1:]] for at, name in enumerate(read[0])}


def _roles(document: "dict[str, object]") -> "dict[str, str]":
    blocks = document["columns"]
    assert isinstance(blocks, list)
    return {f"{block['name']}": f"{block['role']}" for block in blocks}


def _answers(questions: "dict[str, object]", section: str) -> "dict[str, str]":
    entries = questions[section] if section in questions else []
    assert isinstance(entries, list)
    return {f"{entry['column']}": f"{entry['your_answer']}" for entry in entries}


def _person_columns(document: "dict[str, object]") -> "list[str]":
    settings = document["settings"]
    assert isinstance(settings, dict) and isinstance(settings["person_columns"], list)
    return [f"{one}" for one in settings["person_columns"]]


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


_IDS = ("claim_no", "at_npi", "ddctbl_amt")


def _twin_on_a_computer(table: pathlib.Path, plan: "dict[str, str]") -> "tuple[results.Result, str]":
    """`synthtwin twin` at the planned keyboard with the inside record written, as on a person's computer (the suite's
    temporary folders write none: `inside.default_places` given no temporary root, as tests/test_askfix_round.py gives
    it): its result and every line it printed."""
    import dataclasses

    from synthtwin import inside

    shipped = inside.default_places

    def places() -> inside.Places:
        return dataclasses.replace(shipped(), temporary=())

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(inside, "default_places", places)
        result, said, _keyboard = flow._twin(table, plan)
    return result, said


@pytest.mark.usefixtures("_small_floors")
def test_enter_at_the_id_list_is_identifier_once_the_round_names_the_patient(tmp_path: pathlib.Path) -> None:
    """The list of ID numbers' [1] -- Enter until the owner's second ruling of 2026-12-14, typed since (lane FIX-C1) --,
    then the beneficiary typed at WHO IS EACH ROW ABOUT?: the claim number, the
    physician's number and the deductible are each answered `identifier` -- held, no value of theirs in the
    description, the questions file or the twin -- and the diagnosis code, which one physician's claims alone hold,
    is no longer made up (release 40j: held whole, counted in the physicians as possible patients; the twin's codes
    all made up). The physicians are not counted as patients. The list says what its [1] does, plainly, and the run's
    last block names the three. The columns whose question's reading publishes keep it (the payment, the days of
    care).

    MUTANTS: `cli._ids_taken_once_named` returning [] (the questions stay open: the diagnosis column made up whole);
    the per-column line keeping its old words; the last screen's line on the ID numbers taken left out."""
    table, real = _claims(tmp_path / "named")
    result, said = _twin_on_a_computer(table, {"WHO IS EACH ROW ABOUT": "bene_key"})
    assert result.verdict in (results.NO_MISS, results.MISSED), said[-3000:]
    listed = flow._section(said, "COLUMN(S) LOOK LIKE ID NUMBERS")
    for name in _IDS:
        block = listed[listed.index(f"  {name}\n"):]
        assert "synthtwin reads it as: an ID number, kept hidden." in block[: block.index("\n\n") if "\n\n" in block else None]
    words = " ".join(listed.split())
    taken = words[words.index("[1] each column as synthtwin reads it, as its lines above say -- the twin takes each one as read:"):]
    taken = taken[: taken.index(" taken as ID numbers, kept hidden")]
    assert all(name in taken for name in _IDS), words
    assert "Once a column is named as the patient (WHO IS EACH ROW ABOUT? asks it), no other column is hidden" in words
    # ...and the last screen, read off the table described with the round's answers (lane FIXB1's last screen; landing
    # 40k), says the three are taken.
    screen = " ".join(flow._section(said, "BEFORE ANYTHING IS WRITTEN").split())
    assert "ID numbers by your answer at their list, the patient being named: claim_no, at_npi, ddctbl_amt" in screen, screen
    document, questions, twin = _outputs(table)
    roles = _roles(document)
    assert roles["dx1"] != taxonomy.ROLE_IDENTIFIER, roles
    for name in _IDS:
        assert roles[name] == taxonomy.ROLE_IDENTIFIER, (name, roles)
    assert roles["pmt_amt"] == taxonomy.ROLE_CONTINUOUS and roles["stay_days"] == taxonomy.ROLE_COUNT, roles
    assert _person_columns(document) == ["bene_key"]
    before = _answers(questions, "answered_before")
    assert {name: before[name] for name in _IDS if name in before} == {name: "identifier" for name in _IDS}, before
    assert not set(_answers(questions, "asked")) & set(_IDS)
    # ...no real value of the three anywhere written (a count is a number, never one of them), nor in their twin.
    written = set(_texts(document)) | set(_texts(questions))
    for name in _IDS:
        assert not written & real[name], name
        assert not set(twin[name]) & real[name], name
    # ...and the twin drawn from the inside record writes the table's own codes, where release 40j's were made up.
    assert sum(1 for cell in twin["dx1"] if cell in _CODES or cell == "Z99.8") >= 0.9 * len(twin["dx1"])
    last = said[said.rindex("MADE-UP COLUMNS:"):]
    kept = [line for line in last.split("\n") if line.startswith("  Kept hidden as ID numbers by your answer at the list")]
    assert len(kept) == 1 and all(name in kept[0] for name in _IDS), last
    assert "dx1" not in last.split("\n")[0] and "Hidden because some of their values" not in last, last


@pytest.mark.usefixtures("_small_floors")
def test_enter_at_the_id_list_leaves_the_question_open_where_no_patient_is_named(tmp_path: pathlib.Path) -> None:
    """What Enter did typed at every prompt (lane FIX-C1: the list's [1], "not sure" at WHO IS EACH ROW ABOUT?), no
    column named the patient: the physician's number and the deductible, whose numbers repeat, stay open as on
    release 40j -- each column held, its question in the file unanswered -- and the table is counted in no column's
    people (a repeating ID number declared here would be counted as the patients: the physicians); the claim number,
    each of whose numbers is on one row, is an ID number as the list's [1] typed says (it joins no rows: lane
    FIX-C1's rule where no patient is named). Every one held, no real value of theirs in the twin. No refusal.

    MUTANT: `cli._ids_taken_once_named` answering `identifier` for every column with no patient named (the
    physician's number counted as the people)."""
    table, real = _claims(tmp_path / "unnamed")
    result, said, _keyboard = flow._twin(table, {})
    assert result.verdict in (results.NO_MISS, results.MISSED), said[-3000:]
    document, questions, twin = _outputs(table)
    roles = _roles(document)
    assert _person_columns(document) == []
    asked = _answers(questions, "asked")
    before = _answers(questions, "answered_before")
    for name in _IDS:
        assert roles[name] == taxonomy.ROLE_IDENTIFIER, (name, roles)
        assert not set(twin[name]) & real[name], name
    assert before.get("claim_no") == "identifier" and "claim_no" not in asked, (asked, before)
    # ...each held, its question answered `not sure` in the file as the list's [1] typed it (lane FIXD1, the owner's
    # ruling of 2026-12-14: every typed answer written beside its question).
    assert asked.get("at_npi") == "not sure" and asked.get("ddctbl_amt") == "not sure", asked
    last = " ".join(said[said.index("MADE-UP COLUMNS"):].split())
    assert "Kept hidden as you answered at the list of ID numbers" in last, last[:1500]


@pytest.mark.usefixtures("_small_floors")
def test_enter_at_the_id_list_is_identifier_at_once_where_the_patient_is_named_before_it(tmp_path: pathlib.Path) -> None:
    """The patient column named at its own question before the list (`patient_nbr`, its name saying the patient: typed
    as the patient since lane FIX-C1, Enter's before): the list's [1] answers each ID-number question `identifier`
    there and then, the list saying so, and the diagnosis code is kept.

    MUTANT: the list's [1] left open while the patient is named, taken only after the round (the last screen lists
    the diagnosis code hidden, read off a description that held it)."""
    table, real = _claims(tmp_path / "first", person="patient_nbr")
    result, said = _twin_on_a_computer(table, {})
    assert result.verdict in (results.NO_MISS, results.MISSED), said[-3000:]
    words = " ".join(flow._section(said, "COLUMN(S) LOOK LIKE ID NUMBERS").split())
    assert "The patient being named, no other column is hidden because of an ID number." in words, words
    # ...taken there, so the description the last screen reads already keeps the diagnosis code.
    screen = flow._section(said, "BEFORE ANYTHING IS WRITTEN")
    assert "      dx1" not in screen and "ID numbers by your answer at their list" not in screen, screen
    document, questions, twin = _outputs(table)
    roles = _roles(document)
    assert _person_columns(document) == ["patient_nbr"]
    assert roles["dx1"] != taxonomy.ROLE_IDENTIFIER, roles
    before = _answers(questions, "answered_before")
    for name in _IDS:
        assert roles[name] == taxonomy.ROLE_IDENTIFIER and before.get(name) == "identifier", (name, roles, before)
        assert not set(twin[name]) & real[name], name
    assert sum(1 for cell in twin["dx1"] if cell in _CODES or cell == "Z99.8") >= 0.9 * len(twin["dx1"])
