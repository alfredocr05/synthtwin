"""A table's own patient number, where some patients write theirs in another length (version 0.1.1, plan P4-D650).

A table of several rows a patient names no form of the patient number that fewer than 11 patients hold, nor the next
rarest one with it. What had to go with the forms went too far: with 6,000 patients, 4 of them with a number of 8
figures and 80 of 10 beside 9, version 0.1.0 stopped after all the computing ("no spelling left that the table's record
numbers leave free"); with 10,000, 5 of them with 7 figures beside 6, the twin drawn from the description alone held 117
real patient numbers.

* The description is what it was but for one entry: the opening every number shares stays while a form stays named.
* The loader reads the width past every real number back from the longest length the description publishes, so a
  description version 0.1.0 wrote needs no second reading of the table. Drawn alone, every number whose form is not
  named takes that width, and none is a real one.
* Beside its private record the twin keeps the lengths few patients hold, as version 0.1.0 wrote them; the spare width
  is used only where no spelling is left without it, or where the record could not write the column.
"""

from __future__ import annotations

import collections
import contextlib
import io
import json
import pathlib
import typing

import pytest

import fixtures
import identifier_room_shapes as room
import unanswered_identifier_shapes as unanswered
from synthtwin import cli, contract, generation, inside, inside_text, installation, parsing, patient_layer, twinstore

ROWS = 20_000
FLOOR = 11
# Two rare lengths beside the common one: 0.1.0 wrote no twin. One, held by five patients: no form is named.
TWO = "person_two_rare_widths"
ONE = "person_one_rare_width"


def _places(folder: pathlib.Path) -> inside.Places:
    """The run's own private folder, outside every temporary root, as on a person's computer."""
    return inside.Places(pathlib.Path(folder, "installation", "synthtwin", "inside"), (), (),
                         installation.system_name(), ())


@contextlib.contextmanager
def _on_a_computer_of_its_own(folder: pathlib.Path) -> "typing.Iterator[None]":
    """The private record switched on, its folder the run's own, nobody at the keyboard, the screen kept."""
    said = io.StringIO()
    with pytest.MonkeyPatch.context() as patch, fixtures.another_installation(folder / "installation"), \
            unanswered.nobody_at_the_keyboard(), contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
        patch.setattr(cli, "_INSIDE_RECORD_SHIPPED", True)
        patch.setattr(inside, "default_places", lambda: _places(folder))
        yield


def _described(folder: pathlib.Path, name: str) -> "dict[str, typing.Any]":
    """One invented table described with its patient column named and its private record kept."""
    header, rows, column, _declared = room.rows_of(name, ROWS)
    (folder / "table").mkdir(parents=True)
    (folder / "out").mkdir()
    table = folder / "table" / "t.csv"
    table.write_text("\n".join(",".join(row) for row in [header, *rows]) + "\n", encoding="utf-8", newline="\n")
    with _on_a_computer_of_its_own(folder):
        assert cli.main(["profile", f"{table}", "--out-dir", f"{folder / 'out'}", "--person", column, "--replace"]) == 0
    place = header.index(column)
    records = sorted(_places(folder).private.glob(f"*{inside.SUFFIX}"))
    return {
        "folder": folder, "column": column, "place": place, "real": [row[place] for row in rows],
        "path": folder / "out" / "t-profile.json", "record": inside.load_record(records[0]),
    }


@pytest.fixture(scope="module")
def made(tmp_path_factory: pytest.TempPathFactory) -> "dict[str, dict[str, typing.Any]]":
    return {name: _described(tmp_path_factory.mktemp(name) / "run", name) for name in (TWO, ONE)}


def _numbers(described: "dict[str, typing.Any]", inside_too: bool) -> "list[str]":
    """The twin's patient numbers, drawn beside the private record or from the description alone (seed 0)."""
    loaded = contract.load_profile(f"{described['path']}")
    if inside_too:
        drawn = generation.generate_inside(loaded, described["record"], 0)
    else:
        drawn = generation.generate_held(loaded, 0)
    assert drawn.held_columns is not None
    return twinstore.column_cells(drawn.held_columns[described["place"]])


def _lengths(cells: "typing.Iterable[str]") -> "dict[int, int]":
    """How many different numbers are written in each length."""
    return dict(collections.Counter(len(cell) for cell in set(cells)))


def _real_again(described: "dict[str, typing.Any]", cells: "list[str]") -> int:
    """How many different twin numbers are a real one, read with and without the noughts before them."""
    real = {parsing.merged_key(cell) for cell in described["real"]}
    return len({cell for cell in cells if parsing.merged_key(cell) in real})


def _facts(described: "dict[str, typing.Any]") -> contract.IdentifierFacts:
    facts = contract.load_profile(f"{described['path']}").columns[described["place"]].facts
    assert isinstance(facts, contract.IdentifierFacts)
    return facts


def test_the_opening_every_number_shares_stays_while_a_form_is_named() -> None:
    """A form of too few patients goes with its own opening and exclusions; the column's opening stays (P4-D650).

    Mutant: the entries of a named form kept alone, 0.1.0's rule -- `(column)` falls out, and code testing how a
    patient number opens (`P`) meets others in the twin.
    """
    block = {
        "layout_forms": {"@" + "%" * 9: 5916, "@" + "%" * 10: 80, "(withheld)": 4},
        "layout_prefixes": {"(column)": "P"},
        "layout_exclusions": {"@" + "%" * 9: "@9" + "%" * 8, "@" + "%" * 10: "@9" + "%" * 9, "(spill)": "P" + "%" * 11},
    }
    kept = patient_layer._person_counts_floored(block, FLOOR)
    assert kept["layout_forms"] == {"(withheld)": 84, "@" + "%" * 9: 5916}
    assert kept["layout_prefixes"] == {"(column)": "P"}
    # The spare width is the loader's to read back, in a description made before as in this one.
    assert kept["layout_exclusions"] == {"@" + "%" * 9: "@9" + "%" * 8}
    # No form left to name: no opening either (LP1).
    block["layout_forms"] = {"@" + "%" * 9: 20, "(withheld)": 4}
    bare = patient_layer._person_counts_floored(block, FLOOR)
    assert bare["layout_forms"] == {"(withheld)": 24}
    assert bare["layout_prefixes"] == {} and bare["layout_exclusions"] == {}


def test_the_spare_width_is_read_back_for_the_patient_column_alone(
    made: "dict[str, dict[str, typing.Any]]", tmp_path: pathlib.Path
) -> None:
    """One figure more than the longest published length, on the column named as the patient's and no other (P4-D650).

    Mutant: the loader's read-back dropped -- `spare_width` is empty. Mutant: read back on every column of record
    numbers -- the same block under a table naming no patient column gains one, and its twin moves.
    """
    for name, longest in ((TWO, 10), (ONE, 7)):
        document = json.loads(made[name]["path"].read_text(encoding="utf-8"))
        block = document["columns"][made[name]["place"]]
        assert block["max_length"] == longest and "(withheld)" in block["layout_forms"]
        assert parsing.EXCLUSION_SPILL not in block["layout_exclusions"]
        facts = _facts(made[name])
        assert facts.spare_width == "%" * (longest + 1)
        assert facts.layout_exclusions[parsing.EXCLUSION_SPILL] == (facts.spare_width,)
    from synthtwin.contract import _identifier_facts

    other = _identifier_facts(block, "here", block["n_present"], block["n_distinct"], FLOOR, True)
    assert other.spare_width == "" and parsing.EXCLUSION_SPILL not in other.layout_exclusions


def test_drawn_from_the_description_alone_no_number_is_a_real_one(
    made: "dict[str, dict[str, typing.Any]]"
) -> None:
    """Every number of a form not named is written wider than the longest real one (P4-D650).

    Mutant: the loader's read-back dropped -- the first table's twin stops ("no spelling left") and the second's
    numbers count up in six figures through the real ones.
    """
    for name, wide in ((TWO, 11), (ONE, 8)):
        cells = _numbers(made[name], inside_too=False)
        assert _real_again(made[name], cells) == 0, name
        lengths = _lengths(cells)
        assert lengths[wide] == made_of(made[name]), (name, lengths)
        assert len(set(cells)) == len(set(made[name]["real"]))


def made_of(described: "dict[str, typing.Any]") -> int:
    """How many different numbers the description counts in forms it does not name."""
    block = json.loads(described["path"].read_text(encoding="utf-8"))["columns"][described["place"]]
    return int(block["layout_forms"]["(withheld)"])


def test_beside_its_record_the_lengths_few_patients_hold_stay(made: "dict[str, dict[str, typing.Any]]") -> None:
    """The twin drawn beside the private record keeps the published longest length, and holds no real number (P4-D650).

    Mutant: the spare width kept beside the record (`_spare_widths_aside` returning its description) -- 10,000
    numbers of eight figures where the real ones have six and, five of them, seven. Mutant: the second try dropped
    (`_spelled_with_its_spare_width` letting the first one's refusal through) -- the first table's twin stops, as in
    0.1.0.
    """
    for name, common, longest in ((TWO, 9, 10), (ONE, 6, 7)):
        cells = _numbers(made[name], inside_too=True)
        lengths = _lengths(cells)
        real = _lengths(made[name]["real"])
        assert _real_again(made[name], cells) == 0, name
        assert max(lengths) == longest and lengths[common] >= real[common] * 0.99, (name, lengths, real)
        assert len(set(cells)) == len(set(made[name]["real"]))


def test_a_patient_column_its_record_could_not_write_takes_the_spare_width(
    made: "dict[str, dict[str, typing.Any]]", monkeypatch: pytest.MonkeyPatch
) -> None:
    """Drawn without the spare width for its record's sake, a column the record then does not write is written with it.

    Mutant: the last step of `generation.generate_inside` dropped -- the numbers counted up in six figures stay, and
    some are real ones.
    """
    writes = inside_text.write_column

    def refused(*given: "typing.Any", **named: "typing.Any") -> "typing.Any":
        if made[ONE]["column"] in given or made[ONE]["column"] in named.values():
            return None
        return writes(*given, **named)

    monkeypatch.setattr(inside_text, "write_column", refused)
    cells = _numbers(made[ONE], inside_too=True)
    assert _real_again(made[ONE], cells) == 0
    assert set(_lengths(cells)) == {8}
