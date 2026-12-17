"""Gate file of lane FIXE1: long tables -- a person's number of rows, a test tied to its person, the time column.

STATDIAG-1 ranked the general causes of the conclusions twins of long tables lose (several rows a person: visits,
laboratory results, operations). Three rules of the inside record answer its first step, each proven here on
invented tables of known truth before any public table, each clause red on its named mutant:

* THE PERSON'S NUMBER OF ROWS IS A PARENT (`inside_relations.SIZES`): sicker persons hold more rows, so a person's
  own value is not drawn as if every row were a person; the counts the description publishes stand (over rows, or
  over persons where the patient layer publishes them so: `inside_relations.DEALT`).
* THE PERSONS' COLUMNS ARE FITTED FIRST (`inside_relations.PATIENTS_FIRST`): a row's column follows its person's
  facts even where they stand after it in the table.
* IN A KEYED LONG TABLE (`inside_keyed`): a test's person level follows the person's facts (an outcome, a unit) and
  the person's other tests (`FACTS`, `shared`), a slowly drifting test's series starts where its person stands
  (`STARTS`), its course runs over the table's own time column, not the row's place (`TIME_COLUMN`), and steps at
  its person's event (`EVENTS`); a level written once a person is dealt so (`ONCE`).

The record stays a model: coefficients, correlations and, for a label fact, level spellings the floor's persons hold;
no person, no row, no value of a number. Every table here is drawn by the standard library's `random` from a seed,
at run time; nothing is committed.
"""

from __future__ import annotations

import csv
import io
import json
import math
import pathlib
import random
import types

import pytest

from synthtwin import cli, inside, inside_keyed, inside_relations as R, inside_trajectories, installation, twinstore

# -- invented tables ----------------------------------------------------------------------------------------------


def _visits(persons: int, seed: int, most: int = 60) -> "dict[str, list[str]]":
    """A visit table: each person's severity (a number), death and insurance fixed; sicker persons hold more rows (at
    most ``most``); a visit's cost follows severity; the person's facts stand AFTER the visit's columns."""
    r = random.Random(f"fixe1-visits-{seed}")
    out: "dict[str, list[str]]" = {name: [] for name in ("pid", "cost", "severity", "died", "insured")}
    for k in range(persons):
        sev = r.gauss(0.0, 1.0)
        died = r.random() < 1.0 / (1.0 + math.exp(-(-2.0 + 1.2 * sev)))
        insured = r.random() < 0.7
        count = max(1, min(most, int(r.expovariate(1.0 / math.exp(1.6 + 0.6 * sev))) + 1))
        for _visit in range(count):
            cost = math.exp(4.0 + 0.5 * sev + r.gauss(0.0, 0.5))
            out["pid"] += [f"P{100000 + k}"]
            out["cost"] += [f"{cost:.2f}"]
            out["severity"] += [f"{40.0 + 10.0 * sev:.1f}"]
            out["died"] += ["Y" if died else "N"]
            out["insured"] += ["Y" if insured else "N"]
    return out


TESTS = ("AAA", "BBB", "CCC", "DDD")


def _labs(persons: int, seed: int) -> "dict[str, list[str]]":
    """A keyed laboratory table, written person by person in the order of its hours: each stay's unit and death are
    fixed; tests AAA and BBB move together within a stay; CCC follows death and the unit; DDD falls over the hours."""
    r = random.Random(f"fixe1-labs-{seed}")
    out: "dict[str, list[str]]" = {name: [] for name in ("stay", "unit", "died", "hours", "test", "result")}
    for k in range(persons):
        unit = r.choice(("north", "south", "east"))
        died = r.random() < 0.2
        common = r.gauss(0.0, 1.0)
        levels = {"AAA": common, "BBB": 0.8 * common + 0.6 * r.gauss(0.0, 1.0),
                  "CCC": 1.0 * died + 0.5 * (unit == "north") + 0.5 * r.gauss(0.0, 1.0), "DDD": r.gauss(0.0, 1.0)}
        hours = sorted(r.uniform(0.0, r.uniform(24.0, 240.0)) for _ in range(r.randint(8, 24)))
        for h in hours:
            test = r.choices(TESTS, (0.3, 0.3, 0.2, 0.2))[0]
            value = (12.0 - 0.02 * h + levels["DDD"] + r.gauss(0.0, 0.5)) if test == "DDD" else (
                20.0 + 4.0 * levels[test] + r.gauss(0.0, 1.0))
            out["stay"] += [f"S{200000 + k}"]
            out["unit"] += [unit]
            out["died"] += ["1" if died else "0"]
            out["hours"] += [f"{h:.2f}"]
            out["test"] += [test]
            out["result"] += [f"{value:.2f}"]
    return out


# -- measures ------------------------------------------------------------------------------------------------------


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


def _corr(first: "list[float]", second: "list[float]") -> float:
    mean_a, mean_b = sum(first) / len(first), sum(second) / len(second)
    sab = sum((a - mean_a) * (b - mean_b) for a, b in zip(first, second))
    saa = sum((a - mean_a) * (a - mean_a) for a in first)
    sbb = sum((b - mean_b) * (b - mean_b) for b in second)
    return sab / math.sqrt(saa * sbb) if saa > 0.0 and sbb > 0.0 else 0.0


def _spearman(first: "list[float]", second: "list[float]") -> float:
    return _corr(_ranks(first), _ranks(second))


def _persons(cells: "dict[str, list[str]]", person: str) -> "dict[str, list[int]]":
    out: "dict[str, list[int]]" = {}
    for row, key in enumerate(cells[person]):
        out.setdefault(key, []).append(row)
    return out


def _sizes_and(cells: "dict[str, list[str]]", name: str) -> "tuple[list[float], list[float]]":
    """Each person's number of rows and its first row's value of a column."""
    by = _persons(cells, "pid")
    return [float(len(rows)) for rows in by.values()], [float(cells[name][rows[0]]) for rows in by.values()]


# -- the relations zone, fitted and drawn ------------------------------------------------------------------------------

KINDS = {"cost": R.NUMBER, "severity": R.NUMBER, "died": R.LABEL, "insured": R.LABEL}


def _zone(columns: "dict[str, list[str]]", fixed: "tuple[str, ...]" = ()) -> "dict[str, object]":
    names = list(columns)
    rows = len(columns["pid"])
    persons = R.persons_of(columns["pid"])
    sample = R.sample_rows(rows, persons=persons)
    encoded = []
    for place, name in enumerate(names):
        kind = KINDS.get(name, "")
        spellings = tuple(sorted(set(columns[name]))) if kind == R.LABEL else ()
        spec = R.ColumnSpec(name, place, kind, 0, spellings, "" if kind else R.NAMES_THE_PERSON, fixed=name in fixed)
        found = R.encode(spec, columns[name], sample, persons)
        if found is not None:
            encoded.append(found)
    return R.fit_zone(encoded, len(sample), rows, [persons.person[row] for row in sample], "pid")


def _stand_in(real: "dict[str, list[str]]", seed: int, once: "tuple[str, ...]" = (),
              rows_once: "tuple[str, ...]" = ()) -> "dict[str, list[str]]":
    """A stand-in for the description's twin: the real persons renamed (so their numbers of rows hold the census),
    every column's cells dealt over the rows at random -- each count over rows the published one, no relation between
    columns or to a person's number of rows -- but the columns ``once`` names, dealt whole persons at a time (the
    patient layer's twin, which publishes them over the persons): each count over persons the real one; and a yes/no
    ``rows_once`` names held one value a person on persons taken at random until its rows reach the real count of
    its 'Y' rows (a layer's twin of a column it publishes over rows)."""
    r = random.Random(f"fixe1-stand-{seed}")
    cells = {name: list(values) for name, values in real.items()}
    cells["pid"] = ["T" + key[1:] for key in real["pid"]]
    for name in cells:
        if name != "pid" and name not in once and name not in rows_once:
            r.shuffle(cells[name])
    by = _persons(real, "pid")
    keys = list(by)
    donors = keys[:]
    r.shuffle(donors)
    for name in once:
        for key, donor in zip(keys, donors):
            for row in by[key]:
                cells[name][row] = real[name][by[donor][0]]
    for name in rows_once:
        wanted = real[name].count("Y")
        for key in donors:
            value = "Y" if wanted > 0 else "N"
            wanted -= len(by[key]) if value == "Y" else 0
            for row in by[key]:
                cells[name][row] = value
    return cells


def _drawn(zone: "dict[str, object]", stand: "dict[str, list[str]]", seed: int = 7) -> "dict[str, list[str]]":
    profile = types.SimpleNamespace(n_rows=len(stand["pid"]), columns=[types.SimpleNamespace(name=name)
                                                                       for name in stand])
    zone = dict(zone)
    zone["rows"] = len(stand["pid"])
    held = {name: twinstore.held_column(cells) for name, cells in stand.items()}
    drawn = {name: twinstore.column_cells(column)
             for name, column in R.draw_columns(zone, profile, held, seed).items()}  # type: ignore[arg-type]
    return {**stand, **drawn}


@pytest.fixture(scope="module")
def visits() -> "tuple[dict[str, list[str]], dict[str, object], dict[str, list[str]], dict[str, list[str]]]":
    real = _visits(1200, 1)
    zone = _zone(real)
    stand = _stand_in(real, 2)
    return real, zone, stand, _drawn(zone, stand)


def test_a_persons_value_follows_its_number_of_rows(visits) -> None:  # type: ignore[no-untyped-def]
    """Sicker persons hold more rows: the twin's persons' mean severity is the real persons' (not the rows'), its rows'
    mean stays the stand-in's (the published one), and the number of rows goes with severity as in the real table.

    MUTANT: `R.SIZES` off -- no size parent; the persons' mean is the rows' and the tie is gone."""
    real, zone, stand, twin = visits
    assert R.reads_sizes(zone) and R.SIZES_KEY in zone
    sizes, severity = _sizes_and(real, "severity")
    twin_sizes, twin_severity = _sizes_and(twin, "severity")
    real_persons = sum(severity) / len(severity)
    real_rows = sum(float(cell) for cell in real["severity"]) / len(real["severity"])
    assert real_rows - real_persons > 3.0, (real_rows, real_persons)
    twin_persons = sum(twin_severity) / len(twin_severity)
    assert abs(twin_persons - real_persons) < 1.5, (twin_persons, real_persons, real_rows)
    stand_rows = sum(float(cell) for cell in stand["severity"]) / len(stand["severity"])
    twin_rows = sum(float(cell) for cell in twin["severity"]) / len(twin["severity"])
    assert abs(twin_rows - stand_rows) < 1.0, (twin_rows, stand_rows)
    assert _spearman(twin_sizes, twin_severity) > 0.6 * _spearman(sizes, severity), (
        _spearman(twin_sizes, twin_severity), _spearman(sizes, severity))


def test_a_row_s_column_follows_its_persons_facts_written_after_it(visits) -> None:  # type: ignore[no-untyped-def]
    """The cost of a visit follows its person's severity, which stands after it in the table.

    MUTANT: `R.PATIENTS_FIRST` off -- the table's order; the cost is fitted before severity and the tie is gone."""
    real, zone, _stand, twin = visits
    names = R.modelled_names(zone)
    assert names.index("severity") < names.index("cost")
    real_tie = _spearman([float(cell) for cell in real["cost"]], [float(cell) for cell in real["severity"]])
    twin_tie = _spearman([float(cell) for cell in twin["cost"]], [float(cell) for cell in twin["severity"]])
    assert real_tie > 0.5 and twin_tie > 0.8 * real_tie, (twin_tie, real_tie)


def test_the_size_parent_is_offered_only_where_persons_repeat_and_never_as_a_column() -> None:
    """A table of one row a person holds no size frame (its zone the same keys as before), and a table holding a
    column of the size parent's own name is offered none."""
    one = {name: values[:600] for name, values in _visits(600, 3).items()}
    one["pid"] = [f"Q{row}" for row in range(600)]
    assert R.SIZES_KEY not in _zone(one)
    named = _visits(400, 4)
    named[R.SIZES_NAME] = [f"{row % 7}" for row in range(len(named["pid"]))]
    KINDS[R.SIZES_NAME] = R.NUMBER
    try:
        zone = _zone(named)
    finally:
        del KINDS[R.SIZES_NAME]
    assert R.SIZES_KEY not in zone


def _dead_to_alive_rows(cells: "dict[str, list[str]]") -> float:
    """The dead persons' mean number of rows over the living's."""
    by = _persons(cells, "pid")
    dead = [len(rows) for rows in by.values() if cells["died"][rows[0]] == "Y"]
    alive = [len(rows) for rows in by.values() if cells["died"][rows[0]] == "N"]
    return (sum(dead) / len(dead)) / (sum(alive) / len(alive))


def _persons_holding(cells: "dict[str, list[str]]", name: str, value: str) -> int:
    return sum(1 for rows in _persons(cells, "pid").values() if cells[name][rows[0]] == value)


@pytest.mark.parametrize("over_persons", [True, False])
def test_the_counts_the_description_publishes_stand_person_by_person(over_persons: bool) -> None:
    """With the size parent read, a label the description's twin holds one value a person keeps the counts the
    description publishes -- over its persons where the patient layer publishes it so (`R.DEALT_PERSONS`: the
    stand-in's count of persons a level, exactly), else over its rows (the stand-in's count of rows a level, as
    nearly as whole persons allow) -- and its tie to the persons' numbers of rows stands either way.

    MUTANTS: the persons' count settled number of rows by number of rows as before (`dealt-ignored`), and a label
    published over rows settled so too (`dealt-rows-ignored`) -- the tie of death to the number of rows is cut."""
    real = _visits(1200, 5)
    zone = _zone(real, fixed=("died",) if over_persons else ())
    by_name = {entry["name"]: entry for entry in zone["columns"]}  # type: ignore[union-attr, index]
    assert by_name["died"].get(R.DEALT) == (R.DEALT_PERSONS if over_persons else None)  # type: ignore[union-attr]
    assert R.DEALT not in by_name["insured"]  # type: ignore[operator]
    stand = _stand_in(real, 6, once=("died",)) if over_persons else _stand_in(real, 6, rows_once=("died",))
    twin = _drawn(zone, stand)
    largest = max(len(rows) for rows in _persons(stand, "pid").values())
    if over_persons:
        assert _persons_holding(twin, "died", "Y") == _persons_holding(stand, "died", "Y")
    else:
        assert abs(twin["died"].count("Y") - stand["died"].count("Y")) <= largest
    assert abs(twin["insured"].count("Y") - stand["insured"].count("Y")) <= largest
    real_ratio, twin_ratio = _dead_to_alive_rows(real), _dead_to_alive_rows(twin)
    assert real_ratio > 1.4 and twin_ratio > 1.0 + 0.5 * (real_ratio - 1.0), (twin_ratio, real_ratio)


def test_the_persons_rows_set_to_the_census_first_move_no_row_after() -> None:
    """`inside_trajectories.recut_in_place` sets each person's rows to the zone's census where they stand (the person's
    key and fixed cells written on the rows it takes), after which the zone's own step finds every patient at its
    census and moves no row."""
    census = [3, 3, 4, 6, 8]
    zone = {key: None for key in inside_trajectories._ZONE_KEYS}
    zone.update({"version": inside_trajectories.ZONE_VERSION, "person": "pid", "numbers": [], "binaries": [],
                 "census": {"counts": [[3, 2], [4, 1], [6, 1], [8, 1]]}, "order": {"anchor": None, "dates": []},
                 "position": {"column": None, "from_one": False}, "fixed": ["arm"]})
    people = [f"K{k}" for k in (0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 2, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 4)]
    arms = [f"A{key[1]}" for key in people]
    cells = {"pid": list(people), "arm": list(arms)}
    assert inside_trajectories.recut_in_place(zone, cells)
    sizes = sorted(cells["pid"].count(f"K{k}") for k in range(5))
    assert sizes == census
    for key, arm in zip(cells["pid"], cells["arm"]):
        assert arm == f"A{key[1]}"
    patient, members = inside_trajectories._patients_of(cells["pid"])
    assert inside_trajectories._recut(zone, dict(cells), members, "pid", ["arm"]) == (members, None)


# -- the keyed zone ----------------------------------------------------------------------------------------------------


def _keyed_stand_in(table: "dict[str, list[str]]", seed: int) -> "dict[str, list[str]]":
    """A stand-in for the description's twin of the laboratory table: the stays renamed; each test's results permuted
    over the test's rows (apart from their stays); each stay's hours drawn again and written in a shuffled order
    (the relations zone's draw, apart from the row's place)."""
    r = random.Random(f"fixe1-keyed-stand-{seed}")
    cells = {name: list(values) for name, values in table.items()}
    cells["stay"] = ["T" + key[1:] for key in table["stay"]]
    for test in TESTS:
        rows = [row for row in range(len(table["test"])) if table["test"][row] == test]
        values = [table["result"][row] for row in rows]
        r.shuffle(values)
        for row, value in zip(rows, values):
            cells["result"][row] = value
    for rows in _persons(cells, "stay").values():
        hours = [f"{r.uniform(0.0, 200.0):.2f}" for _row in rows]
        for row, hour in zip(rows, hours):
            cells["hours"][row] = hour
    return cells


@pytest.fixture(scope="module")
def labs() -> "tuple[dict[str, list[str]], dict[str, object], dict[str, list[str]], dict[str, list[str]]]":
    table = _labs(1200, 1)
    zone = inside_keyed.build_zone(table, "stay", (), (), {}, {}, {"result": "test"})
    assert zone is not None
    stand = _keyed_stand_in(table, 2)
    cells = {name: list(values) for name, values in stand.items()}
    cells.update(inside_keyed.persons_and_labels(zone, cells, 0, None))
    cells.update(inside_keyed.numbers_and_rules(zone, cells, 0))
    return table, zone, stand, cells


def _stay_means(cells: "dict[str, list[str]]", test: str) -> "dict[str, float]":
    sums: "dict[str, list[float]]" = {}
    for row in range(len(cells["test"])):
        if cells["test"][row] == test:
            sums.setdefault(cells["stay"][row], []).append(float(cells["result"][row]))
    return {key: sum(values) / len(values) for key, values in sums.items()}


def _stay_fact(cells: "dict[str, list[str]]", name: str) -> "dict[str, str]":
    return {key: cells[name][rows[0]] for key, rows in _persons(cells, "stay").items()}


def test_two_tests_of_a_stay_move_together(labs) -> None:  # type: ignore[no-untyped-def]
    """Tests AAA and BBB of one stay move together (stay means) on the twin as in the real table.

    MUTANT: `inside_keyed.SHARED_MOST` 0 -- no levels drawn together; each test's stay level drawn on its own."""
    table, zone, _stand, twin = labs
    assert "shared" in zone

    def tie(cells: "dict[str, list[str]]") -> float:
        first, second = _stay_means(cells, "AAA"), _stay_means(cells, "BBB")
        both = sorted(set(first) & set(second))
        return _spearman([first[key] for key in both], [second[key] for key in both])

    assert tie(table) > 0.6 and tie(twin) > 0.75 * tie(table), (tie(twin), tie(table))


def test_a_test_follows_its_stays_outcome_and_unit(labs) -> None:  # type: ignore[no-untyped-def]
    """Test CCC's stay level follows the stay's death and its unit on the twin as in the real table.

    MUTANT: `inside_keyed.FACTS` off -- no fact read; CCC's level is the stay's alone."""
    table, zone, _stand, twin = labs
    assert "facts" in zone

    def gaps(cells: "dict[str, list[str]]") -> "tuple[float, float]":
        means = _stay_means(cells, "CCC")
        died, unit = _stay_fact(cells, "died"), _stay_fact(cells, "unit")
        dead = [means[key] for key in means if died[key] == "1"]
        alive = [means[key] for key in means if died[key] == "0"]
        north = [means[key] for key in means if unit[key] == "north"]
        other = [means[key] for key in means if unit[key] != "north"]
        return (sum(dead) / len(dead) - sum(alive) / len(alive), sum(north) / len(north) - sum(other) / len(other))

    real_death, real_unit = gaps(table)
    twin_death, twin_unit = gaps(twin)
    assert real_death > 2.0 and twin_death > 0.6 * real_death, (twin_death, real_death)
    assert real_unit > 1.0 and twin_unit > 0.5 * real_unit, (twin_unit, real_unit)


def test_a_tests_course_runs_over_the_time_column(labs) -> None:  # type: ignore[no-untyped-def]
    """Test DDD falls over the hours within a stay on the twin, read on the twin's own hours, which the stand-in wrote
    apart from the rows' order: the axis is the table's own time column, never the row's place.

    MUTANT: `inside_keyed.TIME_COLUMN` off -- the row's place is the axis; the fall over the hours is gone."""
    table, zone, _stand, twin = labs
    assert zone["axis"] == inside_keyed.AXIS_NUMBER and zone["anchor"] == "hours"
    assert "hours" not in zone["content"]  # type: ignore[operator]

    def slope(cells: "dict[str, list[str]]") -> float:
        by: "dict[str, list[tuple[float, float]]]" = {}
        for row in range(len(cells["test"])):
            if cells["test"][row] == "DDD":
                by.setdefault(cells["stay"][row], []).append((float(cells["hours"][row]), float(cells["result"][row])))
        sxy = sxx = 0.0
        for pairs in by.values():
            mean_t = sum(t for t, _v in pairs) / len(pairs)
            mean_v = sum(v for _t, v in pairs) / len(pairs)
            sxy += sum((t - mean_t) * (v - mean_v) for t, v in pairs)
            sxx += sum((t - mean_t) * (t - mean_t) for t, _v in pairs)
        return sxy / sxx

    assert slope(table) < -0.015 and slope(twin) < 0.5 * slope(table), (slope(twin), slope(table))


def test_the_keyed_zone_stays_a_model_of_facts(labs) -> None:  # type: ignore[no-untyped-def]
    """The zone names no stay, no hour and no result; a label fact's levels are spellings the floor's persons hold."""
    table, zone, _stand, _twin = labs
    text = json.dumps(zone)
    for key in set(table["stay"]):
        assert f'"{key}"' not in text
    held = _stay_fact(table, "unit")
    for spec in zone["facts"]:  # type: ignore[union-attr]
        if spec["kind"] == "label":
            for level in spec["levels"]:
                if spec["name"] == "unit":
                    assert sum(1 for value in held.values() if value == level) >= inside_keyed.FACT_PERSONS_LEAST
    for value in set(table["hours"]) | set(table["result"]):
        assert f'"{value}"' not in text


def test_the_same_seed_gives_the_same_cells_and_another_seed_others(labs) -> None:  # type: ignore[no-untyped-def]
    _table, zone, stand, twin = labs
    cells = {name: list(values) for name, values in stand.items()}
    cells.update(inside_keyed.persons_and_labels(zone, cells, 0, None))
    cells.update(inside_keyed.numbers_and_rules(zone, cells, 0))
    assert cells["result"] == twin["result"]
    other = {name: list(values) for name, values in stand.items()}
    other.update(inside_keyed.persons_and_labels(zone, other, 1, None))
    other.update(inside_keyed.numbers_and_rules(zone, other, 1))
    assert other["result"] != twin["result"]


def _operations(stays: int, seed: int) -> "dict[str, list[str]]":
    """A keyed table timed by its own hours, each stay's operation written once a stay on the same scale (`op_at`),
    each stay's results drawn from twelve hours before its operation to a day after: test HHH falls by two units from
    the operation on; tests KKK and LLL do not move. Three more columns one value a stay stand before it, inside most
    stays' spans of hours, each no event by one rule alone: `base` follows the operation but all at one point of the
    hours (`EVENT_SPREAD_LEAST`); `score` spreads and splits the rows but moves apart from the stay's own times
    (`EVENT_TRACKS_LEAST`); `early` follows the stay's own times but leaves only its first row before it
    (`EVENT_SIDE_LEAST`)."""
    r = random.Random(f"fixe1-operations-{seed}")
    names = ("stay", "base", "score", "early", "op_at", "hours", "test", "result")
    out: "dict[str, list[str]]" = {name: [] for name in names}
    for k in range(stays):
        op_at = r.uniform(10.0, 40.0)
        base = f"{20.0 + 0.0001 * op_at:.5f}"
        score = f"{r.uniform(15.0, 35.0):.2f}"
        level = r.gauss(0.0, 1.0)
        hours = sorted(max(0.0, op_at + r.uniform(-12.0, 24.0)) for _ in range(r.randint(6, 16)))
        early = f"{hours[0] + 0.01:.2f}"
        for h in hours:
            test = r.choice(("HHH", "KKK", "LLL"))
            value = (12.0 if test != "LLL" else 140.0) + level - (2.0 if test == "HHH" and h >= op_at else 0.0) + (
                r.gauss(0.0, 0.6))
            row = {"stay": f"S{400000 + k}", "base": base, "score": score, "early": early, "op_at": f"{op_at:.2f}",
                   "hours": f"{h:.2f}", "test": test, "result": f"{value:.2f}"}
            for name in names:
                out[name] += [row[name]]
    return out


def _step_across(cells: "dict[str, list[str]]", test: str) -> float:
    """The mean of a test's results at or after its stay's operation less the mean before, over the rows."""
    after = [float(cells["result"][row]) for row in range(len(cells["test"]))
             if cells["test"][row] == test and float(cells["hours"][row]) >= float(cells["op_at"][row])]
    before = [float(cells["result"][row]) for row in range(len(cells["test"]))
              if cells["test"][row] == test and float(cells["hours"][row]) < float(cells["op_at"][row])]
    return sum(after) / len(after) - sum(before) / len(before)


def test_a_tests_course_steps_at_its_persons_event() -> None:
    """A stay's operation, written on the hours' own scale inside each stay's span, is the stays' event: test HHH's
    results fall across it on the twin as in the real table -- read on the twin's own hours and operations, which the
    stand-in wrote apart from the results -- and test KKK's do not; a column all at one point of the hours is no event.

    MUTANTS: `inside_keyed.EVENTS` off -- no step; HHH's fall across the operation is gone (a trend over the hours
    alone draws it as a slow drift); `EVENT_SPREAD_LEAST`, `EVENT_SIDE_LEAST` or `EVENT_TRACKS_LEAST` nought -- `base`,
    `early` or `score` read as an event."""
    table = _operations(1200, 1)
    zone = inside_keyed.build_zone(table, "stay", (), (), {}, {}, {"result": "test"})
    assert zone is not None and zone["axis"] == inside_keyed.AXIS_NUMBER and zone.get("events") == ["op_at"]
    r = random.Random("fixe1-operations-stand")
    stand = {name: list(values) for name, values in table.items()}
    for test in ("HHH", "KKK", "LLL"):
        rows = [row for row in range(len(table["test"])) if table["test"][row] == test]
        values = [table["result"][row] for row in rows]
        r.shuffle(values)
        for row, value in zip(rows, values):
            stand["result"][row] = value
    for rows in _persons(stand, "stay").values():
        for row in rows:
            stand["hours"][row] = f"{r.uniform(0.0, 60.0):.2f}"
    cells = {name: list(values) for name, values in stand.items()}
    cells.update(inside_keyed.persons_and_labels(zone, cells, 0, None))
    cells.update(inside_keyed.numbers_and_rules(zone, cells, 0))
    real_step, twin_step = _step_across(table, "HHH"), _step_across(cells, "HHH")
    assert real_step < -1.5 and twin_step < 0.7 * real_step, (twin_step, real_step)
    assert abs(_step_across(cells, "KKK")) < 0.5, _step_across(cells, "KKK")


def _descriptors(stays: int, seed: int) -> "dict[str, list[str]]":
    """A keyed table whose stays each write one TAG row (a descriptor, 0 or 1) at their first hour, then many readings."""
    r = random.Random(f"fixe1-once-{seed}")
    out: "dict[str, list[str]]" = {name: [] for name in ("stay", "hours", "test", "result")}
    for k in range(stays):
        out["stay"] += [f"S{300000 + k}"]
        out["hours"] += ["0.00"]
        out["test"] += ["TAG"]
        out["result"] += ["1" if r.random() < 0.55 else "0"]
        for h in sorted(r.uniform(0.0, 48.0) for _ in range(r.randint(4, 14))):
            test = r.choice(("HR", "TEMP"))
            out["stay"] += [f"S{300000 + k}"]
            out["hours"] += [f"{h:.2f}"]
            out["test"] += [test]
            out["result"] += [f"{(80.0 if test == 'HR' else 37.0) + r.gauss(0.0, 3.0):.1f}"]
    return out


def test_a_level_one_row_a_person_is_dealt_one_row_a_person() -> None:
    """A descriptor every stay writes once (TAG) is named so in the zone, and the twin's key -- its spellings dealt over
    the rows apart from the stays, as the description's twin deals them -- holds one TAG row a stay again, every key
    spelling keeping its count and every TAG row its result (the result moves with its key).

    MUTANT: `inside_keyed.ONCE` off -- the twin's TAG rows stay where the stand-in dealt them (none on a third of
    the stays, two or more on a quarter)."""
    table = _descriptors(800, 1)
    zone = inside_keyed.build_zone(table, "stay", (), (), {}, {}, {"result": "test"})
    assert zone is not None
    once = [entry["level"] for entry in zone["levels"] if entry.get("once")]  # type: ignore[union-attr]
    assert once == ["TAG"]
    r = random.Random("fixe1-once-stand")
    stand = {name: list(values) for name, values in table.items()}
    order = list(range(len(table["test"])))
    r.shuffle(order)
    stand["test"] = [table["test"][row] for row in order]
    stand["result"] = [table["result"][row] for row in order]
    cells = {name: list(values) for name, values in stand.items()}
    cells.update(inside_keyed.persons_and_labels(zone, cells, 0, None))
    for spelling in ("TAG", "HR", "TEMP"):
        assert cells["test"].count(spelling) == stand["test"].count(spelling)
    held = [sum(1 for row in rows if cells["test"][row] == "TAG") for rows in _persons(cells, "stay").values()]
    assert held.count(1) >= 0.97 * len(held), (held.count(0), held.count(1), len(held))
    tags = sorted(cells["result"][row] for row in range(len(cells["test"])) if cells["test"][row] == "TAG")
    assert tags == sorted(stand["result"][row] for row in range(len(stand["test"])) if stand["test"][row] == "TAG")


DRIFTING = ("XXX", "YYY", "ZZZ")


def _drifting(stays: int, seed: int, steady: bool) -> "dict[str, list[str]]":
    """A keyed table whose test XXX drifts slowly over a stay -- a lag of 0.95 from one reading to the next, no level
    of the stay's own -- its series STARTING where the stay's death and test YYY set it (XXX's start correlated 0.81
    with YYY's own part, each 0.45 with death); YYY drifts the same way, or (``steady``) holds a steady level of the
    stay with readings scattered about it; ZZZ drifts on its own. A drifting test's stays' differences stand in its
    series, none in a level (STATDIAG-1's BUN of the public intensive-care table, beside a creatinine of the stay's
    own level)."""
    r = random.Random(f"fixe1-drifting-{seed}-{steady}")
    out: "dict[str, list[str]]" = {name: [] for name in ("stay", "died", "hours", "test", "result")}
    lag = 0.95
    step = math.sqrt(1.0 - lag * lag)
    scale = {"XXX": (30.0, 6.0), "YYY": (2.0, 0.5), "ZZZ": (100.0, 10.0)}
    for k in range(stays):
        died = r.random() < 0.25
        common = 0.5 * ((1.0 if died else 0.0) - 0.25) / math.sqrt(0.1875) + math.sqrt(0.75) * r.gauss(0.0, 1.0)
        state = {test: 0.9 * common + math.sqrt(0.19) * r.gauss(0.0, 1.0) for test in DRIFTING[:2]}
        state["ZZZ"] = r.gauss(0.0, 1.0)
        level = state["YYY"]
        begun = {test: False for test in DRIFTING}
        for h in sorted(r.uniform(0.0, r.uniform(48.0, 240.0)) for _ in range(r.randint(10, 24))):
            test = r.choices(DRIFTING, (0.4, 0.4, 0.2))[0]
            if steady and test == "YYY":
                state[test] = 0.8 * level + 0.6 * r.gauss(0.0, 1.0)
            elif begun[test]:
                state[test] = lag * state[test] + step * r.gauss(0.0, 1.0)
            begun[test] = True
            out["stay"] += [f"S{400000 + k}"]
            out["died"] += ["1" if died else "0"]
            out["hours"] += [f"{h:.2f}"]
            out["test"] += [test]
            out["result"] += [f"{scale[test][0] + scale[test][1] * state[test]:.2f}"]
    return out


@pytest.mark.parametrize("steady", [False, True])
def test_a_drifting_test_starts_where_its_stay_stands(steady: bool) -> None:
    """A test that drifts slowly over a stay, the stays' differences all in its series and none in a level, beside a
    test that drifts too or holds a steady level: the twin's stay means of the two move together, and each test's
    follow the stay's death, as the real table's do.

    MUTANT: `inside_keyed.STARTS` off -- the lag-one series alone holds the stays' differences, the level almost no
    share: no level drawn together reaches the series (the stay means' tie 0.14 for 0.68 real, both drifting).
    MUTANT: the twin reads no `start` (`_latents`) -- a drifting test's death moves only what its level holds.
    MUTANT: no second draw (`_together`'s `begun` False) -- each start drawn apart from the other tests.
    MUTANT: no split (`_split` returns its draws unturned) -- the joined draw reaches the level alone, and a drifting
    test's start none of the steady test's level."""
    table = _drifting(1200, 1, steady)
    zone = inside_keyed.build_zone(table, "stay", (), (), {}, {}, {"result": "test"})
    assert zone is not None and "facts" in zone
    r = random.Random("fixe1-drifting-stand")
    stand = {name: list(values) for name, values in table.items()}
    stand["stay"] = ["T" + key[1:] for key in table["stay"]]
    for test in DRIFTING:
        rows = [row for row in range(len(table["test"])) if table["test"][row] == test]
        values = [table["result"][row] for row in rows]
        r.shuffle(values)
        for row, value in zip(rows, values):
            stand["result"][row] = value
    cells = {name: list(values) for name, values in stand.items()}
    cells.update(inside_keyed.persons_and_labels(zone, cells, 0, None))
    cells.update(inside_keyed.numbers_and_rules(zone, cells, 0))

    def tie(cells: "dict[str, list[str]]") -> float:
        first, second = _stay_means(cells, "XXX"), _stay_means(cells, "YYY")
        both = sorted(set(first) & set(second))
        return _spearman([first[key] for key in both], [second[key] for key in both])

    def death_gap(cells: "dict[str, list[str]]", test: str) -> float:
        means = _stay_means(cells, test)
        died = _stay_fact(cells, "died")
        dead = [means[key] for key in means if died[key] == "1"]
        alive = [means[key] for key in means if died[key] == "0"]
        return (sum(dead) / len(dead) - sum(alive) / len(alive)) / (6.0 if test == "XXX" else 0.5)

    assert tie(table) > 0.5 and tie(cells) > 0.7 * tie(table), (tie(cells), tie(table))
    for test in ("XXX", "YYY"):
        real, twin = death_gap(table, test), death_gap(cells, test)
        assert real > 0.5 and twin > 0.6 * real, (test, twin, real)


@pytest.mark.parametrize("cell, minutes", [("00:00", 0.0), ("47:30", 2850.0), ("1:05:30", 65.5), ("-0:30", -30.0),
                                           ("12.5", 12.5), ("", None), ("7:5", None), ("a:30", None), ("10:61", None)])
def test_a_time_cell_is_read_as_a_number_or_an_elapsed_clock(cell: str, minutes: "float | None") -> None:
    assert inside_keyed.time_value(cell) == minutes


# -- through the commands at the table floor ---------------------------------------------------------------------------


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


def _twin_through_the_commands(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, columns: "dict[str, list[str]]",
                               stem: str) -> "dict[str, list[str]]":
    table = tmp_path / f"{stem}.csv"
    _written(columns, table)
    monkeypatch.setattr(cli, "_INSIDE_RECORD_SHIPPED", True)
    monkeypatch.setattr(inside, "default_places", lambda: _places(tmp_path))
    out = tmp_path / "out"
    out.mkdir()
    # ...the person TYPED (landing 40l): lane FIXD1 took out the reading that named the person by its column's name
    # with nobody at the keyboard (the owner's ruling of 2026-12-14), so the patient is named as a person names it.
    code = cli.main(["twin", f"{table}", "--out-dir", f"{out}", "--seed", "0", "--person", "pid"],
                    small_tables_refused=True)
    assert code in (0, 3), code
    rows = list(csv.DictReader(io.StringIO((out / f"{stem}-twin.csv").read_text(encoding="utf-8"))))
    return {name: [row[name] for row in rows] for name in columns}


def test_a_visit_table_through_the_commands(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """`synthtwin twin` on a visit table at the floor (the person typed with `--person`): the twin's persons'
    mean severity is the real persons', its rows' mean the real rows' (the description publishes the column over its
    rows), and the number of visits goes with severity.

    MUTANTS: `R.SIZES` off -- the persons' mean is the rows' and the tie is gone; the persons' rows set to the census
    after the draw again (`generation._persons_recut_first` not called) -- the patient layer's twin stretches the
    sickest persons' rows after their values are drawn and the rows' mean moves off the published one; the bands
    zone's joined values matched across the whole column (release 40m1's rule, `inside_text._band_gap` unread) --
    the severity, banded in people, has its middle values written onto band values free only in its lower tail, and
    the persons' mean falls 2.9 below the real one (release 40m2's CI, run 49849945701: 37.04 against 39.98)."""
    real = _visits(3300, 11)
    assert len(real["pid"]) >= 20000
    moved: "list[bool]" = []
    # ...the moves watched where both re-cuts read them (landing 40l): the generate step's re-cut reads its moves
    # through `_moves` alone since the outside review of release 40l, item 12 (one column's text at a time), and the
    # zone's own step through `_recut`, which reads them there too.
    recut = inside_trajectories._moves

    def watched(*arguments: object) -> object:
        cut = recut(*arguments)  # type: ignore[arg-type]
        moved.append(cut is None or bool(cut))
        return cut

    monkeypatch.setattr(inside_trajectories, "_moves", watched)
    twin = _twin_through_the_commands(tmp_path, monkeypatch, real, "visits")
    # ...the persons' rows were set to the census before the draw (the first re-cut, which moves rows), so the zone's
    # own step after the generate step moved none.
    assert len(moved) >= 2 and moved[0] and not any(moved[1:]), moved
    sizes, severity = _sizes_and(real, "severity")
    twin_sizes, twin_severity = _sizes_and(twin, "severity")
    real_persons = sum(severity) / len(severity)
    twin_persons = sum(twin_severity) / len(twin_severity)
    assert abs(twin_persons - real_persons) < 1.5, (twin_persons, real_persons)
    real_rows = sum(float(cell) for cell in real["severity"]) / len(real["severity"])
    twin_rows = sum(float(cell) for cell in twin["severity"]) / len(twin["severity"])
    assert abs(twin_rows - real_rows) < 0.3, (twin_rows, real_rows)
    assert _spearman(twin_sizes, twin_severity) > 0.6 * _spearman(sizes, severity), (
        _spearman(twin_sizes, twin_severity), _spearman(sizes, severity))


def _sized_labs(stays: int, seed: int) -> "dict[str, list[str]]":
    """A keyed laboratory table whose sicker stays hold many more rows (from 6 to a few hundred): each stay's severity
    (a number) fixed, its tests' results apart from it."""
    r = random.Random(f"fixe1-sized-labs-{seed}")
    out: "dict[str, list[str]]" = {name: [] for name in ("pid", "severity", "hours", "test", "result")}
    for k in range(stays):
        sev = r.gauss(0.0, 1.0)
        count = 6 + min(300, int(r.expovariate(1.0 / math.exp(2.2 + 0.8 * sev))))
        for h in sorted(r.uniform(0.0, 200.0) for _ in range(count)):
            test = r.choice(("AAA", "BBB", "CCC"))
            out["pid"] += [f"P{500000 + k}"]
            out["severity"] += [f"{50.0 + 10.0 * sev:.1f}"]
            out["hours"] += [f"{h:.2f}"]
            out["test"] += [test]
            scale = {"AAA": 20.0, "BBB": 140.0, "CCC": 2.0}[test]
            out["result"] += [f"{scale * (1.0 + 0.1 * r.gauss(0.0, 1.0)):.2f}"]
    return out


def test_a_keyed_table_s_persons_hold_their_census_of_rows(tmp_path: pathlib.Path,
                                                          monkeypatch: pytest.MonkeyPatch) -> None:
    """`synthtwin twin` on a keyed table the patient layer leaves alone, whose sicker stays hold many more rows: the
    twin's stays hold the real census of rows a stay (the relations zone keeps it, counts only, and the generate step
    sets the stays' rows to it before the draw), so a stay's severity follows its number of rows and the stays' mean
    severity is the real stays', not the rows'.

    MUTANT: the census not kept (`inside_relations.CENSUS_KEY` never written) -- the twin's stays hold the
    description's banded census and the stays' mean severity stays near the rows'."""
    real = _sized_labs(1100, 13)
    assert len(real["pid"]) >= 20000
    twin = _twin_through_the_commands(tmp_path, monkeypatch, real, "sized")
    records = sorted(_places(tmp_path).private.glob(f"*{inside.SUFFIX}"))
    zones = inside.load_record(records[0])["zones"]
    assert "keyed" in zones and "trajectories" not in zones and R.CENSUS_KEY in zones["relations"]
    real_sizes = sorted(len(rows) for rows in _persons(real, "pid").values())
    twin_sizes = sorted(len(rows) for rows in _persons(twin, "pid").values())
    assert twin_sizes == real_sizes
    sizes, severity = _sizes_and(real, "severity")
    twin_sizes_of, twin_severity = _sizes_and(twin, "severity")
    real_persons = sum(severity) / len(severity)
    real_rows = sum(float(cell) for cell in real["severity"]) / len(real["severity"])
    twin_persons = sum(twin_severity) / len(twin_severity)
    assert real_rows - real_persons > 4.0, (real_rows, real_persons)
    assert abs(twin_persons - real_persons) < 1.5, (twin_persons, real_persons, real_rows)
    assert _spearman(twin_sizes_of, twin_severity) > 0.7 * _spearman(sizes, severity)


def test_a_laboratory_table_through_the_commands(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """`synthtwin twin` on the keyed laboratory table at the floor (the stay typed with `--person`): two tests of
    a stay move together, one follows the stay's death, and the falling test falls over the twin's own hours.

    MUTANT: `inside_keyed.FACTS` off -- neither tie stands."""
    real = _labs(1400, 12)
    real["pid"] = real.pop("stay")
    assert len(real["pid"]) >= 20000
    twin = _twin_through_the_commands(tmp_path, monkeypatch, real, "labs")
    for cells in (real, twin):
        cells["stay"] = cells["pid"]

    def tie(cells: "dict[str, list[str]]") -> float:
        first, second = _stay_means(cells, "AAA"), _stay_means(cells, "BBB")
        both = sorted(set(first) & set(second))
        return _spearman([first[key] for key in both], [second[key] for key in both])

    def death_gap(cells: "dict[str, list[str]]") -> float:
        means = _stay_means(cells, "CCC")
        died = _stay_fact(cells, "died")
        dead = [means[key] for key in means if died[key] == "1"]
        alive = [means[key] for key in means if died[key] == "0"]
        return sum(dead) / len(dead) - sum(alive) / len(alive)

    assert tie(twin) > 0.7 * tie(real), (tie(twin), tie(real))
    assert death_gap(twin) > 0.5 * death_gap(real), (death_gap(twin), death_gap(real))
