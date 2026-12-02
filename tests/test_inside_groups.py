"""The inside record's groups zone keeps rows within groups (lane ROWS-1, `synthtwin.inside_groups`).

Measured on invented tables of 20,000 rows through the shipped route
(release 39), the twin kept each column and each person's number of rows
but none of the rules a group of rows holds: a visit's key spread over
several persons, one primary line a visit on 44 % of visits, lines 1..k
on 8 %, 655 of 1,819 subjects without their one dose row, a previous
stay's pointer finding the same person's stay on no row. These cases hold
the zone to its word at the suite's size, on the module's own functions
(the 20,000-row route is a driver's, by the suite-time rule):

* the finder reads each rule only where the real table keeps it, and
  the zone holds column names, counts and shares, no key of any row;
* on a twin whose contents were shuffled across rows (the base twin's
  shape: every column right, no group), the plan and the finishing step
  give back every rule of the generated sweep of layouts
  (`tests/rows_within_groups_zoo.py`), keep each row's cells together and
  each moved column's cells, and write a pointer only as a key the twin
  already holds;
* a twin that already keeps a rule is left as it stands, and the same
  inputs give the same twin.
"""

from __future__ import annotations

import json
import random

import pytest

import rows_within_groups_zoo as zoo
from synthtwin import inside_groups

ROWS = 3000


def _frame(header: "list[str]", body: "list[list[str]]") -> object:
    import pandas

    return pandas.DataFrame(body, columns=header, dtype=str)


def _columns(header: "list[str]", body: "list[list[str]]") -> "dict[str, list[str]]":
    return {name: [row[at] for row in body] for at, name in enumerate(header)}


def _record_numbers(header: "list[str]") -> "set[str]":
    return {name for name in header if name.endswith("_ref") or name == "ID"}


def _zone(name: str, rows: int = ROWS) -> "tuple[dict[str, object] | None, list[str], list[list[str]]]":
    table = zoo.table_named(name)
    header, body = table.build(rows, zoo.SEED)
    columns = _columns(header, body)
    person = table.person
    seen: "dict[str, int]" = {}
    owners = [seen.setdefault(cell, len(seen)) for cell in columns[person]]
    found = inside_groups.finder(person, owners)
    every = list(range(len(body)))
    for column in header:
        inside_groups.see(found, column, columns[column], every, column in _record_numbers(header))
    return inside_groups.finished(found), header, body


def _shuffled_twin(header: "list[str]", body: "list[list[str]]", seed: int = 7) -> "list[list[str]]":
    """The base twin's shape: the person column and each person's number of rows kept, every other cell of a row
    moved together to a row drawn at random, the group column's values spread over persons."""
    draw = random.Random(seed)
    person_at = header.index("person_ref") if "person_ref" in header else header.index("ID")
    contents = [[cell for at, cell in enumerate(row) if at != person_at] for row in body]
    draw.shuffle(contents)
    out = []
    for row, content in zip(body, contents):
        cells = list(content)
        cells.insert(person_at, row[person_at])
        out.append(cells)
    if "visit_ref" in header:
        at = header.index("visit_ref")
        values = [row[at] for row in out]
        draw.shuffle(values)
        for row, value in zip(out, values):
            row[at] = value
    return out


def _applied(zone: "dict[str, object]", header: "list[str]", body: "list[list[str]]", seed: int = 3,
             order: "dict[str, object] | None" = None, published: bool = True, near: bool = True,
             dated: "frozenset[str]" = frozenset({"visit_date"})) -> "tuple[list[list[str]], inside_groups.Plan]":
    """The twin after the zone, as `cli._groups_held` applies it: the plan, each moving column's cells, the rows
    sorted again where contents crossed persons with no nested group, then the finishing columns."""
    columns = _columns(header, body)
    owners = inside_groups.owners_of(columns[f"{zone['person']}"])
    # the measurements and yes or no columns the rules do not deal (as `cli._groups_held` reads them off the roles)
    levelled = [columns[name] for name in ("severity", "TIME", "DV", "MDV", "BLQ")
                if name in columns and name not in inside_groups.rule_columns(zone)]
    plan = inside_groups.plan_of(zone, {name: columns[name] for name in inside_groups.columns_read(zone)}, seed,
                                 published, inside_groups.levels_of(levelled, owners) if near else None, dated)
    sorted_by = [f"{key['column']}" for key in order["keys"]] if order is not None else []  # type: ignore[index, union-attr]
    staying = inside_groups.staying_columns(zone, set(dated), sorted_by)
    for name in header:
        if name in staying:
            if name in plan.written:
                cells = list(columns[name])
                for row in plan.written[name]:
                    cells[row] = plan.written[name][row]
                columns[name] = cells
            continue
        moved = inside_groups.moved_cells(plan, name, columns[name], owners)
        if moved is not None:
            columns[name] = moved
    if plan.group_cells is not None:
        columns[f"{zone['group']}"] = plan.group_cells
    if plan.parent_cells is not None:
        columns[f"{zone['parent']}"] = plan.parent_cells
    if not zone["group"] and plan.across > 0 and order is not None:
        free, placed = inside_groups.resorted(order, {name: columns[name] for name in sorted_by}, owners)
        for name in header:
            cells = list(columns[name])
            for index in range(len(free)):
                cells[free[index]] = columns[name][placed[index]]
            columns[name] = cells
    last = inside_groups.finishing(zone, {name: columns[name] for name in inside_groups.finishing_columns(zone)},
                                   seed)
    columns.update(last)
    return [[columns[name][row] for name in header] for row in range(len(body))], plan


def _broken(name: str, header: "list[str]", body: "list[list[str]]") -> "dict[str, int]":
    frame = _frame(header, body)
    return {rule: reader(frame)[0] for rule, reader in zoo.RULES[name]}


LAYOUT_NAMES = [layout.name for layout in zoo.LAYOUTS]


def _words(value: object, into: "set[str]") -> None:
    if isinstance(value, str):
        into.add(value)
    elif isinstance(value, dict):
        for key, inner in value.items():
            into.add(key)
            _words(inner, into)
    elif isinstance(value, list):
        for inner in value:
            _words(inner, into)


@pytest.mark.parametrize("name", LAYOUT_NAMES + ["dose_events"])
def test_the_finder_reads_each_layouts_rules_and_no_key(name: str) -> None:
    zone, header, _body = _zone(name)
    assert zone is not None
    # every word the zone holds is a column's name, a flag's spelling or one of the zone's own words: no key
    words: "set[str]" = set()
    _words(zone, words)
    own = {"version", "person", "group", "shapes", "sizes", "sequences", "flags", "distinct", "pointers", "column", "level",
           "start", "in_order", "spelling", "first", "least", "constant", "parent", "parent_shapes", "parent_sizes", "key", "how", "with_target", "without_target",
           "", *inside_groups.LEVELS, *inside_groups.HOWS}
    spellings = {f"{rule['spelling']}" for rule in zone["flags"]}  # type: ignore[union-attr]
    assert words <= set(header) | own | spellings, words - set(header) - own - spellings
    if name == "dose_events":
        assert zone["group"] == ""
        # the dose row's flag, and its time 0, each on exactly one row a subject, the subject's first
        assert [(rule["column"], rule["spelling"], rule["level"], rule["first"]) for rule in zone["flags"]] == [
            ("TIME", "0", "person", True), ("EVID", "1", "person", True)]
        return
    layout = zoo.layout_named(name)
    assert zone["group"] == ("visit_ref" if layout.groups == "nested" else "")
    if layout.start >= 0:
        assert [(rule["column"], rule["start"]) for rule in zone["sequences"]] == [("line_no", layout.start)]
    if layout.flag:
        flags = [(rule["column"], rule["spelling"], rule["first"]) for rule in zone["flags"]]
        assert flags == [("primary_flag", layout.flag[0], layout.flag_at == "first" and layout.in_order)]
    # the visit's codes, each once a visit, are a rule; the severity, distinct by chance where it is, is not
    assert [rule["column"] for rule in zone["distinct"]] == ["code"]
    pointers = [(rule["column"], rule["how"], rule["with_target"], rule["without_target"]) for rule in zone["pointers"]]
    if layout.pointer:
        column = "prior_row_ref" if layout.pointer_to == "row" else "prior_visit_ref"
        assert pointers == [(column, layout.pointer, 1.0, 0.0)]
    else:
        assert pointers == []


def test_the_shapes_census_counts_every_person_and_every_group() -> None:
    zone, header, body = _zone("lines_y_first")
    assert zone is not None
    frame = _frame(header, body)
    persons = frame["person_ref"].nunique()  # type: ignore[index]
    visits = frame["visit_ref"].nunique()  # type: ignore[index]
    assert sum(entry[2] for entry in zone["shapes"]) == persons  # type: ignore[index, union-attr]
    assert sum(count for _size, count in zone["sizes"]) == visits  # type: ignore[union-attr]
    assert sum(len(entry[1]) * entry[2] for entry in zone["shapes"]) == visits  # type: ignore[index, union-attr]


def test_a_rule_the_real_table_breaks_is_not_kept() -> None:
    header, body = zoo.table_named("lines_y_first").build(ROWS, zoo.SEED)
    at = header.index("primary_flag")
    spoiled = [list(row) for row in body]
    # one group in ten holds a second primary line: the real table keeps neither one flag a group nor at most one
    # on 95 % of its groups
    seen: "dict[str, int]" = {}
    line_at = header.index("line_no")
    for row in spoiled:
        visit = row[header.index("visit_ref")]
        seen.setdefault(visit, len(seen))
        if seen[visit] % 10 == 0 and row[line_at] == "2":
            row[at] = "Y"
    columns = _columns(header, spoiled)
    owners_seen: "dict[str, int]" = {}
    owners = [owners_seen.setdefault(cell, len(owners_seen)) for cell in columns["person_ref"]]
    found = inside_groups.finder("person_ref", owners)
    for column in header:
        inside_groups.see(found, column, columns[column], list(range(len(spoiled))), column.endswith("_ref"))
    zone = inside_groups.finished(found)
    assert zone is not None
    assert zone["flags"] == []
    assert [rule["column"] for rule in zone["sequences"]] == ["line_no"]


@pytest.mark.parametrize("name", LAYOUT_NAMES + ["dose_events"])
def test_a_shuffled_twin_gets_every_rule_back(name: str) -> None:
    zone, header, body = _zone(name)
    assert zone is not None
    twin = _shuffled_twin(header, body)
    order = None
    if name == "dose_events":
        order = {"version": 1, "groups": "by key", "keys": [
            {"column": "ID", "read_as": "number", "direction": "ascending"},
            {"column": "TIME", "read_as": "number", "direction": "ascending"}]}
        before = _broken(name, header, twin)
        assert before["one dose row a subject"] > 0
    held, plan = _applied(zone, header, twin, order=order)
    after = _broken(name, header, held)
    assert all(count == 0 for count in after.values()), (name, after)
    layout = zoo.layout_named(name) if name in LAYOUT_NAMES else None
    if layout is not None and layout.flag and layout.flag_at == "first" and layout.start >= 0:
        # the flagged row stands on the group's first line, as the real one does
        flag_at, line_at = header.index("primary_flag"), header.index("line_no")
        assert all(row[line_at] == str(layout.start) for row in held if row[flag_at] == layout.flag[0]), name
    if "visit_ref" in header:
        # the group's values stand in their sorted order within each person, as the real table's do
        person_at, visit_at = header.index("person_ref"), header.index("visit_ref")
        last: "dict[str, str]" = {}
        for row in held:
            assert row[visit_at] >= last.get(row[person_at], ""), (name, row)
            last[row[person_at]] = row[visit_at]
    # every moved column keeps its cells (so its published counts): the multiset of each column but the group,
    # the pointer and a sequence the plan wrote anew
    for at, column in enumerate(header):
        if column in ("visit_ref", "prior_visit_ref", "prior_row_ref") or column in plan.written:
            continue
        assert sorted(row[at] for row in held) == sorted(row[at] for row in twin), (name, column)
    # each row's cells stay together: the pairs of a row's code, severity and flag are the twin's pairs
    inner = [column for column in ("code", "severity", "primary_flag", "AMT", "DV", "EVID", "MDV", "TIME")
             if column in header]
    places = [header.index(column) for column in inner]
    assert sorted(tuple(row[at] for at in places) for row in held) == sorted(
        tuple(row[at] for at in places) for row in twin)


@pytest.mark.parametrize("name", ["lines_10_any", "lines_at_most_one", "lines_at_most_one_any"])
def test_the_relations_inside_a_row_survive_the_deal(name: str) -> None:
    zone, header, body = _zone(name)
    assert zone is not None
    twin = _shuffled_twin(header, body)
    held, plan = _applied(zone, header, twin)
    real = zoo.statistics(name, _frame(header, body))
    got = zoo.statistics(name, _frame(header, held))
    for key in ("rows a group", "groups a person", "principal code on the flagged row", "severity on the flagged row",
                "groups holding a flagged row"):
        assert abs(got[key] - real[key]) <= 0.05 * abs(real[key]), (key, got[key], real[key])
    assert plan.unmet == 0


def test_a_pointer_is_a_key_the_twin_holds() -> None:
    zone, header, body = _zone("visit_pointer_previous")
    assert zone is not None
    twin = _shuffled_twin(header, body)
    held, _plan = _applied(zone, header, twin)
    keys = {row[header.index("visit_ref")] for row in twin}
    pointers = {row[header.index("prior_visit_ref")] for row in held} - {""}
    assert pointers and pointers <= keys
    # as many filled pointer cells as the twin held (what the description publishes of the column)
    at = header.index("prior_visit_ref")
    assert sum(1 for row in held if row[at]) == sum(1 for row in twin if row[at])


def test_a_twin_that_keeps_the_rules_is_left_as_it_stands() -> None:
    zone, header, body = _zone("subject_rows_any")
    assert zone is not None
    held, plan = _applied(zone, header, body)
    assert plan.source == list(range(len(body)))
    assert held == body


def test_the_same_inputs_give_the_same_twin() -> None:
    zone, header, body = _zone("row_pointer_first")
    assert zone is not None
    twin = _shuffled_twin(header, body)
    first, _plan = _applied(zone, header, twin, seed=11)
    second, _plan = _applied(zone, header, twin, seed=11)
    assert first == second


def test_a_record_number_column_inside_the_row_moves_with_it() -> None:
    """A column the description holds as record numbers that is a row's content (a dose amount read as a key, an
    order's number) moves with its row; only the person, the group and the pointers stay."""
    zone, _header, _body = _zone("visit_pointer_previous")
    assert zone is not None
    staying = inside_groups.staying_columns(zone, {"seen_on"}, ["person_ref", "visit_ref", "line_no"])
    assert staying == {"person_ref", "visit_ref", "prior_visit_ref", "seen_on", "line_no"}
    dose, _header, _body = _zone("dose_events")
    assert dose is not None
    assert inside_groups.staying_columns(dose, set(), ["ID", "TIME"]) == {"ID"}


def test_a_zone_another_version_wrote_is_read_as_none() -> None:
    zone, header, _body = _zone("lines_y_first")
    assert zone is not None
    assert inside_groups.read_zone(zone, header) is zone
    assert inside_groups.read_zone({**zone, "version": 2}, header) is None
    assert inside_groups.read_zone({**zone, "group": "elsewhere"}, header) is None
    assert inside_groups.read_zone(zone, [name for name in header if name != "line_no"]) is None


def test_the_zone_follows_the_shapes_not_the_rows() -> None:
    small, _header, _body = _zone("lines_y_first", 3000)
    large, _header, _body = _zone("lines_y_first", 12000)
    assert small is not None and large is not None
    assert len(json.dumps(large)) <= 2 * len(json.dumps(small))
    assert len(large["shapes"]) <= inside_groups.SHAPES_MOST  # type: ignore[arg-type]


def test_each_group_value_keeps_its_number_of_rows_when_the_persons_differ() -> None:
    """The description publishes how many values of a record-number column hold each number of rows, and the twin's
    values hold it: dealt to the groups, each value keeps its rows even where the twin's persons hold other numbers
    of rows than the real ones (a patient walk pooling the longest)."""
    import collections

    zone, header, body = _zone("lines_y_first")
    assert zone is not None
    twin = _shuffled_twin(header, body)
    person_at = header.index("person_ref")
    persons = sorted({row[person_at] for row in twin})
    merged = {persons[place]: persons[place - 1] for place in range(1, len(persons), 7)}
    for row in twin:
        row[person_at] = merged.get(row[person_at], row[person_at])
    visit_at = header.index("visit_ref")
    before = collections.Counter(collections.Counter(row[visit_at] for row in twin).values())
    held, plan = _applied(zone, header, twin)
    after = collections.Counter(collections.Counter(row[visit_at] for row in held).values())
    assert after == before
    assert _broken("lines_y_first", header, held)["each group one person's"] == 0
    assert plan.group_cells is not None


def test_a_census_the_description_holds_back_follows_the_real_shapes() -> None:
    """Where the floor holds back how many values hold each number of rows, the twin's values each held three or
    four rows (the description's own twin); the groups then follow the real census, as many values standing."""
    import collections

    zone, header, body = _zone("lines_y_first")
    assert zone is not None
    twin = _shuffled_twin(header, body)
    visit_at = header.index("visit_ref")
    values = sorted({row[visit_at] for row in twin})
    for place, row in enumerate(twin):
        row[visit_at] = values[(place * len(values)) // len(twin)]
    held, _plan = _applied(zone, header, twin, published=False)
    real = collections.Counter(collections.Counter(row[visit_at] for row in body).values())
    got = collections.Counter(collections.Counter(row[visit_at] for row in held).values())
    assert len({row[visit_at] for row in held}) == len(values)
    assert all(abs(got[size] - real[size]) <= 0.05 * real[size] + 2 for size in real), (got, real)
    assert all(count == 0 for count in _broken("lines_y_first", header, held).values())


def test_a_published_census_stands_exactly_when_no_sizes_add_up() -> None:
    """The twin's persons hold other numbers of rows than the real ones in many places (rows moved between
    neighbours): the sizes left cannot always add up to a person's rows, the rest are poured in turn, and the
    published census stands exactly, a group's nesting giving way on a few groups only."""
    import collections

    zone, header, body = _zone("lines_y_first")
    assert zone is not None
    twin = _shuffled_twin(header, body)
    person_at = header.index("person_ref")
    for place in range(1, len(twin), 9):
        twin[place][person_at] = twin[place - 1][person_at]
    visit_at = header.index("visit_ref")
    before = collections.Counter(collections.Counter(row[visit_at] for row in twin).values())
    held, _plan = _applied(zone, header, twin)
    after = collections.Counter(collections.Counter(row[visit_at] for row in held).values())
    assert after == before
    frame = _frame(header, held)
    broken, groups = zoo.nested_in_the_person(frame)
    assert broken <= 0.01 * groups


def test_a_pointer_keeps_the_twins_count_where_the_persons_hold_more_later_rows() -> None:
    """Persons merged in the twin hold more rows after their first visit than the real ones: which visit stands first
    in a person is chosen so the rows after a first visit number the twin's filled pointer cells, and the pointer is
    written on exactly as many rows as the twin held filled, whole visits at a time."""
    zone, header, body = _zone("visit_pointer_previous")
    assert zone is not None
    twin = _shuffled_twin(header, body)
    person_at = header.index("person_ref")
    persons = sorted({row[person_at] for row in twin})
    merged = {persons[place]: persons[place - 1] for place in range(1, len(persons), 15)}
    for row in twin:
        row[person_at] = merged.get(row[person_at], row[person_at])
    at = header.index("prior_visit_ref")
    held, _plan = _applied(zone, header, twin)
    count = sum(1 for row in twin if row[at])
    written = sum(1 for row in held if row[at])
    assert written == count
    # (a visit poured from one person into the next, which keeps the published census, is two persons' on a few rows)
    broken = _broken("visit_pointer_previous", header, held)
    assert broken["pointer to the same person"] <= 0.002 * len(held)
    assert broken["pointer to the previous group"] <= 0.002 * len(held)


def test_a_rare_spelling_once_in_a_group_by_chance_is_no_flag() -> None:
    draw = random.Random(5)
    owners = [place // 3 for place in range(3000)]
    cells = ["B" if draw.random() < 0.02 else "A" for _place in range(3000)]
    found = inside_groups.finder("person_ref", owners)
    inside_groups.see(found, "person_ref", [f"P{owner}" for owner in owners], list(range(3000)), True)
    inside_groups.see(found, "mark", cells, list(range(3000)), False)
    zone = inside_groups.finished(found)
    assert zone is None or zone["flags"] == []


def test_the_groups_taking_a_flag_are_spread_over_the_file() -> None:
    """Every flagged content stands in the first rows of the twin: the groups holding none that take one are drawn
    over the whole file, not the first ones met."""
    zone, header, body = _zone("lines_at_most_one_any", 12000)
    assert zone is not None
    twin = _shuffled_twin(header, body)
    flag_at = header.index("primary_flag")
    person_at = header.index("person_ref")
    contents = sorted(([cell for at, cell in enumerate(row) if at != person_at] for row in twin),
                      key=lambda cells: cells[flag_at - 1] != "1")
    for row, content in zip(twin, contents):
        row[:] = content[:person_at] + [row[person_at]] + content[person_at:]
    held, _plan = _applied(zone, header, twin)
    visit_at, flag_at = header.index("visit_ref"), header.index("primary_flag")
    order: "list[str]" = []
    flagged: "set[str]" = set()
    for row in held:
        if row[visit_at] not in order:
            order += [row[visit_at]]
        if row[flag_at] == "1":
            flagged |= {row[visit_at]}
    fifth = len(order) // 5
    shares = [sum(1 for visit in order[part * fifth: (part + 1) * fifth] if visit in flagged) / fifth
              for part in range(1, 5)]
    assert max(shares) - min(shares) < 0.1, shares


def test_a_measurement_distinct_by_chance_is_no_rule() -> None:
    draw = random.Random(9)
    owners = [place // 3 for place in range(3000)]
    cells = [f"{draw.randrange(2000) / 10:.1f}" for _place in range(3000)]
    found = inside_groups.finder("person_ref", owners)
    inside_groups.see(found, "person_ref", [f"P{owner}" for owner in owners], list(range(3000)), True)
    inside_groups.see(found, "reading", cells, list(range(3000)), False)
    zone = inside_groups.finished(found)
    assert zone is None or zone["distinct"] == []


@pytest.mark.parametrize("name", [table.name for table in zoo.TABLES])
def test_every_rule_holds_on_every_row_of_each_real_table(name: str) -> None:
    header, body = zoo.table_named(name).build(ROWS, zoo.SEED)
    assert len(body) == ROWS
    frame = _frame(header, body)
    for rule, reader in zoo.RULES[name]:
        broken, read = reader(frame)
        assert read > 0 and broken == 0, (name, rule, broken, read)


def test_lane_covers_two_tables_are_read_and_given_back() -> None:
    """Lane COVER's visit lines and previous stays (`tests/across_rows_zoo.py`), the tables the gap was measured on."""
    import across_rows_zoo as cover

    for name in ("grouped_lines", "stay_pointers"):
        table = cover.table_named(name)
        header, body = table.build(ROWS, cover.SEED)
        columns = _columns(header, body)
        seen: "dict[str, int]" = {}
        owners = [seen.setdefault(cell, len(seen)) for cell in columns[table.person]]
        found = inside_groups.finder(table.person, owners)
        for column in header:
            inside_groups.see(found, column, columns[column], list(range(len(body))), column.endswith("_ref"))
        zone = inside_groups.finished(found)
        assert zone is not None
        twin = _shuffled_twin(header, body)
        held, _plan = _applied(zone, header, twin)
        frame = _frame(header, held)
        broken = {rule: reader(frame)[0] for rule, reader in cover.RULES[name]}
        assert all(count == 0 for count in broken.values()), (name, broken)


def test_a_person_s_own_lines_choose_its_shape() -> None:
    """A twin whose persons hold their own rows' contents in another order: each person takes the shape its own
    line numbers fill, so almost no content moves to another person and the person's share of a number's variance
    stands."""
    zone, header, body = _zone("lines_person_level", 12000)
    assert zone is not None
    person_at, visit_at = header.index("person_ref"), header.index("visit_ref")
    draw = random.Random(4)
    twin = [list(row) for row in body]
    rows_of: "dict[str, list[int]]" = {}
    for place, row in enumerate(twin):
        rows_of.setdefault(row[person_at], []).append(place)
    for rows in rows_of.values():
        contents = [[cell for at, cell in enumerate(twin[place]) if at not in (person_at, visit_at)] for place in rows]
        draw.shuffle(contents)
        for place, content in zip(rows, contents):
            keys = {person_at: twin[place][person_at], visit_at: twin[place][visit_at]}
            cells = iter(content)
            twin[place] = [keys[at] if at in keys else next(cells) for at in range(len(header))]
    values = [row[visit_at] for row in twin]
    draw.shuffle(values)
    for row, value in zip(twin, values):
        row[visit_at] = value
    held, plan = _applied(zone, header, twin)
    assert plan.across <= 0.02 * len(body), plan.across
    # ...and a person's own rows hold its lines: few line numbers are written anew
    assert plan.rewritten <= 0.08 * len(body), plan.rewritten
    real = zoo.statistics("lines_person_level", _frame(header, body))["severity's share of variance between persons"]
    got = zoo.statistics("lines_person_level", _frame(header, held))["severity's share of variance between persons"]
    assert abs(got - real) <= 0.05, (got, real)


def test_a_pointer_never_outnumbers_the_twins_count() -> None:
    """A third of the twin's persons merged: more rows stand after a first visit than any order of visits can
    bring back to the twin's count, and the pointer is still written on exactly that many rows (never more)."""
    zone, header, body = _zone("visit_pointer_previous")
    assert zone is not None
    twin = _shuffled_twin(header, body)
    person_at = header.index("person_ref")
    persons = sorted({row[person_at] for row in twin})
    merged = {persons[place]: persons[place - 1] for place in range(1, len(persons), 3)}
    for row in twin:
        row[person_at] = merged.get(row[person_at], row[person_at])
    at = header.index("prior_visit_ref")
    held, _plan = _applied(zone, header, twin)
    assert sum(1 for row in held if row[at]) == sum(1 for row in twin if row[at])
    assert _broken("visit_pointer_previous", header, held)["pointer found in the table"] == 0


def test_a_content_crossing_persons_goes_to_the_nearest_person() -> None:
    """Flagged contents crossing persons (the twin's flags drawn without regard to the visits) while each person's
    severity holds its own level (as the relations and trajectories zones draw it): each crossing content goes to the
    person nearest in its own level, so the severity's share of variance between persons stays nearer what it was
    than trades in the file's order leave it, and the severity of a flagged line moves with its line."""
    zone, header, body = _zone("lines_person_level", 12000)
    assert zone is not None
    twin = _shuffled_twin(header, body)
    person_at, severity_at = header.index("person_ref"), header.index("severity")
    own: "dict[str, list[str]]" = {}
    for row in body:
        own.setdefault(row[person_at], []).append(row[severity_at])
    for row in twin:
        row[severity_at] = own[row[person_at]].pop()
    key = "severity's share of variance between persons"
    before = zoo.statistics("lines_person_level", _frame(header, twin))[key]
    near, plan = _applied(zone, header, twin)
    far, _plan = _applied(zone, header, twin, near=False)
    assert plan.across > 0
    kept = zoo.statistics("lines_person_level", _frame(header, near))[key]
    lost = zoo.statistics("lines_person_level", _frame(header, far))[key]
    assert before - kept < 0.5 * (before - lost), (before, kept, lost)
    assert all(count == 0 for count in _broken("lines_person_level", header, near).values())
    columns = _columns(header, near)
    owners = inside_groups.owners_of(columns["person_ref"])
    assert inside_groups.carries_its_person(columns["severity"], owners)
    assert len(inside_groups.levels_of([columns["severity"]], owners)) == len(near)
    dose, dose_header, dose_body = _zone("dose_events")
    assert dose is not None
    dose_columns = _columns(dose_header, dose_body)
    assert not inside_groups.carries_its_person(dose_columns["DV"], inside_groups.owners_of(dose_columns["ID"]))


def test_of_two_nested_keys_the_one_the_rules_stand_on_is_the_group() -> None:
    """An order nested in a visit nested in the person: the result lines are numbered within the order, so the
    order is the group, though the visit stands first."""
    table = zoo.table_named("nested_orders")
    header, body = table.build(ROWS, zoo.SEED)
    columns = _columns(header, body)
    seen: "dict[str, int]" = {}
    owners = [seen.setdefault(cell, len(seen)) for cell in columns["person_ref"]]
    found = inside_groups.finder("person_ref", owners)
    for column in header:
        inside_groups.see(found, column, columns[column], list(range(len(body))), column.endswith("_ref"))
    zone = inside_groups.finished(found)
    assert zone is not None
    assert zone["group"] == "order_ref"
    assert [(rule["column"], rule["level"]) for rule in zone["sequences"]] == [("line_no", "group")]
    # ...and the visit is the key the order stands inside: the visits are dealt in each person, the orders in each
    # visit, so every order stays in one visit and every visit in one person
    assert zone["parent"] == "visit_ref"
    twin = _shuffled_twin(header, body)
    held, _plan = _applied(zone, header, twin)
    assert all(count == 0 for count in _broken("nested_orders", header, held).values())
    frame = _frame(header, held)
    broken, visits = zoo.nested_in_the_person(frame)
    assert visits > 0 and broken <= 0.002 * visits


@pytest.mark.parametrize("dropped", ["distinct", "flags"])
def test_crossing_moves_join_the_nearest_person(dropped: str) -> None:
    """Of the trades a flag (or a repeated value) needs across persons, each joins the person nearest in its own level:
    the levels a crossing content meets differ far less than trades in the file's order make them."""
    zone, header, body = _zone("lines_person_level", 12000)
    assert zone is not None
    zone = {**zone, dropped: []}
    twin = _shuffled_twin(header, body)
    person_at, severity_at = header.index("person_ref"), header.index("severity")
    own: "dict[str, list[str]]" = {}
    for row in body:
        own.setdefault(row[person_at], []).append(row[severity_at])
    for row in twin:
        row[severity_at] = own[row[person_at]].pop()
    columns = _columns(header, twin)
    owners = inside_groups.owners_of(columns["person_ref"])
    levels = inside_groups.levels_of([columns["severity"]], owners)
    gaps: "list[float]" = []
    for nearness in (levels, None):
        plan = inside_groups.plan_of(zone, {name: columns[name] for name in inside_groups.columns_read(zone)}, 3,
                                     True, nearness)
        crossing = [abs(levels[row] - levels[plan.source[row]]) for row in range(len(twin))
                    if owners[plan.source[row]] != owners[row]]
        assert crossing
        gaps += [sum(crossing) / len(crossing)]
    assert gaps[0] < 0.3 * gaps[1], gaps


def test_a_visits_department_and_day_are_the_visits() -> None:
    """A visit's department and day, one a visit in the real table but not one a person: the twin writes one of each
    a visit, every department keeping its count of rows (the day stays on its rows and takes its visit's first)."""
    import collections

    table = zoo.table_named("visit_attributes")
    header, body = table.build(ROWS, zoo.SEED)
    columns = _columns(header, body)
    seen: "dict[str, int]" = {}
    owners = [seen.setdefault(cell, len(seen)) for cell in columns["person_ref"]]
    found = inside_groups.finder("person_ref", owners)
    for column in header:
        inside_groups.see(found, column, columns[column], list(range(len(body))), column.endswith("_ref"))
    zone = inside_groups.finished(found)
    assert zone is not None
    assert {rule["column"] for rule in zone["constant"]} == {"visit_date", "department"}
    twin = _shuffled_twin(header, body)
    held, plan = _applied(zone, header, twin)
    # (whole visits change department to keep each department's count: none is cut in two here)
    assert plan.unmet == 0
    broken = _broken("visit_attributes", header, held)
    assert broken["one department a visit"] <= 3, broken
    assert broken["one date a visit"] == 0, broken
    at = header.index("department")
    assert collections.Counter(row[at] for row in held) == collections.Counter(row[at] for row in twin)


def test_a_rule_on_a_column_staying_on_its_rows_moves_nothing() -> None:
    """A date or clock column stays on its rows (a person's timeline): a rule the real table keeps on it -- each day
    once a person -- is no reason to move a content, since no move could keep it."""
    zone, header, body = _zone("lines_y_first")
    assert zone is not None
    twin = _shuffled_twin(header, body)
    columns = _columns(header, twin)
    read = {name: columns[name] for name in inside_groups.columns_read(zone)}
    kept = inside_groups.plan_of(zone, read, 3)
    staying = inside_groups.plan_of(zone, read, 3, dated=frozenset({"code"}))
    assert kept.within > staying.within


def test_a_key_the_description_counts_absent_is_no_group() -> None:
    """A `.` written where a row has no key (a variant with no name), counted absent by the description: no group is
    read or made of it, and every `.` stays on its row in the twin."""
    table = zoo.table_named("lines_y_first")
    header, body = table.build(ROWS, zoo.SEED)
    visit_at = header.index("visit_ref")
    absent = [list(row) for row in body]
    for place in range(0, len(absent), 9):
        absent[place][visit_at] = "."
    columns = _columns(header, absent)
    seen: "dict[str, int]" = {}
    owners = [seen.setdefault(cell, len(seen)) for cell in columns["person_ref"]]
    found = inside_groups.finder("person_ref", owners)
    for column in header:
        inside_groups.see(found, column, columns[column], list(range(len(absent))), column.endswith("_ref"),
                          frozenset({"."}) if column == "visit_ref" else frozenset())
    zone = inside_groups.finished(found)
    assert zone is not None and zone["group"] == "visit_ref"
    named = {row[visit_at] for row in absent} - {"."}
    assert sum(count for _size, count in zone["sizes"]) == len(named)  # type: ignore[union-attr]
    twin = _shuffled_twin(header, absent)
    marked = [place for place, row in enumerate(twin) if row[visit_at] == "."]
    twin_columns = _columns(header, twin)
    plan = inside_groups.plan_of(zone, {name: twin_columns[name] for name in inside_groups.columns_read(zone)}, 3,
                                 True, None, frozenset(), True, {"visit_ref": frozenset({"."})})
    assert plan.group_cells is not None
    assert [place for place, cell in enumerate(plan.group_cells) if cell == "."] == marked


def test_a_key_written_in_two_layouts_keeps_each_layouts_rows() -> None:
    """Visit keys written with five figures and with six (the description publishes how many rows each layout
    holds), their census of rows a key held back: each key keeps its own number of rows, so each layout keeps its
    rows, and most visits still nest in their persons."""
    import collections

    zone, header, body = _zone("lines_y_first")
    assert zone is not None
    twin = _shuffled_twin(header, body)
    visit_at = header.index("visit_ref")
    values = sorted({row[visit_at] for row in twin})
    # (each key on three or four rows, as the description's own twin writes a census it holds back)
    for place, row in enumerate(twin):
        number = (place * len(values)) // len(twin)
        row[visit_at] = f"{number:05d}" if number % 3 else f"{number:06d}"
    layout = lambda cell: len(cell)  # noqa: E731
    before = collections.Counter(layout(row[visit_at]) for row in twin)
    held, _plan = _applied(zone, header, twin, published=False)
    assert collections.Counter(layout(row[visit_at]) for row in held) == before
    # (each key keeping its own three or four rows, a person of five rows cannot be made of them whole: those keys
    # are poured from one person into the next -- the price of the layouts' rows, about a sixth of the keys here, where
    # the description's twin held every key on three or four rows; the base twin nests about one key in eight)
    assert zoo.nested_in_the_person(_frame(header, held))[0] <= 0.25 * len(values)
