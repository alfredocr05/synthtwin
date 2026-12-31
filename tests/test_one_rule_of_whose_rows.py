"""Gate file of plan P4-D768: one rule says whose each row is, in the description, the private record and the last check.

The second outside reading of 0.1.1 found the three counting apart. A name on eleven rows of ONE patient, written under
eleven numbers in each of two columns that only together make them one, was eleven people's to the description; 999
numbered patients and one unknown one left the check counting stays; a number spelled with a nought more on every row
repeated for the check and not for the record. Every table is invented here, at run time.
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
from synthtwin import (asking, cli, inside_dates, inside_levels, inside_relations, inside_text, parsing, profile,
                       taxonomy, twin_checks)

NAME = "Ottoline Whitfield"
LABELS = ("pump alpha", "pump beta", "pump gamma", "pump delta")


def _table(kind: str, people: int = 1200) -> "dict[str, list[str]]":
    """So many patients of four rows, and one more whose rows are told together by one kind of evidence."""
    out: "dict[str, list[str]]" = {"patient_id": [], "empi": [], "device": []}
    draw = random.Random(kind)
    for who in range(people):
        for _row in range(4):
            out["patient_id"] += [f"P{100000 + who}"]
            out["empi"] += [f"{500000 + who}"]
            out["device"] += [draw.choice(LABELS)]
    for row in range(22):
        # A CHAIN: rows 0 and 1 share the first number, 1 and 2 the second, and so on.
        out["patient_id"] += {"chain": [f"P{900000 + row // 2}"], "noughts": [f"P{900000 + row // 2}"], "blank": [""],
                              "one": ["P900000"]}[kind]
        out["empi"] += {"chain": [f"{900000 + (row + 1) // 2}"], "noughts": ["0" * row + "900000"], "blank": [""],
                        "one": ["900000"]}[kind]
        out["device"] += [NAME if row % 2 == 0 else LABELS[row % 4]]
    return out


def _settings(*people: str) -> taxonomy.Settings:
    return taxonomy.Settings(person_columns=people)


def _people_by_the_record(columns: "dict[str, list[str]]", persons: "tuple[str, ...]") -> "list[int]":
    specs = [types.SimpleNamespace(name=name, why_kept=inside_relations.NAMES_THE_PERSON if name in persons else "")
             for name in columns]
    whose = cli._people_of(pl._pool_table(columns), typing.cast("list[typing.Any]", specs))[2]
    assert whose is not None
    return whose


def _people_by_the_check(columns: "dict[str, list[str]]", persons: "tuple[str, ...]") -> "list[int]":
    table = pl._pool_table(columns)
    person = twin_checks._widest_person(table, persons)
    at = table.column_names.index(person)
    side = twin_checks._new_side(table.n_rows)
    people = twin_checks._number_people(side, columns[person])
    twin_checks._join_people(side, table, at, persons, people)
    return list(side.unit)


def _held_by(columns: "dict[str, list[str]]", whose: "typing.Sequence[object]") -> int:
    return len({whose[row] for row in range(len(whose)) if columns["device"][row] == NAME})


def _same_people(one: "typing.Sequence[object]", other: "typing.Sequence[object]") -> bool:
    return len(set(one)) == len(set(other)) == len(set(zip(one, other)))


@pytest.mark.parametrize("kind", ["chain", "noughts", "blank", "one"])
def test_his_name_is_one_patients_to_all_three(kind: str) -> None:
    """MUTANTS: each column's keys counted alone in the description; repetition read on the spellings in the record."""
    columns = _table(kind)
    persons = ("patient_id", "empi")
    assert _held_by(columns, _people_by_the_record(columns, persons)) == 1
    assert _held_by(columns, _people_by_the_check(columns, persons)) == 1
    table = pl._pool_table(columns)
    for name in persons:
        keys = profile.keys_of_one_person(table, name, _settings(*persons)) or profile.subject_keys(columns[name])
        assert _held_by(columns, keys) == 1, name
        joined = dict(asking.people_of([(each, columns[each]) for each in persons], _settings(*persons)))
        assert _held_by(columns, joined[name]) == 1, name


def test_a_table_whose_numbers_agree_is_read_as_before() -> None:
    """Two numbers of each patient that say the same join nothing: the keys are the very ones read before."""
    columns = _table("one")
    table = pl._pool_table(columns)
    for name in ("patient_id", "empi"):
        assert profile.keys_of_one_person(table, name, _settings("patient_id", "empi")) is None
        assert profile.keys_of_one_person(table, name, _settings(name)) is None


def test_an_unknown_patient_is_one_of_the_people_a_column_holds() -> None:
    """999 numbered patients and one unknown one are the floor's thousand: the patient's column, not the stay's.
    MUTANT: only the numbered counted."""
    columns: "dict[str, list[str]]" = {"visit_id": [], "patient_id": [], "device": []}
    for who in range(1000):
        for row in range(26 if who == 999 else 20):
            columns["visit_id"] += [f"V{100000 + 20 * who + row // 2}"]
            columns["patient_id"] += ["" if who == 999 else f"P{100000 + who}"]
            columns["device"] += [NAME if who == 999 else LABELS[row % 4]]
    persons = ("visit_id", "patient_id")
    assert twin_checks._widest_person(pl._pool_table(columns), persons) == "patient_id"
    for whose in (_people_by_the_record(columns, persons), _people_by_the_check(columns, persons)):
        assert len(set(whose)) == 1000 and _held_by(columns, whose) == 1


@pytest.mark.parametrize("seed", range(40))
def test_any_tables_rows_are_the_same_peoples_to_the_record_and_the_check(seed: int, monkeypatch: pytest.MonkeyPatch) -> None:
    """Tables put together at random: one to three columns, stays, second numbers, blanks, noughts, capitals and numbers
    typed for two patients. The record and the check number the same people; the description's keys never hold more than
    they do of the rows that name somebody."""
    monkeypatch.setattr(parsing, "TABLE_PEOPLE_FLOOR", 30)
    draw = random.Random(seed)
    names = draw.sample(("visit_id", "patient_id", "empi", "chart_no", "staff", "record_key"), draw.randrange(1, 4))
    columns: "dict[str, list[str]]" = {name: [] for name in names}
    blank = {name: draw.choice((0.0, 0.0, 0.03, 0.4)) for name in names}
    wrong = {name: draw.choice((0.0, 0.0, 0.01)) for name in names}
    split = {name: draw.choice((1, 1, 2, 5)) for name in names}
    many = draw.randrange(29, 60)
    for who in range(many):
        for row in range(draw.randrange(1, 14)):
            for name in names:
                owner = draw.randrange(many) if draw.random() < wrong[name] else who
                number = f"{1000 + owner * 20 + row // split[name] if split[name] > 1 else 9000 + owner}"
                spelled = draw.choice((number, "0" * draw.randrange(4) + number, f" {number}")) if draw.random() < 0.3 else number
                columns[name] += [draw.choice(("", "NA", "Unknown")) if draw.random() < blank[name] else spelled]
    columns["device"] = [LABELS[0]] * len(columns[names[0]])
    persons = tuple(names)
    table = pl._pool_table(columns)
    specs = [types.SimpleNamespace(name=name, why_kept=inside_relations.NAMES_THE_PERSON if name in persons else "")
             for name in columns]
    keyed = [profile.subject_keys(columns[name]) for name in names]
    held = asking.patients_columns(names, keyed)
    places, read, same = twin_checks._persons_keyed(table, persons)
    assert (read, same) == (keyed, held) and [table.column_names[at] for at in places] == names
    if not held:
        return
    person, _persons, whose = cli._people_of(table, typing.cast("list[typing.Any]", specs))
    assert whose is not None and person in [names[at] for at in held]
    checked = _people_by_the_check(columns, persons)
    assert _same_people(whose, checked), "every row, the ones that name nobody among them"
    named = [row for row in range(len(whose)) if all(keyed[at][row] for at in held)]
    assert _same_people([whose[row] for row in named], [checked[row] for row in named])
    for at in held:
        keys = profile.keys_of_one_person(table, names[at], _settings(*names)) or keyed[at]
        assert len({keys[row] for row in named}) == len({whose[row] for row in named})


@pytest.mark.parametrize("floor", [11, 255, 256, 300])
def test_two_words_are_counted_up_to_the_smallest_group_asked_for(floor: int) -> None:
    """MUTANT: a count that stops at 255 passes for a group of 300."""
    places = {"maria": 0, "brisk": 1}
    for people in (1, floor - 1, floor, floor + 40):
        beside, near, _others = inside_text._pairs_counted(["maria brisk"] * people, [*range(people)], floor, places)
        for counts in (beside, near):
            assert (counts[1] < min(floor, 255)) is (people < floor), (floor, people)
            assert counts[0] == 0


def _said(folder: pathlib.Path, line: str, names: "tuple[str, ...]", first: str = "") -> "frozenset[str] | None":
    (folder / "t-twin.csv").write_text("a\n1\n", encoding="utf-8", newline="\n")
    opens = first or "THIS TWIN WAS DRAWN FROM THE INSIDE RECORD, which stays on this computer."
    (folder / "t-twin-report.txt").write_text(f"{opens}\n{line}", encoding="utf-8", newline="\n")
    return twin_checks._drawn_from_the_record(f"{folder / 't-twin.csv'}", names)


def test_a_report_cut_anywhere_in_its_list_declares_nothing(tmp_path: pathlib.Path) -> None:
    """MUTANT: a line that ends in a point is whole."""
    names = ("lab.value", "address", "a, b", "a", "b", "No. 2", "address.")
    for drawn in (("lab.value", "address"), ("a, b",), ("a", "b"), ("No. 2", "a, b", "lab.value"), ("address.",)):
        head = cli._inside_report_head(list(drawn))
        line = head.split("\n")[1]
        found = _said(tmp_path, line + "\nmore\n", names)
        assert found is not None and set(drawn) <= found
        for end in range(len(line)):
            assert _said(tmp_path, line[:end], names) is None, line[:end]
    assert _said(tmp_path, "These 2 column(s) were drawn from it: address.\n", names) is None
    assert _said(tmp_path, "These 2 column(s) were drawn from it: lab.\nmore\n", names) is None
    assert _said(tmp_path, "These 1 column(s) were drawn from it: elsewhere.\n", names) is None
    assert _said(tmp_path, twin_checks.REPORT_TITLE + "\n", names, "x") == frozenset()


def test_more_pairs_than_are_held_at_once_are_all_sought(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The last pair a twin writes is found as the first is. MUTANT: the pairs past the first so many left out."""
    draw = random.Random(8)
    words = [first + second for first in ("bal", "cor", "dem", "fal", "gan", "hol") for second in ("rin", "tas", "vek", "mol", "pud")]

    def rows(seed: int, his: str, mark: str) -> str:
        pick = random.Random(seed)
        out = ["patient_id,remark"]
        for row in range(3000):
            said = " ".join(pick.choice(words) for _ in range(8))
            first = his if row >= 2998 else "maria " if row % 40 == 0 else "brisk " if row % 40 == 1 else ""
            out += [f"{mark}{10000 + row // 2},{first}{said}"]
        return "\n".join(out) + "\n"

    (tmp_path / "t.csv").write_text(rows(draw.randrange(99), "maria brisk ", "P"), encoding="utf-8", newline="\n")
    (tmp_path / "t-twin.csv").write_text(rows(draw.randrange(99), "maria brisk ", "T"), encoding="utf-8", newline="\n")
    seen = []
    for most in (1_000_000, 200, 7):
        monkeypatch.setattr(twin_checks, "BESIDE_SOUGHT_MOST", most)
        found = twin_checks.run_checks(f"{tmp_path / 't.csv'}", f"{tmp_path / 't-twin.csv'}", person="patient_id",
                                       identifiers=("patient_id",), small_tables_refused=False)
        c4 = next(check for check in found.checks if check.code == "C4")
        assert not c4.passed
        seen += [repr(c4)]
    assert seen[0] == seen[1] == seen[2] and "two words stand near each other in the twin" in seen[0]


@pytest.mark.parametrize("kind", ["chain", "blank"])
def test_his_name_and_his_number_stand_nowhere_in_the_twin(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, kind: str) -> None:
    """The whole way through the commands, at the least table synthtwin twins. MUTANT: 0.1.1 before plan P4-D768, whose
    description published the name of the chained patient as eleven people's."""
    columns = _table(kind, parsing.TABLE_ROW_FLOOR // 4)
    draw = random.Random(kind)
    columns["dose"] = ["99" if name == NAME else f"{draw.choice((5, 10, 15, 20, 25))}" for name in columns["device"]]
    answered = battery.truthful
    monkeypatch.setattr(battery, "truthful", lambda table, column, *more: (
        "identifier" if column in ("pid", "empi") else answered(table, column, *more)))
    columns["empi"] = [f"E{cell}" if cell else "" for cell in columns["empi"]]
    lines = [",".join({"patient_id": "pid"}.get(name, name) for name in columns)] + [",".join(columns[name][row] for name in columns) for row in range(len(columns["device"]))]
    made = few._made(tmp_path, "whose", "\n".join(lines) + "\n", {"device": "no", "empi": "identifier"})
    assert sorted(made.described["settings"]["person_columns"]) == ["empi", "pid"]
    assert "Whitfield" not in repr(made.described)
    assert sum("Whitfield" in cell for cell in made.twin["device"]) == 0
    assert sum(cell.strip() in ("99", "99.0") for cell in made.twin["dose"]) == 0


def test_the_words_of_an_unknown_patient_end_no_count() -> None:
    """One row that no number names had stopped the count of every pair of words (plan P4-D769).
    MUTANT: the unknown person numbered below nought, taken for the list's end."""
    joined = asking.joined_people(["a", "", "b", ""], [["", "", "x", "y"]])
    assert min(joined) >= 0 and joined[1] == joined[3] not in (joined[0], joined[2])
    for persons in ([-1, 0, 1, 2], [3, 0, 1, 2]):
        beside, near, _others = inside_text._pairs_counted(["maria brisk"] * 4, persons, 11, {"maria": 0, "brisk": 1})
        assert (beside[1], near[1]) == (4, 4)


@pytest.mark.parametrize("sparse", ["patient_id", "empi"])
def test_a_number_left_out_nearly_everywhere_puts_no_whole_key_aside(sparse: str) -> None:
    """2,000 patients by `record_id`, one of them alone with a `patient_id` too. MUTANT: the patient's name preferred: two people."""
    columns = {"record_id": [f"R{10000 + row // 10}" for row in range(20_000)],
               sparse: [f"P{row // 10}" if row < 10 else "" for row in range(20_000)], "device": [LABELS[0]] * 20_000}
    persons = ("record_id", sparse)
    assert len(set(_people_by_the_record(columns, persons))) == 2000
    assert twin_checks._widest_person(pl._pool_table(columns), persons) == "record_id"
    assert len(set(_people_by_the_check(columns, persons))) == 2000


@pytest.mark.parametrize("blank", ["", "NA", "N/A", "NULL"])
@pytest.mark.parametrize("names", [("patient_id", "empi"), ("empi", "patient_id")])
def test_a_word_for_no_number_names_nobody_and_a_second_number_names_a_patient(names: "tuple[str, str]", blank: str) -> None:
    """The fourth outside reading of 0.1.1 (plan P4-D770): 2,000 patients of ten rows. A second number that 1,000 of them have, `NA`
    for the others, was chosen for the rows and made the others one person; and so were 1,000 patients whom the second number alone
    names. MUTANTS: the column chosen by its cells as they are spelled; a patient known by the first column alone."""
    whole, second = names
    columns = {whole: [f"P{10000 + row // 10}" for row in range(20_000)],
               second: [f"E{row // 10}" if row < 10_000 else blank for row in range(20_000)], "device": [LABELS[0]] * 20_000}
    halves = {**columns, whole: [cell if row >= 10_000 else blank for row, cell in enumerate(columns[whole])]}
    for table in (columns, halves):
        record, check = _people_by_the_record(table, names), _people_by_the_check(table, names)
        assert len(set(record)) == 2000 and _same_people(record, check)
        specs = [types.SimpleNamespace(name=name, why_kept=inside_relations.NAMES_THE_PERSON if name in names else "") for name in table]
        dealt = cli._people_of(pl._pool_table(table), typing.cast("list[typing.Any]", specs))[1]
        assert max(dealt.rows_of) == 10, "no word for a missing number is dealt as one person's rows"


def test_stays_that_no_patients_number_reaches_are_one_unknown_persons() -> None:
    """Where no column is named as the patient's, one of them may be a stay's: thirteen stays of one patient without a number are never
    thirteen people (plan P4-D770). MUTANT: a key of any column names a person there too."""
    who = [row // 13 if row >= 13 else -1 for row in range(26_000)]
    columns = {"key_a": [f"A{each}" if each >= 0 else "" for each in who], "key_b": [f"B{row // 2}" for row in range(26_000)],
               "device": [LABELS[0]] * 26_000}
    record, check = _people_by_the_record(columns, ("key_a", "key_b")), _people_by_the_check(columns, ("key_a", "key_b"))
    assert len(set(record[:12])) == 1 and _same_people(record, check)


def test_a_schedule_of_one_patient_under_many_numbers_is_one_patients() -> None:
    """1,000 patients of twenty visits, and one of 33 visits under eleven spellings of a number, each beside `3, 8, 17`.
    MUTANTS: spellings dealt as patients; the schedule counted in the numbers the rows are dealt by."""
    for second in (False, True):
        columns: "dict[str, list[str]]" = {"patient_id": [], "empi": [], "visit": []}
        for who in range(1000):
            for visit in range(20):
                columns["patient_id"] += [f"{5000 + who}"]
                columns["empi"] += [f"E{5000 + who}"]
                columns["visit"] += [f"{visit}"]
        for each in range(11):
            for visit in (3, 8, 17):
                columns["patient_id"] += [f"{70000 + each}" if second else "0" * each + "70000"]
                columns["empi"] += ["E70000"]
                columns["visit"] += [f"{visit}"]
        persons = ("patient_id", "empi") if second else ("patient_id",)
        specs = [types.SimpleNamespace(name=name, why_kept=inside_relations.NAMES_THE_PERSON if name in persons else "")
                 for name in columns]
        _name, dealt, whose = cli._people_of(pl._pool_table(columns), typing.cast("list[typing.Any]", specs))
        assert whose is not None and len(set(whose)) == 1001
        for owners in (dealt.person, whose, inside_relations.persons_of(columns["patient_id"]).person):
            entry: "dict[str, object]" = {}
            inside_relations.sequences_written([(entry, columns["visit"])], owners, None, 11, whose=whose)
            kept = typing.cast("list[typing.Any]", entry[inside_relations.SEQUENCES_KEY])[1]
            assert [len(values) for values, _people in kept] == [20]


def test_a_month_of_one_patient_under_many_numbers_is_one_patients() -> None:
    """MUTANT: the months' people counted by the column the rows are dealt by alone."""
    day = 700_000
    by_person = {f"P{each}": [(day * 86400, each, day)] for each in range(12)}
    by_person = {**by_person, **{f"Q{each}": [((day + 90) * 86400, 12 + each, day + 90)] for each in range(12)}}
    alone = inside_dates._month_blocks(by_person, 11, {})
    joined = inside_dates._month_blocks(by_person, 11, {}, people=[*range(12), *([12] * 12)])
    assert alone == [] and joined != []
    assert inside_dates._persons_by_the_key_rule(["a", "b"], frozenset(), [0, 0]) == [0, 0]


def _gathered(columns: "dict[str, list[str]]", persons: "tuple[str, ...]", dates: "tuple[str, ...]" = ("visit",),
              **more: typing.Any) -> "inside_dates.Census":
    """A table's dates as the command gathers them: dealt by the column that joins the most rows, its people the shared rule's."""
    specs = [types.SimpleNamespace(name=name, why_kept=inside_relations.NAMES_THE_PERSON if name in persons else "")
             for name in columns]
    dealt, _persons, whose = cli._people_of(pl._pool_table(columns), typing.cast("list[typing.Any]", specs))
    gathered = inside_dates.census(dealt, {name: "iso-date" for name in dates}, persons, True, people=whose, **more)
    for name in columns:
        inside_dates.take_column(gathered, name, columns[name])
    return gathered


def _dated(columns: "dict[str, list[str]]", persons: "tuple[str, ...]", dates: "tuple[str, ...]" = ("visit",),
           **more: typing.Any) -> "dict[str, typing.Any]":
    """The dates zone the command builds of them."""
    return typing.cast("dict[str, typing.Any]", inside_dates.zone_of(_gathered(columns, persons, dates, **more)))


def _only_in_february(holders: int, hole: str, unknown: int = 0) -> "dict[str, list[str]]":
    """1,200 patients of four visits from March on, but for the last ``holders``, whose visits all fall in February: they alone have an
    `empi`, and their `patient_id` says nothing (``hole``) on the first row, on every second or on every one; and so many rows no number names."""
    columns: "dict[str, list[str]]" = {"patient_id": [], "empi": [], "visit": []}
    draw = random.Random(6)
    for who in range(1200):
        own = who >= 1200 - holders
        for visit in range(4):
            gone = own and hole != "none" and (visit == 0 or hole == "every" or (hole == "second" and visit % 2 == 0))
            columns["patient_id"] += [("NA" if hole == "NA" else "") if gone else f"P{100000 + who}"]
            columns["empi"] += [f"E{500000 + who}" if own else ""]
            columns["visit"] += [f"2021-{2 if own else draw.randrange(3, 13):02d}-{draw.randrange(1, 29):02d}"]
    for _row in range(unknown):
        columns["patient_id"] += [""]
        columns["empi"] += [""]
        columns["visit"] += ["2021-02-14"]
    return columns


@pytest.mark.parametrize("hole", ["none", "first", "NA", "second", "every"])
def test_a_row_without_its_own_number_is_the_patients_another_number_names_in_the_months_too(hole: str) -> None:
    """The fifth outside reading of 0.1.1, item 3: ten patients alone come in February, their `patient_id` empty on one row each and
    their `empi` whole. The months counted those rows as an eleventh holder, February stood, and the twin wrote a hundred rows in it.
    MUTANT: the rows without a number of their own handed over as one unknown person's."""
    february, march = 2021 * 12 + 1, 2021 * 12 + 2
    zone = _dated(_only_in_february(10, hole), ("patient_id", "empi"))
    assert zone["timeline"]["month_blocks"] == [[february, march, march]]
    rows = zone["rows"]
    written = inside_dates.write_dates(zone, rows, people=[f"S{row // 4:04d}" for row in range(rows)], seed=0,
                                       months_held=frozenset(), months_calendar=frozenset({"visit"}))["visit"]
    assert not [cell for cell in written if cell[:7] == "2021-02"]
    # ...eleven patients hold the month alone, and so do ten with the one unknown patient of the rows that no number names.
    assert _dated(_only_in_february(11, hole), ("patient_id", "empi"))["timeline"]["month_blocks"] == []
    assert _dated(_only_in_february(10, hole, 3), ("patient_id", "empi"))["timeline"]["month_blocks"] == []
    assert _dated(_only_in_february(9, hole, 30), ("patient_id", "empi"))["timeline"]["month_blocks"] != []


@pytest.mark.parametrize("patients, learned", [(1, False), (10, True)])
def test_the_gaps_between_visits_are_learned_from_people_not_from_their_numbers(patients: int, learned: bool) -> None:
    """2,000 patients of one visit, 25 of two, and ten numbers of two visits each: one patient's, whom `empi` joins, or ten patients'.
    A gap is learned from thirty people of several visits or more. MUTANT: the people of several visits counted by their numbers."""
    columns: "dict[str, list[str]]" = {"patient_id": [], "empi": [], "visit": []}
    draw = random.Random(8)
    for who in range(2035):
        for _visit in range(1 if who < 2000 else 2):
            columns["patient_id"] += [f"P{100000 + who}"]
            columns["empi"] += [f"E{(who - 2025) % patients}" if who >= 2025 else ""]
            columns["visit"] += [f"2021-{draw.randrange(1, 13):02d}-{draw.randrange(1, 29):02d}"]
    assert (_dated(columns, ("patient_id", "empi"))["timeline"] is not None) == learned


@pytest.mark.parametrize("unnamed, alone", [(13, False), (0, True)])
def test_the_rows_without_a_number_are_one_unknown_patients_where_every_patient_has_one_row(unnamed: int, alone: bool) -> None:
    """A register of 1,500 patients, one row each, and thirteen rows more, each born in 1999, as the record's rule hands them to the
    dates: without a number they may be one patient's, with one they are thirteen patients. The year stands apart for thirteen people and
    never for one, and so do months known to the month alone and a date that the patient layer holds.
    MUTANT: where nobody has two rows, every row a person of its own to the dates."""
    draw = random.Random(9)
    columns: "dict[str, list[str]]" = {"patient_id": [], "birth_date": [], "visit": [], "onset": [], "died": []}
    for who in range(1513):
        late = who >= 1500
        columns["patient_id"] += ["" if late and unnamed else f"P{100000 + who}"]
        columns["birth_date"] += [f"{1999 if late else draw.randrange(1950, 1980)}-{draw.randrange(1, 13):02d}-{draw.randrange(1, 29):02d}"]
        columns["visit"] += [f"2021-{draw.randrange(1, 13):02d}-{draw.randrange(1, 29):02d}"]
        columns["onset"] += [f"{draw.randrange(1, 13):02d}/{2009 if late else draw.randrange(2015, 2021)}"]
        columns["died"] += [f"2021-05-{draw.randrange(1, 29):02d}" if late else ""]
    zone = _dated(columns, ("patient_id",), ("visit", "died"), held_readings={"birth_date": inside_dates.Reading("text", "iso-date")},
                  partial=("onset",), layer_held=("died",))
    for blocks, year in ((zone["births"]["columns"]["birth_date"]["years"], 1999), (zone["partial"]["onset"]["years"], 2009)):
        assert ([year, year] in [block[:2] for block in blocks]) == alone, blocks
        assert min(people for _first, _last, people in blocks) >= 11
    assert ("died" in zone["columns"]) == alone


@pytest.mark.parametrize("holders, alone", [(10, False), (11, True)])
def test_the_months_of_the_stays_are_counted_in_people_too(holders: int, alone: bool) -> None:
    """1,200 patients of two stays, each stay with one admission and three laboratory days. The last ten come in February alone, and one of
    them has a number for each stay, which `empi` joins: eleven numbers, ten people. MUTANT: the stays' owners counted by the numbers they are
    dealt by."""
    columns: "dict[str, list[str]]" = {"patient_id": [], "empi": [], "stay": [], "admission": [], "lab": []}
    draw = random.Random(12)
    for who in range(1200):
        own = who >= 1200 - holders
        for stay in range(2):
            month, day = 2 if own else draw.randrange(3, 13), draw.randrange(1, 20)
            for row in range(3):
                columns["patient_id"] += [f"P{100000 + who}" + (f"-{stay}" if who == 1199 else "")]
                columns["empi"] += [f"E{500000 + who}"]
                columns["stay"] += [f"S{700000 + 2 * who + stay}"]
                columns["admission"] += [f"2021-{month:02d}-{day:02d}"]
                columns["lab"] += [f"2021-{month:02d}-{day + row * 2:02d}"]
    # ...dealt by `patient_id`: `empi` stands on fewer rows.
    columns["empi"][0] = ""
    gathered = _gathered(columns, ("patient_id", "empi"), ("admission", "lab"))
    assert gathered.person == "patient_id"
    levels = inside_levels.levels_of(gathered, inside_relations.persons_of(columns["stay"]).person)
    assert levels is not None and levels.of["admission"] == inside_levels.STAY
    inside_dates.zone_of(gathered)
    zone = typing.cast("dict[str, typing.Any]", inside_levels.zone_of(gathered, levels, "stay", inside_dates.tie_rows(gathered.rows), []))
    february, march = 2021 * 12 + 1, 2021 * 12 + 2
    assert zone["stays"]["timeline"]["column"] == "admission"
    assert (zone["stays"]["timeline"]["month_blocks"] == []) == alone
    assert alone or zone["stays"]["timeline"]["month_blocks"] == [[february, march, march]]


@pytest.mark.parametrize("patients, kept", [(1, False), (10, False), (15, True)])
def test_where_a_last_contact_falls_is_kept_of_people_not_of_rows(patients: int, kept: bool) -> None:
    """A registry of 485 patients of two rows, and thirty rows of ``patients`` more, last seen in January 2019. The share of that month is
    kept of eleven people and never of one with thirty rows. MUTANT: the rows of a month counted."""
    draw = random.Random(13)
    columns: "dict[str, list[str]]" = {"patient_id": [], "found": [], "seen": [], "months": []}
    for row in range(1000):
        early = row >= 970
        columns["patient_id"] += [f"P{200000 + row % patients}" if early else f"P{100000 + row // 2}"]
        columns["found"] += [f"2018-{draw.randrange(1, 13):02d}-{draw.randrange(1, 29):02d}"]
        columns["seen"] += [f"2019-01-{draw.randrange(1, 29):02d}" if early else f"2021-{draw.randrange(1, 13):02d}-{draw.randrange(1, 29):02d}"]
        columns["months"] += [f"{draw.randrange(6, 40)}"]
    gathered = _gathered(columns, ("patient_id",), ("found", "seen"))
    rows = list(range(gathered.rows))
    source = inside_dates.TieSource("months", "number", inside_dates.tie_held(columns["months"], rows, "number"), [], [])
    ends = inside_dates._long_ends({"column": "months", "first": "found", "second": "seen"}, gathered, rows, [source], [])
    assert ends is not None
    blocks, words = typing.cast("list[int]", ends["blocks"]), typing.cast("list[tuple[str, list[int]]]", ends["words"])
    assert blocks[0] == 2019 * 12
    assert (words[0][1][0] > 0) == kept


def test_a_long_column_of_notes_is_read_a_fixed_number_of_times(monkeypatch: pytest.MonkeyPatch) -> None:
    """Four times the rows take four times the reading, whatever the pairs. MUTANT: a reading for each so many pairs."""
    monkeypatch.setattr(twin_checks, "BESIDE_SOUGHT_MOST", 5)
    real_words = twin_checks._words_placed
    asked = [0]

    def counted(text: str) -> "list[tuple[int, int, int]]":
        asked[0] += 1
        return real_words(text)

    monkeypatch.setattr(twin_checks, "_words_placed", counted)
    draw = random.Random(4)
    words = [f"{first}{second}" for first in ("bal", "cor", "dem", "fal", "gan") for second in ("rin", "tas", "vek", "mol")]
    took = []
    for rows in (500, 2000):
        cells = [" ".join(draw.choice(words) for _ in range(9)) + f" note{row}x" for row in range(rows)]
        table = pl._pool_table({"remark": cells})
        real = types.SimpleNamespace(often={0: twin_checks._often_written(cells)})
        twin = types.SimpleNamespace(marked={0: twin_checks._pairs_marked(cells, real.often[0])})
        asked[0] = 0
        twin_checks._marked_of_few(table, typing.cast("typing.Any", real), typing.cast("typing.Any", twin), [*range(rows)])
        took += [asked[0] / rows]
    assert max(took) <= twin_checks._BESIDE_SHARES_MOST + 1 and took[1] <= took[0] + 1
