"""Gate file of plan P4-D780 (version 0.1.1): the last check reads the ages of both tables, and the numbers few people have, as the twin writes them.

THE FAULT, in version 0.1.0 as well. A twin writes every patient of 90 or older as 90, as the law has it, and the real table has them at 90, 91
and so on to 103. C1, C2, C3 and C5 read the real ages as they are. So the real age 90 was one that few people have, all of the twin's oldest
patients stood on it, and twins that had copied nobody were refused: in a clinic of 4,000 patients, 148 of them of 90 or older, two twins of two.
And the other way round: a real patient of 97, copied with every visit under a new number and the age 90, had no equal row, no nearest record and
no combination of facts, for in the real table that patient is 97.

WHAT IT HOLDS, each red without the condition it names:
* a twin that copied nobody passes, with a description beside it and without;
* patients past 89 copied with the age 90 are found: by whole rows, by their visits and by their facts;
* ages in months, weeks and days, with a unit, in words and in groups, and a year of birth that shows 90 or more, are read as the description's own
  reader reads them, in both tables; so are ages few people have, at the ends and inside, and numbers joined with their neighbours;
* where too few people are past 89 to stand by themselves, what the real table's people settle holds for the twin's cells too;
* a date of birth that shows 90 or more is one of 1937, the year the twin writes for them all with a day made up;
* what the twin itself writes stands as it is, however it is spelled; a table of nobody past 89 is read as it was;
* the fourth check still reads the cells as they are: an age of 97 in the twin is refused;
* a description of another table says nothing here.
Every table is invented here, at run time.
"""

from __future__ import annotations

import datetime
import json
import pathlib
import random
import typing

import pytest

from synthtwin import canonical, chain, parsing, taxonomy, twin_checks

import check_tables as made
import test_ages_few_people_have_inside as few
import test_every_number_of_a_patient as numbered

WARDS, PAYERS = ("heart", "surgery", "births", "eye"), ("public", "fund a", "fund b", "self")
VISITS = ["patient_id", "age", "gender", "systolic"]
CODES = ["patient_id", "age", "gender", "ward", "diagnosis"]
ONCE = ["patient_id", "age", "gender", "weight_kilos", "systolic"]
FACTS = ["patient_id", "age", "gender", "ward", "payer", "weight_kilos", "systolic"]
ANSWERS = {"patient_id": "identifier", "gender": "no", "ward": "no", "payer": "no", "diagnosis": "code"}
FLOOR = {"small_cell_floor": 11}
TOLD: "dict[str, dict[str, object]]" = {"age": {"top_coded": 90, "top_category_pooled": 0}}


def _clinic(seed: int, mark: str, head: "list[str]", people: int = 1500, share: float = 0.05) -> "list[list[str]]":
    """So many patients of 20 to 89 years, all ages alike, and the ``share`` of them of 90 to 103, five visits each: a pressure, or a ward and
    a diagnosis; or one visit with a weight and a pressure; or two, with a ward, an insurance and a weight that stay."""
    draw = random.Random(seed)
    rows: "list[list[str]]" = []
    for at in range(people):
        age = draw.randrange(90, 104) if draw.random() < share else draw.randrange(20, 90)
        gender, ward, own = draw.choice("FM"), draw.choice(WARDS), draw.gauss(0, 9)
        kept = [ward, draw.choice(PAYERS), str(round(draw.gauss(74, 16)))] if head is FACTS else []
        for _visit in range(1 if head is ONCE else 2 if head is FACTS else 5):
            if head is CODES:
                more = [ward, f"{draw.choice('EIJKN')}{draw.randrange(10, 40)}"]
            else:
                more = [str(round(105 + 0.4 * age + own + draw.gauss(0, 11)))]
            rows += [[f"{mark}{100000 + at}", str(age), gender, *kept, *([str(round(draw.gauss(74, 16)))] if head is ONCE else []), *more]]
    return rows


def _written(rows: "list[list[str]]") -> "list[list[str]]":
    """The rows as a twin writes them: everybody of 90 or older is 90."""
    return [[row[0], str(min(90, int(row[1]))), *row[2:]] for row in rows]


def _with_the_oldest_of(twin: "list[list[str]]", real: "list[list[str]]", people: int) -> "list[list[str]]":
    """The twin, its last patients taken out for so many real ones of 91 or older, under new numbers and with the age 90."""
    oldest = sorted({row[0] for row in real if int(row[1]) > 90})[:people]
    assert len(oldest) == people
    last = set(sorted({row[0] for row in twin})[-people:])
    return [row for row in twin if row[0] not in last] + _written([[f"T9{row[0][1:]}", *row[1:]] for row in real if row[0] in set(oldest)])


def _judged(
    folder: pathlib.Path, head: "list[str]", real: "list[list[str]]", twin: "list[list[str]]", said: "dict[str, dict[str, object]] | None" = TOLD,
) -> twin_checks.Outcome:
    """The five checks of the twin beside a description with what is ``said`` of some columns; None: beside one that says nothing of any."""
    answers = {name: ANSWERS[name] for name in head if name in ANSWERS}
    if said is None:
        return made.checked(folder, head, real, twin, answers, person="patient_id")
    real_path, twin_path = made.write(folder / "table.csv", head, real), made.write(folder / "twin.csv", head, twin)
    questions = made.answered(real_path, answers)
    described = pathlib.Path(questions.replace("-questions.json", "-profile.json"))
    described.write_text(_description(head, said), encoding="utf-8", newline="\n")
    return twin_checks.run_checks(
        real_path, twin_path, person="patient_id", small_tables_refused=False, questions=questions, description=f"{described}",
    )


def _description(head: "list[str]", said: "dict[str, dict[str, object]]") -> str:
    blocks = [{"name": name, "role": "count", **(said[name] if name in said else {})} for name in head]
    return json.dumps({"columns": blocks, "settings": FLOOR})


def _why(outcome: twin_checks.Outcome) -> "list[object]":
    return [made.lines_of(outcome, code) for code in made.failed(outcome)]


# -- twins that copied nobody, and twins that did ---------------------------------------------------------------------


@pytest.mark.parametrize("said", [pytest.param(TOLD, id="described"), pytest.param(None, id="no description")])
@pytest.mark.parametrize(("head", "seed"), [(VISITS, 11), (VISITS, 34), (CODES, 1), (CODES, 13), (CODES, 18)])
def test_a_twin_that_copied_nobody_passes_though_all_its_oldest_are_90(tmp_path, head, seed, said):
    """Red before, by C1 or by C3: so many of the twin's rows held an age that few real people have."""
    real, twin = _clinic(seed, "P", head), _written(_clinic(1000 + seed, "T", head))
    outcome = _judged(tmp_path, head, real, twin, said)
    assert made.failed(outcome) == [], _why(outcome)


@pytest.mark.parametrize(("head", "people", "copied", "by", "seed"), [(ONCE, 3000, 60, "C1", 1), (VISITS, 3000, 12, "C3", 3), (FACTS, 2000, 70, "C5", 1)])
def test_patients_past_89_copied_as_90_are_found(tmp_path, head, people, copied, by, seed):
    """Rows, visits and facts of real patients of 91 to 103 under new numbers, each with the age 90: C1, C3 and C5 met none of them, for no real
    patient of 90 has them. The twin without them passes."""
    real, twin = _clinic(seed, "P", head, people), _written(_clinic(1000 + seed, "T", head, people))
    assert by not in made.failed(_judged(tmp_path, head, real, twin))
    outcome = _judged(tmp_path, head, real, _with_the_oldest_of(twin, real, copied))
    assert by in made.failed(outcome), made.lines_of(outcome, by)


def test_a_column_left_empty_hides_nobody_past_89(tmp_path):
    """The second look, without a column that the twin leaves empty (plan P4-D777), reads the ages so too: sixty rows of patients of 91 to 103
    whose gender is not in the twin. MUTANT: the columns folded once more as they stand."""
    real, twin = _clinic(1, "P", ONCE, 3000), _written(_clinic(1001, "T", ONCE, 3000))
    twins = [[[*row[:2], "", *row[3:]] for row in rows] for rows in (twin, _with_the_oldest_of(twin, real, 60))]
    assert made.failed(_judged(tmp_path, ONCE, real, twins[0])) == []
    outcome = _judged(tmp_path, ONCE, real, twins[1])
    assert "C1" in made.failed(outcome), made.lines_of(outcome, "C1")


def test_the_fourth_check_reads_the_ages_as_they_stand(tmp_path):
    """One cell of 97 in the twin: C4 looks for an age past 90 in the twin's own cells, and reads no 90 for it."""
    real, twin = _clinic(4, "P", VISITS), _written(_clinic(1004, "T", VISITS))
    twin[7] = [twin[7][0], "97", *twin[7][2:]]
    outcome = _judged(tmp_path, VISITS, real, twin)
    assert "C4" in made.failed(outcome) and "Age column age: 1 twin cells past 90." in made.lines_of(outcome, "C4"), _why(outcome)


def test_nobody_past_89_and_the_table_is_read_as_it_was(tmp_path):
    """Line for line the report beside a description that says nothing of the ages; one of another table is no description of this one."""
    real, twin = _clinic(5, "P", CODES, 600, 0.0), _clinic(1005, "T", CODES, 600, 0.0)
    plain = _judged(tmp_path, CODES, real, twin, {})
    assert _judged(tmp_path, CODES, real, twin).checks == plain.checks == _judged(tmp_path, CODES, real, twin, None).checks
    path = tmp_path / "other-profile.json"
    path.write_text(_description([name for name in CODES if name != "ward"], TOLD), encoding="utf-8", newline="\n")
    assert twin_checks._written_described(f"{path}", CODES) is None


# -- the column as the description's own reader reads it ----------------------------------------------------------------

# ...1,120 patients of 20 to 89 years, sixteen of each age, and seventy of 90 to 103.
AGES = [20 + who % 70 for who in range(1120)] + [90 + who % 14 for who in range(70)]
FORMS: "dict[str, tuple[str, list[int], typing.Callable[[int, int], str]]]" = {
    "years": ("age", AGES, lambda age, who: f"{age}"),
    "with a unit": ("age", AGES, lambda age, who: f"{age} yrs"),
    "in words": ("age", AGES, lambda age, who: f"Age {age}"),
    "months": ("age_in_months", AGES, lambda age, who: f"{12 * age}"),
    "weeks": ("age_in_weeks", AGES, lambda age, who: f"{52 * age + age // 5 + who % 5}"),
    "days": ("age_in_days", AGES, lambda age, who: f"{int(365.25 * age)}"),
    "groups": ("age_group", AGES, lambda age, who: f"{age // 5 * 5}-{age // 5 * 5 + 4}"),
    "a year of birth": ("birth_year", AGES, lambda age, who: f"{taxonomy.SAFE_HARBOR_REFERENCE_YEAR - age}"),
    "six past 89": ("age", AGES[:1120] + [90, 91, 94, 97, 99, 101], lambda age, who: f"{age}"),
    "ages of few people inside": ("age", few._ages(few.INSIDE) + [91, 93, 95, 97] * 5, lambda age, who: f"{age}"),
    "ages of few people everywhere": ("age", few._ages({**few.INSIDE, **few.AT_THE_ENDS}), lambda age, who: f"{age}"),
    "ages joined with their neighbours": ("age", few._spread(101), lambda age, who: f"{age}"),
    "weights joined with their neighbours": (
        "weight_kilos", [round(random.Random(who).gauss(80, 13)) for who in range(1200)], lambda weight, who: f"{weight}"),
}


@pytest.fixture()
def large(monkeypatch: pytest.MonkeyPatch) -> None:
    """Tables of a thousand rows are described as those of twenty thousand are: ages past 89 of fewer than eleven people go to the oldest below."""
    monkeypatch.setattr(parsing, "TABLE_ROW_FLOOR", 1000)


def _columns(form: str) -> "tuple[str, dict[str, list[str]]]":
    """The table of a form: two rows a patient, the column of ages, years or weights, and a pressure."""
    name, ages, spelled = FORMS[form]
    draw = random.Random(2)
    rows = [(f"P{100000 + who}", spelled(age, who), f"{draw.randrange(95, 160)}") for who, age in enumerate(ages) for _visit in range(2)]
    return name, {"patient_id": [row[0] for row in rows], name: [row[1] for row in rows], "systolic": [row[2] for row in rows]}


def _read_by_the_check(
    folder: pathlib.Path, name: str, columns: "dict[str, list[str]]", twin: "list[str]", description: str
) -> "tuple[list[str], list[str], twin_checks._Written | None]":
    """The column as C1, C2, C3 and C5 read it in the table and in a twin of these cells, and how it is written."""
    head = list(columns)
    path = folder / "table-profile.json"
    path.write_text(description, encoding="utf-8", newline="\n")
    sides = [
        twin_checks._read(made.write(folder / f"{side}.csv", head, [list(row) for row in zip(*cells)]), "names")
        for side, cells in (("table", columns.values()), ("twin", ({**columns, name: twin}).values()))
    ]
    written = twin_checks._written_described(f"{path}", head)
    assert written is not None
    at = head.index(name)
    if at not in written:
        return columns[name], twin, None
    read = []
    for table, ours in zip(sides, (True, False)):
        cells = twin_checks.reading.column_values(table, at)
        plan = twin_checks._kind_of(twin_checks.ColumnPlan(name), cells)
        as_it_is = twin_checks._read_cells(plan, cells, False)
        read += [twin_checks._read_as_written(table, at, written[at], as_it_is, ours, twin_checks._counted_in(sides[0], written))]
    return read[0], read[1], written[at]


@pytest.mark.parametrize("form", list(FORMS))
def test_every_form_is_read_as_its_own_description_reads_it(tmp_path, large, form):
    """The real column stands as the step that described it wrote it (`profile.banded_as_described` and `chain.described_cells`), and a twin of the
    same people written so reads the same, twice. MUTANTS: ages alone; the ends without the ages inside; the pool counted in the twin."""
    name, columns = _columns(form)
    document = numbered._described(columns)
    block = numbered._block(document, name)
    description = canonical.serialize(document)
    real, _same, written = _read_by_the_check(tmp_path, name, columns, columns[name], description)
    assert _same == real, "a real patient's own cell in the twin stands as the real one"
    assert written is not None and real != columns[name], (form, block["role"])
    shown = sorted(set(real))
    assert len(shown) < len(set(columns[name]))
    # ...what the twin writes stands as it is, and so does the same number with a point where the column holds bare numbers.
    again = _read_by_the_check(tmp_path, name, columns, real, description)
    assert again[1] == real
    if all(cell.isdigit() and cell[0] != "0" for cell in real):
        pointed = _read_by_the_check(tmp_path, name, columns, [f"{cell}.0" for cell in columns[name]], description)[1]
        assert [float(cell) for cell in pointed] == [float(cell) for cell in real], "97.0 is 97"
    if "top_coded" in block:
        table = numbered.pl._pool_table(columns)
        declared = {"code": False, "measurement": False, "decimal_comma": False}
        settings = taxonomy.Settings(small_cell_floor=11, person_columns=("patient_id",))
        assert written.joined is not None or real == chain.described_cells(table, 1, block, settings, declared, "")


def test_what_the_real_people_settle_holds_for_the_twin(tmp_path, large):
    """Six real patients are past 89: too few for a 90 of their own, so the description writes them as 89, and a twin that holds a 90 on fifty
    people is read as the real table is. MUTANT: the twin's people counted, who are many."""
    name, columns = _columns("six past 89")
    description = canonical.serialize(numbered._described(columns))
    twin = ["90" if at < 100 else cell for at, cell in enumerate(columns[name])]
    real, read, _written_so = _read_by_the_check(tmp_path, name, columns, twin, description)
    assert set(real[-12:]) == {"89"} and set(read[:100]) == {"89"}


# -- dates of birth ---------------------------------------------------------------------------------------------------

# The last year of birth that shows an age of 90 or more, and the one a twin writes for them all.
CUT = taxonomy.year_cutoff(taxonomy.SAFE_HARBOR_REFERENCE_YEAR)
BORN = ["patient_id", "born", "gender", "weight_kilos", "systolic", "pulse"]


def _births(seed: int, mark: str, people: int = 3000) -> "list[list[str]]":
    """So many patients of one visit, one in twenty of them of 91 to 104 years."""
    draw = random.Random(seed)
    rows: "list[list[str]]" = []
    for at in range(people):
        year = CUT - draw.randrange(1, 15) if draw.random() < 0.05 else CUT + draw.randrange(1, 68)
        born = datetime.date(year, 1, 1) + datetime.timedelta(draw.randrange(365))
        pressure = round(105 + 0.4 * (CUT + 90 - year) + draw.gauss(0, 14))
        rows += [[f"{mark}{100000 + at}", f"{born}", draw.choice("FM"), str(round(draw.gauss(74, 16))), str(pressure), str(round(draw.gauss(76, 11)))]]
    return rows


def _born_as_written(rows: "list[list[str]]", seed: int) -> "list[list[str]]":
    """The rows as a twin writes them: the year of birth kept, `CUT` for whoever is born by then, the month and the day made up."""
    draw = random.Random(seed)
    return [[row[0], f"{datetime.date(max(CUT, int(row[1][:4])), 1, 1) + datetime.timedelta(draw.randrange(365))}", *row[2:]] for row in rows]


@pytest.mark.parametrize("seed", [2, 5])
def test_patients_born_early_enough_to_be_90_are_found(tmp_path, seed):
    """Thirty whole rows of patients of 91 to 104 under new numbers, their births of the cut's year on made-up days: they were no equal rows, and lay
    eleven years and more from the real ones, so that all five checks let them go. The twin without them passes."""
    real, twin = _births(seed, "P"), _born_as_written(_births(1000 + seed, "T"), seed)
    assert made.failed(_judged(tmp_path, BORN, real, twin, {})) == []
    oldest = [row for row in real if int(row[1][:4]) < CUT][:30]
    copied = _born_as_written([[f"T9{row[0][1:]}", *row[1:]] for row in oldest], seed + 1)
    outcome = _judged(tmp_path, BORN, real, twin[:-30] + copied, {})
    assert "C1" in made.failed(outcome), _why(outcome)


@pytest.mark.parametrize("spelled", ["%Y-%m-%d", "%Y-%m-%d 00:00:00", "%m/%d/%Y", "%d-%b-%Y"])
def test_births_that_show_90_or_more_are_one_birth(tmp_path, spelled):
    """However the days are written: every birth up to the end of the cut's year stands as the latest real one of them, in the table and in the twin;
    every other stands as it is; and a table without one is the very list. MUTANT: the year after the cut taken in."""
    early = [datetime.date(CUT - 14, 3, 14), datetime.date(CUT - 3, 11, 2), datetime.date(CUT, 12, 30)]
    later = [datetime.date(CUT + 1, 1, 1)] + [datetime.date(CUT + 2 + at, 5, 4) for at in range(40)]
    real = [day.strftime(spelled) for day in early + later]
    twin = [day.strftime(spelled) for day in [datetime.date(CUT, 12, 31), datetime.date(CUT, 1, 1), datetime.date(CUT - 20, 6, 6)] + later]
    shown = []
    written = None
    for side, cells in (("table", real), ("twin", twin)):
        table = twin_checks._read(made.write(tmp_path / f"{side}.csv", ["born"], [[cell] for cell in cells]), "names")
        plan = twin_checks._kind_of(twin_checks.ColumnPlan("born"), cells)
        assert plan.kind == twin_checks.KIND_DATE
        read = twin_checks._read_cells(plan, cells, False)
        written = written or twin_checks._born_early(cells, read)
        assert written is not None
        shown += [twin_checks._read_as_written(table, 0, written, read, side == "table")]
    assert shown == [[real[2]] * 3 + real[3:]] * 2
    kept = real[3:]
    assert twin_checks._born_early(kept, twin_checks._read_cells(plan, kept, False)) is None
