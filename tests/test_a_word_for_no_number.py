"""A WORD FOR NO NUMBER NAMES NOBODY, ON EVERY SIDE (plan P4-D772, part 7; version 0.1.1).

THE DEFECT. Statistical programs write `NA` for an empty cell. Where it stood for the patient's number, the private record
read it as nobody (plan P4-D770) and the generator, reading its own cells again, as ONE patient of all those rows. The two
no longer agreed on how many rows a patient has, so the twin's rows were dealt again: of 2,100 patients of ten visits each,
864 had 17, 643 had 8 and 593 had 7, and `NA` stood on 17 rows and not on 3,000. The last check passed, and nothing said so.
Version 0.1.0 kept the patients. The dates zone took the word for a patient too, whose thousands of visits a few minutes
apart went into every patient's gaps, in both versions.

THE RULE. A cell names somebody or nobody by one reading, `parsing.is_missing_text`, the one the people are counted by
(`profile.subject_keys`), in the table and in the twin's own cells: a table with a word and the same table with empty cells
have one private record and one twin, but for the spelling in those cells. That is what is compared here, cell by cell. A word that a
person declares to mean no value is one of them; the twin writes an empty cell for it, and gave it to one of its patients.

And the last check says it where the twin's patients have other numbers of rows than the real ones: a line, and no verdict.

Every table is invented here from its seed at run time; nothing is committed.
"""

from __future__ import annotations

import collections
import dataclasses
import datetime
import pathlib
import random
import types
import typing

import pytest

import reliability_battery as battery
import test_few_rows_a_patient as few
from synthtwin import (
    cli,
    generation,
    inside_dates,
    inside_keyed,
    inside_levels,
    inside_links,
    inside_relations,
    inside_trajectories,
    parsing,
    profile,
    twin_checks,
    twinstore,
)

WORDS = ("NA", "N/A", "null", "None", "NaN", "#N/A", "--", "?", ".", " na ", "NaT")
PATIENTS, VISITS, NOBODY = 2050, 10, 260
WARDS = ("north", "south", "east", "west", "burns", "eye")


# -- each reader of a patient's cell ----------------------------------------------------------------------------------


def _cells(word: str) -> "list[str]":
    return ["P1", word, "P1", "P2", word, "P3", "P2", word]


@pytest.mark.parametrize("word", WORDS)
def test_every_reader_of_a_patients_cell_reads_a_word_as_an_empty_one(word: str) -> None:
    """MUTANTS: the condition taken out of any one of these readers."""
    said, blank = _cells(word), _cells("")
    assert inside_relations.persons_of(said) == inside_relations.persons_of(blank)
    assert inside_relations.stay_rows(said) == inside_relations.stay_rows(blank)
    owners = [0, 0, 0, 1, 1, 2, 1, 2]
    assert inside_relations.stays_under(said, owners) == inside_relations.stays_under(blank, owners)
    assert inside_trajectories._patients_of(said) == inside_trajectories._patients_of(blank)
    assert inside_trajectories.first_rows(said) is None
    assert inside_keyed._persons(said) == inside_keyed._persons(blank)
    assert not inside_keyed._repeats([word, word, "P1"])
    assert inside_links.persons_in(said) == inside_links.persons_in(blank)
    assert parsing.cells_that_name(said) == blank
    # ...and a stay's number, or a word for none, that two patients share is told apart as before
    shared = ["V1", word, "V1", word]
    apart = inside_relations.stays_apart(shared, [0, 0, 1, 1])
    assert apart is not None and apart[1] == apart[3] == word and apart[0] != apart[2]


@pytest.mark.parametrize("word", WORDS)
def test_the_dates_zone_takes_no_patient_from_a_word(word: str) -> None:
    held: "list[object]" = []
    for cells in (_cells(word), _cells("")):
        census = inside_dates.census("pid", {}, ())
        inside_dates.take_column(census, "pid", cells)
        held += [census.keys]
    assert held[0] == held[1]


def test_the_step_of_the_times_of_day_is_handed_no_patient_for_a_word(monkeypatch: pytest.MonkeyPatch) -> None:
    """Its rows of one patient on one date take one time: those of a word are not one patient's."""
    handed: "dict[str, list[str]]" = {}
    monkeypatch.setattr(inside_levels, "rows_zone", lambda _record: {"person": "pid"})
    monkeypatch.setattr(inside_dates, "clock_link_columns", lambda _zone: ["seen"])
    monkeypatch.setattr(inside_dates, "clocks_linked", lambda _zone, cells, *_rest: handed.update(cells))
    monkeypatch.setattr(generation, "every_hole_spelling", lambda _loaded: ())
    monkeypatch.setattr(cli, "_written_by_other_zones", lambda _record, _names: set())
    monkeypatch.setattr(cli, "_top_coded_columns", lambda _loaded: set())
    held = tuple(twinstore.held_column(cells) for cells in (["P1", "NA", "", "null"], ["a", "b", "c", "d"]))
    cli._clocks_linked(types.SimpleNamespace(held_columns=held, names=("pid", "seen"), n_rows=4), types.SimpleNamespace(columns=()), {}, 0)
    assert handed == {"pid": ["P1", "", "", ""], "seen": ["a", "b", "c", "d"]}


def test_a_number_that_opens_like_a_word_is_a_number() -> None:
    """MUTANT: a cell read by how it opens."""
    cells = ["NA12", "NA12", "none-7", "P1", "NULL9", "N/A3"]
    assert parsing.cells_that_name(cells) is cells
    assert inside_relations.persons_of(cells).rows_of == [2, 1, 1, 1, 1]
    assert inside_trajectories._patients_of(cells)[0] == [0, 0, 1, 2, 3, 4]


def test_the_words_are_those_the_people_are_counted_by() -> None:
    """One vocabulary: a cell the description counts as nobody names nobody to the readers above, and no other does."""
    for word in (*parsing.MISSING_TEXTS, *parsing.MISSING_TEXTS_EXACT, "P1", "Unknown", "-99", "nat"):
        nobody = profile.subject_keys([word]) == [""]
        assert (inside_trajectories._patients_of([word])[0] == [-1]) is nobody, word
        assert (parsing.cells_that_name([word]) == [""]) is nobody, word
        assert (inside_relations.stay_rows([word]).named == [False]) is nobody, word
    # ...with the words a person declared
    assert profile.subject_keys(["-99", " -99 ", "P1"], ("-99",)) == ["", "", "p1"]
    assert parsing.cells_that_name(["-99", " -99 ", "P1"], ("-99",)) == ["", "", "P1"]


# -- the whole way: the record and the twin ---------------------------------------------------------------------------


def _table(words: "tuple[str, ...]") -> str:
    """2,050 patients of ten visits in no order, 260 of them nobody registered, whose rows hold ``words`` in turn."""
    draw = random.Random(772)
    lines: "list[list[str]]" = []
    for who in range(PATIENTS):
        ward, gender, own = draw.choice(WARDS), draw.choice(("woman", "man")), draw.gauss(120, 12)
        for _visit in range(VISITS):
            lines += [["" if who < NOBODY else f"P{100000 + who}", ward, gender,
                       f"2019-{draw.randrange(1, 13):02d}-{draw.randrange(1, 29):02d}", f"{round(own + draw.gauss(0, 8))}"]]
    draw.shuffle(lines)
    at = 0
    for line in lines:
        if not line[0]:
            line[0] = words[at % len(words)]
            at += 1
    return few._written("pid,ward,gender,seen,pressure", lines)


def _tests(word: str) -> str:
    """A long table, one test a row: 1,900 patients of twelve in no order, 250 of them nobody registered. Each patient has a ward,
    and a level of their own in every test."""
    draw = random.Random(773)
    names = (("sodium", 140.0, 3.0, 0), ("potassium", 4.2, 0.4, 1), ("creatinine", 1.1, 0.2, 2))
    lines: "list[list[str]]" = []
    for who in range(1900):
        ward, gender, own = draw.choice(WARDS), draw.choice(("woman", "man")), draw.gauss(0, 1)
        first = datetime.datetime(2019, 1, 1) + datetime.timedelta(days=draw.randrange(300))
        for at in range(12):
            name, middle, spread, places = names[at % 3]
            drawn = first + datetime.timedelta(minutes=draw.randrange(40 * 24 * 60))
            seen = drawn + datetime.timedelta(minutes=draw.randrange(20, 300))
            lines += [[f"P{100000 + who}" if who >= 250 else word, ward, gender, name,
                       f"{middle + spread * (own + draw.gauss(0, 1)):.{places}f}",
                       drawn.strftime("%Y-%m-%d %H:%M"), seen.strftime("%Y-%m-%d %H:%M")]]
    draw.shuffle(lines)
    return few._written("pid,ward,gender,test,value,drawn,seen", lines)


TESTS_KNOWN = {"ward": "keep", "gender": "keep", "value": "measurement", "test": "code"}


def _made(folder: "typing.Any", words: "tuple[str, ...]", declared: "tuple[str, ...]" = (), tests: bool = False) -> few.Made:
    plain = battery.command

    def command(argv: "list[str]", below_floor: bool) -> "tuple[int, str]":
        more = [part for word in declared for part in ("--missing-value", word)] if argv[0] == "profile" else []
        return plain([*argv, *more], below_floor)

    # ...whoever asks whose the rows are is told the words a person declared (plan P4-D775).
    told: "set[tuple[str, ...]]" = set()
    people_of = cli._people_of

    def asked(read: object, specs: "list[typing.Any]", absent: "tuple[str, ...]" = ()) -> "tuple[str, typing.Any, list[int] | None]":
        told.add(absent)
        return people_of(read, specs, absent)

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(battery, "command", command)
        patch.setattr(cli, "_people_of", asked)
        if tests:
            made = few._made(folder, "tests", _tests(words[0]), TESTS_KNOWN)
        else:
            made = few._made(folder, "visits", _table(words), {"ward": "keep", "gender": "keep", "pressure": "measurement"})
    assert told == {declared}
    return made


@pytest.fixture(scope="module")
def blank(tmp_path_factory: pytest.TempPathFactory) -> few.Made:
    return _made(tmp_path_factory.mktemp("nobody-blank"), ("",))


@pytest.mark.parametrize("words", [("NA",), ("NA", "N/A", "null", "")], ids=["NA", "several"])
def test_a_table_with_a_word_has_the_twin_of_the_table_with_empty_cells(
        blank: few.Made, tmp_path_factory: pytest.TempPathFactory, words: "tuple[str, ...]") -> None:
    """MUTANTS: the generator counts the word as a patient; the dates zone does."""
    made = _made(tmp_path_factory.mktemp("nobody-word"), words)
    for table in (made.real, made.twin):
        visits = collections.Counter(table["pid"])
        for word in words:
            assert abs(visits.pop(word) - NOBODY * VISITS / len(words)) < 1, word
        assert collections.Counter(visits.values()) == {VISITS: PATIENTS - NOBODY}
    for name in made.twin:
        if name != "pid":
            assert made.twin[name] == blank.twin[name], name
    assert [cell if cell not in words else "" for cell in made.twin["pid"]] == blank.twin["pid"]
    for zone in ("relations", "dates"):
        assert made.zones[zone] == blank.zones[zone], zone


@pytest.fixture(scope="module")
def blank_tests(tmp_path_factory: pytest.TempPathFactory) -> few.Made:
    return _made(tmp_path_factory.mktemp("nobody-tests"), ("",), tests=True)


@pytest.mark.parametrize("word, declared", [("NA", ()), ("-99", ("-99",))], ids=["NA", "declared"])
def test_a_long_table_with_a_word_has_the_twin_of_the_one_with_empty_cells(
        blank_tests: few.Made, tmp_path_factory: pytest.TempPathFactory, word: str, declared: "tuple[str, ...]") -> None:
    """One test a row. The record learned a level of each test from 3,000 rows of one patient named `NA`, and the twin had the
    word on 21 rows; so it did from a patient named `-99` where the person had said that `-99` means no number. MUTANTS: the word
    a patient to the keyed part of the record; to the draw of its numbers; the declared words not handed on to that part."""
    made = _made(tmp_path_factory.mktemp("nobody-tests-word"), (word,), declared, tests=True)
    assert "keyed" in made.zones and made.zones["keyed"] == blank_tests.zones["keyed"]
    # ...a declared word comes out as an empty cell.
    written = word if not declared else ""
    assert collections.Counter(made.twin["pid"])[written] == 250 * 12
    assert {**made.twin, "pid": [cell if cell != written else "" for cell in made.twin["pid"]]} == blank_tests.twin


def test_a_word_declared_for_no_number_is_none_of_the_twins_patients(
        blank: few.Made, tmp_path_factory: pytest.TempPathFactory) -> None:
    """MUTANT: the declared words not kept apart from a column's own placeholders (`-1`, `-2`): a patient of the twin had `-99`."""
    made = _made(tmp_path_factory.mktemp("nobody-declared"), ("-99",), ("-99",))
    assert made.twin == blank.twin
    for zone in ("relations", "dates"):
        assert made.zones[zone] == blank.zones[zone], zone


# -- what the check says of the twin's rows a patient -----------------------------------------------------------------


def _numbered(sizes: "list[tuple[int, int]]") -> "list[int]":
    """The patient of each row: so many patients of so many rows, in no order."""
    out: "list[int]" = []
    who = 0
    for many, rows in sizes:
        for _each in range(many):
            out += [who] * rows
            who += 1
    random.Random(1).shuffle(out)
    return out


def test_how_far_the_twins_patients_are_from_the_real_ones_in_rows() -> None:
    real = _numbered([(2100, 10)])
    assert twin_checks._rows_apart(real, _numbered([(864, 17), (643, 8), (593, 7)])) == (58, 10, 8)
    assert twin_checks._rows_apart(real, _numbered([(2100, 10)])) == (0, 10, 10)
    assert twin_checks._rows_apart(real, _numbered([(1000, 10)])) == (0, 10, 10), "as many patients or not, their rows alone"
    assert twin_checks._rows_apart(_numbered([(3, 1), (1, 9)]), _numbered([(1, 1), (3, 9)])) == (50, 1, 9)
    assert twin_checks._rows_apart([], real) == twin_checks._rows_apart(real, []) == (0, 0, 0)


def _visits(folder: pathlib.Path, name: str, seed: int, sizes: "list[tuple[int, int]]") -> str:
    draw = random.Random(seed)
    lines = [[f"{name[0]}{100000 + who}", draw.choice(WARDS), f"2019-{draw.randrange(1, 13):02d}-{draw.randrange(1, 29):02d}",
              f"{round(draw.gauss(120, 14))}"] for who in _numbered(sizes)]
    path = folder / f"{name}.csv"
    path.write_text(few._written("pid,ward,seen,pressure", lines), encoding="utf-8", newline="\n")
    return f"{path}"


def test_the_check_says_so_where_the_twins_patients_lost_their_visits(tmp_path: pathlib.Path) -> None:
    """MUTANTS: the line said of every twin; of none; the line a verdict."""
    real = _visits(tmp_path, "real", 1, [(2100, 10)])
    lost = twin_checks.run_checks(real, _visits(tmp_path, "lost", 2, [(864, 17), (643, 8), (593, 7)]), person="pid")
    kept = twin_checks.run_checks(real, _visits(tmp_path, "kept", 3, [(100, 9), (1900, 10), (100, 11)]), person="pid")
    said = twin_checks.rows_said(lost)
    assert "half of the real people have 10 row(s) or fewer, half of the twin's 8, and at least 58 of 100 people" in said
    assert twin_checks.report_lines(lost).count(said) == 1 and "\n" not in said
    assert twin_checks.rows_said(kept) == "" and "" not in twin_checks.report_lines(kept)
    assert not any("Rows a person" in line for line in twin_checks.report_lines(kept))
    # ...a line and no verdict: the same verdicts, and as many, with it and without
    without = dataclasses.replace(lost, rows_apart=(0, 10, 10))
    assert [line for line in twin_checks.report_lines(lost) if line != said] == list(twin_checks.report_lines(without))
    assert all(check.passed for check in lost.checks) and all(check.passed for check in kept.checks)
