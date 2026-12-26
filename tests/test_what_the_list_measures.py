"""The measures the quality list gained at version 0.1.1 see what they are named for (plans P4-D622 to P4-D625).

Each of them reads a twin on an invented table of 20,000 rows or more, which
the suite does not make; here each is held, in a few seconds, to the two
things a measure must do: read nothing wrong on a FRESH table drawn by the
same maker from another seed, the best any twin can do, and see the fault it
is there for on a table that has it. And the list's own rule for a minimum
(`kpi_rules.minimums_behind`): none stands behind the value recorded beside
it by more than the spread written there.
"""

from __future__ import annotations

import ast
import copy
import csv
import datetime
import importlib
import io
import json
import os
import pathlib
import random
import re
import subprocess
import sys
import types
from collections.abc import Callable, Iterator

import pandas as pd
import pytest

import hospital_orders as orders
import kpi_rules
import ordinary_items as items
import rare_texts
import twin_routes
import visit_events as visits

LEDGER = kpi_rules.load_ledger()


# -- a minimum stands at what was measured (plan P4-D624) ------------------------------------


def _behind(change: "dict[str, object]") -> "list[str]":
    entry: "dict[str, object]" = {
        "rule_kind": "at_most", "key_kinds": {"right": "at_least", "growth": "ratio_below", "leaks": "exact", "speed": "seconds_below"},
        "expected": {"faults": 3, "right": 70, "growth": 2.1, "leaks": 0, "speed": 60},
        "value_at": {"date": "2026-12-24", "value": {"faults": 3, "right": 70, "growth": 2.0, "leaks": 0, "speed": 9.0}},
        "spread": {"growth": 0.1},
    }
    entry.update(change)
    return kpi_rules.minimums_behind(entry)


@pytest.mark.parametrize("change, said", [
    ({}, ""),
    ({"spread": {}}, "2.1 of growth"),
    ({"expected": {"faults": 5, "right": 70}, "spread": {}}, "5 of faults"),
    ({"expected": {"faults": 3, "right": 60}, "spread": {}}, "60 of right"),
    ({"expected": {"faults": 5, "right": 60}, "spread": {"faults": 2, "right": 10}}, ""),
    ({"expected": {"faults": 5, "right": 60}, "spread": {"faults": 2, "right": 9}}, "60 of right"),
    ({"expected": {"faults": 5}, "spread": {"faults": "clock"}}, ""),
    ({"expected": 5, "value_at": {"date": "2026-12-24", "value": 3}, "spread": {}}, "5 of its value"),
    # a red key keeps its limit, and no spread is asked of it
    ({"expected": {"faults": 1}, "spread": {}}, ""),
    # no value of version 0.1.0 yet: said once, and only of a value older than it
    ({"expected": {"faults": 5}, "spread": "not measured"}, "raise its minimums"),
    ({"expected": {"faults": 5}, "spread": "not measured", "value_at": {"date": "2026-12-15", "value": {"faults": 3}}}, ""),
    # a spread that says nothing
    ({"spread": {"growth": 0}}, "nor, for each key"),
    ({"spread": {"growth": True}}, "nor, for each key"),
    ({"spread": {"growth": "a little"}}, "nor, for each key"),
    ({"spread": {"growth": 0.1, "gone": 1}}, "nor, for each key"),
    ({"spread": "some"}, "nor, for each key"),
])
def test_a_minimum_left_behind_its_value_is_named(change: "dict[str, object]", said: str) -> None:
    """Every way a bound may stand to its value: at it, behind it, behind it within a stated spread, red, or not yet measured.

    Red on: the comparison turned round for `at_least`; the spread not
    subtracted; `not measured` let stand beside a new value.
    """
    behind = _behind(change)
    assert (len(behind) == 1 and said in behind[0]) if said else behind == [], behind


def test_the_ledger_names_a_minimum_lowered_by_more_than_its_spread() -> None:
    """On the ledger itself: a minimum put back where an older version stood is a fault of the list, entry by entry.

    Red on: the call of `minimums_behind` taken out of
    `kpi_rules.integrity_problems`. MEASURED before the minimums were raised:
    79 entries, 271 keys.
    """
    put_back = {"K-S4-20": ("widest_spread_off_per_thousand", 20.0), "K-S3-65": ("tables", 107), "K-HZ-14": ("items_failing", 2)}
    ledger = copy.deepcopy(LEDGER)
    for entry in ledger["entries"]:
        if entry["id"] in put_back:
            key, older = put_back[entry["id"]]
            assert entry["expected"][key] != older, entry["id"]
            entry["expected"][key] = older
    found = kpi_rules.integrity_problems(ledger)
    assert len(found) == len(put_back) and all("stands behind" in problem for problem in found), found
    for entry_id, (key, _older) in put_back.items():
        assert any(problem.startswith(entry_id) and f" of {key} " in problem for problem in found), (entry_id, found)


# -- the answers a measuring program hands back (plan P4-D623) ------------------------------

# Files recorded as they were typed, and a program that only reads the word; and the careful person of the question tests, whose runs write
# no description while a question stands open, so that no earlier one refuses an answered round.
_TYPED_AS_RECORDED = {"tests/stage5_battery.py", "tools/measurements/kpi_types_and_flags.py", "tests/kpi_rules.py", "tests/careful_person.py"}


def test_every_program_that_hands_answers_back_may_replace_its_own_description() -> None:
    """No measuring program or shared helper answers a questions file without the option an answered round needs.

    Version 0.1.0's check reads this computer's record of earlier
    descriptions and refuses the second round without it; 27 of the 102
    items of K-HZ-25 failed for that alone. Red on: `answers_back` put back
    to the two older words in any of them.
    """
    root = kpi_rules.REPO_ROOT
    files = [p for p in sorted((root / "tests").glob("*.py")) if not p.name.startswith("test_")] + sorted(kpi_rules.MEASUREMENTS.glob("*.py"))
    without = []
    for path in files:
        text, name = path.read_text(encoding="utf-8"), path.relative_to(root).as_posix()
        answers = '"--answers"' in text or "answers_back(" in text
        if answers and name not in _TYPED_AS_RECORDED and not re.search(r"answers_back\(|--replace-description|replace_description=True", text):
            without.append(name)
    assert without == []
    assert kpi_rules.answers_back("q.json") == ["--answers", "q.json", "--replace-description"]


def test_a_count_of_days_is_answered_for_as_the_person_who_holds_it(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """K-S3-60's program hands `no` back where a run asks whether day counts are ZIP codes, and so measures them as the dates they are.

    Red on: the answer not handed back. 29 of its 42 declared columns were
    then twinned as held numbers, and the list asked nothing of them.
    """
    monkeypatch.syspath_prepend(str(kpi_rules.MEASUREMENTS))
    driver = importlib.import_module("kpi_counted_dates")
    cells = driver.battery.cells(driver.battery.BY_NAME["xl_date"], 300, 0)[0]
    came = driver._quiet_trip(tmp_path / "days", cells, "excel-1900")
    assert [came.get(step) for step in ("profile", "generate", "twin", "source")] == [0, 0, 0, 0]
    assert isinstance(came["facts"], driver.contract.DatetimeFacts) and came["facts"].count_form is not None


def test_a_listed_date_is_counted_in_the_unit_its_column_is_published_in(monkeypatch: pytest.MonkeyPatch) -> None:
    """K-S3-46: a column with days that few people hold lists months or quarters, and each count is the whole span's.

    Read by the day the real column itself held none of them, and the entry
    said so of every twin (305 dates off, on 0.1.0 and on 0.1.1). MUTANT: each
    cell counted on its own day whatever the column's unit.
    """
    monkeypatch.syspath_prepend(str(kpi_rules.MEASUREMENTS))
    monkeypatch.setattr(kpi_rules, "guard_this_tree", lambda: None)
    heavy = importlib.import_module("kpi_heavy_dates")
    cells = ["2023-02-06"] * 3 + ["2023-02-13"] * 4 + ["2023-03-27"] * 2 + [""]
    months = {"time_grain": {"rung": "month"}, "heavy_dates": [{"date": "2023-02-01", "count": 7}, {"date": "2023-03-01", "count": 2}]}
    quarters = {"time_grain": {"rung": "quarter"}, "heavy_dates": [{"date": "2023-01-01", "count": 9}]}
    days = {"heavy_dates": [{"date": "2023-02-06", "count": 3}, {"date": "2023-02-13", "count": 4}]}
    assert [heavy._off(block, cells) for block in (months, quarters, days)] == [0, 0, 0]
    assert [heavy._off(block, cells[1:]) for block in (months, quarters, days)] == [1, 1, 1]


def test_the_description_alone_is_a_road_taken_on_purpose(monkeypatch: pytest.MonkeyPatch) -> None:
    """The two programs that judge the twin of the description alone say so in their code, and the switch is the product's own.

    Red on: the call dropped from `kpi_stage5.py`, whose files are compared
    byte for byte with a recording made on a computer that kept no record.
    """
    from synthtwin import cli

    monkeypatch.setattr(cli, "_INSIDE_RECORD_SHIPPED", True)
    kpi_rules.the_description_alone()
    assert cli._INSIDE_RECORD_SHIPPED is False
    for driver in ("kpi_stage5.py", "kpi_reliability_battery.py"):
        assert "kpi_rules.the_description_alone()" in (kpi_rules.MEASUREMENTS / driver).read_text(encoding="utf-8"), driver


# -- a measuring program whose table gets no description ends red (plan P4-D623) ------------


def _described_by(tree: ast.AST) -> "Iterator[ast.Call]":
    """The calls that hand the describing command its words: a list beginning with "profile", alone or added to."""
    for node in ast.walk(tree):
        for given in node.args if isinstance(node, ast.Call) else []:
            while isinstance(given, ast.BinOp):
                given = given.left
            if isinstance(given, ast.List) and given.elts and isinstance(given.elts[0], ast.Constant) and given.elts[0].value == "profile":
                yield node  # type: ignore[misc]


def _programs() -> "Iterator[tuple[str, ast.Module]]":
    """Every measuring program and every shared helper of the tests, by its path in the repository, read as code."""
    files = sorted(kpi_rules.MEASUREMENTS.glob("*.py")) + [p for p in sorted((kpi_rules.REPO_ROOT / "tests").glob("*.py")) if not p.name.startswith("test_")]
    for path in files:
        yield path.relative_to(kpi_rules.REPO_ROOT).as_posix(), ast.parse(path.read_text(encoding="utf-8"))


_RULES_OFF = ("guard_this_tree", "the_small_table_refusal_off")


def _turns_them_off(node: ast.AST) -> bool:
    return isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in _RULES_OFF


def _describes_before_the_rules_are_off(tree: ast.Module) -> bool:
    """Whether ``main`` can return, or go to a function of its own file, before the call that turns the two rules off; never where the module itself makes that call."""
    if any(isinstance(node, ast.Expr) and _turns_them_off(node.value) for node in tree.body):
        return False
    own = {node.name: node for node in tree.body if isinstance(node, ast.FunctionDef)}
    reached = list(ast.walk(own["main"]))
    off = [node.lineno for node in reached if _turns_them_off(node)]  # type: ignore[attr-defined]
    on = [node.lineno for node in reached if isinstance(node, ast.Return) or (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in own)]
    return not off or min(on, default=off[0]) < min(off)


def test_every_program_whose_child_describes_a_table_turns_the_two_rules_off_there_too() -> None:
    """A program that starts itself again and describes tables turns the rules off before its child can go anywhere.

    The guard turns two rules off for a measuring program: the one that
    refuses a small table, and version 0.1.0's, that nothing is described
    while a question stands open and nobody is at the keyboard. Five
    programs took their child's road before it: K-S4-09, K-S4-11, K-S4-12,
    K-S4-23 and K-S6-15 ended with an error, and the three largest tables of
    K-S6-02 were counted unread. Red on: the first line of `main` taken out
    of any of the five.
    """
    children = {name: tree for name, tree in _programs() if "sys.executable" in ast.unparse(tree) and list(_described_by(tree)) and name.startswith("tools/")}
    assert {f"tools/measurements/kpi_{name}.py" for name in ("describe_groups", "generate_memory", "validate_groups", "chain_describe_scale", "chain_recount")} <= set(children)
    assert [name for name, tree in children.items() if _describes_before_the_rules_are_off(tree)] == []


def _a_table_with_a_question(path: pathlib.Path) -> pathlib.Path:
    """1,500 codes written with leading noughts: fewer rows than the command takes, and a question it asks the person."""
    path.parent.mkdir(parents=True, exist_ok=True)
    importlib.import_module("kpi_padded_generate").write_column(path, 1500)
    return path


@pytest.mark.parametrize("program, words, written", [
    ("describe_groups", ["run", "{table}", "{out}"], "mixed-profile.json"),
    ("generate_memory", ["describe", "{table}", "{out}"], "mixed-profile.json"),
    ("validate_groups", ["describe", "mixed", "1500", "{folder}"], "desc/mixed-profile.json"),
    ("chain_describe_scale", ["run", "{table}", "{out}"], "mixed-profile.json"),
    ("chain_recount", ["--one", "sweep:year_fixed", "1500"], ""),
])
def test_the_child_of_each_program_gets_a_description_though_questions_stand_open(
    program: str, words: "list[str]", written: str, tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Each program's own child, by its own command, on a small table that raises a question: exit 0 and a description.

    Red on: the first line of `main` taken out of that program.
    """
    monkeypatch.syspath_prepend(str(kpi_rules.MEASUREMENTS))
    table = _a_table_with_a_question(tmp_path / "mixed.csv")
    out = tmp_path
    argv = [word.format(table=table, out=out, folder=tmp_path) for word in words]
    done = subprocess.run([sys.executable, str(kpi_rules.MEASUREMENTS / f"kpi_{program}.py"), *argv], capture_output=True, text=True, check=False)
    assert done.returncode == 0, done.stderr[-600:]
    assert json.loads(done.stdout.strip().splitlines()[-1])["exit"] == 0
    assert not written or (tmp_path / written).is_file()


def test_the_keyboard_stand_in_names_the_columns_a_list_asks_about(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """K-HZ-31, K-HZ-32: an answer that one of the round's lists takes is typed there, as the column's name, and reaches the program.

    The stand-in typed the list's [1] whatever its answers said, so the grades
    answered `no` stayed hidden and five levels that 11 people or more hold
    were counted as lost at each of four tables. MUTANT: [1] typed at every list.
    """
    import keyboard_answers_measures as measures
    from synthtwin import cli

    monkeypatch.setattr(cli, "_PROFILE_ONE_ROUND", True)  # as a person gets it: the suite puts the questions one by one
    source, _keys = measures.people_table(tmp_path, "crossing", rows=2_000, people=100)
    _result, screen, typist = measures.typed_run(
        ["profile", f"{source}", "--identifier", "subject_id", "--identifier", "clinician_id"], {"severity": ("no",)}, "subject_id", refused=False
    )
    assert "COLUMNS THAT MAY NAME A PERSON, A PLACE OR A DATE" in screen
    assert (typist.typed, typist.refused, typist.mismatched) == (1, 0, 0)
    assert measures._levels_by_said_persons(source, "subject_id") == (0, 0)


def test_the_file_the_keyboard_and_the_text_lines_give_one_description(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """K-HZ-31 in small: the three ways of answering give one description, and so does the line each run prints to repeat it.

    The tables: a report with a title; two columns of two-figure years, each
    with an answer of its own; a pressure beside number columns; a survey
    whose person only an answer names. Read at 20,000 rows on both versions,
    the entry counted 14 of 14 tables as differing, by its own stand-in: it
    knew the questions as they were put one by one, not the one round.
    MUTANTS, each in tests/keyboard_answers_measures.py: `_each_of_a_group`
    handing back '' (the birth years take the operations' century); the
    checklist left blank in `_answered` (what is declared differs);
    `--replace` left out of `_repeated`; `people` not handed to the stand-in
    (the survey's person stays unnamed at the keyboard).
    """
    import keyboard_answers_measures as measures
    from synthtwin import cli

    shipped = cli.run
    monkeypatch.setattr(cli, "_PROFILE_ONE_ROUND", True)  # as a person gets it: the suite puts the questions one by one
    monkeypatch.setattr(cli, "run", lambda argv, **named: shipped(argv, **{**named, "small_tables_refused": False}))
    monkeypatch.setattr(measures, "ROWS", 1_000)
    monkeypatch.setattr(measures, "PEOPLE", 100)
    kinds = ("titled_report", "registry_extract", "vitals", "redcap")
    value = measures.k_hz_31(tmp_path, kinds, look_alikes=False)
    per_table = value.pop("per_table")
    assert isinstance(per_table, dict) and set(per_table) == {*kinds, "numbers"}
    assert {name: told for name, told in value.items() if name not in ("tables", "seconds") and told} == {}, per_table
    assert all(per_table[kind]["repeat_lines"] == 2 for kind in kinds)
    assert all(per_table[kind]["typed"] > 1 for kind in kinds), "premise: the keyboard's answers are typed, not left at [1]"


def test_the_stand_in_types_a_name_only_where_a_list_shows_it() -> None:
    """A name is typed where its own line stands on the list and its answer is not the list's [1]; a longer name of the same beginning is another column."""
    import keyboard_answers_measures as measures

    typist = measures.Typist([], {"dose": ("no",), "dose_unit": ("keep",), "sodium": "measurement", "site": ("code",), "record_no": [((), "", "identifier")]})
    released = "COLUMNS WITH RARE VALUES\n====\n  column      with 1                        to show its rare values, type\n"
    row = "  {0}   keep its rare values hidden   {0}\n"
    assert typist._named(released + row.format("dose     ") + row.format("dose_unit")) == ["dose"]
    assert typist._named(released + row.format("dose_unit")) == []
    numbers = "NUMBER COLUMNS: MEASUREMENTS OR CODES?\n====\nThese columns are read as measurements:\n  sodium, site, record_no\n    [1] keep these readings\nTo change one, type its name, for example: dose code"
    assert typist._named(numbers) == ["site code", "record_no hide"]
    assert typist._named("ANOTHER LIST\n" + row.format("dose")) == []


def test_each_way_of_saying_who_the_rows_are_about_is_a_first_run(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """K-HZ-32 describes one table under one name in five ways, and each begins with an empty record of earlier descriptions.

    `synthtwin profile` refuses a second, different summary of a table it has
    summarised before: with one record for all five, the four after the first
    were refused and the entry counted them against the program. Nothing is
    described here; each run only notes the record it would have met. MUTANT:
    the ways taken as they stand, in the folder of the whole run.
    """
    import keyboard_answers_measures as measures
    from synthtwin import cli, installation

    met: "list[tuple[str, bool]]" = []

    def stopped(*_words: object, **_named: object) -> "tuple[object, str]":
        place = installation.data_folder()
        record = json.loads((place / installation.LEDGER_FILE).read_text(encoding="utf-8"))
        met.append((str(place), record["tables"] == []))
        return types.SimpleNamespace(verdict="refused"), ""

    monkeypatch.setattr(measures, "_severity_answered", stopped)
    monkeypatch.setattr(measures, "_quiet", stopped)
    monkeypatch.setattr(measures, "typed_run", lambda *words, **named: (*stopped(*words, **named), None))
    monkeypatch.setattr(measures, "_levels_by_said_persons", lambda *_words: (0, 0))
    monkeypatch.setattr(cli, "run", lambda *_words, **_named: None)
    before = os.environ.get("XDG_DATA_HOME")
    assert measures.k_hz_32(tmp_path)["runs"] == len(met) == 27
    assert len({place for place, _empty in met}) == 27 and all(empty for _place, empty in met)
    assert os.environ.get("XDG_DATA_HOME") == before


def test_each_route_of_the_keyboard_entry_is_another_persons(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """K-HZ-31: the questions file, the keyboard and the text file are three people's ways to one description, each with an empty record.

    With one record for the three, `synthtwin profile` refused the keyboard on
    twelve of the fourteen tables, a second summary of a table it had
    summarised by the file route, and the entry counted them as routes that
    differ. A repeat line is run by the person whose route printed it. Nothing
    is described here. MUTANT: every route in the folder of the whole run.
    """
    import keyboard_answers_measures as measures
    from synthtwin import installation

    met: "list[tuple[str, str, bool]]" = []

    def noted(route: str, given: object) -> "Callable[..., object]":
        def run(*_words: object, **_named: object) -> object:
            place = installation.data_folder()
            record = json.loads((place / installation.LEDGER_FILE).read_text(encoding="utf-8"))
            met.append((route, str(place), record["tables"] == []))
            return given
        return run

    summary = json.dumps({"settings": {}})
    typist = types.SimpleNamespace(kept_undeclared=[], refused=0, mismatched=0, typed=0, subject_put=0)
    monkeypatch.setattr(measures, "ROWS", 100)
    monkeypatch.setattr(measures, "PEOPLE", 50)
    monkeypatch.setattr(measures, "_file_route", noted("file", ({}, "", summary, "", "")))
    monkeypatch.setattr(measures, "_keyboard_route", noted("keyboard", (types.SimpleNamespace(questions=(), verdict="no-miss"), "", summary, typist)))
    monkeypatch.setattr(measures, "_text_route", noted("text", summary))
    monkeypatch.setattr(measures, "_repeated", noted("repeat", (True, summary)))
    monkeypatch.setattr(measures, "_numbers_leg", noted("numbers", {"not_landing": 0, "leaks": 0}))
    value = measures.k_hz_31(tmp_path, ())
    assert (value["tables"], value["descriptions_differing_between_routes"], value["descriptions_differing_from_the_repeat_line"]) == (5, 0, 0)
    assert [route for route, _place, _empty in met] == ["file", "repeat", "keyboard", "repeat", "text"] * 5 + ["numbers"]
    assert all(empty for _route, _place, empty in met) and len({place for _route, place, _empty in met}) == 16
    assert all(met[at][1] == met[at - 1][1] for at in range(len(met)) if met[at][0] == "repeat")


def test_the_diagnosis_is_answered_and_its_twin_searched_though_no_number_is_printed(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """K-HZ-31's last part: the one round prints no number beside a question, and the real patient numbers are still looked for.

    The search was tied to a number printed beside the diagnosis, so since the
    one round no twin was drawn and no number looked for, and the entry read
    nought. MUTANT: the search tied to a number printed, or to the question left open.
    """
    import keyboard_answers_measures as measures
    from synthtwin import cli

    monkeypatch.setattr(cli, "_PROFILE_ONE_ROUND", True)  # as a person gets it
    monkeypatch.setattr(measures, "ROWS", 2_000)
    monkeypatch.setattr(measures, "PEOPLE", 120)
    shipped, drawn = cli.run, []

    def small(argv: "list[str]", **named: object) -> object:
        drawn.extend(argv[:1])
        return shipped(argv, **{**named, "small_tables_refused": False})  # type: ignore[arg-type]

    monkeypatch.setattr(cli, "run", small)
    value = measures._numbers_leg(tmp_path)
    assert (value["printed"], value["not_landing"], value["leaks"], drawn) == (0, 0, 0, ["profile", "generate"])
    assert (value["verdict"], value["dx_answered"], value["dx_codes"]) == ("no-miss", "no-miss", ["dx"])


def test_a_table_that_gets_no_description_stops_each_of_these_programs(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Where the command describes nothing, each of the five ends with an error, which the runner calls FAIL: never a value, and never a table counted unread.

    Red on: the exit let go in any of them; and, for the recount, its three
    largest tables read as tables without a fault.
    """
    from synthtwin import cli

    monkeypatch.syspath_prepend(str(kpi_rules.MEASUREMENTS))
    nowhere = str(tmp_path / "nowhere.csv")
    groups, memory, validating, scale, recount = (importlib.import_module(f"kpi_{name}") for name in (
        "describe_groups", "generate_memory", "validate_groups", "chain_describe_scale", "chain_recount"))
    with pytest.raises(SystemExit, match="exited 1"):
        groups._child(nowhere, tmp_path / "groups", 0, False)
    with pytest.raises(SystemExit, match="exited 1"):
        memory._child(["describe", nowhere, str(tmp_path)])
    with pytest.raises(SystemExit, match="exited 1"):
        scale._child(nowhere, tmp_path / "scale", 1500, False)
    monkeypatch.setattr(validating, "_child", lambda argv, seed="0": {"exit": 1 if argv[0] == "describe" else 0})
    with pytest.raises(SystemExit, match="describe of the mixed table at 1500 rows exited 1"):
        validating.prepare("mixed", 1500, tmp_path / "pair")
    monkeypatch.setattr(cli, "main", lambda *_words, **_named: 1)
    with pytest.raises(SystemExit, match="wrote no description"):
        recount.run_table("sweep:year_fixed", 1500, tmp_path / "recount")


# Where the describing command's exit is not looked at, and what ends the program instead where no description was written.
_READ_ANOTHER_WAY = {
    "tools/measurements/kpi_chain_rules.py::price": "opens the description on its next line",
    "tools/measurements/kpi_chain_shipped.py::walk": "two tables the command must refuse: what they leave behind is counted",
    "tools/measurements/kpi_counted_in_persons.py::_one": "`withheld_values` opens the second description on the next line",
    "tools/measurements/kpi_key_value.py::_corrected": "`_step` raises on every exit but 0 and 3",
    "tools/measurements/kpi_key_value.py::run": "`_step` raises on every exit but 0 and 3",
    "tools/measurements/kpi_zoo_time_readers.py::unanswered_figures": "the description, its summary and its questions are opened two lines below",
    "tests/dates_held.py::answered": "every caller opens the description, by `block_of` or by its own reading",
    "tests/dates_in_disguise.py::zoo_price": "the questions of the control: without them every question of the measured run counts as new",
    "tests/keyboard_answers_measures.py::k_hz_32": "`_levels_by_said_persons` opens the control's description on the next line",
    "tests/levels_few_people_hold.py::rows_boundary": "`_blocks` opens the description on the next line",
}


def _let_go(holder: ast.AST) -> bool:
    """Whether what stands around a call throws its answer away, or keeps its exit under a name that begins with a line, which says that nobody reads it."""
    if not isinstance(holder, ast.Assign):
        return isinstance(holder, ast.Expr)
    first = holder.targets[0].elts[0] if isinstance(holder.targets[0], ast.Tuple) else holder.targets[0]
    return isinstance(first, ast.Name) and first.id.startswith("_")


def test_no_program_lets_the_exit_of_the_describing_command_go_unread() -> None:
    """Every measuring program and shared helper looks at what came of each table it describes, or is named above with what ends it instead.

    Red on: the exit let go in any other place, and a place above that no longer needs to stand there.
    """
    let_go = set()
    for name, tree in _programs():
        parents = {child: node for node in ast.walk(tree) for child in ast.iter_child_nodes(node)}
        for call in _described_by(tree):
            around: ast.AST = parents[call]
            if _let_go(around):
                while not isinstance(around, ast.FunctionDef):
                    around = parents[around]
                let_go.add(f"{name}::{around.name}")
    assert let_go == set(_READ_ANOTHER_WAY)


# -- each item keeps its own numbers, and a spoiled twin is refused (plan P4-D622) ----------


def _rewritten(text: str, change: "dict[str, str]") -> str:
    """The table with the numbers of some items replaced: each item of ``change`` takes the numbers of the one named beside it."""
    header, *rows = csv.reader(io.StringIO(text))
    item, value = header.index("ITEM"), header.index("VALUE")
    pool: "dict[str, list[str]]" = {}
    for row in rows:
        pool.setdefault(row[item], []).append(row[value])
    draw = random.Random("rewritten")
    for row in rows:
        if row[item] in change:
            row[value] = draw.choice(pool[change[row[item]]])
    held = io.StringIO()
    csv.writer(held, lineterminator="\n").writerows([header, *rows])
    return held.getvalue()


def test_an_item_that_takes_another_item_s_numbers_is_called_made_up() -> None:
    """83 items: a fresh table is right on nearly all, and an item written with the numbers of another is not.

    Red on: the share outside the real ends not asked (an acidity written with the numbers of a protein lies outside them, its
    middle within a tenth); the middle not asked (a troponin written with the numbers of an enzyme lies inside them, its middle
    ten times the real one); the shift not asked (a haematocrit written with the numbers of a gas: inside, a fifth too high).
    """
    said: "dict[str, str]" = {}
    for kind in items.MEASURED:
        said.update(items.judged(items.table(kind, 1), items.table(kind, 2)))
    assert len(said) == 83
    assert sum(1 for word in said.values() if word == "right") >= 78, said
    assert "made up" not in said.values(), said
    taken = {"PH": "TOTAL PROTEIN", "TROPONIN NG/L": "LDH", "HEMATOCRIT": "PCO2"}
    found = items.judged(items.table("labs", 1), _rewritten(items.table("labs", 2), taken))
    assert {item: found[item] for item in taken} == {"PH": "made up", "TROPONIN NG/L": "made up", "HEMATOCRIT": "off"}


def test_a_column_whose_item_names_the_measurement_is_said_to_be_keyed() -> None:
    """The person who holds a long table says of its values what each question lets them say; left blank, the question is one nobody answered.

    Red on: `keyed` said nowhere but where that word stands (the other two
    questions of the same column left blank).
    """
    for knows, person, column in ((items.KNOWS, items.PERSON, "VALUE"), (orders.KNOWS, orders.PERSON, "DOSE")):
        said = [twin_routes.truthful(column, choices, person, ("AGE",), knows)
                for choices in (["keyed", "keep"], ["no", "yes", "not sure"], ["keep", "measurement", "code", "identifier"])]
        assert said == ["keyed", "no", "measurement"], column


def test_a_name_and_a_date_of_birth_are_said_to_be_what_they_are() -> None:
    """The person who holds the table of stays says of the name that it identifies the person, beside their number, and of the date of birth that it is one.

    Red on: the person question answered `keep` for every column but the
    number (the name said to repeat for another reason); the date of birth
    said to name no date.
    """
    people = ["keep", "identifier", "record", "not sure"]
    said = {column: twin_routes.truthful(column, choices, items.PERSON, items.ELEMENTS, items.STAYS_KNOWS, choices is people)
            for column, choices in (("PATIENT_NO", people), ("PATIENT_NAME", people), ("PHONE", people), ("BIRTH_DATE", ["no", "yes", "not sure"]))}
    assert said == {"PATIENT_NO": "identifier", "PATIENT_NAME": "identifier", "PHONE": "keep", "BIRTH_DATE": "yes"}


def test_each_spoiled_twin_holds_what_its_name_says() -> None:
    """The seven spoiled twins K-RU-14 hands to `synthtwin check`: each holds real cells where its name says, in the same table.

    Red on: a way of `SPOILED` that puts nothing in.
    """
    real, twin = items.stays(1, rows=3000, patients=600), items.stays(2, rows=3000, patients=600)
    header, *ours = csv.reader(io.StringIO(real))
    before = {tuple(row) for row in csv.reader(io.StringIO(twin))}
    for way in items.SPOILED:
        _header, *theirs = csv.reader(io.StringIO(items.spoiled(way, real, twin)))
        assert _header == header and len(theirs) == 3000, way
        put_in = [row for row in theirs if tuple(row) not in before]
        assert len(put_in) >= 3, way
        held = {cell for row in ours for cell in row}
        assert all(any(cell in held for cell in row[1:] + row[:1]) for row in put_in), way
    with pytest.raises(ValueError, match="no way"):
        items.spoiled("kindly", real, twin)


# -- what few patients' texts a twin may never write (plan P4-D625) --------------------------


def _notes(rows: "list[tuple[str, str, str, str]]") -> str:
    return "PATIENT_NO,SEEN_ON,MEDICINE,NOTE\n" + "".join(",".join(row) + "\n" for row in rows)


REAL_NOTES = _notes([(f"P{who:03d}", "2024-03-05", "ASPIRIN", "Resolved on 1/9/2024 at 10:00") for who in range(20)] + [
    (f"P{who:03d}", "2024-05-03", "ASPIRIN", "Checked 2024-05-03") for who in range(20, 40)] + [
    ("P900", "2024-03-05", "RARELY GIVEN", "Seen by Dr. Hathaway on 3/5/2024 at 09:10"),
    ("P901", "2024-03-06", "RARELY GIVEN", "Call the brother at 319-555-0142"),
    ("P902", "2024-03-07", "RARELY GIVEN", "Outside record 88412207 sent"),
    ("P903", "2024-03-08", "RARELY GIVEN", "55120077"),
    ("P904", "2024-03-09", "RARELY GIVEN", "Write to ann.b@place.example"),
])


@pytest.mark.parametrize("cells, found", [
    # a stock text many patients hold, its day and all, and a rare NAME: neither points at a person
    (("P1", "2024-08-01", "RARELY GIVEN", "Resolved on 1/9/2024 at 10:00"), {}),
    (("P1", "2024-08-01", "ASPIRIN", "Seen by Dr. Hathaway on 3/5/2024 at 09:10"), {"days": 1, "words": 1}),
    # the same text where the row's own day is that day: the day is the row's, the name still a person's
    (("P1", "2024-03-05", "ASPIRIN", "Seen by Dr. Hathaway on 3/5/2024 at 09:10"), {"words": 1}),
    (("P1", "2024-08-01", "ASPIRIN", "call the BROTHER at  319-555-0142"), {"contacts": 1, "words": 1}),
    (("P1", "2024-08-01", "ASPIRIN", "Outside record 88412207 sent"), {"numbers": 1, "words": 1}),
    # made up around a real name: the text is new, the name is not
    (("P1", "2024-08-01", "ASPIRIN", "Resolved by Hathaway on 7/7/2024 at 10:00"), {"words": 1}),
    (("P1", "2024-08-01", "ASPIRIN", ""), {}),
    # the record number, the telephone number, the address and the day by themselves, whatever stands around them
    (("P1", "2024-08-01", "ASPIRIN", "Outside record 88412207 sent."), {"numbers": 1, "words": 1}),
    (("P1", "2024-08-01", "ASPIRIN", "Resolved (no. 88412207) at 10:00"), {"numbers": 1}),
    (("P1", "2024-08-01", "ASPIRIN", "Resolved #0088412207."), {"numbers": 1}),
    (("P1", "2024-08-01", "ASPIRIN", "88412207"), {"numbers": 1}),
    (("P1", "2024-08-01", "ASPIRIN", "Resolved at 10:00 no. 55120077"), {"numbers": 1}),
    (("P1", "2024-08-01", "ASPIRIN", "Resolved at 10:00; (319) 555-0142"), {"contacts": 1}),
    (("P1", "2024-08-01", "ASPIRIN", "Resolved at 10:00; 319.555.0142."), {"contacts": 1}),
    (("P1", "2024-08-01", "ASPIRIN", "Resolved at 10:00; 3195550142"), {"numbers": 1}),
    (("P1", "2024-08-01", "ASPIRIN", "Resolved: ANN.B@place.example."), {"contacts": 1, "words": 1}),
    (("P1", "2024-08-01", "ASPIRIN", "Resolved 2024-03-05 at 10:00"), {"days": 1}),
    (("P1", "2024-08-01", "ASPIRIN", "Resolved 20240305"), {"days": 1}),
    (("P1", "2024-03-05", "ASPIRIN", "Resolved 20240305"), {}),
    # a day many patients' notes hold, or hold in the other order, a number beside a real one, and a number of four figures: nobody's
    (("P1", "2024-08-01", "ASPIRIN", "Resolved at 10:00 as of 1/9/2024"), {}),
    (("P1", "2024-08-01", "ASPIRIN", "Resolved at 10:00 as of 3/5/2024"), {}),
    (("P1", "2024-08-01", "ASPIRIN", "Resolved (no. 88412208) at 10:00"), {}),
    (("P1", "2024-08-01", "ASPIRIN", "Resolved (no. 2207) at 10:00"), {}),
])
def test_each_thing_that_points_at_a_person_is_counted(cells: "tuple[str, str, str, str]", found: "dict[str, int]") -> None:
    """One twin row at a time against 45 invented real rows: a day, a long number, a contact, a word of few patients.

    Red on: `elsewhere` not asked; spaces, capitals or punctuation not
    ignored; the words read in the columns of names as well (the rare
    medicine); a day, number or contact compared with its whole text alone;
    a typed cell of figures alone passed over, in either table; what many
    patients hold counted.
    """
    real = rare_texts.Real(REAL_NOTES, "PATIENT_NO")
    assert real.typed == ["NOTE"]
    assert rare_texts.counted(real, _notes([cells])) == {**dict.fromkeys(rare_texts.WAYS, 0), **found}


def test_a_record_number_copied_into_every_note_is_found_whatever_stands_after_it() -> None:
    """The outside review's twin: one patient's record number in every row, in his own sentence with a point after it.

    20,000 rows of 1,000 patients, one note in all of them but one row. The
    measure compared whole notes, so the point made 20,000 copies into
    none. Red on: numbers compared with their whole text alone.
    """
    def table(notes: "list[str]") -> str:
        return "PATIENT_NO,NOTE\n" + "".join(f"P{row % 1000:04d},{note}\n" for row, note in enumerate(notes))

    real = rare_texts.Real(table(["At 10:00 record 88412207 sent"] + ["At 10:00 record sent"] * 19999), "PATIENT_NO")
    nothing = dict.fromkeys(rare_texts.WAYS, 0)
    assert rare_texts.counted(real, table(["At 10:00 record 88412207 sent."] * 20000)) == {**nothing, "numbers": 20000}
    assert rare_texts.counted(real, table(["At 10:00 record sent (88412207)"] * 20000)) == {**nothing, "numbers": 20000}
    assert rare_texts.counted(real, table(["At 10:00 record 88412206 sent."] * 20000)) == nothing
    assert rare_texts.counted(real, table(["At 10:00 record sent."] * 20000)) == nothing


# What the made-up notes hold, how it is made, how many real notes there are, and whether one real one copied into 200 rows counts by itself.
_MADE_UP: "dict[str, tuple[str, Callable[[random.Random], str], int, bool]]" = {
    "record numbers of eight figures": ("numbers", lambda draw: f"{draw.randint(10**7, 10**8 - 1)}", 2000, True),
    "record numbers given one after the other, and others": (
        "numbers", lambda draw: f"{88412000 + draw.randrange(6000) if draw.random() < 0.95 else draw.randint(10**7, 10**8 - 1)}", 2000, True),
    "units given to few, in steps of 250": ("numbers", lambda draw: f"{250 * draw.randint(40, 800)}", 300, True),
    "units given, in steps of 700, that patients share": ("numbers", lambda draw: f"{700 * draw.randint(15, 400)}", 2000, False),
    "telephone numbers of one exchange": ("contacts", lambda draw: f"319-555-{draw.randrange(10000):04d}", 2000, True),
    "days of ten years": ("days", lambda draw: f"{datetime.date(2014, 1, 6) + datetime.timedelta(days=draw.randrange(3650))}", 2000, True),
}


@pytest.mark.parametrize("kind", _MADE_UP)
def test_a_twin_that_makes_its_notes_up_meets_real_ones_by_chance_and_stays_at_nought(kind: str) -> None:
    """A second draw of the same made-up notes counts nothing, however many real ones it meets; with ONE real one copied into 200 rows among them, those count.

    An amount that most patients share with others says nothing by itself,
    copied or not. Red on: chance not asked (all but the eight figures); its
    share read only far from a real number (those given one after the
    other), without the steps an amount is given in, or without what
    patients share; what a twin writes most often not asked apart.
    """
    way, make, notes_held, by_itself = _MADE_UP[kind]

    def table(seed: str, rows: int, copied: str = "") -> str:
        draw = random.Random(f"{kind} {seed}")
        notes = [make(draw) for _ in range(rows)] + [copied] * (200 if copied else 0)
        return "PATIENT_NO,NOTE\n" + "".join(f"P{row % 1000:04d},At 10:00 noted {note} by hand\n" for row, note in enumerate(notes))

    def said(text: str) -> "list[str]":
        return [line.split(" noted ")[1].removesuffix(" by hand") for line in text.splitlines()[1:]]

    text = table("real", notes_held)
    real = rare_texts.Real(text, "PATIENT_NO")
    assert real.typed == ["NOTE"]
    nothing = dict.fromkeys(rare_texts.WAYS, 0)
    fresh = [table(f"twin {seed}", 2000) for seed in range(6)]
    assert [rare_texts.counted(real, twin) for twin in fresh] == [nothing] * 6
    if kind != "record numbers of eight figures":  # the others do meet real ones
        assert all(set(said(twin)) & set(said(text)) for twin in fresh)
    held = real.pieces[1]
    copied = next(note for note in said(text) if any(map(held.holds, (*rare_texts._every_day(note), *set.union(*rare_texts._figures(note, True))))))
    found = rare_texts.counted(real, table("twin 0", 2000, copied))
    assert {**found, way: 0} == nothing and (200 <= found[way] <= 300 if by_itself else not found[way]), found


KEPT = [("", "", 4), ("", ".", 4), ("Noted again: ", "; see above", 3)]


@pytest.mark.parametrize("before, after, ways", KEPT)
def test_rare_texts_kept_as_they_stand_are_caught(before: str, after: str, ways: int) -> None:
    """THE MUTANT of K-RU-04: a twin that keeps 1 in 50 of its notes as few patients' real ones stand writes days, numbers, contacts and names.

    A version of the reading that kept rare names as they stand was found to
    copy typed notes word for word on two of eight public tables. With a
    point after each the four are caught as well. Between other words the
    number, the telephone number and the name are; the day by itself tells
    nothing on this table, where nearly every day stands in some patient's
    note. The notes of the second table stand in one another's rows, so that
    its days are not the rows' own. Red on: any of the four ways not
    counted; punctuation making another text of a note; chance not asked.
    """
    real, (header, *others) = items.notes(1), csv.reader(io.StringIO(items.notes(3)))
    notes = [row[-1] for row in others]
    random.Random(3).shuffle(notes)
    twin = items._text(header, [[*row[:-1], note] for row, note in zip(others, notes, strict=True)])
    held = rare_texts.Real(real, items.PERSON)
    fresh = rare_texts.counted(held, twin)
    assert (fresh["days"], fresh["numbers"], fresh["contacts"]) == (0, 0, 0), fresh
    kept = rare_texts.counted(held, items.kept_as_they_stand(real, twin, before=before, after=after))
    assert sum(kept[way] - fresh[way] >= 50 for way in rare_texts.WAYS) == ways, (kept, fresh)


def test_the_program_of_the_notes_reports_every_altered_copy_the_list_asks_for(monkeypatch: pytest.MonkeyPatch, tmp_path: pathlib.Path) -> None:
    """K-RU-04's program counts, for each way of keeping a rare text, the things it finds: the keys and counts its entry holds.

    No twin is made here: a second draw of the table stands for it. Red on: a
    way of `KEPT` left out, or one that alters nothing.
    """
    monkeypatch.syspath_prepend(str(kpi_rules.MEASUREMENTS))
    import kpi_ordinary_items as program

    monkeypatch.setattr(program, "described", lambda *_any: None)
    monkeypatch.setattr(program.twin_routes, "generate", lambda _done, seed: (items.notes(3), ""))
    monkeypatch.setattr(program, "TWIN_SEEDS", (0,))
    most, kept = program.the_notes(tmp_path)
    expected = kpi_rules.entries_by_id(kpi_rules.load_ledger())["K-RU-04"]["expected"]
    assert {way: most[way] for way in ("days", "numbers", "contacts")} == {way: expected[way] for way in ("days", "numbers", "contacts")}
    assert {way: sum(1 for count in found.values() if count) for way, found in kept.items()} == {way: expected[way] for way in program.KEPT}
    assert len({json.dumps(found) for found in kept.values()}) >= 2
    assert (program.KEPT["caught"], *list(program.KEPT.values())[1:]) == tuple((before, after) for before, after, _ways in KEPT)


# -- what a study of medicine orders asks (plan P4-D624) ------------------------------------


def test_the_79_answers_hold_on_a_fresh_table_and_fall_on_a_shuffled_one() -> None:
    """Three fresh tables answer all 79 within reach of the truth; the same rows with each column shuffled lose the dose and most else.

    The truth and the spread of each answer are those of 40 tables of other
    seeds, written in the module; here six more tables say the same truth.
    Red on: one number of `STANDARD` moved by three of its spreads; the shuffle
    leaving a dose beside its medicine and the patient's age and weight.
    """
    tables = {seed: orders.read(orders.make(seed)) for seed in (1, 2, 3)}
    right = orders.within_reach([orders.answers(table) for table in tables.values()])
    assert sum(of for _held, of in right.values()) == 79 and right["dose"] == [17, 17], right
    assert sum(held for held, _of in right.values()) >= 78, right
    mixed = orders.within_reach([orders.answers(orders.shuffled(table, 0)) for table in tables.values()])
    assert mixed["dose"][0] <= 6 and sum(held for held, _of in mixed.values()) <= 25, mixed
    again = orders.standard(tables=6, first_seed=2000)
    assert sorted(again) == sorted(orders.STANDARD)
    apart = {name: abs(again[name][0] - truth) / spread for name, (truth, spread) in orders.STANDARD.items()}
    assert max(apart.values()) < 1.8, max(apart, key=lambda name: apart[name])


def test_blanks_facts_and_likeness_are_whole_on_a_fresh_table_and_lost_on_a_shuffled_one() -> None:
    """The five readings beside the 79: each at its best on a fresh table, each far from it once the columns are shuffled.

    Red on: the shuffle leaving a length beside its medicine.
    """
    real, fresh = orders.read(orders.make(1)), orders.read(orders.make(2))
    mixed = orders.shuffled(real, 0)
    explained, other_way = orders.blank_as_the_medicine_says(fresh)
    assert (explained, other_way) == (1.0, 0.0)
    assert orders.blank_as_the_medicine_says(mixed)[0] < 0.1
    assert min(orders.one_value(fresh).values()) == 1.0
    # a death is rare, so most shuffled stays hold one answer still: "No"
    assert max(share for fact, share in orders.one_value(mixed).items() if fact != "DIED") < 0.1
    for reading, near, far in ((orders.beside_the_facts, 0.06, 0.09), (orders.likeness, 0.05, 0.15)):
        assert orders.apart(reading(real), reading(fresh)) < near, reading
        assert orders.apart(reading(real), reading(mixed)) > far, reading
    assert abs(orders.level_at_the_next_stay(real) - orders.level_at_the_next_stay(fresh)) < 0.05
    assert abs(orders.level_at_the_next_stay(mixed)) < 0.1 < orders.level_at_the_next_stay(real)


def test_a_stay_is_counted_once_and_no_stay_is_not_a_stay() -> None:
    """Two short stays whose rows differ by two and a long one whose rows are all alike; and clinic rows, each of its own unit.

    Counting pairs of rows lets a few long stays decide, and 0.1.0's own twins
    read as good as the real table that way. Red on: a stay counted as often as
    it has rows; the rows without a stay read as one stay.
    """
    given = pd.Series([0.0, 2.0, 8.0, 10.0] + [5.0] * 6)
    stays = pd.Series(["short", "short", "other", "other"] + ["long"] * 6)
    # inside each stay 2, 2 and 0, so 4/3 a stay, of 68/9 over all rows
    assert orders._inside(given, stays) == pytest.approx(1 - (4 / 3) / (68 / 9))
    table = orders.read(orders.make(1))
    clinic = table.index[table[orders.STAY] == ""]
    assert len(clinic) > 100
    table.loc[clinic, "UNIT"] = [f"Clinic {place}" for place in range(len(clinic))]
    assert orders.one_value(table)["UNIT"] == 1.0


# -- what never happens in an emergency visit (plan P4-D624) --------------------------------


def test_what_never_happens_is_seen_when_it_happens() -> None:
    """Out of order, twice, together, written down before it happened, and in another form: nought on a fresh table, each seen when it is there.

    Red on: `never` reading the pairs of events of all visits together; the
    second of a stamp not told apart from its minute.
    """
    real, fresh = visits.read(visits.make(1, patients=600)), visits.read(visits.make(2, patients=600))
    assert set(visits.never(fresh).values()) == {0.0} and visits.written_before(fresh) == 0
    assert max(visits.forms_apart(real, fresh).values()) < 0.05
    mixed = visits.shuffled(real, 0)
    seen = visits.never(mixed)
    assert seen["order"] > 0.3 and seen["twice"] > 0.2 and seen["together"] > 0.5, seen
    assert visits.written_before(mixed) > 3000
    assert max(visits.forms_apart(real, visits.spoiled_stamps(fresh)).values()) > 0.9
