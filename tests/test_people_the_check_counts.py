"""Gate file of plan P4-D772 (version 0.1.1): the last check counts the patients of the twin and of the real table by the rule the twin was made by.

THE FAULTS, found by a reading before the fifth outside one. One rule said whose each row is (plan P4-D768), and the last
check kept it in part. It did not know the words the person had declared to mean no value: a thousand patients whose
second number was `-99` were ONE patient, whose list held every value of a column, and so did the twin's, so an honest twin
was refused whatever the seed, and one patient's facts on sixty people were let go. The rows without any number were one
patient there too, and refused honest twins the same way, as did one real patient of many more rows than the others, who holds
every test there is. The twin's own patients were counted by one column alone: where half of them have only the second number,
those were one patient, and ten copied courses among them passed. And a block of a long table joined a patient's numbers on the
rows of one test alone: a value of one patient, whose numbers another test's rows join, was published.

WHAT IT HOLDS, each red without the condition it names:
* a word declared for no value names nobody to the check, and an honest twin passes; it is never a real patient's number;
* the rows without a number, where they are more than any one patient has, are nobody's list in C3; where they may be one
  patient's they are one, whose course is found like another's; and so is any real patient's among the twin's own such rows;
* a list that anyone of as many rows would have is no one's own, nor are such days a course: a patient of four hundred rows beside
  patients of six, and one of three thousand;
* the twin's patients are joined by the columns that join the real ones, and never into more than a real patient is;
* a key's block counts the patients of the whole table.
Every table is invented here, at run time.
"""

from __future__ import annotations

import collections
import csv
import json
import pathlib
import random
import typing

import pytest

import reliability_battery as battery
import reliability_tables as tables
import test_few_rows_a_patient as few
import test_key_value as long_tables
import test_levels_few_people_hold as pl
from synthtwin import inside, installation, parsing, profile, reading, taxonomy, twin_checks

PEOPLE = 2100
VISITS = 6
COPIED = 10
FACTS_ON = 60
WARDS = ("north", "south", "east", "west", "burns", "eye", "short stay", "day unit")
PAYERS = ("fund a", "fund b", "fund c", "self", "none")
TESTS = tuple(f"{first}{second}" for first in ("sod", "pot", "chlor", "urat", "ferr") for second in ("ium", "ide", "ine", "ate"))
HEAD = ("patient_id", "empi", "age", "gender", "ward", "payer", "seen_on", "result", "pressure", "test")
BOTH = ("patient_id", "empi")
Named = typing.Callable[[random.Random, int, int], "tuple[str, str]"]
Rows = typing.List[typing.List[str]]


def _table(seed: int, named: Named, facts: "list[str] | None" = None, courses: "list[Rows] | None" = None, at: int = PEOPLE) -> Rows:
    """So many patients of six visits: four facts of the patient, and a day, two measurements and a test of each visit. ``named``
    writes the two numbers of a row; ``facts`` stand on the sixty patients before ``at`` in place of their own; ``courses`` are the
    visits of the last patients before ``at``."""
    draw = random.Random(seed)
    out: Rows = []
    for who in range(PEOPLE):
        own = [f"{draw.randrange(20, 89)}", draw.choice("MF"), draw.choice(WARDS), draw.choice(PAYERS)]
        if facts is not None and at - FACTS_ON <= who < at:
            own = facts
        seen = [[f"2019-{draw.randrange(1, 13):02d}-{draw.randrange(1, 29):02d}", f"{draw.gauss(50, 9):.1f}",
                 f"{draw.randrange(90, 150)}", draw.choice(TESTS)] for _visit in range(VISITS)]
        if courses is not None and at - len(courses) <= who < at:
            seen = courses[who - at + len(courses)]
        out += [[*named(draw, who, visit), *own, *seen[visit]] for visit in range(VISITS)]
    return out


def _whole(mark: str) -> Named:
    return lambda draw, who, visit: (f"P{mark}{10000 + who}", f"E{mark}{50000 + who}")


def _halves(mark: str) -> Named:
    return lambda draw, who, visit: (f"P{mark}{10000 + who}", "") if who < PEOPLE // 2 else ("", f"E{mark}{50000 + who}")


def _worded(word: str) -> "typing.Callable[[str], Named]":
    """The second half of the patients have a word in place of the second number."""
    return lambda mark: lambda draw, who, visit: (f"P{mark}{10000 + who}", f"E{mark}{50000 + who}" if who < PEOPLE // 2 else word)


def _unknown(many: int, word: str = "") -> "typing.Callable[[str], Named]":
    """The first so many patients have no number at all."""
    return lambda mark: lambda draw, who, visit: (word, "") if who < many else (f"P{mark}{10000 + who}", "")


def _written(path: pathlib.Path, rows: Rows, left_out: "tuple[str, ...]" = ()) -> str:
    kept = [place for place, name in enumerate(HEAD) if name not in left_out]
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow([HEAD[place] for place in kept])
        writer.writerows([[row[place] for place in kept] for row in rows])
    return f"{path}"


def _described(path: pathlib.Path, rows: Rows, words: "tuple[str, ...]", declared: int) -> str:
    """The description's part that says how many words were declared for no value and how many cells of a column they are; of a column
    of numbers, never which."""
    blocks = [{"name": name, "role": "identifier" if name in BOTH else "count",
               "missing_by_class": {"(blank)": sum(1 for row in rows if not row[place]),
                                    "(declared-missing)": sum(1 for row in rows if row[place] in words)}}
              for place, name in enumerate(HEAD)]
    text = json.dumps({"columns": blocks, "settings": {"declared_missing_values": {"n_declared": declared}}})
    assert not any(f'"{word}"' in text for word in words), "how many, never the word"
    path.write_text(text, encoding="utf-8", newline="\n")
    return f"{path}"


def _verdicts(outcome: twin_checks.Outcome) -> str:
    """`C3 C5` for a twin those two refuse; '' for one let go."""
    return " ".join(check.code for check in outcome.checks if not check.passed)


def _alone(real: Rows, at: int = -1) -> "list[str]":
    """The four facts of a real patient that no other holds."""
    held = collections.Counter(tuple(row[2:6]) for row in real[::VISITS])
    return [*[tuple(row[2:6]) for row in real[::VISITS] if held[tuple(row[2:6])] == 1][at]]


def _courses(real: Rows, first: int) -> "list[Rows]":
    return [[row[6:] for row in real[VISITS * who:VISITS * who + VISITS]] for who in range(first, first + COPIED)]


def _refused(folder: pathlib.Path, named: "typing.Callable[[str], Named]", twin: "typing.Callable[[str], Named]",
             persons: "tuple[str, ...]", word: str = "", first: int = 0, at: int = PEOPLE) -> "tuple[str, str, str, twin_checks.Outcome]":
    """What the check refuses of an honest twin, of one with a patient's facts on sixty people, and of one with ten patients' courses;
    those copied stand before ``first``, and what holds them before ``at``."""
    real = _table(1, named(""))
    given: "dict[str, typing.Any]" = {}
    if word:
        given["description"] = _described(folder / "t-profile.json", real, (word,), 1)
    left_out = tuple(name for name in BOTH if name not in persons)
    path = _written(folder / "t.csv", real, left_out)
    found = []
    for facts, courses in ((None, None), (_alone(real), None), (None, _courses(real, first))):
        found += [twin_checks.run_checks(
            path, _written(folder / "t-twin.csv", _table(2, twin("T"), facts, courses, at), left_out), person="patient_id",
            persons=persons, identifiers=persons, small_tables_refused=False, **given)]
    return _verdicts(found[0]), _verdicts(found[1]), _verdicts(found[2]), found[0]


@pytest.fixture()
def quick(monkeypatch: pytest.MonkeyPatch) -> None:
    """C2 reads four hundred rows and not twenty thousand: its measure is no part of this file."""
    monkeypatch.setattr(twin_checks, "QUERY_ROWS", 400)


# -- the words declared to mean no value ------------------------------------------------------------------------------


@pytest.mark.parametrize("word", ["-99", "Not registered"])
def test_a_declared_word_names_nobody_to_the_check(tmp_path: pathlib.Path, quick: None, word: str) -> None:
    """Half of the patients have `-99` for their second number. The twin's cells are blank there, as the program writes them.
    MUTANT: a word the check does not know, so they are one patient: the honest twin refused by C3, and the facts of one real
    patient on sixty people let go by C5."""
    honest, facts, courses, outcome = _refused(tmp_path, _worded(word), _worded(""), BOTH, word, first=1200)
    assert (honest, facts, courses) == ("", "C5", "C3")
    assert outcome.real_people == outcome.twin_people == PEOPLE


def test_the_word_is_read_as_a_blank_is(tmp_path: pathlib.Path, quick: None) -> None:
    """The very verdicts of the same table with nothing where the word stood."""
    blank = _refused(tmp_path, _worded(""), _worded(""), BOTH, first=1200)
    assert blank[:3] == ("", "C5", "C3") and blank[3].real_people == PEOPLE


def test_without_a_description_the_word_is_a_number_like_another(tmp_path: pathlib.Path, quick: None) -> None:
    """The check guesses at no word: of a twin without its files it reads what stands in the cells (a stated limit)."""
    outcome = _refused(tmp_path, _worded("-99"), _worded(""), BOTH, first=1200)[3]
    assert outcome.real_people == PEOPLE // 2 + 1


@pytest.mark.parametrize("seed", range(60))
def test_a_patients_number_is_never_taken_for_a_word(tmp_path: pathlib.Path, seed: int) -> None:
    """Random tables, one to four words declared, some never written, patients of very different numbers of rows. What the check
    takes for a word is one; a word on more rows than so many patients together have is found.
    MUTANT: the commonest text of the column taken, or the ones that make up the count in one of several ways."""
    draw = random.Random(seed)
    words = tuple(draw.sample(("-99", "none given", "UNKNOWN PATIENT", "9999", "x"), draw.randrange(1, 5)))
    cells: "list[str]" = []
    longest: "list[int]" = []
    for who in range(300):
        rows = draw.choice((1, 2, 7, 7, 7, 40, 200)) if who % 9 == 0 else draw.randrange(1, 9)
        longest += [rows]
        cells += [f"P{who:04d}"] * rows
    wrote = {word: draw.choice((0, 1, 7, 40, 200, 900, 5000)) for word in words}
    for word in words:
        cells += [draw.choice((word, word.upper(), f" {word}")) for _row in range(wrote[word])]
    cells += [""] * draw.randrange(50) + ["NA"] * draw.randrange(400)
    draw.shuffle(cells)
    table = pl._pool_table({"patient_id": cells, "ward": ["north"] * len(cells)})
    blocks = [{"name": "patient_id", "missing_by_class": {"(declared-missing)": sum(wrote.values())}}, {"name": "ward"}]
    path = tmp_path / "t-profile.json"
    path.write_text(json.dumps({"columns": blocks, "settings": {"declared_missing_values": {"n_declared": len(words)}}}),
                    encoding="utf-8", newline="\n")
    found = twin_checks._words_for_nothing(table, ("patient_id",), f"{path}")
    theirs = {parsing.folded(word) for word in words}
    assert found <= theirs
    others = sum(sorted(longest)[-len(words):]) + 400
    assert {parsing.folded(word) for word in words if wrote[word] > others} <= found
    assert twin_checks._words_for_nothing(table, ("patient_id",), "") == frozenset()
    assert twin_checks._words_for_nothing(table, ("ward",), f"{path}") == frozenset()


# -- the rows without a number ----------------------------------------------------------------------------------------


@pytest.mark.parametrize("many", [84, 252, 1050])
def test_rows_without_a_number_are_nobodys_list(tmp_path: pathlib.Path, quick: None, many: int) -> None:
    """The rows of 84, 252 or 1,050 patients nobody registered hold every test and every pressure there is, and of the last every day
    of the year, and so do the twin's. MUTANT: they are one patient whose lists are judged by those of patients of six rows: every
    honest twin is refused. The copied courses stand under a number."""
    honest, facts, courses, outcome = _refused(tmp_path, _unknown(many), _unknown(many), ("patient_id",), first=1200)
    assert (honest, facts, courses) == ("", "C5", "C3")
    assert outcome.real_people == PEOPLE - many + 1, "one unknown patient to every other count"


def test_rows_without_a_number_may_hold_what_no_other_row_does(tmp_path: pathlib.Path, quick: None) -> None:
    """The 84 patients nobody registered were seen elsewhere, where the tests have names of their own; so were the twin's.
    MUTANT: they are one patient, whose list of those names nobody else could have."""
    def elsewhere(seed: int, mark: str) -> Rows:
        draw = random.Random(900 + seed)
        rows = _table(seed, _unknown(84)(mark))
        for row in rows[:84 * VISITS]:
            row[HEAD.index("test")] = draw.choice(("outside a", "outside b", "outside c", "outside d"))
        return rows

    path = _written(tmp_path / "t.csv", elsewhere(1, ""), ("empi",))
    for seed in (2, 3):
        assert _verdicts(twin_checks.run_checks(
            path, _written(tmp_path / "t-twin.csv", elsewhere(seed, "T"), ("empi",)), person="patient_id", persons=("patient_id",),
            identifiers=("patient_id",), small_tables_refused=False)) == ""


def test_one_patients_course_on_the_rows_without_a_number_is_found(tmp_path: pathlib.Path, quick: None) -> None:
    """The twin's only rows without a number are one real patient's visits. MUTANT: the twin's rows without a number left out too."""
    real = _table(1, _unknown(84)(""))
    twin = _table(2, _whole("T"), None, _courses(real, 1200)[:1])
    for row in twin[-VISITS:]:
        row[0] = ""
    outcome = twin_checks.run_checks(
        _written(tmp_path / "t.csv", real, ("empi",)), _written(tmp_path / "t-twin.csv", twin, ("empi",)), person="patient_id",
        persons=("patient_id",), identifiers=("patient_id",), small_tables_refused=False)
    assert _verdicts(outcome) == "C3"


@pytest.mark.parametrize("numbered", [True, False])
def test_the_one_patient_nobody_registered_is_a_patient(tmp_path: pathlib.Path, quick: None, numbered: bool) -> None:
    """One patient of six visits has no number. An honest twin passes; their course copied, under a number or without one, is found.
    MUTANT: every row without a number nobody's, however few."""
    real = _table(1, _unknown(1)(""))
    path = _written(tmp_path / "t.csv", real, ("empi",))
    copied = _table(2, _unknown(1)("T"), None, _courses(real, 0)[:1] if numbered else None)
    if not numbered:
        for row in range(VISITS):
            copied[row][6:] = real[row][6:]
    said = [_verdicts(twin_checks.run_checks(
        path, _written(tmp_path / "t-twin.csv", twin, ("empi",)), person="patient_id", persons=("patient_id",),
        identifiers=("patient_id",), small_tables_refused=False)) for twin in (_table(2, _unknown(1)("T")), copied)]
    assert said == ["", "C3"]


# -- a patient of many more rows than the others ----------------------------------------------------------------------


def _many_rows(seed: int, mark: str, many: int, visits: "Rows | None" = None) -> Rows:
    """The table of patients of six visits, and one more of four hundred, as months in hospital beside short visits have, or of thousands, as
    the one number a laboratory files its control samples under; ``visits``, that patient's in place of drawn ones."""
    draw = random.Random(seed + 50)
    rows = _table(seed, _whole(mark))
    own = [f"P{mark}99999", f"E{mark}99999", f"{60 + seed}", "F", WARDS[seed], PAYERS[seed]]
    drawn = [[f"2019-{draw.randrange(1, 13):02d}-{draw.randrange(1, 29):02d}", f"{draw.gauss(50, 9):.1f}", f"{draw.randrange(90, 150)}",
              draw.choice(TESTS)] for _visit in range(many)]
    return rows + [[*own, *seen] for seen in (drawn if visits is None else visits)]


@pytest.mark.parametrize("many", [400, 3000])
def test_the_list_of_a_patient_of_many_rows_is_not_their_own(tmp_path: pathlib.Path, quick: None, many: int) -> None:
    """One patient of four hundred rows holds every test there is, and so does the twin's: refused whatever the seed. One of three
    thousand holds every day of the year too. That patient's visits copied are refused for their days or their results. MUTANTS: a
    list judged by the lists of patients of six rows; and so the days."""
    real = _many_rows(1, "", many)
    said = []
    for visits in (None, [row[6:] for row in real[-many:]]):
        outcome = twin_checks.run_checks(
            _written(tmp_path / "t.csv", real, ("empi",)), _written(tmp_path / "t-twin.csv", _many_rows(2, "T", many, visits), ("empi",)),
            person="patient_id", persons=("patient_id",), identifiers=("patient_id",), small_tables_refused=False)
        said += [_verdicts(outcome)]
    assert said[0] == "" and "C3" in said[1], said


def test_how_likely_a_list_is_for_a_person_of_as_many_rows() -> None:
    """Held to what it says, dealt four thousand times: never below that, and at most 2.6 times it (plan P4-D776); a value nobody else
    has makes a list one person's own whatever their rows, and a common value left out makes it as unlikely as their rows are many.
    MUTANT: the person's own rows counted among the others'."""
    draw = random.Random(3)
    others = [(unit, draw.choice((1, 1, 1, 2, 2, 3, 4, 5))) for unit in range(1, 301) for _row in range(8)]
    asked: "dict[str, tuple[list[int], int]]" = {
        "all": ([1, 2, 3, 4, 5], 30), "four": ([1, 2, 3, 4], 12), "short": ([1, 2], 6), "rare": ([1, 2, 3, 4, 5, 9], 400), "lacks": ([2, 3, 4, 5], 200)}
    for name in asked:
        values, rows = asked[name]
        mine = [(0, values[at % len(values)]) for at in range(rows)]
        lines = mine + others
        units, items = [unit for unit, _item in lines], [item for _unit, item in lines]
        own = {unit: {item for whose, item in lines if whose == unit} for unit in (0, 1)}
        shares, every_ones_rows, _falls = twin_checks._others_shares(units, items, {0: own[0]}, {0: {0}}, {unit: unit for unit in range(301)})
        assert every_ones_rows[0] == rows
        found = twin_checks._just_these(shares[0], rows)
        dealt = sum({draw.choice(others)[1] for _row in range(rows)} == set(values) for _time in range(4000)) / 4000
        assert dealt - 0.05 < found < 2.6 * dealt + 0.05, (name, found, dealt)
        assert (found == 0.0) is (name == "rare") and (name != "lacks" or found < 1e-20)
    assert twin_checks._times_itself(0.5, 10) == 0.5 ** 10 and twin_checks._times_itself(0.3, 0) == 1.0


# -- the twin's own patients ------------------------------------------------------------------------------------------


def test_the_twins_patients_are_joined_as_the_real_ones_are(tmp_path: pathlib.Path, quick: None) -> None:
    """Half of the patients have the one number and half the other. What is copied stands on patients of the second half.
    MUTANT: the twin's patients counted by the one column that joins the most rows: 1,051 people, and both leaks let go."""
    honest, facts, courses, outcome = _refused(tmp_path, _halves, _halves, BOTH, first=1200)
    assert (honest, facts, courses) == ("", "C5", "C3")
    assert outcome.real_people == outcome.twin_people == PEOPLE


def test_second_numbers_drawn_apart_from_the_first_join_nobody(tmp_path: pathlib.Path, quick: None) -> None:
    """A twin whose second number follows no first: joined by it, the whole twin is one patient, and no copy is ever found.
    MUTANT: every key joins, whatever it makes."""
    def apart(mark: str) -> Named:
        return lambda draw, who, visit: (f"P{mark}{10000 + who}", f"E{mark}{50000 + draw.randrange(PEOPLE)}")

    honest, facts, courses, outcome = _refused(tmp_path, _whole, apart, BOTH, first=1200)
    assert (honest, facts, courses) == ("", "C5", "C3")
    assert outcome.twin_people == PEOPLE


def test_a_twin_is_joined_only_where_the_real_table_is() -> None:
    """The columns, and whether a key of any names a patient, are the real table's: its patients, and each one's most different numbers."""
    names = ("patient_id", "empi")
    real = {"patient_id": [f"P{row // 4}" for row in range(4800)], "empi": [f"E{(row + 1) // 4}" if row < 8 else f"E{100 + row // 4}" for row in range(4800)]}
    table = pl._pool_table(real)
    side = twin_checks._new_side(4800)
    people = twin_checks._number_people(side, real["patient_id"])
    joined = twin_checks._join_people(side, table, 0, names, people)
    assert people == 1200 and joined == 1199 and side.unit[:9] == [0] * 8 + [1]


# -- a block of a long table ------------------------------------------------------------------------------------------


def _long(joined: bool) -> reading.Table:
    """A small long table of measurements, and one patient more of 44 rows, a pulse of 987 on every other one. ``joined``: their
    first number changes at each pulse and their second at each temperature, so that only the rows of BOTH make them one patient."""
    header, lines = long_tables._small_long(400)
    out: "dict[str, list[str]]" = {name: [] for name in ("person_id", "empi", *header[1:])}
    for person, key, value in lines:
        for name, cell in zip(out, (person, f"E{person[1:]}", key, value)):
            out[name] += [cell]
    for row in range(44):
        first, second = (row // 2, (row + 1) // 2) if joined else (0, 0)
        for name, cell in zip(out, (f"Q{90000 + first}", f"E{90000 + second}", *(("temp_c", "36.9") if row % 2 else ("pulse", "987")))):
            out[name] += [cell]
    return pl._pool_table(out)


def test_a_tests_block_counts_the_patients_of_the_whole_table(monkeypatch: pytest.MonkeyPatch) -> None:
    """MUTANT: a patient's numbers joined on the rows of the one measurement: 22 rows of one patient were 22 people, and their value
    stood in the description as the largest of all."""
    monkeypatch.setattr(parsing, "TABLE_PEOPLE_FLOOR", 100)
    blocks = []
    for joined in (True, False):
        document = profile.build_document(
            _long(joined), taxonomy.Settings(small_cell_floor=11, person_columns=("empi", "person_id")), ["person_id", "empi"],
            subjects=["person_id", "empi"], top_code=True, harbor_year=taxonomy.SAFE_HARBOR_REFERENCE_YEAR, keyed_kept=[])
        columns = typing.cast("list[dict[str, typing.Any]]", document["columns"])
        by_key = next(block for block in columns if block["name"] == "item_value")["by_key"]
        blocks += [{f"{entry['key']}": entry["block"] for entry in by_key["key_blocks"]}]
    assert set(blocks[0]) >= {"pulse", "temp_c", "glucose_mg"}
    assert "987" not in json.dumps(blocks[1]["pulse"]), "one patient's value, under one number"
    assert blocks[0] == blocks[1]


# -- the whole way, through the commands ------------------------------------------------------------------------------


def test_an_honest_twin_of_a_table_with_a_declared_word_leaves(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Described with `--missing-value -99`, twinned and checked as a person does it. MUTANT: version 0.1.1 before plan P4-D772,
    which refused this twin and every other seed's, where 0.1.0 let it go."""
    rows = [row for each in range(3) for row in _table(5 + each, _worded("-99")(f"{each}"))][:parsing.TABLE_ROW_FLOOR + 400]
    folder = tmp_path / "product"
    places = inside.Places(folder / "installation" / "synthtwin" / "inside", (), (), installation.system_name(), ())
    command, answered = battery.command, battery.truthful
    monkeypatch.setattr("synthtwin.cli._INSIDE_RECORD_SHIPPED", True)
    monkeypatch.setattr(inside, "default_places", lambda: places)
    monkeypatch.setitem(tables.FILES, "FEW", "worded.csv")
    monkeypatch.setitem(tables.KNOWS, "FEW", {"result": "measurement", "pressure": "measurement", "test": "code"})
    monkeypatch.setitem(tables.AGES, "FEW", ("age",))
    monkeypatch.setitem(tables.PERSON, "FEW", "patient_id")
    monkeypatch.setattr(battery, "truthful", lambda table, column, choices, people: (
        "identifier" if column in BOTH and "identifier" in choices else answered(table, column, choices, people)))
    monkeypatch.setattr(battery, "command", lambda argv, below: command(
        [*argv, "--missing-value", "-99"] if argv[0] == "profile" else argv, below))
    product = battery.make_twins(folder, "FEW", few._written(",".join(HEAD), rows), (0,), False)
    assert product.twins, product.errors
    described = json.loads((folder / "out" / "worded-profile.json").read_text(encoding="utf-8"))
    empi = next(block for block in described["columns"] if block["name"] == "empi")
    assert empi["missing_by_class"]["(declared-missing)"] == sum(1 for row in rows if row[1] == "-99")
    assert described["settings"]["declared_missing_values"]["n_declared"] == 1 and described["settings"]["person_columns"] == ["empi", "patient_id"]
    assert not any('"-99"' in path.read_text(encoding="utf-8", errors="ignore") for path in (folder / "out").iterdir()), "a word of the second number alone stands in no file"
    with battery.installed(folder):
        code, said = battery.command(["check", f"{folder / 'table' / 'worded.csv'}", "--out-dir", f"{folder / 'out'}"], False)
    assert code == 0, said
