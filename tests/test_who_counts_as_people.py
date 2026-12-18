"""Gate file of lane FIXB1: who counts as people, and a column of labels few people hold is pooled, not made up.

ROUND 2 OF THE PUBLIC-DATA TRIALS (release 40i; the same code at release 40j), problems Q1 and Q2, measured with the
round's own answers files on the descriptions alone (planning record FIXB-1):

* A registry of case reports has no patient column. Enter at the "is this the patient?" question of a column of free
  text ('1 DF, QD') counted every name, route, country and report type in 6,958 "people" -- the text's spellings --
  and each column was made up whole. An order table of an intensive care unit counted its labels in a weight written
  with decimals and a predicted mortality, both held open by their ID-number question; a table of hospital stays
  counted its labels in charges written in dollars and cents.
* A column of labels one of whose levels few people hold was made up whole wherever no answer pooled it -- ethnicity,
  dosage, route, frequency, names, countries -- and the last screen said "no answer about it can change this", which
  was not true: a `no` pooled it. A pool of names, once answered, was still refused, because a word inside a kept name
  (`amber` in `amber 10 units/ml`) was read as a level few patients hold.

THE RULES. (1) Under the command's rules a column only offered as the person counts the other columns in its people
only where nine in ten of its cells naming somebody could name a person -- keys, whole numbers however written, an
identifier's shape, persons' names -- or its name says the person (`profile._mostly_could_name_a_person`): amounts,
measurements with decimals and free text in words name nobody. And never where the first description reads it as dates
(`cli._read_as_dates_in`): there the rows are events with no patient link, counted in rows under the floor. (2) A column
of labels the count in people holds is pooled with no answer -- its levels the floor's people hold kept with their
counts, the rest counted together and never named -- unless a Safe Harbor reader may read it (`profile._pooled_unasked`),
and a pool's kept levels are read whole (`profile._published_in`'s ``whole_labels``). (3) The inside record carries no
spelling of such a pool fewer than the floor's people hold (`inside_holds.carried_spec`), so no real value under the
floor of 11 reaches the twin: measured through the command at 20,000 rows below.

Each test is red on its mutant, named in its docstring. Every table is invented here, at run time; nothing is
committed.
"""

from __future__ import annotations

import csv
import io
import json
import pathlib
import random
import typing

import pytest

import persons_counted
import test_levels_few_people_hold as pl
import unanswered_identifier_shapes as shapes
from synthtwin import cli, inside, inside_holds, inside_relations, installation, profile, taxonomy

_HELD = taxonomy.ROLE_IDENTIFIER
_KINDS = ("amber", "basalt", "cobalt", "dune", "ember")


# -- (1) who counts as people -------------------------------------------------------------------------------------------


def _orders(note_written: str, rows_each: int = 6, rare_notes: int = 2) -> "dict[str, list[str]]":
    """Orders with no patient column: 300 notes of `rows_each` rows each, five common items spread over every note, and
    a sixth item, 'steady', on 60 rows written with only `rare_notes` different notes.

    ``note_written`` 'words' writes a note as a registry writes free text ('12 MG, BID'); 'keys' as a key ('D0012');
    'person' as a person's name with a figure ('Ann Smith 12'); 'phone', 'email', 'point0' and 'name' as a telephone
    number with spaces, an e-mail address, a key a spreadsheet wrote as a number ('100012.0') and a person's full name."""
    note: "list[str]" = []
    item: "list[str]" = []
    for who in range(300):
        for row in range(rows_each):
            note += [_note(who, note_written)]
            item += [_KINDS[(who + row) % len(_KINDS)]]
    for row in range(60):
        note += [_note(row % rare_notes, note_written)]
        item += ["steady"]
    return {"entry_words": note, "item": item}


def _note(who: int, written: str) -> str:
    if written == "words":
        return f"{who + 1} MG {('QD', 'BID', 'TID', 'Q6H')[who % 4]}"
    if written == "keys":
        return f"D{who + 1:04d}"
    if written == "phone":
        return f"319 555 {who + 1:04d}"
    if written == "email":
        return f"p{who + 1}.k@host.org"
    if written == "point0":
        return f"{100001 + who}.0"
    if written == "name":
        return f"{shapes._FIRST[who % len(shapes._FIRST)]} {shapes._LAST[who // len(shapes._FIRST)]}"
    return f"Ann Smith {who + 1}"


def _described(columns: "dict[str, list[str]]", subject: str, **more: object) -> "dict[str, object]":
    return profile.build_document(  # type: ignore[no-any-return]
        pl._pool_table(columns), taxonomy.Settings(), [], subjects=[subject], unanswered=[subject], **more  # type: ignore[arg-type]
    )


def _labels(block: "dict[str, object]") -> "list[str]":
    levels = block["levels"] if "levels" in block else []
    assert isinstance(levels, list)
    return sorted(f"{entry['label']}" for entry in levels)


def test_a_note_written_in_words_counts_nobody_and_the_item_keeps_its_names(monkeypatch: pytest.MonkeyPatch) -> None:
    """A candidate written in words is no subject: the item column is counted in rows, 'steady' on 60 rows kept with
    its count, every item named.

    MUTANT: `profile._mostly_could_name_a_person` reading every column as naming people (the note counts its 300
    "people" again): 'steady', held by two notes, is pooled and never named."""
    block = pl._block_of(_described(_orders("words"), "entry_words", top_code=True), "item")
    assert block["role"] != _HELD, block
    assert _labels(block) == sorted(_KINDS + ("steady",))
    assert [entry["count"] for entry in block["levels"] if entry["label"] == "steady"] == [60]  # type: ignore[union-attr]
    monkeypatch.setattr(profile, "_mostly_could_name_a_person", lambda cells, keys: True)
    mutant = pl._block_of(_described(_orders("words"), "entry_words", top_code=True), "item")
    assert "steady" not in json.dumps(mutant)


def test_a_candidate_written_as_keys_still_counts_its_people() -> None:
    """A key-shaped candidate stays a subject (HIPAA first): 'steady', held by two of its keys, is pooled and never
    named; the five common items keep their names. MUTANT: every candidate let go -- 'steady' named. (Its levels are
    written in letters alone, so the column is named for a kind of clinical label: a pool made with no answer names
    such a level only there, landing 40k, `profile._letters_named_unasked`.)"""
    columns = _orders("keys")
    columns = {"entry_words": columns["entry_words"], "drug_kind": columns["item"]}
    block = pl._block_of(_described(columns, "entry_words", top_code=True), "drug_kind")
    assert block["role"] != _HELD, block
    assert _labels(block) == sorted(_KINDS)
    assert "steady" not in json.dumps(block)
    assert block["suppressed_levels"] == 1 and block["suppressed_rows"] == 60


@pytest.mark.parametrize("written", ["phone", "email", "point0", "name"])
def test_a_candidate_written_as_an_identifier_s_shape_still_counts_its_people(written: str) -> None:
    """A candidate written as telephone numbers with spaces, e-mail addresses, keys a spreadsheet wrote as numbers or
    persons' full names is no key by its shape and still names people (HIPAA first, K-S3-64's shapes): 'steady', held
    by two of them, is never named. MUTANT: `profile._could_name_a_person` reading keys alone (lane FIXB1's first
    cut) -- the column counts nobody and 'steady' is named."""
    block = pl._block_of(_described(_orders(written), "entry_words", top_code=True), "item")
    assert "steady" not in json.dumps(block)


def test_a_column_named_for_the_person_counts_whatever_its_cells() -> None:
    """A candidate named for the person counts though its cells are written in words. MUTANT: the name's reading
    (`asking.names_a_person`) left out of the rule -- 'steady' named."""
    columns = _orders("person")
    columns = {"patient": columns["entry_words"], "item": columns["item"]}
    block = pl._block_of(_described(columns, "patient", top_code=True), "item")
    assert "steady" not in json.dumps(block)


def test_outside_the_command_s_rules_every_candidate_counts_as_before() -> None:
    """The library without ``top_code`` counts in every subject, as before this lane: the note in words holds 'steady'
    out of the published names. MUTANT: the rule read without ``top_code`` -- 'steady' named."""
    block = pl._block_of(_described(_orders("words"), "entry_words"), "item")
    assert "steady" not in json.dumps(block)


def test_mostly_could_name_a_person_reads_nine_in_ten() -> None:
    """Nine in ten cells naming people name people (a typed note beside a patient key); eight in ten, amounts,
    measurements with decimals or words do not; a cell naming nobody is not read; whole numbers however written,
    figures and marks, telephone numbers, e-mails and full names name people -- and, since landing 40k (the outside
    review's item 1), a key written with a space or a mark between its letters and figures (`P 10`, `REC 12345`,
    `P/10`) and a number padded with noughts (`00123.10`). MUTANT: every cell asked -- the patient key with one odd
    cell in ten names nobody."""
    keys = [f"P{n:05d}" for n in range(90)] + [f"see note {n}" for n in range(10)]
    assert profile._mostly_could_name_a_person(keys, keys)
    assert not profile._mostly_could_name_a_person(keys[10:] + [f"see note {n}" for n in range(10, 20)], keys)
    for written in (["P 10", "P 11"], ["REC 12345", "REC 12346"], ["P/10", "P/11"], ["00123.10", "00124.10"]):
        assert profile._mostly_could_name_a_person(written, written), written
    weights = [f"{60 + n % 40}.5" for n in range(100)]
    assert not profile._mostly_could_name_a_person(weights, weights)
    charges = [f"{1000 + 7 * n}.{n % 90 + 10}" for n in range(100)]
    assert not profile._mostly_could_name_a_person(charges, charges)
    assert not profile._mostly_could_name_a_person(["1 DF, QD"] * 50, ["1 DF, QD"] * 50)
    blanks = [f"P{n:05d}" for n in range(50)] + ["n a"] * 50
    assert profile._mostly_could_name_a_person(blanks, blanks[:50] + [""] * 50)
    assert not profile._mostly_could_name_a_person([], [])
    for written in (["100001.0", "1,234,567", "70.0"], ["319 555 0101", "(319) 555-0101", "+1-319-555-0101"],
                    ["p1.k@host.org", "192.168.1.1", "123 45 6789"], ["Linda Miller", "SMITH, JOHN"],
                    ["24/1234", "124/85"]):
        assert profile._mostly_could_name_a_person(written, written), written
    assert not profile._mostly_could_name_a_person(["300 mg QOW", "UNK UNK, unknown"], ["300 mg QOW", "UNK UNK, unknown"])


@pytest.mark.parametrize(
    ("block", "dated"),
    [
        ({"name": "event_dt", "role": taxonomy.ROLE_DATETIME}, True),
        ({"name": "event_dt", "role": taxonomy.ROLE_CLOCK}, True),
        ({"name": "event_dt", "role": _HELD, "time_grain": {"rung": "held"}}, True),
        ({"name": "event_dt", "role": "count"}, False),
        ({"name": "other", "role": taxonomy.ROLE_DATETIME}, False),
    ],
)
def test_a_column_read_as_dates_is_no_subject(block: "dict[str, object]", dated: bool) -> None:
    """The command's subjects leave out a column its first description reads as dates, a grain's held dates among them.
    MUTANT: the grain's record not read -- a date column held by its grain counts its days as people."""
    assert cli._read_as_dates_in({"columns": [block]}, "event_dt") is dated


# -- (2) labels few people hold, pooled with no answer -------------------------------------------------------------------


def _visits(holders: int, name: str = "drug_given", rows_each: int = 4) -> "dict[str, list[str]]":
    """300 patients of `rows_each` rows: five common items, and 'zeta' on every row of the first `holders` patients."""
    person: "list[str]" = []
    cells: "list[str]" = []
    for who in range(300):
        for row in range(rows_each):
            person += [f"{100000 + who}"]
            cells += ["zeta" if who < holders else _KINDS[(who + row) % len(_KINDS)]]
    return {"patient_key": person, name: cells}


def _counted(columns: "dict[str, list[str]]", **more: object) -> "dict[str, object]":
    return profile.build_document(  # type: ignore[no-any-return]
        pl._pool_table(columns), taxonomy.Settings(), ["patient_key"], subjects=["patient_key"], **more  # type: ignore[arg-type]
    )


def test_a_label_few_people_hold_is_pooled_with_no_answer(monkeypatch: pytest.MonkeyPatch) -> None:
    """Five patients' 'zeta' (20 rows) is pooled and never named; the five common items keep their names and counts;
    the column is no longer made up whole, though nobody answered.

    MUTANT: `profile._pooled_unasked` False (the P4-D453 hold as before): the column is held whole."""
    block = pl._block_of(_counted(_visits(5), top_code=True), "drug_given")
    assert block["role"] == taxonomy.ROLE_CATEGORICAL, block
    assert _labels(block) == sorted(_KINDS)
    assert block["suppressed_levels"] == 1 and block["suppressed_rows"] == 20
    assert "zeta" not in json.dumps(block)
    monkeypatch.setattr(profile, "_pooled_unasked", lambda *arguments: False)
    assert pl._block_of(_counted(_visits(5), top_code=True), "drug_given")["role"] == _HELD


@pytest.mark.parametrize(("holders", "pooled"), [(10, True), (11, False)])
def test_the_floor_of_eleven_people_stands(holders: int, pooled: bool) -> None:
    """Ten patients on forty rows: pooled; eleven: kept with its count; the column is kept either way. MUTANT: the
    kept levels counted in rows (`_levels_many_people_hold` given no subject) -- 'zeta' kept, the pool's own count in
    people then refuses it, and the whole column is made up."""
    block = pl._block_of(_counted(_visits(holders), top_code=True), "drug_given")
    assert block["role"] == taxonomy.ROLE_CATEGORICAL, block
    assert ("zeta" not in _labels(block)) is pooled


@pytest.mark.parametrize(
    ("name", "more"),
    [
        ("member_no", {}),
        ("full_name", {}),
        ("account_holder", {}),
        ("item_given", {"harbor_reasons": {"item_given": taxonomy.HELD_LEVELS_OF_FEW_PEOPLE}, "five_figures": []}),
    ],
)
def test_a_column_a_safe_harbor_reader_may_read_keeps_its_hold(name: str, more: "dict[str, object]") -> None:
    """A name saying a key, a person's names or a thing a value may identify, or a Safe Harbor reason this pass names,
    keeps P4-D453's hold: the column is held whole, its question put. MUTANT: `_pooled_unasked` reading no name --
    `member_no` pooled and its common values named."""
    block = pl._block_of(_counted(_visits(5, name), top_code=True, **more), name)
    assert block["role"] == _HELD, block


def test_where_a_person_column_is_named_the_hold_and_its_question_stand() -> None:
    """With the patient named (`settings.person_columns`), P4-D453's hold stands and its Safe Harbor question is put:
    the person can answer it. MUTANT: `_pooled_unasked` not reading ``person_said`` -- the column pooled unasked."""
    asked: "list[str]" = []
    reasons: "dict[str, str]" = {}
    document = profile.build_document(
        pl._pool_table(_visits(5)), taxonomy.Settings(person_columns=("patient_key",)), ["patient_key"],
        subjects=["patient_key"], top_code=True, five_figures=asked, harbor_reasons=reasons,
    )
    assert pl._block_of(document, "drug_given")["role"] == _HELD
    assert asked == ["drug_given"] and reasons["drug_given"] == taxonomy.HELD_LEVELS_OF_FEW_PEOPLE


def test_a_kept_level_that_reads_as_a_name_an_address_or_long_figures_is_pooled_too() -> None:
    """With no answer, a level reading as a given name, a person's full name holding one, a street address, a month and
    a day, or holding more figures than the word screen lets through is pooled, never named; ordinary labels, two
    capitalised words holding no given name and short amounts are kept. MUTANT: `_ordinary_levels` keeping every level
    -- 'anna' and '12 elm street' named."""
    written = {"anna": ["Anna"], "12 elm street": ["12 Elm Street"], "amber 10 units/ml": ["AMBER 10 UNITS/ML"],
               "amber 1,000 units/100 ml vial": ["AMBER 1,000 UNITS/100 ML VIAL"], "caucasian": ["Caucasian"],
               "q6h": ["Q6H"], "african american": ["African American"], "item 03 20 mg": ["item 03 20 mg"],
               "linda miller": ["Linda Miller"], "smith, john": ["SMITH, JOHN"], "home health": ["Home Health"]}
    kept = tuple(sorted(written))
    assert profile._ordinary_levels(kept, written) == (
        "african american", "amber 10 units/ml", "caucasian", "home health", "q6h"
    )


def test_a_full_name_is_read_by_the_given_name_it_holds() -> None:
    """A person's full name holding a given name reads as a name; two capitalised words holding none do not.
    MUTANT: `taxonomy._holds_a_given_name` False (the given-name reading alone) -- 'Linda Miller' an ordinary label."""
    assert taxonomy.reads_as_a_given_name("Linda Miller") and taxonomy.reads_as_a_given_name("SMITH, JOHN")
    assert not taxonomy.reads_as_a_given_name("African American")
    assert not taxonomy.reads_as_a_given_name("Home Health")


def test_without_the_command_s_rules_the_hold_stands() -> None:
    """The library without ``top_code`` holds the column as before. MUTANT: the pool made without ``top_code``."""
    assert pl._block_of(_counted(_visits(5)), "drug_given")["role"] == _HELD


def _item_names() -> "dict[str, list[str]]":
    """300 patients of four rows: 'amber 10 units/ml' or 'basalt 4 units/250 ml' on every row of 295 of them, and 'amber'
    alone on the 20 rows of the other five -- the shape that refused an intensive care unit's whole pool of names."""
    person: "list[str]" = []
    cells: "list[str]" = []
    for who in range(300):
        for _row in range(4):
            person += [f"{100000 + who}"]
            cells += ["amber" if who < 5 else ("amber 10 units/ml", "basalt 4 units/250 ml")[who % 2]]
    return {"patient_key": person, "item_given": cells}


def test_a_pool_s_kept_names_are_read_whole(monkeypatch: pytest.MonkeyPatch) -> None:
    """The kept name 'amber 10 units/ml' names no 'amber': the pool stands, 'amber' alone pooled and never named.

    MUTANT: the kept names read word by word (`_published_in`'s ``whole_labels`` ignored): the pool is refused and
    the column made up whole."""
    block = pl._block_of(_counted(_item_names(), top_code=True), "item_given")
    assert block["role"] == taxonomy.ROLE_CATEGORICAL, block
    assert _labels(block) == ["amber 10 units/ml", "basalt 4 units/250 ml"]
    real = profile._published_in

    def word_by_word(block: "dict[str, object]", rungs: bool, whole_labels: bool = False) -> typing.Any:
        return real(block, rungs, False)

    monkeypatch.setattr(profile, "_published_in", word_by_word)
    assert pl._block_of(_counted(_item_names(), top_code=True), "item_given")["role"] == _HELD


def test_the_counter_written_apart_reads_a_level_s_cells_as_a_count() -> None:
    """K-S3-65's counter (`tests/persons_counted.py`): a kept level's `shape_form_cells` is a count, as its `count` is,
    so the rare code 'O80' is not read as published by the count 80 of the kept 'I10'; a percentile of 80 still
    publishes it. MUTANT: `cells` left out of the counter's counts -- 'O80' read as published."""
    block = {"name": "code", "role": "categorical",
             "levels": [{"label": "i10", "count": 80, "shape_form_cells": 80, "variants": {"I10": 80}}]}
    assert not persons_counted.is_published("O80", block, persons_counted.leaves(block))
    assert persons_counted.is_published("I10", block, persons_counted.leaves(block))
    measured = {"name": "code", "role": "continuous", "percentiles": {"p50": 80}}
    assert persons_counted.is_published("O80", measured, persons_counted.leaves(measured))


# -- (3) the inside record writes no spelling under the floor ------------------------------------------------------------


def _spec(block: "dict[str, object]", cells: "list[str]") -> inside_relations.ColumnSpec:
    levels = block["levels"]
    assert isinstance(levels, list)
    spellings = tuple(sorted({spelling for entry in levels for spelling in entry["variants"]}))
    return inside_relations.ColumnSpec("item_given", 1, inside_relations.LABEL, 0, spellings, "")


def test_the_record_carries_no_spelling_of_a_pool_in_people_fewer_hold() -> None:
    """A block pooled in people: with no person column read the record carries no spelling beside the published ones;
    with one, only those the floor's people hold.

    MUTANT: the block's `pool_in_people` not read (the ordinary label's rule): 'zeta', five patients', is carried."""
    columns = _visits(5)
    block = pl._block_of(_counted(columns, top_code=True), "drug_given")
    assert "pool_in_people" in block
    cells = columns["drug_given"]
    persons = [int(key) for key in columns["patient_key"]]
    spec = _spec(block, cells)
    assert "zeta" not in inside_holds.carried_spec(spec, block, cells, None, 11).spellings
    assert "zeta" not in inside_holds.carried_spec(spec, block, cells, persons, 11).spellings
    plain = {key: block[key] for key in block if key != "pool_in_people"}
    assert "zeta" in inside_holds.carried_spec(spec, plain, cells, None, 11).spellings
    eleven = _visits(11)
    block = pl._block_of(_counted(eleven, top_code=True), "drug_given")
    assert "zeta" in _labels(block)


# -- the command, at the owner's floors: no real value under the floor of 11 reaches the twin ----------------------------


_GROUPS = 1250
_ROWS = 20_000


def _registry(folder: pathlib.Path) -> "tuple[pathlib.Path, dict[str, set[str]]]":
    """A table of 20,000 orders in 1,250 order groups, no column named for the patient: the group column, written as
    keys and put the person question, is left open; an item column of twenty common items and forty rare ones, each
    rare item in one to ten groups on 16 rows each. Returns the table and each item's groups."""
    draw = random.Random(20261214)
    # ...each common item's name holding no pair of figures that reads as a month and a day (`02 15`), which the word
    # screen keeps off a pool's named levels.
    common = [f"common item {chr(65 + k)} {5 * (k + 1)} mg" for k in range(20)]
    rare = [f"rare item {k:02d}" for k in range(40)]
    rows: "list[tuple[str, str]]" = []
    held: "dict[str, set[str]]" = {}
    for k, item in enumerate(rare):
        for group in draw.sample(range(_GROUPS), 1 + k % 10):
            for _row in range(16):
                rows += [(f"G{100000 + group}", item)]
                held.setdefault(item, set()).add(f"G{100000 + group}")
    while len(rows) < _ROWS:
        group = draw.randrange(_GROUPS)
        item = draw.choice(common)
        rows += [(f"G{100000 + group}", item)]
        held.setdefault(item, set()).add(f"G{100000 + group}")
    draw.shuffle(rows)
    table = folder / "orders.csv"
    table.write_text("order_group,item_given\n" + "".join(f"{group},{item}\n" for group, item in rows), encoding="utf-8",
                     newline="\n")
    return table, held


def _places(folder: pathlib.Path) -> inside.Places:
    return inside.Places(pathlib.Path(folder, "installation", "synthtwin", "inside"), (), (),
                         installation.system_name(), ())


def test_through_the_command_no_item_under_the_floor_reaches_the_twin(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`synthtwin twin` with nobody at the keyboard and the inside record on: the group column's person question stays
    open, every item is counted in its groups, and the item column is not made up -- its common items are real on the
    twin -- while no twin cell is an item fewer than 11 groups hold (the pooled rows written as the pool's stand-ins;
    the record's own guard, `inside_holds.carried_spec`, is the test above's).

    MUTANT: `profile._pooled_unasked` never pooling (P4-D453's hold as before): the item column is made up whole and
    no common item is real on the twin."""
    table, held = _registry(tmp_path)
    monkeypatch.setattr(cli, "_INSIDE_RECORD_SHIPPED", True)
    monkeypatch.setattr(inside, "default_places", lambda: _places(tmp_path))
    out = tmp_path / "out"
    out.mkdir()
    code = cli.main(["twin", f"{table}", "--out-dir", f"{out}", "--seed", "0"], small_tables_refused=True)
    assert code in (0, 3), code
    document = json.loads((out / "orders-profile.json").read_text(encoding="utf-8"))
    block = pl._block_of(document, "item_given")
    assert "pool_in_people" in block, block
    twin = list(csv.DictReader(io.StringIO((out / "orders-twin.csv").read_text(encoding="utf-8"))))
    items = [row["item_given"] for row in twin]
    few = {item for item in held if len(held[item]) < 11}
    many = {item for item in held if len(held[item]) >= 11}
    assert few and many
    assert not few & set(items), sorted(few & set(items))
    real_cells = sum(1 for item in items if item in many)
    common_rows = _ROWS - sum(16 * len(held[item]) for item in few)
    assert abs(real_cells - common_rows) <= 0.03 * _ROWS, (real_cells, common_rows)


# -- the last screen reads the table described with the round's answers -------------------------------------------------


def test_the_last_screen_is_drawn_after_the_refresh(monkeypatch: pytest.MonkeyPatch) -> None:
    """`cli._the_one_round` with ``refresh`` describes the table again (`cli._round_refreshed`) with the answers given
    before the last screen, and draws the screen from the reading that leaves: a column the first reading held, the
    refreshed reading keeps, is not called hidden.

    MUTANT: the refresh not made (`_round_refreshed` not called) -- 'item_given' is listed hidden. The last screen goes
    on at `go` typed (the owner's ruling of 2026-12-14: a line holding no answer, handed in, stops the run)."""
    screen: "list[tuple[str, str]]" = []
    session = cli._Session(screen, [cli._GO_ON])
    session.held_reading = (("item_given", taxonomy.ROLE_IDENTIFIER, False),)
    calls: "list[int]" = []

    def refreshed(given: object) -> None:
        calls.append(len(given))  # type: ignore[arg-type]
        session.held_reading = (("item_given", taxonomy.ROLE_CATEGORICAL, False),)

    monkeypatch.setattr(cli, "_round_refreshed", refreshed)
    cli._OPEN.sessions += [session]
    try:
        given = cli._the_one_round([], None, True)
    finally:
        del cli._OPEN.sessions[len(cli._OPEN.sessions) - 1]
    said = "".join(text for _stream, text in screen)
    assert given == {} and calls == [0]
    assert "hidden, 0 column(s)" in said and "item_given" not in said, said


def _codes_table(folder: pathlib.Path) -> pathlib.Path:
    """3,000 rows: a code column of 150 codes put the person question, a measurement and a ward (the floors lowered)."""
    draw = random.Random(3)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "codes.csv"
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["dx_code", "score_value", "ward"])
        for _row in range(3000):
            code = draw.randrange(150)
            writer.writerow([f"CIR{code:03d}", f"{draw.gauss(50, 12):.1f}", draw.choice(["east", "west", "north"])])
    return path


def test_the_last_screen_names_hidden_exactly_what_the_written_description_holds(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Through `synthtwin twin` at a keyboard, every prompt given the answer that does what Enter did (typed since the
    owner's ruling of 2026-12-14): the table is described once more, held, before the last screen, and the columns it
    calls hidden are the columns the written description holds as record numbers.

    MUTANT: `_the_one_round_described` passing no refresh -- one held description before the round only."""
    import test_q_flow_one_round as flow
    from synthtwin import parsing

    monkeypatch.setattr(parsing, "TABLE_ROW_FLOOR", 1000)
    monkeypatch.setattr(parsing, "TABLE_PEOPLE_FLOOR", 100)
    held_rounds: "list[int]" = []
    real = cli._held_for_the_round

    def counted(*arguments: typing.Any) -> str:
        held_rounds.append(1)
        return real(*arguments)

    monkeypatch.setattr(cli, "_held_for_the_round", counted)
    table = _codes_table(tmp_path / "c")
    result, said, _keyboard = flow._twin(table, {})
    assert result.verdict in ("no-miss", "missed"), said[-2000:]
    assert len(held_rounds) == 2, held_rounds
    last = flow._section(said, "BEFORE ANYTHING IS WRITTEN")
    document = json.loads(flow._out(table, "-profile.json").read_text(encoding="utf-8"))
    held = sorted(f"{block['name']}" for block in document["columns"] if block["role"] == _HELD)
    listed = sorted(name for name in ("dx_code", "score_value", "ward") if f"\n      {name}" in last)
    assert listed == held, (listed, held, last)


# -- the person's own answer that no column names the people ------------------------------------------------------------


def test_rows_answered_as_people_count_no_repeating_key(tmp_path: pathlib.Path) -> None:
    """"Every row a different person" beside a declared record number that repeats (a box of trial packs): the rows are
    the people, so a kind 'zz' that three boxes hold on 60 rows is published with its count, and the box is no person
    column. MUTANT: the answer not read by `cli._population_settled` -- the box counted as the people, 'zz' held."""
    import test_stage6_chain_recount as gate
    from synthtwin import asking

    lines = ["box_id,kind"]
    for row in range(2400):
        box = row // 20
        lines += [f"B{1000 + box},{'zz' if box < 3 else ('north', 'south', 'east', 'west')[row % 4]}"]
    table = tmp_path / "boxes.csv"
    table.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    data = gate._installation(tmp_path)
    out = tmp_path / "out"
    out.mkdir()
    code = cli.main(["profile", f"{table}", "--out-dir", f"{out}", "--identifier", "box_id"],
                    chain=cli.ChainRun(rows_per_person=asking.ANSWER_ONE_ROW_EACH, folder=str(data)))
    assert code in (0, 3), code
    document = json.loads((out / "boxes-profile.json").read_text(encoding="utf-8"))
    assert document["settings"]["person_columns"] == []
    block = pl._block_of(document, "kind")
    assert "zz" in _labels(block), block
    assert [entry["count"] for entry in block["levels"] if entry["label"] == "zz"] == [60]  # type: ignore[union-attr]


# -- records that hold together: two dates never filled on one row stay apart ------------------------------------------


def _outcomes(rows: int, seed: int) -> "tuple[list[int], list[int], list[int]]":
    """A severity group, then a first end date filled for about a fifth of the group's rows and a tenth of the others,
    and a second end date filled on every row but those and one row in a hundred: never both (flags, 1 = empty)."""
    r = random.Random(f"fixb1-outcomes-{seed}")
    group = [1 if r.random() < 0.3 else 0 for _row in range(rows)]
    first = [0 if r.random() < (0.2 if g else 0.1) else 1 for g in group]
    second = [1 if one == 0 or r.random() < 0.01 else 0 for one in first]
    return group, first, second


def test_two_dates_never_filled_on_one_row_stay_apart_on_the_twin() -> None:
    """The zone records the second end date kept apart from the first, and the twin deals the two dates' cells so that
    no row holds both, each keeping its count; neither stays at its share. MUTANT: `draw` reading no `apart_from` -- the
    two models alone fill both on some rows (round 2's trial twin: 234 of 20,207)."""
    import test_inside_missing as M
    from synthtwin import inside_missing

    rows = 6000
    group, first, second = _outcomes(rows, 1)
    zone = inside_missing.fit_zone([M._kept("end_a", 1, first), M._kept("end_b", 2, second)], M._frames(group),
                                   set(), rows, rows)
    entry = inside_missing.entry_of(zone, "end_b")
    assert entry["apart_from"] == ["end_a"]
    assert "apart_from" not in inside_missing.entry_of(zone, "end_a")
    # The twin's severity groups drawn at a tenth, not three tenths: fewer rows' latents fall below nought for the
    # first date than its real filled count, which the twin deals all the same -- the rows where the two models alone
    # disagree, as on the trial's twin.
    twin_group = [1 if row % 10 == 0 else 0 for row in range(rows)]
    latent = inside_missing.draw(zone, M._frames(twin_group), rows, 11)
    ends_a = inside_missing.dealt(["" if flag else "2024-01-02" for flag in first], latent["end_a"])
    ends_b = inside_missing.dealt(["" if flag else "2024-01-03" for flag in second], latent["end_b"])
    both = sum(1 for one, two in zip(ends_a, ends_b) if one and two)
    neither = sum(1 for one, two in zip(ends_a, ends_b) if not one and not two)
    assert both == 0, both
    assert neither == sum(1 for one, two in zip(first, second) if one and two)


def test_rows_answered_as_people_still_count_a_key_named_for_the_patient(tmp_path: pathlib.Path) -> None:
    """The same answer beside a repeating key whose name says the patient: it still counts the people (HIPAA first:
    the answer may be wrong about it), so 'zz', three patients' on 60 rows, is not published. MUTANT: every repeating
    key let go under the answer -- 'zz' published with its count."""
    import test_stage6_chain_recount as gate
    from synthtwin import asking

    lines = ["patient_key,kind"]
    for row in range(2400):
        who = row // 20
        lines += [f"P{1000 + who},{'zz' if who < 3 else ('north', 'south', 'east', 'west')[row % 4]}"]
    table = tmp_path / "patients.csv"
    table.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    data = gate._installation(tmp_path)
    out = tmp_path / "out"
    out.mkdir()
    code = cli.main(["profile", f"{table}", "--out-dir", f"{out}", "--identifier", "patient_key"],
                    chain=cli.ChainRun(rows_per_person=asking.ANSWER_ONE_ROW_EACH, folder=str(data)))
    assert code in (0, 3), code
    document = json.loads((out / "patients-profile.json").read_text(encoding="utf-8"))
    assert "zz" not in json.dumps(pl._block_of(document, "kind"))


# -- records that hold together: an hour count that runs from each patient's own start ----------------------------------


def _hourly(patients: int, seed: int) -> "tuple[list[int], list[str]]":
    """Each patient's rows in hour order: four to forty hours, counted one by one with no gap from 1 for about six in
    ten patients and from a later hour (2 to 30) for the rest, as an intensive care unit's hourly table writes its hours."""
    r = random.Random(f"fixb1-hours-{seed}")
    owners: "list[int]" = []
    hours: "list[str]" = []
    for patient in range(patients):
        start = 1 if r.random() < 0.6 else r.randint(2, 30)
        for hour in range(r.randint(4, 40)):
            owners += [patient]
            hours += [f"{start + hour}"]
    return owners, hours


def test_an_hour_count_from_each_patient_s_own_start_is_written_without_a_gap() -> None:
    """The groups zone keeps an hour count that runs one by one from each patient's own start as an offset sequence
    (its census of starts, never a row), and the twin writes every patient's hours one by one from a start dealt from
    that census: no gap, the share starting at 1 kept. MUTANT: `_sequence_rule` not offered offsets -- no rule kept,
    the hours left as drawn (round 2's hourly twin: no gap for 0.1 % of patients, real 100 %)."""
    from synthtwin import inside_groups

    owners, hours = _hourly(600, 1)
    found = inside_groups.finder("patient", owners)
    inside_groups.see(found, "patient", [f"P{owner}" for owner in owners], list(range(len(owners))), True)
    # ...a column of plain counts, which the record's caller allows an offset sequence on (landing 40k,
    # `cli._offsets_read_on`).
    inside_groups.see(found, "hour", hours, list(range(len(owners))), False, frozenset(), True)
    zone = inside_groups.finished(found)
    assert zone is not None
    rules = [rule for rule in zone["sequences"] if rule["column"] == "hour"]  # type: ignore[union-attr]
    assert len(rules) == 1 and rules[0]["start"] == -1 and rules[0]["in_order"] is True, rules
    assert inside_groups.read_zone(zone, ["patient", "hour"]) is not None
    twin_owners, _twin_hours = _hourly(600, 2)
    # ...the twin's hours as the description draws them, within the real range (1 to 69 here): the starts are dealt
    # so no patient's count runs past the largest drawn (landing 40k, the outside review's item 5).
    scrambled = [f"{1 + (7 * row) % 69}" for row in range(len(twin_owners))]
    last = inside_groups.finishing(zone, {"patient": [f"P{owner}" for owner in twin_owners], "hour": scrambled}, 9)
    written = last["hour"]
    by_patient: "dict[int, list[int]]" = {}
    for owner, cell in zip(twin_owners, written):
        by_patient.setdefault(owner, []).append(int(cell))
    assert all(values == list(range(values[0], values[0] + len(values))) for values in by_patient.values())
    from_one = sum(1 for values in by_patient.values() if values[0] == 1) / len(by_patient)
    real_from_one = _share_from_one(owners, hours)
    assert abs(from_one - real_from_one) <= 0.02, (from_one, real_from_one)


def _starts_of(owners: "list[int]", hours: "list[str]") -> "dict[int, int]":
    first: "dict[int, int]" = {}
    for owner, cell in zip(owners, hours):
        first.setdefault(owner, int(cell))
    return first


def _share_from_one(owners: "list[int]", hours: "list[str]") -> float:
    first = _starts_of(owners, hours)
    return sum(1 for value in first.values() if value == 1) / len(first)


def test_the_offset_starts_are_dealt_in_proportion_and_fixed_by_the_seed() -> None:
    """The census's starts are dealt to the twin's persons by largest remainders, in an order of the seed: the same
    seed the same deal. MUTANT: the starts dealt in the persons' order (no hash) -- the first persons all start at 1."""
    from synthtwin import inside_groups

    rule: "dict[str, object]" = {"starts": [[1, 6], [5, 3], [9, 1]]}
    dealt = inside_groups.offset_starts(rule, 20, 4)
    assert sorted(dealt) == [1] * 12 + [5] * 6 + [9] * 2
    assert dealt == inside_groups.offset_starts(rule, 20, 4)
    assert dealt[:12] != [1] * 12
