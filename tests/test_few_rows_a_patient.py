"""A patient of one, two or three rows keeps its dates, its schedule, its names and its row in the twin (lane FEW).

THE DEFECTS (release 0.1.0, tables invented here from other fields of
health). Where most patients hold one or two rows, a column whose value
hardly ever comes back in the same patient passed the patient layer's test of
a visit number, and one value a position replaced it:

* an admission's date and its time stamp were blank on every row, and a
  procedure of 200 names was written as one or two (plan P4-D700, D701);
* a surgeon's name was written on half the rows, the 30 commonest alone
  (P4-D701);
* a trial's patients of three rows all held the first three visits, a visit
  stood twice in a patient, and a crossover lost its third treatment
  (P4-D701, D703).

Beside them, a presenting complaint with a strong effect on one measurement
was read as the name of a test (P4-D702), and the step that gives patients
their course over time dealt the yes/no columns of two eyes again without the
pressure beside them (P4-D704).

A repeated answer kept its level whatever the visit, and a measurement written
before the visit in the table was drawn without it, so a course over the visits
was a third too flat (P4-D707, D708).

Every case checks VALUES: which cells are written, how many patients hold each
whole sequence, a difference between two groups. The tables are drawn here
from their seeds at run time; nothing is committed.
"""

from __future__ import annotations

import collections
import csv
import datetime
import io
import json
import math
import pathlib
import random
import statistics
import typing

import pytest

import reliability_battery as B
import reliability_tables as T
from synthtwin import inside, inside_dates, inside_groups, inside_keyed, inside_relations, inside_trajectories, installation

FLOOR = 11
ROWS = 20400
VISITS = (("Baseline", "0"), ("Month 3", "13"), ("Month 6", "26"), ("Month 12", "52"))
ARMS = ("active", "half", "placebo")
MOST = ("lung", "colon")
Table = typing.Dict[str, typing.List[str]]


# -- the tables, invented ---------------------------------------------------------------------------------------------


def _keys(draw: random.Random, count: int) -> "list[str]":
    return [f"{number}" for number in draw.sample(range(10_000_000, 99_999_999, 7), count)]


def _written(header: str, lines: "list[list[str]]") -> str:
    text = io.StringIO()
    writer = csv.writer(text, lineterminator="\n")
    writer.writerow(header.split(","))
    writer.writerows(lines)
    return text.getvalue()


def _admissions() -> str:
    """One or two admissions a patient: a date, a stamp, a procedure of 200 names, a surgeon of 60, a tumour's site
    that never comes back in the same patient and follows who the patient is (a breast's in women, a prostate's in men)."""
    draw = random.Random(700)
    keys = _keys(draw, ROWS)
    procedures = [f"{side} {part} repair" for part in ("hip", "knee", "colon", "hernia", "skin", "wrist", "ankle", "spine",
                  "lung", "liver", "neck", "elbow", "bowel", "vein", "nerve", "tendon", "rib", "jaw", "foot", "hand")
                  for side in ("open", "closed", "left", "right", "partial", "total", "early", "late", "first", "second")]
    surgeons = [f"{family}{end}, {given}" for family in ("Bram", "Corv", "Dell", "Fenn", "Garl", "Holt", "Jorv", "Kest",
                "Lind", "Marr") for end in ("o", "en") for given in ("Ada", "Bo", "Cy")]
    lines: "list[list[str]]" = []
    person = 0
    while len(lines) < ROWS:
        key, woman = keys[person], draw.choice("yn")
        person += 1
        day = datetime.datetime(2021, 1, 1, draw.randrange(24), draw.randrange(60)) + datetime.timedelta(
            days=draw.randrange(1400))
        sites = [*MOST, "breast" if woman == "y" else "prostate"]
        draw.shuffle(sites)
        for at in range(1 if draw.random() < 0.7 else 2):
            lines += [[key, woman, f"{day:%Y-%m-%d}", f"{day:%m/%d/%Y %H:%M}",
                       procedures[min(199, int(200 * draw.random() ** 1.7))],
                       surgeons[min(59, int(60 * draw.random() ** 1.4))], sites[at], f"{draw.randrange(1, 15)}"]]
            day += datetime.timedelta(days=draw.randrange(20, 300), minutes=draw.randrange(1440))
    return _written("pid,woman,admitted,entered,procedure,surgeon,site,nights", lines[:ROWS])


def _trial() -> str:
    """A crossover trial of four visits, each later one missed by some patients, three treatments in any order (the
    fourth visit without one), a week beside each visit and a score that falls under treatment."""
    draw = random.Random(703)
    keys = _keys(draw, ROWS)
    lines: "list[list[str]]" = []
    person = 0
    while len(lines) < ROWS:
        key, start = keys[person], datetime.date(2022, 1, 3) + datetime.timedelta(days=draw.randrange(700))
        person += 1
        own = draw.gauss(50, 8)
        order = draw.sample(ARMS, 3)
        here = [at for at in range(4) if at == 0 or draw.random() < (1.0, 0.8, 0.6, 0.7)[at]]
        for step in range(len(here)):
            visit, week = VISITS[here[step]]
            arm = order[step] if step < 3 else "none"
            seen = start + datetime.timedelta(days=7 * int(week) + draw.randrange(-3, 4))
            lines += [[key, f"{seen}", visit, week, arm,
                       f"{own - (6.0 if arm == 'active' else 3.0 if arm == 'half' else 0.0) + draw.gauss(0, 4):.1f}"]]
    return _written("pid,seen,visit,week,arm,score", lines[:ROWS])


def _eyes() -> str:
    """One examination a patient, one or both eyes: the pressure 5 higher in an eye with glaucoma, the two eyes of a
    patient alike."""
    draw = random.Random(704)
    keys = _keys(draw, ROWS)
    lines: "list[list[str]]" = []
    person = 0
    while len(lines) < ROWS:
        key, own = keys[person], draw.gauss(15, 2.5)
        person += 1
        day = datetime.date(2023, 1, 2) + datetime.timedelta(days=draw.randrange(500))
        for eye in ("right", "left") if draw.random() < 0.8 else (draw.choice(("right", "left")),):
            ill = draw.random() < 0.3
            lines += [[key, f"{day}", eye, "yes" if ill else "no",
                       f"{own + (5.0 if ill else 0.0) + draw.gauss(0, 1):.1f}"]]
    return _written("pid,seen,eye,glaucoma,pressure", lines[:ROWS])


def _births() -> str:
    """One to three births a mother, more than a year apart: her age written as a whole number, so it can stand twice,
    and the number of the birth, which counts up by one from the births she had before the table begins."""
    draw = random.Random(706)
    keys = _keys(draw, ROWS)
    lines: "list[list[str]]" = []
    person = 0
    while len(lines) < ROWS:
        key, own, before = keys[person], draw.gauss(0, 300), draw.choices(range(5), (42, 32, 15, 7, 4))[0]
        person += 1
        day, age = datetime.date(2017, 1, 1) + datetime.timedelta(days=draw.randrange(1500)), draw.gauss(28, 4.5)
        for step in range(draw.choices((1, 2, 3), (68, 25, 7))[0]):
            birth = before + step
            lines += [[key, f"{day}", f"{int(min(48, max(15, age)))}", f"{birth}",
                       f"{round(3300 + 90 * min(birth, 3) + own + draw.gauss(0, 330))}",
                       "Yes" if draw.random() < (0.2 if birth else 0.33) else "No"]]
            gap = draw.randrange(400, 1400)
            day += datetime.timedelta(days=gap)
            age += gap / 365.25
    return _written("pid,delivered,age,birth,weight,cesarean", lines[:ROWS])


class Made(typing.NamedTuple):
    """A table through the shipped commands: the real cells, the twin's, the description and the private record."""

    real: Table
    twin: Table
    described: "dict[str, typing.Any]"
    zones: "dict[str, typing.Any]"


def _read(text: str) -> Table:
    rows = list(csv.reader(io.StringIO(text)))
    return {name: [row[at] for row in rows[1:] if row] for at, name in enumerate(rows[0])}


def _made(tmp: pathlib.Path, name: str, text: str, knows: "dict[str, str]") -> Made:
    """One table described, its questions answered truthfully, its person named, and one twin written. The private
    folder is the test's own (a temporary folder holds no record)."""
    folder = tmp / "product"
    places = inside.Places(folder / "installation" / "synthtwin" / "inside", (), (), installation.system_name(), ())
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr("synthtwin.cli._INSIDE_RECORD_SHIPPED", True)
        patch.setattr(inside, "default_places", lambda: places)
        patch.setitem(T.FILES, "FEW", f"{name}.csv")
        patch.setitem(T.KNOWS, "FEW", {"pid": "identifier", **knows})
        patch.setitem(T.AGES, "FEW", ())
        patch.setitem(T.PERSON, "FEW", "pid")
        product = B.make_twins(folder, "FEW", text, (0,), False)
    assert product.twins, product.errors
    records = sorted(places.private.glob(f"*{inside.SUFFIX}"))
    assert records, "no private record was written"
    return Made(_read(text), _read(product.twins[0]),
                json.loads((folder / "out" / f"{name}-profile.json").read_text(encoding="utf-8")),
                typing.cast("dict[str, typing.Any]", inside.load_record(records[-1])["zones"]))


@pytest.fixture(scope="module")
def admissions(tmp_path_factory: pytest.TempPathFactory) -> Made:
    return _made(tmp_path_factory.mktemp("few-admissions"), "admissions", _admissions(),
                 {"nights": "measurement", "procedure": "keep", "surgeon": "keep", "site": "keep"})


@pytest.fixture(scope="module")
def trial(tmp_path_factory: pytest.TempPathFactory) -> Made:
    return _made(tmp_path_factory.mktemp("few-trial"), "trial", _trial(),
                 {"week": "measurement", "score": "measurement", "visit": "keep", "arm": "keep"})


@pytest.fixture(scope="module")
def eyes(tmp_path_factory: pytest.TempPathFactory) -> Made:
    return _made(tmp_path_factory.mktemp("few-eyes"), "eyes", _eyes(),
                 {"pressure": "measurement", "eye": "keep", "glaucoma": "keep"})


@pytest.fixture(scope="module")
def births(tmp_path_factory: pytest.TempPathFactory) -> Made:
    return _made(tmp_path_factory.mktemp("few-births"), "births", _births(),
                 {"age": "years", "birth": "measurement", "weight": "measurement", "cesarean": "keep"})


def _class(made: Made, column: str) -> str:
    grain = made.described["relationships"]["grain"]
    return next(entry["class"] for entry in grain["classes"] if entry["column"] == column)


def _persons_of(table: Table, column: str) -> "dict[str, set[str]]":
    """The persons who hold each value of a column."""
    out: "dict[str, set[str]]" = collections.defaultdict(set)
    for key, cell in zip(table["pid"], table[column]):
        out[cell].add(key)
    return out


def _sequences(table: Table, *columns: str) -> "collections.Counter[tuple[tuple[str, ...], ...]]":
    """How many persons hold each whole sequence of some columns' cells, each person's rows by the day `seen`."""
    rows: "dict[str, list[tuple[str, ...]]]" = collections.defaultdict(list)
    for at in range(len(table["pid"])):
        rows[table["pid"][at]].append((table["seen"][at], *(table[column][at] for column in columns)))
    return collections.Counter(tuple(line[1:] for line in sorted(rows[key], key=lambda line: line[0])) for key in rows)


def _twice(table: Table, column: str) -> float:
    """The share of persons of two rows or more who hold a value of a column twice."""
    held: "dict[str, list[str]]" = collections.defaultdict(list)
    for key, cell in zip(table["pid"], table[column]):
        held[key].append(cell)
    several = [cells for cells in held.values() if len(cells) > 1]
    return sum(len(set(cells)) < len(cells) for cells in several) / len(several)


# -- one or two admissions a patient -----------------------------------------------------------------------------------


@pytest.mark.parametrize("column", ["admitted", "entered"])
def test_a_date_of_patients_of_few_rows_is_written_on_every_row(admissions: Made, column: str) -> None:
    # Break: `_inside_record_written` reads the dates under the description written (0.1.0): every cell blank.
    assert _class(admissions, column) == "held", "the premise: the patient layer publishes nothing of the column"
    assert sum(cell != "" for cell in admissions.twin[column]) == ROWS
    real, twin = admissions.real[column], admissions.twin[column]
    layout = "%Y-%m-%d" if column == "admitted" else "%m/%d/%Y %H:%M"
    years = [collections.Counter(datetime.datetime.strptime(cell, layout).year for cell in cells) for cells in (real, twin)]
    for year in years[0]:
        assert abs(years[1][year] - years[0][year]) <= 0.03 * ROWS, (year, years)


def test_the_two_forms_of_one_date_agree(admissions: Made) -> None:
    same = sum(datetime.datetime.strptime(stamp, "%m/%d/%Y %H:%M").strftime("%Y-%m-%d") == day
               for day, stamp in zip(admissions.twin["admitted"], admissions.twin["entered"]))
    assert same >= 0.99 * ROWS, same


def test_a_label_of_many_values_is_no_visit_number(admissions: Made) -> None:
    # Break: `patient_layer.LIST_OFF_MOST` above one (the list kept whatever it writes): two names in the twin.
    assert _class(admissions, "procedure") != "position_like"
    enough = {name for name, held in _persons_of(admissions.real, "procedure").items() if len(held) >= FLOOR}
    assert len(enough) > 150
    written = set(admissions.twin["procedure"])
    assert len(written & enough) >= 0.9 * len(enough), (len(written & enough), len(enough))
    real, twin = (collections.Counter(table["procedure"]) for table in (admissions.real, admissions.twin))
    assert sum(abs(real[name] - twin[name]) for name in {*real, *twin}) / (2 * ROWS) <= 0.05


def test_a_surgeon_is_written_where_enough_patients_hold_the_name_and_nowhere_else(admissions: Made) -> None:
    # Break: `inside_holds.carried_spec` without the published names: 46 rows in 100 blank.
    held = _persons_of(admissions.real, "surgeon")
    assert sum(cell != "" for cell in admissions.twin["surgeon"]) >= 0.98 * ROWS
    known = {name for name in admissions.twin["surgeon"] if name in held}
    assert len(known) >= 0.9 * len(held)
    # HIPAA: a real name in the twin is one at least the floor's patients hold.
    assert all(len(held[name]) >= FLOOR for name in known), sorted(name for name in known if len(held[name]) < FLOOR)


def test_a_surgeon_the_person_does_not_release_stands_nowhere(tmp_path: pathlib.Path) -> None:
    """The same names, the privacy question answered that a value of the column could name a person: every row holds a
    made-up name and no name of the table stands anywhere in the twin, the visits written in whole sequences among
    them. Break: the column's own check (`columns` of the privacy answers) left out of the description."""
    made = _made(tmp_path, "admissions", _admissions(),
                 {"nights": "measurement", "procedure": "keep", "surgeon": "yes", "site": "keep"})
    real = set(made.real["surgeon"])
    assert sum(cell != "" for cell in made.twin["surgeon"]) >= 0.98 * ROWS
    assert {column: sorted(real & set(made.twin[column])) for column in made.twin if real & set(made.twin[column])} == {}
    # ...nor in the private record of the sequences, where nothing would ask for it.
    assert [name for name in real if name in json.dumps(made.zones["relations"], ensure_ascii=False)] == []


def test_a_second_tumour_follows_the_patient(admissions: Made) -> None:
    # Break: `SEQUENCE_ROUNDS` nought: the first site's draw alone settles the second's, and a woman holds a prostate's.
    for table in (admissions.real, admissions.twin):
        for site, wrong in (("prostate", "y"), ("breast", "n")):
            rows = [woman for woman, cell in zip(table["woman"], table["site"]) if cell == site]
            assert len(rows) > 0.1 * ROWS
            assert sum(woman == wrong for woman in rows) <= 0.03 * len(rows), (site, collections.Counter(rows))
    assert _twice(admissions.twin, "site") <= 0.01


# -- a trial's schedule -----------------------------------------------------------------------------------------------


def test_each_whole_schedule_keeps_its_patients(trial: Made) -> None:
    # Break: `inside_relations.SEQUENCES_KEPT` off: every patient of three rows holds the first three visits.
    real, twin = _sequences(trial.real, "visit"), _sequences(trial.twin, "visit")
    patients = [sum(counted.values()) for counted in (real, twin)]
    for schedule, count in real.items():
        if count >= FLOOR:
            share, made = count / patients[0], twin[schedule] / patients[1]
            assert abs(made - share) <= 0.012 + 0.1 * share, (schedule, share, made)
    assert _twice(trial.twin, "visit") == 0.0
    assert _twice(trial.twin, "arm") <= 0.01


def test_a_table_longer_than_a_block_of_the_draw_keeps_its_schedules(tmp_path: pathlib.Path) -> None:
    # Break: `_sequences_dealt` handing its patients over by their numbers of rows, not by their rows: a table of more rows
    # than `DRAW_BLOCK` stopped the draw, and its twin was written from the description alone (plan P4-D765).
    draw = random.Random(765)
    lines: "list[list[str]]" = []
    for key in _keys(draw, 6000):
        age, own = int(min(90, max(25, draw.gauss(55, 12)))), draw.gauss(50, 8)
        for visit in range(8):
            if visit and draw.random() < 0.03 + 0.004 * (age - 25):
                break
            lines += [[key, f"{age}", f"{visit}", f"{own - visit + draw.gauss(0, 4):.1f}"]]
    text = _written("pid,age,visit,score", lines)
    twins: "list[Table]" = []
    for block in (inside_relations.DRAW_BLOCK, 997):
        with pytest.MonkeyPatch.context() as patch:
            patch.setattr(inside_relations, "DRAW_BLOCK", block)
            made = _made(tmp_path / f"{block}", "numbered", text,
                         {"age": "measurement", "visit": "measurement", "score": "measurement"})
        assert [entry["kind"] for entry in made.zones["relations"]["columns"]
                if inside_relations.SEQUENCES_KEY in entry] == [inside_relations.NUMBER]
        twins += [made.twin]
    assert twins[0] == twins[1]


def test_a_visit_and_its_week_stay_one_schedule(trial: Made) -> None:
    # Break: each column's sequences counted alone (`sequences_written` without its sets): 89 rows in 100 agree.
    weeks = dict(VISITS)
    assert sum(weeks[visit] == week for visit, week in zip(trial.twin["visit"], trial.twin["week"])) == ROWS


def test_a_crossover_keeps_every_treatment_and_its_effect(trial: Made) -> None:
    first = {}
    effects = {}
    for name, table in (("real", trial.real), ("twin", trial.twin)):
        opens = collections.Counter(sequence[0][0] for sequence in _sequences(table, "arm").elements())
        first[name] = {arm: opens[arm] / sum(opens.values()) for arm in ARMS}
        scores = {arm: statistics.fmean(float(score) for one, score in zip(table["arm"], table["score"])
                                        if one == arm and score) for arm in ARMS}
        effects[name] = scores["active"] - scores["placebo"]
    for arm in ARMS:
        assert abs(first["twin"][arm] - first["real"][arm]) <= 0.03, first
    assert effects["real"] == pytest.approx(-6.0, abs=0.4)
    assert effects["twin"] == pytest.approx(effects["real"], abs=1.2), effects


def test_the_record_keeps_no_sequence_of_fewer_patients_than_the_floor(trial: Made) -> None:
    # HIPAA: the private record itself lists only sequences at least the floor's patients hold, each a real count.
    held = {entry["name"]: entry[inside_relations.SEQUENCES_KEY] for entry in trial.zones["relations"]["columns"]
            if inside_relations.SEQUENCES_KEY in entry}
    assert {"visit", "week"} <= set(held)
    assert held["visit"][0] == held["week"][0], "a visit and its week are counted together"
    assert [count for _values, count in held["visit"][1]] == [count for _values, count in held["week"][1]]
    for name in held:
        assert held[name][1] and all(count >= FLOOR for _values, count in held[name][1]), name


# -- two eyes of one patient -------------------------------------------------------------------------------------------


def _pressure(table: Table, column: str, one: str, other: str) -> float:
    cells = {level: [float(value) for value, held in zip(table["pressure"], table[column]) if held == level and value]
             for level in (one, other)}
    return statistics.fmean(cells[one]) - statistics.fmean(cells[other])


def test_two_eyes_keep_the_pressure_beside_their_illness(eyes: Made) -> None:
    # Break: `inside_trajectories.COURSE_SHARE` nought: the difference 5.0 in the real table, 0.0 in the twin.
    real, twin = (_pressure(table, "glaucoma", "yes", "no") for table in (eyes.real, eyes.twin))
    assert real == pytest.approx(5.0, abs=0.3)
    assert twin == pytest.approx(real, abs=0.5), (real, twin)
    pairs = []
    for table in (eyes.real, eyes.twin):
        both: "dict[str, list[float]]" = collections.defaultdict(list)
        for key, value, ill in zip(table["pid"], table["pressure"], table["glaucoma"]):
            both[key].append(float(value) - (real if ill == "yes" else 0.0))
        two = [cells for cells in both.values() if len(cells) == 2]
        pairs += [statistics.correlation([cells[0] for cells in two], [cells[1] for cells in two])]
    assert pairs[1] >= pairs[0] - 0.12, pairs


def test_no_patient_has_one_eye_twice(eyes: Made) -> None:
    assert _twice(eyes.real, "eye") == 0.0
    assert _twice(eyes.twin, "eye") <= 0.01


def test_a_course_is_learnt_where_patients_hold_three_times() -> None:
    day = [0, 1, 2, 0, 0, 0, 0, 1]
    three_days, one_day, two_days = [0, 1, 2], [3, 4, 5], [6, 7]
    assert inside_trajectories._holds_a_course([three_days], typing.cast("list[int | None]", day))
    # ...three rows of one day are no course, nor two days.
    assert not inside_trajectories._holds_a_course([one_day], typing.cast("list[int | None]", day))
    assert not inside_trajectories._holds_a_course([two_days, two_days, three_days], typing.cast("list[int | None]", day))
    # ...without a date the rows themselves are the times.
    assert inside_trajectories._holds_a_course([one_day], None)


# -- the count of whole sequences, by itself --------------------------------------------------------------------------


def _patients(sequences: "list[tuple[tuple[str, ...], int]]") -> "tuple[list[str], list[int]]":
    cells: "list[str]" = []
    owners: "list[int]" = []
    person = 0
    for values, count in sequences:
        for _one in range(count):
            cells += list(values)
            owners += [person] * len(values)
            person += 1
    return cells, owners


def test_sequences_are_counted_whole_and_only_at_the_floor() -> None:
    cells, owners = _patients([(("a", "b"), 40), (("b", "a"), 30), (("a",), 25), (("c", "a"), 3)])
    assert inside_relations.sequences_of(cells, owners, None, FLOOR) == [
        [["a"], 25], [["a", "b"], 40], [["b", "a"], 30]]
    # ...where they cover fewer than nine persons of two rows in ten, none is kept (a list of the patients' own).
    cells, owners = _patients([(("a", "b"), 40), (("b", "a"), 10), (("c", "a"), 9)])
    assert inside_relations.sequences_of(cells, owners, None, FLOOR) is None
    # ...nor where no person holds two rows, nor where a column holds more values than a schedule.
    cells, owners = _patients([(("a",), 400)])
    assert inside_relations.sequences_of(cells, owners, None, FLOOR) is None
    many = inside_relations.SEQUENCE_VALUES_MOST + 1
    cells, owners = _patients([((f"v{at}", f"w{at}"), FLOOR) for at in range(many)])
    assert inside_relations.sequences_of(cells, owners, None, FLOOR) is None


def test_a_sequence_is_read_in_the_order_of_the_dates() -> None:
    days = ["2024-03-02", "2024-03-01", "", "2024-03-01", "2024-03-01"]
    assert inside_dates.rows_in_time(days, "iso-date", [0, 0, 0, 1, 1]) == [1, 0, 2, 3, 4]
    assert inside_dates.rows_in_time(["x", "y"], "", [0, 0]) is None
    cells, owners = _patients([(("late", "early"), 60)])
    order = [row + 1 if row % 2 == 0 else row - 1 for row in range(len(cells))]
    assert inside_relations.sequences_of(cells, owners, order, FLOOR) == [[["early", "late"], 60]]


@pytest.mark.parametrize("coursed", [("birth",), ()])
def test_a_row_that_changes_places_keeps_the_number_of_its_birth(coursed: "tuple[str, ...]") -> None:
    """Six hundred mothers of two to four births, one age written twice for many of them: contents change places until no
    mother holds one age twice (the record's own rule), and only where the birth's number is kept (plan P4-D703) do each
    mother's births still count up one at a time; without it, the same trades break them."""
    draw = random.Random(705)
    cells: Table = {"pid": [], "birth": [], "age": []}
    for person in range(600):
        first, age = draw.randrange(3), draw.randrange(18, 34)
        for step in range(draw.randrange(2, 5)):
            cells["pid"] += [f"{person}"]
            cells["birth"] += [f"{first + step}"]
            cells["age"] += [f"{age}"]
            age += draw.randrange(3)
    zone = {"version": inside_groups.VERSION, "person": "pid", "group": "", "parent": "", "sequences": [], "flags": [],
            "distinct": [{"column": "age", "level": "person"}], "constant": [], "pointers": []}
    read = inside_groups.read_zone(zone, list(cells))
    assert read is not None
    plan = inside_groups.plan_of(read, cells, 0, coursed=coursed)
    twin = {name: [cells[name][plan.source[row]] for row in range(len(plan.source))] for name in ("birth", "age")}
    births: "dict[str, list[int]]" = {}
    ages: "dict[str, list[str]]" = {}
    for key, birth, age_there in zip(cells["pid"], twin["birth"], twin["age"]):
        births.setdefault(key, []).append(int(birth))
        ages.setdefault(key, []).append(age_there)
    twice = sum(1 for key in ages if len(set(ages[key])) < len(ages[key]))
    broken = sum(1 for key in births if births[key] != list(range(births[key][0], births[key][0] + len(births[key]))))
    assert plan.across > 100 and twice <= 12
    assert broken == 0 if coursed else broken > 100


def test_a_flag_brought_to_the_first_row_leaves_the_order_of_treatments() -> None:
    """A thousand patients of four treatments in one of two orders, the first row flagged; the draw put the flag on the
    second row of half of them. The flag comes to the first row with what its row holds, and the treatments stay where
    they stand: the trade had turned A, B, C, D into B, A, C, D (the outside review of version 0.1.1)."""
    cells: Table = {"pid": [], "arm": [], "first": [], "weight": []}
    for person in range(1000):
        arms = ["A", "B", "C", "D"] if person % 3 else ["B", "D", "A", "C"]
        flagged = person % 2
        for step in range(4):
            cells["pid"] += [f"{person}"]
            cells["arm"] += [arms[step]]
            cells["first"] += ["Y" if step == flagged else "N"]
            cells["weight"] += [f"{50 + person % 40}" if step == flagged else ""]
    zone = {"version": inside_groups.VERSION, "person": "pid", "group": "", "parent": "", "sequences": [], "distinct": [],
            "flags": [{"column": "first", "level": "person", "spelling": "Y", "first": True, "least": 1}], "constant": [],
            "pointers": []}
    read = inside_groups.read_zone(zone, list(cells))
    assert read is not None
    owners = inside_groups.owners_of(cells["pid"])
    plan = inside_groups.plan_of(read, cells, 0, coursed=("arm",))
    # Break: `coursed` left out of `staying_columns`: 500 patients' treatments change places.
    staying = inside_groups.staying_columns(read, set(), [], ("arm",))
    twin = {name: (None if name in staying else inside_groups.moved_cells(plan, name, cells[name], owners)) or cells[name]
            for name in cells}
    assert twin["arm"] == cells["arm"] and twin["pid"] == cells["pid"]
    assert [row for row in range(4000) if twin["first"][row] == "Y"] == list(range(0, 4000, 4))
    assert all(bool(twin["weight"][row]) == (twin["first"][row] == "Y") for row in range(4000))
    assert sorted(twin["weight"]) == sorted(cells["weight"])
    # ...and a flag that itself stands in an order of its own is not moved from it.
    kept = inside_groups.plan_of(read, cells, 0, coursed=("arm", "first"))
    assert kept.source == list(range(4000))


def _next_births(table: Table) -> "list[tuple[int, int]]":
    """The days to a mother's next birth in the table's own order, and how many births the number went up by."""
    lines: "dict[str, list[tuple[datetime.date, int]]]" = {}
    for key, day, birth in zip(table["pid"], table["delivered"], table["birth"]):
        lines.setdefault(key, []).append((datetime.date.fromisoformat(day), int(birth)))
    return [((later[0] - first[0]).days, later[1] - first[1])
            for own in lines.values() for first, later in zip(own, own[1:])]


def test_births_that_change_mothers_leave_their_dates_and_numbers_in_place(births: Made) -> None:
    """The record keeps a mother's ages apart by letting births change mothers. The day of a delivery stays with the
    mother, though the description holds the whole column back (its values differ on every row of a patient): one that
    went along had left 7 in 100 of the next births out of their order."""
    assert births.described["columns"][1]["n_present"] is None and "delivered" in births.zones["dates"]["columns"]
    assert {"column": "age", "level": "person"} in births.zones["groups"]["distinct"]
    real, twin = _next_births(births.real), _next_births(births.twin)
    assert len(twin) > 5000 and all(up == 1 for _days, up in real)
    assert sum(up == 1 for _days, up in twin) >= 0.99 * len(twin)
    assert abs(statistics.median(days for days, _up in twin) - statistics.median(days for days, _up in real)) <= 30


def test_columns_that_go_together_are_counted_together_and_others_apart() -> None:
    visits, owners = _patients([(("v1", "v2"), 60), (("v1", "v3"), 60)])
    weeks = [{"v1": "0", "v2": "4", "v3": "8"}[cell] for cell in visits]
    draw = random.Random(5)
    # a column of its own: 6 values in any order, no joint sequence of both at the floor
    other: "list[str]" = []
    for _person in range(120):
        other += draw.sample(["p", "q"], 2)
    entries: "list[dict[str, object]]" = [{}, {}, {}]
    rare = [f"r{row}" for row in range(len(visits))]
    inside_relations.sequences_written([(entries[0], visits), (entries[1], weeks), (entries[2], rare)], owners, None, FLOOR)
    key = inside_relations.SEQUENCES_KEY
    assert entries[0][key] == [0, [[["v1", "v2"], 60], [["v1", "v3"], 60]]]
    assert entries[1][key] == [0, [[["0", "4"], 60], [["0", "8"], 60]]]
    assert key not in entries[2]
    # ...two columns whose joint sequences fall under the floor stand in two sets.
    apart: "list[dict[str, object]]" = [{}, {}]
    few_visits, few_owners = _patients([(("v1", "v2"), 40), (("v2", "v1"), 40)])
    twins = [draw.sample(["p", "q", "s"], 2) for _person in range(80)]
    inside_relations.sequences_written([(apart[0], few_visits), (apart[1], [cell for pair in twins for cell in pair])],
                                       few_owners, None, 13)
    assert key in apart[0]
    assert key not in apart[1] or typing.cast("list[object]", apart[1][key])[0] != 0


def test_no_sequence_brings_back_a_value_the_description_withholds() -> None:
    """A thousand patients of twenty visits, the last one written as a day (`2024-03-14`): the description withholds the
    day, and so does the count of whole sequences, which had put it back on a thousand rows of the twin; the row takes the
    description's twin's own cell for it, or stays empty (the outside review of version 0.1.1)."""
    day, stages = "2024-03-14", [f"stage {at}" for at in range(1, 20)]
    cells, owners = _patients([(tuple([*stages, day]), 1000)])
    persons = inside_relations.persons_of([f"p{owner}" for owner in owners])
    spec = inside_relations.ColumnSpec("stage", 0, inside_relations.LABEL, 0, tuple(stages), "")
    encoded = inside_relations.encode(spec, cells, list(range(len(cells))), persons)
    assert encoded is not None
    shown = inside_relations.shown_in_sequences(spec, encoded.entry, cells, frozenset())
    # Break: the cells themselves counted (`shown` left out): the day stands in the record and on every patient's last row.
    inside_relations.sequences_written([(encoded.entry, cells)], persons.person, None, FLOOR, {0: shown})
    assert day not in json.dumps(encoded.entry) and inside_relations.SEQUENCES_KEY in encoded.entry
    encoded.entry["value"] = {"terms": [["one"]], "coefficients": [None] + [[0.0]] * 19}
    rows_of = [list(range(20 * person, 20 * person + 20)) for person in range(1000)]
    dealing = inside_relations.Dealing(len(cells), None, rows_of)
    for made in ("", "2023-11-02"):
        strict = [made if cell == day else cell for cell in cells]
        drawn = inside_relations.draw_sequences(encoded.entry, {}, len(cells), _words(3), strict, dealing, {})
        assert drawn is not None
        assert drawn.cells.count(day) == 0 and drawn.cells.count(made) == 1000
        assert not any(inside_relations.SEQUENCE_WITHHELD in str(cell) for cell in drawn.cells)
        assert [cell for cell in drawn.cells if cell != made] == [cell for cell in cells if cell != day]
    # ...a spelling of nothing stands, a number of a number column too; and a column that may write all keeps its list.
    assert inside_relations.shown_in_sequences(spec, encoded.entry, ["NK", "", "stage 2"], {"NK"}) == ["NK", "", "stage 2"]
    number = {"kind": inside_relations.NUMBER}
    odd = inside_relations.shown_in_sequences(spec, number, ["3", "2.5", "Ann Marsh"], frozenset())
    assert odd == ["3", "2.5", inside_relations.SEQUENCE_WITHHELD]
    plain = ["stage 1", "stage 2"]
    assert inside_relations.shown_in_sequences(spec, encoded.entry, plain, frozenset()) is plain


def _crossover(groups: "list[str]", switched: int) -> "tuple[dict[str, object], dict[str, object], list[str]]":
    """The entries of a crossover's period and treatment, two rows a patient: group AB takes old then new, group BA new
    then old, every ``switched``-th patient the other way round (0: none), each with the group's label beside it."""
    people = len(groups)
    owners = [person for person in range(people) for _each in range(2)]
    persons = inside_relations.persons_of([f"p{owner}" for owner in owners])
    arms: "list[str]" = []
    for person in range(people):
        turned = (groups[person] == "BA") != bool(switched and person % switched == 0)
        arms += ["new", "old"] if turned else ["old", "new"]
    fit = {"terms": [["one"]], "coefficients": [None, [0.0]]}
    period = {"name": "period", "kind": inside_relations.LABEL, "levels": ["first", "second"], "counts": [people, people],
              "rest": 0, "value": fit}
    arm = {"name": "arm", "kind": inside_relations.LABEL, "levels": ["old", "new"], "counts": [people, people], "rest": 0,
           "value": fit}
    group = {"name": "group", "kind": inside_relations.LABEL, "level": inside_relations.PATIENT, "levels": ["AB", "BA"]}
    fact = inside_relations.sequence_fact(group, [groups[owner] for owner in owners], persons)
    assert fact is not None
    inside_relations.sequences_written([(period, ["first", "second"] * people), (arm, arms)], persons.person, None, FLOOR,
                                       None, [fact])
    return period, arm, arms


def test_a_crossover_s_order_of_treatments_goes_with_the_patient_s_group() -> None:
    """Every patient's periods run first, second; one group takes the old treatment first, the other the new one. Every
    patient holds both treatments once, so no fit of the rows says who begins with which: half of each group had begun
    with each (the outside review of version 0.1.1). The record counts the orders by the group."""
    people = 4000
    for switched, within in ((0, 0.0), (20, 0.02)):
        groups = ["AB" if person < 1500 else "BA" for person in range(people)]
        period, arm, _arms = _crossover(groups, switched)
        assert period[inside_relations.SEQUENCES_BY_KEY] == arm[inside_relations.SEQUENCES_BY_KEY]
        # ...the twin's patients stand in another order than the real ones.
        drawn_groups = [1 if person % 8 < 5 else 0 for person in range(people)]
        frames = {"group": inside_relations.Frame(inside_relations.LABEL, [], [],
                                                  [code for code in drawn_groups for _each in range(2)])}
        dealing = inside_relations.Dealing(2 * people, None, [[2 * person, 2 * person + 1] for person in range(people)])
        sets: "dict[int, inside_relations.SequencesTaken]" = {}
        first = inside_relations.draw_sequences(period, frames, 2 * people, _words(1), ["first"] * (2 * people), dealing, sets)
        # Break: the count by group left out (`facts=None`): both shares are the whole table's.
        second = inside_relations.draw_sequences(arm, frames, 2 * people, _words(2), ["old"] * (2 * people), dealing, sets)
        assert first is not None and second is not None
        assert first.cells == ["first", "second"] * people
        for code, real in ((0, 1.0 if not switched else 0.95), (1, 0.0 if not switched else 0.05)):
            own = [person for person in range(people) if drawn_groups[person] == code]
            began = sum(second.cells[2 * person] == "old" for person in own) / len(own)
            assert abs(began - real) <= within
        assert all({second.cells[2 * person], second.cells[2 * person + 1]} == {"old", "new"} for person in range(people))


def test_a_label_that_says_nothing_of_the_order_is_not_counted_beside_it() -> None:
    """A trial's sites, each holding both orders alike: no count by site is kept; and a count of fewer than eleven
    patients is kept as nought."""
    period, arm, _arms = _crossover(["AB" if person % 2 else "BA" for person in range(4000)], 2)
    assert inside_relations.SEQUENCES_BY_KEY not in period and inside_relations.SEQUENCES_BY_KEY not in arm
    groups = ["AB" if person < 2000 else "BA" for person in range(4000)]
    _period, few, _arms = _crossover(groups, 400)
    by = few[inside_relations.SEQUENCES_BY_KEY]
    assert isinstance(by, dict) and by["column"] == "group"
    counts = by["counts"]
    assert isinstance(counts, list) and sorted(one for line in counts for one in line) == [0, 0, 0, 0, 1995, 1995]


def test_the_few_patients_who_left_their_group_s_order_are_in_the_twin_too() -> None:
    """Five of each group of 2,000 took the other group's order. The record keeps those counts as nought, and the twin
    then had no exception at all: group and order went together without one, and 495 patients of an order became 500
    (the outside review of version 0.1.1). Break: `_left_out_dealt` returns ``counts``."""
    people = 4000
    groups = ["AB" if person < 2000 else "BA" for person in range(people)]
    period, arm, _arms = _crossover(groups, 400)
    drawn_groups = [person % 2 for person in range(people)]
    frames = {"group": inside_relations.Frame(inside_relations.LABEL, [], [], [code for code in drawn_groups for _each in range(2)])}
    dealing = inside_relations.Dealing(2 * people, None, [[2 * person, 2 * person + 1] for person in range(people)])
    sets: "dict[int, inside_relations.SequencesTaken]" = {}
    inside_relations.draw_sequences(period, frames, 2 * people, _words(1), ["first"] * (2 * people), dealing, sets)
    drawn = inside_relations.draw_sequences(arm, frames, 2 * people, _words(2), ["old"] * (2 * people), dealing, sets)
    assert drawn is not None
    for code, order in ((0, "old"), (1, "new")):
        assert sum(drawn.cells[2 * person] != order for person in range(people) if drawn_groups[person] == code) == 5


def test_what_a_count_under_the_floor_leaves_out_is_dealt_over_the_levels_kept_as_nought() -> None:
    dealt = inside_relations._left_out_dealt
    assert dealt([[490, 0, 0], [0, 495, 0]], [495, 505], [500, 500, 0]) == [[490000, 5000, 0], [10000, 495000, 0]]
    # ...ten a level at most, the rest to the next; a level no patient of the twin has takes none.
    assert dealt([[300, 0, 0, 0]], [316], [400, 900, 50, 0]) == [[300000, 10000, 6000, 0]]
    # ...a line that shows everybody holds true noughts, and nothing is written again.
    whole = [[500, 0], [0, 500]]
    assert dealt(whole, [500, 500], [500, 500]) is whole


def test_the_shares_of_the_sequences_add_up() -> None:
    assert inside_relations._sequences_shared([50, 30, 20], 1000) == [500, 300, 200]
    assert sum(inside_relations._sequences_shared([1, 1, 1], 1000)) == 1000
    assert inside_relations._sequences_shared([7, 5], 1) == [1, 0]


def test_a_sequence_goes_to_a_person_whose_rows_it_fits() -> None:
    # 400 persons of two rows, the first half women; the counts give (lung, breast) and (lung, prostate) alike.
    codes = [[0, 1], [0, 2]]
    people = list(range(400))
    rows_of = [[2 * person, 2 * person + 1] for person in people]
    leads = {person: 2 * person for person in people}
    women = [row < 400 for row in range(800)]
    etas = [[0.0] * 800, [3.0 if woman else -3.0 for woman in women], [-3.0 if woman else 3.0 for woman in women]]
    taken = inside_relations._sequences_weighed([0, 1], [70, 70], codes, people, leads, rows_of, etas, 12345)
    assert collections.Counter(taken.values()) == {0: 200, 1: 200}, "the counts are held"
    assert sum(taken[person] == 0 for person in range(200)) >= 194
    # ...and a trade keeps every count and brings back what a count sent elsewhere.
    mixed = {person: person % 2 for person in people}
    inside_relations._sequences_traded(mixed, people, leads, rows_of, codes, etas, 12345)
    assert collections.Counter(mixed.values()) == {0: 200, 1: 200}
    assert sum(mixed[person] == 0 for person in range(200)) >= 175


def test_a_sequence_no_row_speaks_for_is_drawn_by_its_count_alone() -> None:
    # Break: the levels' own chances left in the weights: a level the fit makes common is taken more than its count.
    codes = [[0, 1], [1, 0], [2, 0]]
    people = list(range(3000))
    rows_of = [[2 * person, 2 * person + 1] for person in people]
    etas = [[0.0] * 6000, [2.0] * 6000, [-2.0] * 6000]
    taken = inside_relations._sequences_weighed([0, 1, 2], [500, 300, 200], codes, people,
                                                {person: 2 * person for person in people}, rows_of, etas, 99)
    assert collections.Counter(taken.values()) == {0: 1500, 1: 900, 2: 600}
    # ...and who holds which says nothing of the person's place in the table.
    assert abs(sum(taken[person] == 0 for person in range(1500)) - 750) <= 80


# -- a course over the visits -------------------------------------------------------------------------------------------


WEEKS = (0.0, 2.0, 4.0, 8.0, 12.0)


def _words(seed: int) -> bytearray:
    draw = random.Random(seed)
    return bytearray(draw.randrange(256) for _at in range(8 * 20000))


def _answers(fall: float) -> "tuple[list[list[float]], list[list[int]], list[float], list[int]]":
    """The log odds of four answers for 4,000 patients of five visits, falling with the week, and an answer drawn from
    them on every row: the log odds, each patient's rows, each row's week, the answers."""
    rows_of = [list(range(5 * person, 5 * person + 5)) for person in range(4000)]
    week = [WEEKS[row % 5] for row in range(20000)]
    etas = [[level * (0.5 - fall * at) for at in week] for level in range(4)]
    return etas, rows_of, week, inside_relations._codes_of(etas, 20000, _words(707))


def _fall(week: "list[float]", codes: "list[int]") -> float:
    middle, mean = statistics.fmean(week), statistics.fmean(codes)
    return sum((at - middle) * (code - mean) for at, code in zip(week, codes)) / sum((at - middle) ** 2 for at in week)


def test_an_answer_that_repeats_still_falls_with_the_weeks() -> None:
    """Two rows in three repeat an earlier answer of their patient, and the answers fall with the week as they were
    drawn. Break: the copies taken as they stand (`fitted` not handed on): a third of the fall is lost."""
    etas, rows_of, week, drawn = _answers(0.1)
    owners = [row // 5 for row in range(20000)]
    fitted = inside_relations.FittedRows(etas, [], [])
    assert inside_relations._codes_of(etas, 20000, _words(707), fitted) == drawn, "reading the chances changes no answer"
    share = 0.75
    every = list(range(20000))
    assert (inside_relations.repeat_share(drawn, owners, every) or 0.0) < 0.62
    kept = inside_relations._repeated(drawn, rows_of, share, 99, None, fitted)
    plain = inside_relations._repeated(drawn, rows_of, share, 99)
    assert inside_relations.repeat_share(kept, owners, every) == pytest.approx(share, abs=0.01)
    assert _fall(week, drawn) < -0.08
    assert _fall(week, kept) == pytest.approx(_fall(week, drawn), abs=0.006)
    assert _fall(week, plain) > 0.8 * _fall(week, drawn), "the copies as they stood lost part of the fall"
    # ...every answer stays as common as drawn on each week.
    for at in WEEKS:
        for level in range(4):
            count = [sum(code == level for code, here in zip(codes, week) if here == at) / 4000 for codes in (drawn, kept)]
            assert abs(count[0] - count[1]) <= 0.03, (at, level, count)


def test_rows_of_one_fit_repeat_as_they_did() -> None:
    """Rows of one patient with the same chances copy each other as they stand: whatever repeats, repeats."""
    etas, rows_of, _week, _drawn = _answers(0.0)
    own = [[(1.0 + 0.001 * (row // 5 % 700)) * etas[level][row] for row in range(20000)] for level in range(4)]
    fitted = inside_relations.FittedRows(own, [], [])
    codes = inside_relations._codes_of(own, 20000, _words(708), fitted)
    for chance in (0.3, 0.8):
        copied = inside_relations._copied(codes, rows_of, chance, 7, None)
        assert copied != codes
        assert inside_relations._copied(codes, rows_of, chance, 7, None, fitted) == copied


def test_only_a_number_that_moves_inside_the_patient_is_read_for_the_repeats() -> None:
    def label(*parents: str) -> "dict[str, object]":
        return {"name": "answer", "kind": inside_relations.LABEL,
                "value": {"terms": [["z", parent] for parent in parents]}}

    entries: "list[object]" = [
        {"name": "age", "kind": inside_relations.NUMBER, "level": inside_relations.PATIENT},
        {"name": "week", "kind": inside_relations.NUMBER, "level": inside_relations.ROW},
        {"name": "number", "kind": inside_relations.NUMBER, "level": inside_relations.SEQUENCE},
        {"name": "arm", "kind": inside_relations.LABEL, "level": inside_relations.ROW}]
    reads = inside_relations._reads_a_moving_number
    assert [reads(label(parent), entries) for parent in ("age", "week", "number", "arm", "gone")] == [
        False, True, True, False, False]
    assert reads(label("age", "week"), entries) and not reads(label(), entries)
    # ...and a number of a cell of two, a systolic pressure beside its diastolic: written once a row, it moves; once a
    # patient, it does not (the outside review of version 0.1.1: the pressure's slope on the answer fell to half).
    pair = {"name": "pressure", "kind": inside_relations.PAIR, "level": inside_relations.ROW, inside_relations.PARTS_KEY: [
        {"name": "pressure, first", "kind": inside_relations.NUMBER}, {"name": "pressure, second", "kind": inside_relations.NUMBER}]}
    assert reads(label("pressure, second"), [*entries, pair]) and not reads(label("age"), [*entries, pair])
    assert not reads(label("pressure, second"), [*entries, {**pair, "level": inside_relations.PATIENT}])


def _zone_of_a_trial() -> "dict[str, object]":
    """4,000 patients of three visits: the hours of sleep, written before the week in the table, rise with it."""
    draw = random.Random(708)
    people = [f"P{person}" for person in range(4000) for _visit in range(3)]
    weeks = [f"{week}" for _person in range(4000) for week in sorted(draw.sample((0, 2, 4, 8, 12), 3))]
    ages = [f"{40 + person % 37}" for person in range(4000) for _visit in range(3)]
    sleep = [f"{5.5 + 0.08 * int(week) + draw.gauss(0, 1):.1f}" for week in weeks]
    persons = inside_relations.persons_of(people)
    rows = list(range(len(people)))
    encoded = []
    for place, (name, cells) in enumerate((("sleep", sleep), ("week", weeks), ("age", ages))):
        column = inside_relations.encode(inside_relations.ColumnSpec(name, place, inside_relations.NUMBER, 0, (), ""),
                                         cells, rows, persons)
        assert column is not None
        encoded += [column]
    inside_relations.sequences_written([(encoded[1].entry, weeks)], persons.person, None, FLOOR)
    assert inside_relations.SEQUENCES_KEY in encoded[1].entry
    return inside_relations.fit_zone(encoded, len(rows), len(rows), persons.person, "patient")


def test_a_schedule_is_fitted_before_what_is_measured_on_it(monkeypatch: pytest.MonkeyPatch) -> None:
    """The patient's own columns, then the week, then the hours of sleep, which so read the week. Break:
    `inside_relations.SCHEDULES_FIRST` off: the hours stand first and nothing in the twin ties them to the week."""
    columns = typing.cast("list[dict[str, typing.Any]]", _zone_of_a_trial()["columns"])
    assert [column["name"] for column in columns] == ["age", "week", "sleep"]
    assert ["z", "week"] in columns[2]["value"]["terms"]
    monkeypatch.setattr(inside_relations, "SCHEDULES_FIRST", False)
    before = typing.cast("list[dict[str, typing.Any]]", _zone_of_a_trial()["columns"])
    assert [column["name"] for column in before] == ["age", "sleep", "week"]
    assert ["z", "week"] not in before[1]["value"]["terms"]


# -- the name of a test --------------------------------------------------------------------------------------------------


def _labelled(share: float, others: int, rows: int = 4, again: bool = True) -> "tuple[dict[str, list[str]], list[int]]":
    """A label of three levels and a number whose levels hold ``share`` of the spread, on the logarithm the rule reads,
    beside ``others`` numbers the label says nothing of; ``rows`` rows a patient, who holds a level twice only where
    ``again``."""
    draw = random.Random(702)
    within = (2.0 / 3.0 * (1.0 - share) / share) ** 0.5
    names = ("chest pain", "cough", "injury")
    columns: "dict[str, list[str]]" = {"what": [], "number": [], **{f"other{at}": [] for at in range(others)}}
    owners: "list[int]" = []
    for person in range(6000 // rows):
        held = [draw.randrange(3) for _row in range(rows)] if again else draw.sample(range(3), rows)
        for level in held:
            columns["what"] += [names[level]]
            columns["number"] += [f"{math.exp(3.0 + 0.8 * (level + draw.gauss(0, within))):.2f}"]
            for at in range(others):
                columns[f"other{at}"] += [f"{math.exp(3.0 + 0.5 * draw.gauss(0, 1)):.2f}"]
            owners += [person]
    return columns, owners


@pytest.mark.parametrize(("share", "named"), [(0.60, ""), (0.64, ""), (0.78, "what"), (0.84, "what")])
def test_a_label_with_a_strong_effect_is_no_test_name(share: float, named: str) -> None:
    # The shares measured on 28 tables: a true test name holds .78 to .84 of its value's spread, a complaint, a mood or
    # a tumour's site .53 to .64, beside the visit's other measurements. Break: `inside_keyed.KEY_SHARE` at release
    # 0.1.0's half: a table of visits is dealt by its complaint alone.
    columns, owners = _labelled(share, 3)
    assert inside_keyed.key_of(columns, list(columns), owners) == named


def test_tests_of_like_size_are_still_read_as_tests() -> None:
    """Four tests of a stay near one size hold two thirds of the result's spread: the name types the one number beside
    the clock and comes back in the stay, so the table is a long table and its tests keep moving together. Break:
    `_names_the_numbers` answering no: the tie of two tests of one stay is lost, which version 0.1.0 had."""
    columns, owners = _labelled(0.62, 1, 16)
    assert inside_keyed.key_of(columns, list(columns), owners) == "what"
    # ...its reference limit, one value a test, goes with the name.
    limits = {"chest pain": "11.5", "cough": "20.5", "injury": "40.5"}
    columns["limit"] = [limits[cell] for cell in columns["what"]]
    columns["other1"] = [f"{float(cell) + 1:.2f}" for cell in columns["other0"]]
    assert inside_keyed.key_of(columns, list(columns), owners) == "what"


def test_a_site_no_patient_holds_twice_is_no_test_name() -> None:
    # A tumour's site types the size, the one number beside the age, and never comes back in the patient.
    columns, owners = _labelled(0.60, 1, 2, again=False)
    assert inside_keyed.key_of(columns, list(columns), owners) == ""


def _done_once(tests: int, dated: str = "", patients: int = 2000) -> "tuple[dict[str, list[str]], list[int]]":
    """``tests`` tests of like size, each once a patient, who has a level of its own; the day they were done ``dated``
    "together" (one day a patient) or "apart" (a day each, as the visits of a trial)."""
    draw = random.Random(13)
    columns: "dict[str, list[str]]" = {"pid": [], "item": [], "result": [], **({"day": []} if dated else {})}
    for person in range(patients):
        level, start = draw.gauss(0, 0.55), draw.randrange(1000)
        for test in range(tests):
            columns["pid"] += [f"P{person}"]
            columns["item"] += [f"test {test}"]
            columns["result"] += [f"{math.exp(4 + 0.28 * test + level + draw.gauss(0, 0.35)):.2f}"]
            if dated:
                day = datetime.date(2020, 1, 1) + datetime.timedelta(days=start + (test * 30 if dated == "apart" else 0))
                columns["day"] += [day.isoformat()]
    return columns, [person for person in range(patients) for _test in range(tests)]


def test_ten_tests_done_once_a_patient_keep_their_key() -> None:
    """The outside review of version 0.1.1: an admission's ten tests, once each, hold .60 of the result's spread and come
    back in no patient, so the table lost its key and with it how two tests of one patient go together, which version
    0.1.0 had. Break: `_lists_things_once` answering no."""
    columns, owners = _done_once(10)
    content = ["item", "result"]
    assert inside_keyed.key_of(columns, content, owners) == "item"
    zone = inside_keyed.build_zone(columns, "pid")
    assert zone is not None and zone["key"] == "item"
    dated, owners = _done_once(10, "together")
    assert inside_keyed.key_of(dated, content, owners, clocks=("day",)) == "item"
    # ...a trial's visits, each on a day of its own, are no list of tests; nor are the four arms of a crossover, or ten
    # sites of which a patient has three.
    visits, owners = _done_once(10, "apart")
    assert inside_keyed.key_of(visits, content, owners, clocks=("day",)) == ""
    arms, owners = _done_once(4)
    assert inside_keyed.key_of(arms, content, owners) == ""
    draw = random.Random(14)
    few = [row for person in range(2000) for row in sorted(draw.sample(range(10 * person, 10 * person + 10), 3))]
    sites = {name: [columns[name][row] for row in few] for name in columns}
    assert inside_keyed.key_of(sites, content, [row // 10 for row in few]) == ""


def test_a_large_table_of_few_rows_a_patient_keeps_its_key() -> None:
    """Two hundred and fifty thousand rows of ten a patient: the twenty thousand read for the key were spread evenly and
    held no two rows of a patient, so no label varied inside one and the table had no key (in version 0.1.0 as well).
    Whole patients are read. Break: `key_sample_rows` as `_spread_rows`."""
    columns, owners = _done_once(10, "", 25000)
    sample = inside_keyed.key_sample_rows(owners)
    assert 10000 <= len(sample) <= inside_keyed.KEY_SAMPLE and sample == sorted(set(sample))
    held: "dict[int, int]" = {}
    for row in sample:
        held[owners[row]] = held.get(owners[row], 0) + 1
    assert set(held.values()) == {10}
    read = {name: [columns[name][row] for row in sample] for name in columns}
    assert inside_keyed.sampled_key(columns["pid"], read, "pid") == "item"
    assert inside_keyed.key_of(columns, ["item", "result"], owners) == "item"
    # ...two arms by turns, the results of one of them blank: every second patient alone had been read. Break: `owner % step`.
    columns, owners = _done_once(10, "", 4000)
    columns["result"] = ["" if owners[row] % 2 == 0 else columns["result"][row] for row in range(len(owners))]
    assert inside_keyed.key_of(columns, ["item", "result"], owners) == "item"
    # ...a few patients of very many rows are read on some of them, no patient alone and no blank one.
    crowded = [-1] * 1000 + [0] * 90000 + [1] * 30 + [person for person in range(2, 60) for _row in range(900)]
    rows = inside_keyed.key_sample_rows(crowded)
    kept = [crowded[row] for row in rows]
    assert len(rows) <= inside_keyed.KEY_SAMPLE and -1 not in kept and len(set(kept)) >= 50
    assert kept.count(0) <= inside_keyed.KEY_SAMPLE // 50


def test_a_fact_of_the_stay_names_no_test() -> None:
    """Orders of patients of two stays, some in a hospital that writes the stay's risk and words the routes its own way:
    the route "typed" the risk, which moves inside the patient, and an order's route was the key of the table (public
    intensive-care orders, version 0.1.0). The stay's number says it is one value a stay. Break: `groups` empty."""
    draw = random.Random(734)
    columns: "dict[str, list[str]]" = {name: [] for name in ("pid", "stay", "route", "risk", "dose")}
    owners: "list[int]" = []
    for person in range(800):
        for stay in range(2):
            here = draw.random() < 0.5
            risk = f"{draw.random():.3f}" if here else "not scored"
            for _order in range(12):
                columns["pid"] += [f"P{person}"]
                columns["stay"] += [f"{2 * person + stay}"]
                columns["route"] += [draw.choice(("IV", "PO", "IM") if here else ("intravenous", "oral", "muscle"))]
                columns["risk"] += [risk]
                columns["dose"] += [f"{draw.randrange(1, 500)}"]
                owners += [person]
    content = ["route", "risk", "dose"]
    assert inside_keyed.key_of(columns, content, owners) == "route", "the premise: read a patient at a time, it does"
    assert inside_keyed.key_of(columns, content, owners, record_numbers=("stay",)) == ""
    assert inside_keyed.sampled_key(columns["pid"], columns, "pid", ("stay",)) == ""
    # ...an order's own number, one row each, is no stay and hides nothing.
    columns["order"] = [f"{row}" for row in range(len(owners))]
    assert inside_keyed.key_of(columns, content, owners, record_numbers=("order",)) == "route"


def test_the_facts_of_a_stay_leave_a_test_its_name() -> None:
    """Ten tests done once in each of two stays, beside three numbers of the stay: they move inside the patient and
    outnumbered the result, so the table lost its key. Break: `_names_the_numbers` without ``groups``."""
    columns, owners = _done_once(10, "", 4000)
    draw = random.Random(735)
    stays = [f"{person // 2}-{person % 2}" for person in owners]
    patients = [person // 2 for person in owners]
    of_stay = {stay: [f"{draw.randrange(20, 90)}" for _fact in range(3)] for stay in sorted(set(stays))}
    held = {**columns, "pid": [f"P{person}" for person in patients], "stay": stays,
            **{f"fact{at}": [of_stay[stay][at] for stay in stays] for at in range(3)}}
    content = ["item", "result", "fact0", "fact1", "fact2"]
    assert inside_keyed.key_of(held, content, patients) == "", "the premise: read a patient at a time, it does"
    assert inside_keyed.key_of(held, content, patients, record_numbers=("stay",)) == "item"


def test_the_line_of_release_0_1_0_took_a_complaint_for_a_test_name(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(inside_keyed, "KEY_NAMES_THE_VALUE", False)
    columns, owners = _labelled(0.60, 3)
    assert inside_keyed.key_of(columns, list(columns), owners) == "what"
