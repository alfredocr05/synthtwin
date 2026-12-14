"""Gate file of lane STATREV-2: a plain list of codes keeps its common value beside an ID-number question left open.

THE OWNER'S RULING OF 2026-12-11, verbatim: "the twin should keep the common no value and show the count of 7
patients!" On the public diabetes table (101,766 stays of 71,518 patients) a drug column held 'No' on 101,753 stays
and one other value on 13 stays of 9 patients. Enter at the ID-number question left the encounter number's question
open, and rule U (c) -- nothing a question offering `identifier` withholds is released while one is open -- held the
whole column: the twin made every value up and its 'No' was lost. Typed `--identifier` for the encounter number, the
same table kept 'No' and pooled the rest (plan P4-D453).

THE RULE. An ID-number question left open (Enter at a keyboard, a blank in the questions file, nobody there) counts as
answered `identifier` for that pool alone (`cli._pools_wait`, `profile.build_document(pools_released=...)`): its
column is held as record numbers and counted as a subject, so the pool's kept levels are held by the floor's people in
that column too, and no answer to it could widen what the pool publishes. What the pool publishes is what it
published on the command line: the kept levels with their counts and the count held back; never the held value,
never a patient. The question about who the rows are still holds the pool while it is open, and so does any other
rule U (c) hold.

Each test is red on its mutant, named in its docstring. Every table is invented here, at run time; nothing is
committed. The keyboard cases lower the owner's two table floors for this file alone, as tests/test_askfix_round.py
does.
"""

from __future__ import annotations

import csv
import json
import pathlib
import random

import pytest

import test_levels_few_people_hold as pl
import test_q_flow_one_round as flow
import test_uxrev1_screens as ux
from synthtwin import asking, cli, parsing, results, taxonomy


# -- the description: `pools_released` ------------------------------------------------------------------------------


def _drug_table(holders: int, patients: int = 300, rows_each: int = 4) -> "dict[str, list[str]]":
    """Patients of `rows_each` rows: 'No' on every row, but 'Steady' on every row of the first `holders` patients --
    a value on four rows a holder, so ten holders are forty rows and still fewer than eleven people."""
    person: "list[str]" = []
    cells: "list[str]" = []
    for who in range(patients):
        for _row in range(rows_each):
            person += [f"{100000 + who}"]
            cells += ["Steady" if who < holders else "No"]
    return {"patient_key": person, "drug_col": cells}


def _described(columns: "dict[str, list[str]]", subjects: "list[str] | None" = None, floor: int = 0,
               **more: object) -> "dict[str, object]":
    settings = taxonomy.Settings() if not floor else taxonomy.Settings(small_cell_floor=floor)
    return pl.profile.build_document(  # type: ignore[no-any-return]
        pl._pool_table(columns), settings, ["patient_key"], subjects=subjects or ["patient_key"], **more  # type: ignore[arg-type]
    )


def _labels(block: "dict[str, object]") -> "list[str]":
    levels = block["levels"]
    assert isinstance(levels, list)
    return sorted(f"{entry['label']}" for entry in levels)


def test_a_plain_list_of_codes_pools_beside_an_open_id_number_question() -> None:
    """With rule U (c) holding (`rare_values_released` False) and the pool released, 'No' is kept with its count, the
    other value is counted together and never named, and the count held back is published.

    MUTANT: `pools_released` read as `rare_values_released` (the pool waits as before): the column is held whole."""
    columns = _drug_table(5)
    held = pl._block_of(_described(columns, rare_values_released=False), "drug_col")
    assert held["role"] == taxonomy.ROLE_IDENTIFIER and "levels" not in held
    document = _described(columns, rare_values_released=False, pools_released=True)
    block = pl._block_of(document, "drug_col")
    assert block["role"] != taxonomy.ROLE_IDENTIFIER, block
    assert _labels(block) == ["no"]
    assert [entry["count"] for entry in block["levels"]] == [295 * 4]  # type: ignore[union-attr]
    assert block["suppressed_levels"] == 1 and block["suppressed_rows"] == 5 * 4
    said = json.dumps(document).lower()
    assert "steady" not in said
    # ...and nothing names the patients who hold it: no key of theirs in the document.
    assert not [who for who in range(5) if f"{100000 + who}" in said]


def test_none_describes_as_before() -> None:
    """`pools_released` None follows `rare_values_released`, byte for byte, both ways.

    MUTANT: None read as True (every pool released whatever is open): the first comparison fails."""
    columns = _drug_table(5)
    for released in (False, True):
        assert _described(columns, rare_values_released=released) == _described(
            columns, rare_values_released=released, pools_released=None
        )
    assert pl._block_of(_described(columns, rare_values_released=False), "drug_col")["role"] == taxonomy.ROLE_IDENTIFIER
    assert _labels(pl._block_of(_described(columns, rare_values_released=True), "drug_col")) == ["no"]


@pytest.mark.parametrize(("holders", "pooled"), [(10, True), (11, False)])
def test_the_floor_of_eleven_people_stands(holders: int, pooled: bool) -> None:
    """Ten patients on forty rows: pooled and never named; eleven patients: kept, with its count.

    MUTANT: the pool's floor read in rows (`_levels_many_people_hold` given no subject): ten patients' forty rows
    clear eleven, and 'Steady' is published."""
    block = pl._block_of(_described(_drug_table(holders), rare_values_released=False, pools_released=True), "drug_col")
    assert ("steady" not in _labels(block)) is pooled
    assert ("Steady" not in json.dumps(block)) is pooled
    if pooled:
        assert block["suppressed_rows"] == holders * 4


def test_a_smallest_group_set_higher_pools_more() -> None:
    """`--smallest-group 20`: a value 15 patients hold is pooled as one 10 hold is at 11 (the floor in force, never a
    fixed eleven). MUTANT: the floor read as `parsing.DEFAULT_SMALL_CELL_FLOOR`."""
    block = pl._block_of(
        _described(_drug_table(15), floor=20, rare_values_released=False, pools_released=True), "drug_col"
    )
    assert _labels(block) == ["no"] and block["suppressed_rows"] == 15 * 4


def test_the_pool_is_counted_in_the_open_columns_people_too() -> None:
    """The open question's column stands among the subjects, so a value twelve patients hold but only six of its keys
    is pooled: what the open column could still turn out to be never widens the pool.

    MUTANT: the open column left out of the subjects (the patient alone): 'Steady' is kept."""
    columns = _drug_table(12)
    columns["visit_key"] = [f"{900000 + int(key) // 2}" for key in columns["patient_key"]]
    alone = pl._block_of(_described(columns, rare_values_released=False, pools_released=True), "drug_col")
    assert "steady" in _labels(alone)
    both = pl._block_of(
        _described(columns, ["patient_key", "visit_key"], rare_values_released=False, pools_released=True), "drug_col"
    )
    assert _labels(both) == ["no"] and "Steady" not in json.dumps(both)


# -- the command: `cli._pools_wait` ---------------------------------------------------------------------------------


def _question(name: str, reason: str, identifier: bool = True) -> asking.Question:
    answers = [asking.ANSWER_KEEP, asking.ANSWER_CODE] + ([asking.ANSWER_IDENTIFIER] if identifier else [])
    return asking.Question(name, taxonomy.ROLE_IDENTIFIER, reason, "",
                           [asking.Choice(answer, answer, answer) for answer in answers], "")


ID_NUMBER = asking.BECAUSE_EACH_ON_ONE_ROW
PERSON = asking.BECAUSE_REPEATS_AND_MANY


def test_an_open_id_number_question_on_a_held_column_lets_the_pool_go() -> None:
    """Enter at the encounter number's question: held, counted as a subject, nothing else open -- the pool goes.

    MUTANT: `_pools_wait` answering as rule U (c) does (any open question offering `identifier`): True here."""
    assert cli._pools_wait([_question("encounter_id", ID_NUMBER)], ("encounter_id",), [], []) is False
    # ...and a question that offers no `identifier` (the age question) holds nothing.
    assert cli._pools_wait(
        [_question("encounter_id", ID_NUMBER), _question("age", "ages", identifier=False)], ("encounter_id",), [], []
    ) is False
    # ...and nothing open at all.
    assert cli._pools_wait([], (), [], []) is False


def test_the_pool_still_waits_on_the_person_question_and_on_a_column_no_subject() -> None:
    """The person question open (a candidate, or a column it holds), an ID-number question put to a column that is not
    held (so no subject), a column held for a blank under `identifier` with no question open: each still holds the pool.

    MUTANT: `_pools_wait` returning False whatever is open: each line below fails."""
    assert cli._pools_wait([_question("patient_nbr", PERSON)], (), ["patient_nbr"], []) is True
    assert cli._pools_wait([_question("patient_nbr", PERSON)], ("patient_nbr",), [], []) is True
    assert cli._pools_wait([_question("encounter_id", ID_NUMBER)], (), [], []) is True
    assert cli._pools_wait([], ("old_key",), [], []) is True
    assert cli._pools_wait(
        [_question("encounter_id", ID_NUMBER), _question("patient_nbr", PERSON)], ("encounter_id", "patient_nbr"), [], []
    ) is True
    # ...a question on a column declared is answered.
    assert cli._pools_wait([_question("encounter_id", ID_NUMBER)], (), [], ["encounter_id"]) is False


# -- through the command and at the keyboard ------------------------------------------------------------------------

ROW_FLOOR = 1000
PEOPLE_FLOOR = 100


@pytest.fixture()
def _small_floors(monkeypatch: pytest.MonkeyPatch) -> None:
    """The table floor at 1,000 rows and 100 people, for this file's small tables only."""
    monkeypatch.setattr(parsing, "TABLE_ROW_FLOOR", ROW_FLOOR)
    monkeypatch.setattr(parsing, "TABLE_PEOPLE_FLOOR", PEOPLE_FLOOR)


def _stays(folder: pathlib.Path) -> "tuple[pathlib.Path, set[str]]":
    """Hospital stays shaped as the public diabetes table, small: an encounter number a row, `patient_nbr` of one to
    four stays, a count, and a drug column 'No' on every stay but 13 stays of 9 patients, which hold 'Steady'."""
    draw = random.Random(41)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "stays.csv"
    keys: "list[str]" = []
    for who in range(1500):
        keys += [f"{700135 + 1777 * who}"] * (4 if who < 9 else 1 + draw.choice((0, 0, 0, 1)))
    # The first 9 patients' four stays each come first: 'Steady' on the first stay of all 9 and the second of 4.
    steady = {who * 4 for who in range(9)} | {who * 4 + 1 for who in range(4)}
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["encounter_id", "patient_nbr", "time_in_hospital", "drug_col"])
        for place, key in enumerate(keys):
            writer.writerow([f"{3000000 + place * 17}", key, f"{draw.randint(1, 14)}",
                             "Steady" if place in steady else "No"])
    return path, set(keys)


def _block(table: pathlib.Path, name: str, folder: "pathlib.Path | None" = None) -> "dict[str, object]":
    where = folder if folder is not None else table.parent / f"{table.stem}-synthtwin"
    document = json.loads((where / f"{table.stem}-profile.json").read_text(encoding="utf-8"))
    for block in document["columns"]:
        if block["name"] == name:
            assert isinstance(block, dict)
            return block
    raise AssertionError(name)


@pytest.mark.usefixtures("_small_floors")
def test_enter_at_every_prompt_keeps_the_common_value_and_pools_the_rare_one(tmp_path: pathlib.Path) -> None:
    """`synthtwin twin` at a keyboard, Enter at every prompt: the patient is taken by its name, the encounter number
    is kept hidden at its list -- answered `identifier` there since the owner's ruling of 2026-12-14 -- and the drug
    column keeps 'No' with its count and pools 'Steady' (9 patients, 13 stays) as one value held back -- written
    nowhere, on no screen, in no file; the twin writes 'No' on most stays.

    MUTANT: Enter's `identifier` at the list taken out (`cli._put_the_questions_on_screen`'s at once and
    `cli._ids_taken_at_enter`'s) and `cli._pools_wait` returning True whatever is open (the rules as before): the drug
    column is held whole, every value made up. The encounter number's question no longer stands open here, so
    `cli._pools_wait`'s mutant alone is red on the two cases below, not on this one."""
    table, patients = _stays(tmp_path / "enc")
    result, said, _keyboard = flow._twin(table, {})
    assert result.verdict in (results.NO_MISS, results.MISSED), said[-3000:]
    # ...the encounter number answered `identifier` by the list's [1], typed, the patient being named (the owner's
    # rulings of 2026-12-14; Enter's answer until the second of them).
    assert (
        "Kept hidden as ID numbers by your answer at the list of ID numbers, the patient being known (no other "
        "column is hidden because of them): encounter_id."
    ) in " ".join(said.split())
    block = _block(table, "drug_col")
    assert block["role"] != taxonomy.ROLE_IDENTIFIER, block
    assert _labels(block) == ["no"] and block["suppressed_levels"] == 1
    folder = table.parent / "stays-synthtwin"
    written = said + "".join(
        (folder / name).read_text(encoding="utf-8")
        for name in ("stays-profile.json", "stays-profile.txt", "stays-questions.json", "stays-twin.csv")
    )
    # (`Steady` as the table writes it, or folded as a description label: the product's own sentences hold the word
    # in lower case elsewhere, "one steady number of columns".)
    assert "Steady" not in written and '"steady"' not in written
    numbers = {token for token in written.replace(",", " ").replace('"', " ").split() if token.isdigit()}
    assert numbers & patients == set()
    twin = flow._column(folder / "stays-twin.csv", "drug_col")
    assert twin.count("No") >= len(twin) - 40, sorted(set(twin))


@pytest.mark.usefixtures("_small_floors")
def test_release_40g_s_own_drug_column_keeps_its_no_at_enter(tmp_path: pathlib.Path) -> None:
    """Release 40g's own case of the owner's question ("Why is glipizide-metformin showing up as hidden? I made no
    option on that."), `drug_c` of tests/test_uxrev1_screens.py: one value on 15 stays of 3 patients beside `No`, three
    laboratory codes kept hidden by Enter at the ID-number list. Enter at every prompt now keeps `No` and pools the
    rare value, and the last screen lists the column nowhere as hidden.

    MUTANT: `cli._pools_wait` returning True whatever is open: the last screen, read off the description made while
    the laboratory codes' questions were still open, says the drug column hidden."""
    table = ux._visits(tmp_path / "owner")
    result, said, _keyboard = flow._twin(table, {})
    assert result.verdict in (results.NO_MISS, results.MISSED), said[-3000:]
    block = _block(table, "drug_c")
    assert _labels(block) == ["no"] and block["suppressed_levels"] == 1, block
    last = " ".join(flow._section(said, "BEFORE ANYTHING IS WRITTEN").split())
    assert "drug_c not asked, because" not in last, last


@pytest.mark.usefixtures("_small_floors")
def test_the_person_named_and_the_encounter_left_open_pools_unattended(tmp_path: pathlib.Path) -> None:
    """`synthtwin profile --person patient_nbr`, nobody at the keyboard: the encounter number's question stays open
    (the predecessor's trigger, isolated) and the drug column is pooled as at the keyboard.

    MUTANT: `cli._pools_wait` returning True whatever is open: the drug column is held whole."""
    table, _patients = _stays(tmp_path / "file")
    out = tmp_path / "out"
    out.mkdir()
    code = cli.main(["profile", f"{table}", "--person", "patient_nbr", "--out-dir", f"{out}"],
                    small_tables_refused=True)
    assert code in (0, 3)
    block = _block(table, "drug_col", out)
    assert _labels(block) == ["no"] and block["suppressed_levels"] == 1
    assert "Steady" not in (out / "stays-profile.txt").read_text(encoding="utf-8")


@pytest.mark.usefixtures("_small_floors")
def test_the_summary_counts_a_pool_published_once_a_patient_in_patients(tmp_path: pathlib.Path) -> None:
    """The owner's ruling asked for "the count of 7 patients": a column the description publishes fixed per patient
    (its grain's class `patient_fixed`) is counted over each patient's first row, so the summary says how many
    PATIENTS its held-back value covers -- the 9 whose first stays hold it -- never a count of rows (landing 40h). A
    column counted by row keeps its rows (tests/test_p1r7f2_disclosure_is_true.py).

    MUTANT: `summary._published_once_a_patient` returning nothing (every block's line in rows): "covering 9 rows"."""
    table, _patients = _stays(tmp_path / "file")
    out = tmp_path / "out"
    out.mkdir()
    code = cli.main(["profile", f"{table}", "--person", "patient_nbr", "--out-dir", f"{out}"],
                    small_tables_refused=True)
    assert code in (0, 3)
    document = json.loads((out / "stays-profile.json").read_text(encoding="utf-8"))
    classes = {entry["column"]: entry["class"] for entry in document["relationships"]["grain"]["classes"]}
    assert classes["drug_col"] == "patient_fixed", classes
    block = _block(table, "drug_col", out)
    summary = (out / "stays-profile.txt").read_text(encoding="utf-8")
    assert block["suppressed_rows"] == 9, block
    assert "values left out because too few patients share them: 1 (covering 9 patients)" in summary, summary
    assert "(covering 9 rows)" not in summary


@pytest.mark.usefixtures("_small_floors")
def test_the_pool_is_counted_in_the_open_person_question_while_nobody_has_said_who_the_rows_are(
    tmp_path: pathlib.Path,
) -> None:
    """`synthtwin profile` with no person named and nobody at the keyboard: the person question is open, and SINCE LANE
    FIXB1 the drug column is pooled counted in that open column's people too (`profile._pooled_unasked`, round 2 of the
    public-data trials: no answer the run puts could pool it, and it was made up whole): 'No' kept with its count,
    'Steady', nine patients', counted together and never named. Until lane FIXB1 the pool waited and the column was
    held whole.

    MUTANT: `profile._pooled_unasked` False (the wait as before): the drug column is held whole."""
    table, _patients = _stays(tmp_path / "open")
    out = tmp_path / "out"
    out.mkdir()
    assert cli.main(["profile", f"{table}", "--out-dir", f"{out}"], small_tables_refused=True) in (0, 3)
    block = _block(table, "drug_col", out)
    assert block["role"] != taxonomy.ROLE_IDENTIFIER, block
    assert _labels(block) == ["no"]
    assert "Steady" not in json.dumps(block) and "steady" not in json.dumps(block)
