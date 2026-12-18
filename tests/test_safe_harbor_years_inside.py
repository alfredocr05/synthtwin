"""Lane HIPAAFIX-1: a column of birth years the description top-codes writes no year of a person aged 90 or more in the
twin drawn from the inside record.

THE LEAK (HIPAA; every release since batch 4zz, measured on it and on releases 40f and 40g). Lane SH2's shape
`birth_years_stray` -- years of birth of people aged 18 to 104 against the release's reference year, one stray cell,
a record number beside them -- at 20,000 rows, described with nobody at the keyboard and generated (the shipped route:
the twin drawn from the inside record). The description publishes `top_coded_year` 1937, "1937 or earlier", and no
earlier year, and its summary says every year up to 1937 is read as 1937 "here and in the twin"; but the record's text
zone dealt the column the real column's own spellings at their real counts (`inside_text.MODE_CENSUS`), so the twin
wrote 957 cells of 1923 to 1936, every one of those years at its real count. The zone read an age's top code
(`top_coded`) and never a year's. A column of `born 1930` labels whose rarest spellings the description holds back
had its tail written again from the real cells the same way (`inside_text.MODE_TAIL`: 5 cells on real years of 1923
to 1936, measured on 40g). The suite did not see either: the record is written only at the table floor and above, and
the suite's own runs write none under their temporary folders.

WHAT THIS FILE HOLDS (the first three clauses each red on its mutant below; the fourth is the other direction):

* On the shipped route the twin writes no year from 1850 to 1936 in that column, every year after 1937 at the real
  column's count, and the years of 90 or more as 1937 at their pooled count, as the description writes them (the
  both directions: no birth year of a person under 90 moves).
* The record's census of the column holds the cells as the description read them: no such year, each later year at
  its real count (`cli._text_cells_as_described`).
* A record an earlier release wrote, whose census holds the real years, draws the same twin with none of them
  (`generation.years_cut_as_described`).
* An ordinary measurement beside it keeps its census exactly: the real column's spellings at their counts.
"""

from __future__ import annotations

import collections
import contextlib
import copy
import dataclasses
import io
import pathlib
import random
import typing

import pytest

import fixtures
import unanswered_identifier_shapes as shapes
from synthtwin import cli, contract, generation, inside, inside_text, installation, taxonomy, twinstore

ROWS = 20000
YEARS = "birth_years_stray"
VISITS = "visits"
TABLE = "years_beside_visits"
CUT = taxonomy.year_cutoff(taxonomy.SAFE_HARBOR_REFERENCE_YEAR)


def _cells() -> "tuple[list[str], list[str]]":
    """Lane SH2's birth years (its own cells) and an ordinary count of 0 to 60 beside them."""
    years, _none = shapes.sh2_cells(YEARS, ROWS, shapes.reference_year())
    draw = random.Random(4340)
    return years, [f"{draw.randint(0, 60)}" for _row in range(ROWS)]


def _places(folder: pathlib.Path) -> inside.Places:
    """The run's own private folder, outside every temporary root, as on a person's computer."""
    return inside.Places(pathlib.Path(folder, "installation", "synthtwin", "inside"), (), (),
                         installation.system_name(), ())


def _year(cell: str) -> "int | None":
    text = cell.strip()
    return int(text) if len(text) == 4 and text.isdigit() else None


def _early(cells: "typing.Iterable[str]") -> int:
    """How many cells write a year from 1850 to before the cut: a year of a person aged 90 or more."""
    return sum(1 for cell in cells if _year(cell) is not None and 1850 <= int(f"{_year(cell)}") < CUT)


def _years_after_the_cut(cells: "typing.Iterable[str]") -> "collections.Counter[str]":
    return collections.Counter(cell for cell in cells if _year(cell) is not None and int(f"{_year(cell)}") > CUT)


@contextlib.contextmanager
def _on_a_computer_of_its_own(folder: pathlib.Path) -> "typing.Iterator[None]":
    """The inside record switched on, its private folder the run's own, nobody at the keyboard, the screen kept."""
    said = io.StringIO()
    with pytest.MonkeyPatch.context() as patch, fixtures.another_installation(folder / "installation"), \
            shapes.nobody_at_the_keyboard(), contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
        patch.setattr(cli, "_INSIDE_RECORD_SHIPPED", True)
        patch.setattr(inside, "default_places", lambda: _places(folder))
        yield


def _generated(folder: pathlib.Path, made: "dict[str, typing.Any]") -> "dict[str, typing.Any]":
    """`synthtwin generate` on the description (seed 0); what the twin and its report write."""
    out = folder / "out"
    with _on_a_computer_of_its_own(folder):
        generated = cli.main(["generate", f"{out / (TABLE + '-profile.json')}", "--out-dir", f"{out}", "--seed", "0",
                              "--replace"])
    twin = out / f"{TABLE}-twin.csv"
    return dict(made, exits=(made["exits"][0], generated), twin_years=shapes._csv_column(twin, 1),
                twin_visits=shapes._csv_column(twin, 2),
                report=(out / f"{TABLE}-twin-report.txt").read_text(encoding="utf-8"))


def _described(folder: pathlib.Path) -> "dict[str, typing.Any]":
    """The table described with nobody at the keyboard and its twin generated, the inside record switched on."""
    years, visits = _cells()
    # ...the table, the description and the data folder each in a folder of its own (the command refuses a data folder
    # inside the folder that holds the table or takes the description).
    (folder / "table").mkdir(parents=True)
    table = folder / "table" / f"{TABLE}.csv"
    lines = [f"pid,{YEARS},{VISITS}"] + [f"P{row:06d},{years[row]},{visits[row]}" for row in range(ROWS)]
    table.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    out = folder / "out"
    out.mkdir()
    with _on_a_computer_of_its_own(folder):
        profiled = cli.main(["profile", f"{table}", "--out-dir", f"{out}", "--replace"])
    records = sorted(_places(folder).private.glob(f"*{inside.SUFFIX}"))
    made = {
        "exits": (profiled, None), "years": years, "visits": visits, "records": records,
        "record": inside.load_record(records[0]) if records else None,
        "profile": contract.load_profile(f"{out / (TABLE + '-profile.json')}"),
    }
    return _generated(folder, made)


@pytest.fixture(scope="module")
def made(tmp_path_factory: pytest.TempPathFactory) -> "dict[str, typing.Any]":
    found = _described(tmp_path_factory.mktemp("years-inside") / "product")
    # ...and the column as the record, read as described, draws it (`generation.generate_inside`, seed 0).
    profile = found["profile"]
    drawn = generation.generate_inside(profile, found["record"], 0)
    assert drawn.held_columns is not None
    return dict(found, drawn_years=twinstore.column_cells(drawn.held_columns[_place(profile, YEARS)]))


def _census(record: object, name: str) -> "collections.Counter[str]":
    zone = typing.cast("dict[str, typing.Any]", record)["zones"][inside_text.ZONE]
    entry = zone["columns"][name]
    assert entry["mode"] == inside_text.MODE_CENSUS, entry["mode"]
    return collections.Counter({f"{spelling}": int(f"{count}") for spelling, count in entry["census"]})


def _place(profile: contract.Profile, name: str) -> int:
    return [column.name for column in profile.columns].index(name)


# -- the cases ---------------------------------------------------------------------------------------------------


def check_the_twin(made: "dict[str, typing.Any]") -> None:
    """The shipped route's twin: no year of a person aged 90 or more, every other year at its real count."""
    assert made["exits"] == (0, 0)
    assert made["records"], "no inside record was written"
    real, twin = made["years"], made["twin_years"]
    assert _early(real) == 957
    assert _early(twin) == 0
    assert _years_after_the_cut(twin) == _years_after_the_cut(real)
    held = sum(1 for cell in real if _year(cell) is not None and 1850 <= int(f"{_year(cell)}") <= CUT)
    assert sum(1 for cell in twin if _year(cell) == CUT) == held == 1018
    # ...and the column IS drawn from the record's census, its report saying so (this case reads the census, never the
    # description's own twin, which writes every later year off its real count).
    assert generation.INSIDE_CENSUS_YEARS_NOTE in " ".join(made["report"].split()), "the census did not write it"


def check_the_record(made: "dict[str, typing.Any]") -> None:
    """The record holds the column as the description read it: no such year, each later year at its real count."""
    census = _census(made["record"], YEARS)
    assert _early(census.elements()) == 0
    assert _years_after_the_cut(census.elements()) == _years_after_the_cut(made["years"])
    assert census[f"{CUT}"] == 1018


def _record_of_an_earlier_release(made: "dict[str, typing.Any]") -> "dict[str, typing.Any]":
    """The same record with the column's census read off the real cells, as every release from batch 4zz to 40g read it."""
    old = typing.cast("dict[str, typing.Any]", copy.deepcopy(made["record"]))
    entry = old["zones"][inside_text.ZONE]["columns"][YEARS]
    keep = [spelling for spelling in f"{entry['keep']}".split("\x00") if spelling]
    real = inside_text.entry_of(made["years"], inside_text.MODE_CENSUS, keep, None, 11)
    assert real is not None
    old["zones"][inside_text.ZONE]["columns"][YEARS] = real
    assert _early(_census(old, YEARS).elements()) == 957
    return old


def check_a_record_of_an_earlier_release(made: "dict[str, typing.Any]") -> None:
    """A record whose census holds the real years draws the same column as the record read as described."""
    profile = made["profile"]
    old = generation.generate_inside(profile, _record_of_an_earlier_release(made), 0)
    assert old.held_columns is not None
    written = twinstore.column_cells(old.held_columns[_place(profile, YEARS)])
    assert _early(written) == 0
    assert written == made["drawn_years"]


def test_the_twin_writes_no_year_of_a_person_aged_90_or_more(made: "dict[str, typing.Any]") -> None:
    check_the_twin(made)


def test_the_record_holds_the_column_as_the_description_read_it(made: "dict[str, typing.Any]") -> None:
    check_the_record(made)


def test_a_record_of_an_earlier_release_draws_no_such_year(made: "dict[str, typing.Any]") -> None:
    check_a_record_of_an_earlier_release(made)


def test_an_ordinary_measurement_keeps_its_census(made: "dict[str, typing.Any]") -> None:
    # The other direction: a count the description does not top-code is dealt the real column's own spellings at
    # their counts, as before, and the record reads its cells as they stand (the same list).
    assert _census(made["record"], VISITS) == collections.Counter(made["visits"])
    assert collections.Counter(made["twin_visits"]) == collections.Counter(made["visits"])
    cells = ["3", "4"]
    assert cli._text_cells_as_described({"name": VISITS, "role": "count"}, cells, {}) is cells


def test_the_year_cut_writes_each_form_as_the_description_does(made: "dict[str, typing.Any]") -> None:
    profile = made["profile"]
    column = dataclasses.replace(profile.columns[_place(profile, YEARS)], missing_by_source={"1900": 3})
    cells = ["1923", "1930.0", "born 1930", "1930?", "1936", "1937", "1938", "2008", "19", "1900", "", "NA"]
    assert generation.years_cut_as_described(profile, column, cells) == [
        "1937", "1937.0", "born 1937", "1937?", "1937", "1937", "1938", "2008", "19", "1900", "", "NA"]
    plain = profile.columns[_place(profile, VISITS)]
    assert generation.years_cut_as_described(profile, plain, cells) is cells
    block = {"name": YEARS, "role": "count", "top_coded_year": CUT, "missing_by_source": {"1900": 3}}
    assert cli._text_cells_as_described(block, cells, {}) == generation.years_cut_as_described(profile, column, cells)


# -- the mutants -------------------------------------------------------------------------------------------------


def test_mutant_the_draw_reading_the_record_as_it_stands_writes_the_real_years(
        made: "dict[str, typing.Any]", monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(generation, "years_cut_as_described", lambda profile, column, cells: cells)
    with pytest.raises(AssertionError):
        check_a_record_of_an_earlier_release(made)


def test_mutant_both_readings_as_the_cells_stand_write_the_real_years(
        tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # The record built off the real cells (the build's mutant): its census holds the real years and the draw's reading
    # still keeps them out of the twin. Then the draw's reading off too: the leak as every release from batch 4zz to
    # 40g wrote it, 957 cells, each year at its real count.
    monkeypatch.setattr(cli, "_text_cells_as_described", lambda block, cells, settings: cells)
    built_raw = _described(tmp_path)
    with pytest.raises(AssertionError):
        check_the_record(built_raw)
    check_the_twin(built_raw)
    monkeypatch.setattr(generation, "years_cut_as_described", lambda profile, column, cells: cells)
    both_raw = _generated(tmp_path, built_raw)
    with pytest.raises(AssertionError):
        check_the_twin(both_raw)
    real = collections.Counter(cell for cell in built_raw["years"] if _early([cell]))
    assert collections.Counter(cell for cell in both_raw["twin_years"] if _early([cell])) == real
    assert sum(real.values()) == 957
