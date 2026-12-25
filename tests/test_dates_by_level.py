"""Each date belongs to the patient, the stay or the row (lane DATES, plan P4-D640; `inside_levels`).

MEASURED FIRST, on version 0.1.0, on invented tables: with the birth date first in the file, as most hospital tables
have it, the days between two operations of a patient went from a median of 53 to 313, one dead patient in a thousand
kept one death date on all its rows, and, with the stay named, no stay kept one admission date and the tests of a stay of
three days lay a thousand days apart. The order in time was given to the first date of the file, whether it moves within
a patient or not, and every other date was drawn a row at a time.

Held here on invented tables, the date columns in any order: the level of each date as the real rows show it; one birth
and one death a patient; one admission and one discharge a stay, named by the person or found in the table; the tests
of a patient about its one operation; the days between two rows; no row after the death or before the birth; a death for
those who died and no one else; a yes or no the days decide; the forms a date is written in (clocks, offsets from UTC,
month names, two spellings, day numbers, years before 1900, a filler). The whole way through the command stands in
tests/test_dates_by_level_whole.py. Every table is drawn at run time by the standard library's `random` from a seed.
Each test names, in its docstring, the mutant it is red on.
"""

from __future__ import annotations

import datetime
import hashlib
import itertools
import json
import math
import random
import statistics
import time
import typing

import pytest

from synthtwin import cli, inside_dates as D, inside_levels as L, inside_relations as R, twinstore

DATES = ("birth", "operation", "discharge", "death")
STAY_DATES = ("birth", "admitted", "test", "discharge", "death")
INDEX_DATES = ("birth", "operation", "taken", "death")


def _iso(day: "datetime.date | None") -> str:
    return day.isoformat() if day is not None else ""


def _operations(patients: int, seed: int, order: "tuple[str, ...]" = DATES,
                written: "typing.Callable[[datetime.date | None], str]" = _iso,
                first_year: int = 2018, dying: float = 0.15) -> "dict[str, list[str]]":
    """One row an operation of a patient: its birth and, for the share ``dying`` of them, its death on every row; the
    operation and the discharge of the row; the next operation weeks after the discharge."""
    r = random.Random(f"operations-{seed}")
    rows: "list[dict[str, str]]" = []
    for k in range(patients):
        birth = datetime.date(first_year - 78, 1, 1) + datetime.timedelta(days=r.randrange(365 * 58))
        day = datetime.date(first_year, 1, 1) + datetime.timedelta(days=r.randrange(365 * 4))
        held: "list[tuple[datetime.date, datetime.date]]" = []
        for _operation in range(r.choice((1, 1, 2, 2, 3, 5))):
            leaves = day + datetime.timedelta(days=int(r.expovariate(1 / 3)))
            held += [(day, leaves)]
            day = leaves + datetime.timedelta(days=1 + int(r.lognormvariate(3.6, 1.0)))
        death = held[-1][1] + datetime.timedelta(days=1 + int(r.expovariate(1 / 90))) if r.random() < dying else None
        for start, leaves in held:
            rows += [{"patient": f"P{100000 + k}", "birth": written(birth), "operation": written(start),
                      "discharge": written(leaves), "death": written(death), "died": "Yes" if death else "No"}]
    return {name: [row[name] for row in rows] for name in ("patient",) + order + ("died",)}


def _stays(patients: int, seed: int, order: "tuple[str, ...]" = STAY_DATES, clock: bool = False,
           birth_years: int = 60, dying: float = 0.15) -> "dict[str, list[str]]":
    """Tests of stays of patients: birth (from 1940, over ``birth_years``) and death of the patient, for the share
    ``dying`` of them, admission and discharge of the stay on each of its rows, the tests of a stay between the two; a
    patient's stays weeks apart."""
    r = random.Random(f"stays-{seed}")

    def at(day: datetime.date, hour: float) -> str:
        if not clock:
            return day.isoformat()
        minute = max(0, min(1439, int(60 * hour + r.gauss(0, 90))))
        return f"{day.isoformat()} {minute // 60:02d}:{minute % 60:02d}"

    rows: "list[dict[str, str]]" = []
    stay = 500000
    for k in range(patients):
        birth = datetime.date(1940, 1, 1) + datetime.timedelta(days=r.randrange(365 * birth_years))
        day = datetime.date(2019, 1, 1) + datetime.timedelta(days=r.randrange(365 * 4))
        held: "list[tuple[int, datetime.date, datetime.date]]" = []
        for _stay in range(r.choice((1, 1, 2, 3))):
            stay += 1
            leaves = day + datetime.timedelta(days=1 + int(r.expovariate(1 / 5)))
            held += [(stay, day, leaves)]
            day = leaves + datetime.timedelta(days=20 + int(r.expovariate(1 / 120)))
        death = held[-1][2] + datetime.timedelta(days=1 + int(r.expovariate(1 / 60))) if r.random() < dying else None
        for number, admitted, leaves in held:
            begins, ends = at(admitted, 11), at(leaves, 16)
            for on in sorted(r.randint(0, (leaves - admitted).days) for _test in range(r.randint(2, 8))):
                test = at(admitted + datetime.timedelta(days=on), 7)
                rows += [{"patient": f"P{100000 + k}", "stay": f"{number}", "birth": birth.isoformat(),
                          "admitted": begins, "discharge": ends, "test": min(max(test, begins), ends),
                          "death": _iso(death)}]
    return {name: [row[name] for row in rows] for name in ("patient", "stay") + order}


def _about_an_operation(patients: int, seed: int, order: "tuple[str, ...]" = INDEX_DATES) -> "dict[str, list[str]]":
    """Tests of patients of one operation each, its date on every row: in the weeks before, on the days nought to five and
    at visits after; a yes on the rows after the operation; a death for one in ten."""
    r = random.Random(f"about-{seed}")
    rows: "list[dict[str, str]]" = []
    for k in range(patients):
        birth = datetime.date(1940, 1, 1) + datetime.timedelta(days=r.randrange(365 * 60))
        operation = datetime.date(2018, 1, 1) + datetime.timedelta(days=r.randrange(365 * 4))
        leaves = int(r.lognormvariate(1.0, 0.8))
        days = [-r.randint(1, 40) for _visit in range(r.choice((0, 0, 1, 1, 2)))]
        days += [day for day in range(leaves + 1) for _test in range(r.choice((1, 1, 2)))]
        days += [leaves + 7 + int(r.expovariate(1 / 25)) for _visit in range(r.choice((0, 0, 1, 2)))]
        death = operation + datetime.timedelta(days=max(days) + 1 + int(r.expovariate(1 / 100))) if r.random() < 0.1 else None
        for day in sorted(days):
            rows += [{"patient": f"P{100000 + k}", "birth": _iso(birth), "operation": _iso(operation),
                      "taken": _iso(operation + datetime.timedelta(days=day)), "death": _iso(death),
                      "after": "Yes" if day > 0 else "No"}]
    return {name: [row[name] for row in rows] for name in ("patient",) + order + ("after",)}


def _dying(patients: int, seed: int, order: "tuple[str, ...]" = DATES, tests: bool = False) -> "dict[str, list[str]]":
    """Operations whose dying follows them: within thirty days of an operation by the age at it and whether it was urgent,
    later by the age alone. Beside the dates the age and the urgency of the row, a yes for a death within thirty days of
    the row's operation, one for a death within a year of it, and one for every patient who died. ``tests``: a row for
    each of the tests after the one operation of a patient, so each yes or no is one a patient."""
    r = random.Random(f"dying-{seed}")
    rows: "list[dict[str, str]]" = []
    for k in range(patients):
        day = datetime.date(2018, 1, 1) + datetime.timedelta(days=r.randrange(365 * 4))
        birth = day - datetime.timedelta(days=int(365.25 * max(18.2, min(80.0, r.gauss(57, 15)))))
        held: "list[tuple[datetime.date, datetime.date, int, bool]]" = []
        death: "datetime.date | None" = None
        many = r.choice((1, 1, 2, 2, 3, 5))
        for _operation in range(1 if tests else many):
            age, urgent, leaves = _years(birth.isoformat(), day.isoformat()), r.random() < 0.25, day + datetime.timedelta(
                days=int(r.expovariate(1 / 3)))
            if r.random() < 1 / (1 + math.exp(4.6 - 0.06 * (age - 60) - 1.3 * urgent)):
                death = day + datetime.timedelta(days=int(31 * r.random() ** 1.4))
                leaves = min(leaves, death)
            held += [(day, leaves, age, urgent)]
            if death is not None:
                break
            day = leaves + datetime.timedelta(days=1 + int(r.lognormvariate(3.6, 1.0)))
        if death is None and r.random() < 1 / (1 + math.exp(2.4 - 0.05 * (held[-1][2] - 60))):
            death = max(held[-1][1], held[-1][0] + datetime.timedelta(days=30)) + datetime.timedelta(
                days=1 + int(r.expovariate(1 / 260)))
        on = [day] * len(held)
        if tests:
            held = held * many
            on = sorted(held[0][0] + datetime.timedelta(days=r.randrange((held[0][1] - held[0][0]).days + 1)) for _test in held)
        for (start, leaves, age, urgent), taken in zip(held, on):
            soon = [death is not None and (death - start).days <= most for most in (30, 365)]
            rows += [{"patient": f"P{100000 + k}", "birth": _iso(birth), "operation": _iso(start), "discharge": _iso(leaves),
                      "death": _iso(death), "taken": _iso(taken), "age": f"{age}", "urgent": "Yes" if urgent else "No",
                      "within_30": "Yes" if soon[0] else "No", "within_year": "Yes" if soon[1] else "No",
                      "died": "Yes" if death else "No"}]
    names = ("patient",) + order + (("taken",) if tests else ()) + ("age", "urgent", "within_30", "within_year", "died")
    return {name: [row[name] for row in rows] for name in names}


def _moving(patients: int, seed: int) -> "dict[str, list[str]]":
    """Stays with a transfer to another ward some of them have, after a few days, the likelier the older the patient and
    the graver the case; a patient dies soon after the last of them by the same. A row a test, the age and the severity
    one a stay on all its rows, a score at each test that rises by the day, faster for those who are moved or die; a yes
    for a transfer within a day and one for a death within thirty days of the stay's end."""
    r = random.Random(f"moving-{seed}")
    rows: "list[dict[str, str]]" = []
    stay = 0
    for k in range(patients):
        day = datetime.date(2018, 1, 1) + datetime.timedelta(days=r.randrange(365 * 4))
        birth = day - datetime.timedelta(days=int(365.25 * max(18.2, min(80.0, r.gauss(57, 15)))))
        held: "list[tuple[int, datetime.date, datetime.date, datetime.date | None, int, int]]" = []
        death: "datetime.date | None" = None
        for _stay in range(r.choice((1, 1, 1, 2, 2, 3))):
            age, stay = _years(birth.isoformat(), day.isoformat()), stay + 1
            grave = max(0, min(40, round(r.gauss(12 + 0.06 * (age - 57), 5))))
            length = int(r.expovariate(1 / math.exp(1.2 + 0.012 * (age - 57) + 0.05 * (grave - 12))))
            leaves, moved = day + datetime.timedelta(days=length), None
            if r.random() < 1 / (1 + math.exp(1.0 - 0.03 * (age - 57) - 0.09 * (grave - 12))):
                moved = day + datetime.timedelta(days=min(length, int(r.expovariate(1 / 1.5))))
            if r.random() < 1 / (1 + math.exp(3.4 - 0.05 * (age - 57) - 0.07 * (grave - 12))):
                death = leaves + datetime.timedelta(days=int(30 * r.random() ** 1.3))
            held += [(stay, day, leaves, moved, age, grave)]
            if death is not None:
                break
            day = leaves + datetime.timedelta(days=5 + int(r.expovariate(1 / 90)))
        for number, start, leaves, moved, age, grave in held:
            step = 0.8 if moved or death and (death - leaves).days <= 30 else 0.3
            for taken in sorted(r.randrange((leaves - start).days + 1) for _test in range(r.choice((1, 2, 3, 4)))):
                rows += [{"patient": f"P{100000 + k}", "stay": f"V{500000 + number}", "birth": _iso(birth),
                          "admission": _iso(start), "discharge": _iso(leaves), "transfer": _iso(moved),
                          "taken": _iso(start + datetime.timedelta(days=taken)), "death": _iso(death), "age": f"{age}",
                          "severity": f"{grave}", "score": f"{max(0, round(grave + 9 + step * min(taken, 20) + r.gauss(0, 1)))}",
                          "early": "Yes" if moved and (moved - start).days <= 1 else "No",
                          "soon": "Yes" if death and (death - leaves).days <= 30 else "No"}]
    return {name: [row[name] for row in rows] for name in rows[0]}


def _census(columns: "dict[str, list[str]]", readings: "dict[str, str] | None" = None,
            holes: "tuple[str, ...]" = ()) -> D.Census:
    gathered = D.census("patient", readings)
    for name in columns:
        D.take_column(gathered, name, D.holes_blanked(columns[name], holes) if name != "patient" else columns[name])
    return gathered


def _zones(columns: "dict[str, list[str]]", stay: str = "", readings: "dict[str, str] | None" = None,
           holes: "tuple[str, ...]" = (), found: str = "", words: "tuple[str, ...]" = (),
           numbers: "tuple[str, ...]" = (), tied: bool = False) -> "tuple[dict[str, object], dict[str, object] | None]":
    """The dates zone and the levels zone a table's record holds: ``stay`` the stay the person named, ``found`` one the
    record found nested in the patient, ``words`` the columns of two levels the ties read, ``numbers`` its numbers;
    ``tied``, with the columns the days between two dates place (a severity by the length of the stay)."""
    gathered = _census(columns, readings, holes)
    every = list(range(len(columns["patient"])))
    sources = [D.TieSource(name, "label", columns[name], [], sorted(set(columns[name])), 9) for name in words]
    sources += [D.TieSource(name, "number", D.tie_held(columns[name], every, "number"),
                            D.tie_grid(sorted(float(cell) for cell in columns[name] if cell)), [], 9) for name in numbers]
    if found:
        by_key = L.levels_by_key(gathered, every, [(found, columns[found])])
        dates = D.zone_of(gathered)
        if by_key is None:
            return dates, None
        return dates, L.zone_of(by_key[0], by_key[1], by_key[2], every, sources, None, True)
    levels = L.levels_of(gathered, R.persons_of(columns[stay]).person if stay else None)
    dates = D.zone_of(gathered)
    if tied:
        D.tie_chains(dates, gathered, every, sources)
    stored = D.durations_of(dates, gathered, every, sources)
    dates.update({"durations": stored} if stored else {})
    return dates, L.zone_of(gathered, levels, stay, every, sources, None, False, dates) if levels is not None else None


def _drawn(columns: "dict[str, list[str]]", stay: str = "", readings: "dict[str, str] | None" = None,
           holes: "tuple[str, ...]" = (), seed: int = 0, found: str = "", words: "tuple[str, ...]" = (),
           numbers: "tuple[str, ...]" = (), others: "dict[str, list[str]] | None" = None,
           present: "dict[str, list[bool]] | None" = None,
           since: "dict[str, list[str]] | None" = None, tied: bool = False) -> "dict[str, list[str]]":
    """The table with its dates drawn again by its own zones over its own patients, its blanks where they stand: once,
    and where the stay was found and not named once more, as the finished twin's are; then what the days decide. The
    twin holds ``others`` in place of the table's own cells of those columns, and before the first draw nothing in those
    of ``present``, whose rows to fill it names; the steps between the draw and the last one write ``since``. ``tied`` as
    `_zones` reads it."""
    dates, levels = _zones(columns, stay, readings, holes, found, words, numbers, tied)
    assert levels is not None
    columns = {**columns, **(others or {}), **{name: [""] * len(columns["patient"]) for name in present or {}}}
    rows = len(columns["patient"])
    held = {name: twinstore.held_column(columns[name]) for name in columns}
    names = typing.cast("list[str]", dates["order"])
    for dealt in (False, True) if found else (False,):
        again = L.rows_to_date({"zones": {"dates": dates, L.ZONE: levels}}, held, rows) if dealt else None
        blank = present if present and not dealt else {}
        held.update(L.write_dates_held(levels, dates, held, rows, columns["patient"], {}, seed,
                                       {name: twinstore.column_cells(held[name]) for name in names if name not in blank},
                                       frozenset(), None, {name: holes for name in names}, again=again, present=blank))
    held.update({name: twinstore.held_column(cells) for name, cells in (since or {}).items()})
    twin = {name: twinstore.column_cells(held[name]) for name in columns}
    return {**twin, **L.last_written(levels, dates, held, rows, seed, None, {name: holes for name in names})}


def _one_each(columns: "dict[str, list[str]]", unit: str, name: str) -> float:
    """The share of the units of two rows or more whose rows hold one cell of a column."""
    found: "dict[str, list[str]]" = {}
    for key, cell in zip(columns[unit], columns[name]):
        found.setdefault(key, []).append(cell)
    several = [cells for cells in found.values() if len(cells) > 1]
    return sum(1 for cells in several if len(set(cells)) == 1) / len(several)


def _day(cell: str) -> int:
    return datetime.date.fromisoformat(cell[:10]).toordinal()


def _middle(values: "list[int]") -> float:
    ordered = sorted(values)
    return (ordered[(len(ordered) - 1) // 2] + ordered[len(ordered) // 2]) / 2


def _between(columns: "dict[str, list[str]]", name: str, unit: str = "patient") -> "list[int]":
    """The days between two dates of a unit that follow each other."""
    found: "dict[str, list[int]]" = {}
    for key, cell in zip(columns[unit], columns[name]):
        if cell:
            found.setdefault(key, []).append(_day(cell))
    return [later - before for days in found.values() for before, later in itertools.pairwise(sorted(days))]


def _broken(columns: "dict[str, list[str]]", first: str, second: str) -> int:
    """The rows whose first date falls after their second (read by the day where one writes no clock)."""
    count = 0
    for a, b in zip(columns[first], columns[second]):
        if a and b:
            size = min(len(a), len(b))
            count += a[:size] > b[:size]
    return count


def _over_the_last(columns: "dict[str, list[str]]", first: str, second: str) -> int:
    """The rows of a patient that begin (`first`) before its row before ends (`second`), its rows in time."""
    found: "dict[str, list[tuple[int, int]]]" = {}
    for key, begins, ends in zip(columns["patient"], columns[first], columns[second]):
        found.setdefault(key, []).append((_day(begins), _day(ends)))
    return sum(1 for spans in found.values() for before, later in itertools.pairwise(sorted(spans)) if later[0] < before[1])


def _admissions(patients: int, seed: int, shares: "tuple[float, float, float]", every: int = 0) -> "dict[str, list[str]]":
    """Admissions of patients who hold one, two or three (`shares`; ``every``: two for one patient in so many, else one),
    the next one days to months after the discharge, in the order of time."""
    r = random.Random(f"admissions-{seed}")
    out: "dict[str, list[str]]" = {"patient": [], "admitted": [], "discharge": []}
    for k in range(patients):
        day = datetime.date(2019, 1, 1) + datetime.timedelta(days=r.randrange(365 * 4))
        for _stay in range((2 if k % every == 0 else 1) if every else r.choices((1, 2, 3), shares)[0]):
            leaves = day + datetime.timedelta(days=min(60, int(r.lognormvariate(1.2, 0.8))))
            for name, cell in zip(out, (f"P{100000 + k}", _iso(day), _iso(leaves))):
                out[name].append(cell)
            day = leaves + datetime.timedelta(days=1 + int(r.lognormvariate(4.3, 1.1)))
    return out


# -- the level of each date ------------------------------------------------------------------------------------------


@pytest.mark.parametrize("order", list(itertools.permutations(DATES)))
def test_the_order_in_time_stands_on_a_date_that_moves_within_the_patient(order: "tuple[str, ...]") -> None:
    """In every order of the four date columns the birth and the death are read as the patient's, the operation and the
    discharge as the row's, and the patient's timeline stands on one of those two.

    MUTANT: `Census.drawn_in` not read by `inside_dates.zone_of` (version 0.1.0) -- the timeline stands on the birth
    or the death in every order that begins with one."""
    dates, levels = _zones(_operations(260, 1, order))
    assert levels is not None
    assert levels["levels"] == {"birth": "patient", "death": "patient", "operation": "row", "discharge": "row"}
    timeline = typing.cast("dict[str, object]", dates["timeline"])
    assert timeline["column"] in ("operation", "discharge")
    assert timeline["column"] == [name for name in order if name in ("operation", "discharge")][0]


def test_a_date_is_the_stay_s_only_where_a_stay_is_named() -> None:
    """The admission and the discharge are one a stay where the stay is named and move with the row where it is not; the
    birth and the death are the patient's either way.

    MUTANT: the stay's level read on the stays alone, the patient's stays never set against each other -- the birth is
    the stay's too."""
    table = _stays(300, 2)
    named, hidden = _zones(table, "stay")[1], _zones(table)[1]
    assert named is not None and hidden is not None
    assert named["levels"] == {"birth": "patient", "death": "patient", "admitted": "stay", "discharge": "stay",
                               "test": "row"}
    assert named["anchor"] == "test" and hidden["stays"] is None
    assert hidden["levels"] == {"birth": "patient", "death": "patient", "admitted": "row", "discharge": "row",
                                "test": "row"}


def test_a_date_of_twenty_patients_is_still_theirs() -> None:
    """A transplant date only twenty patients hold, on all their rows, is one a patient where each of them holds one; it
    is not where one of the twenty holds two.

    MUTANT: `inside_levels.FEW` 30 -- the date of so few patients moves with the row and each row of theirs takes its
    own."""
    table = _operations(600, 21)
    several = [who for who in dict.fromkeys(table["patient"]) if table["patient"].count(who) > 1][:20]
    table["graft"] = [f"2016-{1 + several.index(who) % 12:02d}-11" if who in several else "" for who in table["patient"]]
    levels = _zones(table)[1]
    assert levels is not None and typing.cast("dict[str, str]", levels["levels"])["graft"] == "patient"
    twin = _drawn(table)
    assert _one_each(twin, "patient", "graft") == 1.0 and twin["graft"].count("") == table["graft"].count("")
    table["graft"][table["patient"].index(several[0])] = "2017-02-02"
    levels = _zones(table)[1]
    assert levels is not None and typing.cast("dict[str, str]", levels["levels"])["graft"] == "row"


def test_a_few_corrected_dates_leave_a_date_the_patient_s() -> None:
    """A birth date written otherwise on a later row by one patient in a hundred is still one a patient; by one in ten it
    moves with the row.

    MUTANT: `inside_levels.SHARE` 1.0 -- one corrected birth date makes it a date of the row."""
    for share, level in ((0.01, "patient"), (0.12, "row")):
        table = _operations(900, 3)
        r = random.Random(share)
        for row in range(1, len(table["patient"])):
            if table["patient"][row] == table["patient"][row - 1] and r.random() < share:
                table["birth"][row] = "1950-06-15"
        levels = _zones(table)[1]
        assert levels is not None and typing.cast("dict[str, str]", levels["levels"])["birth"] == level


def test_a_table_the_levels_do_not_concern_is_read_as_before() -> None:
    """One date column, one row a patient, no date of a patient: no level is read, and the census keeps the table's own
    order, so the record is the one version 0.1.0 writes.

    MUTANT: `inside_levels.FEW` 0 -- a table of one row a patient reads every date as the patient's."""
    table = _operations(300, 4)
    one_date = {name: table[name] for name in ("patient", "birth", "died")}
    firsts = [row for row in range(len(table["patient"])) if row == 0 or table["patient"][row] != table["patient"][row - 1]]
    one_row = {name: [table[name][row] for row in firsts] for name in table}
    moving = {name: table[name] for name in ("patient", "operation", "discharge")}
    for columns in (one_date, one_row, moving):
        gathered = _census(columns)
        assert L.levels_of(gathered) is None
        assert gathered.drawn_in == ()


def test_a_record_without_the_levels_is_drawn_as_before() -> None:
    """A record version 0.1.0 wrote, or one of another version of the zone, names no level: the steps after the draw read
    its dates zone itself.

    MUTANT: the version not read in `zone_of_record` -- a later zone is read as this one."""
    dates, levels = _zones(_operations(200, 5))
    old: "dict[str, object]" = {"zones": {"dates": dates}}
    assert L.zone_of_record(old) is None and L.rows_zone(old) is dates
    later: "dict[str, object]" = {"zones": {"dates": dates, L.ZONE: {**typing.cast("dict[str, object]", levels), "version": 2}}}
    assert L.zone_of_record(later) is None and L.rows_zone(later) is dates
    assert L.zone_of_record({"zones": {"dates": dates, L.ZONE: levels}}) == levels


def _exchanged(kept: "dict[int, list[int]]", spare: "dict[int, list[int]]", left: int) -> "list[tuple[int, int]]":
    """The exchanges `inside_levels._chosen_by_size` makes, said plainly: of all pairs of sizes the one that brings the most
    rows and not too many, the largest size given up where several do, as many times as there are units and rows for."""
    out: "list[tuple[int, int]]" = []
    kept, spare = dict(kept), dict(spare)
    while left:
        sign = 1 if left > 0 else -1
        steps = [(sign * (more - less), less, more) for less in kept for more in spare
                 if kept[less] and spare[more] and 0 < sign * (more - less) <= sign * left]
        if not steps:
            break
        step, less, more = max(steps)
        times = min(sign * left // step, len(kept[less]), len(spare[more]))
        out += zip(kept[less][:times], spare[more][:times])
        kept[less], spare[more] = kept[less][times:], spare[more][times:]
        left -= sign * step * times
    return out


def test_the_units_that_hold_a_date_are_found_in_time_that_grows_with_the_rows() -> None:
    """Which patients hold a death, as many of them and as many rows as in the real table, on 300 small tables of any
    sizes: the exchanges that bring the rows right are those of all pairs of sizes compared (`_exchanged`). On 1,400
    patients of 1 to 700 rows, 490,700 rows, they take a fraction of a second of the processor, as going through every
    pair of sizes for every exchange does not.

    MUTANTS: `_widest_step` giving up the smallest size of two equal steps -- other patients hold the date; the exchanges
    of `_exchanged` in its place -- the 490,700 rows take 13 seconds, for 0.06."""
    r = random.Random(42)
    for _table in range(300):
        sizes = [r.choice((1, 1, 2, 3, 5, 8, 13, r.randrange(1, 40))) for _unit in range(r.randrange(5, 60))]
        ranked = r.sample(range(len(sizes)), len(sizes))
        holds = r.randrange(1, len(sizes))
        runs = [[max(sizes), len(sizes), holds, r.randrange(holds, sum(sizes))]]
        chosen = L._chosen_by_size(ranked, sizes, runs)
        first = ranked[:holds]
        kept: "dict[int, list[int]]" = {}
        spare: "dict[int, list[int]]" = {}
        for unit in ranked[::-1]:
            if unit in first:
                kept.setdefault(sizes[unit], []).append(unit)
        for unit in ranked:
            if unit not in first:
                spare.setdefault(sizes[unit], []).append(unit)
        expected = set(first)
        for gone, taken in _exchanged(kept, spare, runs[0][3] - sum(sizes[unit] for unit in first)):
            expected = (expected - {gone}) | {taken}
        assert [unit for unit in range(len(sizes)) if chosen[unit]] == sorted(expected)
    sizes = [size for _half in (0, 1) for size in range(1, 701)]
    runs = [[700, 1400, 700, sum(range(701)) + 122000]]
    began = time.process_time()
    chosen = L._chosen_by_size(list(range(1400)), sizes, runs)
    took = time.process_time() - began
    assert sum(chosen) == 700 and sum(size for size, yes in zip(sizes, chosen) if yes) == runs[0][3] and took < 3, took


# -- a patient's time ------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("seed", [0, 1])
def test_patients_of_one_stay_or_two_keep_the_days_to_the_next(seed: int) -> None:
    """The commonest table of admissions, five rows for four patients: the days from a discharge to the patient's next
    admission (one in ten under, the middle, nine in ten), those within thirty days, the rows of a patient in the order
    of time, and hardly a stay before the discharge of the one before, as a table of more rows a patient holds them.

    MUTANT: `inside_dates._timeline` answering None under three rows for two patients (version 0.1.0) -- the next
    admission four hundred days on in place of seventy, and half the patients' rows out of time."""
    real = _admissions(6000, 11, (0.79, 0.17, 0.04))
    rows = len(real["patient"])
    assert 1.2 < rows / 6000 < 1.3
    zone = D.zone_of(_census(real))
    drawn = D.write_dates(zone, rows, real["patient"], {}, None, None, seed, {name: real[name] for name in real if name != "patient"})
    twin = {"patient": real["patient"], **drawn}
    after: "list[list[int]]" = []
    for table in (real, twin):
        found: "dict[str, list[tuple[int, int]]]" = {}
        for who, begins, ends in zip(table["patient"], table["admitted"], table["discharge"]):
            found.setdefault(who, []).append((_day(begins), _day(ends)))
        assert all(spans == sorted(spans) for spans in found.values())
        after += [sorted(later[0] - before[1] for spans in found.values() for before, later in itertools.pairwise(spans))]
    asked, made = after
    assert len(asked) == len(made) > 1000 and made != asked
    for share, slack in ((0.1, 4), (0.5, 9), (0.9, 45)):
        at = int(share * len(asked))
        assert abs(made[at] - asked[at]) <= slack, (share, asked[at], made[at])
    within = [sum(1 for days in table if 0 <= days <= 30) / len(table) for table in after]
    assert abs(within[1] - within[0]) < 0.03, within
    assert asked[0] >= 0 and sum(1 for days in made if days < 0) < 0.01 * len(made)


@pytest.mark.parametrize(("shares", "every", "digest"), [
    ((0.55, 0.3, 0.15), 0, "5455dcfe5d58c400db5b374df18ca699fa5c87754d63ee3c3407e82512aa1be8"),
    ((1.0, 0.0, 0.0), 0, "c8240be7eac17f5a6e51ed06cb7bb3e46a8a913b666e70ae24b5b7ee298b809b"),
    ((1.0, 0.0, 0.0), 120, "bbfe7d495691fbf69eddc98fd492128f1bd25ed4981580d8f1c8609caefafb1e")])
def test_a_table_of_more_rows_or_of_a_handful_of_second_ones_is_read_as_before(
        shares: "tuple[float, float, float]", every: int, digest: str) -> None:
    """Three rows for two patients or more, one row a patient, or two rows for twenty-five of three thousand: the dates
    zone is version 0.1.0's own (its digest), with a patient's time in the first and none in the others.

    MUTANT: `PARENT_LEAST_ROWS` patients of two dates not asked for -- the handful is given a time read on twenty-five
    intervals."""
    real = _admissions(3000, 12, shares, every)
    zone = D.zone_of(_census(real))
    assert (zone["timeline"] is None) == (len(real["patient"]) < 4500)
    assert hashlib.sha256(json.dumps(zone, sort_keys=True).encode("utf-8")).hexdigest() == digest


# -- the dates of the patient ----------------------------------------------------------------------------------------


@pytest.mark.parametrize("order", [DATES, ("death", "birth", "discharge", "operation"),
                                   ("operation", "discharge", "death", "birth"), ("discharge", "death", "operation", "birth")])
def test_one_birth_and_one_death_a_patient_and_its_time_kept(order: "tuple[str, ...]") -> None:
    """In any order of the date columns: one birth and one death a patient, the days between two operations within a
    tenth of the real median, no operation or discharge after the death or before the birth, the discharge never before
    its operation, no operation before the patient's last discharge, a death on the rows of those who died and on no
    other, as many blanks as the real table, and the ages and the days from the last discharge to the death as the real
    ones.

    MUTANTS: `patients_written` returning {} -- the dates of the patient stay as the table gave them, tied to other
    operations, and rows fall after the death; `rows_kept_apart` returning {} -- some operations begin before the
    discharge of the one before."""
    real = _operations(2500, 6, order)
    twin = _drawn(real)
    assert _over_the_last(real, "operation", "discharge") == _over_the_last(twin, "operation", "discharge") == 0
    for name in ("birth", "death"):
        assert _one_each(twin, "patient", name) == 1.0
        assert twin[name].count("") == real[name].count("")
        assert twin[name] != real[name]
    asked, found = _middle(_between(real, "operation")), _middle(_between(twin, "operation"))
    assert abs(found - asked) <= 0.1 * asked, (asked, found)
    for first, second in (("birth", "operation"), ("operation", "discharge"), ("discharge", "death"), ("operation", "death")):
        assert _broken(real, first, second) == 0 and _broken(twin, first, second) == 0, (first, second)
    assert [bool(cell) for cell in twin["death"]] == [word == "Yes" for word in twin["died"]]
    for table in (real, twin):
        ages = [(_day(a) - _day(b)) / 365.25 for a, b in zip(table["operation"], table["birth"])]
        assert abs(sum(ages) / len(ages) - 51.5) < 2.0
    after = [_middle(_from_last_to_death(table)) for table in (real, twin)]
    assert abs(after[1] - after[0]) <= 0.25 * after[0], after


def _from_last_to_death(columns: "dict[str, list[str]]") -> "list[int]":
    """The days from each dead patient's last discharge to the death."""
    last: "dict[str, int]" = {}
    death: "dict[str, int]" = {}
    for who, leaves, dies in zip(columns["patient"], columns["discharge"], columns["death"]):
        last[who] = max(last.get(who, 0), _day(leaves))
        if dies:
            death[who] = _day(dies)
    return [death[who] - last[who] for who in death]


def test_the_patients_dates_are_made_up() -> None:
    """HIPAA: no patient of the twin holds its real birth date but by chance, and no real interval from a real birth to a
    real first operation comes back more often than another table of the same shape holds it.

    MUTANT: `patients_written` returning {} -- the births the writer is handed, the table's own, come back."""
    real = _operations(900, 7)
    twin, other = _drawn(real), _operations(900, 8)
    same = [sum(a == b for a, b in zip(real["birth"], table["birth"])) for table in (twin,)][0]
    assert same <= 3
    held = set(_births_to_first(real))
    shares = [sum(gap in held for gap in _births_to_first(table)) / 900 for table in (twin, other)]
    assert shares[0] <= shares[1] + 0.05, shares


def test_the_weekdays_of_a_date_drawn_once_a_patient_are_judged_by_patients() -> None:
    """One birth stands on all of a patient's rows, so the rows of a weekday move by whole patients: on ten twins of a
    table of two rows to forty a patient the count of rows on each weekday lies within three standard deviations of such
    a draw, and on several of them past three of a draw made a row at a time, which the check of a twin's own facts
    asked for before; a Monday that gains a tenth of all rows is refused. A date of the row keeps the narrower window.

    MUTANT: `inside_levels._spread` answering a thousand -- several of the ten twins miss their births' weekdays."""
    table = _operations(1500, 26)
    r = random.Random(26)
    many = [row for row in range(len(table["patient"])) for _copy in range(r.choice((1, 1, 2, 12)))]
    real = {name: [table[name][row] for row in many] for name in table}
    dates, levels = _zones(real)
    assert levels is not None
    spread = L.spread_of({"dates": dates, L.ZONE: levels})
    held = [real["patient"].count(who) for who in dict.fromkeys(real["patient"])]
    assert set(spread) == {"birth", "death"} and abs(spread["birth"] - 1000 * sum(k * k for k in held) / sum(held)) <= 1
    assert L.spread_of({"dates": dates}) == {}

    def weekdays(cells: "list[str]") -> str:
        found = [_day(cell) % 7 for cell in cells if cell]
        return ", ".join(f"day{day} {found.count(day)}" for day in range(7))

    asked = weekdays(real["birth"])
    drawn = [weekdays(_drawn(real, seed=seed)["birth"]) for seed in range(10)]
    assert sum(cli._within_its_sampling_window(asked, each, spread["birth"]) for each in drawn) >= 9
    assert sum(cli._within_its_sampling_window(asked, each) for each in drawn) <= 7
    tenth = len(many) // 10
    moved = [int(each.split(" ")[1]) for each in asked.split(", ")]
    shifted = [moved[0] + tenth, moved[1] - tenth] + moved[2:]
    assert not cli._within_its_sampling_window(asked, ", ".join(f"day{day} {rows}" for day, rows in enumerate(shifted)),
                                               spread["birth"])


def _births_to_first(columns: "dict[str, list[str]]") -> "list[int]":
    first: "dict[str, int]" = {}
    for who, birth, day in zip(columns["patient"], columns["birth"], columns["operation"]):
        first.setdefault(who, _day(day) - _day(birth))
    return list(first.values())


def test_a_date_a_patient_lacks_stays_blank_as_often() -> None:
    """A birth missing for one patient in twelve is blank on all the rows of as many patients of the twin; where the
    twin's rows hold it in part, whole patients take it or lose it and as many rows are filled as before, to the row.

    MUTANTS: `_filled_units` answering that any filled row fills its patient -- far more rows are filled than the real
    table fills; its last rows left to a whole patient -- a row or two more or fewer on some of the ten seeds."""
    real = _operations(900, 9)
    r = random.Random(9)
    lacking = {who for who in set(real["patient"]) if r.random() < 1 / 12}
    real["birth"] = ["" if who in lacking else cell for who, cell in zip(real["patient"], real["birth"])]
    dates, levels = _zones(real)
    assert levels is not None and set(typing.cast("list[str]", levels["whole"])) == {"birth", "death"}
    scattered = list(real["birth"])
    r.shuffle(scattered)
    held = {name: twinstore.held_column(real[name]) for name in real}
    months = {name: real[name] for name in DATES}
    months["birth"] = scattered
    made = L.write_dates_held(levels, dates, held, len(scattered), real["patient"], {}, 0, months, frozenset())
    twin = {**real, "birth": twinstore.column_cells(made["birth"])}
    assert _one_each(twin, "patient", "birth") == 1.0
    assert twin["birth"].count("") == real["birth"].count("")
    units, sizes = L._numbered(real["patient"])
    for seed in range(10):
        dated = [cell != "" for cell in random.Random(seed).sample(scattered, len(scattered))]
        chosen = L._filled_units(dated, units, sizes, True, seed, "birth")
        assert sum(size for size, holds in zip(sizes, chosen) if holds) == sum(dated)


def _dead_by_rows(columns: "dict[str, list[str]]") -> "dict[int, int]":
    """How many patients hold a death date, by how many rows they have."""
    rows: "dict[str, list[str]]" = {}
    for who, cell in zip(columns["patient"], columns["death"]):
        rows.setdefault(who, []).append(cell)
    sizes = [len(cells) for cells in rows.values() if any(cells)]
    return {size: sizes.count(size) for size in sorted(set(sizes))}


@pytest.mark.parametrize("way", ["operations", "tests"])
def test_as_many_patients_die_on_the_twin(way: str) -> None:
    """No column of an outcome: the death date alone says who died, and the steps before left it on as many rows but on
    the patients of most rows. On the twin as many patients hold it as in the real table, of each number of rows where a
    table holds few of them (one operation to five), over all of them and on as many rows where it holds many (two tests
    to forty).

    MUTANTS: `inside_levels._held_by_size` answering [] -- as many rows are filled as the twin was handed, on a third
    fewer patients; `_chosen_by_size` never changing one patient for another -- the tests' rows with a death are off."""
    real = _operations(2500, 25, dying=0.2) if way == "operations" else _stays(900, 25, dying=0.25)
    real.pop("died", None)
    held = {who: real["patient"].count(who) for who in dict.fromkeys(real["patient"])}
    filled = len(real["death"]) - real["death"].count("")
    taken: "set[str]" = set()
    for who in sorted(held, key=lambda each: -held[each]):
        if sum(held[each] for each in taken) < filled:
            taken.add(who)
    others = {"death": ["2021-03-03" if who in taken else "" for who in real["patient"]]}
    twin = _drawn(real, "" if way == "operations" else "stay", others=others)
    asked, made = _dead_by_rows(real), _dead_by_rows(twin)
    assert len(taken) < 0.8 * sum(asked.values()) and sum(made.values()) == sum(asked.values())
    assert made == asked if way == "operations" else len(asked) > 20
    assert twin["death"].count("") == real["death"].count("") and _one_each(twin, "patient", "death") == 1.0


@pytest.mark.parametrize("order", [DATES, ("death", "discharge", "operation", "birth")])
def test_the_outcome_says_who_holds_a_death_date(order: "tuple[str, ...]") -> None:
    """A death date in two spellings on the rows of the patients whose outcome is a death, `0001-01-01` on the others; on
    the twin the steps before left a dead patient in four without one and gave one to a few of the living: it stands on
    every row of a yes and on no other, one a patient, each spelling as often as in the real table, never a real
    patient's own. No rule is read from a ward, nor from an outcome that disagrees on one patient in ten; and where the
    twin leaves the outcome blank, or writes it in other words, as many patients hold a death date as in the real table.

    MUTANTS: `inside_dates.filled_by` answering {} (as version 0.1.0) -- a patient in four whose outcome is a death has no
    death date; `_unit_cells` giving a patient that had no date the filler -- the same; the number the outcome names not
    compared (`NAMED_NEAR` a million) -- a blank outcome leaves nobody a death date."""
    real = _operations(1500, 24, order, _two_spellings, dying=0.3)
    real["death"] = [cell or "0001-01-01" for cell in real["death"]]
    r = random.Random(24)
    ward = {who: r.choice(("North", "South")) for who in dict.fromkeys(real["patient"])}
    unlike = {who for who in ward if r.random() < 0.1}
    real["ward"] = [ward[who] for who in real["patient"]]
    real["doubtful"] = [{"Yes": "No", "No": "Yes"}[word] if who in unlike else word for who, word in zip(real["patient"], real["died"])]
    rules = [typing.cast("dict[str, object]", _zones(real, words=words, holes=("0001-01-01",))[1])["filled_by"]
             for words in (("ward", "doubtful", "died"), ("ward", "doubtful"))]
    assert rules == [{"death": {"column": "died", "levels": ["Yes"]}}, {}]
    dead = [who for who, word in dict(zip(real["patient"], real["died"])).items() if word == "Yes"]
    alive = [who for who in ward if who not in set(dead)]
    without, taken = set(r.sample(dead, len(dead) // 4)), set(r.sample(alive, 12))
    others = {"death": ["0001-01-01" if who in without else "2020-02-02" if who in taken else cell
                        for who, cell in zip(real["patient"], real["death"])]}
    twin = _drawn(real, words=("ward", "doubtful", "died"), holes=("0001-01-01",), others=others)
    assert [cell != "0001-01-01" for cell in twin["death"]] == [word == "Yes" for word in twin["died"]]
    assert _one_each(twin, "patient", "death") == 1.0 and _broken(
        {**twin, "death": [cell.replace("0001", "9999") for cell in twin["death"]]}, "discharge", "death") == 0
    spelled = [sum(cell.endswith("00:00") for cell in table["death"]) / table["died"].count("Yes") for table in (real, twin)]
    assert 0.1 < spelled[0] and abs(spelled[1] - spelled[0]) < 0.08, spelled
    assert sum(a == b != "0001-01-01" for a, b in zip(real["death"], twin["death"])) < 0.03 * twin["died"].count("Yes")
    for word in ("", "Sim"):
        told = {**others, "died": [word if yes == "Yes" else "" for yes in real["died"]]}
        twin = _drawn(real, words=("ward", "doubtful", "died"), holes=("0001-01-01",), others=told)
        held = dict(zip(twin["patient"], twin["death"]))
        assert sum(cell != "0001-01-01" for cell in held.values()) == len(dead), word


def _apart(table: "dict[str, list[str]]", name: str, yes: "list[bool]") -> "tuple[float, float]":
    """How much higher a number stands, or how much more often a yes, on the rows said yes than on the others, and the
    standard error of that difference, the rows of a patient counted together."""
    values = [float(cell == "Yes") if cell in ("Yes", "No") else float(cell) for cell in table[name]]
    means = {side: statistics.fmean([value for value, said in zip(values, yes) if said is side]) for side in (True, False)}
    share = {True: 1 / yes.count(True), False: -1 / yes.count(False)}
    of_patient: "dict[str, float]" = {}
    for who, value, said in zip(table["patient"], values, yes):
        of_patient[who] = of_patient.get(who, 0.0) + (value - means[said]) * share[said]
    return means[True] - means[False], math.sqrt(sum(each * each for each in of_patient.values()))


@pytest.mark.parametrize("way", ["operations", "named", "tests"])
@pytest.mark.parametrize("order", [DATES, ("death", "discharge", "operation", "birth")])
def test_who_dies_and_how_soon_follow_the_patient_s_last_operation(order: "tuple[str, ...]", way: str) -> None:
    """The dead are older, and those who died within thirty days older still and more often operated on in an emergency,
    in the last of their operations. The steps before left the death on the rows of patients taken at random and the two
    yes or no on any rows. ``named``: a column says who died, and the emergencies of a patient fell on any of its
    operations. ``tests``: a row for each test after the one operation, each yes or no one a patient, as in the real
    table. On the twins (the mean of three) the age and the emergencies stand as far apart between a yes and a no as in
    the real table, to its standard error, for a death within thirty days, within a year and at any time; each yes or no
    is what the two dates say, and none within thirty days goes without one within a year; as many patients die.

    MUTANTS: `inside_levels._told` answering None (this program before the plan's P4-D648) -- the age of a death within
    thirty days is every patient's age; `_on_its_side` doing nothing -- the same, and the yes or no parts from the dates;
    `_rows_as_labelled` doing nothing -- the yes or no parts from the dates on a row in two hundred; `cuts_written`
    dealing a yes or no of one value a patient by the row -- ``tests``: a patient of two answers."""
    real = _dying(4000, 26, order, way == "tests")
    r = random.Random(26)
    rows_of: "dict[str, list[int]]" = {}
    for row, who in enumerate(real["patient"]):
        rows_of.setdefault(who, []).append(row)
    whose = dict(zip(rows_of, r.sample(list(rows_of), len(rows_of))))
    others = {name: r.sample(real[name], len(real[name])) for name in ("within_30", "within_year")}
    if way == "named":
        others["urgent"] = [cell for rows in rows_of.values() for cell in r.sample([real["urgent"][row] for row in rows], len(rows))]
    else:
        others["death"] = [real["death"][rows_of[whose[who]][0]] for who in real["patient"]]
    words = ("urgent", "within_30", "within_year") + (("died",) if way == "named" else ())
    asked: "dict[tuple[str, str], tuple[float, float]]" = {}
    found: "dict[tuple[str, str], list[float]]" = {}
    for seed in (None, 0, 1, 2):
        table = real if seed is None else _drawn(real, words=words, numbers=("age",), others=others, seed=seed)
        gaps = [_day(dies) - _day(on) if dies else None for on, dies in zip(table["operation"], table["death"])]
        for name, most in (("within_30", 30), ("within_year", 365)):
            yes = [gap is not None and gap <= most for gap in gaps]
            assert sum(said == (word == "Yes") for said, word in zip(yes, table[name])) >= 0.999 * len(yes), (name, seed)
            assert table[name].count("Yes") == real[name].count("Yes")
            assert way != "tests" or _one_each(table, "patient", name) == 1.0, (name, seed)
        assert not [1 for soon, later in zip(table["within_30"], table["within_year"]) if soon == "Yes" != later]
        assert len({who for who, dies in zip(table["patient"], table["death"]) if dies}) == len(
            {who for who, dies in zip(real["patient"], real["death"]) if dies})
        for name, yes in (("within_30", [word == "Yes" for word in table["within_30"]]),
                          ("within_year", [word == "Yes" for word in table["within_year"]]), ("death", [bool(cell) for cell in table["death"]])):
            for column in ("age", "urgent"):
                if seed is None:
                    asked[name, column] = _apart(table, column, yes)
                else:
                    found.setdefault((name, column), []).append(_apart(table, column, yes)[0])
    off = {key: (statistics.fmean(found[key]) - asked[key][0]) / asked[key][1] for key in found}
    assert asked["within_30", "age"][0] > 5 and asked["within_30", "urgent"][0] > 0.2
    assert max(abs(each) for each in off.values()) <= 1.0, off


def _of_the_stays(real: "dict[str, list[str]]", names: "tuple[str, ...]", numbers: "tuple[str, ...]",
                  drawn: "typing.Callable[[int], dict[str, list[str]]]") -> "dict[str, float]":
    """How far each number stands apart between the rows with a yes and with a no of ``names``, or with and without the
    transfer, on three twins (their mean) against the real table, in its standard errors; as many stays hold a
    transfer on each twin, one each, inside the stay."""
    asked: "dict[str, tuple[float, float]]" = {}
    found: "dict[str, list[float]]" = {}
    for seed in (None, 0, 1, 2):
        table = real if seed is None else drawn(seed)
        for name in names:
            yes = [bool(cell) and cell != "No" for cell in table[name]]
            for number in numbers:
                apart = _apart(table, number, yes)
                asked.update({f"{name} by {number}": apart} if seed is None else {})
                found.setdefault(f"{name} by {number}", []).extend([] if seed is None else [apart[0]])
        assert _one_each(table, "stay", "transfer") == 1.0
        assert len({stay for stay, cell in zip(table["stay"], table["transfer"]) if cell}) == len(
            {stay for stay, cell in zip(real["stay"], real["transfer"]) if cell})
        assert not [1 for a, b, c in zip(table["admission"], table["transfer"], table["discharge"]) if b and not a <= b <= c]
    assert min(asked[name][0] / asked[name][1] for name in asked) > 4, asked
    return {name: (statistics.fmean(found[name]) - asked[name][0]) / asked[name][1] for name in found}


def test_what_placed_a_date_of_the_stay_is_left_as_it_stands() -> None:
    """The stays with a transfer are graver, those moved within a day too, and so are the last stays of the patients who
    die within thirty days of them. The length of the stay also places the severity and the score of each test: on the
    twins the severity, which placed the transfer, stays one a stay and stands as far apart between a yes and a no as in
    the real table, to its standard error; the score, which rises in the stay, is dealt by the days and changes in as
    many stays as there.

    MUTANT: `inside_levels._told_by` answering an empty set -- the severity is dealt again row by row and takes several
    values a stay."""
    real = _moving(1500, 28)
    several = _one_each(real, "stay", "score")

    def drawn(seed: int) -> "dict[str, list[str]]":
        twin = _drawn(real, "stay", words=("early", "soon"), numbers=("age", "severity", "score"), seed=seed, tied=True)
        assert _one_each(twin, "stay", "severity") == 1.0
        assert twin["score"] != real["score"] and abs(_one_each(twin, "stay", "score") - several) < 0.1
        return twin

    off = _of_the_stays(real, ("transfer", "early", "soon"), ("severity",), drawn)
    assert max(abs(each) for each in off.values()) <= 2.0, off


def test_a_date_some_stays_hold_goes_with_the_severity_the_twin_ends_with() -> None:
    """The same stays, a row a drug given and no date on it, where the twin's rows hold several severities a stay -- the
    real ones hold one -- and get them after the dates are drawn: the transfer and the death are placed by the severities
    the twin ends with, on all the rows of the stay.

    MUTANTS: `inside_levels._drawn_after` answering [] -- the transfer goes by the severity the rows had before the last
    steps; `inside_dates.told_over` answering the row's own value -- by that of one row of the stay, and the others dilute it."""
    real = {name: cells for name, cells in _moving(2500, 28).items() if name not in ("taken", "score")}
    r = random.Random(28)
    rows = len(real["patient"])
    stays: "dict[str, list[int]]" = {}
    for row, stay in enumerate(real["stay"]):
        stays.setdefault(stay, []).append(row)
    whose = dict(zip(stays, r.sample(list(stays), len(stays))))
    others = {name: [real[name][stays[whose[stay]][0]] for stay in real["stay"]] for name in ("transfer", "early")}
    others.update({name: r.sample(real[name], rows) for name in ("severity", "soon")})
    mixed = [row for row in range(rows) if r.random() < 0.5]
    since = list(real["severity"])
    for row, source in zip(mixed, r.sample(mixed, len(mixed))):
        since[row] = real["severity"][source]
    assert _one_each(real, "stay", "severity") == 1.0 and _one_each({**real, "severity": since}, "stay", "severity") < 0.5
    off = _of_the_stays(real, ("transfer", "early", "soon"), ("severity",), lambda seed: _drawn(
        real, "stay", words=("early", "soon"), numbers=("age", "severity"), others=others, seed=seed, since={"severity": since}))
    assert max(abs(each) for each in off.values()) <= 1.5, off


def test_a_rare_yes_the_days_do_not_decide_is_no_rule() -> None:
    """Eighty rows of 20,000 say yes, spread evenly whatever the days between the row's date and the patient's: a cut
    with nearly every yes on its wrong side is right on all rows but those eighty. No rule is read, and on the twin the
    days to those rows are as long as in the real table. A yes as rare that the days do decide, one row of it apart, is
    a rule still.

    MUTANT: `inside_dates.cuts_of` counting the wrong rows against all rows alone -- the eighty stand on the shortest
    distances of the table, 355 days for 854."""
    day = datetime.date(2020, 1, 1)
    real: "dict[str, list[str]]" = {name: [] for name in ("patient", "visit", "seen", "flag", "soon")}
    rare = {50 + 251 * k for k in range(80)}
    for row in range(20000):
        who, visit = row // 20, row % 20
        real["patient"] += [f"P{100000 + who}"]
        real["visit"] += [_iso(day + datetime.timedelta(days=visit))]
        real["seen"] += [_iso(day + datetime.timedelta(days=366 + who))]
        real["flag"] += ["Yes" if row in rare else "No"]
        real["soon"] += ["Yes" if 366 + who - visit <= 358 or row == 15000 else "No"]
    assert real["soon"].count("Yes") == 79
    levels = _zones(real, words=("flag", "soon"))[1]
    assert levels is not None and levels["levels"] == {"visit": "row", "seen": "patient"}
    assert [rule["column"] for rule in typing.cast("list[dict[str, object]]", levels["cuts"])] == ["soon"]
    twin = _drawn(real, words=("flag", "soon"))
    apart = [statistics.mean(_day(b) - _day(a) for a, b, word in zip(table["visit"], table["seen"], table["flag"])
                             if word == "Yes") for table in (real, twin)]
    assert twin["flag"].count("Yes") == 80 and abs(apart[1] - apart[0]) < 100, apart


@pytest.mark.parametrize("order", [DATES, ("death", "discharge", "operation", "birth")])
def test_the_days_to_the_death_stand_on_the_rows_of_the_dead(order: "tuple[str, ...]") -> None:
    """A number the table stores as the days from the operation to the death, blank for the living, dealt to other rows
    by the steps before: in the twin it stands on every row that holds a death date and on no other, and is the days
    between the two; a number the living hold too (the days a patient was followed) stays on every row.

    MUTANT: `inside_dates.numbers_beside` answering [] (version 0.1.0's order) -- one death in seven has its days
    beside it, and no survival is read off the twin."""
    real = _operations(1500, 19, order)
    gaps = [f"{_day(death) - _day(operation)}" if death else "" for operation, death in zip(real["operation"], real["death"])]
    real["to_death"] = gaps
    real["followed"] = [gap or f"{400 + row % 300}" for row, gap in enumerate(gaps)]
    others = {name: random.Random(name).sample(real[name], len(gaps)) for name in ("to_death", "followed")}
    levels = _zones(real, numbers=("to_death", "followed"))[1]
    assert levels is not None and levels["beside"] == ["to_death"]
    twin = _drawn(real, numbers=("to_death", "followed"), others=others)
    asked = [f"{_day(death) - _day(operation)}" if death else "" for operation, death in zip(twin["operation"], twin["death"])]
    assert twin["to_death"] == asked and twin["to_death"].count("") == real["to_death"].count("")
    assert "" not in twin["followed"] and [day for day, dies in zip(twin["followed"], asked) if dies] == [
        day for day in asked if day]


@pytest.mark.parametrize("dealt", [False, True])
def test_the_birth_stands_where_the_ages_of_the_patient_s_rows_put_it(dealt: bool) -> None:
    """A birth date beside the age at each operation, the births all on working days: in the twin the age of a row is the
    whole years from the birth to its operation, on the rows of nine patients in ten or more, one birth a patient, none
    after its operation, on working days as the real ones, inside the months the real births lie in, and no more births
    of the first of a month or of one day of the year than the real table holds. The same where the twin's ages were
    dealt to other patients (``dealt``), some of which no birth of the column gives.

    MUTANTS: `inside_dates.ages_beside` answering [] (version 0.1.0) -- the birth has nothing to do with the age;
    `follows_the_week` answering False -- births on Saturdays and Sundays; `_born_by_the_ages` asking the
    window of the ages alone -- births two years before the first real one."""
    real = _operations(1500, 20)
    for row, day in enumerate([datetime.date.fromisoformat(birth) for birth in real["birth"]]):
        real["birth"][row] = _iso(day + datetime.timedelta(days=8 - day.isoweekday() if day.isoweekday() > 5 else 0))
    real["age"] = [f"{_years(birth, operation)}" for birth, operation in zip(real["birth"], real["operation"])]
    levels = _zones(real, numbers=("age",))[1]
    assert levels is not None and levels["ages"] == [{"column": "age", "from": "birth", "to": "operation"}]
    first = dict(zip(reversed(real["patient"]), reversed(real["age"])))
    whose = dict(zip(first, random.Random(20).sample(list(first), len(first))))
    others = {"age": [first[whose[who]] for who in real["patient"]]} if dealt else {}
    twin = _drawn(real, numbers=("age",), others=others)
    right = [age == f"{_years(birth, operation)}" for age, birth, operation in zip(twin["age"], twin["birth"], twin["operation"])]
    assert sum(right) > 0.9 * len(right), sum(right) / len(right)
    assert _one_each(twin, "patient", "birth") == 1.0 and _broken(twin, "birth", "operation") == 0
    assert min(real["birth"])[:7] <= min(twin["birth"]) and max(twin["birth"])[:7] <= max(real["birth"])
    births = [list(dict(zip(table["patient"], table["birth"])).values()) for table in (real, twin)]
    assert not [birth for birth in births[0] if datetime.date.fromisoformat(birth).isoweekday() > 5]
    assert sum(datetime.date.fromisoformat(birth).isoweekday() > 5 for birth in births[1]) <= 0.01 * len(births[1])
    for held in births:
        days = [cell[5:] for cell in held]
        assert max(days.count(day) for day in set(days)) <= 0.02 * len(days)
    assert sum(a == b for a, b in zip(real["birth"], twin["birth"])) < 0.02 * len(right)


def test_a_birth_moved_to_its_age_keeps_its_month_and_day_and_a_visit_its_weekday() -> None:
    """Births all written on the first of a month, each moved into a year its age gives: each stays on the first of its
    own month. The first visits of a clinic closed at weekends, moved the same way, stay on their weekday, at most three
    days from their own month and day. Which of the two a column keeps its own days say.

    MUTANTS: `born_within` moving every day to its weekday (this program before) -- one birth in seven stays on the first;
    `follows_the_week` answering False -- visits on Saturdays and Sundays."""
    r = random.Random(27)
    births = [datetime.date(r.randrange(1930, 2000), r.randrange(1, 13), 1).toordinal() - 719163 for _k in range(2000)]
    visits = [day - max(0, D.weekday(day) - 4) for day in (r.randrange(20000) for _k in range(2000))]
    even = [r.randrange(20000) for _k in range(2000)]
    assert [D.follows_the_week(days) for days in (births, visits, even, even[:900] + visits[:200])] == [False, True, False, False]
    for days in (births, visits):
        by_week = D.follows_the_week(days)
        for day in days:
            window = day + 365 * r.randrange(-9, 10) + r.randrange(365), 0
            window = window[0], window[0] + 364 + r.randrange(2)
            moved = D.born_within(day, window, by_week)
            own, new = (datetime.date.fromordinal(each + 719163) for each in (day, moved))
            assert window[0] <= moved <= window[1]
            if by_week and window[0] + 3 <= moved <= window[1] - 3:
                assert new.isoweekday() == own.isoweekday()
            elif not by_week:
                assert (new.month, new.day) == (own.month, 1)


def _places(values: "typing.Sequence[float]") -> "list[float]":
    """Each value's place in their order, equal values sharing the middle one (`statistics.correlation` ranks by itself from Python 3.12 on only)."""
    ordered = sorted(values)
    last = {value: place for place, value in enumerate(ordered)}
    first = {value: len(ordered) - 1 - place for place, value in enumerate(reversed(ordered))}
    return [(first[value] + last[value]) / 2 for value in values]


@pytest.mark.parametrize("numbers", [(), ("points",)])
def test_no_distance_is_lost_at_the_ends_of_the_births_years(numbers: "tuple[str, ...]") -> None:
    """Births of twenty years, in sharp ends, beside operations of four: a patient in fifteen drawn a distance another
    patient of the table holds would be born outside those years. In the twin every birth lies inside them and the
    distances to the patients' first operations spread as the real ones, within a fortieth, whether a number of the row
    places them or not.

    MUTANTS: a distance that leaves the births' years drawn anew (`STRAY_TRIES` nought) -- a spread a sixteenth short;
    `_traded_inside` returning the distances as dealt -- the rows whose birth would leave them keep the one they had,
    and the spread is as short beside a number."""
    real = _operations(2500, 1)
    r = random.Random(1)
    born = {who: datetime.date(1960, 1, 1) + datetime.timedelta(days=r.randrange(365 * 20)) for who in dict.fromkeys(real["patient"])}
    real["birth"] = [_iso(born[who]) for who in real["patient"]]
    real["points"] = [f"{3 * (2022 - born[who].year) + r.randrange(12)}" for who in real["patient"]]
    twin = _drawn(real, numbers=numbers)
    assert min(real["birth"])[:7] <= min(twin["birth"]) and max(twin["birth"])[:7] <= max(real["birth"])
    spreads = [statistics.pstdev(_births_to_first(table)) for table in (real, twin)]
    assert abs(spreads[1] / spreads[0] - 1) < 0.025, spreads
    if numbers:
        both = list(zip(twin["points"], twin["birth"]))
        assert statistics.correlation(_places([float(points) for points, _birth in both]), _places([_day(birth) for _points, birth in both])) < -0.85


def _years(birth: str, day: str) -> int:
    return int(day[:4]) - int(birth[:4]) - (day[5:] < birth[5:])


@pytest.mark.parametrize("order", [INDEX_DATES, ("taken", "death", "operation", "birth"), ("operation", "taken", "birth", "death")])
def test_the_tests_of_a_patient_stand_about_its_one_operation(order: "tuple[str, ...]") -> None:
    """One operation a patient, its date on every row, the tests before and after it: in any order of the columns the
    twin holds one operation, one birth and one death a patient, as many tests before it, on its day, on the three days
    after and later as the real table, tests as close to each other, none after the death or before the birth; and the
    yes or no the days decide stands on the rows after the operation.

    MUTANTS: `_among_the_rows` answering [] -- the operation is dated from the patient's first test or last and the
    tests of its day are lost; `cuts_written` answering {} -- the yes stands on rows before the operation."""
    real = _about_an_operation(1300, 14, order)
    twin = _drawn(real, words=("after",))
    for name in ("birth", "operation", "death"):
        assert _one_each(twin, "patient", name) == 1.0
    parts = []
    for table in (real, twin):
        days = [_day(taken) - _day(operation) for taken, operation in zip(table["taken"], table["operation"])]
        parts += [[sum(low <= day <= high for day in days) / len(days)
                   for low, high in ((-99, -1), (0, 0), (1, 3), (4, 10), (11, 9999))]]
    assert max(abs(a - b) for a, b in zip(parts[0], parts[1])) < 0.03, parts
    gaps = [_between(table, "taken") for table in (real, twin)]
    assert abs(_middle(gaps[1]) - _middle(gaps[0])) <= 1, [_middle(each) for each in gaps]
    assert _broken(twin, "taken", "death") == 0 and _broken(twin, "birth", "taken") == 0
    assert twin["after"].count("Yes") == real["after"].count("Yes")
    right = sum((taken > operation) == (word == "Yes")
                for taken, operation, word in zip(twin["taken"], twin["operation"], twin["after"]))
    assert right > 0.96 * len(twin["after"]), right / len(twin["after"])


# -- the dates of the stay -------------------------------------------------------------------------------------------


@pytest.mark.parametrize("way", ["named", "found"])
@pytest.mark.parametrize("clock", [False, True])
@pytest.mark.parametrize("order", [STAY_DATES, ("test", "death", "discharge", "birth", "admitted")])
def test_one_admission_and_one_discharge_a_stay_and_the_tests_inside_it(order: "tuple[str, ...]", clock: bool,
                                                                        way: str) -> None:
    """Whether the person named the stay or the record found it: one admission and one discharge a stay, one birth and
    one death a patient, every test between its stay's two, a patient's stays apart, the tests of a stay as close as the
    real ones, the first as soon after the admission and the next stay as far, in days or on the clock.

    MUTANTS: `stays` not handed to `levels_of` -- the admission moves from row to row of a stay; the draw not made
    ``again`` where the stay was found -- the same."""
    real = _stays(1500, 10, order, clock)
    twin = _drawn(real, "stay") if way == "named" else _drawn(real, found="stay")
    for name in ("admitted", "discharge"):
        assert _one_each(twin, "stay", name) == 1.0
    for name in ("birth", "death"):
        assert _one_each(twin, "patient", name) == 1.0
    for first, second in (("admitted", "test"), ("test", "discharge"), ("admitted", "discharge"), ("birth", "admitted"),
                          ("discharge", "death"), ("test", "death")):
        assert _broken(twin, first, second) == 0, (first, second)
    for unit in ("patient", "stay"):
        asked, found = _between(real, "test", unit), _between(twin, "test", unit)
        assert abs(_middle(found) - _middle(asked)) <= 0.1 * max(_middle(asked), 1), unit
        assert abs(found.count(0) / len(found) - asked.count(0) / len(asked)) < 0.05, unit
    first = [_middle(_to_the_first_test(table)) for table in (real, twin)]
    assert abs(first[1] - first[0]) <= (180 if clock else 0), first
    spans = [_middle([gap for gap in _stay_to_stay(table)]) for table in (real, twin)]
    assert abs(spans[1] - spans[0]) <= 0.12 * spans[0], spans
    assert _overlapping(twin) == 0


def _winters(real: "dict[str, list[str]]", seed: int) -> "dict[str, list[str]]":
    """The stays whose admission falls on a Saturday or a Sunday begun on the Monday, with every date of theirs, and
    three in five of the summer's left out."""
    r = random.Random(f"winters-{seed}")
    kept: "dict[str, bool]" = {}
    out: "dict[str, list[str]]" = {name: [] for name in real}
    for row, stay in enumerate(real["stay"]):
        day = datetime.date.fromisoformat(real["admitted"][row][:10])
        if stay not in kept:
            kept[stay] = r.random() < 0.4 or day.month not in (6, 7, 8)
        late = datetime.timedelta(days=8 - day.isoweekday() if day.isoweekday() > 5 else 0)
        for name in real if kept[stay] else ():
            cell = real[name][row]
            moves = name in ("admitted", "discharge", "test", "death") and cell != ""
            out[name].append(_iso(datetime.date.fromisoformat(cell[:10]) + late) + cell[10:] if moves else cell)
    return out


@pytest.mark.parametrize("named", [True, False])
def test_months_weekdays_and_hours_are_kept(named: bool) -> None:
    """Admissions on working days, few in summer, near eleven in the morning, discharges near four in the afternoon and
    tests near seven in the morning: the twin's stays begin and end in the months, on the days of the week and at the
    hours the real ones do, all but one in twenty, and so its tests but for one hour in nine. Version 0.1.0 moved one
    admission in eight to another day of the week and one in four to another hour, and as many tests as here.

    MUTANTS: `stays_written` holding no month (`timeline_held` answering "") -- the summer fills up; a step that does not
    know the hour of the row before kept in seconds (`_step_drawn` answering True for it) -- one test in five moves to
    another hour, many to the night."""
    real = _winters(_stays(700, 61, clock=True), 61)
    twin = _drawn(real, "stay") if named else _drawn(real, found="stay")
    read: "dict[str, typing.Callable[[str], int]]" = {
        "month": lambda cell: int(cell[5:7]), "weekday": lambda cell: _day(cell) % 7, "hour": lambda cell: int(cell[11:13])}
    for name, most in (("admitted", {"month": 0.045, "weekday": 0.06, "hour": 0.08}),
                       ("discharge", {"month": 0.065, "weekday": 0.06, "hour": 0.06}),
                       ("test", {"month": 0.07, "weekday": 0.05, "hour": 0.14})):
        cells = [table[name] if name == "test" else list(dict(zip(table["stay"], table[name])).values()) for table in (real, twin)]
        for part in most:
            found = [[read[part](cell) for cell in held] for held in cells]
            apart = sum(abs(found[0].count(each) / len(found[0]) - found[1].count(each) / len(found[1]))
                        for each in set(found[0]) | set(found[1])) / 2
            assert apart <= most[part], (name, part, apart)


def test_the_time_of_a_result_follows_the_time_of_its_test() -> None:
    """Two times a row inside a stay, a test taken and its result minutes to hours later: in the twin no result stands
    before its test or past the discharge, and the middle and the longest tenth of the wait are the real ones.

    MUTANT: `inside_dates._links_applied` moving a date the zone was handed -- results stand before their tests."""
    real = _stays(900, 24, clock=True)
    r = random.Random(24)
    taken = [datetime.datetime.fromisoformat(cell) for cell in real["test"]]
    real["result"] = [min(f"{at + datetime.timedelta(minutes=15 + int(r.expovariate(1 / 50))):%Y-%m-%d %H:%M}", leaves)
                      for at, leaves in zip(taken, real["discharge"])]
    twin = _drawn(real, "stay")
    waits = [sorted(int((datetime.datetime.fromisoformat(result) - datetime.datetime.fromisoformat(test)).total_seconds()) // 60
                    for test, result in zip(table["test"], table["result"])) for table in (real, twin)]
    assert _broken(twin, "test", "result") == _broken(twin, "result", "discharge") == 0
    for share, slack in ((0.5, 6), (0.9, 20)):
        at = int(share * len(waits[0]))
        assert abs(waits[1][at] - waits[0][at]) <= slack, (share, waits[0][at], waits[1][at])


def _to_the_first_test(columns: "dict[str, list[str]]") -> "list[int]":
    """From each stay's admission to its first test, in minutes (days where no time of day is written)."""
    first: "dict[str, tuple[str, str]]" = {}
    for stay, admitted, test in zip(columns["stay"], columns["admitted"], columns["test"]):
        first[stay] = (admitted, min(test, first[stay][1]) if stay in first else test)
    return [int((datetime.datetime.fromisoformat(test) - datetime.datetime.fromisoformat(admitted)).total_seconds())
            // (60 if len(admitted) > 10 else 86400) for admitted, test in first.values()]


def _stay_to_stay(columns: "dict[str, list[str]]") -> "list[int]":
    """The days from each stay's admission to the patient's next."""
    first = {stay: (who, _day(cell)) for stay, who, cell in zip(columns["stay"], columns["patient"], columns["admitted"])}
    found: "dict[str, list[int]]" = {}
    for who, day in first.values():
        found.setdefault(who, []).append(day)
    return [later - before for days in found.values() for before, later in itertools.pairwise(sorted(days))]


def _overlapping(columns: "dict[str, list[str]]") -> int:
    """The stays that begin before the patient's stay before them has ended."""
    held: "dict[str, set[tuple[str, str]]]" = {}
    for who, begins, ends in zip(columns["patient"], columns["admitted"], columns["discharge"]):
        held.setdefault(who, set()).add((begins, ends))
    return sum(after[0] < before[1] for stays in held.values() for before, after in itertools.pairwise(sorted(stays)))


def _two_stays_at_most(patients: int, seed: int, whole: bool) -> "dict[str, list[str]]":
    """The first two stays of each patient of `_stays`, with their tests (``whole``) or a row each and no test."""
    table = _stays(patients, seed)
    held: "dict[str, list[str]]" = {}
    for stay, who in dict(zip(table["stay"], table["patient"])).items():
        held.setdefault(who, []).append(stay)
    kept = {stay for stays in held.values() for stay in stays[:2]}
    rows = [row for row, stay in enumerate(table["stay"]) if stay in kept and (whole or stay not in table["stay"][:row][-1:])]
    return {name: [table[name][row] for row in rows] for name in table if whole or name != "test"}


@pytest.mark.parametrize("way", ["named", "found", "a row a stay"])
def test_a_date_the_description_s_twin_holds_blank_is_written_on_the_rows_to_fill(way: str) -> None:
    """One or two stays a patient, the birth, the admission and the discharge blank on every row of the description's
    twin (its patient layer holds them) and every row to be filled: every row is dated, one admission and one discharge
    a stay, one birth a patient, no discharge before the admission, the next stay as far as the real one, a patient's
    stays rising with its rows, the dates written as the real ones. One row to be filled in one stay of three: every row
    of those stays is dated, and no other.

    MUTANT: `present` not read by `inside_levels._own_lines` -- the dates of the stay and of the patient stay blank."""
    real = _two_stays_at_most(1500, 23, way != "a row a stay")
    rows = len(real["patient"])
    named, found = "stay" if way == "named" else "", "stay" if way == "found" else ""
    twin = _drawn(real, named, found=found, present={name: [True] * rows for name in ("birth", "admitted", "discharge")})
    for name, unit in (("birth", "patient"), ("admitted", "stay"), ("discharge", "stay")):
        assert "" not in twin[name] and twin[name] != real[name]
        assert unit == "stay" and way == "a row a stay" or _one_each(twin, unit, name) == 1.0
        assert {"".join("9" if mark.isdigit() else mark for mark in cell) for cell in twin[name]} == {"9999-99-99"}
    for first, second in (("birth", "admitted"), ("admitted", "discharge"), ("discharge", "death")):
        assert _broken(twin, first, second) == 0, (first, second)
    spans = [_middle(_stay_to_stay(table)) for table in (real, twin)]
    assert abs(spans[1] - spans[0]) <= 0.12 * spans[0], spans
    assert not [row for row in range(1, rows) if twin["patient"][row] == twin["patient"][row - 1]
                and twin["admitted"][row] < twin["admitted"][row - 1]]
    if way != "found":
        some = set(list(dict.fromkeys(real["stay"]))[::3])
        one_row = [stay in some and stay not in real["stay"][:row][-1:] for row, stay in enumerate(real["stay"])]
        twin = _drawn(real, named, present={"admitted": one_row, "discharge": one_row})
        for name in ("admitted", "discharge"):
            assert [cell != "" for cell in twin[name]] == [stay in some for stay in real["stay"]], name


def test_a_stay_s_number_many_patients_share_is_a_stay_of_each() -> None:
    """A stay written `UNKNOWN` by forty patients is a stay of each of them, on the real rows and on the twin's: no date
    is given to all of them. One a twin runs from a patient into the next stays one stay, its admission one.

    MUTANT: `_within` handing the stays back as given -- one admission for the forty patients."""
    real = _stays(900, 15)
    lost = [who for who in dict.fromkeys(real["patient"]) if len({stay for stay, held in zip(
        real["stay"], real["patient"]) if held == who}) == 1][:40]
    real["stay"] = ["UNKNOWN" if who in lost else stay for who, stay in zip(real["patient"], real["stay"])]
    twin = _drawn(real, "stay")
    held = {cell for stay, cell in zip(twin["stay"], twin["admitted"]) if stay == "UNKNOWN"}
    assert len(held) > 30, len(held)
    one = [f"{who} {stay}" for who, stay in zip(twin["patient"], twin["stay"])]
    assert _one_each({**twin, "one": one}, "one", "admitted") == 1.0
    assert L._within([0, 0, 1, 1, 1], 2, [0, 1, 1, 2, 3], 2) == ([0, 0, 1, 2, 3], 4)
    assert L._within([0, 0, 1, 1, 1], 2, [0, 1, 1, 2, 3]) == ([0, 1, 2, 3, 4], 5)


def test_the_stays_are_dated_again_in_the_order_of_time_a_patient_s_rows_stand_in() -> None:
    """Where the record found the stay, its dates are drawn once the stays are dealt: on the rows as they stand where
    they rise in time, else patient by patient, stay by stay, each row at its own place in time; never on a twin that
    holds another number of stays. Where the draw wrote them, they are drawn again only if rows changed patients since.

    MUTANT: `rows_to_date` answering the rows' own order for a file in another order -- the last assertion of each."""
    real = _stays(700, 16)
    rows = len(real["patient"])
    own = list(range(rows))
    mixed = sorted(own, key=lambda row: (row * 7919) % 104729)
    for found, order, asked in (("stay", own, own), ("stay", mixed, None), ("", own, None)):
        dates, levels = _zones(real, "" if found else "stay", found=found)
        record: "dict[str, object]" = {"zones": {"dates": dates, L.ZONE: levels}}
        table = {name: [real[name][row] for row in order] for name in real}
        got = L.rows_to_date(record, {name: twinstore.held_column(table[name]) for name in table}, rows)
        if order is not mixed:
            assert got == asked, found
            continue
        assert got is not None and sorted(got) == own
        met = {who: at for at, who in enumerate(dict.fromkeys(table["patient"]))}
        asked_rows = sorted(own, key=lambda row: (met[real["patient"][row]], row))
        for name in ("patient", "stay", "test"):
            assert [table[name][row] for row in got] == [real[name][row] for row in asked_rows], name
        parted = {**table, "stay": [f"{number}" for number in own]}
        assert L.rows_to_date(record, {name: twinstore.held_column(parted[name]) for name in parted}, rows) is None
    dates, levels = _zones(_about_an_operation(400, 17))
    table = _about_an_operation(400, 17)
    record = {"zones": {"dates": dates, L.ZONE: levels}}
    held = {name: twinstore.held_column(table[name]) for name in table}
    assert L.rows_to_date(record, held, len(table["patient"])) is None
    given = list(table["patient"])
    given[-1] = given[0]
    held["patient"] = twinstore.held_column(given)
    assert L.rows_to_date(record, held, len(given)) == list(range(len(given)))


def test_a_file_sorted_by_another_column_keeps_each_row_s_place_in_its_patient_s_time() -> None:
    """The first draw's rows sorted by something else before the stays' dates are drawn on them: one admission and one
    discharge a stay, the tests between them, and a row earlier than another of its patient still is.

    MUTANT: `rows_to_date` answering the rows' own order -- half of the pairs of rows change places in time."""
    real = _stays(900, 18)
    rows = len(real["patient"])
    dates, levels = _zones(real, found="stay")
    assert levels is not None
    names = typing.cast("list[str]", dates["order"])

    def drawn(table: "dict[str, list[str]]", again: "list[int] | None") -> "dict[str, list[str]]":
        held = {name: twinstore.held_column(table[name]) for name in table}
        made = L.write_dates_held(levels or {}, dates, held, rows, table["patient"], {}, 0,
                                  {name: table[name] for name in names}, frozenset(), again=again)
        return {**table, **{name: twinstore.column_cells(made[name]) for name in made}}

    first = drawn(real, None)
    mixed = sorted(range(rows), key=lambda row: (row * 7919) % 104729)
    table = {name: [first[name][row] for row in mixed] for name in first}
    order = L.rows_to_date({"zones": {"dates": dates, L.ZONE: levels}},
                           {name: twinstore.held_column(table[name]) for name in table}, rows)
    assert order is not None
    second = drawn(table, order)
    for name in ("admitted", "discharge"):
        assert _one_each(second, "stay", name) == 1.0, name
    for before, after in (("admitted", "test"), ("test", "discharge"), ("birth", "admitted"), ("discharge", "death")):
        assert _broken(second, before, after) == 0, (before, after)
    assert _overlapping(second) == 0
    back = {row: at for at, row in enumerate(mixed)}
    pairs = [(second["test"][back[row]], second["test"][back[row + 1]]) for row in range(rows - 1)
             if real["patient"][row] == real["patient"][row + 1]]
    # ...two rows of one day may change places.
    assert sum(a <= b for a, b in pairs) > 0.95 * len(pairs), sum(a <= b for a, b in pairs) / len(pairs)


# -- the forms a date is written in ----------------------------------------------------------------------------------


_MONTHS = ("JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC")


def _named_month(day: "datetime.date | None") -> str:
    return f"{day.day:02d}-{_MONTHS[day.month - 1]}-{day.year}" if day is not None else ""


def _month_first(day: "datetime.date | None") -> str:
    return f"{day.month}/{day.day}/{day.year}" if day is not None else ""


def _stamp_in_utc(day: "datetime.date | None") -> str:
    return f"{day.isoformat()}T{(day.toordinal() * 7) % 24:02d}:15:00+00:00" if day is not None else ""


def _serial(day: "datetime.date | None") -> str:
    return f"{day.toordinal() - datetime.date(1899, 12, 30).toordinal()}" if day is not None else ""


def _two_spellings(day: "datetime.date | None") -> str:
    if day is None:
        return ""
    return day.isoformat() if day.toordinal() % 4 else f"{day.isoformat()} 00:00"


def _read_named(cell: str) -> int:
    return datetime.date(int(cell[7:]), 1 + _MONTHS.index(cell[3:6]), int(cell[:2])).toordinal()


def _read_month_first(cell: str) -> int:
    month, day, year = cell.split("/")
    return datetime.date(int(year), int(month), int(day)).toordinal()


@pytest.mark.parametrize(("written", "read", "readings"), [
    (_named_month, _read_named, None),
    (_month_first, _read_month_first, None),
    (_stamp_in_utc, _day, None),
    (_two_spellings, _day, None),
    (_serial, int, {name: "excel-1900" for name in DATES}),
], ids=["month names", "month first", "stamps in UTC", "two spellings", "day numbers"])
def test_every_form_a_date_is_written_in(written: "typing.Callable[[datetime.date | None], str]",
                                         read: "typing.Callable[[str], int]",
                                         readings: "dict[str, str] | None") -> None:
    """Dates with a month's name, month first, as stamps with an offset from UTC, in two spellings of one column, or as
    day numbers: one birth and one death a patient, written as the column writes them, none out of order, the days
    between two operations kept.

    MUTANT: `inside_dates.moments_of_column` reading every cell as an ISO date -- no birth is read, none is one a
    patient."""
    real = _operations(2000, 11, written=written)
    twin = _drawn(real, readings=readings)
    for name in ("birth", "death"):
        assert _one_each(twin, "patient", name) == 1.0
        assert twin[name].count("") == real[name].count("")
    for first, second in (("birth", "operation"), ("operation", "discharge"), ("discharge", "death")):
        assert not [1 for a, b in zip(twin[first], twin[second]) if a and b and read(a) > read(b)], (first, second)

    def middle(table: "dict[str, list[str]]") -> float:
        return _middle(_between({"patient": table["patient"], "operation": [
            datetime.date.fromordinal(read(cell) + (693594 if written is _serial else 0)).isoformat()
            for cell in table["operation"]]}, "operation"))

    # ...on 2,700 intervals one draw moves the median by a twentieth of itself; the tenth is held on more, above.
    assert abs(middle(twin) - middle(real)) <= 0.15 * middle(real)
    shapes = [{"".join("9" if mark.isdigit() else "A" if mark.isalpha() and written is _named_month else mark
                       for mark in cell) for cell in table["birth"]} for table in (real, twin)]
    assert shapes[1] <= shapes[0]


@pytest.mark.parametrize("stay", ["", "stay"])
def test_each_row_keeps_the_form_it_writes_a_shared_date_in(stay: str) -> None:
    """A patient's death (a stay's discharge) written `2020-03-01 14:20` on one row in twenty and
    `2020-03-01T14:20:00Z` on the others, whoever the patient: the twin's rows of a patient share the date and each keeps
    its own form, so a program that must read both forms on the real table meets both on the twin; where a date moves to
    other rows, as many rows are written in each form as before. Where each patient's rows write one form, as from two
    registers, one form a patient stands on the twin too.

    MUTANT: `inside_levels._in_several_forms` answering False -- a patient's rows are all written as its first row is."""
    r = random.Random(41)
    table = _stays(700, 41, clock=True) if stay else _operations(1500, 41, dying=0.4)
    name = "discharge" if stay else "death"
    clock = {cell: cell[10:] or f" {r.randrange(24):02d}:{r.randrange(60):02d}" for cell in dict.fromkeys(table[name]) if cell}

    def written(cell: str, short: bool) -> str:
        return "" if not cell else f"{cell[:10]} {clock[cell][1:6]}" if short else f"{cell[:10]}T{clock[cell][1:6]}:00Z"

    mixed = {**table, name: [written(cell, r.random() < 0.05) for cell in table[name]]}
    twin = _drawn(mixed, stay)
    assert ["T" in cell for cell in twin[name]] == ["T" in cell for cell in mixed[name]]
    assert _one_each({**twin, name: [cell[:16].replace("T", " ") for cell in twin[name]]}, stay or "patient", name) == 1.0
    assert sum(a == b != "" for a, b in zip(mixed[name], twin[name])) < 0.03 * len(twin[name])
    moved = _drawn(mixed, stay, others={name: mixed[name][7:] + mixed[name][:7]})
    assert _one_each({**moved, name: [cell[:16].replace("T", " ") for cell in moved[name]]}, stay or "patient", name) == 1.0
    assert [sum(len(cell) == size for cell in moved[name]) for size in (0, 16, 20)] == [
        sum(len(cell) == size for cell in mixed[name]) for size in (0, 16, 20)]
    alike = {**table, name: [written(cell, int(who[1:]) % 4 == 0) for who, cell in zip(table["patient"], table[name])]}
    zone = _zones(alike, stay)[1]
    assert zone is not None and "forms" not in zone
    assert _one_each(_drawn(alike, stay), stay or "patient", name) == 1.0


def test_births_before_1900() -> None:
    """A registry of operations of the years 1946 to 1950: births from 1868 on, one a patient, none after its operation.

    MUTANT: a birth clipped at 1900 in the patients' zone -- no birth stands before it."""
    real = _operations(700, 12, first_year=1946)
    twin = _drawn(real)
    assert _one_each(twin, "patient", "birth") == 1.0 and _broken(twin, "birth", "operation") == 0
    shares = [sum(cell < "1900" for cell in table["birth"]) / len(table["birth"]) for table in (real, twin)]
    assert shares[0] > 0.3 and abs(shares[1] - shares[0]) < 0.06, shares


def test_a_filler_in_a_date_column_is_no_date() -> None:
    """A death written `0001-01-01` for the living, a spelling the description counts as nothing: it stands on the same
    share of rows, on all of a patient's rows or none, and no date is drawn from it.

    MUTANT: `holes` not read by `patients_written` -- the filler is read as a date of the year 1, the living take a
    death and the filler disappears."""
    real = _operations(700, 13)
    real["death"] = [cell or "0001-01-01" for cell in real["death"]]
    twin = _drawn(real, holes=("0001-01-01",))
    assert twin["death"].count("0001-01-01") == real["death"].count("0001-01-01")
    assert _one_each(twin, "patient", "death") == 1.0
    assert [cell != "0001-01-01" for cell in twin["death"]] == [word == "Yes" for word in twin["died"]]
    assert min(cell for cell in twin["death"] if cell != "0001-01-01") > "2018"
