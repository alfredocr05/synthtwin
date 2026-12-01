"""A record-number column's placeholder members kept as written where the floor of people share them (lane CAT-D).

A data warehouse writes `-1` (unknown) and `-2` (not applicable) in a key
column on hundreds of rows. Such a member names no person, and code written
on the real table picks it out by its spelling (`patient_key > 0`). The twin
had written it as another made-up member (`-5`) or as a made-up key in the
real layout, because no twin key may be a real key. The owner ruled
(2026-11-28) that the twin may keep such a member as written where at least
the floor of people share it. The inside record keeps those members with
their rows (`inside_text.entry_of`'s `members`), the finished twin writes
each on the rows of one of its own values (`inside_text.members_dealt`,
`cli._members_written`, after every zone that deals a person's rows), a
linked twin keeps them and links no person through them
(`inside_links.link`), and the zoo's leak scan counts them apart
(`health_zoo.placeholders`).

Each guard has a mutant that turns its case red.
"""

from __future__ import annotations

import dataclasses
import random
import re
import types

import pytest

from synthtwin import cli, inside_links, inside_text, twinstore

FLOOR = 11


def _warehouse(seed: int = 3, rows: int = 6000) -> "list[str]":
    """Six-figure keys of 1,500 people beside `-1` on about 2 % of rows and `-2` on about 1 %."""
    draw = random.Random(seed)
    out: "list[str]" = []
    for _row in range(rows):
        level = draw.random()
        out += ["-1" if level < 0.02 else "-2" if level < 0.03 else f"{100000 + draw.randrange(1500)}"]
    return out


def _entry(real: "list[str]", persons: "list[int] | None" = None, own: bool = False) -> "dict[str, object]":
    entry = inside_text.entry_of(real, inside_text.MODE_IDENTIFIER, [], persons, FLOOR, None, True, False, own)
    assert entry is not None
    return entry


def _own_persons(cells: "list[str]") -> "list[int]":
    seen: "dict[str, int]" = {}
    return [seen.setdefault(cell, len(seen)) for cell in cells]


def _real_keys(real: "list[str]") -> "set[str]":
    found: "set[str]" = set()
    for cell in real:
        found |= set(inside_text.key_readings(cell))
    return found


# -- what the record keeps -------------------------------------------------------------------------------


def test_a_member_the_floor_of_people_share_is_kept_with_its_rows() -> None:
    real = _warehouse()
    entry = _entry(real)
    assert _members(entry) == {"-1": real.count("-1"), "-2": real.count("-2")}
    assert entry["members_person"] is False
    # The filter still holds them: no key the twin draws is a member written another way (`1` beside `-1`).
    assert inside_text.may_be_real(entry["filter"], "1")  # type: ignore[arg-type]


def test_in_the_person_s_own_column_each_row_is_its_own() -> None:
    # The column names the person, so its own reading makes `-1` one person: its rows are counted instead.
    real = _warehouse()
    entry = _entry(real, _own_persons(real), own=True)
    assert _members(entry) == {"-1": real.count("-1"), "-2": real.count("-2")}
    assert entry["members_person"] is True


def test_a_member_one_person_holds_in_another_column_is_never_kept() -> None:
    # An encounter column whose `-1` sits on 40 rows of ONE patient (the patient column names the person): not shared
    # by the floor of people, so it is a real value like any other; spread over 40 patients it is kept.
    real = _warehouse()
    persons = [row % 1500 for row in range(len(real))]
    for row in range(40):
        real[row] = "-7"
    lonely = [7 if real[row] == "-7" else persons[row] for row in range(len(real))]
    assert "-7" not in _members(_entry(real, lonely))
    assert "-7" in _members(_entry(real, persons))


def _members(entry: "dict[str, object]") -> "dict[str, int]":
    found = entry["members"] if "members" in entry else {}
    assert isinstance(found, dict)
    return found


def test_a_member_fewer_rows_hold_is_never_kept() -> None:
    real = _warehouse()
    for row in range(10):
        real[row] = "-3"
    assert "-3" not in _members(_entry(real))


def test_a_column_of_many_negative_keys_keeps_none() -> None:
    # Six different negative keys of 60 rows each: such keys are a system's own numbers, one of them maybe a person's.
    real = _warehouse()
    for row in range(360):
        real[row] = f"-{3 + row // 60}"
    assert "members" not in _entry(real)


def test_only_a_sign_and_one_to_three_figures_is_a_member() -> None:
    assert [text for text in ("-1", "-99", "-999", "-1000", "1", "-1a", "- 1", "--1") if inside_text._member_shaped(text)] \
        == ["-1", "-99", "-999"]


# -- what the twin writes --------------------------------------------------------------------------------


def _numbers_twin(real: "list[str]") -> "list[str]":
    """A stand-in for the description's twin of the zoo's numeric keys: every six-figure key in its layout off the
    real (`9xxxxx`) and the two members written as two values outside every layout (`440662e4`, `738886e6`)."""
    names: "dict[str, str]" = {}
    out: "list[str]" = []
    for cell in real:
        if cell == "-1":
            out += ["440662e4"]
            continue
        if cell == "-2":
            out += ["738886e6"]
            continue
        if cell not in names:
            names[cell] = f"{900000 + len(names)}"
        out += [names[cell]]
    return out


def test_a_member_is_written_on_the_twin_value_nearest_its_rows_and_no_layout_loses_a_row() -> None:
    real = _warehouse()
    zone = inside_text.zone_of({"c": _entry(real)})
    laid = inside_text.write_column(zone, "c", _numbers_twin(real), 5)
    assert laid is not None
    six = sum(1 for cell in laid if re.fullmatch(r"\d{6}", cell))
    dealt = inside_text.members_dealt(zone, "c", laid)
    assert dealt is not None
    assert dealt.count("-1") == real.count("-1") and dealt.count("-2") == real.count("-2")
    assert sum(1 for cell in dealt if re.fullmatch(r"\d{6}", cell)) == six
    # ...renamed one for one: the rows that shared a value still share one, and how many rows hold each stands.
    assert sorted(dealt.count(value) for value in set(dealt)) == sorted(laid.count(value) for value in set(laid))
    held = _real_keys(real)
    assert not [cell for cell in dealt if cell not in ("-1", "-2") and set(inside_text.key_readings(cell)) & held]


def test_in_the_person_s_own_column_every_value_may_take_a_member() -> None:
    # The person census dealt the rows: the twin persons holding the members' rows wear the six figures.
    real = _warehouse()
    zone = inside_text.zone_of({"c": _entry(real, _own_persons(real), own=True)})
    twin = [f"{500000 + row % 1500}" for row in range(len(real) - 180 - 60)] + ["612345"] * 180 + ["612346"] * 60
    entry = inside_text._entries(zone)["c"]
    entry["members"] = {"-1": 180, "-2": 60}
    dealt = inside_text.members_dealt(zone, "c", twin)
    assert dealt is not None and dealt.count("-1") == 180 and dealt.count("-2") == 60
    assert "612345" not in dealt and "612346" not in dealt


def test_in_another_column_a_value_in_a_real_layout_is_never_taken() -> None:
    real = _warehouse()
    zone = inside_text.zone_of({"c": _entry(real)})
    twin = [f"{500000 + row % 1500}" for row in range(len(real))]
    assert inside_text.members_dealt(zone, "c", twin) is None


def test_a_member_another_twin_value_is_one_person_with_is_not_dealt() -> None:
    real = _warehouse()
    zone = inside_text.zone_of({"c": _entry(real)})
    twin = _numbers_twin(real)
    twin[0] = "1"  # merged, `-1` reads `1`
    dealt = inside_text.members_dealt(zone, "c", twin)
    assert dealt is not None and "-1" not in dealt and dealt.count("-2") > 0


def test_an_older_record_without_members_writes_as_before() -> None:
    real = _warehouse()
    entry = _entry(real)
    del entry["members"]
    assert inside_text.members_dealt(inside_text.zone_of({"c": entry}), "c", _numbers_twin(real)) is None
    assert inside_text.members_of(inside_text.zone_of({"c": entry}), "c") == []


def test_a_damaged_list_of_members_is_refused() -> None:
    real = _warehouse()
    entry = _entry(real)
    entry["members"] = {"1234567": 30}
    with pytest.raises(inside_text.TextError):
        inside_text.members_dealt(inside_text.zone_of({"c": entry}), "c", _numbers_twin(real))


@dataclasses.dataclass(frozen=True)
class _Held:
    held_columns: "tuple[object, ...]"
    names: "tuple[str, ...]"
    n_rows: int
    outcomes: "tuple[object, ...]"
    remarks: "tuple[object, ...]"


def test_the_finished_twin_writes_the_members_and_says_so() -> None:
    from synthtwin import generation

    real = _warehouse()
    zone = inside_text.zone_of({"c": _entry(real)})
    twin = _Held((twinstore.held_column(_numbers_twin(real)),), ("c",), len(real), (), ())
    out = cli._members_written(twin, types.SimpleNamespace(columns=()), {"zones": {inside_text.ZONE: zone}})
    cells = twinstore.column_cells(out.held_columns[0])
    assert cells.count("-1") == len([cell for cell in _numbers_twin(real) if cell == "440662e4"])
    assert [remark.note for remark in out.remarks] == [generation.INSIDE_MEMBERS_NOTE]
    # A record without a text zone leaves the twin as it stands.
    assert cli._members_written(twin, types.SimpleNamespace(columns=()), {"zones": {}}) is twin


# -- a linked twin -----------------------------------------------------------------------------------------


def _links_zone(keys: "list[str]") -> inside_links.Zone:
    parents = inside_links.persons_in(keys)
    sample = inside_links.fit_sample(len(parents.keys))
    draw = random.Random(6)
    flag = ["Y" if draw.random() < 0.3 else "N" for _ in keys]
    first = {"flag": [flag[parents.first[at]] for at in sample]}
    child: "list[str]" = []
    for at in range(len(keys)):
        child += [keys[at]] * (1 + at % 3)
    zone = inside_links.fit_zone("person_key", child, parents, sample, first, ["person_key", "flag"], "cohort.csv")
    found = inside_links.zone_of({"zones": {inside_links.ZONE: zone}})
    assert found is not None
    return found


def test_a_linked_twin_keeps_its_members_and_links_no_person_through_them() -> None:
    draw = random.Random(8)
    cohort_real = [f"{key}" for key in draw.sample(range(1000000, 10000000), 3000)] + ["-1"] * 40
    child_real = [key for key in cohort_real[:2000] for _ in range(2)] + ["-1"] * 60
    zone = _links_zone(cohort_real)
    here = _entry(child_real)
    there = _entry(cohort_real)
    cohort_twin = [f"{key}" for key in draw.sample(range(1000000, 10000000), 3000)] + ["-1"] * 40
    child_twin = [key for key in cohort_twin[:2000] for _ in range(2)] + ["-1"] * 60
    columns = {"person_key": cohort_twin, "flag": ["Y" if at % 3 else "N" for at in range(len(cohort_twin))]}
    filters = (here["filter"], there["filter"])
    linked = inside_links.link(zone, child_twin, columns, 0, 9, "orders-profile.json", 9, filters[0], filters[1],
                               (), (), ["-1"], ["-1"])
    assert linked.refused == ""
    assert linked.cells.count("-1") == 60
    # Without the members the child's `-1` is a key its filter may hold: it is written anew.
    unmarked = inside_links.link(zone, child_twin, columns, 0, 9, "orders-profile.json", 9, filters[0], filters[1])
    assert unmarked.cells.count("-1") == 0


def test_a_linked_person_holding_a_member_is_never_taken() -> None:
    # The cohort writes `-1` on 400 rows of its twin; the child's real table holds no `-1`, so its filter would let
    # the cohort's `-1` person be taken by one of its persons: the member names nobody, so no child person joins it.
    draw = random.Random(9)
    cohort_real = [f"{key}" for key in draw.sample(range(1000000, 10000000), 3000)] + ["-1"] * 400
    child_real = [key for key in cohort_real[:2000] for _ in range(2)]
    zone = _links_zone(cohort_real)
    here = _entry(child_real)
    there = _entry(cohort_real)
    cohort_twin = [f"{key}" for key in draw.sample(range(1000000, 10000000), 3000)] + ["-1"] * 400
    child_twin = [f"{key}" for key in draw.sample(range(1000000, 10000000), 2000) for _ in range(2)]
    columns = {"person_key": cohort_twin, "flag": ["Y" if at % 3 else "N" for at in range(len(cohort_twin))]}
    for seed in range(4):
        linked = inside_links.link(zone, child_twin, columns, seed, 9, "orders-profile.json", 9, here["filter"],
                                   there["filter"], (), (), [], ["-1"])
        assert linked.refused == "" and "-1" not in linked.cells


# -- the mutants -----------------------------------------------------------------------------------------


def test_mutant_members_not_kept_leave_the_twin_without_them(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(inside_text, "_members_of", lambda *args: {})
    real = _warehouse()
    with pytest.raises(AssertionError):
        test_a_member_the_floor_of_people_share_is_kept_with_its_rows()
    zone = inside_text.zone_of({"c": _entry(real)})
    assert inside_text.members_dealt(zone, "c", _numbers_twin(real)) is None


def test_mutant_people_counted_by_rows_keeps_one_person_s_member(monkeypatch: pytest.MonkeyPatch) -> None:
    real_members = inside_text._members_of
    monkeypatch.setattr(inside_text, "_members_of",
                        lambda cells, values, persons, floor, own: real_members(cells, values, None, floor, own))
    with pytest.raises(AssertionError):
        test_a_member_one_person_holds_in_another_column_is_never_kept()


def test_mutant_the_cap_on_member_shaped_values_not_read_keeps_negative_keys(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(inside_text, "MEMBERS_MOST", 10 ** 9)
    with pytest.raises(AssertionError):
        test_a_column_of_many_negative_keys_keeps_none()


def test_mutant_every_value_a_candidate_takes_a_row_from_a_real_layout(monkeypatch: pytest.MonkeyPatch) -> None:
    real_template = inside_text._template_of
    monkeypatch.setattr(inside_text, "_template_of", lambda text, style, kept: "\x00none" if text else
                        real_template(text, style, kept))
    with pytest.raises(AssertionError):
        test_in_another_column_a_value_in_a_real_layout_is_never_taken()


def test_mutant_the_link_reading_no_members_rewrites_them(monkeypatch: pytest.MonkeyPatch) -> None:
    real_link = inside_links.link

    def link(*args, **kwargs):  # type: ignore[no-untyped-def]
        return real_link(*args[:11])

    monkeypatch.setattr(inside_links, "link", link)
    with pytest.raises(AssertionError):
        test_a_linked_twin_keeps_its_members_and_links_no_person_through_them()


# -- the zoo's leak scan counts them apart ------------------------------------------------------------------


def _leak_case(tmp_path, real_members: "dict[str, int]", twin_members: "dict[str, int]",  # type: ignore[no-untyped-def]
               one_person: bool = False) -> "dict[str, object]":
    import json

    import health_zoo as zoo

    table = zoo.table_named("warehouse_export")
    header, rows = table.build(zoo.SMOKE_ROWS, zoo.seed_of(table))
    place = header.index("patient_key")
    encounter = header.index("EncounterKey")
    real = [list(row) for row in rows]
    twin = [list(row) for row in rows]
    for row in real + twin:
        if row[place] in ("-1", "-2"):
            row[place] = "100001"
    at = 0
    for member, count in real_members.items():
        for _ in range(count):
            real[at][place] = member
            at += 1
    at = 0
    for member, count in twin_members.items():
        for _ in range(count):
            twin[at][place] = member
            at += 1
    for row in twin:
        if row[place] not in twin_members:
            row[place] = f"9{row[place]}"
        row[encounter] = f"9{row[encounter]}"
    if one_person:
        table = dataclasses.replace(table, person="EncounterKey")
        for row in real:
            if row[place] in real_members:
                row[encounter] = "700000000"
    tmp_path.mkdir(parents=True, exist_ok=True)
    (tmp_path / "real.csv").write_bytes(table.write(header, real))
    (tmp_path / "twin.csv").write_bytes(table.write(header, twin))
    (tmp_path / "profile.json").write_text(json.dumps({"columns": []}), encoding="utf-8", newline="\n")
    return zoo.leaked(table, tmp_path / "real.csv", tmp_path / "twin.csv", tmp_path / "profile.json")["patient_key"]


def test_the_zoo_counts_a_placeholder_the_floor_of_people_share_apart(tmp_path) -> None:  # type: ignore[no-untyped-def]
    found = _leak_case(tmp_path / "a", {"-1": 30, "-2": 20}, {"-1": 25, "-2": 12})
    assert (found["twin"], found["twin_cells"]) == (0, 0)
    assert (found["twin_placeholders"], found["twin_placeholder_cells"]) == (2, 37)


def test_the_zoo_counts_a_member_fewer_people_hold_as_a_real_value(tmp_path) -> None:  # type: ignore[no-untyped-def]
    # `-2` on 5 real rows is a real value like any other: written by the twin it is counted.
    found = _leak_case(tmp_path / "b", {"-1": 30, "-2": 5}, {"-1": 25, "-2": 4})
    assert (found["twin"], found["twin_cells"]) == (1, 4)
    assert (found["twin_placeholders"], found["twin_placeholder_cells"]) == (1, 25)
    # ...and one held by one person of another person column the same, whatever its rows.
    alone = _leak_case(tmp_path / "c", {"-1": 30}, {"-1": 25}, one_person=True)
    assert (alone["twin"], alone["twin_cells"], alone["twin_placeholders"]) == (1, 25, 0)


def test_mutant_the_zoo_s_old_placeholder_rule_hides_a_member_fewer_people_hold(  # type: ignore[no-untyped-def]
        tmp_path, monkeypatch: pytest.MonkeyPatch) -> None:
    import health_zoo as zoo

    monkeypatch.setattr(zoo, "placeholders", lambda cells, persons=None: frozenset(
        cell.strip() for cell in cells if re.fullmatch(r"-\d", cell.strip())))
    with pytest.raises(AssertionError):
        test_the_zoo_counts_a_member_fewer_people_hold_as_a_real_value(tmp_path)


def test_the_person_s_own_column_leaves_its_layout_room_for_the_members_rows() -> None:
    # The person's own column: six-figure keys and the -1 member on 120 rows. The description's twin writes every person
    # in the six figures (the member's rows among them) and two persons wider; the members will take 120 six-figure
    # rows at the end, so the two wider persons go back into the six figures.
    real = _warehouse()
    zone = inside_text.zone_of({"c": _entry(real, _own_persons(real), own=True)})
    names: "dict[str, str]" = {}
    described: "list[str]" = []
    for cell in real:
        if cell not in names:
            names[cell] = f"{900000 + len(names)}"
        described += [names[cell]]
    wider = sorted(set(described))[-2:]
    described = [f"9{cell}" if cell in wider else cell for cell in described]
    twin = inside_text.write_column(zone, "c", described, 5)
    assert twin is not None
    assert all(re.fullmatch(r"\d{6}", cell) for cell in twin)


def test_mutant_no_room_for_the_members_leaves_the_wider_persons(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(inside_text, "_members_room", lambda writer, keys, worn, counts, room: None)
    with pytest.raises(AssertionError):
        test_the_person_s_own_column_leaves_its_layout_room_for_the_members_rows()


def test_the_zoo_keeps_the_twin_s_placeholders_across_its_readings() -> None:
    # The walk reads each description first (no twin: no placeholder) and the twin last; the most of each count is kept.
    import health_zoo as zoo

    kept = {"patient_key": {"description": 0, "twin": 0, "twin_cells": 0, "twin_by_chance": 0, "twin_placeholders": 0,
                            "twin_placeholder_cells": 0}}
    zoo._keep_the_most(kept, {"patient_key": {"description": 0, "twin": 0, "twin_cells": 0, "twin_by_chance": 0,
                                              "twin_placeholders": 2, "twin_placeholder_cells": 593}})
    assert (kept["patient_key"]["twin_placeholders"], kept["patient_key"]["twin_placeholder_cells"]) == (2, 593)
    assert zoo.leak_measures([{"table": "w", "leaks": kept}])["placeholders_kept_as_written"] == 2
