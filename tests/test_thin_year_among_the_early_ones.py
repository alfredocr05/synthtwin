"""One year of few people costs a column of dates its early years, not the column (version 0.1.1, plan P4-D653).

A column of dates in a table of several rows a patient is described at the finest grain whose every year (month, day)
the floor's people hold, the thin years before the first full one pooled into it. A thin year BETWEEN two full ones gave
the whole column up: on the public drug safety reports one year of 9 reports after a year of 12, with twelve full years
behind them, made up all 8,012 start dates; and the screen said that "fewer than half of its values read as dates",
when 73 in 100 did.

Now the unbroken run of full years that holds nearly every date (nine tenths) is the span, and the dates outside it are
its tails. A column with no such run is held as before, and told why.
"""

from __future__ import annotations

import collections
import contextlib
import csv
import datetime
import io
import json
import pathlib
import random
import typing

import fixtures
import unanswered_identifier_shapes as unanswered
from synthtwin import cli, contract, errors, generation, profile, reading, taxonomy

ROWS = 20_000
PEOPLE = 3_000
FLOOR = 11


def _orders(folder: pathlib.Path, early: "dict[int, int]", unread: int = 0, years: "range" = range(2016, 2026)) -> pathlib.Path:
    """Orders of an invented clinic: a patient key, a start date, a route. ``early`` gives, for each early year, how many
    different patients have two orders in it; every other order falls in ``years``; ``unread`` in 100 dates hold a year
    alone."""
    draw = random.Random(20261224)
    rows: "list[tuple[int, str]]" = []
    for year in early:
        for at in range(early[year]):
            for _twice in range(2):
                rows += [(at * 17 % PEOPLE, (datetime.date(year, 1, 1) + datetime.timedelta(days=draw.randrange(365))).isoformat())]
    first = datetime.date(years[0], 1, 1)
    while len(rows) < ROWS:
        day = first + datetime.timedelta(days=draw.randrange(365 * len(years)))
        rows += [(draw.randrange(PEOPLE), f"{day.year}" if draw.randrange(100) < unread else day.isoformat())]
    draw.shuffle(rows)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "orders.csv"
    lines = [f"REC{80000000 + 7 * who:08d},{day},{draw.choice(('ORAL', 'IV', 'TOPICAL'))}" for who, day in rows]
    path.write_text("patient,started,route\n" + "\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return path


def _described(path: pathlib.Path) -> "tuple[dict[str, typing.Any], str, pathlib.Path]":
    """The date column's block, what the screen said, and the description's path."""
    said = io.StringIO()
    with unanswered.nobody_at_the_keyboard(), contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
        code = cli.main(["profile", f"{path}", "--out-dir", f"{path.parent}", "--replace", "--person", "patient",
                         "--date-column", "started"])
    assert code == 0, said.getvalue()[-2000:]
    found = path.parent / "orders-profile.json"
    document = json.loads(found.read_text(encoding="utf-8"))
    return [block for block in document["columns"] if block["name"] == "started"][0], said.getvalue(), found


def _years(cells: "typing.Iterable[str]") -> "collections.Counter[str]":
    return collections.Counter(cell[:4] for cell in cells if cell)


def test_a_thin_year_among_the_early_ones_leaves_the_column(tmp_path: pathlib.Path) -> None:
    """Years of 14, 9 and 30 patients before ten full ones: the ten full years and the last early one are the span.

    Mutant: `profile._unbroken_run` answering None -- the column is held (0.1.0), and every date of the twin made up."""
    path = _orders(tmp_path / "early", {2012: 14, 2013: 9, 2015: 30})
    block, said, found = _described(path)
    assert block["time_grain"]["rung"] != "held", block["detection_evidence"]
    assert "2012" not in json.dumps(block) and "2013" not in json.dumps(block)
    twin = generation.generate(contract.load_profile(f"{found}"), 0)
    cells = [cell for cell in twin.columns[twin.names.index("started")]]
    real = [row["started"] for row in csv.DictReader(io.StringIO(path.read_text(encoding="utf-8")))]
    written, held = _years(cells), _years(real)
    # No year few people have, every date a real calendar day, and each year on nearly as many rows as in the table.
    assert set(written) == {f"{year}" for year in range(2015, 2026)}
    assert all(datetime.date.fromisoformat(cell) for cell in cells if cell)
    for year in range(2016, 2026):
        assert abs(written[f"{year}"] - held[f"{year}"]) < 0.02 * ROWS, (year, written, held)
    # The early dates stand in the span's first year, as every tail does.
    assert abs(written["2015"] - sum(held[year] for year in ("2012", "2013", "2015"))) < 0.02 * ROWS
    assert "--date-column" not in said


def test_a_run_that_leaves_a_tenth_of_the_dates_outside_holds_the_column(tmp_path: pathlib.Path) -> None:
    """A thin year in the middle: no run of full years holds nine tenths of the dates, so the column stays held, and
    the screen says why. Mutant: the share asked lowered to seven tenths -- the first year of the span would be written
    on a fifth of the rows, which no year of the table holds."""
    path = _orders(tmp_path / "middle", {2013: 1_100, 2014: 1_000, 2015: 6})
    block, said, _found = _described(path)
    assert block["time_grain"]["rung"] == "held"
    reason = " ".join(errors.the_dates_declared_are_hidden("started", block["detection_evidence"]).split())
    assert reason in " ".join(said.split())
    # The untrue sentence of 0.1.0 is gone.
    assert "fewer than half" not in said


def test_values_that_are_no_dates_are_still_told_so(tmp_path: pathlib.Path) -> None:
    """A column named as dates that holds none keeps 0.1.0's message. Mutant: the new message on every held column."""
    path = tmp_path / "orders.csv"
    draw = random.Random(3)
    lines = [f"REC{80000000 + 7 * draw.randrange(PEOPLE):08d},{draw.choice(('soon', 'later', 'never'))},ORAL" for _row in range(ROWS)]
    path.write_text("patient,started,route\n" + "\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    _block, said, _found = _described(path)
    assert "fewer than half of its values read as dates written one way" in " ".join(said.split())


def test_one_rare_label_is_replaced_and_the_others_stay(tmp_path: pathlib.Path) -> None:
    """With the patient named and `no` answered, a label three patients hold on 20 rows is made up alone.

    (Version 0.1.0 does so too; with nobody named it holds the whole column and asks nothing, which is a rule: a label
    of letters alone can be a town or a surname.)"""
    draw = random.Random(5)
    rows = [(draw.randrange(PEOPLE), draw.choice(("Direct", "Emergency", "Ward", "Theatre"))) for _row in range(ROWS - 20)]
    rows += [(at % 3, "Observatory") for at in range(20)]
    draw.shuffle(rows)
    path = tmp_path / "stays.csv"
    path.write_text("patient,source\n" + "\n".join(f"{500000 + who},{what}" for who, what in rows) + "\n",
                    encoding="utf-8", newline="\n")
    document = profile.build_document(
        reading.read_table(f"{path}"), taxonomy.Settings(), ["patient"], subjects=["patient"], safe_harbor_no=["source"],
    )
    written = fixtures.write_profile(tmp_path, "stays-profile.json", document)
    twin = generation.generate(contract.load_profile(f"{written}"), 0)
    cells = collections.Counter(twin.columns[twin.names.index("source")])
    real = collections.Counter(what for _who, what in rows)
    assert "Observatory" not in cells and len(cells) == 5
    for label in ("Direct", "Emergency", "Ward", "Theatre"):
        assert cells[label] == real[label]
