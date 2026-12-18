"""Gate file of lane CAT-B: the health data zoo counts the misses `validate` reports, not the engine's first measure.

`synthtwin validate` hands the engine's first measure to its drawn-twin step
(`cli._outcome_of_a_drawn_twin`) before it reports. On a twin drawn from the
inside record that step reports as AUTHORIZED-DEVIATION, with its citation,
the obligations of a date column the dates zone made up that only the made-up
day of the month moves (the owner's ruling of 2026-11-22), and the report, the
screen and the exit status say so. The zoo's walk (`health_zoo.run_table`)
read the first measure, so each such obligation was counted a failure of its
kind that no report showed; the type battery already reads the report's own
verdicts for the same reason (`types_zoo.report_misses`).

The walk is run on the labs export at 600 rows with its twin spoiled by hand
between generate and validate (as `test_health_zoo.py`'s capture case does), so
validate misses several checks, and the drawn-twin step is made to excuse one
of them, as it excuses a made-up day's obligations on a drawn twin.

WHAT IT HOLDS (each clause red on its mutant):

* A miss the reported outcome excuses is not in the walk's misses, which keep
  the engine's order, and it fails no kind (mutant: the walk reads the engine's
  first measure again).
* It is kept apart in `misses_excused`, and `zoo_measures` counts it there
  (mutants: the excused list left empty; the count dropped).
* Where the step excuses nothing, the misses are the engine's, and nothing is
  excused (mutant: every miss called excused).
"""

from __future__ import annotations

import dataclasses
import pathlib

import pytest

import health_zoo as zoo

SMALL = 600
SEED = 20261016


def _spoiled_walk(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, excuse_first: bool
) -> "tuple[dict, list[list[str]]]":
    """The labs walk with its twin halved before validate; the engine's own MISSED checks beside it."""
    from synthtwin import cli, validation

    table = zoo.table_named("labs")
    twin = tmp_path / "labs-twin.csv"
    quietly = zoo._quietly

    def spoiling(arguments: "list[str]", small_tables_refused: bool = False) -> "tuple[int, str]":
        code, error = quietly(arguments, small_tables_refused)
        if arguments[0] == "generate" and code == 0:
            lines = twin.read_text(encoding="utf-8").split("\n")
            twin.write_text("\n".join(lines[: len(lines) // 2]) + "\n", encoding="utf-8", newline="\n")
        return code, error

    engine: "list[list[str]]" = []
    step = cli._outcome_of_a_drawn_twin

    def drawn_step(description: str, measured: str, outcome: "validation.Outcome") -> "validation.Outcome":
        engine.extend([one.column, one.subcheck or one.fact] for one in outcome.checks
                      if one.verdict == validation.MISSED)
        changed = step(description, measured, outcome)
        if not excuse_first:
            return changed
        checks = list(changed.checks)
        for place, one in enumerate(checks):
            if one.verdict == validation.MISSED:
                checks[place] = dataclasses.replace(one, verdict=validation.AUTHORIZED_DEVIATION,
                                                    citation="excused for the test")
                break
        return dataclasses.replace(changed, checks=tuple(checks))

    monkeypatch.setattr(zoo, "_quietly", spoiling)
    monkeypatch.setattr(cli, "_outcome_of_a_drawn_twin", drawn_step)
    result = zoo.run_table(table, tmp_path, SMALL, SEED + zoo.TABLES.index(table))
    return result, engine


def test_a_miss_the_report_excuses_fails_no_kind(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    result, engine = _spoiled_walk(tmp_path, monkeypatch, excuse_first=True)
    assert result["steps"]["validate"]["exit"] == 3, result["steps"]
    assert len(engine) >= 2, engine
    excused = engine[0]
    assert result["misses"] == engine[1:]
    assert result["misses_excused"] == [excused]
    named = f"miss {excused[0]} -- {excused[1]}"
    for verdict in zoo.per_kind([result]).values():
        assert named not in verdict["failures"], verdict["failures"]
    measured = zoo.zoo_measures([result])["K-HZ-02"]
    assert measured["validate_misses"] == len(engine) - 1
    assert measured["validate_misses_excused"] == 1


def test_where_nothing_is_excused_the_misses_are_the_engines(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    result, engine = _spoiled_walk(tmp_path, monkeypatch, excuse_first=False)
    assert engine and result["misses"] == engine
    assert result["misses_excused"] == []
    assert zoo.zoo_measures([result])["K-HZ-02"]["validate_misses_excused"] == 0
