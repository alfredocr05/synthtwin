"""The seams of release 40m's three lanes and the landing's own rule, each where two of them meet (landing 40m).

Lane FIXH1 (a stay of the patient; a label's own code makes no long table's key; plan P4-D608), lane FIXJ1 (what the
relations zone draws is no longer undone after the draw; P4-D609), lane FIXI1 (the times of one record, stays on their
dates, fillers kept, codes no dates; P4-D610) and the landing's bands zone (a value a description joins into a band is
never written in the twin as it stands; P4-D611) were built apart on release 40l's sealed head. Where they meet:

* FIXH1 x FIXI1 x FIXJ1, ONE TABLE OF OPERATIONS: an operation's class written beside its own code no longer makes
  the table a long table of results (lane FIXH1), so the stored stay is drawn by the relations zone and not dealt
  again by a keyed zone; lane FIXI1's whole numbers and stays placed on their dates must then hold through the
  relations zone's draw and lane FIXJ1's settle: the stay written whole and equal to its dates, the class beside its
  own code, the times of one day in their order.
* P4-D611 x FIXI1: a stored stay the description bands in people has its joined values written as their band's value
  BEFORE the ties, the bounds and the stored durations read it, so the durations place the dates from the value
  written and a rewritten stay still stands on its dates.

Every table is invented at run time by the standard library's `random` from a seed; nothing is committed. Counts
only.
"""

from __future__ import annotations

import csv
import io
import pathlib
import types
import typing

import pytest

from synthtwin import cli, inside, inside_text, installation
from test_dates_every_spelling import DATES, _moment, _operations

ROWS = 20_000
CODES = {"class 1": "11", "class 2": "12", "class 3": "13", "class 4": "14"}


def _places(folder: pathlib.Path) -> inside.Places:
    return inside.Places(pathlib.Path(folder, "installation", "synthtwin", "inside"), (), (),
                         installation.system_name(), ())


def _twin(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, columns: "dict[str, list[str]]",
          names: "tuple[str, ...]") -> "tuple[list[dict[str, str]], dict[str, object]]":
    """The table through `synthtwin twin` (the patient named, the case number an ID number), the inside record
    written: the twin's rows and the record."""
    text = io.StringIO()
    writer = csv.writer(text, lineterminator="\n")
    writer.writerow(names)
    for row in range(len(columns[names[0]])):
        writer.writerow([columns[name][row] for name in names])
    table = tmp_path / "ops.csv"
    table.write_text(text.getvalue(), encoding="utf-8", newline="\n")
    monkeypatch.setattr(cli, "_INSIDE_RECORD_SHIPPED", True)
    monkeypatch.setattr(inside, "default_places", lambda: _places(tmp_path))
    out = tmp_path / "out"
    out.mkdir()
    code = cli.main(["twin", f"{table}", "--out-dir", f"{out}", "--seed", "1", "--person", "pat_key",
                     "--identifier", "case_key"], small_tables_refused=True)
    assert code in (0, 3), code
    twin = list(csv.DictReader(io.StringIO((out / "ops-twin.csv").read_text(encoding="utf-8"))))
    found = sorted(pathlib.Path(tmp_path, "installation", "synthtwin", "inside").glob("*.synthtwin-inside"))
    assert found
    return twin, inside.load_record(found[-1])


def _stays_on_their_dates(twin: "list[dict[str, str]]") -> "tuple[int, int, int]":
    """The rows whose stay and both dates are present, how many of them hold the stay equal to the days between the
    dates, and how many stays are written with a fraction."""
    read = held = fractions = 0
    for row in twin:
        stay = row["stay_days"]
        if stay and float(stay) != int(float(stay)):
            fractions += 1
        adm, disch = _moment(row["adm"]), _moment(row["disch"])
        if stay and adm is not None and disch is not None:
            read += 1
            held += int(float(stay) == (disch.date() - adm.date()).days)
    return read, held, fractions


def test_an_operations_table_with_its_class_beside_its_code_keeps_its_stays_its_links_and_its_times(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """FIXH1 x FIXI1 x FIXJ1: 20,000 operations, the class beside its own code. No keyed zone stands (the class's code
    is no key, lane FIXH1); the class stands beside its own code on 95 twin rows in 100 or more; every stay is whole and
    99 in 100 equal the days between their dates (lane FIXI1, through the relations zone's draw); no in-room time at or
    before its admission on their day. MUTANT: `inside_keyed.ALIASES_TYPE_NOTHING` off (the class a key again, the
    zone dealing the row's other columns by it); MUTANT: `inside_dates.DURATIONS_YIELD` and `DURATIONS_TRADED` off (the
    stays off their dates). The stays' whole numbers here are the description's twin's own cells, dealt by the draw,
    and this table's order of admission and room holds without the clock links: neither switch is what it measures."""
    columns = _operations(ROWS, 20261216, "iso")
    columns["risk_code"] = [CODES[each] for each in columns["risk_class"]]
    names = ("case_key", "pat_key", *DATES, "risk_class", "risk_code", "stay_days")
    twin, record = _twin(tmp_path, monkeypatch, columns, names)
    zones = record["zones"]
    assert isinstance(zones, dict)
    assert "keyed" not in zones, sorted(zones)
    paired = [row for row in twin if row["risk_class"] in CODES and row["risk_code"]]
    agreeing = sum(1 for row in paired if CODES[row["risk_class"]] == row["risk_code"])
    assert len(paired) >= 19_000 and agreeing >= 0.95 * len(paired), (agreeing, len(paired))
    read, held, fractions = _stays_on_their_dates(twin)
    assert fractions == 0, fractions
    assert read >= 19_000 and held >= 0.99 * read, (held, read)
    rows = [{name: _moment(row[name]) for name in DATES} for row in twin]
    early = 0
    shared = 0
    for moments in rows:
        adm, in_room = moments["adm"], moments["in_room"]
        if adm is not None and in_room is not None and adm.date() == in_room.date():
            shared += 1
            early += int(in_room <= adm)
    assert shared >= 1_000 and early <= 0.002 * shared, (early, shared)


def test_the_stored_durations_place_their_dates_from_the_values_the_bands_zone_wrote(
    monkeypatch: pytest.MonkeyPatch
) -> None:
    """P4-D611 x FIXI1: a stored stay the description bands in people has its joined values written as their band's
    value BEFORE the stored durations place the dates from it (`_durations_placed` reads the twin as the bands zone
    left it), so a rewritten stay still stands on its dates; and the ties and the bounds read it so too. MUTANT: the
    rewrite run after the stored durations (they read the joined `33` and place the discharge 33 days on)."""
    from synthtwin import generation, twinstore

    zone = inside_text.bands_zone_of({"stay_days": {"joined": [["33", "30"]], "comma": False, "affixed": False}})
    record: "dict[str, object]" = {"zones": {inside_text.BANDS_ZONE: zone}}
    twin = generation.Twin(names=("stay_days",), write_header=True, n_rows=3, columns=(), rows=(), outcomes=(),
                           deviations=(), approximations=(), remarks=(), words_drawn=0, seed=0,
                           held_columns=(twinstore.held_column(["2", "33", "5"]),))
    seen: "dict[str, list[str]]" = {}

    def through(twin: object, *rest: object) -> object:
        return twin

    def reading(name: str) -> "typing.Callable[..., object]":
        def step(twin: "generation.Twin", *rest: object) -> "generation.Twin":
            assert twin.held_columns is not None
            seen[name] = twinstore.column_cells(twin.held_columns[0])
            return twin
        return step

    for name in ("_groups_held", "_long_numbers_moved", "_identities_held", "_clocks_linked", "_members_written",
                 "_rare_values_replaced", "_relation_bounds_held"):
        monkeypatch.setattr(cli, name, through)
    for name in ("_gaps_tied_again", "_bounds_held", "_durations_placed"):
        monkeypatch.setattr(cli, name, reading(name))
    monkeypatch.setattr(cli, "_identities_switched_on", lambda: False)
    monkeypatch.setattr(generation, "top_category_held", lambda loaded, held, names: (held, []))
    monkeypatch.setattr(generation, "generate_inside", lambda loaded, record, seed: twin)
    loaded = types.SimpleNamespace(relationships=types.SimpleNamespace(grain=None), columns=())
    cli._twin_drawn("ops-profile.json", loaded, record, 1)
    assert seen == {name: ["2", "30", "5"] for name in ("_gaps_tied_again", "_bounds_held", "_durations_placed")}
