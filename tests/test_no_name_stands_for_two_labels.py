"""No made-up name stands for two labels, however many rare notes a column holds (plan P4-D911).

The description names a label that few people hold `group-7`, and keeps the name's
figures off the real numbers. Where the notes hold numbers of four figures (a weight
in grams, a year, a chart's number) the free figures were spent after some 15,000
names, and every further note was `group-000000`: one made-up sentence then stood on
35,000 of 50,000 rows. Now the names go on in letters. Here the names are asked of
the generator itself, and then of the shipped commands on invented patients with one
note each. Every note is invented, from a seed.
"""

from __future__ import annotations

import collections
import contextlib
import csv
import io
import pathlib
import random
import re

import pytest

from synthtwin import cli, contract, generation, parsing

LETTERS = "[bcdfghjklmnpqrstvwxz]"


def _facts(openings: "dict[int, str]", forms: "dict[str, int] | None" = None) -> contract.TextFacts:
    return contract.TextFacts(
        length=contract.LengthStats(minimum=4, maximum=60, mean=None, p50=None),
        words=contract.WordStats(minimum=1, maximum=9, mean=None), n_all_digits=0, n_code_alphabet=0,
        n_distinct_by_occurrences={"1": 7}, shape_forms=forms or {}, figure_openings=openings,
    )


def _names(count: int) -> "list[str]":
    return [f"group-{step + 1}" for step in range(count)]


def test_a_name_whose_figures_are_spent_goes_on_in_letters() -> None:
    """Twenty thousand names where one opening of four figures is free: each name stays one label's alone, in the same order of cells, the
    ones past the last figure written in letters, no vowel among them, and none with a run of four figures that a real one opens. Mutant:
    `_names_apart` names nobody, by which more than half the cells are one name."""
    cells = _names(20000)
    written, spent = generation._figure_runs_off_the_real([*cells, "routine follow up", cells[-1]], _facts({4: "9"}), (), {"routine follow up": True})
    assert len(set(written)) == 20001 and written[-1] == written[-3] and written[-2] == "routine follow up"
    lettered = [cell for cell in written[:20000] if re.fullmatch(f"group-{LETTERS}+", cell)]
    assert len(lettered) == spent[2] > 5000
    assert sum(1 for cell in written if set(cell[6:]) == {"0"}) == 1
    for cell in written[:20000]:
        figures = cell[6:].lstrip("0")
        assert cell in lettered or (figures.isdigit() and (len(figures) < 4 or figures[0] == "9")) or not figures, cell
    assert len({len(cell) for cell in lettered}) == 1


def test_a_column_with_room_enough_keeps_its_names_as_they_were() -> None:
    """Where the figures last, no letter is written, and the answer is the pair of counts it always was; so is a column whose runs are its
    own cells and no name's (`AB1000`). Mutants: every name in letters; the cells of a published form renamed as well."""
    written, spent = generation._figure_runs_off_the_real(_names(3000), _facts({4: "9"}), ())
    assert len(set(written)) == 3000 and all(cell[6:].isdigit() for cell in written) and len(spent) == 2
    codes = [f"AB{1000 + step}" for step in range(20000)]
    written, spent = generation._figure_runs_off_the_real(codes, _facts({4: "9"}, {"@@%%%%": 20000}), ())
    assert len(spent) == 2 and not any(cell.startswith("group-") for cell in written)
    assert generation._figure_runs_off_the_real(_names(20000), _facts({}), ()) == (_names(20000), [0, 0])


def test_a_name_in_letters_is_no_spelling_the_column_has() -> None:
    """None is an absent value's spelling, a published label, or worn by a form the description publishes: there the letters go one wider.
    Mutants: each of the three not asked."""
    cells = [*_names(20000), "group-bbbbbd"]
    plain = generation._figure_runs_off_the_real(cells, _facts({4: "9"}), ("group-bbbbbc",), {"group-bbbbbd": True})[0]
    assert plain.count("group-bbbbbd") == 1 and "group-bbbbbc" not in plain and "group-bbbbbb" in plain and "group-bbbbbf" in plain
    form = parsing.census_form("group-bbbbbb", {})
    wider = generation._figure_runs_off_the_real(cells, _facts({4: "9"}, {form: 40}), ())[0]
    assert {len(cell) for cell in wider if re.fullmatch(f"group-{LETTERS}+", cell) and cell != "group-bbbbbd"} == {13}


def _notes(form: str, low: int, high: int, people: int) -> "list[str]":
    """One invented note a patient: half share a phrase, half have a number of their own notes beside a pulse and one of four endings."""
    draw = random.Random(form)
    ends = ("walks well", "needs a ride", "uses a walker", "no stairs")
    return [f"{form.format(draw.randrange(low, high))}, HR {round(draw.gauss(80, 12))}, {draw.choice(ends)}" if person % 2 else "routine follow up" for person in range(people)]


@pytest.mark.parametrize(("form", "low", "high", "lettered"), [("EFW {} g", 1500, 4500, True), ("EBL {} ml", 100, 999, False)])
def test_the_commands_give_every_rare_note_a_name_of_its_own(tmp_path: pathlib.Path, form: str, low: int, high: int, lettered: bool) -> None:
    """36,000 invented patients with one note each, described and generated by the commands: the twin has as many different rare notes as the
    table, none on more rows than the commonest real one, and its report says that names went on in letters, where the notes hold a weight of
    four figures and only there. Mutant: `_names_apart` names nobody: the commonest name stands on more than 2,000 rows."""
    cells = _notes(form, low, high, 36000)
    table, out = tmp_path / "births.csv", tmp_path / "out"
    out.mkdir()
    draw = random.Random(1)
    with table.open("w", encoding="utf-8", newline="") as file:
        csv.writer(file, lineterminator="\n").writerows(
            [["patient_id", "score", "note"], *([f"P{100000 + 7 * person}", f"{draw.gauss(50, 12):.1f}", cell] for person, cell in enumerate(cells))])
    said = io.StringIO()
    with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
        described = cli.main(["profile", str(table), "--out-dir", str(out), "--person", "patient_id"])
        made = cli.main(["generate", str(out / "births-profile.json"), "--out-dir", str(out), "--seed", "7"])
    assert described == 0 and made in (0, 3), said.getvalue()[-2000:]
    twin = [row["note"] for row in csv.DictReader((out / "births-twin.csv").open(encoding="utf-8", newline=""))]
    real, names = [collections.Counter(cell for cell in each if cell != "routine follow up") for each in (cells, twin)]
    assert sum(names.values()) == sum(real.values()) == 18000
    assert len(names) == len(real) and max(names.values()) <= max(real.values())
    assert any(re.fullmatch(f"group-{LETTERS}+", name) for name in names) == lettered
    report = "".join(path.read_text(encoding="utf-8") for path in out.iterdir() if path.suffix in (".md", ".txt", ".html"))
    assert ("goes on in letters" in report) == lettered
