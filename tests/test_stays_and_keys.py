"""Gate file of lane FIXH1: a stay of the patient named and kept as a unit; a label's own code is no long table's key.

STATDIAG-1 ranked the general causes of the conclusions the careful twins lose; this lane answers two of them, each
proven here on invented tables of known truth before any public table, each clause red on its named mutant:

* THE STAY OF THE PATIENT (STATDIAG-1's second class). A table of orders, results or events holds rows of a stay -- an admission, a
  visit, an operation -- of a patient: the stay's own facts on each of its rows, a patient holding one stay or
  several. No answer said "a stay of the patient", so the twin kept no stay's rows together. A repeating column of ID
  numbers now offers `record` (`asking.RECORD_STAY_MEANS`, `asking.with_the_stay_answer`), the word `stay` at the
  keyboard's list of ID numbers; a column so answered, nested inside the named patient, is the unit the inside
  record reads its rows by (`cli._episode_of`, `inside_relations.EPISODES`): the census of rows a stay, the stay's
  facts once a stay and first, the rows drawn knowing them, a stay's labels repeating on its rows as often as the
  real stays' (`inside_relations.REPEATS`); the twin lays its patients over whole stays
  (`inside_relations.nested_over`), the stays of one patient agreeing on the patient's own columns and standing near
  each other in the numbers they share closely; a stay's number the text zone deals keeps one spelling a stay
  (`inside_text.CENSUS_ONE_A_PERSON`). Every count a floor reads stays counted in the patients.
* A LABEL'S OWN CODE, OR A PERSON'S OWN FACT, TYPES NOTHING (links between two columns weakened). A wide table of
  one row an operation writes a class's name beside its code; the code was read as a value the class "types", so the
  class was taken for a long table's key and the keyed zone dealt the table's columns again after the relations zone
  drew them (`inside_keyed.ALIASES_TYPE_NOTHING`); a fact one value a stay, written for some stays alone, made an
  order's route a key the same way (`inside_keyed.FACTS_TYPE_NOTHING`).

Every table here is drawn by the standard library's `random` from a seed, at run time; nothing is committed. The
record stays a model: counts of stays a patient and of rows a stay, column names; no row, no value.
"""

from __future__ import annotations

import csv
import io
import json
import math
import pathlib
import random

import pytest

from synthtwin import asking, cli, inside, inside_keyed, inside_relations as R, installation

# -- a label's own code is no key ------------------------------------------------------------------------------------


def _operations(patients: int, seed: int) -> "dict[str, list[str]]":
    """One row an operation of a patient, no long table: a class's name and its own code beside it (one code a class),
    a length of stay and an intensive-care flag that differ by class, a patient holding one to three operations."""
    r = random.Random(f"fixh1-operations-{seed}")
    out: "dict[str, list[str]]" = {name: [] for name in ("pid", "case", "klass", "klass_code", "nights", "critical", "gender")}
    case = 7000000
    for k in range(patients):
        gender = r.choice(("F", "M"))
        for _operation in range(r.choice((1, 1, 2, 3))):
            case += 1
            grade = r.choice((1, 2, 3, 4))
            out["pid"] += [f"M{100000 + k}"]
            out["case"] += [f"{case}"]
            out["klass"] += [f"Class {grade}"]
            out["klass_code"] += [f"{grade}"]
            out["nights"] += [f"{math.exp(r.gauss(0.3 + 0.25 * grade, 0.9)):.1f}"]
            out["critical"] += ["Yes" if r.random() < 0.05 + 0.1 * grade else "No"]
            out["gender"] += [gender]
    return out


def _results(patients: int, seed: int) -> "dict[str, list[str]]":
    """A long table of results: each row a test of a patient, its result on the test's own scale and its unit fixed by
    the test -- the test is the key."""
    r = random.Random(f"fixh1-results-{seed}")
    scale = {"sodium": 140.0, "potassium": 4.0, "glucose": 110.0, "creatinine": 1.0}
    unit = {"sodium": "mmol/L", "potassium": "mmol/L", "glucose": "mg/dL", "creatinine": "mg/dL"}
    out: "dict[str, list[str]]" = {name: [] for name in ("pid", "test", "result", "unit")}
    for k in range(patients):
        for _row in range(r.randint(4, 12)):
            test = r.choice(sorted(scale))
            out["pid"] += [f"L{100000 + k}"]
            out["test"] += [test]
            out["result"] += [f"{scale[test] * (1.0 + 0.1 * r.gauss(0.0, 1.0)):.2f}"]
            out["unit"] += [unit[test]]
    return out


def _key(columns: "dict[str, list[str]]") -> str:
    owners, _count = inside_keyed._persons(columns["pid"])
    return inside_keyed.key_of(columns, [name for name in columns if name not in ("pid", "case")], owners)


def test_a_label_written_beside_its_own_code_is_no_key() -> None:
    """A one-row-an-operation table whose class is written with its own code beside it holds no long table's key:
    the code is one value a class, so the class types nothing (`inside_keyed._fixed_by_levels`).

    MUTANT: `inside_keyed.ALIASES_TYPE_NOTHING` off -- the class is taken for the key (release 40l's reading)."""
    assert _key(_operations(1200, 1)) == ""


def _orders_of_stays(stays: int, seed: int) -> "dict[str, list[str]]":
    """Orders of stays: each order's route (moving within a stay), a stay's predicted risk scored by some hospitals
    and written -1 by the others -- so the route of a stay that is scored differs from one that is not -- and the
    order's drug."""
    r = random.Random(f"fixh1-orders-{seed}")
    out: "dict[str, list[str]]" = {name: [] for name in ("pid", "route", "risk", "drug")}
    for k in range(stays):
        scored = r.random() < 0.6
        risk = f"{r.uniform(0.01, 0.2):.3f}" if scored else "-1"
        for _order in range(r.randint(3, 12)):
            route = ("oral" if scored else "skin") if r.random() < 0.8 else "vein"
            out["pid"] += [f"S{100000 + k}"]
            out["route"] += [route]
            out["risk"] += [risk]
            out["drug"] += [r.choice(("one", "two", "three", "four"))]
    return out


def test_a_persons_own_fact_makes_no_key() -> None:
    """A table of orders whose route moves within a stay, beside a stay's fact written for some stays alone, holds
    no long table's key: the fact is one value a stay, so the route types nothing (`inside_keyed._constant_within`).

    MUTANT: `inside_keyed.FACTS_TYPE_NOTHING` off -- the route is taken for the key (release 40l's reading, the
    public intensive-care orders table read a stay at a time)."""
    assert _key(_orders_of_stays(1500, 5)) == ""


def test_a_long_table_s_key_is_still_found_by_its_values() -> None:
    """A long table of results keeps its key: the result's scale is set by the test and varies within it, and the
    unit fixed by the test (one value a test) types nothing but does not hide the key."""
    assert _key(_results(1200, 2)) == "test"


# -- the stays dealt to patients, counts only --------------------------------------------------------------------------


def test_a_census_of_stays_is_read_only_where_the_stays_nest_inside_the_patients() -> None:
    units = [0, 0, 1, 1, 2, 3, 3, 4]
    owners = [0, 0, 0, 0, 1, 2, 2, 3]
    census, several = R.nested_census(units, owners)
    assert census == {"counts": [[1, 3], [2, 1]]} and several == 1
    # ...a stay under two patients is past the share a census allows on so few stays.
    assert R.nested_census([0, 0, 1], [0, 1, 1]) is None


def _over(units: "list[str]", counts: "list[list[int]]", given: "list[str]",
          labels: "dict[str, list[str]] | None" = None) -> "R.Laid | None":
    """`nested_over` on a stay column's cells, the numbers of stays a patient (`[[stays, patients], ...]`) and labels one
    value a patient (each a cell a row), as a record of release 0.1.0 keeps them."""
    rows = R.stay_rows(units)
    held = labels if labels is not None else {}
    outer = R.Outer("pid", [[stays, 0, patients] for stays, patients in counts], False, [1],
                    [R.StayFact(name, False, same=1.0, alike=1.0) for name in held])
    return R.nested_over(rows, outer, {name: [held[name][row] for row in rows.first] for name in held}, given)


def test_the_twin_s_patients_hold_whole_stays_of_one_patient_s_own_facts() -> None:
    """`nested_over`: each patient holds whole stays, as many as the census deals, the stays of one patient sharing
    the cells of a column one value a patient; each patient takes one of the twin's own patient numbers.

    MUTANT: the facts not read (`facts` emptied) -- a patient's stays disagree on its gender."""
    r = random.Random("fixh1-nested")
    units: "list[str]" = []
    gender: "list[str]" = []
    for stay in range(300):
        value = r.choice(("F", "M"))
        for _row in range(r.randint(1, 5)):
            units += [f"S{stay}"]
            gender += [value]
    given = [f"P{number}" for number in range(400)]
    counts = [[1, 200], [2, 40], [3, 4], [4, 2]]
    laid = _over(units, counts, given, {"gender": gender})
    assert laid is not None
    source = R.rows_again(gender, laid.sources["gender"], R.stay_rows(units))
    stays_of: "dict[str, set[str]]" = {}
    patient_of: "dict[str, set[str]]" = {}
    genders: "dict[str, set[str]]" = {}
    for row, cell in enumerate(laid.patients):
        stays_of.setdefault(cell, set()).add(units[row])
        patient_of.setdefault(units[row], set()).add(cell)
        genders.setdefault(cell, set()).add(gender[source[row]])
    assert all(len(found) == 1 for found in patient_of.values())
    sizes = sorted(len(found) for found in stays_of.values())
    assert sizes.count(1) == 200 and sizes.count(2) == 40 and sizes.count(3) == 4 and sizes.count(4) == 2
    assert all(len(found) == 1 for found in genders.values())
    assert set(laid.patients) <= set(given)
    # ...too few patient numbers to give: the column is left as drawn.
    assert _over(units, [[1, 300]], given[:10]) is None
    # ...a blank stay is a stay of its own row; the same arguments give the same column.
    blank = units[:6] + ["", ""] + units[6:]
    once = _over(blank, counts, given)
    assert once is not None and once == _over(blank, counts, given)
    assert len(once.patients) == len(blank) and set(once.patients) <= set(given)


def test_a_person_s_rows_repeat_their_levels_as_often_as_the_real_persons_rows() -> None:
    """`inside_relations._repeated`: copies of a person's earlier rows bring the share of rows that repeat an earlier
    level of their person to the share the zone kept, each copy taken from an earlier row of the row's own class of
    the labels its fit reads; the same arguments give the same codes.

    MUTANTS: no rounds setting the chance again (`REPEAT_ROUNDS` 0) -- the share falls short; the class not read --
    a row copies a row of another class."""
    draw = random.Random("fixh1-repeats")
    rows_of: "list[list[int]]" = []
    row = 0
    for _person in range(1500):
        size = draw.randint(2, 30)
        rows_of += [list(range(row, row + size))]
        row += size
    codes = [draw.randrange(20) for _row in range(row)]
    owners = [person for person in range(len(rows_of)) for _row in rows_of[person]]
    every = list(range(row))
    assert (R.repeat_share(codes, owners, every) or 0.0) < 0.5
    repeated = R._repeated(codes, rows_of, 0.85, 99)
    assert abs((R.repeat_share(repeated, owners, every) or 0.0) - 0.85) < 0.01
    context = [draw.randrange(2) for _row in range(row)]
    kept = R._repeated(codes, rows_of, 0.85, 99, context)
    assert (R.repeat_share(kept, owners, every) or 0.0) > 0.8
    for rows in rows_of:
        for at in range(len(rows)):
            if kept[rows[at]] != codes[rows[at]]:
                assert [one for one in rows[:at] if context[one] == context[rows[at]] and kept[one] == kept[rows[at]]]
    assert R._repeated(codes, rows_of, 0.85, 99, context) == kept
    # ...a share the codes already reach leaves them as they stand.
    assert R._repeated(codes, rows_of, 0.2, 99) == codes


# -- the stay named at its own question --------------------------------------------------------------------------------


def _id_question(name: str) -> asking.Question:
    choices = [asking.Choice(asking.ANSWER_MEASUREMENT, "measurements", "a mean"),
               asking.Choice(asking.ANSWER_CODE, "codes", "values"),
               asking.Choice(asking.ANSWER_IDENTIFIER, "ID numbers", "no value")]
    return asking.Question(name, "count", asking.BECAUSE_FIXED_WIDTH, "figures", choices, asking.ANSWER_IDENTIFIER)


def test_a_repeating_column_of_id_numbers_offers_the_stay_of_the_patient() -> None:
    """A repeating column's question of ID numbers offers the stay; one that does not repeat, whose question offers a
    reading of dates (a count of days, an Excel serial), or whose cells each list several record numbers, does not.

    MUTANT: the question's shape not read (`asking._STAY_SHAPES` any reason) -- a list of records offers a stay."""
    serial = _id_question("born")
    serial = asking.Question(serial.name, serial.role, serial.reason, serial.shape,
                             serial.choices + [asking.Choice("excel-1900", "days since 1900", "dates")], serial.taken)
    dated = asking.with_the_record_answer([serial], frozenset({"born"}))
    assert asking.ANSWER_RECORD not in [choice.answer for choice in dated[0].choices]
    listing = _id_question("visits")
    listing = asking.Question(listing.name, listing.role, asking.BECAUSE_LISTED_RECORD_NUMBERS, listing.shape,
                              listing.choices, listing.taken)
    assert asking.ANSWER_RECORD not in [choice.answer for choice in
                                        asking.with_the_stay_answer([listing], frozenset({"visits"}))[0].choices]
    asked = asking.with_the_record_answer([_id_question("stay"), _id_question("order")], frozenset({"stay"}))
    stay = [choice.answer for choice in asked[0].choices]
    assert stay == [asking.ANSWER_MEASUREMENT, asking.ANSWER_CODE, asking.ANSWER_IDENTIFIER, asking.ANSWER_RECORD]
    assert asked[0].choices[3].means == asking.RECORD_STAY_MEANS
    assert [choice.answer for choice in asked[1].choices] == [asking.ANSWER_MEASUREMENT, asking.ANSWER_CODE,
                                                              asking.ANSWER_IDENTIFIER]


def _answered(entry_choices: "list[tuple[str, str]]", answer: str) -> asking.Answers:
    entry = {"column": "stay", "read_as_now": "identifier", "what_synthtwin_saw": "figures",
             "answers_you_can_give": [{"answer": word, "means": means, "then_the_description_publishes": "no value"}
                                      for word, means in entry_choices],
             "your_answer": answer}
    return asking.answers_in({"asked": [entry], "checklist": {"columns": []}}, "questions.json")


def test_an_answer_of_numbers_beside_the_stay_names_no_patient_and_the_stay_is_a_record() -> None:
    """`identifier` at a column's own question that offers the stay names no patient; `record` there names the
    stay (`records_said`); the person question's `identifier` still names the person."""
    beside = [(asking.ANSWER_MEASUREMENT, "measurements"), (asking.ANSWER_IDENTIFIER, "ID numbers"),
              (asking.ANSWER_RECORD, asking.RECORD_STAY_MEANS)]
    assert _answered(beside, asking.ANSWER_IDENTIFIER).persons_said == ()
    stay = _answered(beside, asking.ANSWER_RECORD)
    assert stay.records_said == ("stay",) and stay.persons_said == ()
    person = [(asking.ANSWER_KEEP, "no"), (asking.ANSWER_IDENTIFIER, asking.PERSON_ANSWER_MEANS),
              (asking.ANSWER_RECORD, asking.RECORD_ANSWER_MEANS)]
    assert _answered(person, asking.ANSWER_IDENTIFIER).persons_said == ("stay",)


# -- a table of stays through the commands -----------------------------------------------------------------------------


def _stays(patients: int, seed: int) -> "dict[str, list[str]]":
    """Orders of stays of patients: a patient's gender fixed over its stays; a stay's unit, severity and outcome on each
    of its rows; sicker stays hold more orders and more of the drug 'pressor'; each order a drug and a start minute,
    and a fluid, nine orders of ten one of the stay's own two (a stay's orders repeat its fluids)."""
    r = random.Random(f"fixh1-stays-{seed}")
    out: "dict[str, list[str]]" = {name: [] for name in ("order", "pid", "stay", "gender", "age", "unit", "weight",
                                                         "severity", "outcome", "drug", "minute", "fluid")}
    order, stay = 3000000, 800000
    for k in range(patients):
        gender = r.choice(("F", "M"))
        frail = r.gauss(0.0, 1.0)
        born = r.randint(20, 85)
        for visit in range(r.choices((1, 2, 3, 4), (0.74, 0.18, 0.06, 0.02))[0]):
            stay += 1
            unit = r.choice(("north", "south", "east"))
            weight = round(2.0 * r.gauss(78.0, 14.0)) / 2.0
            severity = max(5.0, 40.0 + 15.0 * frail + r.gauss(0.0, 15.0) + (10.0 if unit == "north" else 0.0))
            died = r.random() < 1.0 / (1.0 + math.exp(-(-4.0 + 0.05 * severity)))
            regimen = r.sample(_FLUIDS, 2)
            for _order in range(max(1, int(4 + severity / 3.0 + r.gauss(0.0, 3.0)))):
                order += 1
                pressor = r.random() < 0.05 + (0.35 if died else 0.0) + severity / 600.0
                out["order"] += [f"{order}"]
                out["pid"] += [f"P{100000 + k}"]
                out["stay"] += [f"{stay}"]
                out["gender"] += [gender]
                out["age"] += [f"{born + visit}"]
                out["unit"] += [unit]
                out["weight"] += [f"{weight:.1f}"]
                out["severity"] += [f"{severity:.0f}"]
                out["outcome"] += ["Expired" if died else "Alive"]
                out["drug"] += ["pressor" if pressor else r.choice(("one", "two", "three", "four", "five"))]
                out["minute"] += [f"{r.randint(-60, 4000)}"]
                out["fluid"] += [r.choice(regimen) if r.random() < 0.9 else r.choice(_FLUIDS)]
    return out


_FLUIDS = [f"fluid {letter}" for letter in "abcdefghijklmnopqrst"]


def _places(folder: pathlib.Path) -> inside.Places:
    return inside.Places(pathlib.Path(folder, "installation", "synthtwin", "inside"), (), (),
                         installation.system_name(), ())


def _written(columns: "dict[str, list[str]]", path: pathlib.Path) -> None:
    names = list(columns)
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(names)
        for row in range(len(columns[names[0]])):
            writer.writerow([columns[name][row] for name in names])


# The careful answers of the invented table: each column's word where its question offers it.
_CAREFUL = {"order": ("identifier",), "pid": ("identifier",), "stay": ("record", "identifier"),
            "severity": ("no", "measurement"), "minute": ("no", "measurement")}


def _filled(path: pathlib.Path, stay_word: str) -> None:
    """Every blank question of the questions file answered as a careful person answers this table."""
    document = json.loads(path.read_text(encoding="utf-8"))
    entries = list(document["asked"]) + list(document["checklist"]["columns"])
    for entry in entries:
        if entry.get("your_answer"):
            continue
        offered = [choice["answer"] for choice in entry["answers_you_can_give"]]
        wanted = ((stay_word,) if entry["column"] == "stay" else ()) + _CAREFUL.get(entry["column"], ()) + (
            "no", "measurement", "keep")
        entry["your_answer"] = next(word for word in wanted if word in offered)
    chained = document.get("between_columns")
    if isinstance(chained, dict) and "rows_per_person" in chained and not chained["rows_per_person"].get("your_answer"):
        chained["rows_per_person"]["your_answer"] = "pid"
    path.write_text(json.dumps(document), encoding="utf-8", newline="\n")


def _twin_of_stays(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, columns: "dict[str, list[str]]",
                   stay_word: str = "record") -> "dict[str, list[str]]":
    table = tmp_path / "stays.csv"
    _written(columns, table)
    monkeypatch.setattr(cli, "_INSIDE_RECORD_SHIPPED", True)
    monkeypatch.setattr(inside, "default_places", lambda: _places(tmp_path))
    out = tmp_path / "out"
    out.mkdir()
    questions = out / "stays-questions.json"
    # ...the first round writes the questions file and stops (exit 1) where a question about a column is open, or runs
    # to the end where none is (exit 0 or 3); its code is read (tests/test_stage2_round_trip.py's rule).
    first = cli.main(["profile", f"{table}", "--out-dir", f"{out}"], small_tables_refused=True)
    assert first in (0, 1, 3), first
    for _round in range(4):
        _filled(questions, stay_word)
        # ...each round's summary replacing the last (a round that answers the subject question shows how the
        # columns go together where the one before showed none; the ledger's own rule is not this file's).
        code = cli.main(["twin", f"{table}", "--out-dir", f"{out}", "--seed", "0", "--answers", f"{questions}",
                         "--replace", "--replace-description"], small_tables_refused=True)
        if (out / "stays-twin.csv").exists():
            break
    assert code in (0, 3), code
    rows = list(csv.DictReader(io.StringIO((out / "stays-twin.csv").read_text(encoding="utf-8"))))
    return {name: [row[name] for row in rows] for name in columns}


def _by(cells: "dict[str, list[str]]", key: str) -> "dict[str, list[int]]":
    found: "dict[str, list[int]]" = {}
    for row, value in enumerate(cells[key]):
        found.setdefault(value, []).append(row)
    return found


def _ranks(values: "list[float]") -> "list[float]":
    order = sorted(range(len(values)), key=lambda at: values[at])
    out = [0.0 for _value in values]
    start = 0
    while start < len(order):
        end = start
        while end + 1 < len(order) and values[order[end + 1]] == values[order[start]]:
            end += 1
        for at in range(start, end + 1):
            out[order[at]] = (start + end) / 2.0
        start = end + 1
    return out


def _spearman(first: "list[float]", second: "list[float]") -> float:
    a, b = _ranks(first), _ranks(second)
    mean_a, mean_b = sum(a) / len(a), sum(b) / len(b)
    sab = sum((x - mean_a) * (y - mean_b) for x, y in zip(a, b))
    saa = sum((x - mean_a) * (x - mean_a) for x in a)
    sbb = sum((y - mean_b) * (y - mean_b) for y in b)
    return sab / math.sqrt(saa * sbb) if saa > 0.0 and sbb > 0.0 else 0.0


def _shape(cells: "dict[str, list[str]]") -> "dict[str, float]":
    """What the analyses of a table of stays read: stays under one patient, a stay's facts one value, rows a stay
    against severity, the stays' mean severity, patients of two stays or more, a patient's gender one value, and how
    much more often the dead stays' orders are the pressor."""
    stays = _by(cells, "stay")
    patients = _by(cells, "pid")
    several = [rows for rows in stays.values() if len(rows) >= 2]
    under_one = sum(1 for rows in stays.values() if len({cells["pid"][row] for row in rows}) == 1) / len(stays)
    facts_one = sum(1 for rows in several if len({(cells["outcome"][row], cells["severity"][row], cells["unit"][row],
                                                   cells["weight"][row], cells["age"][row]) for row in rows}) == 1) / len(
        several)
    sizes = [float(len(rows)) for rows in stays.values()]
    severity = [float(cells["severity"][rows[0]]) for rows in stays.values()]
    multi = [rows for rows in patients.values() if len({cells["stay"][row] for row in rows}) >= 2]
    gender_one = sum(1 for rows in multi if len({cells["gender"][row] for row in rows}) == 1) / max(1, len(multi))
    ages = sorted(max(int(cells["age"][row]) for row in rows) - min(int(cells["age"][row]) for row in rows)
                  for rows in multi)

    after = 0
    repeated = 0
    fluids = 0
    for rows in stays.values():
        seen = {cells["fluid"][rows[0]]}
        for row in rows[1:]:
            after += 1
            repeated += 1 if cells["fluid"][row] in seen else 0
            seen |= {cells["fluid"][row]}
        fluids += len(seen)

    def pressor_share(word: str) -> float:
        rows = [row for row in range(len(cells["drug"])) if cells["outcome"][row] == word]
        return sum(1 for row in rows if cells["drug"][row] == "pressor") / max(1, len(rows))

    return {"under_one": under_one, "facts_one": facts_one, "tie": _spearman(sizes, severity),
            "stays_mean": sum(severity) / len(severity),
            "rows_mean": sum(float(cell) for cell in cells["severity"]) / len(cells["severity"]),
            "several": len(multi) / len(patients), "gender_one": gender_one, "age_range": float(ages[len(ages) // 2]),
            "pressor_gap": pressor_share("Expired") - pressor_share("Alive"),
            "fluid_repeat": repeated / max(1, after), "fluids_a_stay": fluids / len(stays)}


def test_a_table_of_stays_keeps_each_stay_inside_its_patient(tmp_path: pathlib.Path,
                                                             monkeypatch: pytest.MonkeyPatch) -> None:
    """`synthtwin twin` on a table of orders of stays of patients, the stay answered `record` and the patient named:
    each twin stay stands under one patient and holds one value of each of its facts; the number of orders a stay
    follows the stay's severity; the stays' mean severity is the real stays', not the rows'; as many patients hold
    two stays or more as in the table, each keeping its gender; the dead stays' orders are the pressor more often.

    MUTANTS: `inside_relations.EPISODES` off -- the stays are made-up blocks spread over patients, their facts drawn
    row by row (release 40l's twin); the patients not laid over the stays (`generation._patients_over_stays` giving
    '') -- a stay spreads over several patients; the layer not leaving the table (`cli._stay_stands` False) -- the
    patient read as the unit again; a stay's weight dealt row by row (`inside_text.CENSUS_ONE_A_PERSON` off) -- its
    rows disagree; the stays laid over patients in the order they stand alone (`close` not read) -- one patient's
    stays decades apart in age; a stay's labels drawn row by row apart (`inside_relations.REPEATS` off) -- a stay's
    orders name many more fluids than the real stays' (STATDIAG-1's class 2: the medicines a stay was given)."""
    real = _stays(1100, 3)
    assert len(real["order"]) >= 20000
    twin = _twin_of_stays(tmp_path, monkeypatch, real)
    records = sorted(_places(tmp_path).private.glob(f"*{inside.SUFFIX}"))
    relations = inside.load_record(records[0])["zones"]["relations"]
    assert relations["person"] == "stay" and R.OUTER_KEY in relations
    assert relations[R.OUTER_KEY]["column"] == "pid"
    real_shape, twin_shape = _shape(real), _shape(twin)
    assert twin_shape["under_one"] == 1.0, twin_shape
    assert twin_shape["facts_one"] > 0.99, twin_shape
    assert real_shape["tie"] > 0.6 and twin_shape["tie"] > 0.7 * real_shape["tie"], (real_shape, twin_shape)
    gap = real_shape["rows_mean"] - real_shape["stays_mean"]
    assert gap > 3.0 and abs(twin_shape["stays_mean"] - real_shape["stays_mean"]) < 0.35 * gap, (real_shape, twin_shape)
    assert abs(twin_shape["several"] - real_shape["several"]) < 0.03, (real_shape, twin_shape)
    assert twin_shape["gender_one"] > 0.95, twin_shape
    assert real_shape["age_range"] <= 2.0 and twin_shape["age_range"] <= 4.0, (real_shape, twin_shape)
    assert twin_shape["pressor_gap"] > 0.5 * real_shape["pressor_gap"], (real_shape, twin_shape)
    # ...and a stay's orders repeat its own fluids as the real stays' do: as many fluids a stay, near enough.
    assert real_shape["fluid_repeat"] > 0.75, real_shape
    assert abs(twin_shape["fluid_repeat"] - real_shape["fluid_repeat"]) < 0.08, (real_shape, twin_shape)
    assert twin_shape["fluids_a_stay"] < 1.3 * real_shape["fluids_a_stay"], (real_shape, twin_shape)


def test_a_stay_written_for_two_patients_is_a_stay_of_each() -> None:
    """`inside_relations.stays_apart` (plan P4-D766): a number under a second patient is that patient's own stay, on
    every row of it; a blank cell stays blank; None where each number stands under one patient."""
    cells = ["a", "a", "b", " a ", "", "a", "b"]
    apart = R.stays_apart(cells, [0, 0, 1, 2, 2, 2, 1])
    assert apart is not None and apart[:3] == ["a", "a", "b"] and apart[4] == "" and apart[6] == "b"
    assert apart[3] == apart[5] != "a" and R.persons_of(apart).rows_of == [2, 2, 2, 1]
    assert R.stays_apart(cells, [0, 0, 1, 0, 0, 0, 1]) is None


def _visits(patients: int, seed: int) -> "dict[str, list[str]]":
    """Visits of patients, one row each: a patient's one age and one gender, a visit's pain and temperature."""
    r = random.Random(f"visits-{seed}")
    out: "dict[str, list[str]]" = {name: [] for name in ("pid", "stay", "age", "gender", "pain", "temperature")}
    for k in range(patients):
        age, gender = r.randint(18, 88), r.choice(("F", "M"))
        for _visit in range(r.choices((1, 2, 3, 5), (0.5, 0.25, 0.15, 0.1))[0]):
            cells = (f"P{100000 + k}", f"{800000 + len(out['pid'])}", f"{age}", gender, f"{r.randint(0, 10)}",
                     f"{r.gauss(36.9, 0.5):.1f}")
            for name, cell in zip(out, cells):
                out[name] += [cell]
    return out


def test_one_visit_number_written_for_two_patients_keeps_every_patient_s_age_and_gender(
        tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A table of visits, one row each, ONE visit number typed for two patients: the twin's patients still hold one age
    and one gender each (plan P4-D766). MUTANT: `stays_apart` giving None and `EPISODE_LONG_LEAST` 1 -- the shared number
    is the only stay of two rows, it holds two ages, and no fact is held once a stay."""
    real = _visits(11500, 1)
    assert len(real["pid"]) >= 20000 and real["pid"][40] != real["pid"][9000]
    real["stay"][9000] = real["stay"][40]
    twin = _twin_of_stays(tmp_path, monkeypatch, real)
    several = [rows for rows in _by(twin, "pid").values() if len(rows) >= 2]
    assert len(several) > 1000
    for name in ("age", "gender"):
        assert sum(1 for rows in several if len({twin[name][row] for row in rows}) == 1) > 0.95 * len(several), name


def test_a_stay_answered_an_id_number_keeps_the_patient_as_the_unit(tmp_path: pathlib.Path,
                                                                     monkeypatch: pytest.MonkeyPatch) -> None:
    """The same table, the stay answered `identifier`: the record reads the patient as before (no stay, no patients
    laid over stays), so an answer of ID numbers changes nothing it did before."""
    real = _stays(1100, 4)
    _twin_of_stays(tmp_path, monkeypatch, real, "identifier")
    records = sorted(_places(tmp_path).private.glob(f"*{inside.SUFFIX}"))
    relations = inside.load_record(records[0])["zones"]["relations"]
    assert relations["person"] == "pid" and R.OUTER_KEY not in relations


def test_a_stay_the_answers_name_is_no_patient_too(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A questions file that names the stay (`columns_said`) and answers its column in the words of the patient's own
    question, as one put together by hand from the patient's entry does: described again from it, the stay is still a
    stay of the patient, as version 0.1.0 read it. MUTANT: the stays not left out in `cli._answers_loaded` -- the file
    written again says both, and the record holds no patient over the stays."""
    _twin_of_stays(tmp_path, monkeypatch, _stays(1100, 5))
    questions, out = tmp_path / "out" / "stays-questions.json", tmp_path / "again"
    document = json.loads(questions.read_text(encoding="utf-8"))
    kept = [entry for entry in document["answered_before"] if entry["column"] == "stay" and entry["your_answer"] == "identifier"]
    for choice in (choice for entry in kept for choice in entry["answers_you_can_give"] if choice["answer"] == "identifier"):
        choice["means"] = cli._PERSON_KEPT_MEANS
    assert kept and document["between_columns"]["columns_said"] == {"person": ["pid"], "record": ["stay"]}
    by_hand = tmp_path / "by-hand-questions.json"
    by_hand.write_text(json.dumps(document), encoding="utf-8", newline="\n")
    out.mkdir()
    code = cli.main(["profile", f"{tmp_path / 'stays.csv'}", "--out-dir", f"{out}", "--answers", f"{by_hand}",
                     "--replace-description"], small_tables_refused=True)
    assert code in (0, 3), code
    written = json.loads((out / "stays-questions.json").read_text(encoding="utf-8"))
    assert written["between_columns"]["columns_said"] == {"person": ["pid"], "record": ["stay"]}
    records = [inside.load_record(path) for path in _places(tmp_path).private.glob(f"*{inside.SUFFIX}")]
    assert records and all(record["zones"]["relations"]["person"] == "stay"
                           and record["zones"]["relations"][R.OUTER_KEY]["column"] == "pid" for record in records)


@pytest.mark.parametrize("where", ["list", "person question"])
def test_stay_typed_at_the_keyboard_reads_the_stay_of_the_patient(tmp_path: pathlib.Path,
                                                                  monkeypatch: pytest.MonkeyPatch, where: str) -> None:
    """`synthtwin twin` at a keyboard, the patient named at its own question. A stay number of one width is put on the
    list of ID numbers, which says, under it alone, how to answer it a stay of the patient (`stay` typed); one of
    several widths is put the person question, which, the patient named, offers the stay after the answer that keeps
    it hidden (`cli._stay_said`). Either way the inside record reads the rows a stay at a time inside the patient, and
    the questions file carries the stay to the next round (`columns_said`). No real stay number is written in the
    twin: the column is an ID number, as `hide` makes it.

    MUTANTS: the keyboard's questions put without the stay (`asking.with_the_stay_answer` not called before the
    screen) -- no line, and `stay` typed is refused; the person question without it (`cli._stay_said` giving None);
    the typed stay not read (`_Session.records_typed` not merged) -- the patient read as the unit."""
    import test_q_flow_one_round as flow

    from synthtwin import results

    real = _stays(1100, 3)
    plan = {"COLUMN(S) LOOK LIKE ID NUMBERS": "2, stay stay"}
    if where == "person question":
        draw = random.Random("fixh1-stay-widths")
        numbers: "dict[str, str]" = {}
        real["stay"] = [numbers.setdefault(cell, f"{draw.randint(10000, 2999999)}") for cell in real["stay"]]
        plan = {"Column 2 of 2: 'stay'": "5"}
    table = tmp_path / "stays.csv"
    _written(real, table)
    monkeypatch.setattr(cli, "_INSIDE_RECORD_SHIPPED", True)
    monkeypatch.setattr(inside, "default_places", lambda: _places(tmp_path))
    # ...as the installed command runs it: no question about a column answered by the tool (the owner's rule).
    keyboard = flow._Planned(plan, tmp_path / "stays-synthtwin")
    screen: "list[tuple[str, str]]" = []
    result = cli.run(["twin", f"{table}"], screen=screen, ask=keyboard, questions_need_a_person=True)
    said = "".join(text for _stream, text in screen)
    assert result.verdict in (results.NO_MISS, results.MISSED), said[-3000:]
    if where == "list":
        listed = flow._section(said, "COLUMN(S) LOOK LIKE ID NUMBERS")
        line = "If it numbers a stay, a visit or an operation of the patient: type its name, then stay."
        assert line in " ".join(listed[listed.index("  stay\n"):].split()), listed
        assert line not in " ".join(listed[listed.index("  order\n"):listed.index("  stay\n")].split()), listed
    else:
        asked = " ".join(flow._section(said, "Column 2 of 2: 'stay'").split())
        assert "[5] " + " ".join(asking.RECORD_STAY_MEANS.split()) in asked, asked
        assert "type the number of the answer that fits: 1, 2, 3, 4 or 5." in asked, asked
    records = sorted(_places(tmp_path).private.glob(f"*{inside.SUFFIX}"))
    relations = inside.load_record(records[0])["zones"]["relations"]
    assert relations["person"] == "stay" and relations[R.OUTER_KEY]["column"] == "pid"
    questions = json.loads((tmp_path / "stays-synthtwin" / "stays-questions.json").read_text(encoding="utf-8"))
    assert questions["between_columns"]["columns_said"] == {"person": ["pid"], "record": ["stay"]}
    rows = list(csv.DictReader(io.StringIO((tmp_path / "stays-synthtwin" / "stays-twin.csv").read_text(encoding="utf-8"))))
    assert not {row["stay"] for row in rows} & set(real["stay"])


# -- a record number of a layout too rare to name ----------------------------------------------------------------------


def test_a_record_number_of_a_withheld_layout_takes_a_named_layout_s_free_spelling() -> None:
    """The record-number pass (`generation._spelled_off_the_real`) on a patient column of 16 lower-case hexadecimal
    characters whose description names that layout alone, with no spill, beside a few values of layouts too rare to
    name (`(withheld)`: the patient layer counts a patient column's layouts in patients): every value is written, each
    still its own, the rare ones in the named layout and none as it was given.

    MUTANT: the last resort off (`generation.NAMED_LAYOUTS_LAST` False) -- "no spelling left" and the twin stops (the
    public operations table, once its false key no longer hid the patient layer)."""
    import types

    from synthtwin import contract, generation

    draw = random.Random("fixh1-withheld")
    hexes = ["".join(draw.choice("0123456789abcdef") for _place in range(16)) for _value in range(400)]
    rare = ([f"{draw.randint(1000, 9999)}-{draw.randint(100, 999)}" for _value in range(6)]
            + [f"ab-{draw.randint(10000000, 99999999)}" for _value in range(5)])
    cells = hexes + rare
    facts = contract.IdentifierFacts(
        min_length=8, max_length=16, all_whole_numbers=False, n_all_digits=0, n_code_alphabet=len(cells),
        n_distinct_by_occurrences=None, layout_forms={"~" * 16: 400, contract.WITHHELD: 11}, layout_prefixes={},
        layout_exclusions={"~" * 16: ("~" * 14 + "99",)},
    )
    column = types.SimpleNamespace(name="patient", time_grain=None)
    written, _remarks = generation._spelled_off_the_real(column, facts, cells, ())  # type: ignore[arg-type]
    assert len(written) == len(cells) and all(written)
    assert len(set(written)) == len(set(cells))
    assert not set(written[400:]) & set(rare)
    assert all(len(cell) == 16 for cell in written[400:]), [len(cell) for cell in written[400:]]
