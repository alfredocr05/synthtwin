"""Release 40's landing: the seams between its lanes, each case red on its mutant.

1. The twin's finishing steps run in ONE documented order (`cli._twin_drawn`): the rows within groups (lane ROWS-1)
   before the dates zone's ties, every hold of an order between numbers after the ties (lane
   CLOCK-1 found that the ties deal a chained gap's numbers again), the bounds zone's orders and cuts (lane CLOCK-1)
   before the published top category and the placeholder members, the identities after every step that writes a number
   or a label again, the numbers they copy cleared before the first (lane SAME), and the relations zone's bounds held
   once more on the finished twin (lane GATE-1); the numbers given to one person are written again before all that holds
   an order, and looked for once more behind it (plan P4-D784).
2. The two holds of bounds between numbers are two functions of two names: merged as the lanes wrote them, the later
   definition took the earlier's name, and every twin drawn from a record stopped on a call with too few arguments.

Release 40's outside review (one pass, gpt-6-astra), the items fixed in its one fix round:
item 1 an age written in several numbers (`89 years 12 months`, `89y24m`, `9 5 years`) is held by the record's
screen; items 2 and 3 no finishing step writes a number of its own into a column the description top-codes under Safe
Harbor, and a bound's clamp copies only a spelling the column itself writes; item 4 the job script never lets a file's
name stand on a line of its own; item 5 a Windows mapped drive validated once is validated again; item 6 an open folder
under a mounted-volume root on this computer's own disk is still refused; item 8 the bounds zone runs before the
durations and the relations zone's last hold leaves the clock zones' columns; item 9 cuts that read one another are held
in order; items 11 and 12 the cut repair and the groups' candidates are linear; item 13 the control group's own mount is
read.
"""

from __future__ import annotations

import dataclasses
import pathlib
import types
import typing

import pytest

from synthtwin import cli, generation

# THE NUMBERS GIVEN TO ONE PERSON (`_own_codes_moved`, plan P4-D784) stand in it twice, as the few whole numbers do. First beside the
# long numbers, before every step that holds an order, a sum or a copy: moved behind these, a number no longer fits the total it is part
# of. And behind all of them, for a number that one of them worked out: left there, a sum is a real person's. A table walked through the
# commands shows both (tests/test_whole_codes_are_guarded.py, `test_what_ties_a_number_to_another_stands_on_every_row`).
FINISHING = [
    "_identities_cleared", "_groups_held", "_stays_dated", "_banded_values_replaced", "_few_values_held", "_long_numbers_moved",
    "_own_codes_moved", "_listed_ages_held", "_gaps_tied_again", "_bounds_held", "_durations_placed", "_clocks_linked", "_paces_held",
    "_levels_held", "_paces_held", "top_category_held", "_members_written", "_rare_values_replaced", "_identities_held",
    "_relation_bounds_held", "_few_values_held", "_own_codes_moved",
]


def _stub_twin() -> "types.SimpleNamespace":
    return types.SimpleNamespace(remarks=(), held_columns=(), names=("a",), n_rows=1, outcomes=())


def test_the_finishing_steps_run_in_one_order_every_hold_after_the_ties(monkeypatch: pytest.MonkeyPatch) -> None:
    called: "list[str]" = []

    def step(name: str) -> "typing.Callable[..., object]":
        def run(twin: object, *rest: object) -> object:
            called.append(name)
            return twin
        return run

    for name in FINISHING:
        if name != "top_category_held":
            monkeypatch.setattr(cli, name, step(name))

    def top(loaded: object, held: object, names: object) -> "tuple[object, list[str]]":
        called.append("top_category_held")
        return held, []

    monkeypatch.setattr(generation, "top_category_held", top)
    monkeypatch.setattr(generation, "generate_inside", lambda loaded, record, seed: _stub_twin())
    monkeypatch.setattr(cli, "_identities_switched_on", lambda: True)
    loaded = types.SimpleNamespace(relationships=types.SimpleNamespace(grain=None))
    cli._twin_drawn("description.json", loaded, {"zones": {}}, 7)
    assert called == FINISHING


def test_the_two_holds_of_bounds_between_numbers_keep_two_names() -> None:
    import inspect

    relation = inspect.signature(cli._relation_bounds_held)
    zone = inspect.signature(cli._bounds_held)
    assert list(relation.parameters) == ["twin", "record"]
    # ...and, since the patients' own dates are written after it, the columns it is asked to leave as they stand (P4-D640).
    assert list(zone.parameters) == ["twin", "loaded", "record", "kept"]
    assert zone.parameters["kept"].default == ()
    assert cli._relation_bounds_held is not cli._bounds_held
    # ...and each reads its own zone: the relations zone's `bounds` key, and the record's own `bounds` zone.
    assert "inside_relations.zone_of" in inspect.getsource(cli._relation_bounds_held)
    assert "inside_bounds.ZONE" in inspect.getsource(cli._bounds_held)



# -- item 1 ------------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("spelling", [
    "9 5 years", "89 years 12 months", "89y24m", "89, 12 months", "89y-12m", "89 years and 12 months", "9e1 years",
    "9.0E+01 y", "9\u00a05 yrs", "9_5 y", "45 years 50 months",
])
def test_an_age_written_in_several_numbers_reaching_90_stays_held(spelling: str) -> None:
    from synthtwin import inside_holds, taxonomy

    assert taxonomy.could_name_an_age_past_89(spelling)
    assert inside_holds.held_spelling(spelling)


@pytest.mark.parametrize("spelling", ["89\u5c8112\u4e2a\u6708", "89 a\u00f1os 12 meses"])
def test_numbers_apart_by_a_word_of_another_script_are_added(spelling: str) -> None:
    from synthtwin import taxonomy

    assert taxonomy.could_name_an_age_past_89(spelling)


@pytest.mark.parametrize("spelling", ["85-89 y", "85 - 89 y", "45 years 3 months", "89.5 years", "1 yr 2 mo",
                                      "PT10H42M", "PT23H59M", "25w3d", "40w6d", "E1V1M1", "E4V5M6", "8 9 years"])
def test_a_duration_a_score_a_band_and_an_age_under_90_are_still_carried(spelling: str) -> None:
    from synthtwin import taxonomy

    assert not taxonomy.could_name_an_age_past_89(spelling)


# -- item 2 ------------------------------------------------------------------------------------------------------


@dataclasses.dataclass
class _Twin:
    names: "tuple[str, ...]"
    held_columns: "tuple[object, ...]"
    n_rows: int
    outcomes: "tuple[object, ...]" = ()


def _block(name: str, top: int) -> "types.SimpleNamespace":
    from synthtwin import contract

    return types.SimpleNamespace(name=name, role=contract.ROLE_COUNT, facts=None, top_coded=top, top_coded_year=0,
                                 top_coded_words=False, top_coded_ends=None, top_coded_band_values=None, top_coded_common=())


@pytest.mark.parametrize("top", [0, 90])
def test_a_row_s_place_is_never_written_into_a_column_the_description_top_codes(
        monkeypatch: pytest.MonkeyPatch, top: int) -> None:
    from synthtwin import inside_groups, inside_order, twinstore

    people, years = 3, 101
    persons = [f"p{row // years}" for row in range(people * years)]
    ages = ["90" if row % years >= 90 else f"{row % years}" for row in range(people * years)]
    zone = {"version": inside_groups.VERSION, "person": "pid", "group": "", "parent": "",
            "sequences": [{"column": "age", "level": inside_groups.PERSON, "in_order": True, "start": 0}],
            "flags": [], "distinct": [], "constant": [], "pointers": []}
    monkeypatch.setattr(inside_groups, "read_zone", lambda raw, names: dict(zone))
    monkeypatch.setattr(inside_order, "read_zone", lambda raw, names: None)
    monkeypatch.setattr(generation, "every_hole_spelling", lambda loaded: ())
    monkeypatch.setattr(generation, "holes_reserved", lambda column, every: ())
    twin = _Twin(("pid", "age"), (twinstore.held_column(persons), twinstore.held_column(ages)), len(ages))
    loaded = types.SimpleNamespace(columns=[_block("pid", 0), _block("age", top)])
    held = cli._groups_held(twin, loaded, {"zones": {inside_groups.ZONE: zone}}, 3)
    written = [int(cell) for cell in twinstore.column_cells(held.held_columns[1])]
    if top:
        assert max(written) == 90, "an age past 89 written as a row's place"
    else:
        # ...the control: the same zone on a column nobody top-codes is written as each row's place, so the path ran.
        assert max(written) == years - 1


# -- item 3 ------------------------------------------------------------------------------------------------------


def test_a_bound_s_clamp_copies_only_a_cell_in_a_form_the_column_itself_writes() -> None:
    from synthtwin import inside_bounds

    later = ["10", "10", "80"]
    values: "list[float | None]" = [10.0, 10.0, 80.0]
    inside_bounds._clamped(later, values, [[12.5, 15.0, 70.0]], [["12.5", "15", "70"]], 1)
    assert later == ["10", "15", "80"], "another column's 12.5 written into a column of whole numbers"
    tenths = ["3.5", "4.0", "8.0"]
    tenth_values: "list[float | None]" = [3.5, 4.0, 8.0]
    inside_bounds._clamped(tenths, tenth_values, [[3.75, 4.5, 1.0]], [["3.75", "4.5", "1"]], 1)
    assert tenths == ["3.5", "4.5", "8.0"], "a cell of another form taken, or one of the column's own refused"


def test_the_bounds_zone_never_moves_a_column_the_description_top_codes(monkeypatch: pytest.MonkeyPatch) -> None:
    from synthtwin import inside_bounds, twinstore

    seen: "list[set[str]]" = []

    def held(zone: object, cells: object, rows: int, exclude: "typing.Collection[str]" = ()) -> "dict[str, list[str]]":
        seen.append(set(exclude))
        return {}

    monkeypatch.setattr(inside_bounds, "held", held)
    monkeypatch.setattr(inside_bounds, "columns_of", lambda zone: ["age", "score"])
    twin = _Twin(("age", "score"), (twinstore.held_column(["1"]), twinstore.held_column(["1"])), 1)
    loaded = types.SimpleNamespace(columns=[_block("age", 90), _block("score", 0)])
    cli._bounds_held(twin, loaded, {"zones": {inside_bounds.ZONE: {"version": 1}}})
    assert seen and "age" in seen[0] and "score" not in seen[0]


# -- item 4 ------------------------------------------------------------------------------------------------------


def test_a_file_s_name_never_stands_on_a_line_of_its_own_in_the_job_script(tmp_path: pathlib.Path) -> None:
    import shutil
    import subprocess
    import sys

    bash = shutil.which("bash")
    if bash is None:
        pytest.skip("no bash here")
    sys.path.insert(0, f"{pathlib.Path(__file__).resolve().parents[1] / 'scripts' / 'linux'}")
    try:
        import job_script
    finally:
        sys.path.pop(0)
    text = job_script.job_text("/nowhere/visits\ntouch canary-made\n#.csv", f"{tmp_path / 'out'}", 1, 20_000, 50,
                               None, False)
    script = tmp_path / "job.sh"
    script.write_text(text, encoding="utf-8", newline="\n")
    subprocess.run([bash, f"{script}"], cwd=tmp_path, capture_output=True, timeout=60, check=False)
    assert not (tmp_path / "canary-made").exists(), "a line of the file's name ran"


# -- item 5 ------------------------------------------------------------------------------------------------------


def test_a_mapped_drive_validated_once_is_validated_again_and_named(monkeypatch: pytest.MonkeyPatch) -> None:
    from synthtwin import paths

    share = "\\\\fileserver\\research"
    monkeypatch.setattr(paths, "_platform", lambda: "win32")
    monkeypatch.setattr(paths, "_resolve_local",
                        lambda raw, *, purpose, platform=None: pathlib.PureWindowsPath(share + "\\study\\table.csv"))
    first = paths.validate_local_path("Z:\\study\\table.csv", purpose="table")
    again = paths.validate_local_path(f"{first}", purpose="input")
    assert f"{again}" == f"{first}"
    assert paths.network_share(again) == share
    with pytest.raises(paths.PathValidationError):
        paths.validate_local_path(share + "\\study\\table.csv", purpose="table")


# -- item 6 ------------------------------------------------------------------------------------------------------


@pytest.mark.skipif(sys_platform_is_windows := __import__("sys").platform == "win32", reason="POSIX modes")
def test_an_open_folder_under_a_mounted_volume_root_on_this_computer_s_own_disk_is_refused(
        tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from synthtwin import inside, installation

    root = tmp_path / "mnt"
    private = root / "shared" / "synthtwin" / "inside"
    private.mkdir(parents=True)
    for folder in (private, private.parent, private.parent.parent):
        folder.chmod(0o777)
    monkeypatch.setattr(inside, "MOUNT_ROOTS", (f"{root.resolve()}",))
    places = inside.Places(private, (), (), installation.system_name(), ((f"{tmp_path.resolve()}", "ext4"),))
    target = private / f"t{inside.SUFFIX}"
    assert inside.place_caution(target, places), "a mounted-volume root is still said"
    assert "can be read or entered by other accounts" in inside.place_refusal(target, places)
    assert inside.folder_on_a_network_drive(private.parent, places) == ""
    # ...and on a network file system the mount table names, the same open folder is said, not refused.
    shared = inside.Places(private, (), (), installation.system_name(), ((f"{tmp_path.resolve()}", "nfs4"),))
    assert inside.place_refusal(target, shared) == ""
    assert inside.folder_on_a_network_drive(private.parent, shared)


# -- item 8 ------------------------------------------------------------------------------------------------------


def test_the_relations_zone_s_last_hold_leaves_a_column_the_clock_zones_hold() -> None:
    from synthtwin import inside_relations, twinstore

    zone = {"columns": [{"name": "cap"}, {"name": "duration"}], "bounds": [["duration", "cap", 0.0]]}
    held = [twinstore.held_column(["1", "2"]), twinstore.held_column(["2", "1"])]
    places = {"cap": 0, "duration": 1}
    if not inside_relations.bounded_partners(typing.cast("dict[str, object]", zone)):
        pytest.skip("the zone's reader asks for more than this stand-in holds")
    generation.bounds_held_again(typing.cast("dict[str, object]", zone), held, places, frozenset({"duration"}))
    assert twinstore.column_cells(held[1]) == ["2", "1"], "a duration traded after its gap was placed"
    generation.bounds_held_again(typing.cast("dict[str, object]", zone), held, places)
    assert twinstore.column_cells(held[1]) == ["1", "2"], "the control: without the leave the bound is traded"


def test_the_clock_zones_columns_are_named_for_the_last_hold() -> None:
    zones = {"bounds": {"version": 1, "order": ["lowest", "first", "minutes"], "orders": [["lowest", "first"]],
                        "cuts": [{"column": "minutes", "by": "lowest", "side": "below", "cut": 65.0, "level": "",
                                  "other": ""}]}}
    named = cli._held_by_the_clock_zones({"zones": zones}, {"x"})
    assert {"lowest", "minutes"} <= set(named)
    # ...a column of an order alone stays the relations zone's to trade (its offsets are stronger than an order).
    assert "first" not in named


# -- item 9 ------------------------------------------------------------------------------------------------------


def test_a_cut_whose_column_another_cut_reads_is_held_first() -> None:
    from synthtwin import inside_bounds

    flag = {"column": "flag", "by": "duration"}
    duration = {"column": "duration", "by": "score"}
    ordered = inside_bounds._cuts_in_order([flag, duration])
    assert [entry["column"] for entry in ordered] == ["duration", "flag"]
    ring = [{"column": "a", "by": "b"}, {"column": "b", "by": "a"}]
    assert [entry["column"] for entry in inside_bounds._cuts_in_order(ring)] == ["a", "b"]


def test_two_cuts_reading_one_another_both_hold_on_the_twin() -> None:
    from synthtwin import inside_bounds

    # A flag set exactly where the minutes under a cut are counted, and those minutes counted exactly where the lowest
    # reading fell past it (the review's case): held in the zone's order, the second cut broke the first.
    zone = {"version": inside_bounds.VERSION, "order": ["score", "minutes", "flag"], "orders": [],
            "cuts": [{"column": "flag", "by": "minutes", "side": "above", "cut": 5.0, "level": "Y", "other": "N"},
                     {"column": "minutes", "by": "score", "side": "above", "cut": 25.0, "level": "", "other": ""}]}
    cells = {"score": ["-10", "60", "-5", "70"], "minutes": ["10", "0", "10", "0"], "flag": ["Y", "N", "Y", "N"]}
    moved = inside_bounds.held(typing.cast("dict[str, object]", zone), cells, 4)
    minutes = moved["minutes"] if "minutes" in moved else cells["minutes"]
    flag = moved["flag"] if "flag" in moved else cells["flag"]
    assert minutes == ["0", "10", "0", "10"]
    assert flag == ["N", "Y", "N", "Y"], "the flag's cut read the minutes before they were held"


# -- item 11 -----------------------------------------------------------------------------------------------------


def test_a_cut_s_repair_is_linear_in_the_rows() -> None:
    import time

    from synthtwin import inside_bounds

    half = 40_000
    cells = ["3"] * half + ["0"] * half
    by: "list[float | None]" = [80.0] * half + [40.0] * half
    entry = {"side": "below", "cut": 65.0, "level": "", "other": ""}
    started = time.perf_counter()
    made = inside_bounds._cut_held(cells, by, typing.cast("dict[str, object]", entry), [], [])
    assert made == half
    assert cells[:half] == ["0"] * half and cells[half:] == ["3"] * half
    # ...0.07 s here on the fixed code, about 10 s on the merged code before it (every giver walked every taker).
    assert time.perf_counter() - started < 2.0, "the repair walked every taker for every giver"


# -- item 12 -----------------------------------------------------------------------------------------------------


class _Place(int):
    """A row's place that counts each time a mapping looks it up (its hash asked for): the repair's work, counted."""

    looked = 0

    def __hash__(self) -> int:
        _Place.looked += 1
        return int.__hash__(self)


def test_the_groups_repeat_repair_grows_with_the_rows_not_their_square() -> None:
    """One person of many two-row groups each holding one code twice: the repair's work, counted as its look-ups of a
    row's place (every candidate it weighs is one), grows four times with four times the rows, not sixteen times.

    COUNTED, NOT TIMED (CI run 48770468852, release 40f): timed, the ratio was 4.3 here and 7.63 on one CI cell (Ubuntu,
    Python 3.14, shard 1: 0.548 s at 4,000 rows, 4.181 s at 16,000), over the bound of 7.5 that the merged code before
    the repair (10.3) had to break, while the same case took from 6.2 s to 16.6 s on the other shard-1 cells, four test
    processes sharing each machine; the work itself doubles with the rows (0.17, 0.38, 0.79, 1.62 and 3.25 s from 2,000
    to 32,000 rows here, under Python 3.13 and 3.14 alike). The count is the same on every computer: 3,707,168 look-ups
    at 4,000 rows and 16,007,168 at 16,000 (4.32 times), and 16,319,520 against 257,867,520 (15.8 times) on the merged
    code before it.

    MUTANT: the whole list of the person's candidates made for every repeat (the merged code before the repair,
    release 40's outside review, item 12) -- 15.8 times: red.
    """
    from synthtwin import inside_groups

    def counted(rows: int) -> int:
        groups = [[_Place(2 * group), _Place(2 * group + 1)] for group in range(rows // 2)]
        cells = ["A" if group % 2 == 0 else "B" for group in range(rows // 2) for _row in range(2)]
        plan = inside_groups.Plan(list(range(rows)), None, {})
        _Place.looked = 0
        inside_groups._distinct_dealt(plan, groups, [0] * rows, cells, [])
        return _Place.looked

    small, large = counted(4_000), counted(16_000)
    # ...a count that reads the work: at least one look-up a row (a repair that stopped looking a place up, or made
    # its own places, would count nothing here, and the ratio would say nothing).
    assert small >= 4_000, small
    assert large / small < 8, (small, large)


# -- item 13 -----------------------------------------------------------------------------------------------------


def test_the_control_group_s_own_mount_is_read_and_not_an_unrelated_one(tmp_path: pathlib.Path,
                                                                         monkeypatch: pytest.MonkeyPatch) -> None:
    from synthtwin import computer

    monkeypatch.setattr(computer, "ROOT", f"{tmp_path}")
    monkeypatch.setattr(computer, "on_linux", lambda: True)
    monkeypatch.setattr(computer, "installed_memory", lambda: 384 * 1024 ** 3)

    def write(place: str, text: str) -> None:
        target = tmp_path / place
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8", newline="\n")

    write("proc/self/cgroup", "0::/jobs/active\n")
    write("proc/self/mountinfo",
          "22 1 0:21 / /proc rw - proc proc rw\n"
          "29 22 0:25 /unrelated /mnt/other rw - cgroup2 cgroup2 rw\n"
          "30 22 0:26 / /sys/fs/cgroup rw - cgroup2 cgroup2 rw\n")
    write("mnt/other/memory.max", f"{64 * 1024 ** 3}\n")
    write("sys/fs/cgroup/jobs/active/memory.max", f"{4 * 1024 ** 3}\n")
    assert computer.usable_memory() == 4 * 1024 ** 3
