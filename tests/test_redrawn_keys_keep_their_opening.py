"""Lane K of release 40m2: a record number the inside record writes keeps what its description fixes in every value.

THE OWNER'S 2,000,000-ROW TEST (release 40l, 2,000,000 rows by 50 columns, run 2026-12-15) ended NOT PASSED on one
obligation of 2,493: `identifier.layout_prefixes` of the record-number column `code` (`C` and six to eight figures,
one a row): every present cell opens with the published prefix. Reproduced on that column alone beside a label: at
2,000,000 rows 674 of its 2,000,000 twin cells opened with another capital letter (every one of the 25), validate
exit 3; at 1,000,000 rows none did; at 1,048,577 rows one did and at 1,048,576 none.

THE CAUSE. Each such key reads as one hexadecimal run, which another key may be read in, so the text zone keeps a
filter of the column's real runs, two a key (`inside_text.run_readings`: its figures, and its letter with them), and
past `inside_text.RUNS_MOST` different runs (2,097,152: from 1,048,577 keys of this kind) it withholds that filter
(lane HIPAAFIX-2, release 40i) and keeps the description's own cells (`_described_kept`), drawing again in its own
form each one a filter of real keys may hold (`_drawn_in_its_form`) -- each letter any letter of its case, each figure
any figure. The description's twin had written every value with the published `C`; the values drawn again kept none
of it. Under the cap the column is written in its real layout, which keeps the characters every real key holds at a
place, so the suite's 20,000-row tables never met the draw; release 40h, before the runs filter, writes none.

THE FIX (`generation._fixed_in_every_value`, `inside_text._kept_places`, `_opening_for`, `_fixed_by_the_description`):
the generator hands the text zone what the description fixes in every value -- its openings as it scopes them
(`layout_prefixes`: the column's, or each layout's; letters or a UID's root), its layouts' convention, and whether
every value is a whole number -- and (a) a value drawn again keeps the opening published for it, and a whole number's
noughts after its point, widened, where it must be, before them; never every place of it. (b) The outside review
(one pass, REJECT, three items, each fixed here): a run lying wholly inside those kept places is the description's own
published text, held by every real key it governs, so it is not asked of a filter of real runs -- asked, a UID root
holding an arc of five figures made every key the zone drew a real run's: the column's 20,000 twin values all written
off their published root at 20,000 rows on release 40m1 (validate exit 3, no cap passed), and a value drawn again
empty with the first form of this lane (item 1); the opening is the one published for the value's own layout, never
another layout's longer one, which fixed every place of `R-ZZ` (item 2); and it is looked up, never walked, so the work
is bounded by the value's length (item 3). Every whole key is still asked of every filter of whole keys, every way it
is one person, so what is kept off the real stands as it was.

THE CASES scale the runs cap down rather than the table up where they need it: `RUNS_MOST` set to the 20,000-row
column's runs less one, so the column passes it as the owner's column of 2,000,000 keys passed 2,097,152, on the
shipped route (profile, inside record, generate, validate) in seconds. Red on release 40m1's code: the shipped case
(3,852 of 20,000 cells off the opening, validate exit 3) and the UID root's (20,000 of 20,000, exit 3); each mutant red.
"""

from __future__ import annotations

import csv
import json
import pathlib
import re
import typing

import pytest

import test_safe_harbor_runs_inside as runs_cases
import unanswered_identifier_shapes as shapes
from synthtwin import cli, generation, inside_text, parsing

ROWS = 20000
FLOOR = 11
SEED = 5
PLAIN = parsing.LAYOUT_PLAIN
ROOT = "1.2.840.54321.2.55.3."


def _runs(cells: "list[str]") -> int:
    """How many different runs a column's cells hold, as `inside_text._runs_kept` counts them."""
    found: "set[str]" = set()
    for cell in cells:
        found |= set(inside_text.run_readings(cell))
    return len(found)


def _codes() -> "list[str]":
    """The owner's column at 20,000 rows: `C` and figures counting up by 13, one a row."""
    return [f"C{100000 + 13 * row}" for row in range(ROWS)]


def _references() -> "list[str]":
    """A second record-number column whose real keys fill the room the description's twin of `_codes` is written in
    (`C` and a 9, its exclusion), a fifth of it, so that twin's values are drawn again."""
    return [f"C{900000 + 5 * row}" for row in range(ROWS)]


def _uids() -> "list[str]":
    """A column of UIDs under one root whose organisation arc holds five figures (`parsing.uid_root` publishes it)."""
    return [f"{ROOT}{100000 + 13 * row}" for row in range(ROWS)]


def _shipped(folder: pathlib.Path, columns: "dict[str, list[str]]",
             monkeypatch: pytest.MonkeyPatch, cap: "int | None" = None) -> "dict[str, object]":
    """Profile, generate (seed 1) and validate ``columns`` beside a label on the shipped route, each declared a record
    number, the runs cap at ``cap`` where given; the twin's columns and the quality report."""
    if cap is not None:
        monkeypatch.setattr(inside_text, "RUNS_MOST", cap)
    folder.mkdir()
    table = folder / "keys.csv"
    names = sorted(columns)
    lines = [",".join(["g"] + names)] + [",".join([f"{'ABCDE'[row % 5]}"] + [columns[name][row] for name in names])
                                         for row in range(ROWS)]
    table.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    described = folder / "keys-profile.json"
    twin = folder / "keys-twin.csv"
    declared: "list[str]" = []
    for name in names:
        declared += ["--identifier", name]
    with runs_cases._on_a_computer_of_its_own(folder.parent / "computer"), shapes.nobody_at_the_keyboard():
        profiled = cli.main(["profile", f"{table}", "--out-dir", f"{folder}", "--replace", *declared])
        generated = cli.main(["generate", f"{described}", "--out-dir", f"{folder}", "--seed", "1", "--replace"])
        validated = cli.main(["validate", f"{described}", "--twin", f"{twin}", "--out-dir", f"{folder}", "--replace"])
    assert list(runs_cases._places(folder.parent / "computer").private.glob(f"*{runs_cases.inside.SUFFIX}"))
    with open(twin, encoding="utf-8", newline="") as handle:
        rows = list(csv.reader(handle))
    seen: "dict[str, object]" = {name: [row[at] for row in rows[1:]] for at, name in enumerate(rows[0])}
    seen["exits"] = (profiled, generated, validated)
    seen["quality"] = (folder / "keys-twin-quality.txt").read_text(encoding="utf-8")
    seen["report"] = (folder / "keys-twin-report.txt").read_text(encoding="utf-8")
    return seen


def _codes_past_the_cap(folder: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> "dict[str, object]":
    return _shipped(folder, {"code": _codes(), "ref": _references()}, monkeypatch, _runs(_codes()) - 1)


def _off(cells: object, opening: str) -> int:
    return sum(1 for cell in typing.cast("list[str]", cells) if cell[:len(opening)] != opening)


def _real_keys_written(cells: object, real: "list[str]") -> int:
    keys = {parsing.merged_key(key) for key in real}
    return sum(1 for cell in typing.cast("list[str]", cells) if parsing.merged_key(cell) in keys)


def test_past_the_runs_cap_every_code_drawn_again_opens_with_the_published_prefix(
        tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    seen = _codes_past_the_cap(tmp_path / "keys", monkeypatch)
    assert seen["exits"] == (0, 0, 0)
    assert "[identifier.layout_prefixes]: MISSED" not in typing.cast(str, seen["quality"])
    assert (_off(seen["code"], "C"), _off(seen["ref"], "C")) == (0, 0)
    # ...the column kept as described (the cap passed), its values drawn again: what is kept off the real stands.
    assert "cannot write them in their real layout" in typing.cast(str, seen["report"])
    real = _codes() + _references()
    assert (_real_keys_written(seen["code"], real), _real_keys_written(seen["ref"], real)) == (0, 0)
    assert (len(set(typing.cast("list[str]", seen["code"]))), len(set(typing.cast("list[str]", seen["ref"])))) == (
        ROWS, ROWS)
    assert all(re.fullmatch(r"C[0-9]{6}", cell) for cell in typing.cast("list[str]", seen["code"]))


def test_mutant_the_draw_keeping_nothing_opens_codes_with_any_letter(
        tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # Release 40m1's draw: every letter and figure drawn anew.
    monkeypatch.setattr(inside_text, "_fixed_by_the_description", lambda writer, original: (0, len(original)))
    seen = _codes_past_the_cap(tmp_path / "keys", monkeypatch)
    assert seen["exits"] == (0, 0, 3)
    assert "prefix.(column) [identifier.layout_prefixes]: MISSED" in typing.cast(str, seen["quality"])
    assert _off(seen["code"], "C") > 1000


def test_mutant_the_generator_handing_nothing_opens_codes_with_any_letter(
        tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(generation, "_fixed_in_every_value", lambda column: None)
    seen = _codes_past_the_cap(tmp_path / "keys", monkeypatch)
    assert seen["exits"] == (0, 0, 3)
    assert _off(seen["code"], "C") > 1000


def test_a_uid_root_holding_an_arc_of_five_figures_stands_on_every_twin_value(
        tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # The outside review's item 1, on the shipped route with no cap passed: release 40m1 wrote every one of the 20,000
    # values off the published root (`54321` changed: the run is a real one, every real key holds it), validate exit 3.
    seen = _shipped(tmp_path / "uids", {"uid": _uids()}, monkeypatch)
    assert seen["exits"] == (0, 0, 0)
    described = json.loads((tmp_path / "uids" / "keys-profile.json").read_text(encoding="utf-8"))
    assert [column["layout_prefixes"] for column in described["columns"] if column["name"] == "uid"] == [
        {"(column)": ROOT}]
    assert _off(seen["uid"], ROOT) == 0
    assert _real_keys_written(seen["uid"], _uids()) == 0
    assert len(set(typing.cast("list[str]", seen["uid"]))) == ROWS


def test_mutant_the_root_s_run_asked_of_the_real_runs_writes_values_off_it(
        tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(inside_text, "_kept_places", lambda writer, text: None)
    seen = _shipped(tmp_path / "uids", {"uid": _uids()}, monkeypatch)
    assert seen["exits"] == (0, 0, 3)
    assert _off(seen["uid"], ROOT) > 1000


# -- the zone itself: a layout's own opening, a whole number's noughts, the lookup ----------------------------------


def _entry(cells: "list[str]") -> "dict[str, object]":
    found = inside_text.entry_of(cells, inside_text.MODE_IDENTIFIER, [], list(range(len(cells))), FLOOR)
    assert found is not None
    return found


def _kept_zone(real: "list[str]", other: "list[str]", monkeypatch: pytest.MonkeyPatch) -> "dict[str, object]":
    """The text zone of a column `c` past the runs cap (scaled to it), beside a column `o` whose real keys are
    ``other``."""
    monkeypatch.setattr(inside_text, "RUNS_MOST", _runs(real) - 1)
    entry = _entry(real)
    assert typing.cast("dict[str, object]", entry["filter"])["runs"] == inside_text.RUNS_WITHHELD
    zone = inside_text.zone_of({"c": entry, "o": _entry(other)})
    assert inside_text.kept_as_described(zone, "c")
    return zone


def _layouts_of_two_openings() -> "tuple[list[str], list[str], list[str]]":
    """Real keys of two layouts, `A` and six figures beside `BD` and seven, read as hexadecimal runs (so each holds a
    run another key may be read in, as the owner's `C` and figures did), each layout publishing its own opening; the
    description's twin's values, each in its own layout off the real (a 9 after the opening); and another column's real
    keys holding every fourth of them."""
    real = [f"A{100000 + 13 * row}" if row % 2 else f"BD{1000000 + 7 * row}" for row in range(ROWS)]
    described = [f"A9{row:05d}" if row % 2 else f"BD9{row:06d}" for row in range(ROWS)]
    return real, described, described[::4]


TWO_OPENINGS: "inside_text.FixedFacts" = ({"@%%%%%%": "A", "@@%%%%%%%": "BD"}, PLAIN, False)


def _opening(value: str) -> str:
    """The opening published for the layout a value of `_layouts_of_two_openings` wears."""
    return value[:2] if value[:2] == "BD" else value[:1]


def test_a_value_drawn_again_keeps_its_own_layout_s_published_opening(monkeypatch: pytest.MonkeyPatch) -> None:
    real, described, other = _layouts_of_two_openings()
    twin = inside_text.write_column(_kept_zone(real, other, monkeypatch), "c", described, SEED, None, TWO_OPENINGS)
    assert twin is not None
    moved = [(old, new) for old, new in zip(described, twin) if new != old]
    assert len(moved) >= len(other)
    assert all(re.fullmatch(r"A[0-9]{6}|BD[0-9]{7}", new) for _old, new in moved)
    assert all(new[:len(_opening(old))] == _opening(old) for old, new in moved)
    assert not {parsing.merged_key(new) for _old, new in moved} & {parsing.merged_key(key) for key in real + other}


def test_mutant_each_layout_s_opening_drawn_anew(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(inside_text, "_fixed_by_the_description", lambda writer, original: (0, len(original)))
    real, described, other = _layouts_of_two_openings()
    twin = inside_text.write_column(_kept_zone(real, other, monkeypatch), "c", described, SEED, None, TWO_OPENINGS)
    assert twin is not None
    assert sum(1 for old, new in zip(described, twin) if new[:len(_opening(old))] != _opening(old)) > 1000


def _whole_numbers() -> "tuple[list[str], list[str], list[str]]":
    """A warehouse's record numbers written as decimals with five noughts after the point (plan P4-D428), the
    description's twin's values (a 9 first, off the real) and another column's real keys holding every fourth of them:
    its filter of real runs holds `0`, the five noughts' reading, as the column's own does."""
    real = [f"{31000000 + 13 * row}.00000" for row in range(ROWS)]
    described = [f"9{row:07d}.00000" for row in range(ROWS)]
    return real, described, described[::4]


def test_a_whole_number_drawn_again_keeps_its_noughts_after_the_point(monkeypatch: pytest.MonkeyPatch) -> None:
    real, described, other = _whole_numbers()
    zone = _kept_zone(real, other, monkeypatch)
    assert isinstance(typing.cast("dict[str, object]", typing.cast(
        "dict[str, dict[str, object]]", zone["columns"])["o"]["filter"])["runs"], dict)
    twin = inside_text.write_column(zone, "c", described, SEED, None, ({}, PLAIN, True))
    assert twin is not None
    assert sum(1 for old, new in zip(described, twin) if new != old) >= len(other)
    # ...never empty: the noughts' run `0` lies inside the kept places and is not asked of `o`'s real runs.
    assert all(re.fullmatch(r"[0-9]{8}\.00000", cell) for cell in twin)
    assert not {parsing.merged_key(cell) for cell in twin} & {parsing.merged_key(key) for key in real + other}


def test_mutant_a_whole_number_s_noughts_drawn_anew(monkeypatch: pytest.MonkeyPatch) -> None:
    original = inside_text._fixed_by_the_description

    def drawn(writer: "inside_text._Writer", value: str) -> "tuple[int, int]":
        return original(writer, value)[0], len(value)

    monkeypatch.setattr(inside_text, "_fixed_by_the_description", drawn)
    real, described, other = _whole_numbers()
    twin = inside_text.write_column(_kept_zone(real, other, monkeypatch), "c", described, SEED, None, ({}, PLAIN, True))
    assert twin is not None
    assert sum(1 for cell in twin if not cell.endswith(".00000")) > 1000


def test_mutant_the_noughts_run_asked_of_the_real_runs_writes_values_empty(monkeypatch: pytest.MonkeyPatch) -> None:
    # The outside review's item 1 on the first form of this lane: the kept noughts' run asked of `o`'s real runs. The
    # first 400 values, every fourth of them a real key of `o`.
    original = inside_text._kept_places
    monkeypatch.setattr(inside_text, "_kept_places", lambda writer, text: None)
    monkeypatch.setattr(inside_text, "_fixed_by_the_description", lambda writer, value: (
        _kept_by(original, writer, value)))
    real, described, other = _whole_numbers()
    twin = inside_text.write_column(_kept_zone(real, other, monkeypatch), "c", described[:400], SEED, None,
                                    ({}, PLAIN, True))
    assert twin is not None
    assert sum(1 for cell in twin if not cell) >= 100


def _kept_by(original: typing.Callable[..., "tuple[int, int] | None"], writer: "inside_text._Writer",
             value: str) -> "tuple[int, int]":
    kept = original(writer, value)
    return kept if kept is not None else (0, len(value))


def _short_and_long_layouts() -> "tuple[dict[str, object], list[str], inside_text.FixedFacts]":
    """The outside review's item 2: `S` and six figures, `R-` and two letters, `R-ZZ` and six figures, each layout
    publishing its own opening; a record an earlier release wrote (no real runs: the description's own cells kept);
    another record-number column whose real key is `R-ZZ`; and the description's twin writing `R-ZZ` in the short
    layout on 334 rows."""
    real = ([f"S{100000 + 13 * row}" for row in range(8000)]
            + [f"R-{chr(65 + row % 25)}{chr(65 + (row // 25) % 25)}" for row in range(4000)]
            + [f"R-ZZ{100000 + 7 * row}" for row in range(8000)])
    entry = _entry(real)
    entry["filter"] = {key: value for key, value in typing.cast("dict[str, object]", entry["filter"]).items()
                       if key != "runs"}
    other = _entry(["R-ZZ"] * 200 + [f"Q{row:06d}" for row in range(200)])
    zone = inside_text.zone_of({"c": entry, "o": other})
    assert inside_text.kept_as_described(zone, "c")
    described = ["R-ZZ"] * 334 + [f"S9{row:05d}" for row in range(500)] + [f"R-ZZ9{row:05d}" for row in range(500)]
    return zone, described, ({"@%%%%%%": "S", "@-@@": "R-", "@-@@%%%%%%": "R-ZZ"}, PLAIN, False)


def test_a_short_value_keeps_its_own_layout_s_opening_not_a_longer_one(monkeypatch: pytest.MonkeyPatch) -> None:
    zone, described, fixed = _short_and_long_layouts()
    twin = inside_text.write_column(zone, "c", described, SEED, None, fixed)
    assert twin is not None
    short = {new for old, new in zip(described, twin) if old == "R-ZZ"}
    assert len(short) == 1 and re.fullmatch(r"R-[A-Z]{2}", next(iter(short))) and short != {"R-ZZ"}


def _longest(writer: "inside_text._Writer", original: str) -> str:
    """The first form of this lane's opening: the longest published opening the value opens with, whatever its
    layout."""
    found = ""
    for opening in writer.openings_published:
        if len(opening) > len(found) and original[:len(opening)] == opening:
            found = opening
    return found


def test_mutant_the_longest_opening_of_any_layout_fixes_every_place_of_the_short_value(
        monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(inside_text, "_opening_for", _longest)
    writer = _writer_told(_short_and_long_layouts()[2])
    # ...every place of `R-ZZ` fixed: the guard keeps nothing, so `R-` itself is drawn anew.
    assert inside_text._fixed_by_the_description(writer, "R-ZZ") == (0, 4)
    # ...and without the guard (the first form), the value is written empty.
    monkeypatch.setattr(inside_text, "_fixed_by_the_description", lambda writer, value: (
        len(_longest(writer, value)), len(value)))
    zone, described, fixed = _short_and_long_layouts()
    twin = inside_text.write_column(zone, "c", described, SEED, None, fixed)
    assert twin is not None
    assert {new for old, new in zip(described, twin) if old == "R-ZZ"} == {""}


class _Unwalkable(dict):  # type: ignore[type-arg]
    """A mapping that answers a lookup and refuses to be walked (the outside review of lane K, item 3)."""

    def __iter__(self) -> typing.Iterator[str]:
        raise AssertionError("the published openings were walked for one value")

    def keys(self) -> typing.Any:
        raise AssertionError("the published openings were walked for one value")

    def items(self) -> typing.Any:
        raise AssertionError("the published openings were walked for one value")

    def values(self) -> typing.Any:
        raise AssertionError("the published openings were walked for one value")


def _writer_told(fixed: "inside_text.FixedFacts") -> "inside_text._Writer":
    real, _described, _other = _layouts_of_two_openings()
    writer = inside_text._writer_of(_entry(real), inside_text._stream(SEED, "c", "text"))
    inside_text._fixed_into(writer, fixed)
    return writer


def test_the_opening_is_looked_up_never_walked_and_never_every_place() -> None:
    openings = {"@%%%%%%": "S", "@-@@": "R-", "@-@@%%%%%%": "R-ZZ"}
    openings.update({f"@{'-' * width}%%%%%%%": f"T{'-' * width}" for width in range(1, 2000)})
    writer = _writer_told((openings, PLAIN, True))
    writer.prefixes = _Unwalkable(writer.prefixes)
    fixed = inside_text._fixed_by_the_description
    assert [fixed(writer, value) for value in ("R-ZZ", "R-ZZ123456", "S123456", "T--1234567", "X12")] == [
        (2, 4), (4, 10), (1, 7), (3, 10), (0, 3)]
    # ...a value written wider than every layout keeps the longest opening it opens with, shorter than itself.
    assert fixed(writer, "R-ZZ1234567890") == (4, 14)
    # ...a whole number's noughts after its point, and never every place: `R-ZZ` alone, all of it published.
    assert [fixed(writer, value) for value in ("31000000.00000", "31000000.50", "31000000")] == [
        (0, 8), (0, 11), (0, 8)]
    whole = _writer_told(({"@-@@": "R-ZZ"}, PLAIN, False))
    assert fixed(whole, "R-ZZ") == (0, 4)


def test_mutant_the_published_openings_walked_for_each_value(monkeypatch: pytest.MonkeyPatch) -> None:
    # The first form of this lane: every published opening visited for each value drawn again.
    def walked(writer: "inside_text._Writer", original: str) -> str:
        found = ""
        for scope in writer.prefixes:
            opening = writer.prefixes[scope]
            if len(opening) > len(found) and original[:len(opening)] == opening:
                found = opening
        return found

    writer = _writer_told(({"@%%%%%%": "S", "@-@@": "R-"}, PLAIN, False))
    writer.prefixes = _Unwalkable(writer.prefixes)
    monkeypatch.setattr(inside_text, "_opening_for", walked)
    with pytest.raises(AssertionError, match="walked for one value"):
        inside_text._fixed_by_the_description(writer, "S123456")
