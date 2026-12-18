"""Release 40i's outside review (gpt-6-astra, ultra; one pass on lane HIPAAFIX-2's head, REJECT, eight items), each fixed
with a case here, each case red on its mutant (the fix taken back).

(1) A list of many members filled a filter of real runs sized for the rows: every bit set, every key of every column
    read as real, and a value the filters held written as it was (`_runs_kept` sizes the filter for its runs, withholds
    it past `RUNS_MOST`; `_drawn_in_its_form` writes a value no draw keeps off the real EMPTY, never as it was).
(2) A real run inside a longer one: a ZIP code at the head of a nine-figure ZIP+4 code, a lot `LOT123` inside
    `XLOT123` or `LOT1234` (`run_readings`' heads, `_holds_a_real_run`'s widths).
(3) One run of nine figures, and figures inside an encoded run, kept no filter of their runs (`_runs_exposed`).
(4) A record an earlier release wrote kept the description's cells and lost release 40h's check against every other
    record-number column's real keys (`_described_kept`).
(5) A damaged map of runs raised ValueError, which the links zone does not read as damage (`_filter_holds`).
(6) The date driver's answered round, run once more after the record's refusal, wrote over the files of the round
    before it, and a real date they showed was read nowhere (`dates_in_disguise._round_files`).
(7) The screen's filter dropped every line holding the inside record's words, a column of that name among them
    (`unanswered_identifier_shapes._shared_screen`).
(8) Reading a cell's runs was quadratic in its runs (`run_readings` keeps a set beside its list).
"""

from __future__ import annotations

import pathlib
import random
import re
import time
import typing

import pytest

import dates_in_disguise
import test_safe_harbor_runs_inside as runs_cases
import unanswered_identifier_shapes as shapes
from synthtwin import inside_links, inside_text, parsing

ROWS = 20000
FLOOR = 11


def _entry(cells: "list[str]", zip_shaped: bool = False) -> "dict[str, object]":
    """The text zone's entry of a column of record numbers; ``zip_shaped`` a column the description holds for its ZIP
    codes (`cli._inside_record_written`'s `zip_held`)."""
    found = inside_text.entry_of(cells, inside_text.MODE_IDENTIFIER, [], list(range(len(cells))), FLOOR,
                                 zip_shaped=zip_shaped)
    assert found is not None
    return found


def _set_share(written: "dict[str, object]") -> float:
    """The share of a filter's bits that are set."""
    mapped = f"{written['map']}"
    return bin(int(mapped, 16)).count("1") / (len(mapped) * 4)


def _members(row: int) -> str:
    return ";".join(f"R{1000000 + 24 * row + member}" for member in range(24))


@pytest.fixture(scope="module")
def crowded() -> "dict[str, object]":
    """Codex's item 1: 24 different record numbers a row on 20,000 rows, 960,000 runs."""
    return _entry([_members(row) for row in range(ROWS)])


def test_item1_the_runs_filter_is_sized_for_its_runs(crowded: "dict[str, object]") -> None:
    runs = typing.cast("dict[str, object]", typing.cast("dict[str, object]", crowded["filter"])["runs"])
    assert isinstance(runs, dict) and int(f"{runs['bits']}") >= 16 * 960000
    assert _set_share(runs) < 0.5


def test_item1_mutant_a_filter_sized_for_the_rows_sets_every_bit(monkeypatch: pytest.MonkeyPatch) -> None:
    # The lane's sizing: as many places as rows, not runs.
    original = inside_text._runs_kept
    monkeypatch.setattr(inside_text, "_runs_kept", lambda cells, values, exposed, zip_shaped=False: (
        len(values), original(cells, values, exposed, zip_shaped)[1]))
    runs = typing.cast("dict[str, object]", typing.cast("dict[str, object]", _entry([_members(row) for row in range(ROWS)])["filter"])["runs"])
    assert _set_share(runs) > 0.99


def test_item1_past_the_cap_the_runs_are_withheld_and_the_column_kept_as_described(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(inside_text, "RUNS_MOST", 1000)
    cells = [_members(row) for row in range(200)] * 100
    entry = _entry(cells)
    assert typing.cast("dict[str, object]", entry["filter"])["runs"] == inside_text.RUNS_WITHHELD
    zone = inside_text.zone_of({"c": entry})
    assert inside_text.kept_as_described(zone, "c")
    # ...the description's own cells stand: none of them may be real (`runs_cases._stand_in` opens every run with 9).
    assert inside_text.write_column(zone, "c", runs_cases._stand_in(cells), 5) is None


def _exhausted_zone() -> "dict[str, object]":
    """Codex's item 1 end to end: column A's filter of runs with every bit set (as a filter sized for rows and filled
    with a list's members was), column B's description cells all `91816`, a real key of column C."""
    column_a = _entry([f"{52240 + 7 * (row % 40)}-{1000 + row % 9000}" for row in range(ROWS)])
    held = dict(typing.cast("dict[str, object]", column_a["filter"]))
    held["runs"] = {"bits": 4096, "hashes": 3, "map": "f" * 1024, "widths": []}
    column_a["filter"] = held
    column_b = _entry([f"{50000 + row % 4000}" for row in range(ROWS)])
    column_c = _entry([f"{91816 + 7 * row}" for row in range(ROWS)])
    return inside_text.zone_of({"a": column_a, "b": column_b, "c": column_c})


def test_item1_a_value_no_draw_keeps_off_the_real_is_written_empty() -> None:
    twin = inside_text.write_column(_exhausted_zone(), "b", ["91816"] * 200, 5)
    assert twin is not None
    assert "91816" not in twin
    assert set(twin) == {""}


def test_item1_mutant_the_value_as_it_was_is_a_real_key_of_another_column(monkeypatch: pytest.MonkeyPatch) -> None:
    # The lane's last guard: the value as it was where no draw was fresh.
    monkeypatch.setattr(inside_text, "_drawn_in_its_form", lambda writer, original: original)
    twin = inside_text.write_column(_exhausted_zone(), "b", ["91816"] * 200, 5)
    assert twin is None or set(twin) == {"91816"}


def _zip_mix(share_nine: float, share_hyphen: float) -> "tuple[list[str], set[str]]":
    draw = random.Random(40)
    zips = [f"{52240 + 7 * k}" for k in range(40)]
    cells = []
    for _row in range(ROWS):
        code = draw.choice(zips)
        roll = draw.random()
        if roll < share_nine:
            cells += [f"{code}{draw.randint(1000, 9999)}"]
        elif roll < share_nine + share_hyphen:
            cells += [f"{code}-{draw.randint(1000, 9999)}"]
        else:
            cells += [code]
    return cells, set(zips)


def _heads_real(twin: "list[str]", real: "set[str]") -> int:
    return sum(1 for cell in twin if re.fullmatch(r"[0-9]{9}", cell) and cell[:5] in real)


def _twin(cells: "list[str]", zip_shaped: bool = False) -> "list[str]":
    entry = _entry(cells, zip_shaped)
    twin = inside_text.write_column(inside_text.zone_of({"c": entry}), "c", runs_cases._stand_in(cells), 5)
    assert twin is not None
    return twin


def test_item2_a_nine_figure_cell_opens_with_no_real_zip_beside_hyphenated_ones() -> None:
    cells, real = _zip_mix(0.3, 0.3)
    twin = _twin(cells, True)
    assert _heads_real(twin, real) == 0
    assert sum(1 for cell in twin if re.fullmatch(r"[0-9]{9}", cell)) == sum(1 for cell in cells if re.fullmatch(r"[0-9]{9}", cell))


def test_item2_mutant_no_head_read_writes_real_zips_inside_nine_figures(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(inside_text, "ZIP_PLUS_FOUR_FIGURES", 99)
    cells, real = _zip_mix(0.3, 0.3)
    assert _heads_real(_twin(cells, True), real) > 0


def test_item2_a_real_lot_inside_a_longer_run_is_held() -> None:
    lots = [f"(10)LOT{100 + 7 * k}" for k in range(40)] + [f"(10)LOT{1000 + 7 * k}" for k in range(40)]
    entry = _entry([lots[row % len(lots)] for row in range(ROWS)])
    held = typing.cast("dict[str, object]", entry["filter"])
    assert "runs" in held
    assert inside_text.may_be_real(held, "(10)XLOT107")
    assert inside_text.may_be_real(held, "(10)LOT1079")
    assert not inside_text.may_be_real(held, "(10)LOT9999")


def test_item2_mutant_no_widths_read_lets_a_real_lot_stand_inside_a_longer_run() -> None:
    lots = [f"(10)LOT{100 + 7 * k}" for k in range(40)] + [f"(10)LOT{1000 + 7 * k}" for k in range(40)]
    entry = _entry([lots[row % len(lots)] for row in range(ROWS)])
    held = dict(typing.cast("dict[str, object]", entry["filter"]))
    runs = dict(typing.cast("dict[str, object]", held["runs"]))
    runs["widths"] = []
    held["runs"] = runs
    assert not inside_text.may_be_real(held, "(10)XLOT107")


def _encoded(draw: random.Random, firsts: "list[int]") -> str:
    return f"Ab{draw.choice(firsts)}/x{draw.randint(1000000, 9999999)}"


def test_item3_one_run_of_nine_figures_keeps_its_runs() -> None:
    cells, real = _zip_mix(1.0, 0.0)
    assert inside_text._runs_exposed(inside_text._run_key(inside_text.run_tokens(cells[0], "plain"), set())[0], True)
    assert _heads_real(_twin(cells, True), real) == 0


def test_item3_mutant_a_nine_figure_run_read_as_one_writes_real_zips(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(inside_text, "ZIP_PLUS_FOUR_FIGURES", 99)
    cells, real = _zip_mix(1.0, 0.0)
    assert _heads_real(_twin(cells, True), real) > 0


def test_item3_nine_figure_record_numbers_not_held_for_zip_codes_keep_their_layout() -> None:
    # THE OTHER DIRECTION: record numbers of nine figures, counting up or padded with noughts, are no ZIP+4 codes; read
    # so, their first five figures would fill their own room and every key would be written wider.
    for cells in ([f"{100000000 + row}" for row in range(ROWS)],
                  [f"{random.Random(row).randint(1, 999999):09d}" for row in range(ROWS)]):
        entry = _entry(cells)
        assert typing.cast("dict[str, object]", entry["filter"])["runs"] is None
        zone = inside_text.zone_of({"c": entry})
        assert not inside_text.kept_as_described(zone, "c")
        described = [f"9{cell[1:]}0" for cell in cells]
        twin = inside_text.write_column(zone, "c", described, 5)
        assert twin is not None and all(re.fullmatch(r"[0-9]{9}", cell) for cell in twin)
        assert not set(twin) & set(cells)


def test_item3_a_column_of_nine_figure_zip_codes_on_the_shipped_route(tmp_path: pathlib.Path) -> None:
    # A neutral name the reach does not read as a place, every cell ZIP+4 written without its hyphen beside three
    # `UNKNOWN`: held for its ZIP codes, its question open; release 40h wrote 1,912 of 19,997 cells opening with a real
    # ZIP code here, validate passing.
    draw = random.Random(11)
    zips = [f"{52240 + 7 * k}" for k in range(40)]
    cells = [f"{draw.choice(zips)}{draw.randint(1000, 9999)}" for _row in range(ROWS - 3)] + ["UNKNOWN"] * 3
    draw.shuffle(cells)
    folder = tmp_path / "pcode"
    folder.mkdir()
    table = folder / "pcode_long.csv"
    table.write_text("\n".join(["pid,pcode"] + [f"P{row:06d},{cell}" for row, cell in enumerate(cells)]) + "\n",
                     encoding="utf-8", newline="\n")
    with runs_cases._on_a_computer_of_its_own(tmp_path / "computer"):
        seen = shapes._profiled(folder, table, "pcode")
    assert list(runs_cases._places(tmp_path / "computer").private.glob(f"*{runs_cases.inside.SUFFIX}"))
    twin = [f"{cell}" for cell in typing.cast("list[object]", seen["twin"])]
    assert (seen["generate_exit"], _heads_real(twin, set(zips))) == (0, 0)
    assert sum(1 for cell in twin if re.fullmatch(r"[0-9]{9}", cell)) == ROWS - 3


def test_item3_figures_inside_an_encoded_run_keep_their_runs() -> None:
    draw = random.Random(52391)
    firsts = [52391 + 7 * k for k in range(40)]
    cells = [_encoded(draw, firsts) for _row in range(ROWS)]
    twin = _twin(cells)
    real = {f"{first}" for first in firsts}
    held = sum(1 for cell in twin if any(run in real for run in re.findall(r"(?<![0-9])[0-9]{5}(?![0-9])", cell)))
    assert held == 0


def test_item3_mutant_an_encoded_run_unread_writes_real_first_numbers(monkeypatch: pytest.MonkeyPatch) -> None:
    original = inside_text._runs_exposed
    monkeypatch.setattr(inside_text, "_runs_exposed",
                        lambda key, zip_shaped=True: original(key, zip_shaped) and not any(
                            part[1:2] in ("h", "b") for part in inside_text._parts_of(f"{key}") if part[:1] == inside_text._RUN))
    draw = random.Random(52391)
    firsts = [52391 + 7 * k for k in range(40)]
    cells = [_encoded(draw, firsts) for _row in range(ROWS)]
    twin = _twin(cells)
    real = {f"{first}" for first in firsts}
    assert sum(1 for cell in twin if any(run in real for run in re.findall(r"(?<![0-9])[0-9]{5}(?![0-9])", cell))) > 0


def _earlier_zone() -> "tuple[dict[str, object], list[str], set[str]]":
    """Codex's item 4: column A of 2,000 ZIP+4-like keys, its record written before the runs (no `runs`), and a column B
    whose real keys are A's description values."""
    cells = [f"{11000 + row % 2000}-{1000 + row % 2000}" for row in range(ROWS)]
    described = runs_cases._stand_in(cells)
    older = _entry(cells)
    older["filter"] = {key: value for key, value in typing.cast("dict[str, object]", older["filter"]).items()
                       if key != "runs"}
    column_b = _entry(sorted(set(described)) * (ROWS // len(set(described)) + 1))
    zone = inside_text.zone_of({"a": older, "b": column_b})
    return zone, described, {parsing.merged_key(value) for value in described}


def test_item4_an_earlier_record_keeps_every_key_of_another_column_off() -> None:
    zone, described, real_b = _earlier_zone()
    assert inside_text.kept_as_described(zone, "a")
    twin = inside_text.write_column(zone, "a", described, 5)
    assert twin is not None
    assert sum(1 for cell in twin if parsing.merged_key(cell) in real_b) == 0
    # ...one person a key: as many different values as the description's twin.
    assert len(set(twin)) == len(set(described))


def test_item4_mutant_the_description_s_cells_kept_whole_are_real_keys_of_another_column(
        monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(inside_text, "_described_kept", lambda writer, cells: None)
    zone, described, real_b = _earlier_zone()
    twin = inside_text.write_column(zone, "a", described, 5)
    written = described if twin is None else twin
    assert sum(1 for cell in written if parsing.merged_key(cell) in real_b) == ROWS


def test_item5_a_damaged_map_of_runs_is_a_damaged_record() -> None:
    real = _entry([f"{52240 + 7 * (row % 40)}-{1000 + row % 9000}" for row in range(ROWS)])
    held = dict(typing.cast("dict[str, object]", real["filter"]))
    held["runs"] = {"bits": 8, "hashes": 1, "map": "zz"}
    with pytest.raises(inside_text.TextError):
        inside_text.may_be_real(held, "12345-1")
    assert inside_links._guarded("12345-1", [held])


def test_item5_mutant_a_bare_int_raises_value_error(monkeypatch: pytest.MonkeyPatch) -> None:
    def holds(written: object, text: str) -> bool:
        mapped = f"{typing.cast('dict[str, object]', written)['map']}"
        return bool(int(mapped[0:2], 16) & 1)

    monkeypatch.setattr(inside_text, "_filter_holds", holds)
    with pytest.raises(ValueError):
        inside_text.may_be_real({"bits": 8, "hashes": 1, "map": "zz"}, "12345-1")


def _a_round_wrote_a_real_date(folder: pathlib.Path) -> "tuple[dict[str, dates_in_disguise.RealDates], list[tuple[str, str]]]":
    day = dates_in_disguise.DECODERS["iso-lead"]("1998-02-03")
    assert day is not None
    real = {"visit": dates_in_disguise.RealDates({day: {f"p{k}" for k in range(3)}}, {"1998-02-03"}, set(),
                                                 ("iso-lead",), False)}
    described = folder / "t-profile.json"
    described.write_text('{"columns": [{"name": "visit", "levels": [{"value": "1998-02-03"}]}]}', encoding="utf-8",
                         newline="\n")
    earlier = dates_in_disguise._round_files(folder, 0, ())
    # ...and the next round (the answered one, or its run once more after the record's refusal) writes over it.
    described.write_text('{"columns": [{"name": "visit", "levels": []}]}', encoding="utf-8", newline="\n")
    return real, earlier


def test_item6_the_date_driver_reads_each_round_s_files(tmp_path: pathlib.Path) -> None:
    real, earlier = _a_round_wrote_a_real_date(tmp_path)
    shown = dates_in_disguise.count_shown(real, tmp_path, "", (), tuple(earlier))["visit"]
    # ...the real day, published as an ISO date where the column's cells write it so: read off the round's own file.
    assert shown["other_forms"] == 1 and shown["where"] == ["round0-t-profile.json"]


def test_item6_mutant_the_last_round_s_files_alone_read_no_real_date(tmp_path: pathlib.Path) -> None:
    real, _earlier = _a_round_wrote_a_real_date(tmp_path)
    shown = dates_in_disguise.count_shown(real, tmp_path, "", ())["visit"]
    assert shown["other_forms"] == 0 and shown["days"] == 0 and shown["where"] == []


_NOTICE = ("The inside record (stays on this computer): '/home/inside/t-0a1b2c3d4e5f.str', 123456 bytes. "
           "synthtwin generate builds the twin from it.")
_COLUMN_LINE = "The column The inside record (stays on this computer) has real value 52240."


def test_item7_the_screen_keeps_a_line_that_names_the_record_only_in_passing() -> None:
    shared = shapes._shared_screen(f"{_NOTICE}\n{_COLUMN_LINE}")
    assert _COLUMN_LINE in shared
    assert "123456" not in shared and "0a1b2c3d4e5f" not in shared
    assert "synthtwin generate builds the twin from it." in shared


def test_item7_mutant_a_filter_on_the_words_anywhere_drops_the_column_s_line() -> None:
    dropped = "\n".join(line for line in f"{_NOTICE}\n{_COLUMN_LINE}".split("\n")
                        if not any(said in line for said in shapes._RECORD_LINES))
    assert _COLUMN_LINE not in dropped


def _timed(members: int) -> float:
    cell = ";".join(f"{100000 + member}" for member in range(members))
    started = time.perf_counter()
    found = inside_text.run_readings(cell)
    seconds = time.perf_counter() - started
    assert len(found) == members
    return seconds


def test_item8_a_cell_s_runs_are_read_in_linear_time() -> None:
    small = min(_timed(4000) for _ in range(3))
    large = min(_timed(32000) for _ in range(3))
    # Eight times the runs: linear reads about eight times as long, the lane's list sixty-four times.
    assert large < 24 * max(small, 1e-4)
