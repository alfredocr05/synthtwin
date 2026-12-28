"""No value a description joins into a band is written in the twin as it stands (landing 40m, plan P4-D611).

THE GAP. A column of numbers beside a person column whose values fewer than the floor's people hold is described with
each such value joined to the values beside it into a band the floor's people hold (lane MULTIROW-1, contract NF141),
and its evidence says so. The twin drawn from the inside record wrote those values all the same: release 40l's rerun
of the public perioperative record found a discharge code written in figures, read as a count, keeping its 10 codes
that 1 to 10 patients hold on 52 twin cells (a long table's keyed zone dealt the real census), and with lanes FIXH1
and FIXJ1 merged the description's twin's cells, dealt by the relations zone, held 4 of them on 1,967 cells. The rare
zone of lane FIXG1 (plan P4-D602) guards labels and text, never numbers (the owner's ruling of 2026-11-15: a number is
no label), so nothing stood guard over a value the description had itself joined.

THE RULE. The inside record's bands zone keeps, for each column the description bands in people, which real values it
joined and the value each band is written as -- read off the column's cells banded by the description's own rule
(`profile.values_banded_in_people` in the person columns it banded in: the subjects, a value's attachment and rows,
the band's value kept off every spelling of nothing; the outside review of release 40m, items 2 and 3). The finished
twin's cells holding a joined value are written as a band's value in the cell's own form -- its own band's value
where the column holds it nowhere else, else, in a column of bare numbers, a band value of its own sign and number of
whole figures the column does not hold, matched in the order of the values within that class, so the column keeps its
count of different values (release 40m's CI) -- after every step that writes a number of its own -- the rows within groups among them (item 4) -- and before every step that moves or places one
(`cli._banded_values_replaced`, switch `cli.BANDED_VALUES_GUARDED`); the column's outcome is measured again on its
finished cells (item 8, `generation.outcome_measured_again`).

THE COUNTERS (the same landing): a value is counted as the rule counts it -- its level, letter case and the spaces at
its ends folded (`parsing.folded`), as the description counts one. The public rerun's counter matched cells as
written: of its four counts, three (two medicine names, 30 cells; four code descriptions, 55; two device
descriptions, 692) were spellings of values 11 patients or more hold by content -- another letter case, spaces at an
end -- which the description publishes as variants of their level. `rare_values_shapes.rare_cells` counts by level.

Every table is invented at run time from a seed; nothing is committed. Counts only.
"""

from __future__ import annotations

import collections
import contextlib
import csv
import dataclasses
import io
import json
import pathlib
import random
import types
import typing

import pytest

import rare_values_shapes as S
from synthtwin import cli, generation, inside, inside_text, parsing, rendering

# -- 1. the record's entry: the values the description joined, and their band's value --------------------------------


def test_the_entry_reads_the_values_the_description_banded() -> None:
    """Each row whose cell the description's banding changed gives one pair, the value at its value (`9.0` is `9`), each
    value once; a row it left as written, a word and a blank give none. MUTANT: the entry built from the cells alone
    (every value few people hold joined to the nearest common one) -- the rule the outside review of release 40m found
    joining values the description leaves as written (item 2)."""
    cells = ["1", "9", "9.0", "12", "word", "", "40", "41"]
    banded = ["1", "15", "15", "15", "word", "", "40", "41"]
    entry = inside_text.banded_values_entry(cells, banded)
    assert entry == {"joined": [["9", "15"], ["12", "15"]], "comma": False, "affixed": False}
    assert inside_text.banded_values_entry(cells, cells) is None
    with pytest.raises(ValueError):
        inside_text.banded_values_entry(cells, banded[:-1])


def _subjects(persons: "list[int]") -> "tuple[list[str], list[list[str]], list[bool]]":
    return ["patient_key"], [[f"P{who}" for who in persons]], [True]


def test_a_top_code_s_mark_is_neither_joined_nor_written() -> None:
    """With an age's mark of 90 (a block the description top-codes there), `95` -- one patient's twelve rows -- is the
    top code's and neither joined nor written in place of one; `88` -- one patient's twelve rows -- is joined below the
    mark. MUTANT: the mark not handed to the description's rule -- `95` joined."""
    persons = [who for who in range(40) for _row in range(12)]
    cells = [f"{60 + who % 20}" for who in persons]
    cells[0:12] = ["88"] * 12
    cells[12:24] = ["95"] * 12
    block = {"name": "age", "role": "count", "top_coded": 90}
    banded = cli._banded_as_described(cells, block, "age", (False, False, 90), _subjects(persons), (), 11, None)
    assert banded is not None
    entry = inside_text.banded_values_entry(cells, banded)
    assert entry is not None
    keys = [pair[0] for pair in entry["joined"]]  # type: ignore[index, union-attr]
    values = [pair[1] for pair in entry["joined"]]  # type: ignore[index, union-attr]
    assert "88" in keys and "95" not in keys
    assert all(float(value) < 90 for value in values)


def test_a_declared_spelling_of_nothing_is_never_a_band_s_value() -> None:
    """The outside review of release 40m, item 3: ordinary values 100 to 129, sixteen `200` of one patient and the
    declared `9999` (eleven patients, `--missing-value`) -- the cells-alone rule joined `200` to `9999`, so a present
    `200` became a missing cell. Banded by the description's rule with the declared spelling, `200` joins a present
    value. MUTANT: the declared spellings not handed to the rule -- `200` written as `9999`."""
    persons = [who for who in range(60) for _row in range(16)]
    cells = [f"{100 + who % 30}" for who in persons]
    cells[0:16] = ["200"] * 16
    for who in range(40, 51):
        for row in range(who * 16, who * 16 + 16):
            cells[row] = "9999"
    block = {"name": "level", "role": "count"}
    banded = cli._banded_as_described(cells, block, "level", (False, False, 0), _subjects(persons), ("9999",), 11,
                                      None)
    assert banded is not None
    entry = inside_text.banded_values_entry(cells, banded)
    assert entry is not None
    assert ["200", "9999"] not in entry["joined"]  # type: ignore[operator]
    assert all(pair[1] != "9999" for pair in entry["joined"])  # type: ignore[union-attr]
    assert any(pair[0] == "200" for pair in entry["joined"])  # type: ignore[union-attr]


# -- 2. the finished twin's cells, in their own form -----------------------------------------------------------------


def test_a_joined_value_is_written_as_its_band_s_value_in_the_cell_s_own_form() -> None:
    """The cell keeps the text either side of its number, its decimal comma and its decimals where the value needs no
    more; a made-up value no real cell holds, a word and a blank stand. MUTANT: the written value at its own decimals
    -- `9.0` written `20`."""
    zone = inside_text.bands_zone_of({"code": {"joined": [["9", "20"], ["12", "20.5"]], "comma": False,
                                               "affixed": False},
                                      "dose": {"joined": [["1.25", "3.5"]], "comma": True, "affixed": True}})
    assert inside_text.banded_columns(zone) == ("code", "dose")
    written = inside_text.banded_values_replaced(zone, "code", ["9", "9.0", " 12", "13", "word", "", "20"])
    assert written == ["20", "20.0", " 20.5", "13", "word", "", "20"]
    assert inside_text.banded_values_replaced(zone, "dose", ["1,25 mg", "1,250 mg", "4 mg"]) == [
        "3,50 mg", "3,500 mg", "4 mg"]
    assert inside_text.banded_values_replaced(zone, "code", ["13", "20"]) is None
    assert inside_text.banded_values_replaced(zone, "other", ["9"]) is None
    with pytest.raises(inside_text.TextError):
        inside_text.banded_values_replaced({"version": 99, "columns": {}}, "code", ["9"])


# Each joined value and its band's value: `w` and `v` columns of bare numbers, `dose` a number beside its unit.
_ONE_FOR_ONE = {
    "w": {"joined": [
        ["10", "11"], ["12", "11"], ["14", "15"], ["16", "15"], ["17", "18"], ["19", "18"], ["21", "22"], ["23", "22"],
        ["25", "26"], ["27", "26"], ["13.4", "13.5"], ["13.6", "13.5"], ["-5", "-6"], ["-7", "-6"], ["5", "6"],
        ["7", "6"], ["1", "3"], ["2", "3"],
    ], "comma": False, "affixed": False},
    "v": {"joined": [["12", "13"], ["14", "13"], ["19", "20"], ["21", "20"], ["11", "10"], ["15", "16"], ["17", "16"]],
          "comma": False, "affixed": False},
    "dose": {"joined": [["1", "3"], ["2", "4"], ["8", "9"]], "comma": False, "affixed": True},
}


@pytest.mark.parametrize(("column", "cells", "written"), [
    # `25` (band 26, which the column holds) takes `22`, the free band value of two figures nearest it below `26` --
    # `11`, `15` and `18`, farther, are set aside -- and `27`, above `26`, finds none before the column's highest and
    # keeps `26`, never written past it
    ("w", ["25", "27", "26", "8"], ["22", "26", "26", "8"]),
    # `12` (band 11, held) takes `15`, never `13.5`, nearer but a decimal neither cell writes; `10`, below `11`, finds
    # none there and keeps `11`
    ("w", ["12", "12.0", "10", "11", "20"], ["15", "15.0", "11", "11", "20"]),
    # each joined value takes its own band's value first, where the column does not hold it
    ("w", ["19", "21", "29"], ["18", "22", "29"]),
    # `14` and `21` (bands 13 and 20, which `12` and `19` took first): band values matched in order (`10`, `16`),
    # not the nearest taken from the lowest (`16`, then `10`); no number another cell holds lies between them
    ("v", ["8", "12", "14", "19", "21", "30"], ["8", "13", "10", "20", "16", "30"]),
    # a negative number takes no positive band value (`3`, `6`): it keeps its own band's value, one value fewer
    ("w", ["-5", "-6", "8"], ["-6", "-6", "8"]),
    # a number of two figures takes no band value of one (`6`, free between `4` and `11`): it keeps its own
    ("w", ["4", "11", "10"], ["4", "11", "11"]),
    # `6e0` holds 6, so `5` (band 6) takes the free `3`...
    ("w", ["6e0", "5", "0"], ["6e0", "3", "0"]),
    # ...and `7`, above the 6 that `6e0` holds, is never written past it as `3`
    ("w", ["6e0", "7", "0"], ["6e0", "6", "0"]),
    # beside its unit a joined value keeps its own band's value, never another band's: not `9.0 mg`...
    ("dose", ["1.0 mg", "3.0 mg", "10 mg"], ["3.0 mg", "3.0 mg", "10 mg"]),
    # ...nor `3.0 mg`, free between the `0 mg` and the `4.0 mg` beside `2.0 mg`
    ("dose", ["2.0 mg", "4.0 mg", "0 mg", "10 mg"], ["4.0 mg", "4.0 mg", "0 mg", "10 mg"]),
    # no free band value inside the column's own extremes: `11`, its highest, keeps `10` (never `13`, `16` or `20`)
    ("v", ["10", "11"], ["10", "10"]),
    # THE VISIT TABLE'S SHAPE (release 40m2's CI): the one free band value of two figures, `11`, lies past four numbers
    # the column holds; `23` (band 22, held) keeps `22` and is never written down past them
    ("w", ["8", "13.5", "15", "18", "22", "23"], ["8", "13.5", "15", "18", "22", "22"]),
])
def test_each_joined_value_takes_a_band_value_of_its_own_so_the_count_of_different_values_stands(
    column: str, cells: "list[str]", written: "list[str]"
) -> None:
    """Release 40m's CI: written each as its own band's value, the health zoo's table of day numbers drawn from the
    inside record had a weight's 91 joined values fall onto band values the twin already held -- 155 different values
    (the count its description publishes) became 125, and validate missed the count three times on every platform.
    Each joined value now takes its own band's value where the column holds that number nowhere else; in a column of
    bare numbers the rest are matched in order to the band values the column neither holds nor gave, of their own sign
    and number of whole figures, inside its extremes and of no more decimals than their cells, and -- release 40m2's
    CI, the visit table of tests/test_long_tables_tied.py, whose severity's mean fell 3.6 when its joined values were
    matched to band values free only in its lower tail -- only between the two numbers the column's other cells hold
    beside it, so no value is written past a number another cell holds; only where none is left does one keep its
    band's value; beside a unit each keeps its own. MUTANTS (each red here): each written as its own band's value
    (release 40m's rule); a band value's decimals unread; the extremes unread; the own band's value not taken first;
    the nearest free band value taken from the lowest; no band value set aside; a joined value kept where none is
    left; the sign unread; the figures unread; a held number read by its plain spelling alone (`6e0` unread); another
    band's value given beside a unit (the outside review of release 40m1, items 1 to 3); the stretch unread (release
    40m1's matching across the whole column); a number written in another spelling not counted between (`6e0`'s place
    unread)."""
    zone = inside_text.bands_zone_of(_ONE_FOR_ONE)
    assert inside_text.banded_values_replaced(zone, column, cells) == written
    joined = {parsing.exact_of_spelling(pair[0]) for pair in _ONE_FOR_ONE[column]["joined"]}  # type: ignore[index]
    assert not [cell for cell in written if parsing.exact_of_spelling(parsing.trimmed(cell).removesuffix(" mg")) in joined]


# A number of more figures than Python reads at once (4,300 by default): a declared missing marker the twin writes as
# the real column writes it (release 40m3's outside review, item 1).
_LONG_FRACTION = "1." + "1" * 4300
_LONG_WHOLE = "2" + "0" * 4400


def test_a_number_of_thousands_of_figures_is_read_and_the_joined_values_are_still_written() -> None:
    """Release 40m3's outside review, item 1: a column holding `1.111...` (4,300 figures after its point) stopped the
    rewrite of every column -- reading its place raised, and the command kept the twin as drawn, its joined values
    written as they stand. Now its place is read from the figures above the twelfth decimal, and a whole number of
    4,401 figures is read a piece at a time; the joined values are written as band values and the long cells stand.
    MUTANTS: the figures read whole (`int`) -- each raises; the place of a long fraction read from all its figures --
    the case raises."""
    assert inside_text._band_between(parsing.exact_of_spelling(_LONG_FRACTION)) == 2 * 1_111_111_111_111 + 1
    assert inside_text._band_order(_LONG_WHOLE) > inside_text._band_order("9" * 4300)
    assert inside_text._band_between(("plain", _LONG_WHOLE)) == 2 * inside_text._band_order(_LONG_WHOLE)
    zone = inside_text.bands_zone_of(_ONE_FOR_ONE)
    cells = [_LONG_FRACTION, "25", "26", "27", "8", _LONG_WHOLE]
    assert inside_text.banded_values_replaced(zone, "w", cells) == [_LONG_FRACTION, "22", "26", "26", "8", _LONG_WHOLE]


def test_where_the_matching_cannot_be_worked_out_each_joined_value_takes_its_own_band_s_value(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Release 40m3's outside review, item 1: no failure of the matching may leave a joined value written as it stands;
    the rule falls back to release 40m's, each joined value at its own band's value. MUTANT: no fallback -- the call
    raises and the command keeps the twin as drawn."""

    def failing(*_arguments: object) -> object:
        raise ArithmeticError("a matching that cannot be worked out")

    monkeypatch.setattr(inside_text, "_band_targets", failing)
    zone = inside_text.bands_zone_of(_ONE_FOR_ONE)
    assert inside_text.banded_values_replaced(zone, "w", ["25", "27", "26", "8"]) == ["26", "26", "26", "8"]


# -- 3. through the command: a code in figures read as a count, banded in people -------------------------------------


def _coded_table() -> "tuple[list[str], list[list[str]], list[str]]":
    """20,000 rows of 1,250 patients (16 rows each): a code written in figures that the description reads as a count,
    its common codes 0 to 50 and ten codes 1 to 5 patients hold (12 rows each) inside its range, beside a label.
    Returns the header, the rows and the joined codes."""
    draw = random.Random(20261215)
    owner = [who for who in range(S.PEOPLE) for _row in range(S.ROWS_A_PERSON)]
    rows_of: "dict[int, list[int]]" = collections.defaultdict(list)
    for row, who in enumerate(owner):
        rows_of[who].append(row)
    common = [0, 1, 2, 3, 4, 5, 6, 7, 8, 15, 20, 26, 27, 28, 29, 30, 31, 40, 50]
    weights = [6, 1, 1, 40, 1, 8, 1, 1, 1, 30, 2, 1, 1, 1, 1, 1, 1, 1, 1]
    code = [str(draw.choices(common, weights)[0]) for _row in range(S.ROWS)]
    joined = []
    for k, value in enumerate((9, 10, 11, 12, 13, 16, 17, 21, 22, 24)):
        joined += [str(value)]
        for who in draw.sample(range(S.PEOPLE), 1 + k % 5):
            for row in rows_of[who][:12]:
                code[row] = str(value)
    group = [draw.choice(("A", "B", "C")) for _row in range(S.ROWS)]
    header = ["patient_key", "disp_number", "group_label"]
    return header, [[f"P{100000 + owner[row]}", code[row], group[row]] for row in range(S.ROWS)], joined


def _run(folder: pathlib.Path, header: "list[str]", rows: "list[list[str]]", stem: str = "coded") -> "dict[str, object]":
    """Describe with nobody at the keyboard, every question answered as a careful person would (the code names nobody;
    every number column on the checklist kept a measurement, so the code stays read as a count), then generate with
    the inside record on."""
    folder.mkdir(parents=True, exist_ok=True)
    table = folder / f"{stem}.csv"
    with open(table, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)
    out = folder / "out"
    out.mkdir(exist_ok=True)
    questions = out / f"{stem}-questions.json"
    declared = ["--person", "patient_key"]
    exits: "list[int]" = []
    asked = cli._there_is_somebody_to_ask
    cli._there_is_somebody_to_ask = lambda: False
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            exits += [cli.main(["profile", f"{table}", "--out-dir", f"{out}", "--replace", "--replace-description"]
                               + declared)]
            for round_ in range(6):
                if not questions.is_file():
                    break
                document = json.loads(questions.read_text(encoding="utf-8"))
                listed = document["checklist"]["columns"] if isinstance(document.get("checklist"), dict) else []
                open_ = [entry for entry in document.get("asked", []) + listed
                         if not f"{entry.get('your_answer') or ''}"]
                if not open_:
                    break
                for entry in open_:
                    offered = [f"{choice['answer']}" for choice in entry.get("answers_you_can_give", [])]
                    entry["your_answer"] = next(word for word in ("measurement", "no", "keep") if word in offered)
                given = folder / f"answers-{round_ + 1}.json"
                given.write_text(json.dumps(document), encoding="utf-8", newline="\n")
                exits += [cli.main(["profile", f"{table}", "--out-dir", f"{out}", "--replace", "--replace-description",
                                    "--answers", f"{given}"] + declared)]
            exits += [cli.main(["generate", f"{out / f'{stem}-profile.json'}", "--out-dir", f"{out}", "--seed", "0",
                                "--replace"])]
    finally:
        cli._there_is_somebody_to_ask = asked
    with open(out / f"{stem}-twin.csv", encoding="utf-8", newline="") as handle:
        twin = list(csv.reader(handle))
    return {"exits": exits, "twin": twin, "profile": json.loads((out / f"{stem}-profile.json").read_text("utf-8")),
            "report": (out / f"{stem}-twin-report.txt").read_text(encoding="utf-8")}


@pytest.fixture(scope="module")
def coded(tmp_path_factory: pytest.TempPathFactory) -> "dict[str, object]":
    """The coded table described and generated through the command, the inside record on, in its own folder."""
    header, rows, joined = _coded_table()
    folder = tmp_path_factory.mktemp("coded")
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(cli, "_INSIDE_RECORD_SHIPPED", True)
        # ...`raising=False`, so the cases read release 40l's code too (no switch there), as their red runs did.
        patch.setattr(cli, "BANDED_VALUES_GUARDED", True, raising=False)
        patch.setattr(inside, "default_places", lambda: S.places(folder))
        result = _run(folder, header, rows)
    return {"rows": rows, "joined": joined, "result": result, "folder": folder}


def _cells(result: object, name: str) -> "list[str]":
    assert isinstance(result, dict)
    twin = result["twin"]
    assert isinstance(twin, list)
    place = twin[0].index(name)
    return [row[place] for row in twin[1:]]


def _expected_pairs(rows: "list[list[str]]") -> "list[list[str]]":
    """The pairs the description's own rule gives the coded column: its cells banded in the patients."""
    from synthtwin import profile

    keys = profile.subject_keys([row[0] for row in rows], ())
    cells = [row[1] for row in rows]
    banded = profile.values_banded_in_people(cells, frozenset(), False, [keys], [True], 11, None, False, None)
    assert banded is not None
    entry = inside_text.banded_values_entry(cells, banded)
    assert entry is not None
    return typing.cast("list[list[str]]", entry["joined"])


def test_the_record_holds_the_values_the_description_joined(coded: "dict[str, object]") -> None:
    """The description reads the code as a count banded in people, and the record's bands zone holds exactly the values
    the description's own rule joined, each with its band's written value. MUTANT: `cli._banding_of` reads no column
    -- no zone; MUTANT: the entry built from the cells alone (the outside review of release 40m, item 2)."""
    result = coded["result"]
    assert isinstance(result, dict) and set(result["exits"]) <= {0, 1, 3}, result  # type: ignore[arg-type]
    profile = result["profile"]
    assert isinstance(profile, dict)
    block = next(each for each in profile["columns"] if each["name"] == "disp_number")
    assert block["role"] == "count" and block["detection_evidence"].startswith(
        "this table has several rows a person, and some values of this column are held by fewer people")
    folder = coded["folder"]
    rows = coded["rows"]
    assert isinstance(folder, pathlib.Path) and isinstance(rows, list)
    zones = _record_of(folder)["zones"]
    assert isinstance(zones, dict)
    assert zones[inside_text.BANDS_ZONE]["columns"]["disp_number"]["joined"] == _expected_pairs(rows)


def _injected(coded: "dict[str, object]") -> "tuple[typing.Any, typing.Any, dict[str, object], list[str], set[str]]":
    """The coded table's twin drawn from its record with every joined value the description does not write as its own
    band's value dealt onto rows of the code, as release 40l's keyed zone dealt the real census: the loaded description,
    the twin, the record, the rows' cells before, and the values so written."""
    from synthtwin import contract, twinstore

    folder = coded["folder"]
    rows = coded["rows"]
    assert isinstance(folder, pathlib.Path) and isinstance(rows, list)
    loaded = contract.load_profile(f"{folder / 'out' / 'coded-profile.json'}")
    record = _record_of(folder)
    twin = generation.generate_inside(loaded, record, 0)
    place = list(twin.names).index("disp_number")
    pairs = _expected_pairs(rows)
    written = {pair[0] for pair in pairs} - {pair[1] for pair in pairs}
    assert twin.held_columns is not None and written
    cells = twinstore.column_cells(twin.held_columns[place])
    values = sorted(written, key=float)
    for row in range(0, len(cells), 97):
        cells[row] = values[(row // 97) % len(values)]
    held = list(twin.held_columns)
    held[place] = twinstore.held_column(cells)
    return loaded, dataclasses.replace(twin, held_columns=tuple(held)), record, cells, written


def _finished(loaded: "typing.Any", twin: "typing.Any", record: "dict[str, object]",
              monkeypatch: pytest.MonkeyPatch) -> "list[str]":
    """The twin taken through the command's finishing steps (`cli._twin_drawn`), the draw handing ``twin``."""
    from synthtwin import twinstore

    monkeypatch.setattr(generation, "generate_inside", lambda loaded, record, seed: twin)
    # ...THE FEW-VALUES ZONE OFF (lane L, plan P4-D612): the coded column has a code list's shape, so that zone writes
    # again, after this rule, every number the draw made up and every code fewer than 11 patients hold; these cases
    # measure this rule alone (`tests/test_codes_written_in_figures.py` measures the two together). `raising=False`,
    # so the cases read release 40m3's code too (no switch there).
    monkeypatch.setattr(cli, "FEW_VALUES_GUARDED", False, raising=False)
    finished, _drawn = cli._twin_drawn("coded-profile.json", loaded, record, 0)
    assert finished.held_columns is not None
    return twinstore.column_cells(finished.held_columns[list(finished.names).index("disp_number")])


def test_a_joined_value_any_zone_writes_is_written_as_its_band_s_value(
    coded: "dict[str, object]", monkeypatch: pytest.MonkeyPatch
) -> None:
    """Every joined value a zone deals onto the twin's rows (as release 40l's keyed zone dealt the real census: 52
    cells of rare discharge codes) is written as its band's value by the finishing steps; every row that held another
    value holds it still. MUTANT: the rewrite's call taken out of the finishing steps; MUTANT: the switch off."""
    loaded, twin, record, before, written = _injected(coded)
    after = _finished(loaded, twin, record, monkeypatch)
    assert not [cell for cell in after if cell in written]
    for one, two in zip(before, after):
        assert one == two or one in written


def test_with_the_guard_off_the_joined_values_stand(coded: "dict[str, object]", monkeypatch: pytest.MonkeyPatch) -> None:
    """The control: the switch off leaves the dealt values as they stand (release 40l's twin), so the case above
    measures the rewrite and not the table."""
    loaded, twin, record, _before, written = _injected(coded)
    monkeypatch.setattr(cli, "BANDED_VALUES_GUARDED", False, raising=False)
    after = _finished(loaded, twin, record, monkeypatch)
    assert [cell for cell in after if cell in written]


def test_the_record_keeps_only_the_banded_column_and_values() -> None:
    """The zone is written for a column the description bands in people and none other: a label, a count every value
    of which the floor's people hold, and a column a year's top code describes keep none (`cli._banding_of`)."""
    from synthtwin import taxonomy

    banded = taxonomy.rendered(taxonomy.EVIDENCE_BANDED_IN_PEOPLE, ())
    assert cli._banding_of({"name": "a", "role": "count", "detection_evidence": banded}, {}) == (False, False, 0)
    assert cli._banding_of({"name": "a", "role": "affixed_number", "detection_evidence": banded},
                           {"forced_decimal_commas": ["a"]}) == (True, True, 0)
    assert cli._banding_of({"name": "a", "role": "count", "detection_evidence": banded, "top_coded": 90}, {}) == (
        False, False, 90)
    assert cli._banding_of({"name": "a", "role": "count", "detection_evidence": "whole numbers"}, {}) is None
    assert cli._banding_of({"name": "a", "role": "categorical", "detection_evidence": banded}, {}) is None
    assert cli._banding_of({"name": "a", "role": "count", "detection_evidence": banded, "top_coded_year": 1937},
                           {}) is None


def test_the_rewrite_runs_after_the_rows_within_groups(monkeypatch: pytest.MonkeyPatch) -> None:
    """The outside review of release 40m, item 4: the rows within groups write a group's line numbers again, so a
    joined `11` (one patient's stays of eleven rows) came back after a rewrite run before them. The rewrite runs after
    them: a `11` the groups step writes is written as `10`. MUTANT: the rewrite first of the finishing steps."""
    from synthtwin import twinstore

    zone = inside_text.bands_zone_of({"line": {"joined": [["11", "10"]], "comma": False, "affixed": False}})
    record: "dict[str, object]" = {"zones": {inside_text.BANDS_ZONE: zone}}
    twin = generation.Twin(names=("line",), write_header=True, n_rows=3, columns=(), rows=(), outcomes=(),
                           deviations=(), approximations=(), remarks=(), words_drawn=0, seed=0,
                           held_columns=(twinstore.held_column(["1", "2", "3"]),))

    def through(twin: object, *rest: object) -> object:
        return twin

    def grouped(twin: "generation.Twin", *rest: object) -> "generation.Twin":
        return dataclasses.replace(twin, held_columns=(twinstore.held_column(["1", "11", "11"]),))

    for name in ("_long_numbers_moved", "_gaps_tied_again", "_identities_held", "_bounds_held", "_durations_placed",
                 "_clocks_linked", "_members_written", "_rare_values_replaced", "_relation_bounds_held"):
        monkeypatch.setattr(cli, name, through)
    monkeypatch.setattr(cli, "_groups_held", grouped)
    monkeypatch.setattr(generation, "top_category_held", lambda loaded, held, names: (held, []))
    monkeypatch.setattr(generation, "generate_inside", lambda loaded, record, seed: twin)
    loaded = types.SimpleNamespace(relationships=types.SimpleNamespace(grain=None), columns=())
    finished, _drawn = cli._twin_drawn("description.json", loaded, record, 7)
    assert finished.held_columns is not None
    assert twinstore.column_cells(finished.held_columns[0]) == ["1", "10", "10"]


def _spread_table() -> "tuple[list[str], list[list[str]]]":
    """The outside review of release 40m, item 2: 20,000 rows of 1,250 patients (16 rows each); `10` and `30` each fill
    one patient's rows, `1000` and `30000` each eleven patients' rows, and the other 19,616 cells are different whole
    numbers. The description joins the 32 cells of `10` and `30` alone."""
    draw = random.Random(20261216)
    owner = [who for who in range(S.PEOPLE) for _row in range(S.ROWS_A_PERSON)]
    values = draw.sample(range(40, 900000), S.ROWS)
    cells = [f"{value}" for value in values]
    for row in range(S.ROWS):
        who = owner[row]
        if who == 0:
            cells[row] = "10"
        elif who == 1:
            cells[row] = "30"
        elif 2 <= who < 13:
            cells[row] = "1000"
        elif 13 <= who < 24:
            cells[row] = "30000"
    return ["patient_key", "measure"], [[f"P{100000 + owner[row]}", cells[row]] for row in range(S.ROWS)]


def test_only_the_values_the_description_joined_are_in_the_entry() -> None:
    """Item 2: the cells-alone rule joined every value fewer than 11 patients hold -- here the 19,616 different values
    one patient each holds on one row, which the description's rule leaves as written (they are not the patient's own
    fact and stand on fewer than 11 rows); the reviewer's twin of such a column had 19,442 cells rewritten, 19,618
    different values -> 280. Banded by the description's rule, the entry holds `10` and `30` (each one patient's 16
    rows) and the few values their two bands take after them until each band holds 11 patients: tens of cells, not
    tens of thousands. MUTANT: the entry built from the cells alone."""
    header, rows = _spread_table()
    persons = [int(row[0][1:]) for row in rows]
    cells = [row[1] for row in rows]
    block = {"name": header[1], "role": "count"}
    banded = cli._banded_as_described(cells, block, header[1], (False, False, 0), _subjects(persons), (), 11, None)
    assert banded is not None
    entry = inside_text.banded_values_entry(cells, banded)
    assert entry is not None
    keys = [pair[0] for pair in entry["joined"]]  # type: ignore[union-attr]
    assert "10" in keys and "30" in keys and len(keys) <= 24, keys
    changed = sum(1 for one, two in zip(cells, banded) if one != two)
    assert 32 <= changed <= 60, changed


def _record_of(folder: pathlib.Path) -> "dict[str, object]":
    found = sorted(pathlib.Path(folder, "installation", "synthtwin", "inside").glob("*.synthtwin-inside"))
    assert found
    return inside.load_record(found[-1])


def test_the_report_measures_the_column_again_on_its_finished_cells(coded: "dict[str, object]") -> None:
    """Item 8: the rewrite kept the outcome of the cells before it (the report said a mean of 12,220.9 where the twin
    held 29,470.1). The rewritten column's outcome is measured again on its finished cells: its counts are those cells'
    own, and every approximated fact is the generator's measurement of them. MUTANT: the outcome kept as it stood."""
    from synthtwin import twinstore

    loaded, before, record, _cells_before, _written = _injected(coded)
    after = cli._banded_values_replaced(before, loaded, record)
    place = list(after.names).index("disp_number")
    assert after.held_columns is not None
    cells = twinstore.column_cells(after.held_columns[place])
    outcome = after.outcomes[place]
    present = [cell for cell in cells if cell.strip()]
    assert (outcome.n_present, outcome.n_distinct) == (len(present), len(set(present)))
    assert cells != twinstore.column_cells(before.held_columns[place])  # type: ignore[index]
    again = generation.outcome_measured_again(loaded, before.outcomes[place], place, cells)
    assert outcome.approximations == again.approximations
    assert generation.INSIDE_BANDED_NOTE in [remark.note for remark in outcome.remarks]
    # ...AND THE REPORT PRINTS THAT MEASUREMENT (release 40m3): the twin's own lists, which the report prints and
    # counts, hold the column's new entries and no old one; every other column's entries stand, in their order.
    # MUTANT: the twin's lists kept as they stood (release 40m2's report of the visit table: a severity's mean of
    # 45.19 inside its window where the twin held 41.62).
    assert tuple(each for each in after.approximations if each.column == "disp_number") == again.approximations
    assert tuple(each for each in after.deviations if each.column == "disp_number") == again.deviations
    assert again.approximations != tuple(each for each in before.approximations if each.column == "disp_number")
    assert ([each for each in after.approximations if each.column != "disp_number"]
            == [each for each in before.approximations if each.column != "disp_number"])
    assert ([each for each in after.deviations if each.column != "disp_number"]
            == [each for each in before.deviations if each.column != "disp_number"])
    assert rendering.report(loaded, after).count(f"the twin holds {again.approximations[0].achieved}") >= 1


def test_a_column_s_entries_are_replaced_in_its_own_place() -> None:
    """The twin's list keeps every other column's entries in their order; a column's new entries stand where its first
    old one stood, and a column that had none stands before the first entry of a later column. MUTANT: the new
    entries appended at the end."""
    entry = types.SimpleNamespace
    entries = (entry(column="a", n=1), entry(column="b", n=2), entry(column="b", n=3), entry(column="d", n=4))
    fresh = {"b": (entry(column="b", n=9),), "c": (entry(column="c", n=8),)}
    out = cli._column_entries_replaced(entries, fresh, ["a", "b", "c", "d"])
    assert [(each.column, each.n) for each in out] == [("a", 1), ("b", 9), ("c", 8), ("d", 4)]
    assert cli._column_entries_replaced(entries, {}, ["a", "b", "c", "d"]) == entries
    assert [each.n for each in cli._column_entries_replaced(entries, {"e": ()}, ["a", "b", "d", "e"])] == [1, 2, 3, 4]


# -- 4. the counters count a value as the rule does ------------------------------------------------------------------


def test_the_sweep_counts_a_value_by_its_level_as_the_rule_does() -> None:
    """`Pump A` is written so by 9 people and `PUMP A ` by 4: one value 13 people hold, never rare; `Rare b` (2 people)
    is rare in every spelling. A twin cell `PUMP A ` is a spelling of a common value -- the description publishes it
    as a variant of its level -- and is not counted; `rare B` is. MUTANT: the counter matching cells as written
    counts `PUMP A ` (4 people wrote it so) as rare."""
    real = [[f"P{who}", "Pump A"] for who in range(9)] + [[f"P{who}", "PUMP A "] for who in range(9, 13)] + [
        [f"P{who}", "Rare b"] for who in range(13, 15)] + [[f"P{who}", "Other"] for who in range(15, 40)]
    twin = [["patient_key", "device"]] + [["X", "PUMP A "]] * 5 + [["X", "rare B"]] * 3 + [["X", "Other"]] * 4
    result = {"header": ["patient_key", "device"], "real": real, "twin": twin, "spec": {"person": "patient_key"}}
    cells, values, common = S.rare_cells(result, "device")
    assert (cells, values) == (3, 1)
    assert common == 9
    assert parsing.folded("PUMP A ") == parsing.folded("Pump A")
