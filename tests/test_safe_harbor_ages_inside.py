"""Release 40i's landing: a column the description top-codes at an age's mark writes no age past 89 in the twin drawn
from the inside record.

THE LEAK (HIPAA; found by the landing's first measure of `K-HZ-20` with its data folder outside every temporary root,
so each table at the row floor wrote its inside record and its twin was drawn from it). Lane SH3's form `ages_in_cells`
at 20,000 rows, answered as a truthful person answers: `age_letter`, ages written `95y` and months written `1100m`,
read as labels and top-coded at 90, had its held-back tail -- the rarer spellings, the months among them -- written
again by the record's text zone from the real cells (`inside_text.MODE_TAIL`): 906 twin cells past 90 years, 902 of
them a real cell. Unanswered, the same form's `age_letter` and `child_age` (held as record numbers, top-coded) were made
up past the mark, 17,398 and 20,000 cells, none a real one, and `ages_bare`'s `person_age` (ages in days read as dates
until answered) had 1,482 cells past 90 years filled as dates, 408 of them a real cell. The description's own twin
writes none.

THE FIX: the text zone never reads a column the description top-codes at an age's mark (`cli._text_zone_mode`), and the
draw writes none from a record that holds one (`generation.kept_by_its_age_mark`): such a column keeps the
description's own twin's cells.
"""

from __future__ import annotations

import pathlib
import typing

import pytest

import age_address_shapes as shapes
import test_safe_harbor_runs_inside as runs_cases
from synthtwin import cli, generation, inside_text, taxonomy

ROWS = 20000


def _measured(folder: pathlib.Path, form: str, answered: bool) -> "dict[str, tuple[int, int]]":
    """Each age column of a form on the shipped route: (twin cells past the 90-year mark, of them equal to a real cell
    past it)."""
    header, rows = shapes.build(form, ROWS, 0)
    computer = folder / "computer"
    with runs_cases._on_a_computer_of_its_own(computer):
        table = shapes.write(folder / "run", form, ROWS, 0)
        shapes.profile(cli.main, table, answered, True, form)
        twin = shapes.generate(cli.main, folder / "run")
        blocks = shapes.blocks(folder / "run")
    assert list(runs_cases._places(computer).private.glob(f"*{runs_cases.inside.SUFFIX}")), "no inside record"
    found: "dict[str, tuple[int, int]]" = {}
    for place, column in enumerate(shapes.FORMS[form]):
        if column.kind != shapes.AGE:
            continue
        top = "top_coded" in blocks.get(column.name, {})
        over = [cell for cell in twin.get(column.name, []) if (read := shapes.in_its_unit(cell, column.unit)) is not None
                and shapes.over_the_mark(read[0], read[1], top)]
        real = {row[place].strip() for row in rows if (read := shapes.in_its_unit(row[place], column.unit)) is not None
                and shapes.over_the_mark(read[0], read[1], False)}
        found[column.name] = (len(over), sum(1 for cell in over if cell.strip() in real))
    return found


def _zone_reads_ages(monkeypatch: pytest.MonkeyPatch) -> None:
    """The record built as before the fix: the zone reads a top-coded column."""
    original = cli._text_zone_mode

    def read(block: object, *rest: typing.Any) -> "tuple[str, list[str]]":
        if isinstance(block, dict) and "top_coded" in block:
            block = {key: value for key, value in block.items() if key != "top_coded"}
        return original(block, *rest)

    monkeypatch.setattr(cli, "_text_zone_mode", read)


def test_a_label_column_of_ages_writes_no_real_age_past_89(tmp_path: pathlib.Path) -> None:
    found = _measured(tmp_path, "ages_in_cells", True)
    assert found["age_letter"] == (0, 0), found
    assert all(over == 0 for over, _real in found.values()), found


def test_a_record_holding_a_tail_of_ages_writes_none_of_it(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # The record built as an earlier release built it (the zone reading the column), the twin drawn by this release.
    _zone_reads_ages(monkeypatch)
    found = _measured(tmp_path, "ages_in_cells", True)
    assert found["age_letter"] == (0, 0), found


def test_mutant_the_zone_reading_a_top_coded_label_column_writes_real_ages(
        tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _zone_reads_ages(monkeypatch)
    monkeypatch.setattr(generation, "kept_by_its_age_mark", lambda column: False)
    # ...the second lock taken off too: since plan P4-D771 the step that writes reads `95y` in any column, and let 30 real ones
    # through where the first lock alone was off.
    monkeypatch.setattr(inside_text, "_says_90", lambda tokens, at: False)
    monkeypatch.setattr(inside_text, "_may_come_out_old", lambda token: False)
    monkeypatch.setattr(taxonomy, "old_ages_said", lambda *_given: [])
    over, real = _measured(tmp_path, "ages_in_cells", True)["age_letter"]
    assert real >= 100 and real * 10 >= over * 9, (over, real)


@pytest.mark.parametrize("form", ("ages_in_cells", "ages_bare"))
def test_unanswered_ages_held_or_read_as_dates_write_none_past_the_mark(tmp_path: pathlib.Path, form: str) -> None:
    found = _measured(tmp_path, form, False)
    assert all(over == 0 for over, _real in found.values()), found
