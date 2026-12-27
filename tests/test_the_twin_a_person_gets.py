"""The quality list judges the twin a person gets (plan P4-D620, P4-D621).

`synthtwin profile` keeps a private record of the table on the computer and
`synthtwin generate` draws the twin from it. synthtwin keeps no such record
under a temporary folder, and says nothing of it there; every measuring
program worked in Python's temporary folder. So until version 0.1.1 every
entry of the quality list that judges a twin judged the poorer twin drawn from
the description alone, in silence: the reliability battery read 0.3322 where
the twin a person gets read 1.0847, on the same code. A later version could
have lost half of what a person gets with every entry green.

What holds it now, and what each test below holds:

- a run works in a folder of its own that synthtwin keeps a record in
  (`kpi_rules.work_folder`), and stops with one sentence where it could not;
- the records written and the twins drawn from one are counted where they
  happen, through the programs a run starts, and travel with each value;
- the ledger says of every entry whose program makes a twin which twin it
  judges, and the runner fails the entry whose run judged the other, in ONE
  of its twins as in all: a value is read off every twin of a run;
- the two kinds of twin that have no record and are no fault are named, and
  told from the rest: that of a table of too few people, and a comparison the
  driver set apart.

The suite's own process draws its twins from the description alone, by design
(tests/conftest.py), so the first tests start the measuring program as a
program of its own, as a person runs it.
"""

from __future__ import annotations

import ast
import copy
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Iterator

import pytest

import kpi_rules
import test_kpi_ledger_integrity as ledger_tests
import twin_makers

DRIVER = kpi_rules.MEASUREMENTS / "kpi_ordinary_items.py"
LEDGER = kpi_rules.load_ledger()


def _started(program: str, *words: str, **environment: str) -> "subprocess.CompletedProcess[str]":
    """``program`` run as a program of its own, this tree's folders on its path and none of the measuring variables set."""
    clean = {name: value for name, value in os.environ.items() if not name.startswith("SYNTHTWIN_MEASURE_")}
    folders = [str(kpi_rules.REPO_ROOT / "tests"), str(kpi_rules.REPO_ROOT / "src"), str(kpi_rules.MEASUREMENTS)]
    clean["PYTHONPATH"] = os.pathsep.join([*folders, clean.get("PYTHONPATH", "")])
    return subprocess.run([sys.executable, "-c", program, *words], capture_output=True, text=True, timeout=600,
                          env={**clean, **environment}, check=False)


def _counted(done: "subprocess.CompletedProcess[str]") -> "dict[str, int]":
    assert done.returncode == 0, done.stdout[-1500:] + done.stderr[-1500:]
    said = re.search(r"^private records: (\{.*\})$", done.stdout, re.MULTILINE)
    assert said, done.stdout[-1500:]
    return ast.literal_eval(said.group(1))


@pytest.fixture()
def the_system_s_temporary_folder() -> "Iterator[pathlib.Path]":
    """A new folder in the first of the product's own list of temporary folders, removed afterwards.

    Named by the product and not by Python: a computer whose TMPDIR points
    elsewhere gives its tests a folder synthtwin does keep records in.
    """
    from synthtwin import inside, installation

    root = inside.default_places(installation.system_name()).temporary[0]
    if not root.is_dir():
        pytest.skip(f"this computer has no {root}")
    folder = pathlib.Path(tempfile.mkdtemp(prefix="synthtwin-suite-", dir=str(root)))
    yield folder
    shutil.rmtree(folder, ignore_errors=True)


RUN_THE_DRIVER = "import runpy, sys; sys.argv = sys.argv[1:]; runpy.run_path(sys.argv[0], run_name='__main__')"


def test_a_measuring_program_writes_the_private_record_and_draws_the_twin_from_it() -> None:
    """THE GATE: one small twin through a measuring program (floors lowered) is the twin a person gets.

    Red on: the system's temporary folder put back for the run's own (the
    test below, which runs exactly that and reads no record and no twin
    drawn from one).
    """
    counted = _counted(_started(RUN_THE_DRIVER, str(DRIVER), "--small"))
    assert counted["records"] >= 1 and counted["drawn"] >= 1, counted
    assert counted["twins"] == counted["drawn"], counted


def test_the_system_s_temporary_folder_gives_the_poorer_twin_and_the_count_says_so(
    the_system_s_temporary_folder: pathlib.Path,
) -> None:
    """The fault itself, kept: with the folder and the question taken away the same program makes the same twin with no record.

    So the test above is held by the folder, and the count sees the
    difference where nothing in the run says a word.
    """
    place = str(the_system_s_temporary_folder)
    broken = ("import kpi_rules; kpi_rules.the_temporary_folder_of_this_run = lambda: None; "
              "kpi_rules.stop_unless_a_record_is_kept = lambda: None; ")
    counted = _counted(_started(broken + RUN_THE_DRIVER, str(DRIVER), "--small", TMPDIR=place, TEMP=place, TMP=place))
    assert counted["records"] == 0 and counted["drawn"] == 0 and counted["twins"] == 1, counted
    marked = {"twin": kpi_rules.WITH_THE_PRIVATE_MODEL}
    assert "wrote no private record" in kpi_rules.twin_problem(marked, [counted])


GUARDED = "import kpi_rules; kpi_rules.guard_this_tree(); print('WENT ON')"


def test_a_run_stops_with_one_sentence_where_synthtwin_would_keep_no_record(
    the_system_s_temporary_folder: pathlib.Path,
) -> None:
    """Named a folder in the system's temporary folder, a run ends at once with the integrity code, before any measuring.

    Red on: `stop_unless_a_record_is_kept` not called by the guard.
    """
    done = _started(GUARDED, SYNTHTWIN_MEASURE_FOLDER=str(the_system_s_temporary_folder / "here"))
    assert done.returncode == kpi_rules.REFUSED_EXIT, done.stdout + done.stderr
    refused = [line for line in done.stdout.splitlines() if line.startswith("REFUSING")]
    assert len(refused) == 1 and "temporary folder" in refused[0] and "SYNTHTWIN_MEASURE_FOLDER" in refused[0], done.stdout
    assert "WENT ON" not in done.stdout


@pytest.mark.parametrize("place, reason", [("Dropbox", "Dropbox"), ("under-git", "version control"), ("plain", "")])
def test_every_reason_the_product_has_is_asked(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch,
                                               capsys: pytest.CaptureFixture[str], place: str, reason: str) -> None:
    """Not the temporary folder alone: a cloud service's folder and version control stop a run too, and a plain folder does not.

    The product's places are asked with no temporary root, since the suite's
    own folder is one. Red on: `inside.in_temporary` asked in place of
    `inside.place_refusal`.
    """
    import dataclasses

    from synthtwin import inside

    places = dataclasses.replace(inside.default_places(), temporary=())
    monkeypatch.setattr(inside, "default_places", lambda *_more: places)
    folder = tmp_path / place / "run"
    folder.mkdir(parents=True, mode=0o700)
    if place == "under-git":
        (tmp_path / place / ".git").mkdir()
    if not reason:
        kpi_rules.stop_unless_a_record_is_kept(folder)
        assert "REFUSING" not in capsys.readouterr().out
        return
    with pytest.raises(SystemExit) as stopped:
        kpi_rules.stop_unless_a_record_is_kept(folder)
    assert stopped.value.code == kpi_rules.REFUSED_EXIT
    said = capsys.readouterr().out
    assert said.count("\n") == 1 and said.startswith("REFUSING") and reason in said, said


WORKS = """
import os, pathlib, stat, subprocess, sys, tempfile, kpi_rules
kept = kpi_rules.kept_folder()
folder = kpi_rules.the_temporary_folder_of_this_run()
assert folder == kpi_rules.work_folder() == pathlib.Path(tempfile.gettempdir())
assert kpi_rules.kept_folder() == kept and folder not in kept.parents
child = subprocess.run([sys.executable, "-c", "import tempfile; print(tempfile.gettempdir())"], capture_output=True, text=True)
assert child.stdout.strip() == str(folder), child
print(folder, oct(stat.S_IMODE(folder.stat().st_mode)))
"""


def test_the_run_s_folder_is_its_own_private_and_gone_afterwards(tmp_path: pathlib.Path) -> None:
    """One folder a run, 0700, Python's temporary folder here and in the programs it starts, and removed at the end.

    What a person reads after a run (`kept_folder`) never stands in it. Red
    on: `atexit.register` dropped; the mode left to the umask; TMPDIR not set.
    """
    root = tmp_path / "measure"
    done = _started(WORKS, SYNTHTWIN_MEASURE_FOLDER=str(root))
    assert done.returncode == 0, done.stdout + done.stderr
    folder, mode = done.stdout.strip().rsplit(" ", 1)
    assert pathlib.Path(folder).parent == root and not pathlib.Path(folder).exists()
    assert os.name == "nt" or mode == "0o700", mode
    assert list(root.iterdir()) == []


# -- which twin an entry judges ------------------------------------------------------------

NONE = {f"{name}{size}": 0 for name in kpi_rules.COUNTED for size in ("", "_20k")}
A_PERSON_S = dict(NONE, **{f"{name}{size}": 1 for name in ("twins", "records", "drawn") for size in ("", "_20k")})
SMALL = dict(NONE, twins=1, records=1, drawn=1)
POORER = dict(NONE, twins=1, twins_20k=1)
LOST_ON_THE_WAY = dict(A_PERSON_S, drawn=0, drawn_20k=0)
# The outside review's own example of version 0.1.1: five records, fifteen twins, and one of them drawn from a record.
ONE_OF_FIFTEEN = dict(A_PERSON_S, twins=15, twins_20k=15, records=5, records_20k=5)
TWO_OF_TOO_FEW_PEOPLE = dict(A_PERSON_S, twins=3, twins_20k=3, unkept=2, unkept_20k=2)
NONE_BUT_OF_TOO_FEW_PEOPLE = dict(NONE, twins=2, twins_20k=2, unkept=2, unkept_20k=2)
BESIDE_COMPARISONS = dict(A_PERSON_S, apart=4, apart_20k=4)
PRIVATE, ALONE = kpi_rules.WITH_THE_PRIVATE_MODEL, kpi_rules.DESCRIPTION_ALONE


@pytest.mark.parametrize("marked, counted, said", [
    (PRIVATE, [A_PERSON_S], ""),
    (PRIVATE, [POORER], "wrote no private record"),
    (PRIVATE, [SMALL], "wrote no private record"),
    (PRIVATE, [LOST_ON_THE_WAY], "drew no twin from a private record"),
    (PRIVATE, [None], "counted no private record"),
    (PRIVATE, [], "counted no private record"),
    (PRIVATE, [A_PERSON_S, None], "counted no private record"),
    (PRIVATE, [POORER, A_PERSON_S], "1 of the 1 twins"),
    (PRIVATE, [ONE_OF_FIFTEEN], "14 of the 15 twins"),
    (PRIVATE, [A_PERSON_S, ONE_OF_FIFTEEN], "14 of the 15 twins"),
    (PRIVATE, [TWO_OF_TOO_FEW_PEOPLE], ""),
    (PRIVATE, [NONE_BUT_OF_TOO_FEW_PEOPLE], "wrote no private record"),
    (PRIVATE, [BESIDE_COMPARISONS], ""),
    (ALONE, [POORER], ""),
    (ALONE, [SMALL], ""),
    (ALONE, [LOST_ON_THE_WAY], ""),
    (ALONE, [A_PERSON_S], "is marked 'description alone'"),
    (ALONE, [ONE_OF_FIFTEEN], "is marked 'description alone'"),
    (None, [NONE], ""),
    (None, [None], ""),
    (None, [SMALL], "has no `twin` key"),
    (None, [A_PERSON_S], "has no `twin` key"),
    (None, [dict(NONE, apart=1)], "has no `twin` key"),
])
def test_a_value_of_the_other_twin_is_named(marked: "str | None", counted: "list[dict[str, int] | None]", said: str) -> None:
    """Every pairing of what an entry says and what its run did.

    A record written and never read (`LOST_ON_THE_WAY`: the describe step and
    the generate step each given a data folder of its own) is no twin a person
    gets either, and one twin drawn from its record does not speak for the
    others (`ONE_OF_FIFTEEN`, which passed until the outside review of version
    0.1.1). Red on: `drawn_20k` not asked; the counts without `_20k` read (a
    table under the floor); the twins of a line not set against those drawn;
    `unkept_20k` left out of that sum, or `apart` counted among the twins.
    """
    entry = {} if marked is None else {"twin": marked}
    problem = kpi_rules.twin_problem(entry, counted)
    assert (said in problem) if said else problem == "", problem


def test_the_runner_fails_an_entry_whose_run_judged_the_poorer_twin() -> None:
    """`kpi_run.judge_rows`: the entry's own recorded value, and a run that wrote no private record: FAIL, never PASS or IMPROVED.

    Red on: the call of `twin_problem` taken out of `judge_rows`.
    """
    entry = next(e for e in LEDGER["entries"] if e.get("twin") == PRIVATE and e["status"] == "GREEN" and not e["nodes"])

    def judged(counted: "dict[str, int]") -> "dict":
        line = {"id": entry["id"], "value": entry["value_at"]["value"], "detail": "", "private": counted}
        rows = ledger_tests.RUNNER.judge_rows([entry], LEDGER, True, {}, {entry["id"]: [line]}, False,  # type: ignore[attr-defined]
                                              {entry["driver"]: 0})
        return rows[0]

    beside = judged(dict(TWO_OF_TOO_FEW_PEOPLE, apart=4, apart_20k=4))
    assert beside["pass"], beside
    assert ("twins of tables of 20,000 rows or more: 3, drawn from a private record: 1, of fewer than 1,000 people, of which "
            "synthtwin keeps no record: 2; made beside them for comparison: 4") in beside["detail"], beside["detail"]
    for counted in (POORER, ONE_OF_FIFTEEN):
        poorer = judged(counted)
        assert poorer["verdict"] == kpi_rules.FAIL and not poorer["pass"], poorer
        assert "not the twin a person gets" in poorer["message"], poorer


BY_EACH_ROAD = """
import pathlib, random, tempfile, kpi_rules
kpi_rules.guard_this_tree()
kpi_rules.A_PERSON_S_TABLE = 300
from synthtwin import cli, contract, generation, inside, parsing

def table(name):
    folder = pathlib.Path(tempfile.gettempdir()) / name
    folder.mkdir()
    draw = random.Random(name)
    rows = [f"{name[0]}{1000 + who},{draw.gauss(60, 9):.1f},{draw.choice(('north', 'south'))}" for who in range(120) for _row in range(4)]
    (folder / f"{name}.csv").write_text("patient_id,score,site\\n" + "\\n".join(rows) + "\\n", encoding="utf-8")
    return folder

def typed(folder):
    assert cli.main(["profile", str(folder / f"{folder.name}.csv"), "--identifier", "patient_id"]) == 0
    assert cli.main(["generate", str(folder / f"{folder.name}-profile.json"), "--seed", "0"]) == 0
    said("typed")

def said(what):
    print("AFTER", what, kpi_rules.private_records(), flush=True)

parsing.TABLE_ROW_FLOOR = 300
few = table("few")
typed(few)                          # 120 people, under synthtwin's floor of 1,000
parsing.TABLE_PEOPLE_FLOOR = 100
typed(table("enough"))              # as many people, synthtwin's floor of them lowered
def refused(*_given, **_named):
    raise inside.InsideError("no room")
kept, inside.write_record = inside.write_record, refused
typed(table("unwritten"))           # a record that is kept, and could not be written
inside.write_record = kept
loaded = contract.load_profile(str(few / "few-profile.json"))
with kpi_rules.set_apart("the suite's comparison"):
    generation.generate(loaded, 1)
    said("set apart")
generation.generate(loaded, 1)
said("no word")
"""


def test_a_twin_without_a_record_is_told_by_its_road() -> None:
    """The commands themselves, on one small table (the floor of rows lowered): each road to a twin with no record, by its count.

    Under the floor of people it is `unkept`; with a record that failed to be
    written, or made by the library with no word said, it is one of the twins
    and nothing else, which `twin_problem` names; set apart, it is no twin of
    the run. Red on: `_names_too_few_people` answering True or False for all;
    the digest never asked, or asked whatever the record; the variable of
    `set_apart` not read, or left set after the block.
    """
    done = _started(BY_EACH_ROAD)
    assert done.returncode == 0, done.stdout[-1500:] + done.stderr[-1500:]
    found = [ast.literal_eval(line[line.index("{"):]) for line in done.stdout.splitlines() if line.startswith("AFTER ")]
    counts = [tuple(one[f"{name}_20k"] for name in ("twins", "drawn", "unkept", "apart")) for one in found]
    assert counts == [(1, 0, 1, 0), (2, 1, 1, 0), (3, 1, 1, 0), (3, 1, 1, 1), (4, 1, 1, 1)], counts
    assert [one["records_20k"] > 0 for one in found] == [False, True, True, True, True], found
    marked = {"twin": PRIVATE}
    problems = [kpi_rules.twin_problem(marked, [one]) for one in found]
    assert "wrote no private record" in problems[0] and problems[1] == "", problems
    assert "1 of the 3 twins" in problems[2] and problems[3] == problems[2] and "2 of the 4 twins" in problems[4], problems


def test_an_entry_whose_program_makes_a_twin_says_which() -> None:
    """THE LEDGER'S GATE: the key taken from any such entry is named, as is a word that is neither and a key no driver measures.

    Red on: the rule taken out of `kpi_rules.integrity_problems`; and, on the
    ledger itself, on every entry added without the key.
    """
    makers = twin_makers.twin_makers(kpi_rules.REPO_ROOT)
    marked = [e["id"] for e in LEDGER["entries"] if e.get("driver") and kpi_rules.driver_script(e["driver"]) in makers]
    assert len(marked) >= 100, len(marked)

    def problems(change: "dict[str, object]", entry_id: str) -> "list[str]":
        ledger = copy.deepcopy(LEDGER)
        for entry in ledger["entries"]:
            if entry["id"] == entry_id:
                entry.update(change)
                if entry["twin"] is None:
                    del entry["twin"]
        return [p for p in kpi_rules.integrity_problems(ledger) if p.startswith(entry_id)]

    for entry_id in (marked[0], "K-RU-01", marked[-1]):
        assert any("does not say which one it judges" in p for p in problems({"twin": None}, entry_id)), entry_id
    assert any("is not one of" in p for p in problems({"twin": "the good one"}, "K-RU-01"))
    tested = next(e["id"] for e in LEDGER["entries"] if not e.get("driver"))
    assert any("no driver measures it" in p for p in problems({"twin": PRIVATE}, tested))


# -- which programs make a twin ------------------------------------------------------------

HELPER = """
from synthtwin import generation
def draws(profile):
    return generation.generate(profile, 0)
def reads(path):
    return path.read_text()
def through():
    return draws(None)
"""
MADE = {
    "by_a_helper": "import helper\nprint(helper.through())\n",
    "by_a_command": "from synthtwin import cli\ncli.main(['generate', 'x'])\n",
    "by_a_step": "def _step(*words):\n    pass\n_step('generate', 'x')\n",
    "by_a_module_handed_back": "def _battery():\n    import helper\n    return helper\nM = _battery()\nM.draws(None)\n",
    "by_a_module_loaded": ("import importlib.util\nspec = importlib.util.spec_from_file_location('h', 'helper.py')\n"
                           "M = importlib.util.module_from_spec(spec)\nM.draws(None)\n"),
    "no_twin_by_an_import": "import helper\nprint(helper.reads('x'))\n",
    "no_twin_by_a_word": "found = {}\nprint(found.get('generate'))\n",
}


def test_the_programs_that_make_a_twin_are_found_and_the_others_are_not(tmp_path: pathlib.Path) -> None:
    """A made-up tree of drivers: each way of making a twin is seen, an import that is never used for it is not.

    Red on: `handed_back` returning nothing; `_makes` reading commands alone;
    the module's whole text followed for one name used of it.
    """
    drivers = tmp_path / "tools" / "measurements"
    drivers.mkdir(parents=True)
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "helper.py").write_text(HELPER, encoding="utf-8", newline="\n")
    for name, body in MADE.items():
        (drivers / f"{name}.py").write_text(body, encoding="utf-8", newline="\n")
    found = twin_makers.twin_makers(tmp_path)
    assert sorted(pathlib.Path(script).stem for script in found) == sorted(name for name in MADE if not name.startswith("no_twin")), found


APART = {
    "by_no_word": "from helper import through\nfrom synthtwin import generation\ngeneration.generate(None, 1)\nprint(through())\n",
    "by_a_word": ("import kpi_rules\nfrom synthtwin import cli, generation\nimport helper\ncli.main(['generate', 'x'])\n"
                  "with open('y') as _y, kpi_rules.set_apart('a comparison'):\n    generation.generate(None, 0)\n    helper.through()\n"),
    "after_the_word": ("import kpi_rules\nfrom synthtwin import generation\nwith kpi_rules.set_apart('a comparison'):\n    pass\n"
                       "generation.generate_held(None, 0)\n"),
    "by_a_command_alone": "from synthtwin import cli\ncli.main(['generate', 'x'])\n",
}


def test_a_twin_of_the_library_is_found_unless_it_is_set_apart(tmp_path: pathlib.Path) -> None:
    """A made-up tree again: a library twin is named by its function and its driver, one in a block set apart is not, nor is what the block calls.

    Red on: `_not_set_apart` yielding the block; the search stopping at the
    first twin of a driver.
    """
    drivers = tmp_path / "tools" / "measurements"
    drivers.mkdir(parents=True)
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "helper.py").write_text(HELPER, encoding="utf-8", newline="\n")
    for name, body in APART.items():
        (drivers / f"{name}.py").write_text(body, encoding="utf-8", newline="\n")
    found = twin_makers.library_twins(tmp_path, [f"tools/measurements/{name}.py" for name in APART])
    assert found == {"by_no_word.py": {"tools/measurements/by_no_word.py"},
                     "helper.py::draws": {"tools/measurements/by_no_word.py"},
                     "after_the_word.py": {"tools/measurements/after_the_word.py"}}, found


# The library's twins that drivers of a person's entries reach and that stand in no block set apart, with why the count
# of a run never meets one among the twins of a person's tables.
NEVER_AMONG_THEM = {
    "analyst_battery.py::generate": "K-BC-11's self-test alone, a command of its own whose entry is marked 'description alone'",
    "test_held_writer_time.py::_twin_column": "columns of 4,000 rows at most, under the table floor",
}


def test_every_twin_the_library_makes_beside_a_person_s_is_set_apart() -> None:
    """Each driver whose entry is marked `with the private model`: the twins it judges are the command's, and any other says it is a comparison.

    The library reads no private record, so such a twin would fail the entry
    at its next measurement, hours into a run. Red on: `kpi_rules.set_apart`
    taken out of `twin_routes.generate`, `kpi_few_valued_gap.py` or
    `kpi_age_words.py`.
    """
    drivers = {kpi_rules.driver_script(e["driver"]) for e in LEDGER["entries"] if e.get("twin") == PRIVATE}
    found = twin_makers.library_twins(kpi_rules.REPO_ROOT, drivers)
    assert len(drivers) >= 40 and sorted(found) == sorted(NEVER_AMONG_THEM), found


def test_every_measuring_program_of_the_list_is_guarded_and_prints_its_value_with_the_count() -> None:
    """Each driver the ledger names calls the guard, prints no KPI line of its own, and keeps nothing in the run's folder.

    `kpi_suite_shards.py` reads the folder of a finished suite run and runs
    nothing of the product, so it has no guard. Red on: any driver's call of
    the guard dropped (measured on version 0.1.0: 16 of them had none).
    """
    scripts = {kpi_rules.driver_script(e["driver"]) for e in LEDGER["entries"] if e.get("driver")}
    unguarded, own_line, lost = [], [], []
    for script in sorted(scripts - {"tools/measurements/kpi_suite_shards.py"}):
        text = (kpi_rules.REPO_ROOT / script).read_text(encoding="utf-8")
        unguarded += [script] if "kpi_rules.guard_this_tree(" not in text else []
        own_line += [script] if re.search(r"""print\(\s*f?["']KPI """, text) else []
        lost += [script] if re.search(r"""^ITEMS\b.*gettempdir""", text, re.MULTILINE) else []
    assert (unguarded, own_line, lost) == ([], [], [])
