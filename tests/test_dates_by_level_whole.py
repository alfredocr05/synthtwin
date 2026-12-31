"""The dates of a patient, of a stay and of a row, the whole way through the command (lane DATES, plan P4-D640).

Beside tests/test_dates_by_level.py, which holds the parts: `synthtwin twin` on invented tables, the person named, the
questions answered in their file as a careful person answers them, the private record written and read, every finishing
step run. Held on the twin the command writes: one birth and one death a patient, whatever the order of the columns; one
admission and one discharge a stay, whether the person named the stay or left it a record number; one operation a patient
among its tests; the days between two rows; no row after a death; a number and a yes that the dates decide. And the
other direction: a table the dates' levels do not concern comes out byte for byte as version 0.1.0 writes it, and so does
any table whose private record holds no such zone (the digests below were taken from version 0.1.0 itself).

The tables hold 2,600 to 4,500 rows, the table's floors lowered in place for a quick run. Each test names, in its
docstring, the mutant it is red on.
"""

from __future__ import annotations

import csv
import datetime
import hashlib
import io
import json
import pathlib
import random
import typing

import pytest

import test_dates_by_level as T
from synthtwin import cli, inside, installation, parsing


def _places(folder: pathlib.Path) -> inside.Places:
    return inside.Places(pathlib.Path(folder, "installation", "synthtwin", "inside"), (), (), installation.system_name(), ())


def _filled(path: pathlib.Path, answers: "dict[str, str]") -> None:
    """Every blank question of the questions file answered: the table's own word for a column, else the plainest offered."""
    document = json.loads(path.read_text(encoding="utf-8"))
    for entry in list(document["asked"]) + list(document["checklist"]["columns"]):
        if entry.get("your_answer"):
            continue
        offered = [choice["answer"] for choice in entry["answers_you_can_give"]]
        wanted = [answers.get(name, "no") for name in entry.get("columns", [entry.get("column")])] + ["no", "keep", "measurement"]
        entry["your_answer"] = next(word for word in wanted if word in offered)
    chained = document.get("between_columns")
    if isinstance(chained, dict) and "rows_per_person" in chained and not chained["rows_per_person"].get("your_answer"):
        chained["rows_per_person"]["your_answer"] = "patient"
    path.write_text(json.dumps(document), encoding="utf-8", newline="\n")


def _made(folder: pathlib.Path, monkeypatch: pytest.MonkeyPatch, columns: "dict[str, list[str]]",
          answers: "dict[str, str] | None" = None) -> "tuple[bytes, dict[str, object]]":
    """The bytes of the twin `synthtwin twin` writes of a table, and the zones of the private record beside it."""
    monkeypatch.setattr(parsing, "TABLE_ROW_FLOOR", 2000)
    monkeypatch.setattr(parsing, "TABLE_PEOPLE_FLOOR", 300)
    monkeypatch.setattr(cli, "_INSIDE_RECORD_SHIPPED", True)
    places = _places(folder)
    monkeypatch.setattr(inside, "default_places", lambda: places)
    table, out = folder / "table.csv", folder / "out"
    out.mkdir(parents=True)
    with open(table, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(list(columns))
        writer.writerows(zip(*columns.values()))
    given = [f"{table}", "--out-dir", f"{out}", "--seed", "0"]
    # ...as the installed command runs, nobody at the keyboard: its questions written to a file and nothing else
    # (tests/conftest.py turns that rule off for the suite).
    code = cli.main(["twin", *given, "--person", "patient"], small_tables_refused=True, questions_need_a_person=True)
    for _round in range(4):
        if (out / "table-twin.csv").exists():
            break
        _filled(out / "table-questions.json", answers or {})
        code = cli.main(["twin", *given, "--answers", f"{out / 'table-questions.json'}", "--replace",
                         "--replace-description"], small_tables_refused=True, questions_need_a_person=True)
    assert code in (0, 3), code
    records = sorted(places.private.glob(f"*{inside.SUFFIX}"))
    assert len(records) == 1
    zones = typing.cast("dict[str, object]", inside.load_record(records[0])["zones"])
    return (out / "table-twin.csv").read_bytes(), zones


def _missed(folder: pathlib.Path) -> "list[tuple[str, str]]":
    """The facts of the description the program's own check of the twin names as missed: each column and its fact; the
    twenty rows at each end of a date left out, for they move with which two hundred patients died."""
    text = (folder / "out" / "table-twin-quality.txt").read_text(encoding="utf-8").split("EVERY OBLIGATION, IN")[0]
    found: "list[tuple[str, str]]" = []
    column = ""
    for line in text.splitlines():
        column = line.strip("'") if line[:1] == "'" else column
        if line[:2] == "  " and line.endswith("]: MISSED") and not line.split()[0].startswith("tails."):
            found.append((column, line.split()[0]))
    return found


def _read(twin: bytes) -> "dict[str, list[str]]":
    rows = list(csv.DictReader(io.StringIO(twin.decode("utf-8"))))
    return {name: [row[name] for row in rows] for name in rows[0]}


# -- the dates of the patient ----------------------------------------------------------------------------------------


def _with_facts(table: "dict[str, list[str]]") -> "dict[str, list[str]]":
    """An operations table with its minutes, the days to the death as a number and a death within thirty days as a yes
    or no, both counted from the operation of the row."""
    r = random.Random(41)
    days = [T._day(dies) - T._day(on) if dies else None for on, dies in zip(table["operation"], table["death"])]
    return {**table, "minutes": [f"{max(15, round(r.gauss(110, 35)))}" for _row in days],
            "days_to_death": ["" if day is None else f"{day}" for day in days],
            "death_30": ["Yes" if day is not None and day <= 30 else "No" for day in days]}


@pytest.mark.parametrize("order", [T.DATES, ("discharge", "death", "birth", "operation")])
def test_a_table_of_operations_keeps_each_patient_s_birth_death_and_time(
        order: "tuple[str, ...]", tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The dates in any order: one birth and one death a patient, the days between two operations within a tenth of the
    real median, no operation or discharge after the death, the discharge never before the operation, a death for those
    every patient whose outcome says so and no one else; the stored days to the death are the days between the two dates,
    on every row of the dead, and the yes of a death within thirty days stands on the shortest of them. The program's own
    check of the twin finds every fact of the four dates held, how many hold a death and the days of the week among them.

    MUTANTS: `inside_levels.levels_of` answering None (version 0.1.0) -- one birth a patient on no patient, or three
    hundred days between two operations; `cli._levels_held` left out -- a death before the last discharge."""
    real = _with_facts(T._operations(1200, 31, order))
    made, zones = _made(tmp_path / "run", monkeypatch, real, {"minutes": "measurement", "days_to_death": "measurement"})
    twin = _read(made)
    levels = typing.cast("dict[str, dict[str, str]]", zones["date_levels"])["levels"]
    assert levels == {"birth": "patient", "death": "patient", "operation": "row", "discharge": "row"}
    for name in ("birth", "death"):
        assert T._one_each(twin, "patient", name) == 1.0, name
    assert abs(twin["death"].count("") - real["death"].count("")) < 0.02 * len(real["death"])
    asked, found = T._middle(T._between(real, "operation")), T._middle(T._between(twin, "operation"))
    assert abs(found - asked) <= 0.12 * asked, (asked, found)
    for first, second in (("birth", "operation"), ("operation", "discharge"), ("discharge", "death"), ("operation", "death")):
        assert T._broken(twin, first, second) == 0, (first, second)
    dead = [bool(cell) for cell in twin["death"]]
    assert dead == [word == "Yes" for word in twin["died"]]
    gaps = [T._day(dies) - T._day(on) if dies else None for on, dies in zip(twin["operation"], twin["death"])]
    told = [(gap, int(cell)) for gap, cell in zip(gaps, twin["days_to_death"]) if gap is not None and cell]
    assert len(told) == sum(dead) and sum(a == b for a, b in told) > 0.95 * len(told)
    yes = sorted(gap for gap, word in zip(gaps, twin["death_30"]) if gap is not None and word == "Yes")
    no = sorted(gap for gap, word in zip(gaps, twin["death_30"]) if gap is not None and word == "No")
    assert yes and no and yes[-1] <= no[0] + 1, (yes[-3:], no[:3])
    pairs = [set(zip(table["birth"], table["operation"])) for table in (real, twin)]
    assert len(pairs[0] & pairs[1]) <= 2
    assert [(column, fact) for column, fact in _missed(tmp_path / "run") if column in T.DATES] == []


def test_a_hidden_birth_follows_the_ages_and_the_days_to_the_death_the_dead(tmp_path: pathlib.Path,
                                                                            monkeypatch: pytest.MonkeyPatch) -> None:
    """Births the description keeps hidden (too few in a year), beside the age at each operation, and the days to the
    death on the rows of those who died, no yes or no saying who did: in the twin one birth a patient, the age of four
    rows in five the whole years from it to the operation, the days to the death on every row that holds a death date and
    on no other, and equal to the days between the two.

    MUTANTS: `generation.births_drawn_again` answering {} (version 0.1.0) -- one row in fifty holds the age its birth
    gives; `inside_dates.numbers_beside` answering [] (0.1.0 again) -- one death in seven has its days beside it."""
    real = T._operations(1000, 35, dying=0.3)
    del real["died"]
    real["age"] = [f"{T._years(birth, on)}" for birth, on in zip(real["birth"], real["operation"])]
    real["days_to_death"] = [f"{T._day(dies) - T._day(on)}" if dies else "" for on, dies in zip(real["operation"], real["death"])]
    made, zones = _made(tmp_path / "run", monkeypatch, real, {"age": "measurement", "days_to_death": "measurement"})
    twin = _read(made)
    births = typing.cast("dict[str, dict[str, dict[str, object]]]", zones["dates"])["births"]["columns"]
    assert typing.cast("dict[str, object]", births["birth"])["age"] == {"column": "age", "event": "operation"}
    levels = typing.cast("dict[str, object]", zones["date_levels"])
    assert levels["births"] is True and levels["beside"] == ["days_to_death"]
    assert T._one_each(twin, "patient", "birth") == T._one_each(twin, "patient", "death") == 1.0
    assert T._broken(twin, "birth", "operation") == 0 and twin["birth"].count("") == 0
    right = [age == f"{T._years(birth, on)}" for age, birth, on in zip(twin["age"], twin["birth"], twin["operation"])]
    assert sum(right) > 0.8 * len(right), sum(right) / len(right)
    asked = [f"{T._day(dies) - T._day(on)}" if dies else "" for on, dies in zip(twin["operation"], twin["death"])]
    assert twin["days_to_death"] == asked
    assert len(set(zip(real["birth"], real["operation"])) & set(zip(twin["birth"], twin["operation"]))) <= 2


# -- the dates of the stay -------------------------------------------------------------------------------------------


@pytest.mark.parametrize("answer", ["record", "identifier"])
def test_a_table_of_stays_keeps_one_admission_and_one_discharge_a_stay(
        answer: str, tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The stay named by the person, or left a record number and found by the record: one admission and one discharge a
    stay, one birth and one death a patient, every test between its stay's two, a patient's stays apart, the tests of a
    stay and the next stay as close as the real ones; and every fact the description gives of a date held, as the
    program's own check of the twin reads them.

    MUTANTS: `cli._stays_dated` left out -- where nobody names the stay, tests fall after the discharge and stays over
    each other; `inside_groups.nested_keys` answering [] -- the same."""
    # ...births over sixteen years and a death for four in ten, so each year holds enough patients for the description.
    real = T._stays(420, 32, birth_years=16, dying=0.4)
    made, zones = _made(tmp_path / "run", monkeypatch, real, {"stay": answer})
    twin = _read(made)
    zone = typing.cast("dict[str, object]", zones["date_levels"])
    assert zone["stay"] == "stay" and zone["dealt"] is (answer == "identifier")
    for name in ("admitted", "discharge"):
        assert T._one_each(twin, "stay", name) == 1.0, name
    for name in ("birth", "death"):
        assert T._one_each(twin, "patient", name) == 1.0, name
    for first, second in (("admitted", "test"), ("test", "discharge"), ("admitted", "discharge"), ("birth", "admitted"),
                          ("discharge", "death")):
        assert T._broken(twin, first, second) <= 0.003 * len(twin["test"]), (first, second)
    asked, found = T._between(real, "test"), T._between(twin, "test")
    assert abs(T._middle(found) - T._middle(asked)) <= 1
    assert abs(found.count(0) / len(found) - asked.count(0) / len(asked)) < 0.05
    spans = [T._middle(T._stay_to_stay(table)) for table in (real, twin)]
    assert abs(spans[1] - spans[0]) <= 0.2 * spans[0], spans
    assert T._overlapping(twin) <= 3
    assert {column for column, _fact in _missed(tmp_path / "run")} <= {"patient"}


def test_the_tests_about_one_operation_a_patient(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """One operation a patient, its date on each row, tests before and after it: the twin's patients hold one operation,
    as many tests stand before it, on its day and later, and the yes of the rows after it follows the twin's own dates.

    MUTANT: `inside_levels._among_the_rows` answering [] -- the tests stand about another day than the operation's.

    FIFTEEN HUNDRED PATIENTS, for a limit of five in a hundred. The twin has fewer tests on the fourth day and after than
    the table: 4 to 6 in a hundred with 600 patients, whichever table is drawn (six were), about 3 with 1,500 (six) and
    with 3,600 (two)."""
    real = T._about_an_operation(1500, 33, ("operation", "birth", "taken", "death"))
    made, _zones = _made(tmp_path / "run", monkeypatch, real)
    twin = _read(made)
    for name in ("birth", "operation", "death"):
        assert T._one_each(twin, "patient", name) == 1.0, name
    shares = []
    for table in (real, twin):
        days = [T._day(taken) - T._day(operation) for taken, operation in zip(table["taken"], table["operation"])]
        shares += [[sum(low <= day <= high for day in days) / len(days) for low, high in ((-99, -1), (0, 0), (1, 3), (4, 999))]]
    assert max(abs(a - b) for a, b in zip(*shares)) < 0.05, shares
    right = sum((taken > operation) == (word == "Yes")
                for taken, operation, word in zip(twin["taken"], twin["operation"], twin["after"]))
    assert right > 0.94 * len(twin["after"]), right / len(twin["after"])
    assert T._broken(twin, "taken", "death") == 0


# -- the forms a date is written in ----------------------------------------------------------------------------------


def test_clocks_names_of_months_old_births_and_a_filler(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A registry of the years 1946 to 1950: the operation with its time of day, the discharge with its month's name,
    births before 1900, and `9999-12-31` for the living: each column keeps its form, one birth and one death a patient,
    none of them out of order.

    MUTANT: `inside_levels.levels_of` answering None -- the births move from row to row."""
    r = random.Random(34)
    real = T._operations(1200, 34, first_year=1946)
    real["operation"] = [f"{day} {r.randint(7, 17):02d}:{r.randint(0, 59):02d}" for day in real["operation"]]
    real["discharge"] = [T._named_month(datetime.date.fromisoformat(day)) for day in real["discharge"]]
    real["death"] = [day or "9999-12-31" for day in real["death"]]
    made, _zones = _made(tmp_path / "run", monkeypatch, real)
    twin = _read(made)
    assert T._one_each(twin, "patient", "birth") == 1.0 and T._one_each(twin, "patient", "death") == 1.0
    old = [sum(cell[:4] < "1900" for cell in table["birth"]) / len(table["birth"]) for table in (real, twin)]
    assert old[0] > 0.3 and abs(old[1] - old[0]) < 0.08, old
    assert T._broken(twin, "birth", "operation") == 0
    leaves = [datetime.date.fromordinal(T._read_named(cell)).isoformat() for cell in twin["discharge"]]
    assert not [1 for on, off in zip(twin["operation"], leaves) if on[:10] > off]
    assert not [1 for off, dies in zip(leaves, twin["death"]) if dies != "9999-12-31" and off > dies]
    assert abs(twin["death"].count("9999-12-31") - real["death"].count("9999-12-31")) < 0.03 * len(leaves)
    assert {len(cell) for cell in twin["operation"]} == {16}


# -- the other direction: what the levels do not concern --------------------------------------------------------------


def _one_date(patients: int) -> "dict[str, list[str]]":
    """Visits of patients, one date column."""
    table = T._operations(patients, 35)
    r = random.Random(35)
    return {"patient": table["patient"], "visit_date": table["operation"],
            "ward": [r.choice(("North", "South", "East")) for _row in table["patient"]],
            "pulse": [f"{round(r.gauss(80, 11))}" for _row in table["patient"]]}


def _one_row(patients: int) -> "dict[str, list[str]]":
    """One row a patient: birth, operation, discharge, death."""
    table = T._operations(patients, 36)
    first = [row for row, who in enumerate(table["patient"]) if row == 0 or who != table["patient"][row - 1]]
    return {name: [table[name][row] for row in first] for name in table}


# The sha256 of the twins version 0.1.0 writes of these tables.
WRITTEN_BY_0_1_0 = {
    "one date column": "b4481cea4d6336f02c77281cce6e1111460740b0ded75bb1531e83190cc7ef4c",
    "one row a patient": "401b158ea33879041388403c88acd8250c91564e7ba1d5bdaff2d22a221cde09",
    "no levels in the record": "5d92d74ced985a975afbebbbb49240b5a51c6e03a5282925941f841640ecd721",
}


def test_a_table_the_levels_do_not_concern_comes_out_byte_for_byte_as_before(
        tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """One date column, or one row a patient: no level stands in the record, and the twin is version 0.1.0's own.

    MUTANT: `inside_levels.levels_of` reading every date as the patient's where it reads none so -- the visits of a
    patient all fall on one day."""
    for name, table in (("one date column", _one_date(1200)), ("one row a patient", _one_row(2400))):
        made, zones = _made(tmp_path / name.replace(" ", "-"), monkeypatch, table, {"pulse": "measurement"})
        assert "date_levels" not in zones
        assert hashlib.sha256(made).hexdigest() == WRITTEN_BY_0_1_0[name], name


def test_a_record_without_the_levels_writes_the_twin_of_before(tmp_path: pathlib.Path,
                                                               monkeypatch: pytest.MonkeyPatch) -> None:
    """A private record of version 0.1.0 holds no level (here one written so): its twin is version 0.1.0's, byte for byte.

    MUTANT: a finishing step reading a dates zone with no levels as if they stood -- the bytes move."""
    from synthtwin import inside_levels

    monkeypatch.setattr(inside_levels, "levels_of", lambda gathered, stays=None: None)
    made, zones = _made(tmp_path / "run", monkeypatch, T._operations(1200, 31))
    assert "date_levels" not in zones
    assert hashlib.sha256(made).hexdigest() == WRITTEN_BY_0_1_0["no levels in the record"]
