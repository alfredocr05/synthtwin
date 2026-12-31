"""Gate file of plan P4-D778 (version 0.1.1): a mark that comes and goes on the rows of the same person is no fact of the person.

THE FAULT. In a table that lists rows about each person, orders of medicines say, C5 asks how often a made-up person carries the facts of one
real person: an age, a unit, the end of the stay. Its columns are those in which the rows of one person are more alike than the rows of two
(`twin_checks._alike`), and so were two marks of the ORDER, cancelled or not, mixed or not, for a sick person has more such orders. A twin deals
them out more evenly than they were: its people held 3,900 combinations of facts where the real ones held 2,721, each one more chance to meet
somebody, and seven of the tool's own ten twins of a public table were refused that had copied nobody.

WHAT IT HOLDS, each red without the condition it names:
* a mark goes: of those who hold one of a column's less usual values, fewer than half hold it on half of their rows or more, by more than chance;
* a fact stays, also one with empty cells, one that changes once, a diagnosis that appears late, and a mark so few people have that nothing
  can be said of it;
* all the rows of everybody are read for it, and whoever holds five less usual values is one person (plan P4-D780, the sixth outside reading's
  third and fifth cases);
* it is settled on the real table: nothing in how the twin deals the marks or the facts changes which columns are read;
* a table of fewer than five rows a person is read as before;
* the report says how many columns went for this reason, and names none;
* a twin that copied nobody passes, whose people held more combinations by the marks alone; copied people are refused.
Every table is invented here, at run time.
"""

from __future__ import annotations

import pathlib
import random

import pytest

from synthtwin import twin_checks

import check_tables as made

HEAD = ["patient_id", "age", "gender", "origin", "unit", "ended", "medicine", "cancelled", "mixed", "minute"]
ANSWERS = {"patient_id": "identifier", **{name: "no" for name in ("gender", "origin", "unit", "ended", "medicine", "cancelled", "mixed")}}
PEOPLE, ROWS = 1200, 17
UNITS = ("general", "heart", "surgical", "trauma", "spine")
FACTS, MARKS = slice(1, 6), (7, 8)
GONE = "2 come and go on the rows of the same person"


def _person(draw: random.Random) -> "list[str]":
    age = 0
    while not 18 <= age <= 89:
        age = round(draw.gauss(66, 15))
    return [str(age), draw.choice(("F", "M", "M")), draw.choices("ABCDE", (80, 9, 5, 4, 2))[0], draw.choices(UNITS, (70, 10, 9, 6, 5))[0],
            "died" if draw.random() < 0.004 * (age - 15) else "home"]


def _orders(seed: int, mark: str, rows: int = ROWS, people: int = PEOPLE) -> "list[list[str]]":
    """Each person's orders of medicines: their facts on every row, and whether each order was cancelled, or mixed."""
    draw = random.Random(seed)
    table: "list[list[str]]" = []
    for at in range(people):
        facts = _person(draw)
        cancels = draw.betavariate(2, 4) if draw.random() < 0.06 else 0.0
        mixes = draw.betavariate(0.6, 1.8) if draw.random() < 0.7 else 0.0
        for _order in range(rows):
            table += [[
                f"{mark}{100000 + at}", *facts, f"medicine {draw.randrange(60)}", "yes" if draw.random() < cancels else "no",
                "yes" if draw.random() < mixes else "no", str(draw.randrange(20000)),
            ]]
    return table


def _dealt_evenly(table: "list[list[str]]", seed: int) -> "list[list[str]]":
    """The table with as many marks, dealt over all of its rows: as a twin deals them that does not know whose they were."""
    draw = random.Random(seed)
    marked = [set(draw.sample(range(len(table)), sum(1 for row in table if row[place] == "yes"))) for place in MARKS]
    return [[*row[:7], *("yes" if at in chosen else "no" for chosen in marked), row[9]] for at, row in enumerate(table)]


def _said(outcome: twin_checks.Outcome) -> str:
    """What C5 says, on one line."""
    return " ".join(line for check in outcome.checks if check.code == "C5" for line in check.lines)


def _but_age(table: "list[list[str]]") -> "list[list[str]]":
    """The table without its column of ages."""
    return [[row[0], *row[2:]] for row in table]


def _with_facts_of(twin: "list[list[str]]", real: "list[list[str]]", people: int) -> "list[list[str]]":
    """The twin, so many of its people with the facts and the marks of as many real ones on their rows, and their own medicines."""
    draw = random.Random(people)
    given = dict(zip(draw.sample(sorted({row[0] for row in twin}), people), draw.sample(sorted({row[0] for row in real}), people)))
    of: "dict[str, list[list[str]]]" = {}
    for row in real:
        of.setdefault(row[0], []).append(row)
    seen: "dict[str, int]" = {}
    out: "list[list[str]]" = []
    for row in twin:
        if row[0] in given:
            one = of[given[row[0]]][seen.get(row[0], 0)]
            seen[row[0]] = seen.get(row[0], 0) + 1
            row = [row[0], *one[1:6], row[6], *one[7:9], row[9]]
        out.append(row)
    return out


def _stays(draw: random.Random) -> "list[str]":
    return [draw.choice(UNITS)] * ROWS


def _some_empty(values: "tuple[str, ...]", share: float) -> "object":
    def made(draw: random.Random) -> "list[str]":
        one = draw.choice(values)
        return ["" if draw.random() < share else one for _row in range(ROWS)]
    return made


def _changes_once(share: float) -> "object":
    def made(draw: random.Random) -> "list[str]":
        first, second, at = draw.choice(UNITS), draw.choice(UNITS), draw.randrange(1, ROWS)
        return [first] * at + [second] * (ROWS - at) if draw.random() < share else [first] * ROWS
    return made


def _appears_late(share: float) -> "object":
    def made(draw: random.Random) -> "list[str]":
        at = draw.randrange(ROWS) if draw.random() < share else ROWS
        return ["no"] * at + ["yes"] * (ROWS - at)
    return made


def _mark(share: float, first: float, second: float, no: str = "no") -> "object":
    def made(draw: random.Random) -> "list[str]":
        often = draw.betavariate(first, second) if draw.random() < share else 0.0
        return ["yes" if draw.random() < often else no for _row in range(ROWS)]
    return made


@pytest.mark.parametrize("made_as, goes", [
    pytest.param(_stays, False, id="a unit that stays"),
    pytest.param(_some_empty(UNITS, 0.3), False, id="a unit, three cells in ten empty"),
    pytest.param(_some_empty(("F", "M"), 0.2), False, id="a gender, two cells in ten empty"),
    pytest.param(_changes_once(0.3), False, id="a unit that changes once in three people of ten"),
    pytest.param(_changes_once(1.0), False, id="a unit that changes once in everybody"),
    pytest.param(_appears_late(0.1), False, id="a diagnosis that appears late in one of ten"),
    pytest.param(_mark(0.7, 0.6, 1.8), True, id="a mark most people have on some rows"),
    pytest.param(_mark(0.06, 2, 4), True, id="a mark few people have on a third of their rows"),
    pytest.param(_mark(0.06, 2, 4, ""), True, id="the same, its cell empty where it is not"),
])
def test_a_mark_goes_and_a_fact_stays(made_as: "object", goes: bool) -> None:
    """Of 1,200 people of seventeen rows. Red where an empty cell is read as a value that people hold, for the gender goes, and where it cannot be the usual one, for the mark with empty cells stays."""
    for seed in range(5):
        draw = random.Random(seed)
        cells = [cell for _at in range(PEOPLE) for cell in made_as(draw)]  # type: ignore[operator]
        digests = [twin_checks._MISSING_DIGEST if cell == "" else twin_checks._digest("l" + cell) for cell in cells]
        people = twin_checks._people_read([at // ROWS for at in range(len(cells))], PEOPLE)
        assert twin_checks._alike(digests, people), "it is a column in which a person's rows are alike"
        assert twin_checks._comes_and_goes(digests, people) is goes


def test_a_unit_on_half_of_a_persons_rows_is_theirs() -> None:
    """A unit that changes once in everybody, to another one, of six rows a person. Red where MORE than half of the rows is asked for: one person in five has two units on three rows each."""
    draw = random.Random(3)
    cells: "list[str]" = []
    for _at in range(PEOPLE):
        (first, second), at = draw.sample(UNITS, 2), draw.randrange(1, 6)
        cells += [first] * at + [second] * (6 - at)
    people = twin_checks._people_read([at // 6 for at in range(len(cells))], PEOPLE)
    assert not twin_checks._comes_and_goes([twin_checks._digest("l" + cell) for cell in cells], people)


def test_of_nine_people_nothing_is_said() -> None:
    """A mark that nine people have, on one row of five: too few to say what it is, so it stays; ten are enough."""
    rows = [list(range(at * 5, at * 5 + 5)) for at in range(PEOPLE)]
    for holders, goes in ((9, False), (10, True)):
        digests = [7 if at % 5 == 0 and at < holders * 5 else 5 for at in range(PEOPLE * 5)]
        assert twin_checks._comes_and_goes(digests, rows) is goes


WARD_HEAD = ["patient_id", "age", "gender", "ward", "pulse"]


def _stayed(seed: int, mark: str, wards: "list[list[str]]", alone: "tuple[str, str]") -> "list[list[str]]":
    """A patient's rows in each list of ``wards``, with an age and a gender that nobody but the first has together, and a pulse."""
    draw = random.Random(seed)
    table: "list[list[str]]" = []
    for at, held in enumerate(wards):
        age, gender = alone
        while at and (age, gender) == alone:
            age, gender = str(draw.randrange(20, 90)), draw.choice("FM")
        table += [[f"{mark}{100000 + at}", age, gender, ward, str(draw.randrange(50, 120))] for ward in held]
    return table


def _facts_given(twin: "list[list[str]]", real: "list[list[str]]", people: int) -> "list[list[str]]":
    """The twin, its last ``people`` with the age, the gender and the wards of the first real patient."""
    first = [row for row in real if row[0] == real[0][0]]
    last = sorted({row[0] for row in twin})[-people:]
    return [row for row in twin if row[0] not in set(last)] + [[who, *row[1:4], str(50 + at % 70)] for who in last for at, row in enumerate(first)]


def _wards_of(seed: int, people: int, first: int, second: int) -> "list[list[str]]":
    """So many rows in the ward that takes a patient in, and so many in the one where the patient stays."""
    draw = random.Random(seed)
    return [["ward0"] * first + ["ward8" if not at else f"ward{draw.randrange(1, 8)}"] * second for at in range(people)]


@pytest.mark.parametrize("first, second", [(26, 74), (26, 30), (60, 61)])
def test_a_ward_most_rows_are_in_is_a_fact_however_late_it_begins(first: int, second: int) -> None:
    """The reader's case: 26 rows in the ward of intake, then 74 where the patient stays. RED where a person's first fifty rows are read."""
    wards = _wards_of(1, 600, first, second)
    digests = [twin_checks._digest("l" + ward) for held in wards for ward in held]
    people = twin_checks._people_read([at // (first + second) for at in range(len(digests))], 600)
    assert twin_checks._alike(digests, people) and not twin_checks._comes_and_goes(digests, people)


def test_whoever_holds_five_less_usual_wards_is_one_person() -> None:
    """The reader's case: of 2,000 patients of ten rows nine were in five other wards, two rows each. RED where each pair of a patient and a
    ward is a holder, 45 of them and none on half of the rows; ten such patients are enough."""
    for holders, goes in ((9, False), (10, True)):
        wards = [[f"ward{1 + (at + day // 2) % 9}" if at < holders else "ward0" for day in range(10)] for at in range(2000)]
        digests = [twin_checks._digest("l" + ward) for held in wards for ward in held]
        people = twin_checks._people_read([at // 10 for at in range(len(digests))], 2000)
        assert twin_checks._comes_and_goes(digests, people) is goes, holders


@pytest.mark.parametrize("case", ["a ward that begins late", "nine patients of five wards"])
def test_the_facts_of_one_patient_on_sixty_people_are_found(tmp_path: pathlib.Path, case: str) -> None:
    """The reader's two cases from end to end: C5 refuses sixty made-up patients with the age, the gender and the ward of one real patient, and
    passes the twin without them."""
    if case == "a ward that begins late":
        ours, theirs = _wards_of(1, 900, 26, 30), _wards_of(2, 900, 26, 30)
        theirs[0] = theirs[1]
    else:
        ours, theirs = ([[f"ward{1 + (at + day // 2) % 9}" if at < 9 else "ward0" for day in range(10)] for at in range(2000)] for _side in range(2))
    real, twin = _stayed(1, "P", ours, ("34", "F")), _stayed(2, "T", theirs[1:], ("35", "M"))
    answers = {"patient_id": "identifier", "gender": "no", "ward": "no"}
    honest = made.checked(tmp_path, WARD_HEAD, real, twin, answers, person="patient_id")
    assert "C5" not in made.failed(honest), _said(honest)
    outcome = made.checked(tmp_path, WARD_HEAD, real, _facts_given(twin, real, 60), answers, person="patient_id")
    assert "C5" in made.failed(outcome), _said(outcome)


def test_the_report_says_how_many_went_and_names_none(tmp_path: pathlib.Path) -> None:
    """Red before: seven columns were read as facts, the two marks among them."""
    said = _said(made.checked(tmp_path, HEAD, _orders(1, "P"), _orders(2, "T"), ANSWERS, person="patient_id"))
    assert f"of 5 columns (3 more are not read: 1 say nothing of the person, {GONE})" in said, said
    assert "cancelled" not in said and "mixed" not in said


def test_the_real_table_settles_it(tmp_path: pathlib.Path) -> None:
    """A twin whose marks stay with a person from the first row to the last, and whose units come and go, is read by the same five columns."""
    twin = _orders(2, "T")
    first = {row[0]: row for row in reversed(twin)}
    twin = [[*row[:4], UNITS[at % 5], *row[5:7], *first[row[0]][7:9], row[9]] for at, row in enumerate(twin)]
    said = _said(made.checked(tmp_path, HEAD, _orders(1, "P"), twin, ANSWERS, person="patient_id"))
    assert f"of 5 columns (3 more are not read: 1 say nothing of the person, {GONE})" in said, said


def test_a_twin_that_copied_nobody_passes(tmp_path: pathlib.Path) -> None:
    """A second sample of the same patients whose marks are dealt evenly over its orders. Red before: refused by C5 alone, 1,089 per 10,000 for 900 allowed, as eight such samples of twenty-nine of this table were; without the marks none of them is."""
    real, twin = _but_age(_orders(201, "P")), _but_age(_dealt_evenly(_orders(206, "T"), 5))
    outcome = made.checked(tmp_path, [HEAD[0], *HEAD[2:]], real, twin, ANSWERS, person="patient_id")
    assert made.failed(outcome) == [], _said(outcome)


def test_copied_people_are_found_without_the_marks(tmp_path: pathlib.Path) -> None:
    """Three hundred and fifty of 1,200 people with the facts and the marks of a real one. Red before: the marks, dealt evenly over the others, hid them."""
    real = _orders(201, "P")
    twin = _with_facts_of(_dealt_evenly(_orders(206, "T"), 5), real, 350)
    assert "C5" in made.failed(made.checked(tmp_path, HEAD, real, twin, ANSWERS, person="patient_id"))


def test_fewer_than_five_rows_a_person_are_read_as_before(tmp_path: pathlib.Path) -> None:
    """Of a table of four rows a person every column of few values is read, as ever."""
    said = _said(made.checked(tmp_path, HEAD, _orders(1, "P", 4, 5100), _orders(2, "T", 4, 5100), ANSWERS, person="patient_id"))
    assert "of 8 columns are held by one real person" in said and "come and go" not in said, said


def test_a_table_of_marks_alone_says_why_nothing_is_read(tmp_path: pathlib.Path) -> None:
    """WHAT THIS LETS GO: people who are told apart by nothing but such marks are told apart by none of C5's columns, and it says so."""
    real, twin = ([[row[0], *row[6:]] for row in _orders(seed, mark)] for seed, mark in ((1, "P"), (2, "T")))
    outcome = made.checked(tmp_path, [HEAD[0], *HEAD[6:]], real, twin, {name: ANSWERS[name] for name in ANSWERS if name in HEAD[6:] or name == HEAD[0]}, person="patient_id")
    assert "None of the 3 column(s) of few values says anything of the person" in _said(outcome)
    assert "or comes and goes on the rows of the same person" in _said(outcome)
