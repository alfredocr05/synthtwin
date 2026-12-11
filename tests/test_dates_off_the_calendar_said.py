"""A twin whose held dates the inside record did not write says so by name (release 40e).

THE ROUTE. On the route that writes the inside record -- `synthtwin twin`, or
`synthtwin profile` then `synthtwin generate` on the description where the
profile wrote it, on the same computer and account -- a date column the
description holds as record numbers or in people (a birth date or a birth
year, a date written as an Excel or day count and answered under Safe Harbor)
is written by the record's dates zone: a birth by its real year, an age of 90
or more as one year, any other such date on the real calendar with the day of
the month made up (lane DATES; the owner's decisions of 2026-12-05).

THE OTHER ROUTE, AND HOW A PERSON REACHES IT. The record is found by the
description's place. A description moved, renamed or copied to another folder,
computer or account, a record refused by its folder (a cloud-synced or shared
folder), or one written beside another version of the description, gives a
twin built from the description alone. There such a column is still made up in
years no date of the table takes (from 2028 on), or left empty: an age or an
interval computed from it means nothing. Release 40d said so only in the
column's remark, in the description's words. Now `synthtwin generate` -- and so
`synthtwin twin` -- says it on the screen under its own caution key, naming the
columns and how to have them drawn from the record; nothing is said where the
record wrote every such column, or where no such column stands.

Each case is red on its mutant (release 40e's landing report lists each run).
"""

from __future__ import annotations

import dataclasses
import datetime
import os
import pathlib
import random
import shutil
import typing

import pytest

from synthtwin import cli, contract, generation, grains, inside, installation, rendering, results, taxonomy

SMALL_ROWS = 2400
FLOOR_ROWS = 20_000


def _visits(rows: int, seed: int, births: bool = True) -> str:
    """An invented visits table: a patient number (1 to 5 visits each), a birth date (1925 to 2005), a visit date and a
    ward."""
    draw = random.Random(seed)
    lines = ["pid,dob,visit,ward" if births else "pid,visit,ward"]
    patient = 0
    while len(lines) <= rows:
        patient += 1
        born = datetime.date(1925, 1, 1) + datetime.timedelta(days=draw.randint(0, 29_200))
        for _visit in range(draw.randint(1, 5)):
            if len(lines) > rows:
                break
            seen = datetime.date(2019, 1, 1) + datetime.timedelta(days=draw.randint(0, 1800))
            ward = draw.choice(("a", "b", "c"))
            lines += [f"P{patient:05d},{born.isoformat()},{seen.isoformat()},{ward}" if births
                      else f"P{patient:05d},{seen.isoformat()},{ward}"]
    return "\n".join(lines) + "\n"


def _run(argv: "typing.Sequence[str]", folder: pathlib.Path,
         small: bool = True) -> "tuple[results.Result, str]":
    """One command line through `cli.run` in ``folder`` with nobody at the keyboard; the result and the screen."""
    here = os.getcwd()
    os.chdir(folder)
    try:
        screen: "list[tuple[str, str]]" = []
        found = cli.run(list(argv), screen=screen, ask=None, small_tables_refused=not small)
    finally:
        os.chdir(here)
    return found, "".join(text for _stream, text in screen)


def _off(found: results.Result) -> "list[str]":
    return [one.words for one in found.warnings if one.key == results.CAUTION_DATES_OFF_THE_CALENDAR]


def _years(path: pathlib.Path, column: int) -> "list[int]":
    return [int(line.split(",")[column][:4]) for line in path.read_text(encoding="utf-8").splitlines()[1:]
            if line.split(",")[column]]


@pytest.fixture(scope="module")
def alone(tmp_path_factory: pytest.TempPathFactory) -> "dict[str, object]":
    """The small table twinned in a temporary folder, where the record is never written: the description's twin."""
    folder = tmp_path_factory.mktemp("off-the-calendar")
    (folder / "t.csv").write_text(_visits(SMALL_ROWS, 1), encoding="utf-8", newline="\n")
    found, screen = _run(["twin", "t.csv", "--out-dir", ".", "--person", "pid"], folder)
    loaded = contract.load_profile(f"{folder / 't-profile.json'}")
    return {"folder": folder, "found": found, "screen": screen, "loaded": loaded,
            "twin": generation.generate_held(loaded, 0)}


def test_a_twin_built_from_the_description_alone_names_its_held_dates(alone: "dict[str, object]") -> None:
    """The birth column the description holds is named on the screen under its own key, with what it does to an age;
    the twin's births really are in years no date of the table takes (mutant: the caution not given).

    RELEASE 40F (lane FIX-C, the physician review's item 18): a twin's screen says it in a physician's words -- the
    summary of the table, the private model -- and no longer teaches moving the description or building the twin
    where it was described: `synthtwin twin` makes both steps on the computer that holds the table.
    """
    found = typing.cast(results.Result, alone["found"])
    folder = typing.cast(pathlib.Path, alone["folder"])
    assert found.verdict in (results.NO_MISS, results.MISSED), alone["screen"]
    [words] = _off(found)
    assert words.startswith("'dob' holds dates the summary of your table keeps hidden"), words
    assert "this twin was made without the private model of your table" in words, words
    assert "made up in years no date of your table takes" in words, words
    assert "an age, a length of stay or a count by month" in words and "means nothing" in words
    assert "moved, renamed or copied" not in words and "synthtwin generate" not in words, words
    assert "'visit'" not in words and "'ward'" not in words and "'pid'" not in words
    assert words in typing.cast(str, alone["screen"])
    born = _years(folder / "t-twin.csv", 1)
    assert born and min(born) >= 2028, "the words would not be true"
    assert min(_years(folder / "t.csv", 1)) < 2028


def test_a_column_the_record_wrote_is_said_nothing_of(alone: "dict[str, object]") -> None:
    """A column carrying the record's drawn remark is not named; where another held date column is left as the
    description wrote it on a twin the record drew, the second form names it alone and gives no advice to move the
    description (mutant: the drawn columns not read)."""
    loaded = typing.cast(contract.Profile, alone["loaded"])
    twin = typing.cast(generation.Twin, alone["twin"])
    assert rendering.dates_off_the_calendar(loaded, twin) == ["dob"]
    drawn = dataclasses.replace(twin, remarks=twin.remarks + (generation.Remark(
        column="dob", subject=generation.INSIDE_DRAWN_SUBJECT, held="inside record", note=generation.INSIDE_BIRTHS_NOTE),))
    assert rendering.dates_off_the_calendar(loaded, drawn) == []
    assert rendering.dates_off_the_calendar_warning(loaded, drawn) == ""
    other = dataclasses.replace(twin, remarks=twin.remarks + (generation.Remark(
        column="ward", subject=generation.INSIDE_DRAWN_SUBJECT, held="inside record", note="drawn"),))
    words = rendering.dates_off_the_calendar_warning(loaded, other)
    assert words.startswith("'dob' holds") and "the inside record could not write it on the calendar" in words
    assert "moved, renamed" not in words and "Compute ages from an age column" in words


def test_a_held_column_of_clock_times_is_never_named(alone: "dict[str, object]") -> None:
    """A column held in people whose cells are clock times alone writes valid times on any twin, and is not named; one
    held in people of dates is, and so is one publishing a room of made-up years with no grain (mutants: clock times
    read as dates; the published room not read)."""
    loaded = typing.cast(contract.Profile, alone["loaded"])
    twin = typing.cast(generation.Twin, alone["twin"])
    [visit] = [column for column in loaded.columns if column.name == "visit"]
    clock = grains.Grain(rung=grains.HELD, reading=grains.Reading(grains.CLOCK, "hh:mm"), rows=visit.n_present,
                         spans=())
    dated = grains.Grain(rung=grains.HELD, reading=grains.Reading(grains.DATE, "iso-date"), rows=visit.n_present,
                         spans=())
    for grain, named in ((clock, ["dob"]), (dated, ["dob", "visit"])):
        columns = tuple(dataclasses.replace(column, time_grain=grain) if column.name == "visit" else column
                        for column in loaded.columns)
        assert rendering.dates_off_the_calendar(dataclasses.replace(loaded, columns=columns), twin) == named
    [dob] = [column for column in loaded.columns if column.name == "dob"]
    assert isinstance(dob.facts, contract.IdentifierFacts) and dob.facts.made_up_years
    columns = tuple(dataclasses.replace(column, time_grain=None) if column.name == "dob" else column
                    for column in loaded.columns)
    assert rendering.dates_off_the_calendar(dataclasses.replace(loaded, columns=columns), twin) == ["dob"]


def test_a_held_count_of_days_and_a_held_column_of_birth_years_are_named(alone: "dict[str, object]") -> None:
    """With no grain and no room, a column held as record numbers is named where its remark names the counting system
    the person declared for it (an Excel or MUMPS day count answered under Safe Harbor) or where its name says it
    holds years of birth -- the readings the inside record's dates zone takes them under; a record number of neither
    is not (mutants: the declared count not read; the name not read)."""
    loaded = typing.cast(contract.Profile, alone["loaded"])
    twin = typing.cast(generation.Twin, alone["twin"])
    [pid] = [column for column in loaded.columns if column.name == "pid"]
    assert pid.role == "identifier" and pid.time_grain is None
    assert isinstance(pid.facts, contract.IdentifierFacts) and pid.facts.made_up_years is None
    declared = taxonomy.rendered(taxonomy.REMARK_COUNTED_DATES_NOT_READ, ("excel-1900",))
    for changed, named in (({"remarks": (declared,)}, ["pid", "dob"]), ({"name": "birth_year"}, ["birth_year", "dob"]),
                           ({"name": "patient_year"}, ["dob"]), ({}, ["dob"])):
        columns = tuple(dataclasses.replace(column, **changed) if column.name == "pid" else column
                        for column in loaded.columns)
        found = rendering.dates_off_the_calendar(dataclasses.replace(loaded, columns=columns), twin)
        assert sorted(found) == sorted(named), (changed, found)


def test_a_table_without_held_dates_is_said_nothing_of(tmp_path: pathlib.Path) -> None:
    """No birth column, no held date: no caution (every other run's screen keeps its words)."""
    (tmp_path / "t.csv").write_text(_visits(SMALL_ROWS, 2, births=False), encoding="utf-8", newline="\n")
    found, screen = _run(["twin", "t.csv", "--out-dir", ".", "--person", "pid"], tmp_path)
    assert found.verdict in (results.NO_MISS, results.MISSED), screen
    assert _off(found) == []


def test_a_description_moved_after_the_profile_is_built_without_the_record_and_says_so(tmp_path: pathlib.Path) -> None:
    """At the owner's floor, the record written in a private folder as on a person's computer: generate on the
    description where the profile wrote it draws the births by their real years and says nothing; the same
    description copied to another folder is built from the description alone, its births made up from 2028 on, and
    the caution says so and why (mutant: the caution not given)."""
    private = tmp_path / "installation" / "synthtwin" / "inside"
    work, moved = tmp_path / "work", tmp_path / "moved"
    work.mkdir()
    moved.mkdir()
    (work / "t.csv").write_text(_visits(FLOOR_ROWS, 3), encoding="utf-8", newline="\n")
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(inside, "default_places", lambda: inside.Places(private, (), (), installation.system_name(), ()))
        found, screen = _run(["profile", "t.csv", "--person", "pid"], work, small=False)
        assert found.verdict in (results.NO_MISS, results.MISSED), screen
        found, screen = _run(["generate", "t-profile.json", "--seed", "0"], work, small=False)
        assert found.verdict in (results.NO_MISS, results.MISSED), screen
        assert _off(found) == [], screen
        born = _years(work / "t-twin.csv", 1)
        assert born and max(born) < 2028
        shutil.copy(work / "t-profile.json", moved / "t-profile.json")
        found, screen = _run(["generate", "t-profile.json", "--seed", "0"], moved, small=False)
    assert found.verdict in (results.NO_MISS, results.MISSED), screen
    [words] = _off(found)
    assert words.startswith("'dob' holds") and "built from the description alone" in words
    assert "The inside record is found by the description's place" in words
    born = _years(moved / "t-twin.csv", 1)
    assert born and min(born) >= 2028
