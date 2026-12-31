"""Gate file of plan P4-D777 (version 0.1.1): what is compared is settled once, on the real table, and nothing in how the twin is written takes a column out of the comparison.

THE FAULT, inherited from version 0.1.0 and found while the allowances of the last check were read again. C5 looks for made-up people who
carry the facts of a real person who is alone with them: an age, a ward, a gender, a payer, a weight. A column of numbers is one of these
facts where it has few different values, 101 at most, and each table's own values were counted: a weight in whole kilos, a pulse or a
pressure has about a hundred, so it was a fact of the real people and none of the twin's, or the other way round. Two people were then
never alike, whoever had been copied: 400 of 2,000 patients copied with every fact passed all five checks.

THE SAME IN OTHER CLOTHES. A fact that the twin leaves empty, or writes otherwise (`85 kg`, pounds), is never what a real person has beside the
other facts, and hid everybody too. And a day of a visit without its hour is never that day with it: the whole courses of visits of 1,000
patients of 2,000, copied with the hour left out, met nobody. (An hour that the twin adds was thought of before.)

AND WHOLE ROWS. In a table of one row a patient C1 asks for rows equal in every column and C2 for the nearest one: a column that the twin leaves
empty, or writes otherwise, makes no row equal and puts every one as far away. Of 20,500 patients 20 copied rows are refused as they are; with
the insurer left empty 200 passed all five checks.

WHAT IT HOLDS, each red without the condition it names:
* the real table settles the list: with more values in the twin or fewer, on either side of the limit, both are read by the same columns,
  and copied people are found; an honest twin of such a table passes;
* a column of which fewer than half of the twin's cells are what the real table's are (left empty, other words, another unit, one value for
  everybody) is compared as before, and once more without it: C1, C2 and C5 then say what they say of a table that has not that column,
  line for line; what was copied with that column too is still found with it; a twin that copied nobody passes;
* every cell of the twin is counted for that, and not the rows C2 draws alone (plan P4-D780, the sixth outside reading's second case);
* visits that the twin writes without the hour are read at their day in both tables: as in a table that has no hours, line for line;
* a column the twin has not at all is refused in words before anything is read.
Every table is invented here, at run time.
"""

from __future__ import annotations

import datetime
import pathlib
import random

import pytest

from synthtwin import errors, twin_checks

import check_tables as made

HEAD = ["patient_id", "age", "gender", "ward", "payer", "weight_kilos", "pressure", "seen_on"]
ANSWERS = {"patient_id": "identifier", "gender": "no", "ward": "no", "payer": "no"}
WARDS = ("births", "children", "surgery", "heart", "elderly", "eye")
PAYERS = ("public", "fund a", "fund b", "self")
WEIGHT = 4  # its place among a person's facts


def _people(seed: int, people: int, weights: int) -> "list[list[str]]":
    """So many people's age, gender, ward, payer and weight, the weights of just so many different whole kilos."""
    draw = random.Random(seed)
    found: "list[list[str]]" = []
    for at in range(people):
        weight = at if at < weights else min(weights - 1, max(0, round(draw.gauss(weights * 0.55, weights * 0.17))))
        found += [[
            str(min(88, max(1, round(draw.gauss(50, 22))))), draw.choice("FM"), draw.choices(WARDS, (12, 14, 30, 20, 16, 8))[0],
            draw.choices(PAYERS, (40, 25, 25, 10))[0], str(9 + weight),
        ]]
    return found


def _alone(people: "list[list[str]]") -> "list[list[str]]":
    """Those who share all of their facts with nobody."""
    return [one for one in people if people.count(one) == 1]


def _with_copies(twin: "list[list[str]]", real: "list[list[str]]", copies: int) -> "list[list[str]]":
    """The twin's people, the last of them with all the facts of real people who are alone with them; no weight the twin has not."""
    written = {one[WEIGHT] for one in twin}
    chosen = random.Random(5).sample([one for one in _alone(real) if one[WEIGHT] in written], copies)
    return twin[: len(twin) - copies] + [list(one) for one in chosen]


def _weights(people: "list[list[str]]") -> int:
    return len({one[WEIGHT] for one in people})


def _rows(people: "list[list[str]]", mark: str, seed: int, visits: int = 5) -> "list[list[str]]":
    """Each person's visits: a pressure and a day of the table's own, which say nothing of the person where there are five or more."""
    draw = random.Random(seed)
    return [
        [f"{mark}{100000 + at}", *facts, str(round(draw.gauss(128, 17))), f"2031-{draw.randrange(1, 13):02d}-{draw.randrange(1, 29):02d}"]
        for at, facts in enumerate(people) for _visit in range(visits)
    ]


def _judged(folder: pathlib.Path, real: "list[list[str]]", twin: "list[list[str]]", visits: int = 5) -> twin_checks.Outcome:
    return made.checked(folder, HEAD, _rows(real, "P", 7, visits), _rows(twin, "T", 8, visits), ANSWERS, person="patient_id")


@pytest.mark.parametrize(("ours", "theirs"), [(101, 102), (102, 101), (90, 130), (130, 90), (90, 90), (130, 130)])
def test_people_copied_with_every_fact_are_found_however_many_weights_either_table_has(tmp_path, ours, theirs):
    """A tenth of the people carry every fact of a real person; the last two tables lie on one side of the limit, and were read before."""
    real = _people(1, 700, ours)
    twin = _with_copies(_people(2, 700, theirs), real, 70)
    assert (_weights(real), _weights(twin)) == (ours, theirs)
    outcome = _judged(tmp_path, real, twin)
    assert "C5" in made.failed(outcome), made.lines_of(outcome, "C5")


@pytest.mark.parametrize(("ours", "theirs"), [(101, 102), (102, 101), (90, 130), (130, 90)])
def test_a_twin_that_copied_nobody_passes_however_many_weights_either_table_has(tmp_path, ours, theirs):
    for seed in (2, 3, 4):
        outcome = _judged(tmp_path, _people(1, 700, ours), _people(seed, 700, theirs))
        assert "C5" not in made.failed(outcome), made.lines_of(outcome, "C5")


def test_both_tables_are_read_by_the_same_columns_whatever_values_either_has(tmp_path):
    """Twenty pairs of tables with 97 to 105 weights on either side, some of them with blanks: as many columns, and as many of numbers, make the combinations of both."""
    draw = random.Random(11)
    for at in range(20):
        ours, theirs = _people(at, 260, draw.randrange(97, 106)), _people(100 + at, 260, draw.randrange(97, 106))
        for people in (ours, theirs):
            for one in draw.sample(people, draw.choice((0, 0, 3))):
                one[WEIGHT] = ""
        sides = [
            twin_checks._read(made.write(tmp_path / f"{name}.csv", HEAD, _rows(people, "P", at)), "names")
            for name, people in (("ours", ours), ("theirs", theirs))
        ]
        real_side, real = twin_checks._walk_real(sides[0], None, "patient_id", 1)
        twin_side, _twin = twin_checks._walk_twin(sides[1], real, [0])
        assert (real_side.combined, len(real_side.numbered)) == (twin_side.combined, len(twin_side.numbered))
        parts = [twin_checks._combination_parts(side, real, ours) for side, ours in zip(sides, (True, False))]
        assert len(parts[0][0]) == len(parts[1][0]) == real_side.combined


# -- a fact that the twin leaves empty, or writes otherwise -------------------------------------------------------------

AGAIN = "Read once more without 1 column(s) that the twin leaves empty or writes otherwise:"
OTHERWISE = {
    "weight empty": (WEIGHT, lambda cell: ""),
    "weight N/A": (WEIGHT, lambda cell: "N/A"),
    "weight as 85 kg": (WEIGHT, lambda cell: f"{cell} kg"),
    "weight in pounds": (WEIGHT, lambda cell: f"{float(cell) * 2.2046:.1f}"),  # a few of them are a number of kilos too
    "payer empty": (3, lambda cell: ""),
    "payer in other words": (3, lambda cell: f"plan {cell}"),
    "age empty": (0, lambda cell: ""),
    "age as 85 years": (0, lambda cell: f"{cell} years"),
}


def _changed(people: "list[list[str]]", way: str) -> "list[list[str]]":
    at, change = OTHERWISE[way]
    return [one[:at] + [change(one[at])] + one[at + 1:] for one in people]


@pytest.mark.parametrize("way", list(OTHERWISE))
def test_a_fact_the_twin_leaves_empty_or_writes_otherwise_hides_nobody(tmp_path, way):
    """People copied with all their other facts are found as in a table that has not that column, line for line; and a twin that copied nobody passes."""
    real, honest = _people(1, 700, 90), _people(2, 700, 90)
    copied = made.failed(_judged(tmp_path, real, _changed(_with_copies(honest, real, 200), way)))
    assert "C5" in copied
    outcome = _judged(tmp_path, real, _changed(honest, way))
    lines = made.lines_of(outcome, "C5").split("\n")
    assert "C5" not in made.failed(outcome) and lines.count(AGAIN) == 1

    def without(rows: "list[list[str]]") -> "list[list[str]]":
        return [row[: OTHERWISE[way][0] + 1] + row[OTHERWISE[way][0] + 2:] for row in rows]

    answers = {name: ANSWERS[name] for name in ANSWERS if name != HEAD[OTHERWISE[way][0] + 1]}
    fewer = made.checked(tmp_path, without([HEAD])[0], without(_rows(real, "P", 7)), without(_rows(honest, "T", 8)), answers, person="patient_id")
    assert lines[lines.index(AGAIN) + 1:] == made.lines_of(fewer, "C5").split("\n")


def test_people_copied_with_a_fact_that_most_of_the_twin_writes_otherwise_are_found_with_it(tmp_path):
    """Nine people in ten have their weight in pounds, and the tenth is a real person whole: the look without the weight is one more, not another."""
    real, honest = _people(1, 700, 90), _people(2, 700, 90)
    twin = _changed(honest[:630], "weight in pounds") + _with_copies(honest, real, 70)[630:]
    outcome = _judged(tmp_path, real, twin)
    lines = made.lines_of(outcome, "C5").split("\n")
    assert AGAIN in lines and "C5" in made.failed(outcome)


def test_a_column_empty_in_the_real_table_and_filled_in_the_twin_hides_nobody(tmp_path):
    real, honest = _people(1, 700, 90), _people(2, 700, 90)
    empty = [one[:3] + [""] + one[4:] for one in real]
    assert "C5" in made.failed(_judged(tmp_path, empty, _with_copies(honest, real, 70)))
    assert "C5" not in made.failed(_judged(tmp_path, empty, honest))


@pytest.mark.parametrize(("place", "value"), [(0, "50"), (2, "surgery"), (3, "self"), (WEIGHT, "60")])
def test_one_value_written_for_everybody_hides_nobody(tmp_path, place, value):
    """The value is one the real table has, and most people have another."""
    real, honest = _people(1, 700, 90), _people(2, 700, 90)

    def same(people: "list[list[str]]") -> "list[list[str]]":
        return [one[:place] + [value] + one[place + 1:] for one in people]

    assert "C5" in made.failed(_judged(tmp_path, real, same(_with_copies(honest, real, 200))))
    assert "C5" not in made.failed(_judged(tmp_path, real, same(honest)))


def test_what_written_otherwise_means():
    """Fewer than half of the cells what the real table's are, value for value, an empty cell being a value too; whatever the two numbers of rows."""
    ours = twin_checks._counted([5, 5, 5, 7, 7, 9])
    assert ours == {5: 3, 7: 2, 9: 1} and twin_checks._counted(b"\x05\x05\x07") == {5: 2, 7: 1}

    def otherwise(theirs: "list[int]") -> bool:
        return twin_checks._written_otherwise(ours, twin_checks._counted(theirs))

    assert not otherwise([5, 5, 7, 7, 9, 9]) and not otherwise([5] * 6)  # ...three of six are fives there too
    assert otherwise([7] * 6) and otherwise([9] * 6) and otherwise([4] * 6)
    assert not otherwise([5, 7, 9, 4, 4, 4]) and otherwise([5, 7, 4, 4, 4, 4])
    assert not otherwise([5, 7, 9, 4, 4, 4] * 7) and otherwise([5, 7, 4, 4, 4, 4] * 7)


def test_a_column_the_twin_has_not_is_refused_in_words(tmp_path):
    real = _rows(_people(1, 400, 90), "P", 7)
    paths = [made.write(tmp_path / "table.csv", HEAD, real), made.write(tmp_path / "twin.csv", HEAD[:5] + HEAD[6:], [row[:5] + row[6:] for row in real])]
    with pytest.raises(errors.ProfileError, match="The twin's columns are not the real table's"):
        twin_checks.run_checks(paths[0], paths[1], person="patient_id", small_tables_refused=False)


# -- a day of a visit written without its hour --------------------------------------------------------------------------

VISITS_HEAD = ["patient_id", "seen_at", "weight_kilos"]


def _courses(seed: int, people: int = 300, visits: int = 8) -> "list[list[datetime.datetime]]":
    draw = random.Random(seed)
    return [
        sorted(datetime.datetime(2031, 1, 1) + datetime.timedelta(minutes=draw.randrange(500 * 1440)) for _visit in range(visits))
        for _person in range(people)
    ]


def _visits(courses: "list[list[datetime.datetime]]", mark: str, seed: int, form: str) -> "list[list[str]]":
    draw = random.Random(seed)
    return [[f"{mark}{100000 + at}", when.strftime(form), f"{draw.gauss(128, 17):.2f}"] for at, one in enumerate(courses) for when in one]


HOUR, DAY = "%Y-%m-%d %H:%M", "%Y-%m-%d"


def _held_to(folder: pathlib.Path, ours: "list[list[str]]", theirs: "list[list[str]]") -> twin_checks.Outcome:
    return made.checked(folder, VISITS_HEAD, ours, theirs, {"patient_id": "identifier"}, person="patient_id")


def test_a_course_of_visits_copied_without_the_hour_is_found(tmp_path):
    """One patient of 300 is enough; the lines are those of the same two tables where neither has an hour; and a twin that copied nobody passes."""
    mine, honest = _courses(1), _courses(2)
    copied = honest[:-1] + [mine[150]]
    outcome = _held_to(tmp_path, _visits(mine, "P", 3, HOUR), _visits(copied, "T", 4, DAY))
    assert "C3" in made.failed(outcome), made.lines_of(outcome, "C3")
    days = _held_to(tmp_path, _visits(mine, "P", 3, DAY), _visits(copied, "T", 4, DAY))
    for code in ("C3", "C4"):
        assert made.lines_of(outcome, code) == made.lines_of(days, code)
    assert made.failed(_held_to(tmp_path, _visits(mine, "P", 3, HOUR), _visits(honest, "T", 4, DAY))) == []


def test_hours_on_both_sides_are_read_as_before(tmp_path):
    """The course as it is written, hours and all, is found; and the times of day are not thrown away where the twin has them."""
    mine, honest = _courses(1), _courses(2)
    outcome = _held_to(tmp_path, _visits(mine, "P", 3, HOUR), _visits(honest[:-1] + [mine[150]], "T", 4, HOUR))
    assert "C3" in made.failed(outcome)
    paths = [made.write(tmp_path / f"{name}.csv", VISITS_HEAD, _visits(one, "P", 3, HOUR)) for name, one in (("a", mine), ("b", honest))]
    _side, real = twin_checks._walk_real(twin_checks._read(paths[0], "names"), None, "patient_id", 1)
    _side, twin = twin_checks._walk_twin(twin_checks._read(paths[1], "names"), real, [0])
    assert real.hours == {1} and twin.by_day == [] and not real.plan.columns[1].days


@pytest.mark.parametrize(("hours", "again"), [(100, True), (1, False)])
def test_a_few_hours_among_days_are_no_reason_to_read_twice(tmp_path, hours, again):
    """So many of the 2,400 real cells hold an hour, the others a day alone; the twin holds none. Under one cell in a hundred, those that have none are compared as they stand."""
    rows = _visits(_courses(1), "P", 3, DAY)
    for row in rows[:: len(rows) // hours][:hours]:
        row[1] += " 08:15"
    paths = [made.write(tmp_path / "a.csv", VISITS_HEAD, rows), made.write(tmp_path / "b.csv", VISITS_HEAD, _visits(_courses(2), "T", 4, DAY))]
    _side, real = twin_checks._walk_real(twin_checks._read(paths[0], "names"), None, "patient_id", 1)
    _side, twin = twin_checks._walk_twin(twin_checks._read(paths[1], "names"), real, [0])
    assert twin.by_day == ([1] if again else [])


# -- whole rows, in a table of one row a patient ------------------------------------------------------------------------

ROW_HEAD = ["patient_id", "age", "ward", "gender", "payer", "weight_kilos", "pulse", "admitted_on"]
CHANGED = {
    "payer empty": ((4,), lambda cell: ""),
    "weight as 85 kg": ((5,), lambda cell: f"{cell} kg"),
    "weight in pounds": ((5,), lambda cell: str(round(float(cell) * 2.2046))),
    "day empty": ((7,), lambda cell: ""),
    "one ward for everybody": ((2,), lambda cell: "eye"),
    "payer and day empty": ((4, 7), lambda cell: ""),
}


def _patients(seed: int, many: int, mark: str) -> "list[list[str]]":
    draw = random.Random(seed)
    return [[
        f"{mark}{100000 + at}", str(draw.randrange(1, 90)), draw.choices(WARDS, (12, 14, 30, 20, 16, 8))[0], draw.choice("FM"),
        draw.choices(PAYERS, (40, 25, 25, 10))[0], str(min(150, max(28, round(draw.gauss(76, 18))))),
        str(min(150, max(40, round(draw.gauss(78, 12))))), f"2031-{draw.randrange(1, 13):02d}-{draw.randrange(1, 29):02d}",
    ] for at in range(many)]


def _rows_copied(twin: "list[list[str]]", real: "list[list[str]]", copies: int) -> "list[list[str]]":
    """The twin's rows, the last of them real ones whole under the twin's own numbers."""
    chosen = random.Random(5).sample(real, copies)
    kept = len(twin) - copies
    return twin[:kept] + [[row[0], *one[1:]] for row, one in zip(twin[kept:], chosen)]


def _row_by_row(folder: pathlib.Path, real: "list[list[str]]", twin: "list[list[str]]", out: "tuple[int, ...]" = ()) -> twin_checks.Outcome:
    head, ours, theirs = ([[cell for at, cell in enumerate(row) if at not in out] for row in table] for table in ([ROW_HEAD], real, twin))
    return made.checked(folder, head[0], ours, theirs, {name: ANSWERS[name] for name in ANSWERS if name in head[0]}, person="patient_id")


def _again(outcome: twin_checks.Outcome, code: str) -> "list[str]":
    """What a check says once more without a column or more; nothing where it was asked once."""
    lines = made.lines_of(outcome, code).split("\n")
    marks = [at for at, line in enumerate(lines) if line.startswith("Read once more without ")]
    return lines[marks[0] + 1:] if marks else []


@pytest.mark.parametrize("way", list(CHANGED))
def test_whole_rows_are_found_whatever_the_twin_makes_of_a_column(tmp_path, way):
    """Sixty of 3,000: C1 and C2 find them, by the lines of a table without the column; a twin that copied nobody passes."""
    places, change = CHANGED[way]
    real, honest = _patients(1, 3000, "P"), _patients(2, 3000, "T")

    def changed(rows: "list[list[str]]") -> "list[list[str]]":
        return [[change(cell) if at in places else cell for at, cell in enumerate(row)] for row in rows]

    copied = _rows_copied(honest, real, 60)
    outcome = _row_by_row(tmp_path, real, changed(copied))
    assert {"C1", "C2"} <= set(made.failed(outcome))
    fewer = _row_by_row(tmp_path, real, copied, places)
    for code in ("C1", "C2"):
        assert _again(outcome, code) == made.lines_of(fewer, code).split("\n")
    assert made.failed(_row_by_row(tmp_path, real, changed(honest))) == []


def test_a_column_is_counted_in_every_row_and_not_in_those_c2_draws(tmp_path, monkeypatch):
    """The reader's case in small: 80,000 patients, the weights of the 20,140 that C2 draws as they are, all others `85 kg`, and among these 1,000
    real records under new numbers. All five checks accepted it: the rows drawn said that the weight is written as the table has it."""
    monkeypatch.setattr(twin_checks, "QUERY_ROWS", 700)
    real, honest = _patients(1, 3000, "P"), _patients(2, 3000, "T")
    drawn = set(twin_checks._chosen_rows(3000, 700, twin_checks.DEFAULT_SEED, 2))
    assert 600 < len(drawn) < 800
    twin = [list(row) for row in honest]
    for one, at in zip(random.Random(5).sample(real, 60), [at for at in range(3000) if at not in drawn][-60:]):
        twin[at] = [twin[at][0], *one[1:]]

    def changed(rows: "list[list[str]]") -> "list[list[str]]":
        return [row if at in drawn else [*row[:5], f"{row[5]} kg", *row[6:]] for at, row in enumerate(rows)]

    outcome = _row_by_row(tmp_path, real, changed(twin))
    assert "C1" in made.failed(outcome)
    assert _again(outcome, "C1") == made.lines_of(_row_by_row(tmp_path, real, twin, (5,)), "C1").split("\n")
    assert made.failed(_row_by_row(tmp_path, real, changed(honest))) == []


def test_rows_copied_with_a_column_that_most_of_the_twin_writes_otherwise_are_found_with_it(tmp_path):
    """The look without the column is one more, not another: here all but the ward and the gender are left empty in nine rows of ten, and the tenth is real whole."""
    real, honest = _patients(1, 3000, "P"), _patients(2, 3000, "T")
    twin = [row[:1] + [""] + row[2:4] + [""] * 4 for row in honest[:2700]] + _rows_copied(honest, real, 300)[2700:]
    outcome = _row_by_row(tmp_path, real, twin)
    assert _again(outcome, "C1")[0].startswith("Not measured") or "C1" in made.failed(outcome)
    assert "C1" in made.failed(outcome)


def test_a_column_as_empty_in_the_twin_as_in_the_table_is_no_reason_to_ask_twice(tmp_path):
    """A day of death in 2 rows of 100, in both tables; and one that the table fills in 2 of 100 and the twin nowhere."""
    real, honest = _patients(1, 3000, "P"), _patients(2, 3000, "T")

    def rarely(rows: "list[list[str]]", every: int) -> "list[list[str]]":
        return [row[:7] + [row[7] if at % 50 < every else ""] for at, row in enumerate(rows)]

    for every in (1, 0):
        outcome = _row_by_row(tmp_path, rarely(real, 1), rarely(honest, every))
        assert made.failed(outcome) == [] and not any(_again(outcome, code) for code in ("C1", "C2", "C5"))


def test_a_weight_with_a_decimal_beside_whole_kilos_is_near_and_not_otherwise(tmp_path):
    """C2 reads `84.6` beside `85` as it always did, and so it is asked once."""
    real, honest = _patients(1, 3000, "P"), _patients(2, 3000, "T")
    draw = random.Random(9)
    outcome = _row_by_row(tmp_path, real, [row[:5] + [f"{float(row[5]) + draw.uniform(-0.4, 0.4):.1f}"] + row[6:] for row in _rows_copied(honest, real, 90)])
    assert "C2" in made.failed(outcome) and not _again(outcome, "C2")


def test_a_remark_that_the_twin_leaves_out_hides_no_row_from_c1(tmp_path):
    """C2 reads no text, and is asked once. Red where the texts are not among the columns left out: the remark that is nowhere in the twin keeps every row apart."""
    draw = random.Random(4)
    words = ["seen", "today", "with", "family", "stable", "plan", "agreed", "wound", "dry", "home", "tomorrow", "pain", "less", "walks", "eats", "well"]
    real, honest = ([row[:7] + [" ".join(draw.sample(words, 3))] for row in _patients(seed, 3000, mark)] for seed, mark in ((1, "P"), (2, "T")))

    def bare(rows: "list[list[str]]") -> twin_checks.Outcome:
        return made.checked(tmp_path, ROW_HEAD[:7] + ["remark"], real, [row[:7] + [""] for row in rows], {**ANSWERS, "remark": "no"}, person="patient_id")

    outcome = bare(_rows_copied(honest, real, 15))
    assert outcome.kinds[7] == twin_checks.KIND_TEXT and "C1" in made.failed(outcome)
    assert _again(outcome, "C1") and not _again(outcome, "C2")
    assert "C1" not in made.failed(bare(honest))


def test_the_decimals_of_a_value_that_the_twin_leaves_empty_say_nothing_of_the_other_columns(tmp_path):
    """A laboratory value of four decimals, on which no two patients meet, leaves C1 no allowance. Without it C1 allows what it allows a table that has none."""
    draw = random.Random(6)
    real, honest = ([row[:5] + [f"{draw.gauss(76, 18):.4f}"] + row[6:] for row in _patients(seed, 3000, mark)] for seed, mark in ((1, "P"), (2, "T")))
    copied = _rows_copied(honest, real, 60)
    outcome = _row_by_row(tmp_path, real, [row[:5] + [""] + row[6:] for row in copied])
    assert "C1" in made.failed(outcome)
    assert _again(outcome, "C1") == made.lines_of(_row_by_row(tmp_path, real, copied, (5,)), "C1").split("\n")


LIST_HEAD = ["patient_id", "code", "name", "unit", "flag", "value"]


def _entries(seed: int, mark: str) -> "list[list[str]]":
    """Rows of a catalogue of 40 tests, 5 a patient, with a flag; and a value of four decimals."""
    draw = random.Random(seed)
    return [
        [f"{mark}{100000 + at // 5}", f"T{which:02d}", f"test number {which}", ("g/l", "mmol/l", "%")[which % 3], draw.choice(("low", "usual", "high")), f"{draw.gauss(50, 9):.4f}"]
        for at in range(3000) for which in [draw.randrange(40)]
    ]


@pytest.mark.parametrize("emptied", [(4,), (5,), (4, 5)])
def test_rows_that_are_entries_of_a_list_once_a_column_is_left_out_say_nothing_of_anybody(tmp_path, emptied):
    """Without the value, or the flag and the value, the rows repeat: C1 reads anew which of them are a list's entries, and refuses no twin for holding them."""
    answers = {"patient_id": "identifier", "code": "code", "name": "no", "unit": "no", "flag": "no"}
    twin = [["" if at in emptied else cell for at, cell in enumerate(row)] for row in _entries(2, "T")]
    outcome = made.checked(tmp_path, LIST_HEAD, _entries(1, "P"), twin, answers, person="patient_id")
    assert "C1" not in made.failed(outcome), made.lines_of(outcome, "C1")
    assert (_again(outcome, "C1")[1].startswith("Not measured: a row of this table is an entry of a list")) == (5 in emptied)


def test_a_twin_that_leaves_every_column_empty_is_compared_with_nothing(tmp_path):
    real, honest = _patients(1, 3000, "P"), _patients(2, 3000, "T")
    outcome = _row_by_row(tmp_path, real, [row[:1] + [""] * 7 for row in honest])
    assert _again(outcome, "C1") == ["No other column is left to compare."]
    assert _again(outcome, "C2") == ["No column of numbers, dates or labels was read."]
    assert [check.measured for check in outcome.checks if check.code in ("C1", "C2", "C5")] == [False] * 3
