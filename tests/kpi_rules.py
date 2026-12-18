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
import fnmatch
import json
import os
import pathlib
import platform
import re
import shutil
import tempfile
from collections.abc import Iterator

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
    """A new folder (in ``beside``, else the system's temporary folder) for XDG_DATA_HOME to name; its path.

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
    the_data_folder_of_this_run()
    source = (pathlib.Path(source) if source is not None else REPO_ROOT / "src").resolve()
    if source in here.parents:
        return str(here)
    package = here.parent
    tree = source / "synthtwin"
    if not tree.is_dir():
        print(
            f"synthtwin is the installed package at {package}; this tree has no "
            f"{tree} to compare it with, so it is the code under test.",
            flush=True,
        )
        return str(here)
    differing = code_differences(package, tree)
    if not differing and is_an_installed_package(package):
        print(
            f"synthtwin is the installed package at {package}, byte-identical to "
            f"{tree}: the same code, installed.",
            flush=True,
        )
        return str(here)
    if not differing:
        print(
            f"synthtwin is at {package}, byte-identical to {tree} as it was read "
            "just now: the same code, but NOT AN INSTALL -- it is another working "
            "tree, which a checkout or an edit can change while this run measures. "
            "Byte-identity is what is accepted here, and it was read once.",
            flush=True,
        )
        return str(here)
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
    produced, for an entry measured in tiers; `tier_bounds`)."""
    record: "dict[str, object]" = {"id": entry_id, "value": value, "detail": detail}
    if tiers is not None:
        record["tiers"] = list(tiers)
    print("KPI " + json.dumps(record, sort_keys=True), flush=True)
