"""No value fewer than 11 people hold is written in the twin as it stands (lane FIXG1, plan P4-D602).

Round 3 of the public-data trials, class G4 (HIPAA-relevant): the tool's own rule -- a value fewer than the smallest
group's people hold is never shown -- was held by the description and broken in the twin of label columns the person
released. On a public perioperative record's device table 404 real device descriptions, each held by fewer than 11
patients, filled 46 per cent of the twin (written again by the inside record's carried spellings), and on invented
tables a label's tail templates spelled real values one to ten people hold again, slot by slot from their real census,
and a named pool's twin wrote its names. Four rules close the class, each pinned here with a mutant:

1. `inside_holds.carried_spec`: a label column carries a spelling the description does not publish only where the
   floor's people hold it (rows where no person column is read; nothing new where the description counted the column
   in subjects the record does not read).
2. The text zone (`inside_text`): an entry that builds values anew (a label's tail, free text, a held column) keeps a
   filter of the column's real values few people hold, and no value the filter may hold is written.
3. `generation._names_stood_in`: a named pool's rows are written as stand-ins that are no real value, never as the
   names the description publishes (the owner's answer Z1 = B stands for the description).
4. The rare zone (`inside_text.rare_values_entry`, `inside_text.rare_values_replaced`, `cli._rare_values_replaced`):
   the last guard on the finished twin, each value of a label or text column the zone's filter may hold written again
   as a made-up value of its kind, one for one.

And through the command, on two invented tables at the owner's floors (20,000 rows; 1,250 people of 16 rows each, and
one row a person): no twin cell of a label, code, unit, free-text, fixed, number-code or key column holds a real value
fewer than 11 people hold, and every common value is written as before.
"""

from __future__ import annotations

import contextlib
import io
import pathlib

import pytest

import rare_values_shapes as S
from synthtwin import cli, generation, inside, inside_holds, inside_relations, inside_text, parsing, validation


# -- 1. the record carries no spelling fewer than the floor's people hold ------------------------------------------


def _label_cells() -> "tuple[list[str], list[int]]":
    """`common` on 2 rows of each of 20 people; `many_rows` on 6 rows of each of 5 people (30 rows, 5 people);
    `few` on 1 row of each of 2 people; every row's person."""
    cells: "list[str]" = []
    persons: "list[int]" = []
    for who in range(20):
        cells += ["common", "common"]
        persons += [who, who]
    for who in range(20, 25):
        cells += ["many_rows"] * 6
        persons += [who] * 6
    for who in range(25, 27):
        cells += ["few"]
        persons += [who]
    return cells, persons


def _spec() -> inside_relations.ColumnSpec:
    return inside_relations.ColumnSpec("device_label", 1, inside_relations.LABEL, 0, (), "")


def test_a_label_carries_only_the_spellings_the_floor_s_people_hold() -> None:
    """MUTANT: `carried_spec` carrying every spelling of an ordinary label (release 40k) -- `many_rows` and `few`,
    held by 5 and 2 people, are carried and the relations zone draws them back."""
    cells, persons = _label_cells()
    block = {"name": "device_label", "role": "long_tail_labels"}
    carried = inside_holds.carried_spec(_spec(), block, cells, persons, 11).spellings
    assert "common" in carried
    assert "many_rows" not in carried and "few" not in carried
    # ...in rows where no person column is read: 30 rows hold `many_rows`, so the floor's rows hold it.
    by_rows = inside_holds.carried_spec(_spec(), block, cells, None, 11).spellings
    assert "common" in by_rows and "many_rows" in by_rows and "few" not in by_rows
    # ...and nothing new where the description counted the column in subjects the record does not read.
    assert inside_holds.carried_spec(_spec(), block, cells, None, 11, True).spellings == ()
    # ...nor for a pool counted in people with no person column read (lane FIXB1's rule, kept).
    pooled = dict(block, pool_in_people={"word_from": "zz"})
    assert inside_holds.carried_spec(_spec(), pooled, cells, None, 11).spellings == ()


# -- 2. the text zone writes no real value few people hold -----------------------------------------------------------


def _tail() -> "tuple[list[str], list[int], list[str]]":
    """A drug column's rows: twelve published names many people hold, and a tail of forty names `rare drug NN MM mg`,
    each held by one to ten people on six rows each, so its template `rare drug <n> <n> mg` is worn by many people
    and each slot's census is the real numbers. Returns the cells, each row's person and the published spellings."""
    cells: "list[str]" = []
    persons: "list[int]" = []
    published = [f"common drug {k} mg" for k in range(12)]
    who = 0
    for name in published:
        for _person in range(30):
            cells += [name] * 2
            persons += [who, who]
            who += 1
    for k in range(40):
        for _person in range(1 + k % 10):
            cells += [f"rare drug {k:02d} {5 * k} mg"] * 6
            persons += [who] * 6
            who += 1
    return cells, persons, published


def _tail_written(rare_filtered: bool = True) -> "tuple[list[str], set[str]]":
    cells, persons, published = _tail()
    entry = inside_text.entry_of(cells, inside_text.MODE_TAIL, published, persons, 11)
    assert entry is not None and entry["templates"], "the tail's template is kept: many people wear it"
    if not rare_filtered:
        del entry["rare"]
    zone = inside_text.zone_of({"drug_name": entry})
    # The description's twin of the column: the published names as they stand, the tail's rows as forty stand-ins.
    twin = [cell if cell in published else f"group-{cell[10:12]}" for cell in cells]
    written = inside_text.write_column(zone, "drug_name", twin, 0)
    assert written is not None
    held: "dict[str, set[int]]" = {}
    for at, cell in enumerate(cells):
        held.setdefault(cell, set()).add(persons[at])
    few = {cell for cell in held if len(held[cell]) < 11}
    return written, few


def test_the_text_zone_spells_no_real_value_few_people_hold_again() -> None:
    """MUTANT: the entry without its filter (release 40k's tail): the template's slots, drawn from their real census,
    spell real tail values again."""
    written, few = _tail_written()
    assert not few & set(written), sorted(few & set(written))[:5]
    # ...and the tail is still written in its template, not left the description's stand-ins.
    assert sum(1 for cell in written if cell.startswith("rare drug ")) > 0
    unfiltered, _few = _tail_written(rare_filtered=False)
    assert few & set(unfiltered), "the mutant spells real tail values again"


def test_the_filter_holds_every_value_few_people_hold_and_no_published_one() -> None:
    cells, persons, published = _tail()
    filtered = inside_text.rare_values_entry(cells, published, persons, 11)
    held: "dict[str, set[int]]" = {}
    for at, cell in enumerate(cells):
        held.setdefault(cell, set()).add(persons[at])
    for cell in held:
        if len(held[cell]) < 11:
            assert inside_text._filter_holds(filtered, cell) and inside_text._filter_holds(filtered, parsing.folded(cell))
    misses = sum(1 for cell in published if inside_text._filter_holds(filtered, cell))
    assert misses == 0, misses
    # ...A VALUE IS A LEVEL: a spelling of a common value in another case, which few people write, is no rare value
    # (MUTANT: each spelling counted apart -- the common level read as rare through its folded spelling).
    variants = ["Peripheral IV Left Arm"] * 40 + ["peripheral iv left arm"] * 2 + ["Lone Device"] * 2
    owners = list(range(40)) + [40, 41] + [42, 43]
    found = inside_text.rare_values_entry(variants, [], owners, 11)
    assert not inside_text._filter_holds(found, "Peripheral IV Left Arm")
    assert not inside_text._filter_holds(found, "peripheral iv left arm")
    assert inside_text._filter_holds(found, "Lone Device") and inside_text._filter_holds(found, "lone device")


# -- 3. a named pool's rows are stand-ins, never the names -----------------------------------------------------------


def test_a_named_pool_s_names_stand_in_off_every_real_value() -> None:
    """MUTANT: `RARE_NAMES_STOOD_IN` off (release 40k): the names are written."""
    names = ("Group F", "Group G", "group g", "60007", "E11.9")
    published = ["Group A", "Group B", "Group E", "60006"]
    stood = generation._names_stood_in(names, published, False)
    taken = {parsing.folded(each) for each in list(names) + published}
    assert set(stood) == set(names)
    for name in names:
        assert parsing.folded(stood[name]) not in taken
        assert (parsing.parse_number(stood[name]) is None) == (parsing.parse_number(name) is None)
    # ...the spellings of one level wear one stand-in, each in its own case.
    assert parsing.folded(stood["Group G"]) == parsing.folded(stood["group g"]) and stood["Group G"] != stood["group g"]
    assert len({parsing.folded(stood[name]) for name in names}) == 4


def test_a_code_s_stand_in_keeps_the_column_s_width() -> None:
    """A code whose walk down has no room left counts up at its width (the types zoo's floor case: `1021` and `61`)."""
    codes = [f"{k}" for k in range(1, 38)]
    assert generation._names_stood_in(("101", "102", "103"), codes, False) == {"101": "100", "102": "104", "103": "105"}
    assert generation._names_stood_in(("101", "102", "103"), codes + ["100"], False) == {
        "101": "104", "102": "105", "103": "106"}
    assert generation._names_stood_in(("6",), ["1", "2", "3", "4", "5"], False) == {"6": "7"}
    # ...a walk down that keeps its width is taken first, a leading nought included.
    assert generation._names_stood_in(("09",), ["01", "02", "03", "04", "05", "06", "07", "08"], False) == {"09": "00"}
    # ...and the last guard makes up a code the same way: `6` three people hold above a published `1` to `5`.
    cells = [f"{1 + k % 5}" for k in range(200)] + ["6", "6", "6"]
    entry = inside_text.rare_values_entry(cells, ["1", "2", "3", "4", "5"], list(range(203)), 11)
    zone = inside_text.rare_zone_of({"code": entry})
    assert inside_text.rare_values_replaced(zone, "code", ["1", "6", "6", "5"], ["1", "2", "3", "4", "5"]) == [
        "1", "7", "7", "5"]


def test_the_last_guard_leaves_the_numbers_of_a_column_of_numbers_with_labels() -> None:
    """Numbers are no label (the owner's ruling of 2026-11-15): a column whose description counts numbers among its
    labels writes its pool's numbers by the description's own method, and a made-up number equal to a real one by
    chance is P4-D244's stated limit; the last guard holds none of them, and still holds its rare words.
    MUTANT: the numbers held (an assay's pooled `15.3` written again as `15.31`, its forms missed)."""
    cells = ["<0.5"] * 60 + [">50"] * 60 + ["15.3", "15.3", "Assay void"]
    keep = ["<0.5", ">50"]
    held = inside_text.rare_zone_of({"assay": inside_text.rare_values_entry(cells, keep, None, 11, False)})
    assert inside_text.rare_values_replaced(held, "assay", ["<0.5", "15.3", ">50"], keep) is None
    written = inside_text.rare_values_replaced(held, "assay", ["15.3", "Assay void"], keep)
    assert written is not None and written[0] == "15.3" and written[1] != "Assay void"
    every = inside_text.rare_zone_of({"assay": inside_text.rare_values_entry(cells, keep, None, 11)})
    assert inside_text.rare_values_replaced(every, "assay", ["15.3"], keep) != ["15.3"]


# -- 4. the rare zone: the last guard on the finished twin ----------------------------------------------------------


def test_the_rare_zone_writes_again_every_value_its_filter_holds_one_for_one() -> None:
    """MUTANT: `rare_values_replaced` leaving the column (None): the real values few people hold stay."""
    cells, persons = _label_cells()
    filtered = inside_text.rare_values_entry(cells, ["common"], persons, 11)
    zone = inside_text.rare_zone_of({"device_label": filtered})
    twin = ["common"] * 20 + ["many_rows"] * 7 + ["MANY_ROWS"] * 2 + ["few"] * 3 + ["made-up-1"] * 4 + [""] * 2
    written = inside_text.rare_values_replaced(zone, "device_label", twin, ["common"])
    assert written is not None and len(written) == len(twin)
    assert "many_rows" not in written and "MANY_ROWS" not in written and "few" not in written
    assert written.count("common") == 20 and written.count("made-up-1") == 4 and written.count("") == 2
    # ...one for one, a level at a time: `many_rows` and `MANY_ROWS` one made-up level, each in its own case.
    first = written[20]
    assert written[20:27] == [first] * 7 and parsing.folded(written[27]) == parsing.folded(first) != "many_rows"
    assert written[27] == first.upper()
    assert written[29:32] == [written[29]] * 3 and parsing.folded(written[29]) not in {"few", "common", "many_rows"}
    assert inside_text.rare_values_replaced(zone, "another", twin, ["common"]) is None
    assert inside_text.rare_values_replaced(zone, "device_label", ["common", "made-up-1"], ["common"]) is None


# -- the validator reads a twin whose named pool is stand-ins ------------------------------------------------------


def test_the_named_pool_line_reads_every_name_or_none() -> None:
    published = ("Group F", "Group G")
    held = validation._held_back_name_set
    assert held("ethnicity", published, {"held_back_names": ["Group F", "Group G"]}).verdict == validation.HELD
    assert held("ethnicity", published, {"held_back_names": ["Grouo Z", "Grouo Y"]}).verdict == validation.HELD
    assert held("ethnicity", published, {}).verdict == validation.HELD
    assert held("ethnicity", published, {"held_back_names": ["Group F", "Grouo Y"]}).verdict == validation.MISSED


# -- through the command, at the owner's floors -------------------------------------------------------------------


@pytest.fixture(scope="module")
def swept(tmp_path_factory: pytest.TempPathFactory) -> "dict[str, dict[str, object]]":
    made: "dict[str, dict[str, object]]" = {}
    for name, shape in (("long", S.long_table()), ("one_row", S.one_row_table())):
        folder = tmp_path_factory.mktemp(f"sweep-{name}")
        with pytest.MonkeyPatch.context() as patch:
            patch.setattr(cli, "_INSIDE_RECORD_SHIPPED", True)
            patch.setattr(inside, "default_places", lambda folder=folder: S.places(folder))
            made[name] = S.run(folder, shape)
    return made


@pytest.mark.parametrize("table, column, common_least", [
    ("long", "device_label", 16_000), ("long", "drug_name", 18_000), ("long", "lab_code", 19_000),
    ("long", "dose_units", 19_000), ("long", "note_words", 0), ("long", "fixed_group", 19_000), ("long", "disp_code", 19_000),
    ("long", "test_label", 19_000), ("one_row", "diagnosis", 18_000), ("one_row", "ethnicity", 19_900),
    ("one_row", "procedure_code", 18_000), ("one_row", "comment", 19_000),
])
def test_through_the_command_no_value_few_people_hold_reaches_the_twin(
    swept: "dict[str, dict[str, object]]", table: str, column: str, common_least: int
) -> None:
    """Release 40k wrote, on these two tables: device descriptions 551 cells (19 values), drug names 564 (18),
    codes 89 (3), the number code 336 (every one of its 7 rare codes) and the ethnicity 13 (its 2 named levels); this
    rule none. The common values are written as before (the counts on the right are release 40k's, less a margin)."""
    result = swept[table]
    assert set(result["exits"]) <= {0, 3}, result["exits"]  # type: ignore[arg-type]
    cells, values, common = S.rare_cells(result, column)
    assert (cells, values) == (0, 0), (column, cells, values)
    assert common >= common_least, (column, common)


def test_from_the_description_alone_a_named_pool_is_written_as_stand_ins(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Where no inside record stands beside the description (its private folder refused, as a test's temporary folder
    is), the generator alone writes the pool: no name of it, its rows stand-ins that are no real value, and the twin
    meets its description (exit 0). MUTANT: `RARE_NAMES_STOOD_IN` off -- the ethnicity's two levels five and eight
    people hold are written on their thirteen rows."""
    monkeypatch.setattr(cli, "_INSIDE_RECORD_SHIPPED", False)
    alone = S.run(tmp_path / "alone", S.one_row_table())
    assert S.rare_cells(alone, "ethnicity")[:2] == (0, 0)
    out = tmp_path / "alone" / "out"
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        validated = cli.main(["validate", f"{out / 'sweep-profile.json'}", "--twin", f"{out / 'sweep-twin.csv'}",
                              "--out-dir", f"{out}", "--replace"])
    assert validated == 0, validated
    monkeypatch.setattr(generation, "RARE_NAMES_STOOD_IN", False)
    named = S.run(tmp_path / "named", S.one_row_table())
    assert S.rare_cells(named, "ethnicity")[0] == 13


def test_the_last_guard_alone_keeps_a_named_pool_s_names_out(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """With the named pool written by name (rule 3 off), the rare zone alone writes no name; with the zone off too
    (the mutant), the twin writes the ethnicity's two levels five and eight people hold, as release 40k did."""
    monkeypatch.setattr(cli, "_INSIDE_RECORD_SHIPPED", True)
    monkeypatch.setattr(inside, "default_places", lambda: S.places(tmp_path))
    monkeypatch.setattr(generation, "RARE_NAMES_STOOD_IN", False)
    guarded = S.run(tmp_path / "guarded", S.one_row_table())
    assert S.rare_cells(guarded, "ethnicity")[:2] == (0, 0)
    report = " ".join(f"{guarded['report']}".split())
    assert " ".join(generation.INSIDE_RARE_NOTE.split()[:12]) in report
    monkeypatch.setattr(cli, "RARE_VALUES_GUARDED", False)
    bare = S.run(tmp_path / "bare", S.one_row_table())
    assert S.rare_cells(bare, "ethnicity")[0] > 0
