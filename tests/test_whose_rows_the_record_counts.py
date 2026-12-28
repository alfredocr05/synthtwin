"""Gate file of plan P4-D764: whose each row is, for the private record and for the last check.

Two ways in which ONE patient passed for many people. Both the stay's number and the patient's answered an identifier,
the stay's column first in the table: the record counted in stays, and the words one patient had typed at thirteen stays
stood in the twin. And rows without a patient's number: each counted as a person of its own, so one unknown patient on
twenty-six rows passed for twenty-six. Every table is invented here, at run time.
"""

from __future__ import annotations

import pathlib
import random
import types
import typing

import pytest

import reliability_battery as battery
import test_few_rows_a_patient as few
import test_levels_few_people_hold as pl
from synthtwin import cli, inside_relations, parsing, twin_checks

PATIENTS = 1200
HIS = "Chest tube Ottoline Whitfield"
KINDS = ("Peripheral line", "Urinary drain", "Chest tube", "Central line", "Gastric tube", "Arterial line", "Wound drain",
         "Tracheal tube")


def _stays(patient: str = "patient_id", clinician: bool = False, unknown: bool = False) -> "dict[str, list[str]]":
    """1,200 patients of two stays of two rows, and one more of thirteen stays; `unknown` leaves this one's number out."""
    draw = random.Random("whose")
    out: "dict[str, list[str]]" = {"visit_id": [], patient: [], "line": []}
    if clinician:
        out = {"clinician_id": [], **out}
    for who in range(PATIENTS + 1):
        his = who == PATIENTS
        for row in range(26 if his else 4):
            out["visit_id"] += [f"V{500000 + 40 * who + row // 2}"]
            out[patient] += ["" if his and unknown else f"P{100000 + who}"]
            out["line"] += [HIS if his else f"{draw.choices(KINDS, (9, 7, 5, 4, 3, 2, 2, 1))[0]} {draw.choice(('left', 'right', 'middle'))}"]
            if clinician:
                out["clinician_id"] += [f"D{(who + row) % 200:03d}"]
    return out


def _of(columns: "dict[str, list[str]]", *persons: str) -> "tuple[str, typing.Any, list[int] | None]":
    specs = [types.SimpleNamespace(name=name, why_kept=inside_relations.NAMES_THE_PERSON if name in persons else "")
             for name in columns]
    return cli._people_of(pl._pool_table(columns), specs)


def _holders(columns: "dict[str, list[str]]", whose: "list[int] | None") -> int:
    """How many people his words count for."""
    assert whose is not None
    return len({whose[row] for row in range(len(whose)) if columns["line"][row] == HIS})


@pytest.mark.parametrize("patient", ["patient_id", "record_key"])
def test_thirteen_stays_of_one_patient_are_one_person(patient: str) -> None:
    """The stay's column stands first; the patient's is counted in, whatever its name says.
    MUTANT: the first repeating person column taken (0.1.0): his words count for thirteen people."""
    columns = _stays(patient)
    person, persons, whose = _of(columns, "visit_id", patient)
    assert person == patient
    assert len(persons.rows_of) == PATIENTS + 1
    assert _holders(columns, whose) == 1


def test_a_clinicians_column_is_no_patients() -> None:
    """Two hundred clinicians join more rows than the patients do and hold fewer people than the table floor.
    MUTANT: the floor of people not read: the record would be written for two hundred people, or not at all."""
    columns = _stays(clinician=True)
    person, persons, whose = _of(columns, "clinician_id", "visit_id", "patient_id")
    assert (person, len(persons.rows_of), _holders(columns, whose)) == ("patient_id", PATIENTS + 1, 1)


@pytest.mark.parametrize("patient, crossed", [("patient_id", False), ("PAT_ERN", False), ("record_key", True)])
def test_more_clinicians_than_the_floor_hide_no_patient(patient: str, crossed: bool) -> None:
    """One patient seen at thirteen stays by thirteen of 1,100 clinicians: one person, whichever name the column has;
    where no name says the patient's column, everyone met through a clinician is one person, and no word stands.
    MUTANT: counted in the column that joins the most rows (this plan's first form): thirteen people."""
    columns = _stays(patient)
    order = [(17 * row // 2) % 1100 for row in range(len(columns["line"]))]
    columns = {"attending_id": [f"D{10000 + each}" for each in order], **columns}
    person, _persons, whose = _of(columns, "attending_id", "visit_id", patient)
    assert _holders(columns, whose) == 1
    assert whose is not None and (len(set(whose)) == PATIENTS + 1) != crossed
    assert crossed or person == patient
    if not crossed:
        assert twin_checks._widest_person(pl._pool_table(columns), ("attending_id", "visit_id", patient)) == patient


def test_a_second_number_left_out_joins_no_patients() -> None:
    """A hospital's second number, empty for two patients of five, joins the patients to nobody. MUTANT: the empty
    cells of the second number read as one person's: 480 patients are one."""
    columns = _stays()
    columns["empi"] = ["" if int(key[1:]) % 5 < 2 else f"E{key[1:]}" for key in columns["patient_id"]]
    _person, _persons, whose = _of(columns, "patient_id", "empi")
    assert whose is not None and len(set(whose)) == PATIENTS + 1


def test_stays_of_nobody_named_are_one_unknown_person() -> None:
    """Thirteen stays without a patient's number, no name saying the patient's column. MUTANT: a row no patient's
    number reaches counted by its stay: thirteen people."""
    columns = _stays("record_key", unknown=True)
    assert _holders(columns, _of(columns, "visit_id", "record_key")[2]) == 1


def test_rows_without_a_number_count_as_one_person_and_are_dealt_alone() -> None:
    """MUTANT: the floors counting by `inside_relations.persons_of` (0.1.0): twenty-six people."""
    columns = _stays(unknown=True)
    _person, persons, whose = _of(columns, "patient_id")
    assert _holders(columns, whose) == 1
    assert _holders(columns, persons.person) == 26


def test_the_spellings_of_one_key_are_one_person() -> None:
    columns = _stays()
    columns["patient_id"] = [f"{key[0]}-{key[1:]}" if row % 2 else key for row, key in enumerate(columns["patient_id"])]
    assert _holders(columns, _of(columns, "patient_id")[2]) == 1


def test_a_table_of_one_row_a_person_counts_its_unnamed_rows_once() -> None:
    columns = _stays(unknown=True)
    columns["patient_id"] = [f"{key}{row}" if key else "" for row, key in enumerate(columns["patient_id"])]
    person, persons, whose = _of(columns, "patient_id")
    assert (person, persons) == ("", None)
    assert _holders(columns, whose) == 1


def test_no_person_column_leaves_every_row_its_own() -> None:
    assert _of(_stays()) == ("", None, None)


def test_the_last_check_counts_by_the_same_rule() -> None:
    """MUTANT: the fewest different keys taken whatever they are (the first form of P4-D763): the clinicians."""
    columns = _stays(clinician=True)
    assert twin_checks._widest_person(pl._pool_table(columns), ("clinician_id", "visit_id", "patient_id")) == "patient_id"


@pytest.mark.parametrize("persons, people", [(("patient_id", "empi"), 1201), (("patient_id",), 1213), (("patient_id", "ward_key"), 1213)])
def test_the_check_joins_the_numbers_of_one_patient_as_the_writer_does(persons: "tuple[str, ...]", people: int) -> None:
    """One patient under thirteen numbers in one column and one in the other, where the others' second number is mostly left
    out: one person for the check too (plan P4-D767). MUTANT: the check counting by the one column: thirteen people."""
    columns: "dict[str, list[str]]" = {"patient_id": [], "empi": [], "ward_key": []}
    for who in range(PATIENTS + 1):
        for row in range(26 if who == PATIENTS else 20):
            columns["patient_id"] += [f"P{700000 + row // 2}" if who == PATIENTS else f"P{100000 + who}"]
            columns["empi"] += [f"E{who}" if who == PATIENTS or (who % 50 == 0 and row < 2) else ""]
            columns["ward_key"] += [f"W{row % 7}"]
    table = pl._pool_table(columns)
    side, real = twin_checks._walk_real(table, None, "patient_id", 1, persons=persons)
    assert real.people == people and len(set(side.unit[-26:])) == (1 if people == 1201 else 13)
    typed, by_typed = twin_checks._walk_real(table, None, "ward_key", 1, persons=("patient_id", "empi"))
    assert by_typed.people == 7, "a column typed by hand that is no number of the patient joins nobody"
    if people == 1201:
        _name, _dealt, whose = _of(columns, *persons)
        assert whose is not None
        assert len(set(zip(side.unit, whose))) == len(set(whose)) == people


@pytest.mark.parametrize("unknown", [False, True])
def test_his_words_stand_nowhere_in_the_twin(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, unknown: bool) -> None:
    """The whole way through the commands, at the least table synthtwin twins. MUTANT: 0.1.0's count: 26 cells of the
    twin hold his name behind his device in either table."""
    columns = _stays(unknown=unknown)
    turns = parsing.TABLE_ROW_FLOOR // (4 * PATIENTS) + 1
    whole: "dict[str, list[str]]" = {name: [] for name in columns}
    for turn in range(turns):
        for row in range(len(columns["line"])):
            if turn and columns["line"][row] == HIS:
                continue
            for name in columns:
                cell = columns[name][row]
                whole[name] += [f"{cell[0]}{turn}{cell[1:]}" if name != "line" and cell else cell]
    if unknown:
        del whole["visit_id"]
    answered = battery.truthful
    monkeypatch.setattr(battery, "truthful", lambda table, column, *more: (
        "identifier" if column in ("visit_id", "pid") else answered(table, column, *more)))
    header = {name: "pid" if name == "patient_id" else name for name in whole}
    lines = [",".join(header.values())] + [",".join(whole[name][row] for name in whole) for row in range(len(whole["line"]))]
    made = few._made(tmp_path, "whose", "\n".join(lines) + "\n", {"line": "no"})
    assert sorted(made.described["settings"]["person_columns"]) == (["pid"] if unknown else ["pid", "visit_id"])
    assert sum("Whitfield" in cell for cell in made.twin["line"]) == 0
