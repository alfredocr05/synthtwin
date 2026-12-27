"""The KPI ledger's rules: how a measured value is judged, and the ledger's own honesty.

The owner, 2026-09-18: "take note of the KPIs of each thing developed on
each phase and stage. This is the way that, in the future, when we will
be stages ahead from here, we will rerun everything and know that nothing
behind is broken!"

`tests/kpi/ledger.json` is the single record. Three readers share this
module so that they can never judge the same value two ways:

* `tests/test_kpi_ledger.py` -- every KPI measured by a test of its own
  asserts the ledger's rule through `judge` and records the value;
* `tests/test_kpi_ledger_integrity.py` -- the honesty guard, which runs
  `integrity_problems` on the committed ledger;
* `tools/measurements/kpi_run.py` -- the one command that prints every
  KPI against its rule and exits non-zero on any drop.

WHAT A VERDICT MEANS. A GREEN entry passes when its value meets its rule.
An OPEN or ACCEPTED_LIMIT entry's `expected` is its MUST-NOT-GET-WORSE
bound: it is "held" at or inside that bound and "worse" outside it, and
an OPEN entry whose value also meets its `target` is IMPROVED, which asks
for the status to be flipped to GREEN and never fails a run.

NUMBERS THAT BELONG TO THE MACHINE AS MUCH AS TO THE CODE are judged
only on the reference machine while it is quiet (its one-minute load
average under the ledger's `quiet_load_average_below`) and never on a
continuous-integration runner, whatever a runner reports about its own
architecture (`on_a_runner`); anywhere else
such a rule warns and the machine-free ratio or count beside it is what
can fail -- and an OPEN entry whose target is stated in one of them is
never called IMPROVED where it was not judged. There are two kinds of
them, `MACHINE_KINDS`: an absolute TIME (`seconds_below`), and a PEAK
MEMORY (`peak_memory_below`), which moves with the platform, the Python
and the allocator exactly as seconds move with the machine's speed --
measured: a million-cell workbook refused at 539 MB here reached 703 MB
on a CI runner against a bound of 600, with no change in the code. What
a rule of either kind leaves for the ordinary suite to judge is the
property of the CODE beside it: that the file was refused, and by which
cap.

Standard library only, so the runner can load it before pytest runs.
"""

from __future__ import annotations

import ast
import atexit
import contextlib
import dataclasses
import fnmatch
import functools
import hashlib
import json
import os
import pathlib
import platform
import re
import shutil
import sys
import tempfile
from collections.abc import Iterator

import twin_makers

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
LEDGER_PATH = REPO_ROOT / "tests" / "kpi" / "ledger.json"
LEDGER_TEST_FILE = "tests/test_kpi_ledger.py"
MEASUREMENTS = REPO_ROOT / "tools" / "measurements"

# The closed enumerations of the ledger. Each is stated here once and
# the integrity guard holds every entry to it.
CATEGORIES = ("CODE", "STATS", "PRIVACY", "SPEED", "TRUST")
STATUSES = ("GREEN", "OPEN", "ACCEPTED_LIMIT")
TIERS = ("FAST", "SLOW")
SOURCES = ("pytest", "driver")
RULE_KINDS = (
    "exact",
    "at_most",
    "at_least",
    "ratio_below",
    "seconds_below",
    "peak_memory_below",
    "band",
)
# The kinds whose number is a property of the MACHINE as much as of the
# code, so it is judged only where the ledger judges seconds: the quiet
# reference machine. Everywhere else it is recorded and reported, never
# failed. Stated here once; `_misses` and `machine_judged_keys` read it.
MACHINE_KINDS = ("seconds_below", "peak_memory_below")
# The phases and stages an id may name. P0-P4 are the closed phases,
# S1 and S2 the stages of reopened Phase 4, 2B stage 2b, and S3-S8 the
# stages still to come, whose stage checks may be measured early as baselines.
# HZ is the health data zoo (lane E0a, plan P4-D399): the catalogue of
# every kind of healthcare data, re-run at every merge (TRACKED T3).
# BC is the broad between-columns program (plan P4-D398): stages 6 and
# 7/7b made one program by the owner's direction of 2026-10-16, measured
# by the analyst battery from its baseline on. RU is the reliability
# battery (lane RU-a, 2026-11-16): analysis files run unchanged on the twin
# and reaching the real table's conclusions.
ID_PATTERN = re.compile(r"^K-(P[0-4]|S[1-8]|2B|HZ|BC|RU)-(\d\d)([a-z])?$")
HEADLINES_AT_LEAST = 20
# 36 from 35, LANE S5a OF THE DECEMBER PLAN (2026-10-26, plan P4-D437):
# stage 5's first entries, and `K-S5-01` -- a caller tells a good run
# from a bad one from the returned result alone -- is the headline plan
# P4-D395 names for it and the one every stage with an entry must have.
# One step, with its reason; nothing is demoted. The batch integrator
# settles it beside the other lanes' raises.
#
# 35 from 33, THE ORCHESTRATOR'S RECORDED CALL D15 OF THE DECEMBER PLAN
# FOR LANE E0b (2026-10-16, plan P4-D398, settled at the integration of
# batch 4d on 2026-10-20; the owner may veto it): the broad
# between-columns program is the owner's new direction of 2026-10-16,
# and its battery brings two headlines -- `K-BC-01`, replication parity
# family by family, and `K-BC-02`, every seeded truth recovered or named
# -- while K-S7-01's three-way clause folds into K-BC-02, stage 7b being
# folded into the program. The lane raised its own branch from 31 to 33;
# on the integration branch, which stood at 33 after `K-S8-01` and
# `K-HZ-01`, the same two headlines make 35. A deliberate raise by two,
# never a demotion made to fit.
#
# 33 from 32, THE ORCHESTRATOR'S RECORDED CALL D15 OF THE DECEMBER PLAN
# (2026-10-16, plan P4-D399; the owner may veto it): the health data
# zoo's `K-HZ-01` -- the kinds of healthcare data that pass end to end
# with the analyst's code running unchanged on the twin -- is the
# headline its group must have, and the owner's "all" of 2026-10-16
# is what it counts. One step, with its reason; nothing is demoted.
#
# 32 from 31, THE ORCHESTRATOR'S RECORDED CALL D15 OF THE DECEMBER PLAN
# (2026-10-15, plan P4-D397; the owner may veto it): the terminal takes
# stage 8's ids now the screen is dropped, and its first entry, lane TI's
# `K-S8-01` -- the commands and hand-edited files from a folder to a
# validated twin -- comes with the headline every stage with an entry
# must have. One step per new headline, each with its reason; nothing is
# demoted to make room.
#
# 31 from 30, AUTHORIZED BY THE ORCHESTRATOR (2026-10-01, plan P4-D364)
# FOR THE REST OF STAGE 3B: the board stood at its cap of 30, and the
# stage adds one headline of its own -- `K-S3-38`, time of day comes
# back -- while `K-S3-31` widens in place to "the calendar comes back".
# A deliberate raise, never a demotion made to fit.
#
# 37 from 36, THE ORCHESTRATOR'S RECORDED CALL D15 OF THE DECEMBER PLAN
# (2026-11-04, plan P4-D459, LANE RO RULINGS 1 (7); the owner may veto
# it): lane RO stamps the rules gate's headline `K-S6-06` -- rules between
# columns holding on the twin, an end on or after its start -- as the
# rules page (contract 4.6b.7, MR.10) fixed it. One step, with its reason;
# nothing is demoted.
#
# 37 HELD, ONE HEADLINE DEMOTED (lane RU-a, 2026-11-16, under the owner's
# priority order of 2026-11-10: time comes fourth): the reliability
# battery's `K-RU-01` -- analysis files run unchanged on the twin and reach
# the real table's conclusions -- takes the board, and `K-S1-01`, a speed
# number (twenty numeric columns generated in under a minute), leaves it;
# stage 1 keeps `K-S1-06` and speed keeps it and `K-S4-03`.
HEADLINES_AT_MOST = 37

# Verdict words, printed by the runner and stored in its report.
PASS = "PASS"
PASS_DRIFT = "PASS-DRIFT"
FAIL = "FAIL"
OPEN_HELD = "OPEN-held"
OPEN_WORSE = "OPEN-WORSE"
IMPROVED = "IMPROVED"
ACCEPTED_HELD = "ACCEPTED-held"
ACCEPTED_WORSE = "ACCEPTED-WORSE"
NOT_RUN = "NOT-RUN(slow)"
NOT_MEASURED = "NOT-MEASURED"
DROPS = (FAIL, OPEN_WORSE, ACCEPTED_WORSE)
# The exit code of a run that refuses to measure: the ledger fails its own
# integrity check, or synthtwin would come from another checkout.
REFUSED_EXIT = 2


def load_ledger(path: "pathlib.Path | None" = None) -> "dict":
    """The ledger document, read strictly (a duplicate key is refused)."""

    def no_duplicates(pairs: "list[tuple[str, object]]") -> "dict":
        seen: "dict" = {}
        for key, value in pairs:
            if key in seen:
                raise ValueError(f"ledger: key {key!r} appears twice")
            seen[key] = value
        return seen

    text = (path or LEDGER_PATH).read_text(encoding="utf-8")
    return json.loads(text, object_pairs_hook=no_duplicates)


def entries_by_id(ledger: "dict") -> "dict[str, dict]":
    """The entries keyed by id."""
    return {entry["id"]: entry for entry in ledger["entries"]}


def owned_test_name(entry_id: str) -> str:
    """The one test function a NEW_FAST_TEST entry owns: K-P2-05 -> test_k_p2_05."""
    return "test_" + entry_id.lower().replace("-", "_")


def group_of(entry_id: str) -> str:
    """The phase or stage an id names: K-2B-14 -> 2B."""
    return entry_id.split("-")[1]


# The environment variables every continuous-integration service this
# repository can run on sets. A RUNNER IS NEVER THE REFERENCE MACHINE,
# whatever it reports about itself: what the machine decides -- an
# absolute time, a peak memory -- was stated for the owner's own quiet
# machine, and the first CI run measured 703 MB where that machine
# measures 539 with no change in the code.
CI_ENVIRONMENT = ("CI", "GITHUB_ACTIONS", "CONTINUOUS_INTEGRATION")


def on_a_runner() -> bool:
    """Whether this is a continuous-integration runner, by its own environment."""
    for name in CI_ENVIRONMENT:
        if os.environ.get(name, "") not in ("", "0", "false", "False"):
            return True
    return False


def on_reference_machine(ledger: "dict") -> bool:
    """Whether this is the reference machine: the architecture and the core count match, off CI.

    THE ARCHITECTURE AND THE CORE COUNT ARE NOT ENOUGH BY THEMSELVES
    (review of this landing, finding 7). They were the whole test while
    only `seconds_below` hung on it; this landing hangs `peak_memory_below`
    on it too, so a runner mistaken for the reference machine would fail
    K-2B-38 on peak memory exactly as the first CI run did -- 703 MB
    against a bound of 600 -- with no change in the code. No
    GitHub-hosted image is a ten-core arm64 today (macos-14 and macos-15
    report 3 cores, Linux arm64 reports `aarch64`), so the hazard is
    latent rather than live, and it is closed here rather than left to
    the day one is: a runner says so in its own environment, and a
    runner is never this machine.
    """
    wanted = ledger["reference_machine"]
    if on_a_runner():
        return False
    return (
        platform.machine() == wanted["platform_machine"]
        and os.cpu_count() == wanted["cores"]
    )


def load_average() -> float:
    """The one-minute load average, or 0.0 where the platform does not report one.

    WINDOWS HAS NO LOAD AVERAGE, and CI governs Windows. The platform is
    asked in the same expression rather than caught afterwards, because a
    test that reads this file for unguarded calls cannot see a `try`
    (`tests/test_p3v4f10_windows_reach.py`).
    """
    if os.name == "posix" and hasattr(os, "getloadavg"):
        try:
            return float(os.getloadavg()[0])
        except OSError:
            return 0.0
    return 0.0


def seconds_judged_here(ledger: "dict") -> "tuple[bool, str]":
    """Whether a rule of a MACHINE kind may fail here, and the reason when it may not.

    Only on the reference machine, and only while it is quiet: the
    ledger's seconds were stated for that machine unloaded, and a
    machine shared with other suites runs two to three times slower
    with no regression in the product. It governs peak memory the same
    way and for the same reason (`MACHINE_KINDS`): the allocator, the
    platform and the Python decide that number as much as the code does.
    """
    wanted = ledger["reference_machine"]
    if on_a_runner():
        return False, (
            "this is a continuous-integration runner, which is never the reference "
            f"machine ({wanted['name']}) however it reports its own architecture"
        )
    if not on_reference_machine(ledger):
        return False, f"this is not the reference machine ({wanted['name']})"
    load = load_average()
    if load >= wanted["quiet_load_average_below"]:
        return False, (
            f"the reference machine is loaded (one-minute load average {load:.1f}, "
            f"quiet is under {wanted['quiet_load_average_below']})"
        )
    return True, ""


def machine_judged_keys(entry: "dict", bounds: object) -> "list[str]":
    """The keys of ``bounds`` this entry judges only on the reference machine.

    One empty key stands for an unkeyed rule of a machine kind. The kinds
    are `MACHINE_KINDS`: seconds, and peak memory.
    """
    kind = entry.get("target_kind", entry["rule_kind"])
    kinds = entry.get("key_kinds", {})
    if isinstance(bounds, dict):
        return sorted(k for k in bounds if kinds.get(k, kind) in MACHINE_KINDS)
    return [""] if kind in MACHINE_KINDS else []


def test_part(entry: "dict") -> "dict":
    """The entry as its own KPI test judges it: the keys that test measures.

    The pinned nodes' count is measured by the runner, not by the test,
    so `pinned_nodes_failing` is left out; every other key of the rule is
    one the test must record, and a key it stops recording fails. An
    entry with a driver as well is judged in part (its driver measures
    the rest), which the caller says with ``partial``.
    """
    expected = entry["expected"]
    if not isinstance(expected, dict) or not entry.get("nodes"):
        return entry
    return dict(entry, expected={k: v for k, v in expected.items() if k != "pinned_nodes_failing"})


# -- judging one value --------------------------------------------------


def _meets(kind: str, value: object, bound: object) -> bool:
    """One number against one bound under one rule kind."""
    if isinstance(value, bool) or isinstance(bound, bool):
        return value == bound
    if kind == "exact":
        return value == bound
    if not isinstance(value, (int, float)):
        return False
    if kind == "at_most":
        return value <= bound  # type: ignore[operator]
    if kind == "at_least":
        return value >= bound  # type: ignore[operator]
    if kind in ("ratio_below", "seconds_below", "peak_memory_below"):
        return value < bound  # type: ignore[operator]
    if kind == "band":
        low, high = bound  # type: ignore[misc]
        return low <= value <= high
    raise ValueError(f"unknown rule kind {kind!r}")


def _misses(
    kind: str,
    kinds: "dict[str, str]",
    value: object,
    bounds: object,
    seconds_count: bool,
    partial: bool,
) -> "list[str]":
    """Every part of ``value`` outside ``bounds``, named.

    A dict of bounds judges each named key and leaves the value's other
    keys as recorded context. A key whose kind is one of MACHINE_KINDS --
    seconds, or peak memory -- is skipped off the reference machine,
    because that number is the machine's as much as the code's. A key the
    value does not carry is a miss, unless the measurement is ``partial``
    (a slow driver was not run), in which case it is skipped: the runner
    says which.
    """
    if isinstance(bounds, dict):
        if not isinstance(value, dict):
            return [f"value {value!r} is not the keyed value the rule names"]
        out = []
        for key in sorted(bounds):
            this_kind = kinds.get(key, kind)
            if this_kind in MACHINE_KINDS and not seconds_count:
                continue
            if key not in value:
                if not partial:
                    out.append(f"{key}: not measured")
            elif not _meets(this_kind, value[key], bounds[key]):
                out.append(f"{key}={value[key]!r} vs {this_kind} {bounds[key]!r}")
        return out
    if kind in MACHINE_KINDS and not seconds_count:
        return []
    if not _meets(kind, value, bounds):
        return [f"{value!r} vs {kind} {bounds!r}"]
    return []


class Verdict:
    """What the ledger says about one measured value."""

    def __init__(self, word: str, message: str) -> None:
        self.word = word
        self.message = message

    @property
    def is_drop(self) -> bool:
        """True where the run must fail: a GREEN miss or a bound made worse."""
        return self.word in DROPS

    def __repr__(self) -> str:
        return f"Verdict({self.word!r}, {self.message!r})"


def tier_bounds(entry: "dict", bounds: object, produced: "list[str] | None") -> object:
    """The keyed bounds a driver's run is judged on where the entry measures in TIERS and the run produced some of them.

    An entry may name its tiers (``tiers``: each key suffix, such as
    ``_20k``, with the command that measures it, such as the driver's
    ``--kpi``; another, ``_200k``, its ``--night``). A driver's KPI line
    names the tiers its run produced (``tiers`` in the record,
    `emit`). The keys of a tier the run did not produce are left out of
    the bounds -- an ordinary ``kpi_run.py --slow`` runs the registered
    command alone and never rejects the other tier's keys as not measured
    (lane MU's K-BC-14, LANE MU RULINGS 6 (6), Codex's review of the lane,
    its item 8) -- while every key of a tier it produced is judged, a key
    it left out a miss. A run that names no tiers, or an entry that names
    none, is judged on every key.
    """
    tiers = entry.get("tiers")
    if produced is None or not isinstance(tiers, dict) or not isinstance(bounds, dict):
        return bounds
    unrun = [t for t in tiers if t not in produced]
    return {k: v for k, v in bounds.items() if not any(k.endswith(t) for t in unrun)}


def judge(
    entry: "dict",
    value: object,
    seconds_count: bool = True,
    partial: bool = False,
    produced: "list[str] | None" = None,
) -> Verdict:
    """Judge a measured value against the entry's rule, bound and target.

    ``partial`` is True where only part of the entry was measured -- a
    KPI test judging its own keys, or a fast run that skipped the entry's
    slow driver -- so a key nobody measured is left out, not failed.
    ``produced`` names the tiers a driver's run produced (`tier_bounds`):
    the bound of an entry measured in tiers is judged on those tiers'
    keys; its target never, so an entry is never called IMPROVED on a
    part of it.
    """
    kind = entry["rule_kind"]
    kinds = entry.get("key_kinds", {})
    misses = _misses(kind, kinds, value, tier_bounds(entry, entry["expected"], produced), seconds_count, partial)
    status = entry["status"]
    if status == "GREEN":
        if misses:
            return Verdict(FAIL, "; ".join(misses))
        drift = entry.get("drift")
        if drift is not None:
            drifted = _misses(drift["rule_kind"], {}, value, drift["expected"], True, partial)
            if drifted:
                return Verdict(PASS_DRIFT, "; ".join(drifted))
        return Verdict(PASS, "meets its rule")
    if status == "OPEN":
        if misses:
            return Verdict(OPEN_WORSE, "worse than its bound: " + "; ".join(misses))
        target = entry.get("target")
        if target is not None and not _misses(
            entry.get("target_kind", kind), kinds, value, target, seconds_count, False
        ):
            if not seconds_count and machine_judged_keys(entry, target):
                # A target stated in seconds or in peak memory was
                # skipped, not met: an entry is never called IMPROVED on
                # a part nobody judged.
                return Verdict(
                    OPEN_HELD,
                    "held at or inside its bound; its target is in seconds or peak "
                    "memory, judged only on the quiet reference machine",
                )
            return Verdict(
                IMPROVED,
                "meets its target: flip its status to GREEN in the ledger",
            )
        return Verdict(OPEN_HELD, "held at or inside its bound")
    if misses:
        return Verdict(ACCEPTED_WORSE, "worse than its bound: " + "; ".join(misses))
    return Verdict(ACCEPTED_HELD, "held at or inside its bound")


# -- the ledger's own honesty ----------------------------------------


def split_node(node: str) -> "tuple[str, str]":
    """'tests/f.py::func' -> ('tests/f.py', 'func')."""
    path, _sep, name = node.partition("::")
    return path, name


_PARSED: "dict[tuple[str, int, int], frozenset[str]]" = {}


def functions_in(path: pathlib.Path) -> "frozenset[str]":
    """The names of every function defined anywhere in a Python file.

    Parsed once per file version (its path, size and modification time),
    so the guard and its mutation tests do not re-parse the suite.
    """
    stat = path.stat()
    key = (str(path), stat.st_size, stat.st_mtime_ns)
    if key not in _PARSED:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        _PARSED[key] = frozenset(
            node.name
            for node in ast.walk(tree)
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        )
    return _PARSED[key]


_UNITS = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
# ...and every ten up to ninety: K-S3-49 states sixty-nine, and while the
# tens stopped at forty its "sixty" stood over sixty-seven nodes unread.
_TENS = {
    "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50,
    "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90,
}


def pinned_counts_named(rule: str) -> "list[int]":
    """Each count of pinned nodes a rule states, as 'the nine pinned nodes' states nine.

    A rule stating its pinned nodes' number must state the number it pins
    (the final review of 3b.0: K-S3-39 said seven while it pinned sixteen).
    """
    found: "list[int]" = []
    for word in re.findall(r"\b([A-Za-z]+(?:-[A-Za-z]+)?|\d+) pinned nodes\b", rule):
        tens, _dash, unit = word.lower().partition("-")
        if word.isdigit():
            found += [int(word)]
        elif tens in _UNITS and not unit:
            found += [_UNITS.index(tens)]
        elif tens in _TENS and (not unit or unit in _UNITS[1:10]):
            found += [_TENS[tens] + (_UNITS.index(unit) if unit else 0)]
    return found


def driver_script(command: str) -> str:
    """'tools/measurements/x.py --kpi' -> 'tools/measurements/x.py'."""
    return command.split()[0]


def readme_rows() -> "set[str]":
    """The scripts named in the first cell of a row of the measurements README."""
    text = (MEASUREMENTS / "README.md").read_text(encoding="utf-8")
    return set(re.findall(r"^\| `([^`]+\.py)` \|", text, flags=re.MULTILINE))


def integrity_problems(ledger: "dict", root: pathlib.Path = REPO_ROOT) -> "list[str]":
    """Every way the ledger fails its own design, named. Empty means honest."""
    problems: "list[str]" = []
    entries = ledger["entries"]
    ids = [entry["id"] for entry in entries]
    for entry_id in sorted({i for i in ids if ids.count(i) > 1}):
        problems.append(f"{entry_id}: the id appears more than once")
    cache: "dict[str, frozenset[str]]" = {}

    def names_in(relative: str) -> "frozenset[str] | None":
        if relative not in cache:
            target = root / relative
            if not target.is_file():
                return None
            cache[relative] = functions_in(target)
        return cache[relative]

    readme = readme_rows() if root == REPO_ROOT else set()
    makers = twin_makers.twin_makers(root) if root == REPO_ROOT else {}
    owned_tests = set()
    for entry in entries:
        entry_id = entry["id"]
        if not ID_PATTERN.match(entry_id):
            problems.append(f"{entry_id}: the id is not K-<phase or stage>-nn")
        for field, allowed in (
            ("category", CATEGORIES),
            ("status", STATUSES),
            ("tier", TIERS),
            ("source", SOURCES),
            ("rule_kind", RULE_KINDS),
        ):
            if entry.get(field) not in allowed:
                problems.append(f"{entry_id}: {field} {entry.get(field)!r} is not one of {allowed}")
        for kind in entry.get("key_kinds", {}).values():
            if kind not in RULE_KINDS:
                problems.append(f"{entry_id}: key kind {kind!r} is not a rule kind")
        if not isinstance(entry.get("headline"), bool):
            problems.append(f"{entry_id}: headline must be true or false")
        if entry.get("status") == "OPEN" and not entry.get("target_stage"):
            problems.append(f"{entry_id}: an OPEN entry names the stage that closes it")
        if "value_at" not in entry or "commit" not in entry["value_at"]:
            problems.append(f"{entry_id}: the value is recorded with no commit")
        measured_by = 0
        fast_nodes = [
            n for n in entry.get("nodes", [])
            if split_node(n)[0] not in ledger["slow_pytest_files"] and n not in ledger["slow_nodes"]
        ]
        least = entry.get("nodes_min_collected")
        if fast_nodes and not (isinstance(least, int) and least >= len(fast_nodes)):
            problems.append(
                f"{entry_id}: nodes_min_collected must name at least one collected case "
                f"per fast pinned node ({len(fast_nodes)}), so a shrinking parametrize "
                f"list is seen; it is {least!r}"
            )
        for named in pinned_counts_named(entry.get("rule") or ""):
            if named != len(entry.get("nodes", [])):
                problems += [f"{entry_id}: its rule states {named} pinned nodes and it pins {len(entry.get('nodes', []))}"]
        for node in entry.get("allowed_skips", []):
            if node not in entry.get("nodes", []):
                problems.append(f"{entry_id}: allowed skip {node} is not one of its pinned nodes")
        for node in entry.get("nodes", []):
            measured_by += 1
            path, name = split_node(node)
            if "[" in node or not name:
                problems.append(f"{entry_id}: node {node!r} is not 'file::function'")
                continue
            names = names_in(path)
            if names is None:
                problems.append(f"{entry_id}: pinned file {path} does not exist")
            elif name not in names:
                problems.append(f"{entry_id}: pinned node {node} does not exist")
        test = entry.get("test")
        if test:
            measured_by += 1
            path, name = split_node(test)
            if path != LEDGER_TEST_FILE or name != owned_test_name(entry_id):
                problems.append(f"{entry_id}: its test must be {LEDGER_TEST_FILE}::{owned_test_name(entry_id)}")
            owned_tests.add(name)
        driver = entry.get("driver")
        if driver:
            measured_by += 1
            script = driver_script(driver)
            if not script.startswith("tools/measurements/"):
                problems.append(f"{entry_id}: driver {script} is not under tools/measurements/")
            elif not (root / script).is_file():
                problems.append(f"{entry_id}: driver {script} does not exist")
            elif root == REPO_ROOT and pathlib.PurePosixPath(script).name not in readme:
                problems.append(f"{entry_id}: driver {script} has no row in tools/measurements/README.md")
        tiers = entry.get("tiers")
        if tiers is not None:
            # An entry measured in tiers (`tier_bounds`): each tier a key suffix and the command that measures it,
            # every bounded key in one of them, the registered driver one of the commands; a malformed field would
            # leave keys unjudged.
            if not isinstance(tiers, dict) or not tiers or not all(
                isinstance(t, str) and t.startswith("_") and isinstance(c, str) for t, c in tiers.items()
            ):
                problems.append(f"{entry_id}: tiers must map each key suffix ('_20k') to the command that measures it")
            else:
                for command in tiers.values():
                    script = driver_script(command)
                    if not script.startswith("tools/measurements/") or not (root / script).is_file():
                        problems.append(f"{entry_id}: the tier command {command} is not a driver under tools/measurements/")
                bounded = entry.get("expected") if isinstance(entry.get("expected"), dict) else {}
                loose = sorted(k for k in bounded if not any(k.endswith(t) for t in tiers))
                if loose:
                    problems.append(f"{entry_id}: the bounded keys {loose} belong to no tier it names")
                if driver and driver not in tiers.values():
                    problems.append(f"{entry_id}: its driver {driver} measures none of its tiers")
        # WHICH TWIN IT JUDGES (plan P4-D621): said by every entry whose program makes one, in one of two ways.
        if "twin" in entry and entry["twin"] not in TWINS:
            problems.append(f"{entry_id}: twin {entry['twin']!r} is not one of {TWINS}")
        elif "twin" in entry and not driver:
            problems.append(f"{entry_id}: it names the twin of a program and no driver measures it")
        elif "twin" not in entry and driver and driver_script(driver) in makers:
            problems.append(f"{entry_id}: its program makes a twin ({makers[driver_script(driver)]}) and the entry does not say "
                            f"which one it judges: twin must be one of {TWINS}")
        problems += [f"{entry_id}: {said}" for said in minimums_behind(entry)]
        if measured_by == 0:
            problems.append(f"{entry_id}: nothing measures it (no node, test or driver)")
        if entry.get("source") == "driver" and not driver:
            problems.append(f"{entry_id}: source is driver but no driver is named")
    ledger_tests = names_in(LEDGER_TEST_FILE) or frozenset()
    for name in sorted(n for n in ledger_tests if n.startswith("test_k_")):
        if name not in owned_tests:
            problems.append(f"{LEDGER_TEST_FILE}::{name} is a KPI test no ledger entry names")
    for name in sorted(owned_tests - ledger_tests):
        problems.append(f"{LEDGER_TEST_FILE}::{name} is named by the ledger but not defined")
    headlines = [entry for entry in entries if entry.get("headline")]
    if not HEADLINES_AT_LEAST <= len(headlines) <= HEADLINES_AT_MOST:
        problems.append(
            f"{len(headlines)} headlines: the board holds {HEADLINES_AT_LEAST} to {HEADLINES_AT_MOST}"
        )
    for group in sorted({group_of(i) for i in ids}):
        if not any(group_of(e["id"]) == group for e in headlines):
            problems.append(f"phase or stage {group} has no headline")
    for category in CATEGORIES:
        if not any(e.get("category") == category for e in headlines):
            problems.append(f"category {category} has no headline")
    return problems


# HOW FAR A MINIMUM MAY STAND BEHIND WHAT WAS MEASURED (plan P4-D624). At
# version 0.1.0, 79 entries held 271 values whose minimum had been left where
# an older version stood, so a later one could have lost what lay between
# with every entry green. A minimum now stands at the value recorded beside
# it, less the measurement's own SPREAD where it moves from draw to draw,
# and the spread is written in the entry (`spread`, key by key):
#
# * a number: how far two draws of the same code lie apart in that key;
# * `clock`: a ratio of two wall-clock times on a computer other people use
#   too, which moves with what else runs: its limit stays where the rule set
#   it, and says that the time grows in step, no more;
# * `not measured`, said once for the whole entry: version 0.1.0 has not been
#   measured on it yet. It ends with the entry's next measurement, whoever
#   takes it: from MINIMUMS_FROM on, no recorded value may stand beside it.
CLOCK = "clock"
NOT_YET_MEASURED = "not measured"
MINIMUMS_FROM = "2026-12-24"
_WITH_A_MINIMUM = ("at_least", "at_most", "ratio_below")


def minimums_behind(entry: "dict") -> "list[str]":
    """Every bound of an entry that stands behind its recorded value by more than the spread written beside it, and every wrong spread."""
    bounds, recorded = entry.get("expected"), entry.get("value_at", {}).get("value")
    if not isinstance(bounds, dict):
        bounds, recorded = {"": bounds}, {"": recorded}
    spread = entry.get("spread", {})
    if isinstance(spread, str) and spread == NOT_YET_MEASURED:
        if entry["value_at"].get("date", "") >= MINIMUMS_FROM:
            return [f"its spread says '{NOT_YET_MEASURED}' and its value was measured on {entry['value_at']['date']}: raise its minimums "
                    "to that value, or write how far two draws of it lie apart"]
        return []
    if not isinstance(spread, dict) or any(
        key not in bounds or not (value == CLOCK or (isinstance(value, (int, float)) and not isinstance(value, bool) and value > 0))
        for key, value in spread.items()
    ):
        return [f"spread {spread!r} is not '{NOT_YET_MEASURED}' nor, for each key with a minimum, '{CLOCK}' or a number above nought"]
    behind = []
    for key, bound in sorted(bounds.items()):
        kind = entry.get("key_kinds", {}).get(key, entry.get("rule_kind"))
        value = recorded.get(key) if isinstance(recorded, dict) else None
        if kind not in _WITH_A_MINIMUM or any(isinstance(one, bool) or not isinstance(one, (int, float)) for one in (bound, value)):
            continue
        away = value - bound if kind == "at_least" else bound - value
        allowed = spread.get(key, 0)
        if allowed != CLOCK and away > allowed + 1e-9:
            behind.append(f"the minimum {bound!r} of {key or 'its value'} stands behind the {value!r} measured, by more than its spread "
                          f"between draws ({allowed!r}): raise it, or write the spread")
    return behind


def select(entries: "list[dict]", patterns: "list[str]") -> "list[dict]":
    """The entries whose id matches any of the shell patterns (all if none)."""
    if not patterns:
        return list(entries)
    return [
        entry
        for entry in entries
        if any(fnmatch.fnmatchcase(entry["id"], pattern) for pattern in patterns)
    ]


# -- what a SLOW driver under tools/measurements/ shares -------------------


def package_modules(folder: pathlib.Path) -> "dict[str, bytes]":
    """Every `.py` file of a synthtwin package folder, by its path inside it.

    The bytes are compared, not a digest of them, so a mismatch can name
    the file. `.gitattributes` pins `* -text`, so a checkout is
    byte-identical on every platform and a wheel built from one carries
    those same bytes; nothing here normalises line endings, because
    nothing may change them.
    """
    found: "dict[str, bytes]" = {}
    for path in sorted(folder.rglob("*.py")):
        if "__pycache__" in path.parts:
            continue
        found[path.relative_to(folder).as_posix()] = path.read_bytes()
    return found


def code_differences(installed: pathlib.Path, source: pathlib.Path) -> "list[str]":
    """The `.py` files of the two package folders that differ, named. Empty means the same code.

    An installed package whose every module is byte-identical to this
    tree's `src/synthtwin` IS this tree's code, wherever it sits on
    disk; one that differs anywhere is another checkout's.
    """
    mine = package_modules(source)
    theirs = package_modules(installed)
    differing = [name for name in sorted(set(mine) | set(theirs)) if mine.get(name) != theirs.get(name)]
    return differing


# The folder names an installed package sits in, on every platform a
# wheel of this project is installed on.
INSTALL_FOLDERS = ("site-packages", "dist-packages")


def is_an_installed_package(package: pathlib.Path) -> bool:
    """Whether this package folder is an INSTALL rather than some checkout's source.

    An install cannot be changed by a `git checkout` half way through a
    run; another checkout's working `src/synthtwin` can, and byte-identity
    read once at import says nothing about the bytes an hour later. The
    two are told apart so the guard can say which one it accepted, which
    is what the review of this landing asked for (finding 4).
    """
    return any(part in INSTALL_FOLDERS for part in package.parts)


def the_small_table_refusal_off() -> None:
    """Make `cli.main`'s internal `small_tables_refused` default False in this driver's process.

    Plan P4-D425: `synthtwin profile` refuses a table under the owner's
    table floor (20,000 rows that hold a value, or 1,000 people where a
    person column repeats), and the drivers measure tables of every size
    the way they did before it -- through test modules that call `main`
    as well as through their own calls. So the default is moved on the
    function object itself, as the suite's conftest moves it for every
    test; no command line reaches it. Lane E0c re-defines the zoo at or
    above the floor. Raises nothing; imports `synthtwin.cli`, which
    imports no reader.

    A DRIVER THAT STARTS ITSELF AGAIN AS A CHILD CALLS THIS FIRST OF ALL IN
    ITS `main`, for the child, which takes its own road before the guard:
    without it a child's table with one open question got no description
    from version 0.1.0 on (K-S4-09, K-S4-11, K-S4-12, K-S4-23, K-S6-15, and
    three tables of K-S6-02).
    """
    from synthtwin import cli

    defaults = cli.main.__kwdefaults__
    if defaults is not None and "small_tables_refused" in defaults:
        defaults["small_tables_refused"] = False
    # ...AND THE OWNER'S RULE THAT NO QUESTION ABOUT A COLUMN IS ANSWERED BY THE
    # TOOL (lane FIXD1; his ruling of 2026-12-14, final), on `main` and `run`
    # alike: the drivers run first runs with nobody at the keyboard and hand
    # back partly answered files, as the suite's conftest lets its cases do,
    # and measure the cautious readings the written answer `not sure` keeps.
    for function in (cli.main, cli.run):
        found = function.__kwdefaults__
        if found is not None and "questions_need_a_person" in found:
            found["questions_need_a_person"] = False


def answers_back(answers: "str | pathlib.Path") -> "list[str]":
    """The words of `synthtwin profile` that hand its questions back answered, as a person ends up typing them (plan P4-D623).

    This computer's record of earlier descriptions refuses an answered round
    whose description differs from the one before it, and its words name the
    remedy, `--replace-description`, for a description that was never shared.
    A program that did not say so read the FIRST round's description, or
    counted the refusal as a failure of the thing it measures: 27 of the 102
    items of K-HZ-25 failed for that alone on version 0.1.0. Where nothing
    stands to be replaced the option changes nothing (`installation.decide`).
    """
    return ["--answers", f"{answers}", "--replace-description"]


# -- the twin a person gets (plan P4-D620) ----------------------------------
#
# `synthtwin profile` writes a private record of the table beside the
# description, and `synthtwin generate` draws the twin from it; a twin drawn
# from the description alone is a poorer one, which a person meets only where
# the record could not be kept. synthtwin keeps no record under a temporary
# folder and says nothing of it, and every driver works in Python's temporary
# folder: until version 0.1.1 every entry that judges a twin judged the twin
# of the description alone, in silence (K-RU-01 read 0.3322 where the twin a
# person gets read 1.0847, both on version 0.1.0's code). So a run works in a
# folder of its own outside every place the product refuses, the product
# itself is asked whether it would keep a record there, and the records
# written and the twins drawn from one are counted and judged with the value:
# EVERY twin of a person's table that a run makes, not one of them
# (`twin_problem`).
MEASURE_FOLDER_NAME = "SYNTHTWIN_MEASURE_FOLDER"
MEASURE_FOLDER_AT_HOME = ".synthtwin-measure"
KEPT_FOLDER_NAME = "SYNTHTWIN_MEASURE_KEPT"
TALLY_NAME = "SYNTHTWIN_MEASURE_TALLY"
APART_NAME = "SYNTHTWIN_MEASURE_APART"
TEMPORARY_NAMES = ("TMPDIR", "TEMP", "TMP")
# The owner's table floor, stated here apart from the product's constants,
# which a driver may lower for a small table: a twin of fewer rows is never
# the twin a person gets, whatever it was drawn from. Of a table of fewer
# people than the second, each on several rows, synthtwin keeps no record, so
# a twin without one is all that a person can get of it.
A_PERSON_S_TABLE = 20000
A_PERSON_S_PEOPLE = 1000
# What a run's tally counts, each with the rows of its table
# (`private_records`), and the word before the digest of a description whose
# table names too few people.
COUNTED = ("twins", "records", "drawn", "unkept", "apart")
TOO_FEW = "few"
_FOLDERS: "dict[int, pathlib.Path]" = {}


def in_the_suite() -> bool:
    """Whether this process is the suite's own: tests/conftest.py stands in for the product's places there.

    The suite draws its twins from the description alone, by design
    (conftest's `_the_suite_s_folders_are_temporary_for_the_inside_record`),
    and some of its tests load a driver in their own process: there the guard
    leaves Python's temporary folder, the count and the question to the
    product alone. A driver a test starts as a program of its own is not the
    suite's process, and has them all.
    """
    from synthtwin import inside

    return inside.default_places.__module__ != inside.__name__


def kept_folder() -> pathlib.Path:
    """Where a run leaves what a person reads after it: `synthtwin-kpi` in the temporary folder the run was started in.

    A driver's list of items and the runner's report outlive the run, so they
    never stand in the run's own folder, which goes with it. The first process
    of a run names the place for the others (KEPT_FOLDER_NAME).
    """
    named = os.environ.get(KEPT_FOLDER_NAME, "")
    return pathlib.Path(named) if named else pathlib.Path(tempfile.gettempdir()) / "synthtwin-kpi"


def _removed(folder: pathlib.Path, root: pathlib.Path, maker: int) -> None:
    """The run's folder gone, and the folder of runs at home with it once no other run stands in it."""
    if os.getpid() != maker:
        return
    shutil.rmtree(folder, ignore_errors=True)
    if root.name == MEASURE_FOLDER_AT_HOME:
        with contextlib.suppress(OSError):
            root.rmdir()


def work_folder() -> pathlib.Path:
    """One folder of this run's own, 0700, removed when the process ends; the same one at every call.

    It is made in the folder the variable SYNTHTWIN_MEASURE_FOLDER names, else
    in `.synthtwin-measure` in the account's home folder: outside every place
    synthtwin keeps no private record in. A run that was stopped from outside
    leaves its folder behind, and the next one names it.
    """
    maker = os.getpid()
    if maker in _FOLDERS:
        return _FOLDERS[maker]
    named = os.environ.get(MEASURE_FOLDER_NAME, "")
    root = pathlib.Path(named).expanduser().absolute() if named else pathlib.Path.home() / MEASURE_FOLDER_AT_HOME
    for attempt in range(3):
        try:
            root.mkdir(mode=0o700, parents=True, exist_ok=True)
            left = [place for place in root.glob("run-*") if place.is_dir()]
            folder = pathlib.Path(tempfile.mkdtemp(prefix="run-", dir=str(root)))
            break
        except OSError as failed:
            # ...another run that ended just now may have taken the empty folder of runs with it (`_removed`).
            if attempt == 2:
                print(f"REFUSING: this run could not make a folder of its own in {root} ({failed.strerror}); name another "
                      f"place with {MEASURE_FOLDER_NAME}.", flush=True)
                raise SystemExit(REFUSED_EXIT) from failed
    if left and not named:
        print(f"NOTE: {root} holds the folders of {len(left)} other run(s), under way or stopped before they ended; those of "
              "runs that are over can be removed.", flush=True)
    _FOLDERS[maker] = folder
    atexit.register(_removed, folder, root, maker)
    return folder


def the_temporary_folder_of_this_run() -> pathlib.Path:
    """Point Python's temporary folder at the run's own (`work_folder`), here and in every program started from here; its path.

    `tempfile.tempdir` for this process, TMPDIR, TEMP and TMP for the
    programs it starts, so no driver that names a temporary folder needs to
    change; a program that is itself guarded makes its folder inside this one.
    """
    kept = kept_folder()
    folder = work_folder()
    os.environ[KEPT_FOLDER_NAME] = str(kept)
    os.environ[MEASURE_FOLDER_NAME] = str(folder)
    for name in TEMPORARY_NAMES:
        os.environ[name] = str(folder)
    tempfile.tempdir = str(folder)
    return folder


def stop_unless_a_record_is_kept(folder: "pathlib.Path | None" = None) -> None:
    """Ask synthtwin itself whether it would keep a private record in this run, and stop with one plain sentence where not.

    Every reason the product has is asked at once (`inside.place_refusal`: a
    temporary folder, a downloads folder, a cloud service's folder, version
    control, a folder open to other accounts). ``folder``, where given, stands
    in for the installation's data folder, which a run that starts others has
    not made yet.
    """
    from synthtwin import inside

    places = inside.default_places()
    if folder is not None:
        places = dataclasses.replace(places, private=folder / INSTALLATION_FOLDER / inside.FOLDER)
    refusal = inside.place_refusal(inside.record_path("asked-before-the-run", places), places)
    if refusal:
        print(
            "REFUSING: synthtwin would keep no private record in this run, so every twin of it would be drawn from "
            f"the description alone, which is not the twin a person gets; name a folder it keeps one in with "
            f"{MEASURE_FOLDER_NAME}. Its reason: {refusal}",
            flush=True,
        )
        raise SystemExit(REFUSED_EXIT)


def _tallied(line: str) -> None:
    """One line more in the run's tally, where the run keeps one."""
    place = os.environ.get(TALLY_NAME, "")
    if place:
        with open(place, "a", encoding="utf-8", newline="\n") as tally:
            tally.write(f"{line}\n")


def _told(event: str, rows: object) -> None:
    """One line of the run's tally: what happened, and the rows of the table it happened to."""
    _tallied(f"{event} {rows if isinstance(rows, int) else 0}")


def _tally() -> "list[tuple[str, str]]":
    """The run's tally so far, a pair a line; empty where nothing counts."""
    place = pathlib.Path(os.environ.get(TALLY_NAME, "") or os.devnull)
    if not place.is_file():
        return []
    return [(line.split(" ")[0], line.split(" ")[1]) for line in place.read_text(encoding="utf-8").splitlines()]


def _digest_of(description: object) -> str:
    """What a description is known by between the step that wrote it and the one that draws from it: a digest of its bytes."""
    return hashlib.sha256(pathlib.Path(f"{description}").read_bytes()).hexdigest()


def _names_too_few_people(read: object, published: "dict[str, object]", rows_described: object) -> bool:
    """Whether synthtwin, by its own floor of people, keeps no private record of a table it just described.

    Asked where no record was written, with the product's own readers, as
    `cli._people_of` reads its floor: no column that names the person and
    repeats holds the people. Held to the smaller of that floor and of the one
    stated here, so a later version that asks for more people before it keeps
    a record loses what a person got and is not excused by it.
    """
    from synthtwin import inside_relations, parsing, reading

    rows = published.get("n_rows")
    if not isinstance(rows, int) or rows < parsing.TABLE_ROW_FLOOR:
        return False
    columns = inside_relations.specs_of(inside_relations.record_document(published, rows_described))  # type: ignore[arg-type]
    if len(columns) != len(read.column_names):  # type: ignore[attr-defined]
        return False
    too_few = False
    for place, column in enumerate(columns):
        if column.why_kept == inside_relations.NAMES_THE_PERSON:
            people = inside_relations.persons_of(reading.column_values(read, place))  # type: ignore[arg-type]
            if people.repeats:
                if len(people.rows_of) >= min(parsing.TABLE_PEOPLE_FLOOR, A_PERSON_S_PEOPLE):
                    return False
                too_few = True
    return too_few


@contextlib.contextmanager
def set_apart(why: str) -> "Iterator[None]":
    """Twins made inside the block are COMPARISONS a driver draws beside the twin it judges: counted, and counted apart.

    For the library's twin of a description no command writes, or of another
    road of the product, set beside a person's: `twin_problem` asks that every
    other twin of the run come from its private record, and the runner's
    details say how many were set apart. ``why`` says to the reader of the
    driver what the twin is for. The word stands in the environment, so a
    program started inside the block counts alike.
    """
    if not why.strip():
        raise ValueError("say what the twins set apart are for")
    before = os.environ.get(APART_NAME)
    os.environ[APART_NAME] = why
    try:
        yield
    finally:
        if before is None:
            os.environ.pop(APART_NAME, None)
        else:
            os.environ[APART_NAME] = before


def _rows_recorded(record: object) -> object:
    """The rows of the table a private record was made of, None for a file that is no table's record."""
    table = record.get("table") if isinstance(record, dict) else None
    return table.get("rows") if isinstance(table, dict) else None


def count_the_private_records() -> None:
    """Count from here on, over this process and every guarded program it starts: twins made, records written, twins drawn from one.

    COUNTED WHERE IT HAPPENS, never by looking into a folder afterwards: the
    record of a table linked to another stands in the other's installation,
    and most drivers remove their folders as they go. `inside.write_record`
    is where a record is written (the file of kept fits beside one names no
    rows, and is no record); `generation.generate_inside` is where a twin is
    drawn from one, and counts when it answers, since a draw that fails gives
    the twin of the description alone; `generate` and `generate_held` make
    that twin. The last three call one another, so the outermost call is the
    one counted.

    A TWIN DRAWN FROM NO RECORD is one of three things, and the tally says
    which: `unkept`, the command's twin of a table of so few people that
    synthtwin by its own floor keeps no record of it (`cli._inside_record_written`
    returned without writing one, `_names_too_few_people`; the description is
    known again by its bytes where `cli._twin_drawn` draws from it); `apart`, a
    comparison the driver named as one (`set_apart`); or, with no word of its
    own, a twin that is not the one a person gets: no record where one is
    kept, one that is not found, one whose draw failed, or a twin the library
    made with no word said.

    Each is wrapped once a process; a version of the product without one of
    them stops here, by name.
    """
    from synthtwin import cli, generation, inside

    if TALLY_NAME not in os.environ:
        place = work_folder() / "private-records.txt"
        place.touch(mode=0o600)
        os.environ[TALLY_NAME] = str(place)
    written, describes, draws = inside.write_record, cli._inside_record_written, cli._twin_drawn
    if getattr(written, "counted_by_the_guard", False):
        return
    records: "list[object]" = []
    of_too_few: "list[bool]" = []

    @functools.wraps(written)
    def write_record(record: "dict[str, object]", *more: object, **named: object) -> object:
        answer = written(record, *more, **named)  # type: ignore[arg-type]
        if _rows_recorded(record) is not None:
            _told("records", _rows_recorded(record))
            records.append(_rows_recorded(record))
        return answer

    @functools.wraps(describes)
    def record_written(read: object, published: "dict[str, object]", description: object, rows_described: object = None,
                       *more: object, **named: object) -> object:
        before = len(records)
        answer = describes(read, published, description, rows_described, *more, **named)  # type: ignore[arg-type]
        if len(records) == before and _names_too_few_people(read, published, rows_described):
            _tallied(f"{TOO_FEW} {_digest_of(description)}")
        return answer

    @functools.wraps(draws)
    def twin_drawn(description: str, loaded: object, record: object, seed: int) -> object:
        of_too_few.append(record is None and (TOO_FEW, _digest_of(description)) in _tally())
        try:
            return draws(description, loaded, record, seed)  # type: ignore[arg-type]
        finally:
            of_too_few.pop()

    write_record.counted_by_the_guard = True  # type: ignore[attr-defined]
    inside.write_record = write_record  # type: ignore[assignment]
    cli._inside_record_written = record_written  # type: ignore[assignment]
    cli._twin_drawn = twin_drawn  # type: ignore[assignment]
    under_way: "list[str]" = []

    def counting(name: str) -> None:
        makes = getattr(generation, name)

        @functools.wraps(makes)
        def counted(profile: object, *more: object, **named: object) -> object:
            under_way.append(name)
            try:
                twin = makes(profile, *more, **named)
            finally:
                under_way.pop()
            rows = getattr(profile, "n_rows", None)
            if under_way:
                return twin
            if os.environ.get(APART_NAME):
                _told("apart", rows)
                return twin
            _told("twins", rows)
            if name == "generate_inside":
                _told("drawn", rows)
            elif of_too_few and of_too_few[-1]:
                _told("unkept", rows)
            return twin

        setattr(generation, name, counted)

    for name in ("generate", "generate_held", "generate_inside"):
        counting(name)


def private_records() -> "dict[str, int] | None":
    """The run's tally so far, None where nothing counts (the suite's process, a program without the guard).

    `twins`: twins made; `records`: private records written; `drawn`: twins
    drawn from one; `unkept`: twins of tables of too few people, of which
    synthtwin keeps no record; `apart`: comparisons a driver set apart, which
    are not among `twins` (`count_the_private_records`). Each again under
    `_20k` for tables of 20,000 rows or more, the only ones a person's twin is
    made of. A record written again counts again, and so does the other
    table's twin a linked table is written from.
    """
    place = os.environ.get(TALLY_NAME, "")
    if not place or not os.path.isfile(place):
        return None
    counts = {f"{name}{size}": 0 for name in COUNTED for size in ("", "_20k")}
    for event, rows in _tally():
        if event in COUNTED:
            counts[event] += 1
            counts[f"{event}_20k"] += int(rows) >= A_PERSON_S_TABLE
    return counts


def the_description_alone() -> None:
    """From here on this process writes no private record and draws its twins from the description alone, ON PURPOSE.

    For the two kinds of entry that judge that road: the twin of a person
    whose record could not be kept (K-RU-02, beside K-RU-01), and files
    compared byte for byte with a recording made without one (K-S5-02). The
    product's own switch is set in place, as a gate file sets it, so the road
    never again hangs on where a run happens to work.
    """
    from synthtwin import cli

    cli._INSIDE_RECORD_SHIPPED = False


# What an entry whose program makes a twin says of it (the ledger's key
# `twin`): the twin a person gets, drawn from the private record, or the twin
# of the description alone, which stays the road of a person whose record
# could not be kept, of the library's `generation.generate`, and of the suite.
WITH_THE_PRIVATE_MODEL = "with the private model"
DESCRIPTION_ALONE = "description alone"
TWINS = (WITH_THE_PRIVATE_MODEL, DESCRIPTION_ALONE)


def twin_problem(entry: "dict", counted: "list[dict[str, int] | None]") -> str:
    """Why an entry's measured value is not of the twin its `twin` key names ('' where it is).

    ``counted`` holds the tally each of the entry's driver lines carried
    (`emit`). An entry marked `with the private model` needs a private record
    written for a table of 20,000 rows or more, AND EVERY TWIN of such a table
    drawn from one, in the run its value came from: a value is read off all of
    a run's twins, and one drawn from its record says nothing of the fourteen
    beside it. Two kinds are no fault: the twin of a table of so few people
    that synthtwin by its own floor keeps no record of it, and a comparison the
    driver set apart (`private_records`). An entry marked `description alone`
    needs that no such twin was drawn from one, since a minimum set on the
    poorer twin lets the better one's losses pass unseen; and a run that made
    a twin needs the key.
    """
    marked = entry.get("twin")
    tallies = [tally for tally in counted if tally is not None]
    table = f"of a table of {A_PERSON_S_TABLE:,} rows or more"
    if marked == WITH_THE_PRIVATE_MODEL:
        if not tallies or len(tallies) < len(counted):
            return ("it is marked 'with the private model' and its driver counted no private record: it does not call "
                    "kpi_rules.guard_this_tree or prints its line without kpi_rules.emit")
        for name, said in (("records_20k", "wrote no private record"), ("drawn_20k", "drew no twin from a private record")):
            if not any(tally[name] for tally in tallies):
                return (f"it is marked 'with the private model' and its run {said} {table}: the twin it judged is not the "
                        "twin a person gets")
        for tally in tallies:
            lost = tally["twins_20k"] - tally["drawn_20k"] - tally.get("unkept_20k", 0)
            if lost:
                return (f"it is marked 'with the private model' and {lost} of the {tally['twins_20k']} twins its run made "
                        f"{table} were not drawn from a private record: they are not the twin a person gets")
    elif any(tally["drawn_20k"] for tally in tallies):
        return (f"its run drew a twin {table} from a private record, the twin a person gets, and the entry "
                + ("is marked 'description alone'" if marked else "has no `twin` key"))
    elif marked is None and any(tally["twins"] or tally.get("apart", 0) for tally in tallies):
        return "its run made a twin and the entry has no `twin` key: the ledger does not say which twin it judges"
    return ""


def twins_said(tally: "dict[str, int]") -> str:
    """What the twins of a run's tables of a person's size were drawn from, for the runner's details ('' where there are none)."""
    unkept, apart = tally.get("unkept_20k", 0), tally.get("apart_20k", 0)
    if not tally["twins_20k"] and not apart:
        return ""
    said = (f"twins of tables of {A_PERSON_S_TABLE:,} rows or more: {tally['twins_20k']}, drawn from a private record: "
            f"{tally['drawn_20k']}")
    if unkept:
        said += f", of fewer than {A_PERSON_S_PEOPLE:,} people, of which synthtwin keeps no record: {unkept}"
    if apart:
        said += f"; made beside them for comparison: {apart}"
    return said


# THE INSTALLATION'S DATA FOLDER, ONE OF THE RUN'S OWN (lane CHON's repair 2,
# plan P4-D464 limit (15); LANE CHON RULINGS 7 (1)(c)). Every shipped
# `synthtwin profile` run opens the installation's data folder -- its private
# key, its record of earlier descriptions, its lock and its private reports
# -- which the platform places from XDG_DATA_HOME (POSIX) or LOCALAPPDATA
# (Windows), else in the account's own folder. The suite's conftest names a
# folder for every test; a driver runs outside pytest, where nothing named
# one, so a driver's runs wrote their keys, records and private reports into
# the account's own folder, where a later run of the same invented table under
# the same name met that record. A driver's run, and each table of the zoo's
# engine (`health_zoo.run_table`), is given a folder of its own, as
# `kpi_chain_shipped.py` gives each of its tables: it holds the fixed test key
# (`bytes(range(32))`, the oracle's and the suite's), so a run's chain is the
# same on every machine, and an empty record; it is removed when the run ends.
TEST_KEY = bytes(range(32))
DATA_FOLDER_NAMES = ("XDG_DATA_HOME", "LOCALAPPDATA")
INSTALLATION_FOLDER = "synthtwin"
_KEY_FILE = "chain-key"
_LEDGER_FILE = "chain-ledger"
_EMPTY_LEDGER = '{\n  "tables": [],\n  "version": 1\n}\n'


def fresh_data_folder(beside: "pathlib.Path | None" = None) -> pathlib.Path:
    """A new folder (in ``beside``, else Python's temporary folder, the run's own in a driver) for XDG_DATA_HOME to name; its path.

    Its installation folder holds the fixed test key and an empty record,
    the folder 0700 and both files 0600 where modes exist, as the product
    makes them.
    """
    place = pathlib.Path(tempfile.mkdtemp(prefix="synthtwin-installation-", dir=None if beside is None else str(beside)))
    data = place / INSTALLATION_FOLDER
    data.mkdir(mode=0o700)
    key = data / _KEY_FILE
    key.touch(mode=0o600)
    ledger = data / _LEDGER_FILE
    ledger.touch(mode=0o600)
    if os.name != "nt":
        data.chmod(0o700)
        key.chmod(0o600)
        ledger.chmod(0o600)
    key.write_bytes(TEST_KEY)
    ledger.write_text(_EMPTY_LEDGER, encoding="utf-8", newline="\n")
    return place


@contextlib.contextmanager
def own_data_folder(beside: "pathlib.Path | None" = None) -> "Iterator[pathlib.Path]":
    """Run the block with the installation's data folder in a new folder of its own; yields the installation folder.

    XDG_DATA_HOME and LOCALAPPDATA name the new folder (`fresh_data_folder`)
    inside the block, are put back as they were after it, and the folder is
    removed with what the runs left in it (their records and private
    reports, of invented tables).
    """
    place = fresh_data_folder(beside)
    saved = {name: os.environ.get(name) for name in DATA_FOLDER_NAMES}
    for name in DATA_FOLDER_NAMES:
        os.environ[name] = str(place)
    try:
        yield place / INSTALLATION_FOLDER
    finally:
        for name, value in saved.items():
            if value is None:
                os.environ.pop(name, None)
            else:
                os.environ[name] = value
        shutil.rmtree(place, ignore_errors=True)


def the_data_folder_of_this_run() -> pathlib.Path:
    """Point this driver's process at a data folder of its own until it ends; the installation folder.

    The folder is removed when the process exits. Every driver that calls
    `guard_this_tree` has it, whichever module its runs of the shipped
    command go through; a block that names its own folder
    (`own_data_folder`) still has that one inside the block.
    """
    place = fresh_data_folder()
    for name in DATA_FOLDER_NAMES:
        os.environ[name] = str(place)
    atexit.register(shutil.rmtree, str(place), True)
    return place / INSTALLATION_FOLDER


def guard_this_tree(source: "str | pathlib.Path | None" = None) -> str:
    """Print where synthtwin was imported from, and refuse unless it is THIS TREE'S CODE.

    It also turns the table floor off for the driver's process
    (`the_small_table_refusal_off`, plan P4-D425), and points the
    installation's data folder at a folder of the run's own
    (`the_data_folder_of_this_run`, plan P4-D464 limit (15)): every driver
    calls this first, among its module's own statements, so that no run of
    the shipped `profile` it makes, through any module, opens the account's
    own data folder (`tests/test_stage6_switch_on.py`'s sweep of the
    drivers).

    AND IT MAKES THE RUN'S TWINS THE ONES A PERSON GETS (plan P4-D620): the
    run works in a folder of its own outside every place synthtwin keeps no
    private record in (`the_temporary_folder_of_this_run`), the product is
    asked whether it would keep one there, and stops the run where it would
    not (`stop_unless_a_record_is_kept`), and the records written and the
    twins drawn from one are counted for the KPI line
    (`count_the_private_records`, `emit`). In the suite's own process, whose
    twins are the description's by design, none of the three (`in_the_suite`).

    ``source``, where given, names the folder holding the `synthtwin`
    package the run measures in place of this tree's `src`: a driver's
    preview of another tree's head (`kpi_model_utility.py --preview`). The
    same refusal holds against any other code, and the run has its data
    folder and its floor as every other driver's (batch 4u's checks: the
    preview had neither).

    A driver measured against an installed copy of another checkout
    reports a confident number about the wrong code; that has voided
    evidence here before, when a worktree with no virtualenv of its own
    borrowed the shared one and measured the main checkout's editable
    install. That case still refuses.

    WHAT IS ACCEPTED, AND WHY IT IS TWO CASES AND NOT ONE. The rule used
    to be "the module's path is under this tree's `src`", which is true
    of a source checkout and false of the arrangement CI tests on
    purpose: CI installs the wheel built from this commit and runs the
    suite against THAT, so `synthtwin` resolves in site-packages while
    the checkout's `src/synthtwin` sits there unimported, and every
    driver a test drove exited 2. The property that was always meant is
    not WHERE the module sits but WHOSE CODE it is, so it is that which
    is checked:

    * the module is under this tree's `src` -- the source arrangement; or
    * every `.py` file of the imported package is byte-identical to this
      tree's `src/synthtwin` -- the installed-wheel arrangement. The line
      printed says which of the two it is: an INSTALL (under a
      `site-packages` or `dist-packages` folder), or another working tree
      whose bytes happen to match, which a checkout can change under a
      run and which is therefore named as what it is (finding 4 of this
      landing's review); or
    * this tree has no `src/synthtwin` at all, so there is nothing it
      could be measured against and the installed package is the only
      code there is.

    A `src/synthtwin` that exists and differs from the imported module
    refuses, which is the case the guard was built for.
    """
    import synthtwin

    here = pathlib.Path(synthtwin.__file__).resolve()
    print(f"synthtwin imported from {here}", flush=True)
    the_small_table_refusal_off()
    measured_here = not in_the_suite()
    if measured_here:
        the_temporary_folder_of_this_run()
    the_data_folder_of_this_run()
    _refuse_other_code(here, (pathlib.Path(source) if source is not None else REPO_ROOT / "src").resolve())
    if measured_here:
        stop_unless_a_record_is_kept()
        count_the_private_records()
    return str(here)


def _refuse_other_code(here: pathlib.Path, source: pathlib.Path) -> None:
    """Exit 2 unless the synthtwin imported from ``here`` is the code of ``source`` (`guard_this_tree` says which cases are)."""
    if source in here.parents:
        return
    package = here.parent
    tree = source / "synthtwin"
    if not tree.is_dir():
        print(
            f"synthtwin is the installed package at {package}; this tree has no "
            f"{tree} to compare it with, so it is the code under test.",
            flush=True,
        )
        return
    differing = code_differences(package, tree)
    if not differing and is_an_installed_package(package):
        print(
            f"synthtwin is the installed package at {package}, byte-identical to "
            f"{tree}: the same code, installed.",
            flush=True,
        )
        return
    if not differing:
        print(
            f"synthtwin is at {package}, byte-identical to {tree} as it was read "
            "just now: the same code, but NOT AN INSTALL -- it is another working "
            "tree, which a checkout or an edit can change while this run measures. "
            "Byte-identity is what is accepted here, and it was read once.",
            flush=True,
        )
        return
    print(
        f"REFUSING: synthtwin resolves to {here}, which is not this tree's code: "
        f"{len(differing)} module(s) differ from {tree}, "
        f"{', '.join(differing[:5])}. An installed copy from another checkout "
        "would be measured instead of this tree.",
        flush=True,
    )
    raise SystemExit(REFUSED_EXIT)


def emit(entry_id: str, value: object, detail: str = "", tiers: "list[str] | None" = None) -> None:
    """One KPI line for `tools/measurements/kpi_run.py --slow` (``tiers``: the key suffixes of the tiers this run
    produced, for an entry measured in tiers; `tier_bounds`), with what the run's twins were drawn from
    (`private_records`), which the runner judges with the value (`twin_problem`)."""
    record: "dict[str, object]" = {"id": entry_id, "value": value, "detail": detail}
    if tiers is not None:
        record["tiers"] = list(tiers)
    counted = private_records()
    if counted is not None:
        record["private"] = counted
    print("KPI " + json.dumps(record, sort_keys=True), flush=True)


if __name__ == "__main__":
    # `python tests/kpi_rules.py WORDS...` is the shipped `synthtwin WORDS...`, a program of its own, for a driver that
    # measures it as one: its records and twins are counted in the run that started it, whose guard and folders it has.
    count_the_private_records()
    from synthtwin.cli import main as the_shipped_command

    sys.exit(the_shipped_command())
