"""Every KPI the ledger measures with a test of its own.

`tests/kpi/ledger.json` is the record of what each phase and stage
delivered, stated as a number and a rule. An entry marked
`NEW_FAST_TEST` there owns exactly one function here, named after its id
(`K-P2-05` -> `test_k_p2_05`), and `tests/test_kpi_ledger_integrity.py`
holds the two sets equal.

Each test MEASURES, RECORDS AND JUDGES, in that order:

* it measures the value on the product's own path -- the real reader,
  producer, loader, generator and validator, nothing stubbed -- from a
  seeded shape in `tests/kpi_shapes.py`;
* it records the value with pytest's `record_property("kpi", ...)`, so
  `tools/measurements/kpi_run.py` can print the number and not only a
  pass or a fail;
* it judges the value with `kpi_rules.judge` against the ledger's own
  rule, so this file and the runner can never judge one value two ways.

A GREEN entry fails here when its rule fails. An OPEN or ACCEPTED_LIMIT
entry fails only when its value is WORSE than its must-not-get-worse
bound; it passes while it is held, which keeps the suite green while the
owner's board shows the entry open. Moving a bound is an edit to the
ledger, in a commit whose CHANGELOG entry names the id.
"""

from __future__ import annotations

import ast
import collections
import csv
import dataclasses
import datetime
import importlib.util
import io
import json
import os
import pathlib
import random
import shutil
import statistics
import subprocess
import sys
import time

import pytest

import crosscheck
import fixtures
import kpi_rules
import kpi_shapes as S
from synthtwin import (
    contract,
    generation,
    parsing,
    profile,
    rendering,
    taxonomy,
)

LEDGER = kpi_rules.load_ledger()
ENTRIES = kpi_rules.entries_by_id(LEDGER)
REPO = kpi_rules.REPO_ROOT


def _kpi(
    record_property,
    entry_id: str,
    value: object,
    detail: str = "",
    partial: bool = False,
) -> None:
    """Record the measured value, then judge it by the ledger's rule.

    ``partial`` is for the one case a test cannot measure the whole of:
    the caller says so in the open, having measured and asserted every
    key it COULD, and the keys nobody measured are left out rather than
    failed. It is not a way to record less -- a caller that passes it
    must also report what it did not measure, as `test_k_2b_46` does
    through `crosscheck.part_not_measured`.
    """
    entry = ENTRIES[entry_id]
    record_property(
        "kpi", json.dumps({"id": entry_id, "value": value, "detail": detail}, sort_keys=True)
    )
    # Every key of the rule this test measures must be recorded: a key it
    # stops recording fails here, not only in the runner. Only an entry
    # whose driver measures the rest -- or a caller that declares a part
    # unmeasurable here and says which -- is judged in part.
    verdict = kpi_rules.judge(
        kpi_rules.test_part(entry), value, kpi_rules.seconds_judged_here(LEDGER)[0],
        partial=partial or bool(entry.get("driver")),
    )
    assert not verdict.is_drop, (
        f"{entry_id} ({entry['name']}): {verdict.word}: {verdict.message}. "
        f"Measured {value!r}; the ledger's rule is: {entry['rule']}"
    )


def _load_tool(relative: str, name: str) -> object:
    """A script under tools/ loaded as a module, without adding tools/ to the path."""
    spec = importlib.util.spec_from_file_location(name, REPO / relative)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# -- shared runs, built once per module ----------------------------------


@pytest.fixture(scope="module")
def every_role(tmp_path_factory: pytest.TempPathFactory) -> "dict":
    """The every-role table described at the shipped floor (1) and at 11, headed."""
    home = tmp_path_factory.mktemp("kpi-every-role")
    return {floor: S.every_role(home / f"f{floor}", floor) for floor in (1, 11)}


@pytest.fixture(scope="module")
def every_role_twins(every_role: "dict") -> "dict":
    """The twin text at the golden seed and at seeds 1 and 2, for both floors."""
    return {
        (floor, seed): S.twin_text(every_role[floor], seed)
        for floor in (1, 11)
        for seed in (S.GOLDEN_SEED, 1, 2)
    }


@pytest.fixture(scope="module")
def eight(tmp_path_factory: pytest.TempPathFactory) -> "list[dict]":
    """The eight realistic shapes through a whole run at floors 1 and 11 (K-2B-40 and kin)."""
    return S.eight_shapes(tmp_path_factory.mktemp("kpi-eight-shapes"), (1, 11))


def _tag(run: "dict") -> str:
    return f"{run['family']}_{run['kind']}_f{run['floor']}"


# -- Phase 0 --------------------------------------------------------------


def test_k_p0_05(record_property) -> None:
    """The decontamination scan walks the repository, not nothing (non-vacuity half)."""
    check = _load_tool("tools/decontamination/check.py", "kpi_decontamination_check")
    listed = check.tracked_files(REPO)  # type: ignore[attr-defined]
    _kpi(record_property, "K-P0-05", {"files_listed": len(listed)})


def test_k_p0_07(record_property) -> None:
    """The signed attestation verifies end to end: signature, shape, tree, manifest."""
    if shutil.which("ssh-keygen") is None:
        pytest.skip("ssh-keygen is not installed here, so the signature cannot be checked")
    verify = _load_tool(
        "tools/decontamination/verify_attestation.py", "kpi_verify_attestation"
    )
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(sys, "stdout", io.StringIO())
        code = verify.main()  # type: ignore[attr-defined]
    _kpi(record_property, "K-P0-07", {"exit": code})


# -- Phase 1 --------------------------------------------------------------


def _steps_apart(computed: float, expected: float) -> int:
    import struct

    def place(value: float) -> int:
        bits = struct.unpack("<Q", struct.pack("<d", value))[0]
        magnitude = bits & 0x7FFF_FFFF_FFFF_FFFF
        return -magnitude if bits >> 63 else magnitude

    return abs(place(computed) - place(expected))


def test_k_p1_04(record_property) -> None:
    """Mean, SD, skewness and 11 rungs against the exact-arithmetic oracle, both row orders."""
    document = json.loads(
        (REPO / "tests" / "reference" / "numeric-reference-vectors.json").read_text("utf-8")
    )
    graded = exact = beyond = order_dependent = 0
    for name in sorted(document["cases"]):
        case = document["cases"][name]
        values = [float(text) for text in case["values_float64_repr"]]
        moments = taxonomy._moments(values)
        ladder = taxonomy._quantiles(values)
        pairs = [(moments["mean"], case["mean"]["float64"])]
        for statistic in ("std", "skew"):
            if case[statistic] is not None:
                pairs += [(moments[statistic], case[statistic]["float64"])]
        for label, _num, _den in taxonomy.LADDER:
            pairs += [(ladder[label], case["ladder_exact_p"][label]["float64"])]
        for computed, expected in pairs:
            graded += 1
            steps = _steps_apart(computed, expected)
            exact += steps == 0
            beyond += steps > 1
        backward = list(reversed(values))
        if taxonomy._moments(backward) != moments or taxonomy._quantiles(backward) != ladder:
            order_dependent += 1
    _kpi(
        record_property,
        "K-P1-04",
        {"graded": graded, "beyond_one_step": beyond, "exact": exact,
         "order_dependent_cases": order_dependent},
    )


# -- Phase 2 --------------------------------------------------------------


def test_k_p2_01(record_property) -> None:
    """The frozen cases and cells have a floor: deleting cases cannot pass by editing G14.3."""
    import test_generation_reference as reference

    cells = sum(len(reference._case(name)["cells"]) for name in reference.ALL_CASES)
    _kpi(
        record_property,
        "K-P2-01",
        {"cases": len(reference.EVERY_CASE), "column_cases": len(reference.ALL_CASES),
         "column_cells": cells},
    )


def _golden_copies(every_role: "dict", every_role_twins: "dict", floor: int) -> "tuple[int, int]":
    real = S.csv_rows(every_role[floor].table)
    twin = list(csv.reader(io.StringIO(every_role_twins[(floor, S.GOLDEN_SEED)], newline="")))
    return S.row_copies(real, twin, real[0].index("record_code"))


def test_k_p2_05(
    record_property, every_role: "dict", every_role_twins: "dict", eight: "list[dict]"
) -> None:
    """No twin row is a real row: the golden table, and the realistic shapes with no identifier."""
    value = {}
    for floor in (1, 11):
        whole, near = _golden_copies(every_role, every_role_twins, floor)
        value[f"golden_f{floor}_whole"] = whole
        value[f"golden_f{floor}_ignoring_identifier"] = near
    for run in eight:
        if run["kind"] == "csv" and not run["family_spec"]["identifier"]:
            whole, _near = S.row_copies(S.csv_rows(run["path"]), S.csv_rows(run["twin"]), None)
            value[f"{_tag(run)}_whole"] = whole
    _kpi(record_property, "K-P2-05", value)


# -- Phase 3 --------------------------------------------------------------


def test_k_p3_02(record_property, every_role: "dict") -> None:
    """The real every-role table, checked against its own description, misses nothing."""
    value = {}
    for floor in (1, 11):
        described = every_role[floor]
        outcome = S.measure(described, described.table.read_text("utf-8"), "real-again.csv")
        value[f"missed_f{floor}"] = outcome.census.missed
        value[f"withheld_f{floor}"] = outcome.census.withheld
        value[f"held_f{floor}"] = outcome.census.held
    _kpi(record_property, "K-P3-02", value)


# -- Phase 4 --------------------------------------------------------------


def test_k_p4_01(
    record_property, every_role: "dict", every_role_twins: "dict",
    tmp_path: pathlib.Path,
) -> None:
    """A twin of the every-role table misses nothing, with no carve-out, headed and headerless."""
    missed: "list[str]" = []
    withheld = runs = 0
    for floor, seed in ((1, S.GOLDEN_SEED), (11, S.GOLDEN_SEED), (11, 1)):
        outcome = S.measure(every_role[floor], every_role_twins[(floor, seed)], f"twin-{seed}.csv")
        missed += [f"headed f{floor} s{seed} {m}" for m in S.missed(outcome)]
        withheld += outcome.census.withheld
        runs += 1
    bare = S.every_role(tmp_path, 11, headed=False)
    outcome = S.measure(bare, S.twin_text(bare, S.GOLDEN_SEED), "bare-twin.csv")
    missed += [f"headerless f11 {m}" for m in S.missed(outcome)]
    withheld += outcome.census.withheld
    runs += 1
    _kpi(record_property, "K-P4-01",
         {"missed": len(missed), "withheld": withheld, "runs": runs}, "; ".join(missed))


def test_k_p4_03(record_property, tmp_path: pathlib.Path) -> None:
    """A column of 19.08.24 is read as dates, and every twin cell parses as %d.%m.%y."""
    described = S.describe(
        tmp_path, "thing",
        fixtures.single_column_table("thing", S.dotted_two_figure_dates()),
    )
    failures = missed = cells = 0
    for seed in (1, 3, 7):
        twin = generation.generate(described.loaded, seed)
        written = [cell for cell in twin.columns[0] if cell]
        cells += len(written)
        for cell in written:
            try:
                datetime.datetime.strptime(cell, "%d.%m.%y")
            except ValueError:
                failures += 1
        missed += len(S.missed(S.measure(described, rendering.twin_csv(twin), f"t{seed}.csv")))
    _kpi(record_property, "K-P4-03",
         {"role_is_date": described.block("thing")["role"] == "datetime",
          "unparsed_cells": failures, "missed": missed, "cells": cells})


def test_k_p4_05(record_property, tmp_path: pathlib.Path) -> None:
    """Blood pressure: 13 first numbers, 9 second, 110 readings, systolic on top, nothing missed."""
    text = "reading\n" + "\n".join(S.pressure_rows()) + "\n"
    described = S.describe(tmp_path, "pressure", text, measured=["reading"])
    column = described.loaded.columns[0]
    firsts, seconds = (part.n_distinct_values for part in column.facts.parts)
    exact_seeds = 0
    missed: "list[str]" = []
    seeds = range(8)
    for seed in seeds:
        twin = generation.generate(described.loaded, seed)
        cells = [cell for cell in twin.columns[0] if cell]
        pairs = [cell.split("/") for cell in cells]
        held = (
            len({parsing.exact_of_spelling(a) for a, _b in pairs}),
            len({parsing.exact_of_spelling(b) for _a, b in pairs}),
            len(set(cells)),
            sum(1 for a, b in pairs if float(a) > float(b)),
        )
        exact_seeds += held == (firsts, seconds, column.n_distinct, column.facts.part_above[0])
        missed += S.missed(S.measure(described, rendering.twin_csv(twin), f"t{seed}.csv"))
    _kpi(record_property, "K-P4-05",
         {"seeds_exact": exact_seeds, "seeds": len(seeds), "missed": len(missed),
          "published": [firsts, seconds, column.n_distinct]}, "; ".join(missed))


def test_k_p4_09(record_property, tmp_path: pathlib.Path) -> None:
    """Dental and vaccine codes keep their field width at every one of 40 seeds."""
    import test_p4d30_field_widths as widths

    value = {}
    for name, rows, prefix, wanted in (
        ("dental", widths._dental_rows(), "D", {4: 300}),
        ("vaccine", widths._vaccine_rows(), "", {3: 230}),
    ):
        _document, loaded = widths._described(tmp_path, name, "code", rows)
        off = [
            seed for seed in range(1, 41)
            if widths._field_widths_of(widths._twin_cells(tmp_path, name, loaded, seed)[0], prefix)
            != wanted
        ]
        value[f"{name}_seeds_off_width"] = len(off)
    _kpi(record_property, "K-P4-09", value)


def test_k_p4_11(record_property, tmp_path: pathlib.Path) -> None:
    """Eighteen coding systems: profiled, generated AND validated, in their own shapes."""
    import test_p4d19_declared_codes as codes

    subset = equal = clean = full = 0
    notes: "list[str]" = []
    for system in sorted(codes._SYSTEMS):
        values = codes._SYSTEMS[system]
        declared = [system] if system in codes._DIGIT_ONLY else []
        described = S.describe(
            tmp_path / system, system,
            fixtures.single_column_table(system, values), floor=1, codes=declared,
        )
        twin = generation.generate(described.loaded, 3)
        real_shapes = {codes._shape(value) for value in values}
        written = {codes._shape(cell) for cell in twin.columns[0]}
        subset += written <= real_shapes
        equal += written == real_shapes
        full += len(twin.columns[0]) == len(values)
        found = S.missed(S.measure(described, rendering.twin_csv(twin), "twin.csv"))
        clean += not found
        if found or written != real_shapes:
            notes += [f"{system}: missed {found}, shapes not written {sorted(real_shapes - written)}"]
    _kpi(record_property, "K-P4-11",
         {"systems": len(codes._SYSTEMS), "shapes_a_subset": subset, "shapes_equal": equal,
          "validate_clean": clean, "rows_kept": full}, "; ".join(notes))


def test_k_p4_17(record_property, tmp_path: pathlib.Path) -> None:
    """A lab column of 295 readings and 5 markers keeps both, and every distinct cell."""
    described = S.describe(
        tmp_path, "result", fixtures.single_column_table("result", S.readings_and_markers())
    )
    block = described.block("result")
    good = missed = 0
    for seed in range(8):
        twin = generation.generate(described.loaded, seed)
        cells = [cell for cell in twin.columns[0] if cell]
        numbers = [cell for cell in cells if parsing.parse_number(cell) is not None]
        found = S.missed(S.measure(described, rendering.twin_csv(twin), f"t{seed}.csv"))
        missed += len(found)
        good += (len(numbers), len(cells) - len(numbers), len(set(cells))) == (
            block["n_numeric_cells"], block["n_label_cells"], block["n_distinct"]
        )
    _kpi(record_property, "K-P4-17",
         {"role": block["role"], "seeds_exact": good, "seeds": 8, "missed": missed})


def test_k_p4_20(record_property) -> None:
    """The shipped smallest group is 11: no group under eleven rows is named unless asked."""
    _kpi(record_property, "K-P4-20",
         {"settings_default": taxonomy.Settings().small_cell_floor,
          "contract_default": contract.DEFAULT_SMALL_CELL_FLOOR})


def test_k_p4_22(record_property, every_role: "dict", every_role_twins: "dict") -> None:
    """Clause 3 at a floor of 1 and at 11: published values held by one row, and the twin writing them."""
    value = {}
    for floor in (1, 11):
        described = every_role[floor]
        real = S.csv_rows(described.table)
        header = real[0]
        tally = {name: collections.Counter(row[i] for row in real[1:]) for i, name in enumerate(header)}
        levels_of_one: "set[tuple[str, str]]" = set()
        for block in described.document["columns"]:
            for level in block.get("levels") or []:
                if isinstance(level, dict) and level.get("count") == 1:
                    levels_of_one.add((block["name"], level["label"]))
        twin = list(csv.reader(io.StringIO(every_role_twins[(floor, S.GOLDEN_SEED)], newline="")))
        written = {
            (header[i], cell) for row in twin[1:] for i, cell in enumerate(row)
        }
        ends_of_one = 0
        # THE DATE AND CLOCK ENDS ARE COUNTED SEPARATELY, and since
        # stage 3 they are nought by construction: a column of dates or
        # clock times publishes no end at all (plan P4-D328), so the
        # keys below are absent from every such block and the count is
        # a measurement of that rather than an assumption about it.
        date_ends_of_one = 0
        for block in described.document["columns"]:
            column = header.index(block["name"])
            for key in ("earliest", "latest"):
                if isinstance(block.get(key), str) and tally[block["name"]][block[key]] == 1:
                    ends_of_one += 1
                    date_ends_of_one += 1
            ladder = block.get("percentiles")
            if isinstance(ladder, dict) and block["role"] in ("count", "continuous"):
                for key in ("min", "max"):
                    held = sum(
                        1 for row in real[1:]
                        if parsing.parse_number(row[column]) == ladder[key]
                    )
                    ends_of_one += held == 1
        value[f"levels_of_one_f{floor}"] = len(levels_of_one)
        value[f"twin_writes_levels_of_one_f{floor}"] = len(levels_of_one & written)
        value[f"ends_held_by_one_row_f{floor}"] = ends_of_one
        value[f"date_ends_held_by_one_row_f{floor}"] = date_ends_of_one
    _kpi(record_property, "K-P4-22", value)


# The branches the Phase 4 closure names under acceptance criterion 8 as
# carried with no frozen case and mutant, each by the plan decision that
# built it. A branch is covered once a registered mutant of the oracle
# names its decision (tests/test_generation_reference.py).
CRITERION_EIGHT_BRANCHES = {
    "the width pass": "P4-D30",
    "the empty-bin pass": "P4-D32",
    "the mode's own stratum": "P4-D267",
    "the anchors and the dressing": "P4-D268",
}


def test_k_p4_23(record_property) -> None:
    """Phase 4 criterion 8: generation branches with no frozen case and registered mutant."""
    import re

    import test_generation_reference as reference

    texts = [mutant.branch for mutant in reference.CASE_MUTANTS.values()]
    for mutants in reference.DOCUMENT_MUTANTS.values():
        texts += [mutant.branch for mutant in mutants]
    uncovered = sorted(
        branch for branch, decision in CRITERION_EIGHT_BRANCHES.items()
        if not any(re.search(re.escape(decision) + r"\b", text) for text in texts)
    )
    _kpi(record_property, "K-P4-23",
         {"uncovered": len(uncovered), "mutants": len(texts)}, ", ".join(uncovered))


def _roles(described: S.Described, tag: str) -> "dict[str, str]":
    return {f"{tag}/{block['name']}": block["role"] for block in described.document["columns"]}


# Decision 7's re-reading transitions, both directions (plan P4-D11.2,
# acceptance criterion 4): the spreadsheet error literals read as holes
# can move a column between EXISTING roles, and only in the direction
# re-reading produces. Each column is described twice through the command
# line -- as shipped, and with the literals kept as data by --keep-value,
# the route the decision leaves for a table where they are data.
_ARTIFACTS = ("#DIV/0!", "#N/A", "#NAME?", "#NULL!", "#NUM!", "#REF!")
DECISION_SEVEN = {
    # a two-valued column half-full of error literals: binary with the
    # literals as data, constant once they read as holes.
    # THE COUNT IS THE FLOOR, DERIVED (repair of landing 3.2): read as
    # holes the `#N/A` cells hold nothing, and the population is the
    # rows that HOLD A VALUE, so it is the `yes` half that has to reach
    # `parsing.POPULATION_FLOOR`. At fifty and fifty this case was
    # described only because the empty half was counted, which is the
    # hole that repair closed.
    "binary_to_constant": (
        ["yes", "#N/A"] * parsing.POPULATION_FLOOR,
        ["#N/A"],
    ),
    # a numeric column the literals polluted past the parse line: free
    # text with them as data, numeric again once they read as holes
    # (the case of test_p4d62_machine_artifacts, pinned beside this)
    "numeric_recovered": (
        [f"{10 + place % 90}" for place in range(114)] + list(_ARTIFACTS),
        list(_ARTIFACTS),
    ),
}


def _decision_seven_roles(home: pathlib.Path) -> "dict[str, str]":
    roles: "dict[str, str]" = {}
    for name, (cells, kept) in DECISION_SEVEN.items():
        for reading_of, flags in (
            ("literals_as_holes", []),
            ("literals_kept_as_data", [f for one in kept for f in ("--keep-value", one)]),
        ):
            folder = home / f"{name}-{reading_of}"
            folder.mkdir(parents=True)
            path = fixtures.write(
                folder, "thing.csv", fixtures.single_column_table("thing", cells)
            )
            run = S.cycle(path, flags, generate=False)
            key = f"decision_7/{name}/{reading_of}"
            if run["profile"] != 0:
                roles[key] = f"profile exit {run['profile']}"
                continue
            document = json.loads(run["description"].read_text(encoding="utf-8"))
            roles[key] = document["columns"][0]["role"]
    return roles


def test_k_p4_24(record_property, every_role: "dict", tmp_path: pathlib.Path) -> None:
    """Phase 4 criterion 4: every fixture column keeps the role the ledger commits to,
    and both directions of decision 7's re-reading happen exactly as stated."""
    roles: "dict[str, str]" = _decision_seven_roles(tmp_path / "decision-7")
    for floor in (1, 11):
        roles.update(_roles(every_role[floor], f"every_role_and_joined/f{floor}"))
        for name, text in (
            ("numbers_with_labels", fixtures.numbers_with_labels_table()),
            ("joined_numbers", fixtures.joined_numbers_table()),
            ("every_withholding", fixtures.every_withholding_table()),
        ):
            described = S.describe(tmp_path / f"{name}-{floor}", name, text, floor)
            roles.update(_roles(described, f"{name}/f{floor}"))
    _kpi(record_property, "K-P4-24", roles)


# -- Stage 1 --------------------------------------------------------------


def _key_calls(runs: int, repeated_scan: bool) -> int:
    """How many adjacent pairs one merge down to 30 strata weighs: an operation count.

    A pair is weighed either through `generation._pair_key`, which the
    heap merge calls once per candidate, or inside a call of
    `generation._merge_nearest`, which weighs every adjacent pair of the
    runs it is handed. Both are counted on both paths, so a merge that
    went back to the repeated scan would be counted at the scan's cost.
    """
    draw = random.Random(runs)
    held = sorted(draw.gauss(50, 10) for _ in range(runs))
    lengths = [1] * runs
    calls = 0
    pair_key = generation._pair_key
    merge_nearest = generation._merge_nearest

    def counted_key(*arguments: object) -> object:
        nonlocal calls
        calls += 1
        return pair_key(*arguments)  # type: ignore[arg-type]

    def counted_scan(left: "list[int]", right: "list[float]", cap: int = 0) -> object:
        nonlocal calls
        calls += len(left) - 1
        return merge_nearest(left, right, cap)

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(generation, "_merge_nearest", counted_scan)
        patch.setattr(generation, "_pair_key", counted_key)
        if repeated_scan:
            left, right = list(lengths), list(held)
            while len(left) > 30:
                left, right = generation._merge_nearest(left, right, 0)
        else:
            generation._merge_down(list(lengths), list(held), 30, 0)
    return calls


def test_k_s1_03(record_property) -> None:
    """The heap merge's work grows as n log n and is a small fraction of the repeated scan's."""
    heap_small, heap_large = _key_calls(2000, False), _key_calls(8000, False)
    scan_small = _key_calls(2000, True)
    _kpi(record_property, "K-S1-03",
         {"heap_key_calls_2000": heap_small, "heap_key_calls_8000": heap_large,
          "scan_key_calls_2000": scan_small,
          "scan_over_heap_2000": round(scan_small / heap_small, 1),
          "heap_growth_4x_runs": round(heap_large / heap_small, 2)})


def _generate_seconds(described: S.Described) -> float:
    started = time.perf_counter()
    generation.generate(described.loaded, 0)
    return time.perf_counter() - started


def test_k_s1_07(record_property, tmp_path: pathlib.Path) -> None:
    """Generation grows linearly: four times the rows costs well under eight times the time.

    The small size starts at 2,000 rows and doubles until one generation
    takes at least a second, so on a fast machine as on a slow one the
    ratio is of two times long enough that scheduler noise cannot move
    it past its bound; the ledger holds the probe that chose the size to
    that second.
    """
    rows = 2000
    small = S.describe(tmp_path / f"small-{rows}", "small", S.gaussian_table(rows))
    probe = _generate_seconds(small)
    while probe < 1.0 and rows < 64000:
        rows *= 2
        small = S.describe(tmp_path / f"small-{rows}", "small", S.gaussian_table(rows))
        probe = _generate_seconds(small)
    large = S.describe(tmp_path / f"large-{rows}", "large", S.gaussian_table(4 * rows))
    pairs = [(_generate_seconds(small), _generate_seconds(large)) for _ in range(3)]
    small_s = statistics.median(a for a, _b in pairs)
    large_s = statistics.median(b for _a, b in pairs)
    _kpi(record_property, "K-S1-07",
         {"ratio_4x_rows": round(large_s / small_s, 2), "small_rows": rows,
          "small_seconds_probe": round(probe, 2),
          "small_seconds": round(small_s, 2), "large_seconds": round(large_s, 2)})


# -- Stage 2 --------------------------------------------------------------


def test_k_s2_01(record_property) -> None:
    """The stage-2 round trip still covers every shape it was built on."""
    import test_stage2_round_trip as trip

    _kpi(record_property, "K-S2-01", {"shapes": len(trip._shapes())})


@pytest.fixture(scope="module")
def charges(tmp_path_factory: pytest.TempPathFactory) -> "tuple[list[str], list[str]]":
    """600 comma-grouped charges and their twin's cells at seed 4."""
    import test_stage2_spellings_survive as spellings

    home = tmp_path_factory.mktemp("kpi-charges")
    real = spellings._charges(600)
    described = S.describe(home, "charges", fixtures.rows_to_csv(["charge"], [[c] for c in real]))
    twin = generation.generate(described.loaded, 4)
    return real, [cell for cell in twin.columns[0] if cell]


def _naive_mean(cells: "list[str]") -> float:
    kept = []
    for cell in cells:
        try:
            kept += [float(cell)]
        except ValueError:
            continue
    return statistics.mean(kept)


def test_k_s2_02(record_property, charges: "tuple[list[str], list[str]]") -> None:
    """Code built on the twin fails exactly as it does on the real table (a naive float())."""
    real, twin = charges
    true_mean = statistics.mean(float(c.replace(",", "")) for c in real)
    naive_real, naive_twin = _naive_mean(real), _naive_mean(twin)
    _kpi(record_property, "K-S2-02",
         {"naive_gap_share": round(abs(naive_twin - naive_real) / naive_real, 4),
          "naive_real_share_of_true": round(naive_real / true_mean, 4),
          "naive_twin_share_of_true": round(naive_twin / true_mean, 4)})


def test_k_s2_03(record_property, charges: "tuple[list[str], list[str]]") -> None:
    """A thousands comma is written on every twin cell of a thousand or more."""
    _real, twin = charges
    big = [c for c in twin if float(c.replace(",", "")) >= 1000]
    _kpi(record_property, "K-S2-03",
         {"ungrouped_cells_over_a_thousand": sum(1 for c in big if "," not in c),
          "cells_over_a_thousand": len(big)})


# -- Stage 2b -------------------------------------------------------------


def test_k_2b_18(record_property, tmp_path: pathlib.Path) -> None:
    """ACCEPTED LIMIT: real record numbers reach the twin where the identifier has little room."""
    value = {}
    for figures in (4, 5, 6, 7, None):
        rows = S.room_rows(figures)
        _document, twin, _exits = S.privacy_trip(
            tmp_path / f"room-{figures}", ["id", "cohort"], rows,
            ["--smallest-group", "11", "--identifier", "id"], validate=False,
        )
        real = {row[0] for row in rows}
        key = "bare_989" if figures is None else f"rec_{figures}_figures"
        value[key] = sum(1 for row in twin[1:] if row[0] in real)
    _kpi(record_property, "K-2B-18", value)


# The sweep behind K-2B-19. The skeptic's thirty randomised shapes were
# not kept, so this commits a fresh sweep of the same family: the pinned
# column of tests/test_extra_round_numbers.py first, then thirty columns
# of a common word beside signed numbers, some of them held back below
# the floor of 11. Only label columns that hold something back are
# measured, because only there is a spelling held back at all.
SWEEP_SEED = 20260918


def _sweep_shapes() -> "list[list[str]]":
    shapes = [["alpha"] * 100 + ["+10"] * 20 + ["+11"] * 10 + ["+12"] * 10]
    draw = random.Random(SWEEP_SEED)
    for _ in range(30):
        cells = [draw.choice(["alpha", "none", "n/a", "pending"])] * draw.randrange(60, 140)
        sign = draw.choice(["+", "-", ""])
        start = draw.randrange(1, 90)
        step = draw.choice([1, 1, 2, 5])
        for place in range(draw.randrange(1, 3)):
            cells += [f"{sign}{start + place * step}"] * draw.randrange(11, 30)
        base = start + draw.randrange(1, 3) * step
        for place in range(draw.randrange(1, 4)):
            cells += [f"{sign}{base + (place + 1) * step}"] * draw.randrange(2, 11)
        shapes += [cells]
    return shapes


def test_k_2b_19(record_property, tmp_path: pathlib.Path) -> None:
    """ACCEPTED LIMIT: the twin can rebuild a held-back rare value exactly."""
    held_back_cells = reproduced = rebuilt_columns = measured = 0
    for place, cells in enumerate(_sweep_shapes()):
        described = S.describe(
            tmp_path / f"s{place}", "value",
            fixtures.rows_to_csv(["value", "other"], [[c, "k"] for c in cells]), floor=11,
        )
        block = described.block("value")
        if block["role"] not in ("categorical", "long_tail_labels") or not block.get(
            "suppressed_levels"
        ):
            continue
        measured += 1
        published = {level["label"] for level in block["levels"]}
        real = collections.Counter(c for c in cells if c not in published)
        twin = collections.Counter(generation.generate(described.loaded, 4).columns[0])
        held_back_cells += sum(real.values())
        reproduced += sum(min(count, twin[label]) for label, count in real.items())
        rebuilt_columns += {label: twin[label] for label in real} == dict(real)
    _kpi(record_property, "K-2B-19",
         {"held_back_cells": held_back_cells, "reproduced_cells": reproduced,
          "columns_measured": measured, "columns_rebuilt_exactly": rebuilt_columns})


def test_k_2b_22b(record_property, tmp_path: pathlib.Path) -> None:
    """A headerless table with NO title line publishes none of its first record as names."""
    import test_merge_close_2026_09_18 as close

    read = close._described(tmp_path, close._bare_records())
    lead = close._LEAD.split(",")
    _kpi(record_property, "K-2B-22b",
         {"record_cells_published_as_names": sum(1 for name in read["names"] if name in lead),
          "record_text_in_published_files": sum(1 for text in lead if text in read["written"]),
          "rows_counted": read["n_rows"]})


def test_k_2b_25(record_property) -> None:
    """One shared disclosure line: no inline copy of max(floor, 2) outside parsing.census_floor."""
    copies: "list[str]" = []
    for path in sorted((REPO / "src" / "synthtwin").glob("*.py")):
        tree = ast.parse(path.read_text("utf-8"))
        owners = {}
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                for inner in ast.walk(node):
                    owners.setdefault(id(inner), node.name)
        for node in ast.walk(tree):
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name)
                and node.func.id == "max"
                and len(node.args) == 2
                and any(isinstance(a, ast.Constant) and a.value == 2 for a in node.args)
                and not (path.name == "parsing.py" and owners.get(id(node)) == "census_floor")
            ):
                copies += [f"{path.name}:{node.lineno}"]
    _kpi(record_property, "K-2B-25",
         {"inline_copies": len(copies), "census_floor_1": parsing.census_floor(1),
          "census_floor_11": parsing.census_floor(11)}, ", ".join(copies))


def _lone_counts(tmp_path: pathlib.Path, names: "tuple[str, ...]") -> "dict":
    """The named count of one, and any other count of one, on each named shape."""
    value = {}
    for name, (header, rows, flags, column, key) in S.lone_count_shapes().items():
        if name not in names:
            continue
        document, _twin, _exits = S.privacy_trip(
            tmp_path / name, header, rows, flags, generate=False, validate=False
        )
        block = next(b for b in document["columns"] if b["name"] == column)
        ones = [path for path in S.ones_in(block) if path != "/position"]
        mirrors = {f"/{key}"} | (
            {"/n_missing_withheld", "/missing_by_class/(withheld)"} if key == "n_missing" else set()
        ) | ({"/suppressed_levels"} if key == "suppressed_rows" else set())
        value[f"{name}_named_count"] = block.get(key)
        value[f"{name}_other_ones"] = len([p for p in ones if p not in mirrors])
    return value


def test_k_2b_28(record_property, tmp_path: pathlib.Path) -> None:
    """Two counts of one LEFT AS IS on 2026-09-18, and none new beside them.

    Free text's `n_numeric` and a pooled label's count of one: the owner
    asked, the answers were given, and neither was closed. They are not
    owner-accepted limits, so the entry is OPEN with its note. The pooled
    label's one row is the pool (`suppressed_rows` 1, `suppressed_levels`
    its mirror) since plan P4-D390 retired ruling 5's level pass, which
    printed it as `n_missing` 1.
    """
    _kpi(record_property, "K-2B-28", _lone_counts(tmp_path, ("free_text", "pooled_labels")))


def test_k_2b_48(record_property, tmp_path: pathlib.Path) -> None:
    """ACCEPTED LIMIT: a date column's `n_unparsed` of one, and none new beside it."""
    _kpi(record_property, "K-2B-48", _lone_counts(tmp_path, ("dates",)))


def test_k_2b_29(record_property, tmp_path: pathlib.Path) -> None:
    """ACCEPTED LIMIT: only an Excel autofilter publishes an ambiguous first row as names."""
    value = {}
    for with_filter in (False, True):
        folder = tmp_path / f"filter-{with_filter}"
        folder.mkdir()
        book = folder / "table.xlsx"
        book.write_bytes(S.autofilter_book(with_filter))
        S.quiet_cli(["profile", str(book), "--out-dir", str(folder), "--replace",
                     "--smallest-group", "5"])
        written = (folder / "table-profile.json").read_text("utf-8") + (
            folder / "table-profile.txt"
        ).read_text("utf-8")
        key = "with_autofilter" if with_filter else "without_autofilter"
        value[f"{key}_canaries_published"] = sum(
            1 for word in ("PERSON_CANARY", "PRIVATE_CANARY") if word in written
        )
    _kpi(record_property, "K-2B-29", value)


def test_k_2b_30(record_property, tmp_path: pathlib.Path) -> None:
    """Made-up identifiers coincide with real ones only at the chance rate."""
    rows = S.subject_rows()
    real = {row[0] for row in rows}
    whole = set(map(tuple, rows))
    value = {}
    for seed in ("4", "11"):
        _document, twin, _exits = S.privacy_trip(
            tmp_path / f"subj-{seed}", ["subject_id", "age"], rows,
            ["--identifier", "subject_id"], seed, validate=False,
        )
        value[f"coincident_ids_seed{seed}"] = sum(1 for row in twin[1:] if row[0] in real)
        value[f"whole_real_rows_seed{seed}"] = sum(1 for row in twin[1:] if tuple(row) in whole)
    _kpi(record_property, "K-2B-30", value)


_BOMB = r"""
import json, sys, time
import workbooks as w
from synthtwin import errors, reading, workbook
n = 1_048_576
rows = [(r, [w.cell(f"A{r}", "", "", 1)]) for r in range(1, n + 1)]
body = w.sheet(rows)
data = w.package([
    ("[Content_Types].xml", w._content_types(1, False, False, False)),
    ("_rels/.rels", w._root_rels()),
    ("xl/workbook.xml", w._workbook([("Data", "")])),
    ("xl/_rels/workbook.xml.rels", w._workbook_rels(1, False)),
    ("xl/styles.xml", w._styles()),
    ("xl/worksheets/sheet1.xml", body)])
open(sys.argv[1], "wb").write(data)
del rows, body, data
started = time.perf_counter()
message = ""
try:
    reading.read_table(sys.argv[1])
except errors.ProfileError as refusal:
    message = str(refusal)
seconds = time.perf_counter() - started
# WHICH CAP REFUSED IT, from the cap's own sentence: the refusal must be
# the one `workbook.MAXIMUM_CELLS` raises, word for word, with only the
# path of the file between its two halves. A refusal by some other cap,
# or a message reworded, is not this measurement.
mark = "\x00PATH\x00"
head, tail = errors.workbook_holds_too_many_cells(mark, workbook.MAXIMUM_CELLS).split(mark)
found = {"refused": bool(message),
         "refused_by_the_cell_cap": bool(
             message.startswith(head) and message.endswith(tail)
             and len(message) > len(head) + len(tail)),
         "seconds": seconds, "message": message[:200]}
try:
    import resource
except ImportError:
    # Windows has no resource module, so peak memory is not read there.
    # It is a number of the reference machine's anyway (kpi_rules.MACHINE_KINDS).
    pass
else:
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    found["peak_mb"] = peak / 1e6 if sys.platform == "darwin" else peak / 1e3
print(json.dumps(found))
"""


def test_k_2b_38(record_property, tmp_path: pathlib.Path) -> None:
    """A million-cell zip bomb is refused BY ITS CAP, and its peak memory is recorded.

    WHAT THE ORDINARY SUITE JUDGES HERE, and what it stopped judging.
    This test judged `peak_mb` against 600 everywhere, and the first CI
    run failed every test cell on `peak_mb=703 vs at_most 600` -- 539 MB
    on the reference machine, 703 on a runner, with no change in the
    code. Peak memory is the machine's number as much as the code's, as
    an absolute TIME is: it moves with the platform, the Python and the
    allocator. This entry's own rule already said so of its seconds and
    recorded them rather than judging them, and peak memory is now the
    same kind of number (`kpi_rules.MACHINE_KINDS`, `peak_memory_below`):
    RECORDED everywhere, and JUDGED only where the ledger judges a
    seconds rule -- on the quiet reference machine, by this test and by
    `tools/measurements/kpi_run.py` alike. Off it, a run that needed a
    gigabyte reads held here; the reference machine is where that is
    caught, and nowhere else.

    What is judged EVERYWHERE is the property of the CODE: that the
    hostile workbook is refused, and refused by the cap it reaches,
    proved with the refusal's own evidence -- the message must be the
    sentence `errors.workbook_holds_too_many_cells` builds from
    `workbook.MAXIMUM_CELLS`, word for word, with only the file's path
    between its halves. Refusing for some other reason, refusing with
    another cap's words, or reading the whole million cells and refusing
    afterwards are each red here on every platform, which the bound on
    memory never told apart anyway.

    MUTATIONS, measured on this tree, each turning `refused_by_the_cell_cap`
    false while `refused` stays true:

    * `workbook.MAXIMUM_ROWS = 100`, so the ROW cap fires first: refused
      in 0.01 s with "has a sheet reaching past row 100";
    * `workbook.MAXIMUM_CELLS = 99_000_000`, the cap withdrawn: the walk
      reads the whole million cells, peak memory goes from 539 MB to
      627 -- past the 600 the suite used to judge on this machine and
      well inside it on a bigger one -- and the file is refused four
      sentences later, for holding no cells at all.

    Windows lacks the `resource` module, so it records no `peak_mb`; it
    is never the reference machine, so nothing is lost. The test runs
    there now instead of skipping, because the refusal is what it judges.
    """
    environment = dict(os.environ)
    environment["PYTHONPATH"] = os.pathsep.join(
        [str(REPO / "src"), str(REPO / "tests")] + [environment.get("PYTHONPATH", "")]
    )
    done = subprocess.run(
        [sys.executable, "-c", _BOMB, str(tmp_path / "bomb.xlsx")],
        capture_output=True, text=True, env=environment, cwd=str(tmp_path), check=False,
    )
    assert done.returncode == 0, done.stderr[-2000:]
    found = json.loads(done.stdout.strip().splitlines()[-1])
    value = {
        "refused": found["refused"],
        "refused_by_the_cell_cap": found["refused_by_the_cell_cap"],
        "seconds": round(found["seconds"], 2),
    }
    if "peak_mb" in found:
        value["peak_mb"] = round(found["peak_mb"])
    _kpi(record_property, "K-2B-38", value, found["message"])


def test_k_2b_40(record_property, eight: "list[dict]") -> None:
    """Real tables pass their own description, and their twins do too, at floors 1 and 11."""
    value: "dict[str, int]" = {}
    failed = []
    for run in eight:
        for side in ("real", "twin"):
            key = f"{side}_pass_f{run['floor']}"
            value[key] = value.get(key, 0) + (run[f"validate_{side}"] == 0)
            if run[f"validate_{side}"] != 0:
                failed += [f"{_tag(run)} {side} exit {run[f'validate_{side}']}"]
    _kpi(record_property, "K-2B-40", value, "; ".join(failed))


def test_k_2b_45(record_property, eight: "list[dict]") -> None:
    """ACCEPTED LIMIT: whole real rows through a made-up identifier that meets a real one (owner, 2026-09-21)."""
    value = {}
    for run in eight:
        identifier = run["family_spec"]["identifier"]
        if run["kind"] == "csv" and identifier:
            real = S.csv_rows(run["path"])
            twin = S.csv_rows(run["twin"])
            place = real[0].index(identifier)
            whole, near = S.row_copies(real, twin, place)
            ids = {row[place] for row in real[1:]}
            value[f"{_tag(run)}_whole"] = whole
            value[f"{_tag(run)}_ignoring_identifier"] = near
            value[f"{_tag(run)}_coincident_ids"] = sum(1 for row in twin[1:] if row[place] in ids)
    _kpi(record_property, "K-2B-45", value)


def test_k_2b_46(
    record_property, every_role: "dict", every_role_twins: "dict", eight: "list[dict]"
) -> None:
    """Code runs unchanged: pandas gives every twin column the dtype it gives the real one.

    HALF OF THIS NEEDS NO SECOND READER AND MUST NEVER BE SKIPPED.
    `every_role_columns_mismatched` is `pandas.read_csv` over the
    every-role table at two floors and three seeds: no workbook, no
    openpyxl, and it carries the owner's first-stated goal. The review
    of 2026-09-21 found the cross-check ask sitting INSIDE the
    eight-shapes loop, which yields `csv, xlsx` per family: without
    openpyxl the skip fired on the second run, the CSV key was computed
    and thrown away, seven of the eight delimited comparisons never
    happened and `_kpi` -- the only assertion here -- was never
    reached. A one-line dtype regression injected into the CSV half was
    RED with openpyxl and a green SKIP without it, under a message
    saying everything synthtwin does had already run.

    So the reader is asked for with `present()`, which never skips; the
    delimited runs are taken FIRST; the CSV key is measured, recorded
    and judged either way; and where the workbook half could not be
    measured this case says which part that was instead of handing back
    a whole verdict on half the evidence.
    """
    import pandas

    mismatched: "set[str]" = set()
    for floor in (1, 11):
        real = pandas.read_csv(every_role[floor].table)
        for seed in (S.GOLDEN_SEED, 1, 2):
            twin = pandas.read_csv(io.StringIO(every_role_twins[(floor, seed)]))
            if list(twin.columns) != list(real.columns):
                mismatched |= {f"columns ({list(real.columns)} vs {list(twin.columns)})"}
                continue
            mismatched |= {
                f"{name} ({real[name].dtype} vs {twin[name].dtype})"
                for name in real.columns
                if str(real[name].dtype) != str(twin[name].dtype)
            }
    # DELIMITED FIRST ("csv" sorts before "xlsx"), so a missing reader
    # costs only the runs that need it.
    a_reader = crosscheck.present()
    files = []
    delimited = 0
    for run in sorted(eight, key=lambda run: run["kind"]):
        spec = run["family_spec"]
        if run["kind"] == "xlsx":
            if not a_reader:
                continue
            real = crosscheck.read_excel_present(run["path"])
            twin = crosscheck.read_excel_present(run["twin"])
        else:
            delimited += 1
            real = pandas.read_csv(run["path"], sep=spec["mark"], encoding="utf-8-sig")
            twin = pandas.read_csv(run["twin"], sep=spec["mark"], encoding="utf-8-sig")
        differ = [
            name for name in real.columns
            if name not in twin or str(real[name].dtype) != str(twin[name].dtype)
        ]
        if differ or list(real.columns) != list(twin.columns):
            files += [f"{_tag(run)}: {differ}"]
    measured = {"every_role_columns_mismatched": len({m.split(" ")[0] for m in mismatched})}
    if a_reader:
        measured["eight_shape_files_mismatched"] = len(files)
    _kpi(record_property, "K-2B-46", measured,
         "; ".join(sorted(mismatched) + files), partial=not a_reader)
    if not a_reader:
        # The delimited runs DID happen, and a mismatch among them is a
        # regression whether or not the workbook half could be measured.
        assert not files, files
        crosscheck.part_not_measured(
            "the WORKBOOK runs of the eight realistic shapes, which pandas opens "
            "through openpyxl (the key `eight_shape_files_mismatched`). The "
            "every-role CSV columns at two floors and three seeds, and the "
            f"{delimited} delimited runs of the eight shapes, were measured, "
            "recorded and judged above."
        )


# -- Stage 3 (landing 3.2: the population floor and the person rule) --------

# THE TWO SUBJECT TABLES, DERIVED FROM THE RULES THEY HAVE TO CLEAR
# rather than stated (repair of landing 3.2; the same derivation is in
# tests/test_p4d341_population_floor.py, which owns the pinned nodes).
_VISIT_ROWS = 500
# A REGISTER: more subjects than a set of categories may hold in this
# many rows, so `subject_id` does not read as `categorical` and route
# one of the person rule is what reaches it; and clear of the
# population floor by one smallest group, so the same table is
# described rather than refused once the answer moves the count into
# people. Moving either constant moves this number with it.
_SUBJECTS = max(
    parsing.POPULATION_FLOOR + parsing.DEFAULT_SMALL_CELL_FLOOR,
    taxonomy.categories_ceiling(_VISIT_ROWS, taxonomy.Settings()) + 1,
)
# A SET OF CATEGORIES: the plan's own cited case (P4-D340, "a table of
# 12 subjects over 1,196 rows"), kept at the numbers the plan cites.
# What it has to keep is the property, not the numbers: FEWER subjects
# than the ceiling allows, so the column publishes every identifier,
# and every subject on at least `asking.PERSON_ROWS_PER_VALUE` rows.
_FEW_ROWS = 1196
_FEW_SUBJECTS = 12


def test_k_s3_01(record_property, tmp_path: pathlib.Path) -> None:
    """The population floor over a battery of sizes and person shapes.

    Every case runs through `cli.main`, so what is measured is the
    shipped command and not a function beside it. Three counts come
    back -- how many of the battery were REFUSED, how many ran with the
    NOTICE and how many ran SILENT -- and a fourth that is the whole
    point of the first: how many refused runs left a file behind.
    """
    bands = {"refused": 0, "noticed": 0, "silent": 0}
    wrote_after_refusing = 0
    for name, rows, subjects, declared in S.POPULATION_BATTERY:
        folder = tmp_path / name.replace(" ", "_")
        folder.mkdir(parents=True)
        table = fixtures.write(
            folder, "real.csv", S.visits_table(rows, subjects)
        )
        flags = ["--identifier", "subject_id"] if declared else []
        code = S.quiet_cli(["profile", f"{table}"] + flags)
        left = sorted(one.name for one in folder.iterdir())
        if code != 0:
            bands["refused"] += 1
            if left != ["real.csv"]:
                wrote_after_refusing += 1
            continue
        document = json.loads(
            (folder / "real-profile.json").read_text(encoding="utf-8")
        )
        said = [
            note for note in document["publication_notes"]
            if note["column"] == ""
        ]
        bands["noticed" if said else "silent"] += 1
    _kpi(
        record_property,
        "K-S3-01",
        {
            "cases": len(S.POPULATION_BATTERY),
            "refused": bands["refused"],
            "noticed": bands["noticed"],
            "silent": bands["silent"],
            "files_written_after_a_refusal": wrote_after_refusing,
        },
        ", ".join(f"{k}={v}" for k, v in sorted(bands.items())),
    )


def test_k_s3_02(record_property, tmp_path: pathlib.Path) -> None:
    """The person question's false positives on the realistic shapes.

    Every column of the four realistic families and of the every-role
    table is offered to the rule, with the declarations those families
    ship and with every declaration removed. NONE of them names people,
    so every column asked about is a false positive. The same rule is
    then run on TWO repeated-measures tables whose `subject_id` DOES
    name people -- `_VISIT_ROWS` visits over `_SUBJECTS` subjects,
    which reads as a register, and 1,196 visits over 12 subjects, which
    reads as a set of categories and publishes every subject's
    identifier -- so a rule that asks about nothing at all is not
    mistaken for a rule that asks about the right thing, and the case
    the plan cites as its reason for existing is one of the two.

    AND FOUR LABEL SHAPES THAT ARE IN NEITHER FAMILY
    (`kpi_shapes.PERSON_QUESTION_NEGATIVES`, added by the repair of
    landing 3.2). The rule's own docstring named `ward` as a column it
    kept out while a 60-ward column over 500 rows cleared it, which is
    what a battery missing a shape lets stand. The four are here so the
    count of false positives is measured over the shapes the rule does
    mis-fire on, and the ledger holds that count where it can be seen.
    """
    from synthtwin import asking, profile as profile_module, reading

    settings = taxonomy.Settings()

    def asked(folder: pathlib.Path, text: str, declared: "list[str]") -> "list[str]":
        folder.mkdir(parents=True, exist_ok=True)
        table = fixtures.write(folder, "real.csv", text)
        read = reading.read_table(
            f"{table}", "auto", small_cell_floor=settings.small_cell_floor
        )
        # THE COMMAND'S OWN SETTINGS, `person_columns` INCLUDED (review
        # of stage 3, floor item 4). What settles this question is
        # that the population is counted in PEOPLE, which is the
        # declared identifiers that REPEAT and not the fact of a
        # declaration: an identifier different on every row names a ROW.
        carried = dataclasses.replace(
            settings,
            person_columns=taxonomy.repeating_identifiers(
                read.column_names,
                read.columns,
                list(declared),
                settings,
                taxonomy.Declarations(identifiers=tuple(declared)),
            ),
        )
        document = profile_module.build_document(read, carried, list(declared))
        raised = asking.questions_for(
            document, read.columns, carried, list(declared)
        )
        person = asking.person_questions(
            document, read.columns, carried, list(declared), raised
        )
        return [one.name for one in person]

    columns = 0
    false_positives: "list[str]" = []
    place = 0
    for family in S.eight_shape_tables():
        text = S.delimited_text(family["names"], family["rows"])
        columns += len(family["names"])
        for declared in ([family["identifier"]] if family["identifier"] else [], []):
            place += 1
            for name in asked(tmp_path / f"fam{place}", text, declared):
                false_positives += [f"{family['family']}:{name}"]
    every = fixtures.every_role_table()
    columns += len(every.splitlines()[0].split(","))
    for name in asked(tmp_path / "every_role", every, []):
        false_positives += [f"every_role:{name}"]
    for tag, label, different, rows in S.PERSON_QUESTION_NEGATIVES:
        place += 1
        columns += 2
        text = S.label_table(label, different, rows)
        for name in asked(tmp_path / f"neg{place}", text, []):
            false_positives += [f"{tag}:{name}"]
    found = asked(tmp_path / "visits", S.visits_table(_VISIT_ROWS, _SUBJECTS), [])
    # THE CASE THE PLAN CITES, which route one could never reach: the
    # subject count is UNDER the categorical ceiling for this many
    # rows, so `subject_id` reads as a set of categories and publishes
    # all twelve identifiers beside their visit counts.
    categorical = asked(
        tmp_path / "few", S.visits_table(_FEW_ROWS, _FEW_SUBJECTS), []
    )
    _kpi(
        record_property,
        "K-S3-02",
        {
            "columns_measured": columns,
            "false_positives": len(false_positives),
            "subject_column_asked_about": len(found),
            "categorical_subject_column_asked_about": len(categorical),
        },
        ", ".join(sorted(set(false_positives))) or "none",
    )


# -- Stage 6 (a baseline measured now) --------------------------------------


def test_k_s6_01(record_property, tmp_path: pathlib.Path) -> None:
    """Statistics across columns at the owner's table floor: what the chain's twin carries and loses.

    K-S6-01's table (`kpi_shapes.association_table`'s recipe, table draw 5)
    at 20,000 rows, described with the chain's switch under the fixed test
    key and generated behind it at seed 4 (method G16, lane CHb, plan
    P4-D435): the rank correlation of age and sbp and the old-young
    death-rate difference, against the real table's. The 1,000-row reading
    of caf3079 (today's twin, 0.027 against 0.747) lies below the table
    floor and is named in the entry's evidence.
    """
    import pandas

    from synthtwin import chain, reading as reader

    draw = random.Random(5)
    lines = ["age,sbp,group,died"]
    for _ in range(20000):
        age = draw.gauss(55, 12)
        sbp = 100 + 0.8 * age + draw.gauss(0, 8)
        group = draw.choice("FM")
        died = "yes" if draw.random() < (0.6 if age > 65 else 0.1) else "no"
        lines += [f"{age:.0f},{sbp:.0f},{group},{died}"]
    path = tmp_path / "association.csv"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    settings = taxonomy.Settings(small_cell_floor=11)
    table = reader.read_table(str(path), small_cell_floor=11)
    document = profile.build_document(table, settings, [], [], [])
    chained = chain.describe(table, document, settings, chain.ChainSwitch("association", bytes(range(32)), rows_per_person=chain.ROWS_UNASKED))
    assert chained.statistical is not None, chained.notes
    written = dict(document)
    # Through `chain.with_rules`, as every writer of a switched description (plan P4-D464).
    written = chain.with_rules(written, chain.Chained(chained.statistical, (), {}, (), (), ""))
    switched = fixtures.write_profile(tmp_path, "association-switched.json", written)
    loaded = contract.load_profile(str(switched), chain=True)
    twin = generation.generate_held(loaded, 4)
    frames = {
        "real": pandas.read_csv(path),
        "twin": pandas.read_csv(io.StringIO("".join(rendering.twin_csv_pieces(twin)))),
    }
    measured = {}
    for side, frame in frames.items():
        old = frame.age > 65
        measured[side] = (
            float(frame.age.rank().corr(frame.sbp.rank())),
            float((frame.died[old] == "yes").mean() - (frame.died[~old] == "yes").mean()),
        )
    _kpi(record_property, "K-S6-01",
         {"rank_correlation_gap": round(abs(measured["twin"][0] - measured["real"][0]), 3),
          "death_rate_gap_lost": round(abs(measured["twin"][1] - measured["real"][1]), 3),
          "real_rank_correlation": round(measured["real"][0], 3),
          "twin_rank_correlation": round(measured["twin"][0], 3)})


# -- The broad between-columns program: the analyst battery (plan P4-D398) --


@pytest.fixture(scope="module")
def analyst_fast(tmp_path_factory: pytest.TempPathFactory) -> "dict":
    """The analyst battery's fast part, run once for its thirteen KPIs.

    ST1 and ST2 at 5,000 rows, table seed 1, twin seed 0: today's twin
    made by the product's own path, beside the fresh replicate and the
    shuffled twin, every table read with `pandas.read_csv`
    (`tests/analyst_battery.py`). The slow part is
    `tools/measurements/kpi_analyst_battery.py`.
    """
    import analyst_battery

    return analyst_battery.fast_run(tmp_path_factory.mktemp("analyst-battery"))


def _analyst(record_property, analyst_fast: "dict", entry_id: str) -> None:
    """Record and judge one battery KPI; its `_detail` goes to the record's detail."""
    import analyst_battery

    value = dict(analyst_fast["values"][entry_id])
    detail = str(value.pop("_detail", ""))
    _kpi(record_property, entry_id, analyst_battery.finite(value), detail)


def test_k_bc_01(record_property, analyst_fast: "dict") -> None:
    """Replication parity, family by family: today's twin, the fresh replicate and the shuffled twin."""
    _analyst(record_property, analyst_fast, "K-BC-01")


def test_k_bc_02(record_property, analyst_fast: "dict") -> None:
    """Every seeded truth recovered inside its yardstick, or named as not carried."""
    _analyst(record_property, analyst_fast, "K-BC-02")


def test_k_bc_03(record_property, analyst_fast: "dict") -> None:
    """Significance decisions kept, and significance invented, against the replicate."""
    _analyst(record_property, analyst_fast, "K-BC-03")


def test_k_bc_04(record_property, analyst_fast: "dict") -> None:
    """A model trained on a twin of half the table, tested on the other half."""
    _analyst(record_property, analyst_fast, "K-BC-04")


def test_k_bc_05(record_property, analyst_fast: "dict") -> None:
    """The broad discriminator: real rows told from twin rows, over the replicate's ratio."""
    _analyst(record_property, analyst_fast, "K-BC-05")


def test_k_bc_06(record_property, analyst_fast: "dict") -> None:
    """Several rows per subject: the ICC, the mixed model's fixed effects, rows per subject."""
    _analyst(record_property, analyst_fast, "K-BC-06")


def test_k_bc_07(record_property, analyst_fast: "dict") -> None:
    """Time to event: Cox, Kaplan-Meier medians and censored shares inside their yardsticks."""
    _analyst(record_property, analyst_fast, "K-BC-07")


def test_k_bc_08(record_property, analyst_fast: "dict") -> None:
    """Missing cells: who is missing, the models of it, and dropout, inside their yardsticks."""
    _analyst(record_property, analyst_fast, "K-BC-08")


def test_k_bc_09(record_property, analyst_fast: "dict") -> None:
    """The seeded curves and thresholds on their fixed grids."""
    _analyst(record_property, analyst_fast, "K-BC-09")


def test_k_bc_10(record_property, analyst_fast: "dict") -> None:
    """Analyses that stop on today's twin and not on the real table."""
    _analyst(record_property, analyst_fast, "K-BC-10")


def test_k_bc_11(record_property, analyst_fast: "dict") -> None:
    """The twin's report, one line per analysis family: no such line exists today."""
    _analyst(record_property, analyst_fast, "K-BC-11")


def test_k_bc_13(record_property, analyst_fast: "dict") -> None:
    """The harness itself: the fast part's seconds and its controls behaving as controls."""
    import analyst_battery

    _kpi(record_property, "K-BC-13", {
        "fast_part_seconds": round(analyst_fast["seconds"], 1),
        "controls_failing": len(analyst_battery.controls_failing(analyst_fast["values"])),
    }, "controls failing in the fast part: "
       + (", ".join(analyst_battery.controls_failing(analyst_fast["values"])) or "none"))


# -- Stage 3 landing 3.5 ----------------------------------------------------


_STRUCTURAL_COUNTS = (
    ("profile_version",),
    ("n_columns",),
    ("columns", "[]", "position"),
    ("columns", "[]", "n_parts"),
    ("columns", "[]", "level_ceiling"),
    ("source", "dialect", "row_order", "column"),
    ("source", "dialect", "written_names", "[]", "position"),
)


def _count_leaves(node: object, path: "tuple[str, ...]" = ()):
    """Every leaf the publication rules call a `count`, with its path."""
    rules = profile.PUBLICATION_RULES
    if path not in rules:
        return
    kind = rules[path]
    if kind == profile._MAYBE_OBJECT:
        if node is None:
            return
        kind = profile._OBJECT
    if kind == profile._OBJECT:
        free = path + (profile._ANY_KEY,)
        for name in sorted(node):
            yield from _count_leaves(
                node[name], free if free in rules else path + (name,)
            )
        return
    if kind == profile._ARRAY:
        for item in node:
            yield from _count_leaves(item, path + (profile._EACH,))
        return
    if kind == profile._COUNT:
        yield (path, node)


def test_k_s3_12(record_property, tmp_path: pathlib.Path) -> None:
    """P4-D332: the counts of one to ten this tool still publishes, held at a ceiling.

    The orchestrator's call of 2026-09-22, reversible and to be put to
    the owner: the odd-kind counts, the sign counts and the pair counts
    stay published, because flooring them broke goal 1 in 7 of 7 probed
    shapes and the count still reached the reader through `n_missing`.
    This entry is what stops that widening unseen -- it counts every
    unfloored count leaf below the census line over the 46 seeded
    shapes of the stage-3 battery, and it may not rise.

    Beside it, the landing's own claim, ASKED BOTH WAYS. A floored
    sentence argument -- one of the thirteen positions no key of the
    block covers -- may not stand below the line, and it may not stand
    so close to the population its binding names that the reader takes
    the remainder off by subtraction. THE SECOND NUMBER IS WHY THE
    BATTERY GREW THREE SHAPES: the forty-three plant one to ten cells
    OF the counted kind and never one to ten of the kind the count
    does not count, so this walk reported nought over them while a
    sixty-row affixed column reached the exposure in one call. Both
    numbers are nought and stay nought.
    """
    import stage3_battery
    import test_p4d334_sentence_arguments as bound

    line = parsing.census_floor(11)
    below = 0
    unbound = 0
    complements = 0
    for name in sorted(stage3_battery.SHAPES):
        document = stage3_battery.described(tmp_path, name, 11)
        for path, value in _count_leaves(document):
            if path[:1] == ("settings",) or path in _STRUCTURAL_COUNTS:
                continue
            if isinstance(value, int) and not isinstance(value, bool):
                if 0 < value < line:
                    below = below + 1
        for _where, note, block in bound._sentences(document):
            for form, place, argument in bound._positions(
                note.form, note.arguments, line
            ):
                binding = taxonomy.argument_binding(form, place)
                if binding[:1] != (taxonomy.BIND_FLOORED,):
                    continue
                if isinstance(argument, tuple):
                    continue
                if 0 < argument < line:
                    unbound = unbound + 1
                # THE COMPLEMENT IS MEASURED AGAINST `n_present`
                # WHETHER OR NOT THE BINDING NAMES IT. The rule holds
                # the four positions whose remainder no key publishes;
                # this number asks the question of all thirteen, so a
                # fourteenth arriving unbound is seen here rather than
                # only where somebody already suspected it.
                total = bound._key(block, "n_present")
                if total is not None and 0 < total - argument < line:
                    complements = complements + 1
    _kpi(
        record_property,
        "K-S3-12",
        {
            "count_leaves_1_to_10": below,
            "floored_sentence_arguments_1_to_10": unbound,
            "floored_sentence_complements_1_to_10": complements,
        },
    )


def test_k_s3_14(record_property, tmp_path: pathlib.Path) -> None:
    """P4-D348: the disclosure floor counts ROWS, so a value can be one person's.

    THE OWNER'S ACCEPTED LIMIT OF 2026-09-23, measured rather than
    argued. On a repeated-measures table a value held by twelve visits
    of ONE patient clears a floor of eleven and is published with its
    count. Two numbers come back: how many published VALUES fewer than
    eleven of the table's PEOPLE hold, and how many of those have their
    ROWS at the floor -- which is the class the ruling is about, the
    rest being ordinary ladder rungs a handful of rows hold either way.

    The people are recomputed from the table the description was built
    from, because no key of the description publishes them: that is the
    same rule the population floor's own note follows (contract NF59).
    """
    import test_stage3_gate as gate

    below, limited, shapes = gate.people_limit(tmp_path)
    _kpi(
        record_property,
        "K-S3-14",
        {
            "values_fewer_people_hold_than_the_floor": below,
            "and_whose_rows_reach_the_floor": limited,
            "shapes": shapes,
        },
    )


def test_k_s3_15(record_property, tmp_path: pathlib.Path) -> None:
    """P4-D349: what the withheld tail pair costs the twin, measured.

    A tail whose published rows and two distances -- read with the
    column's own "every value different" remark, its grid and the
    space's edges -- leave ONE multiset of distances publishes neither
    distance now, because that pair gave every one of its outer cells
    back exactly. Three numbers come back: how many tail SIDES publish
    neither distance over the fix pass's own shapes, how many checkable
    obligations their twins MISS at seeds 0 and 4 together, and how many
    shapes were measured.

    The second is nought since plan P4-D353: a pair whose withholding
    would leave the column's own G12.3 window of its mean or spread short
    of the published value is published, and a published pair costs the
    twin no other obligation. The first may not fall, so the second cannot
    be bought by publishing pairs the rule does not need.
    """
    import test_stage3_gate as gate

    sides, missing, shapes = gate.withheld_cost(tmp_path)
    _kpi(
        record_property,
        "K-S3-15",
        {
            "sides_publishing_neither_distance": sides,
            "obligations_their_twins_miss": missing,
            "shapes": shapes,
        },
    )


def test_k_s3_19(record_property, tmp_path: pathlib.Path) -> None:
    """P4-D353 part 2: where withholding both pairs costs nothing, one withheld tail withholds the other's pair.

    Over the three columns on which the cross-side rule stands, how many
    published descriptions withhold BOTH pairs. Before the landing each
    published the open pair beside the withheld one, and on the first
    `complement_reader.by_subtraction` named the twelve high values; that
    reader reads nothing of a block withholding both pairs, so no count of
    values is kept here. And what the rule costs the checker: over the
    four files of `CHECKER_BOUND_FILES`, the P4-D349 bounds on a heaped end
    left WITHHELD because the file's own pair went with its other tail,
    and the ones still MISSED.
    """
    import complement_reader as columns
    import test_p4d349_tail_reconstruction as bounds
    import test_stage3_gate as gate
    from synthtwin import validation

    heap = dict(gate.RECONSTRUCTIONS)["heap_then_one_far"]
    cases = (
        ("rung_chained_s4", columns.rung_chained(102, 11, 4)[1], 11),
        ("heap_then_one_far", heap, 11),
        ("whole_uniform_distinct_1500", columns.ordinary("whole_uniform_distinct", 1500), 20),
    )
    standing = 0
    for name, cells, floor in cases:
        block = S.describe(
            tmp_path / name, name, "value\n" + "\n".join(cells) + "\n", floor
        ).document["columns"][0]
        tails = block["tails"]
        if tails["low"]["mean_distance"] is None and tails["high"]["mean_distance"] is None:
            standing += 1
    verdicts = bounds.checker_bound_verdicts(tmp_path / "checker")
    _kpi(
        record_property,
        "K-S3-19",
        {
            "closures_standing": standing,
            "checker_bounds_withheld": len([one for one in verdicts if one == validation.WITHHELD]),
            "checker_bounds_missed": len([one for one in verdicts if one == validation.MISSED]),
        },
    )


def test_k_s3_23(record_property, tmp_path: pathlib.Path) -> None:
    """P4-D353 part 2's exemption: a tail that LISTS its values keeps its pair beside a withheld one.

    Over the six seeded scales of `complement_reader.LISTED_SCALES` at
    floors 11, 20 and 36, three numbers come back: the withheld tail values
    `complement_reader.beside_a_list` names by subtraction from the
    column's exact mean and spread beside a listed tail, the column-floors
    on which it gives up, and how many column-floors were read.
    """
    import complement_reader as columns

    rebuilt = 0
    given_up = 0
    shapes = 0
    for name in columns.LISTED_SCALES:
        cells = columns.listed_scale(name)
        ordered = sorted(int(cell) for cell in cells)
        for floor in (11, 20, 36):
            block = S.describe(
                tmp_path / f"{name}-{floor}", name, "value\n" + "\n".join(cells) + "\n", floor
            ).document["columns"][0]
            read = columns.beside_a_list(block, ordered)
            rebuilt += read["values_rebuilt"]
            if read["complement"] not in ("n/a", "open", "closed-by-ambiguity"):
                given_up += 1
            shapes += 1
    _kpi(
        record_property,
        "K-S3-23",
        {
            "values_beside_a_list": rebuilt,
            "columns_the_reader_gives_up_on": given_up,
            "shapes": shapes,
        },
    )


def test_k_s3_24(record_property, tmp_path: pathlib.Path) -> None:
    """P4-D353, the owner's answer 8: what the WHOLE description gives back with no tail pair.

    Over the gate's eight reconstruction attacks and skeptic A2's five
    columns at floors 11, 20, 36 and 50, four numbers come back from
    `complement_reader.whole_description`: the values it gives back
    exactly, the column-floors it rebuilds whole, those whose one-row
    maximum it names, and how many column-floors were read.
    """
    import complement_reader as columns
    import test_stage3_gate as gate

    rebuilt = 0
    whole = 0
    maxima = 0
    shapes = 0
    for name, cells in list(gate.RECONSTRUCTIONS) + list(columns.WHOLE_DESCRIPTION_FAMILY):
        numbers: "list[int]" = []
        for cell in cells:
            if cell.lstrip("-").isdigit():
                numbers += [int(cell)]
        for floor in (11, 20, 36, 50):
            block = S.describe(
                tmp_path / f"{name}-{floor}", name, "value\n" + "\n".join(cells) + "\n", floor
            ).document["columns"][0]
            read = columns.whole_description(block, sorted(numbers))
            rebuilt += read["values_rebuilt"]
            whole += 1 if read["read"] == "whole" else 0
            maxima += 1 if read["maximum_named"] else 0
            shapes += 1
    _kpi(
        record_property,
        "K-S3-24",
        {
            "values_rebuilt": rebuilt,
            "columns_rebuilt_whole": whole,
            "maxima_named": maxima,
            "shapes": shapes,
        },
    )


def test_k_s3_16(record_property, tmp_path: pathlib.Path) -> None:
    """P4-D352: a census of marks that is only a pool is written, named and checked.

    Over the eight seeded shapes of tests/test_pool_alone_marks.py at
    seeds 0 to 4, four numbers come back: the twins whose own description
    does not publish the pool and whose report names no difference; the
    bare copies of twins holding the pool's count that validation does not
    call MISSED; the real files MISSED; and how many twins were built.
    Before the landing every twin was bare and nothing was named.
    """
    import test_pool_alone_marks as gate

    unnamed, bare_not_missed, real_missed, twins = gate.battery(tmp_path)
    _kpi(
        record_property,
        "K-S3-16",
        {
            "unnamed": unnamed,
            "bare_not_missed": bare_not_missed,
            "real_missed": real_missed,
            "twins": twins,
        },
    )


def test_k_s3_25(record_property, tmp_path: pathlib.Path) -> None:
    """P4-D353 part 2, skeptic A1's item 2: every withheld tail side's pages say the reason true of it.

    Over the gate's four numeric reconstruction attacks and its four cost
    shapes, skeptic A2's five columns and the review's three -- 0 to 299
    beside 101 scattered values, 1,500 all-different values, eleven cells
    near -1.7e308 beside 89 near 1.68e308 -- at floors 11, 20 and 36: the
    tail sides publishing neither distance and no values, and among them
    the sides whose remark, summary line or quality-report sentence says a
    reason other than the back-solve's own verdict, the cross-side rule or
    binary64 (`test_p4d353_cost_rule.misstated`).
    """
    import complement_reader as columns
    import test_p4d353_cost_rule as causes
    import test_stage3_gate as gate

    shapes = [one for one in gate.RECONSTRUCTIONS if one[1][0].replace(".", "").isdigit()]
    shapes += list(gate.COST_SHAPES) + list(columns.WHOLE_DESCRIPTION_FAMILY)
    shapes += [
        ("run_then_scatter", causes.run_then_scatter()),
        ("uniform_distinct_1500", causes.uniform_distinct_1500()),
        ("far_apart_100", causes.far_apart_100()),
    ]
    withheld = 0
    wrong = 0
    read = 0
    for name, cells in shapes:
        for floor in (11, 20, 36):
            _block, sides = causes.withheld_sides(tmp_path / f"{name}-{floor}", name, list(cells), floor)
            withheld += len(sides)
            wrong += len(causes.misstated(sides))
            read += 1
    _kpi(
        record_property,
        "K-S3-25",
        {"misstated_sides": wrong, "withheld_sides": withheld, "shapes": read},
    )


def test_k_s3_34(record_property) -> None:
    """P4-D359, the owner's accepted limit of 2026-09-30: a withheld census may say a half holds 1 to 10 rows.

    The critic's eight tables (`test_stage3b_weekday_review.weekend_moved`):
    weekends of 1, 5, 9, 10, 11, 12, 13 and 14 rows beside the same
    stage-3 facts. No menu grouping publishes a weekend of one to ten, so
    those four are withheld whatever the band, and a reader told
    "withheld" reads that the weekend holds 1 to 10 -- a range. Four numbers:
    the tables asked, how many differ in any fact but the census, how
    many are withheld, and how many descriptions the withheld ones get
    less one. Held as a ceiling: more withheld, or two told apart, is the
    limit widened.
    """
    import test_stage3b_weekday_review as review

    first = ""
    differing = withheld = 0
    told: "set[str]" = set()
    for whole, single in review.WEEKEND_MOVES:
        cells = review.weekend_moved(whole, single)
        facts = taxonomy.profile_column("visit", 1, cells, len(cells), taxonomy.Settings(), calendar_census=False)
        stage3 = repr(dataclasses.asdict(facts))
        first = first or stage3
        differing += stage3 != first
        described = taxonomy.profile_column("visit", 1, cells, len(cells), taxonomy.Settings())
        if not described.details["weekday_census"]:
            withheld += 1
            told |= {repr(dataclasses.asdict(described))}
    _kpi(
        record_property,
        "K-S3-34",
        {
            "tables": len(review.WEEKEND_MOVES),
            "stage3_differing": differing,
            "withheld": withheld,
            "told_apart": max(0, len(told) - 1),
        },
    )


def test_k_s3_55(record_property, tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """P4-D380: a column nothing reads is split once per different text.

    1,000 Oracle-style timestamps, every one different, through
    `synthtwin profile`, where the census reads the column and the
    description takes its kept reading over. Before the landing four
    readings asked `taxonomy.affixed_split` of every present cell in each
    of the four passes: sixteen splits a cell, 16,000 here. The seconds
    of an unread 10,000-row column are the driver's.
    """
    import test_stage3b_full_precision as gate

    cells = gate.oracle_timestamps(1000, 7)
    calls = {"split": 0}
    split = taxonomy.affixed_split

    def counted(text: str, decimal_comma: bool = False) -> "tuple[str, str, str] | None":
        calls["split"] += 1
        return split(text, decimal_comma)

    monkeypatch.setattr(taxonomy, "affixed_split", counted)
    code, said = gate._profile(gate._table(tmp_path / "in", "stamps", cells), tmp_path / "out")
    assert code == 0, said
    _kpi(
        record_property,
        "K-S3-55",
        {"different_texts": len(set(cells)), "split_calls": calls["split"]},
    )


def test_k_s3_51(record_property, tmp_path: pathlib.Path) -> None:
    """P4-D376: the count pass's paid merge reads a few ranks a rank, and moves offers and ranks a block at a time.

    The clinic slots of `tests/test_stage3b_count_pass_speed.py` at
    10,000 and 40,000 rows, about 154 a weekday, so the trade pass is
    asked at both sizes. The measures are counts, never a time: the
    ranks the pass reads (its reads of the tail's pins). Before the
    landing every attempt rebuilt its offers from every rank and every
    offer walked every rank for its payment: 159 reads a rank at
    10,000 rows, 1,600 at 20,000. And the same slots with one cell in
    fifty written at midnight (`few_at_midnight`) at 10,000 and 20,000
    rows, where the pass makes hundreds of paid merges: the held-unit
    searches it makes, 197 a rank at 10,000 rows before the landing.
    And there at 40,000 and 160,000 rows, where it makes thousands, the
    offers its pool moves to put one in or take one out: 57,160 and
    391,482 a rank on 311cf30, whose pool was one sorted list. And the
    entries its files of ranks move there, and on eight instants held
    14,048 and 28,096 times (`heavy_instants`, generated at seed 11, the
    Codex review of the lane, item 1), where 5f28017's files, single
    sorted lists, moved 1,966 and 8,204 a rank on the midnight slots and
    9,270 and 18,345 on the instants. The reads and searches there are
    recorded beside them, unbounded: they still rise with the rows (plan
    P4-D376, what is left).
    """
    import test_stage3b_count_pass_speed as count_pass

    measured: "dict[str, object]" = {}
    for rows in (10000, 40000):
        reads, made = count_pass.trade_reads(rows, tmp_path / f"slots{rows}")
        measured[f"reads_per_rank_{rows}"] = round(reads / rows, 2)
        measured[f"merges_made_{rows}"] = made
    for rows in (10000, 20000):
        searches, made = count_pass.trade_searches(rows, tmp_path / f"midnight{rows}")
        measured[f"searches_per_rank_midnight_{rows}"] = round(searches / rows, 2)
        measured[f"merges_made_midnight_{rows}"] = made
    for rows in (40000, 160000):
        counts = count_pass.midnight_counts(rows, tmp_path / f"midnight{rows}")
        measured[f"offers_moved_per_rank_midnight_{rows}"] = round(counts["moved"] / rows, 1)
        measured[f"rank_moves_per_rank_midnight_{rows}"] = round(counts["rank_moves"] / rows, 1)
        measured[f"merges_made_midnight_{rows}"] = counts["made"]
        measured[f"searches_per_rank_midnight_{rows}"] = round(counts["searches"] / rows, 2)
        measured[f"reads_per_rank_midnight_{rows}"] = round(counts["reads"] / rows, 2)
    for factor in (32, 64):
        rows = sum(count_pass._HEAVY_COUNTS) * factor
        counts = count_pass.heavy_counts(factor, tmp_path / f"heavy{rows}")
        measured[f"rank_moves_per_rank_heavy_{rows}"] = round(counts["rank_moves"] / rows, 1)
        measured[f"merges_made_heavy_{rows}"] = counts["made"]
        measured[f"reads_per_rank_heavy_{rows}"] = round(counts["reads"] / rows, 2)
    _kpi(record_property, "K-S3-51", measured)


# -- Stage 3b lane G4 (plan P4-D390) ------------------------------------------


def _letter_among_figures(place: int) -> "list[str]":
    """Seven-character codes with one letter at ``place`` among six figures,
    beside seven-figure numbers: per kind a few published on twelve rows,
    twenty codes and five numbers held back, so the column owes five cells
    of numbers and the code's form owes twenty of words."""
    draw = random.Random(61 + place)
    letters = "ABCGHJKLMNPRSTUVWXYZ"
    seen: "dict[str, int]" = {}
    values: "list[str]" = []

    def fresh(coded: bool) -> str:
        while True:
            figures = f"{draw.randrange(10 ** 6):06d}"
            code = figures[:place] + draw.choice(letters) + figures[place:]
            if not coded:
                code = f"{draw.randrange(10 ** 7):07d}"
            if code not in seen:
                seen[code] = 1
                return code

    for coded, published, held in ((True, 3, 20), (False, 2, 5)):
        for _each in range(published):
            values += [fresh(coded)] * 12
        for _each in range(held):
            values += [fresh(coded)]
    draw.shuffle(values)
    return values


def test_k_s3_61(record_property, tmp_path: pathlib.Path) -> None:
    """A form with one letter among figures, owed words beside a number debt.

    `_form_reading` reads such a form by its exponent filling as well,
    `0E00000` to `00000E0`, so G8.3a counts it a NUMBER form and takes
    it out of the word debt: where the column also owes numbers, the
    words held back in that form are written in none, and the twin misses
    the form's count the table meets (the review of plan P4-D390, item
    5). Measured over the five places a letter can stand between figures
    at a floor of eleven, the table and its twin each validated.
    """
    missed_twin = missed_table = 0
    for place in range(1, 6):
        form = "%" * place + "@" + "%" * (6 - place)
        values = _letter_among_figures(place)
        described = S.describe(
            tmp_path / f"at{place}", "codes",
            fixtures.rows_to_csv(["proc", "other"], [[value, "x"] for value in values]),
            floor=11,
        )
        twin = generation.generate(described.loaded, 7)
        subcheck = f"proc:forms.published.{form}"
        missed_twin += subcheck in S.missed(
            S.measure(described, rendering.twin_csv(twin), "twin.csv")
        )
        missed_table += subcheck in S.missed(
            S.measure(described, fixtures.rows_to_csv(
                ["proc", "other"], [[value, "x"] for value in values]
            ), "table.csv")
        )
    _kpi(record_property, "K-S3-61", {
        "forms": 5,
        "forms_the_twin_misses": missed_twin,
        "forms_the_table_misses": missed_table,
    })


def test_k_s3_66(record_property, tmp_path: pathlib.Path) -> None:
    """Answers lost between rounds, and one round against several (lane AQ, plan P4-D408).

    Over every table of the health data zoo at 600 rows, answered by the
    zoo's general answerer until a round answers nothing new, and over
    the gate's answered cases. `tests/test_answers_across_rounds.py`
    owns the measure.
    """
    import test_answers_across_rounds as rounds

    _kpi(record_property, "K-S3-66", rounds.measure(tmp_path))


# -- Stage 4 (tier 1, plan P4-D385) -------------------------------------------


def test_k_s4_03(record_property) -> None:
    """Three paths of describing and generating grow with the rows and not their square.

    Each measure is a count of work, never a time: the lines run choosing
    the end-carrier pairs, the bytes a label column is built with, and
    the walks of the role ladder per question.
    `tests/test_stage4_linear_work.py` owns the measures, and its growth
    tests require each replaced function -- and, for the pair search, the
    regression the review of landing S1 named (item 4) -- to grow as the
    square on the same shapes, so these ratios can fail. The fourth path,
    the held-back level lookups and the class pass beside them, went with
    the level pass of ruling 5 (plan P4-D390).
    """
    import test_stage4_linear_work as linear

    lines = (linear.shape_search_lines(250), linear.shape_search_lines(500))
    built = (linear.label_bytes(3000), linear.label_bytes(6000))
    walks, questions, _columns = linear.role_walks(500)
    _kpi(record_property, "K-S4-03", {
        "shape_search_lines_growth_2x_rows": round(lines[1] / lines[0], 2),
        "label_bytes_growth_2x_rows": round(built[1] / built[0], 2),
        "role_walks_per_question": round(walks / questions, 2),
        "shape_search_lines_500": lines[1],
        "role_walks_500": walks,
    })


def test_k_s4_04(record_property) -> None:
    """The packing walk grows with an identifier's groups, not past them, and packs mixed forms (plan P4-D389).

    The states the walk enters building the twin of the review's
    identifier -- ``k`` values written 2, 4, ... ``2k`` times beside `7`
    written ``2k + 1`` times -- at 20, 40 and 80 groups, and the fills it
    tries on the one question that packs at 60. The walk as 493f6f8
    shipped it is measured on the same twins at 20 and 40 groups and
    must grow at least eight times, so the measure is known to see the
    defect: it tried every set of the even sizes before the odd group.
    And of four seeded declared identifiers written in mixed forms
    (`test_stage4_allocator_walk._mixed_identifier`, seeds 6, 20, 37 and
    48), how many build their twin within 20,000 walk states: the first
    two do, and the last two are what the entry holds open. And how many
    times the walk reads its reserves over the first two packing
    questions of seed 105's twin, where a reserve filed under only the
    last size it reads had one cell try every way of taking the smaller
    sizes: past 2,000,000 readings in one state. And the walk's
    arithmetic -- every whole-number |, &, <<, >>, + and - at the bits it
    reads and writes -- on the first packing question of the identifier
    of Codex's review of this landing (value ``i`` held by ``i`` rows),
    at 250,278 and 500,500 rows: what it grows by as the rows double,
    and its share of what the walk as 493f6f8 shipped it does at 500,500,
    where 489c783 read a reserve over every size left each time a cell
    took one more. And the same two on the first packing question of the
    identifier of that review's verify (one value held by 3 rows beside
    values held by 2, 4, ... ``2k`` rows) at 250,503 and 499,145 rows,
    where 630a2cc walked the last cell's totals over every size at each
    size the cell before it took, the place it remembered being the
    3-row size's. Counts of work, never a time.
    """
    import test_stage4_allocator_walk as walk

    loaded = {k: walk._codex_identifier(k) for k in (20, 40, 80)}
    states = {k: walk.walk_states(loaded[k]) for k in (20, 40, 80)}
    old = {k: walk.as_built_walk_states(loaded[k]) for k in (20, 40)}
    _answer, fills = walk.packing_question_fills(60)
    packed = 0
    for seed in (6, 20, 37, 48):
        if walk.mixed_identifier_states(seed) is not None:
            packed += 1
    readings, _states, answered = walk.seed_105_reserve_readings(20000)
    if readings is None or not answered:
        readings = 20001
    small, large = walk._ARITHMETIC_AT
    arithmetic = {n: walk.codex_question_arithmetic(n)[2] for n in (small, large)}
    as_built = walk.codex_question_arithmetic(large, as_built=True)[2]
    fewer, more = walk._SIBLING_AT
    sibling = {
        k: walk.question_arithmetic(walk.sibling_first_question(k))[2] for k in (fewer, more)
    }
    sibling_as_built = walk.question_arithmetic(
        walk.sibling_first_question(more), as_built=True
    )[2]
    _kpi(record_property, "K-S4-04", {
        "walk_states_growth_2x_groups": round(
            max(states[40] / states[20], states[80] / states[40]), 2
        ),
        "as_built_states_growth_2x_groups": round(old[40] / old[20], 2),
        "packing_question_fills_k60": fills,
        "walk_states_80": states[80],
        "mixed_identifiers_packed": packed,
        "reserve_readings_seed105": readings,
        "arithmetic_growth_2x_rows": round(arithmetic[large] / arithmetic[small], 2),
        "arithmetic_share_of_as_built": round(arithmetic[large] / as_built, 3),
        "sibling_arithmetic_growth_2x_rows": round(sibling[more] / sibling[fewer], 2),
        "sibling_arithmetic_share_of_as_built": round(sibling[more] / sibling_as_built, 3),
    })


# -- landing 3b.2-H (lane T2, plan P4-D371) --------------------------------


def test_k_s3_41(record_property, tmp_path: pathlib.Path) -> None:
    """The class the owner accepted on 2026-09-30, read for hours, minutes and seconds: a merged group says a range.

    The hour gate's 1,000-row table at floor 11 (`test_stage3b_hour._thousand`)
    and, since landing 3b.4 (plan P4-D372), the minute gate's
    (`clock_field_shapes.thousand`): a group counting several hours,
    minutes or seconds says that one of its values holds 1 to 10 rows -- a
    range, never a value, a date or a row (K-S3-41, the orchestrator's
    reading of "Accept the class", plan P4-D363). Measured: the censuses
    published, the groups counting several values among them, and the
    counts printed below the line, which stay nought. Held as a ceiling:
    more merged groups is the limit widened.
    """
    import clock_field_shapes as minutes
    import test_stage3b_hour as hour

    published = merged = below = 0
    for stem, text, keys in (
        ("hours", hour._table_text(hour._thousand()), ("hour_census",)),
        ("minutes", minutes.table_text(minutes.thousand()), ("minute_census", "second_census")),
    ):
        described = S.describe(tmp_path / stem, stem, text, hour.LINE)
        for block in described.document["columns"]:
            for key in keys:
                groups = block[key]
                published += 1 if groups else 0
                for group in groups:
                    merged += 1 if group["last"] > group["first"] and group["count"] > 0 else 0
                    below += 1 if 0 < group["count"] < hour.LINE else 0
    _kpi(record_property, "K-S3-41", {
        "censuses": published,
        "merged_groups": merged,
        "counts_below_the_line": below,
    })


# -- Stage 4 (G5.5's sign repairs, plan P4-D387) -------------------------------


def test_k_s4_05(record_property) -> None:
    """G5.5's sign repairs grow with the strata and not their square.

    Each measure is a count of work, never a time: the lines the
    interpreter runs inside `_sign_repairs`, in every frame, on the Codex
    review's column at 2,000 and 4,000 rows and on 400 and 800 one-cell
    strata a quarter of which walk past every point their band holds --
    and the same with every value handed as one that runs a line each
    time a builtin hashes or compares it (the `counted` keys), so a
    repair that hashes or compares the values every stratum holds inside
    builtins at each repair is seen too (one that only copies them is
    not: that accepted limit is bounded only by the seconds this entry's
    evidence records). `tests/test_stage4_sign_repairs.py` owns the
    measures, and its growth tests require 564c61a's function to grow at
    least three times on the same arguments, and three repairs that do
    that square inside builtins at least 2.5 times on the counted values,
    so these ratios can fail.
    """
    import test_stage4_sign_repairs as repairs

    codex = (repairs.codex_repair_lines(2000), repairs.codex_repair_lines(4000))
    walked = (repairs.crowded_repair_lines(400), repairs.crowded_repair_lines(800))
    codex_counted = (
        repairs.codex_repair_lines(2000, counted=True),
        repairs.codex_repair_lines(4000, counted=True),
    )
    walked_counted = (
        repairs.crowded_repair_lines(400, counted=True),
        repairs.crowded_repair_lines(800, counted=True),
    )
    _kpi(record_property, "K-S4-05", {
        "codex_column_lines_growth_2x_rows": round(codex[1] / codex[0], 2),
        "walked_far_lines_growth_2x_strata": round(walked[1] / walked[0], 2),
        "codex_column_counted_lines_growth_2x_rows": round(codex_counted[1] / codex_counted[0], 2),
        "walked_far_counted_lines_growth_2x_strata": round(walked_counted[1] / walked_counted[0], 2),
        "codex_column_lines_4000": codex[1],
        "walked_far_lines_800": walked[1],
        "codex_column_counted_lines_4000": codex_counted[1],
        "walked_far_counted_lines_800": walked_counted[1],
    })


def test_k_s4_06(record_property, tmp_path) -> None:
    """`synthtwin validate` never makes its report whole (stage 4 lane S4c, plan P4-D390).

    Each measure is a count, never a time: the bytes `tracemalloc` sees
    the command hold past the measured outcome, per character of the
    report, on a register's outcome grown to 6,000 checks; and the
    longest text it hands the screen or the file, per piece of
    `quality._PIECE_LINES` lines. `tests/test_stage4_million_rows.py`
    owns the measures.
    """
    import test_stage4_million_rows as million

    _kpi(record_property, "K-S4-06", million.report_measures(tmp_path))


def test_k_s4_07(record_property, tmp_path) -> None:
    """G2's dense tail meets its published mean distance, and rule 4 reads the tail and no more (stage 4 lane S4c, plan P4-D377).

    Machine-free: each twin's miss of the published mean distance from
    the published boundary, in half grid steps, at 8,000 rows whole, in
    tenths and on the low side; and the lines G6.6.8's rule 4 runs as its
    tail doubles and as the strata around it grow tenfold to a million.
    `tests/test_stage4_million_rows.py` owns the measures.
    """
    import test_stage4_million_rows as million

    _kpi(record_property, "K-S4-07", million.dense_tail_measures(tmp_path))


def test_k_s4_20(record_property, tmp_path) -> None:
    """A number column's twin writes nothing past its published range and misses no spread obligation (stage 4 lane G2T, plan P4-D405).

    Machine-free: over the gate's fixtures at 20,000 rows -- a bell at one
    place and two counts of few values -- the twin cells past the range
    each description publishes and the moments' and tails' obligations
    `validate` MISSED, with the widest spread and tail mean distance off
    their published values and the most cells on a derived end recorded
    beside them. `tests/test_stage4_number_tail.py` owns the measures.
    """
    import test_stage4_number_tail as number_tail

    _kpi(record_property, "K-S4-20", number_tail.number_tail_measures(tmp_path))


def test_k_s4_08(record_property, tmp_path) -> None:
    """Describe holds one record, one date pair and one text per spelling, and few bytes per row (stage 4 lane S4d, plan P4-D390).

    Machine-free: how many different objects hold a million rows of a
    thousand spellings' records and of 3,360 dates' pairs, and 200,000
    rows of 500 codes' texts in the survey, each per spelling; and the
    bytes `tracemalloc` sees `synthtwin profile` hold per row added to a
    register of 2,000 codes beside two arms and dates, from 40,000 to
    80,000 rows. `tests/test_stage4_describe_memory.py` owns the measures.
    """
    import test_stage4_describe_memory as memory

    _kpi(record_property, "K-S4-08", memory.describe_memory_measures(tmp_path))


def test_k_s4_15(record_property, tmp_path) -> None:
    """Lane S4b-num's work counts: the identity walk, the decimal codes' placement and the push's heap (plan P4-D377, P4-D387, P4-D390).

    Machine-free: the spellings the identity walk asks on the Codex
    column at 100,000 rows; the census forms a group of decimal codes
    asks at 10,000 rows and the width questions a group of codes of 300
    places asks; the most entries the push's waiting heap holds on the
    shifting staircase of 1,602 strata, beside its bound. The
    orchestrator's decision at batch 4b (push critic 7, item 4).
    `tests/test_stage4_numbers_and_codes.py` owns the measures.
    """
    import test_stage4_numbers_and_codes as numbers

    _kpi(record_property, "K-S4-15", numbers.numbers_and_codes_measures(tmp_path))


def test_k_s4_16(record_property) -> None:
    """The padded exchange's work grows with the rows (lane H1, plan P4-D402).

    Machine-free: the calls of `_pad_need`, `_can_wear` and
    `_carries_plainly` the padded exchange makes on a postal-code column
    of 100,000 and of 200,000 cells, counted under `sys.setprofile`, and
    the lines its walk runs, counted under `sys.settrace`, each ratio
    judged unrounded; and the asks of `_point_free_form_worn`, one per
    wearing key at most. `tests/test_stage4_padded_swap_scale.py` owns
    the measure.
    """
    import test_stage4_padded_swap_scale as padded

    _kpi(record_property, "K-S4-16", padded.padded_swap_measures())


def test_k_s4_18(record_property) -> None:
    """The signed-change column's style question is refused on entering its first cell (lane H2, plan P4-D403).

    Machine-free: the states the packing walk enters, the fills it is
    asked for and the reserves it reads on the style question a column of
    signed changes asks at 4,000 and 5,000 rows, which has no answer.
    `tests/test_stage4_counts_together.py` owns the measures.
    """
    import test_stage4_counts_together as together

    _kpi(record_property, "K-S4-18", together.counts_together_measures())


# -- the terminal: install and first run (lane TI, plan P4-D397) ----------------


def test_k_s6_16(record_property, tmp_path: pathlib.Path) -> None:
    """`K-S6-16` (lane CHON, plan P4-D464): the chained fixture's golden description and twin, and its words its formula.

    Its first fixture, chain only, through the shipped command under the
    fixed test key (`tests/test_stage6_switch_on.py`); lanes MPg and GRb add
    theirs. The 20,000-row walk is its driver's (`kpi_chain_shipped.py`).
    """
    import test_stage6_switch_on as switch_on

    described, twin, drawn, planned = switch_on.golden_record(tmp_path / "golden")
    _kpi(
        record_property,
        "K-S6-16",
        {
            "chain_only_golden": int((described, twin) == (switch_on.GOLDEN_DESCRIPTION, switch_on.GOLDEN_TWIN)),
            "chain_only_words_formula": int(drawn == planned),
        },
        partial=True,
    )


def test_k_s8_05(record_property) -> None:
    """One help page of at most 60 lines for each command, and the examples page (lane TT, plan P4-D460).

    Machine-free: the lines `synthtwin COMMAND --help` shows for each of
    the five command words, the pages that are their command's own and
    the same as `synthtwin help COMMAND`, and the examples page's lines.
    `tests/test_terminal_twin.py` owns the measure. `K-S8-01`, measured
    from README by lane TI until lane TT, is the journey itself since
    then, with `K-S8-03` read off it by `tools/measurements/kpi_terminal.py`.
    """
    import test_terminal_twin as twin

    _kpi(record_property, "K-S8-05", twin.help_measures())


def test_k_s8_04(record_property, tmp_path: pathlib.Path) -> None:
    """`python -m synthtwin` works and the install scripts keep the hash check and run in CI (lane TI, plan P4-D397).

    Counts read from the source, the two scripts and the workflow, and
    `synthtwin doctor`'s exit code here. `tests/test_terminal_install.py`
    owns the measure.
    """
    import test_terminal_install as terminal

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(sys, "stdout", io.StringIO())
        value = terminal.install_measures(tmp_path)
    _kpi(record_property, "K-S8-04", value)


# The health data zoo's shards (`health_zoo.shards()`), each run by a test
# item of its own below (skeptic 1 item 8 of lane E0c's repair: K-HZ-03's
# bound of 90 seconds is each shard's, so no one item runs the whole
# catalogue). A shard once run is kept here for the module's K-HZ tests.
HEALTH_ZOO_SHARDS = (1, 2, 3, 4, 5, 6)
_HEALTH_ZOO_RUNS: "dict[int, dict]" = {}


def _health_zoo_shard(place: int, tmp_path_factory: pytest.TempPathFactory) -> "dict":
    """One shard of the 600-row smoke, run once: its results and its seconds."""
    import time

    import health_zoo

    if place not in _HEALTH_ZOO_RUNS:
        folder = tmp_path_factory.mktemp(f"health-zoo-shard-{place}")
        started = time.perf_counter()
        results = health_zoo.run_zoo(folder, health_zoo.SMOKE_ROWS, tables=health_zoo.shards()[place - 1])
        _HEALTH_ZOO_RUNS[place] = {"results": results, "seconds": round(time.perf_counter() - started, 1)}
    return _HEALTH_ZOO_RUNS[place]


def test_the_health_zoo_shards_are_the_suites() -> None:
    """The shards this file runs one item each are the catalogue's: red when a shard is added and not run here."""
    import health_zoo

    # ...the seventh, the forms of dates in disguise, is K-HZ-16's gate's at
    # 600 rows and the drivers' at 20,000 (THE SUITE'S TIME rule).
    # ...and the eighth, the Safe Harbor identifier forms (plan P4-D445), is
    # K-HZ-14's gate's at 600 rows and K-HZ-14's driver's alone at 20,000
    # (THE SUITE'S TIME rule; the slow zoo driver runs the first seven, the
    # orchestrator's LANE CZ-A RULINGS 1 (3) (b)).
    assert len(health_zoo.shards()) == len(HEALTH_ZOO_SHARDS) + 2
    assert health_zoo._wide().DRIVER_SHARDS == len(HEALTH_ZOO_SHARDS) + 1
    assert health_zoo._wide().SUITE_SHARDS == len(HEALTH_ZOO_SHARDS)


@pytest.mark.parametrize("place", HEALTH_ZOO_SHARDS)
def test_health_zoo_smoke_shard(place: int, record_property, tmp_path_factory: pytest.TempPathFactory) -> None:
    """One shard of the zoo's 600-row smoke, BELOW THE OWNER'S TABLE FLOOR, as an item of its own (K-HZ-03's 90 s a shard).

    Every runnable table of the shard is run end to end (profile, the
    general answers, generate, validate, the analyst), its seconds
    recorded; K-HZ-01 and K-HZ-02 below read the six shards' results.
    """
    import health_zoo

    run = _health_zoo_shard(place, tmp_path_factory)
    record_property("seconds_600_rows_shard", run["seconds"])
    shard = health_zoo.shards()[place - 1]
    assert [result["table"] for result in run["results"]] == [t.name for t in health_zoo.runnable_tables(shard)]


@pytest.fixture(scope="module")
def health_zoo_small(tmp_path_factory: pytest.TempPathFactory) -> "dict":
    """The health data zoo's 600-row smoke, BELOW THE OWNER'S TABLE FLOOR, for K-HZ-01 and K-HZ-02.

    Lane E0c (plan P4-D431): the catalogue runs shard by shard
    (`health_zoo.shards()`, at most thirty kinds a shard), each shard an
    item of its own above (`test_health_zoo_smoke_shard`), with
    `cli.main`'s internal switch keeping the floor off as the suite does
    (the 20,000-row legs, the floor on, are the slow driver's); a shard
    not yet run (a K-HZ test run alone) is run here. Where openpyxl is
    absent (CI's `minimums` cell) the workbook exports are left out
    (`health_zoo.runnable_tables`), and the two tests below judge the
    keys of the delimited exports and name the rest.
    """
    import health_zoo

    results: "list[dict]" = []
    seconds: "list[float]" = []
    for place in HEALTH_ZOO_SHARDS:
        run = _health_zoo_shard(place, tmp_path_factory)
        results += run["results"]
        seconds += [run["seconds"]]
    measured = health_zoo.zoo_measures(results)
    measured["smoke"] = health_zoo.smoke_ran(results)
    measured["shard_seconds"] = seconds
    return measured


HEALTH_ZOO_WORKBOOK_PART = (
    "the workbook exports' kinds (surveys_pro, excel_workbook and workbook_1904_dates), which pandas "
    "opens through openpyxl: the keys over every export (kinds_passing_600_rows_below_floor, "
    "kinds_failing_600_rows, validate_misses_600_rows, analyst_failures_600_rows). The delimited "
    "exports' keys were measured, recorded and judged above."
)


def test_k_hz_01(record_property, health_zoo_small: "dict") -> None:
    """The kinds of healthcare data that pass end to end, the analyst's code unchanged (lanes E0a and E0c, plans P4-D399 and P4-D431).

    THE SUITE'S PART, AT 600 ROWS, BELOW THE OWNER'S TABLE FLOOR: every
    catalogue table profiled, its questions answered with general facts
    about the data, generated, validated and read by the analyst's
    script on the real table and on the twin. It measures what K-HZ-01's
    pass rule asks of 600 rows -- each kind's smoke runs every step to
    exit 0 or 3 -- and the prerequisites there (general questions only,
    no analyst error on a real table), and records the kinds whose
    analyst checks all hold at 600 rows as a figure below the floor. A
    kind PASSES only at 20,000 rows with the shipped floor on, which the
    driver measures. `tests/health_zoo.py` owns the battery.
    """
    import health_zoo

    measured = health_zoo_small["K-HZ-01"]
    whole = crosscheck.present()
    workbook = set(health_zoo.workbook_kinds())
    smoke = health_zoo_small["smoke"]
    value = {
        "kinds_smoke_600_rows_running_csv": sum(1 for kind, ran in smoke.items() if ran and kind not in workbook),
        "kinds_stopping_600_rows": sum(1 for kind, ran in smoke.items() if not ran and (whole or kind not in workbook)),
        "kinds_passing_600_rows_below_floor_csv": measured["kinds_passing_csv"],
        "kinds_600_rows": measured["kinds"],
        "tables_generated_600_rows": measured["tables_generated"],
        "questions_asked_600_rows": measured["questions_asked"],
        "questions_not_general": measured["questions_not_general"],
        "analyst_errors_on_real": measured["analyst_errors_on_real"],
        "roles_reached": measured["roles_reached"],
        "kinds_failing_600_rows_named": ", ".join(measured["failing"]) or "none",
    }
    if whole:
        value["kinds_smoke_600_rows_running"] = sum(1 for ran in smoke.values() if ran)
        value["kinds_passing_600_rows_below_floor"] = measured["kinds_passing_end_to_end"]
    _kpi(record_property, "K-HZ-01", value, partial=not whole)
    if not whole:
        crosscheck.part_not_measured(HEALTH_ZOO_WORKBOOK_PART)


def test_k_hz_02(record_property, health_zoo_small: "dict") -> None:
    """Per kind, at 600 rows BELOW THE FLOOR: the step that fails, its failures and owners (lanes E0a and E0c, plans P4-D399 and P4-D431).

    Each failure of a kind needs an OWNERS line of its own in
    `tests/health_zoo.py` or `tests/health_zoo_wide.py`; one with none
    breaks the rule's bound of nought. A failure whose only line reads
    'needs owner' has its gap stated and no lane yet: it is counted
    apart, `failures_needing_owner`. The real values of person, place
    and record columns found in a description or a twin are counted
    (HIPAA first). K-HZ-02's judged count, per (kind, check) at 20,000
    rows with the floor on, is the driver's.
    """
    measured = health_zoo_small["K-HZ-02"]
    whole = crosscheck.present()
    per_kind = {}
    for kind, verdict in health_zoo_small["kinds"].items():
        if verdict["passed"]:
            per_kind[kind] = "passes"
            continue
        per_kind[kind] = (
            f"{verdict['failing_step']}: {len(verdict['failures'])} failing; "
            f"{', '.join(verdict['owners']) or 'NO OWNER'}"
            + (f"; UNOWNED {verdict['unowned']}" if verdict["unowned"] else "")
            + (f"; NEEDING AN OWNER {verdict['needing_owner']}" if verdict["needing_owner"] else "")
        )
    value = {
        "kinds_failing_600_rows_csv": measured["kinds_failing_csv"],
        "failing_kinds_without_owner": measured["failing_kinds_without_owner"],
        "failures_without_owner": measured["failures_without_owner"],
        "failures_needing_owner": measured["failures_needing_owner"],
        "real_values_published_600_rows": measured["real_values_published"],
        "real_values_published_600_rows_named": measured["real_values_published_named"],
        "per_kind_600_rows": per_kind,
    }
    if whole:
        value["kinds_failing_600_rows"] = measured["kinds_failing"]
        value["failures_600_rows"] = measured["failures"]
        value["validate_misses_600_rows"] = measured["validate_misses"]
        value["analyst_failures_600_rows"] = measured["analyst_failures"]
    _kpi(record_property, "K-HZ-02", value, partial=not whole)
    if not whole:
        crosscheck.part_not_measured(HEALTH_ZOO_WORKBOOK_PART)


def test_k_hz_04(record_property, tmp_path: pathlib.Path) -> None:
    """The zoo's identifier cells out of pattern at 600 rows (lane CODES-3, plan P4-D428).

    The zoo's DICOM UIDs, the zoo plan's Cerner record numbers written as
    decimals and its flattened VCF's rsIDs, each answered with the zoo's
    general facts, generated and validated; `tests/test_zoo_identifiers.py`
    owns the measure (`zoo_identifier_cells_out_of_pattern`) and the gate.
    """
    import test_zoo_identifiers

    measured = test_zoo_identifiers.zoo_identifier_cells_out_of_pattern(tmp_path, 600)
    value = {
        "uid_cells_out_of_pattern": measured["study_uid"],
        "encntr_id_cells_out_of_pattern": measured["ENCNTR_ID"],
        "person_id_cells_out_of_pattern": measured["PERSON_ID"],
        "rsid_cells_out_of_pattern": measured["ID"],
        "cells_out_of_pattern": measured["total"],
        "twins_failing_validation": measured["twins_failing_validation"],
    }
    _kpi(record_property, "K-HZ-04", value)


# -- K-HZ-21's driver: the suite's large cases moved under plan P4-D461 ---------


def test_the_moved_cases_driver_runs_every_node_the_suite_moved() -> None:
    """K-HZ-21's value has no item count but `cases`, so a dropped node would stay green: its items are pinned by name."""
    import test_stage4_describe_memory
    import test_stage4_number_tail
    import test_stage4_numbers_and_codes
    import test_zoo_identifiers

    driver = _load_tool("tools/measurements/kpi_moved_cases.py", "kpi_moved_cases_under_test")
    names = [name for name, _function, _given in driver.items()]  # type: ignore[attr-defined]
    expected = [f"tests/{module.__name__}.py::{node}" for module in (
        test_zoo_identifiers, test_stage4_numbers_and_codes, test_stage4_number_tail, test_stage4_describe_memory)
        for node in module.MOVED_NODES]
    assert sorted(names) == sorted(expected)
    assert len(names) == len(set(names)) == 55
    # ...and no line it prints spells a short-arc shape whose root is a
    # product's arcs: those two are printed by their place (Codex's review of
    # batch 4q, item 4; `test_zoo_identifiers.SHOWN_AS`).
    shown = driver.shown_names()  # type: ignore[attr-defined]
    printed = [shown[name] if name in shown else name for name in names]
    assert len(shown) == 2 and len(set(printed)) == 55
    for shape in test_zoo_identifiers.PRODUCT_ARC_SHAPES:
        assert not any(shape in line for line in printed), shape


@pytest.mark.parametrize(("typed", "code", "said"), [
    (["--kpi", "--only", "tests/test_stage4_number_tail.py::*"], 2, "never writes the KPI line"),
    (["--only", "tests/test_zoo_identifiers.py::no_such_node*"], 1, "nothing was measured"),
])
def test_the_moved_cases_driver_refuses_a_partial_record_and_an_empty_choice(
    tmp_path: pathlib.Path, typed: "list[str]", code: int, said: str
) -> None:
    """`--only` beside `--kpi` is refused, and a choice of no item exits 1 with nothing measured."""
    driver = REPO / "tools" / "measurements" / "kpi_moved_cases.py"
    run = subprocess.run([sys.executable, f"{driver}"] + typed, capture_output=True, text=True, timeout=300,
                         env={**os.environ, "TMPDIR": f"{tmp_path}", "TEMP": f"{tmp_path}", "TMP": f"{tmp_path}"})
    assert run.returncode == code, run.stdout + run.stderr
    assert said in run.stdout + run.stderr
    assert "KPI " not in run.stdout


def test_a_failing_moved_case_fails_the_driver_and_names_its_assert(tmp_path: pathlib.Path) -> None:
    """A moved case that fails reads exit 1 and its assert's own line, a passing one exit 0 and a KPI line of 0 failing."""
    script = tmp_path / "drive.py"
    script.write_text(
        "import runpy, sys\n"
        f"sys.path[:0] = [{str(REPO / 'tests')!r}, {str(REPO / 'src')!r}]\n"
        f"driver = runpy.run_path({str(REPO / 'tools' / 'measurements' / 'kpi_moved_cases.py')!r})\n"
        "def passing(tmp_path):\n"
        "    assert tmp_path.is_dir()\n"
        "def failing(tmp_path, monkeypatch, rows):\n"
        "    assert rows == 20000 and monkeypatch is not None\n"
        "    assert rows < 600\n"
        "chosen = sys.argv[1]\n"
        "cases = [('tests/a.py::passing', passing, {})]\n"
        "if chosen == 'failing':\n"
        "    cases += [('tests/a.py::failing', failing, {'rows': 20000})]\n"
        "driver['main'].__globals__['items'] = lambda: cases\n"
        "sys.exit(driver['main'](['--kpi']))\n",
        encoding="utf-8", newline="\n")
    environment = {**os.environ, "TMPDIR": f"{tmp_path}", "TEMP": f"{tmp_path}", "TMP": f"{tmp_path}"}
    failed = subprocess.run([sys.executable, f"{script}", "failing"], capture_output=True, text=True,
                            timeout=300, env=environment)
    assert failed.returncode == 1, failed.stdout + failed.stderr
    assert "tests/a.py::failing: FAIL" in failed.stdout and "assert rows < 600" in failed.stdout, failed.stdout
    assert '"cases_failing": 1' in failed.stdout, failed.stdout
    passed = subprocess.run([sys.executable, f"{script}", "passing"], capture_output=True, text=True,
                            timeout=300, env=environment)
    assert passed.returncode == 0, passed.stdout + passed.stderr
    assert "tests/a.py::passing: PASS" in passed.stdout and '"cases_failing": 0' in passed.stdout, passed.stdout


def _moved_cases_stubbed(tmp_path: pathlib.Path, cases: str, typed: "list[str]",
                         flags: "list[str] | None" = None, more: "dict[str, str] | None" = None
                         ) -> "subprocess.CompletedProcess[str]":
    """K-HZ-21's driver run as a script whose items are ``cases`` (Python source binding `cases`), with ``typed``."""
    script = tmp_path / "drive.py"
    script.write_text(
        "import runpy, sys\n"
        f"sys.path[:0] = [{str(REPO / 'tests')!r}, {str(REPO / 'src')!r}]\n"
        f"driver = runpy.run_path({str(REPO / 'tools' / 'measurements' / 'kpi_moved_cases.py')!r})\n"
        "import pytest\n"
        + cases +
        "def chosen():\n"
        "    print('THE CASES WERE IMPORTED', flush=True)\n"
        "    return cases\n"
        "driver['main'].__globals__['items'] = chosen\n"
        f"sys.exit(driver['main']({typed!r}))\n",
        encoding="utf-8", newline="\n")
    environment = {**os.environ, "TMPDIR": f"{tmp_path}", "TEMP": f"{tmp_path}", "TMP": f"{tmp_path}", **(more or {})}
    if not more:
        environment.pop("PYTHONOPTIMIZE", None)
    return subprocess.run([sys.executable] + (flags or []) + [f"{script}"], capture_output=True, text=True,
                          timeout=300, env=environment)


def test_a_moved_case_ending_in_a_pytest_outcome_or_an_exit_fails_alone_and_the_run_goes_on(
    tmp_path: pathlib.Path,
) -> None:
    """Codex's review of lane SPD2, item 5, and its skeptic 1, item 3 (plan P4-D461).

    `pytest.raises` whose exception never comes raises pytest's `Failed`, a
    BaseException: so would the moved million-row pool's case were its
    `_Captured` or its `_TooMuchWork` suppressed, and the driver stopped
    there, recording nothing for the ten tail and memory items after it.
    A case may also end in `SystemExit(0)`, which read as the whole run's
    green exit with no tally. Each is now its own item's FAIL, the item
    after them still runs, and the driver exits 1 with every item counted.
    """
    run = _moved_cases_stubbed(tmp_path, (
        "import test_stage4_numbers_and_codes as million\n"
        "def captured_never(tmp_path):\n"
        "    with pytest.raises(million._Captured):\n"
        "        pass\n"
        "def too_much_work_never(tmp_path):\n"
        "    with pytest.raises(million._TooMuchWork):\n"
        "        pass\n"
        "def ends_in_an_exit(tmp_path):\n"
        "    raise SystemExit(0)\n"
        "def later(tmp_path):\n"
        "    assert tmp_path.is_dir()\n"
        "cases = [('tests/a.py::captured_never', captured_never, {}),\n"
        "         ('tests/a.py::too_much_work_never', too_much_work_never, {}),\n"
        "         ('tests/a.py::ends_in_an_exit', ends_in_an_exit, {}), ('tests/a.py::later', later, {})]\n"
    ), ["--kpi"])
    lines = run.stdout.splitlines()
    assert run.returncode == 1, run.stdout + run.stderr
    for name, said in (("captured_never", "Failed: DID NOT RAISE"), ("too_much_work_never", "Failed: DID NOT RAISE"),
                       ("ends_in_an_exit", "SystemExit")):
        line = [one for one in lines if one.startswith(f"tests/a.py::{name}: ")]
        assert len(line) == 1 and ": FAIL " in line[0] and said in line[0], run.stdout + run.stderr
    assert any(one.startswith("tests/a.py::later: PASS") for one in lines), run.stdout + run.stderr
    assert "4 moved cases, 3 failing" in run.stdout and '"cases_failing": 3' in run.stdout, run.stdout


@pytest.mark.parametrize(("flags", "more"), [(["-O"], None), ([], {"PYTHONOPTIMIZE": "1"})])
def test_the_moved_cases_driver_refuses_an_optimizing_python_before_importing_a_case(
    tmp_path: pathlib.Path, flags: "list[str]", more: "dict[str, str] | None"
) -> None:
    """Codex's review of lane SPD2, item 4: under `-O` or `PYTHONOPTIMIZE` Python drops a bare assert.

    A moved case whose every check is an assert would return, and read
    PASS with a real identifier in its twin. The driver refuses, exit 2
    and no KPI line, before it imports a case.
    """
    run = _moved_cases_stubbed(tmp_path, (
        "def unchecked(tmp_path):\n"
        "    assert False, 'a check that must run'\n"
        "cases = [('tests/a.py::unchecked', unchecked, {})]\n"
    ), ["--kpi"], flags, more)
    assert run.returncode == 2, run.stdout + run.stderr
    assert "refused: this Python runs optimized" in run.stdout, run.stdout
    assert "THE CASES WERE IMPORTED" not in run.stdout and "unchecked: PASS" not in run.stdout, run.stdout
    assert "KPI " not in run.stdout


def test_only_names_an_item_by_its_exact_name_brackets_and_all(tmp_path: pathlib.Path) -> None:
    """Skeptic 1 of lane SPD2, item 2: `--only` read every name as a shell pattern, so a parametrized node's brackets were a character class and its exact id chose nothing. One exact id runs that item alone."""
    run = _moved_cases_stubbed(tmp_path, (
        "def passing(tmp_path):\n"
        "    assert tmp_path.is_dir()\n"
        "cases = [('tests/a.py::case[4-20000]', passing, {}), ('tests/a.py::case[5-20000]', passing, {}),\n"
        "         ('tests/a.py::case0', passing, {})]\n"
    ), ["--only", "tests/a.py::case[4-20000]"])
    assert run.returncode == 0, run.stdout + run.stderr
    assert "tests/a.py::case[4-20000]: PASS" in run.stdout and "1 moved cases, 0 failing" in run.stdout, run.stdout
    assert "case[5-20000]" not in run.stdout and "case0" not in run.stdout, run.stdout


# -- K-P0-11's driver: the five-shard wall read from one finished run ---------


def _five_shard_run(folder: pathlib.Path, seconds: "list[float]", files: "list[list[str]]",
                    exits: "list[str]") -> pathlib.Path:
    """A finished run of the five shards as the suite runner leaves it: each shard's files, log and exit.

    Each file holds two cases (`_manifest`): a shard of three files ran five and skipped one.
    """
    folder.mkdir(parents=True, exist_ok=True)
    for place, (spent, names, code) in enumerate(zip(seconds, files, exits), 1):
        (folder / f"shard-{place}.files").write_text("\n".join(names) + "\n", encoding="utf-8", newline="\n")
        (folder / f"shard-{place}.log").write_text(
            f"....\n{max(2 * len(names) - 1, 0)} passed, 1 skipped in {spent:.2f}s (0:00:00)\n", encoding="utf-8",
            newline="\n")
        (folder / f"shard-{place}.exit").write_text(f"{code}\n", encoding="utf-8", newline="\n")
    return folder


def _manifest(path: pathlib.Path, files: "list[str]") -> pathlib.Path:
    """`pytest --collect-only -q`'s output over a revision whose test files hold two cases each."""
    nodes = [f"{name}::test_{case}" for name in files for case in ("one", "two")]
    path.write_text("\n".join(nodes) + f"\n\n{len(nodes)} tests collected in 0.10s\n", encoding="utf-8",
                    newline="\n")
    return path


def test_the_five_shard_driver_reads_the_heaviest_shard_and_refuses_a_run_that_is_not_one(
    tmp_path: pathlib.Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """K-P0-10 and K-P0-11: the heaviest shard's seconds and the five summed; a file in two shards, a red shard or no run are refused.

    K-P0-10's dated amendment of 2026-11-06 bounds the five shards' summed
    and heaviest seconds beside its collected count: this driver prints
    those three for it, and K-P0-11's line beside them.
    """
    driver = _load_tool("tools/measurements/kpi_suite_shards.py", "kpi_suite_shards_under_test")
    files = [[f"tests/test_{shard}_{k}.py" for k in range(3)] for shard in range(5)]
    collected = driver.read_manifest(  # type: ignore[attr-defined]
        _manifest(tmp_path / "collected.txt", [name for shard in files for name in shard]))[0]
    good = _five_shard_run(tmp_path / "good", [10.5, 30.25, 20.0, 5.0, 1.0], files, ["0"] * 5)
    measures, problems = driver.read_run(good, collected)  # type: ignore[attr-defined]
    assert problems == []
    assert measures["heaviest_shard_seconds"] == 30.25 and measures["summed_shard_seconds"] == 66.75
    assert measures["test_files"] == 15 and measures["cases"] == 30
    capsys.readouterr()
    assert driver.main(["--kpi", "--suite", f"{good}", "--collected", f"{tmp_path / 'collected.txt'}"]) == 0  # type: ignore[attr-defined]
    lines = {json.loads(line[4:])["id"]: json.loads(line[4:])["value"]
             for line in capsys.readouterr().out.splitlines() if line.startswith("KPI ")}
    assert lines["K-P0-10"] == {"collected": 30, "summed_shard_seconds": 66.75, "heaviest_shard_seconds": 30.25}
    assert lines["K-P0-11"] == {"heaviest_shard_seconds": 30.25, "summed_shard_seconds": 66.75, "test_files": 15,
                                "cases": 30}
    twice = _five_shard_run(tmp_path / "twice", [1.0] * 5, files[:4] + [files[0][:1]], ["0"] * 5)
    assert any("in shard 1 and in shard 5" in one for one in driver.read_run(twice, collected)[1])  # type: ignore[attr-defined]
    red = _five_shard_run(tmp_path / "red", [1.0] * 5, files, ["0", "0", "1", "0", "0"])
    assert any("shard 3 exited 1" in one for one in driver.read_run(red, collected)[1])  # type: ignore[attr-defined]
    (good / "shard-4.log").write_text("....\nInterrupted\n", encoding="utf-8", newline="\n")
    assert any("shard 4" in one for one in driver.read_run(good, collected)[1])  # type: ignore[attr-defined]
    assert driver.main(["--kpi", "--suite", f"{red}", "--collected", f"{tmp_path / 'collected.txt'}"]) == 1  # type: ignore[attr-defined]
    assert driver.main(["--kpi"]) == 2  # type: ignore[attr-defined]
    assert driver.main(["--kpi", "--suite", f"{red}"]) == 2  # type: ignore[attr-defined]


def test_the_five_shard_driver_refuses_a_run_that_is_not_the_whole_manifest_run_to_its_end(
    tmp_path: pathlib.Path,
) -> None:
    """Codex's review of lane SPD2, items 2 and 3: each probe read as a normal K-P0-11 record before.

    Five green shards of one quick file each while the revision collects
    fifteen; empty file lists; a sixth shard's files beside the five; a log
    ending in a collection's summary, `3220 tests collected in 0.10s`,
    after `PYTEST_ADDOPTS=--collect-only` ran no case; a failure summary
    beside a stale exit file of 0; and a shard that ran fewer cases than
    the manifest collects in its files.
    """
    driver = _load_tool("tools/measurements/kpi_suite_shards.py", "kpi_suite_shards_under_test")
    files = [[f"tests/test_{shard}_{k}.py" for k in range(3)] for shard in range(5)]
    collected = driver.read_manifest(  # type: ignore[attr-defined]
        _manifest(tmp_path / "collected.txt", [name for shard in files for name in shard]))[0]

    def refused(folder: pathlib.Path, said: str) -> None:
        problems = driver.read_run(folder, collected)[1]  # type: ignore[attr-defined]
        assert any(said in one for one in problems), (said, problems)
        assert driver.main(["--kpi", "--suite", f"{folder}", "--collected",  # type: ignore[attr-defined]
                            f"{tmp_path / 'collected.txt'}"]) == 1

    refused(_five_shard_run(tmp_path / "one_each", [1.0] * 5, [one[:1] for one in files], ["0"] * 5),
            "tests/test_0_1.py is collected and in no shard")
    empty = _five_shard_run(tmp_path / "empty", [1.0] * 5, files[:4] + [[]], ["0"] * 5)
    refused(empty, "shard 5: its file list is empty")
    sixth = _five_shard_run(tmp_path / "sixth", [1.0] * 5, files, ["0"] * 5)
    (sixth / "shard-6.log").write_text("1 passed in 1.00s\n", encoding="utf-8", newline="\n")
    refused(sixth, "shard-6.log is no file of shards 1 to 5")
    collecting = _five_shard_run(tmp_path / "collecting", [1.0] * 5, files, ["0"] * 5)
    (collecting / "shard-2.log").write_text("\n3220 tests collected in 0.10s\n", encoding="utf-8", newline="\n")
    refused(collecting, "shard 2: its log ends without pytest's summary")
    stale = _five_shard_run(tmp_path / "stale", [1.0] * 5, files, ["0"] * 5)
    (stale / "shard-3.log").write_text("1 failed, 4 passed, 1 skipped in 2.00s\n", encoding="utf-8", newline="\n")
    refused(stale, "shard 3: its summary says 1 failed")
    short = _five_shard_run(tmp_path / "short", [1.0] * 5, files, ["0"] * 5)
    (short / "shard-4.log").write_text("4 passed, 1 skipped in 2.00s\n", encoding="utf-8", newline="\n")
    refused(short, "shard 4 ran 5 cases where the manifest collects 6 in its files")


def test_the_suite_cost_entry_bounds_the_five_shards_summed_and_heaviest_seconds() -> None:
    """Codex's review of lane SPD2, item 1: K-P0-10's dated amendment of 2026-11-06 bounds both shard seconds.

    On f9be5138 the entry carried 1578bee's one-process `suite_seconds`
    and bounded neither five-shard key, so a value with both at 999,999 s
    was judged a PASS. Judged as on the quiet reference machine, either
    key past its bound is a FAIL now and the recorded value is not; the
    one-process key is gone from the rule and the record, and the entry's
    driver is the one that emits both keys (LANE SPD2 RULINGS 2 (2), 3 (1)).
    """
    entry = kpi_rules.entries_by_id(kpi_rules.load_ledger())["K-P0-10"]
    recorded = dict(entry["value_at"]["value"])
    assert "suite_seconds" not in entry["expected"] and "suite_seconds" not in recorded
    assert entry["driver"] == "tools/measurements/kpi_suite_shards.py --kpi"
    assert kpi_rules.judge(entry, recorded, seconds_count=True).word == kpi_rules.PASS
    for key in ("summed_shard_seconds", "heaviest_shard_seconds"):
        assert entry["key_kinds"][key] == "seconds_below", key
        assert kpi_rules.judge(entry, dict(recorded, **{key: 999_999.0}), seconds_count=True).word == kpi_rules.FAIL, key
    both = dict(recorded, summed_shard_seconds=999_999.0, heaviest_shard_seconds=999_999.0)
    assert kpi_rules.judge(entry, both, seconds_count=True).word == kpi_rules.FAIL
