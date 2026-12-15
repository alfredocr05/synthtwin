"""The cap at 90 for ages over 89 reaches a key block's numbers only where something says they are ages (lane FIXG1,
plan P4-D602).

Round 3 of the public-data trials, class G6: on a perioperative laboratory table (a "which test" column beside a
"value" column), the rule for ages over 89 capped ten laboratory tests with no question -- every chloride result,
95 to 112, written as 90 (real median 105) -- because a key block puts no question and every block of numbers from 0
to 125 with one past 89 stood in the age reach. A key block is now in the age reach only where its key's name says
age, a cell names an age by a word or a unit, or its numbers read as a people's ages (`taxonomy.ages_by_their_values`:
the owner's rulings of 2026-12-12 and 2026-12-14, "the same age check as `n_` names"); real ages stay capped.

MUTANT: `profile.KEY_BLOCK_AGES_BY_VALUES` off (release 40k): the chloride block is capped and its twin writes 90.
"""

from __future__ import annotations

import contextlib
import csv
import io
import json
import pathlib
import random

import pytest

import rare_values_shapes as S
from synthtwin import cli, inside, profile

PEOPLE = 1_250
ROWS_A_PERSON = 16
# Each key with how its results are drawn: a chloride's, a white-cell count's with a few high results, the ages of a
# people under a key naming nothing, and ages under a key named so.
_KEYS = (("2075-0", "chloride"), ("6690-2", "white cells"), ("9917-4", "ages"), ("Age at visit", "ages"))


def _result(draw: random.Random, kind: str) -> str:
    if kind == "chloride":
        return f"{draw.randint(95, 112)}"
    if kind == "white cells":
        return f"{draw.uniform(3.0, 15.0):.1f}" if draw.random() > 0.01 else f"{draw.randint(90, 120)}"
    return f"{draw.randint(18, 99)}"


def _table() -> "tuple[list[str], list[list[str]]]":
    draw = random.Random(20261217)
    rows: "list[list[str]]" = []
    for who in range(PEOPLE):
        for row in range(ROWS_A_PERSON):
            key, kind = _KEYS[(who + row) % len(_KEYS)]
            rows += [[f"P{100000 + who}", key, _result(draw, kind)]]
    return ["patient_key", "test_code", "result"], rows


def _answered(entry: "dict[str, object]") -> str:
    offered = [f"{choice['answer']}" for choice in entry.get("answers_you_can_give", [])]  # type: ignore[union-attr]
    for word in ("keyed", "no", "code", "measurement", "keep"):
        if word in offered:
            return word
    return offered[0] if offered else ""


def _run(folder: pathlib.Path) -> "dict[str, object]":
    header, rows = _table()
    folder.mkdir(parents=True, exist_ok=True)
    table = folder / "keyed.csv"
    with open(table, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)
    out = folder / "out"
    out.mkdir(exist_ok=True)
    questions = out / "keyed-questions.json"
    declared = ["--person", "patient_key"]
    exits: "list[int]" = []
    asked = cli._there_is_somebody_to_ask
    cli._there_is_somebody_to_ask = lambda: False
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            exits += [cli.main(["profile", f"{table}", "--out-dir", f"{out}", "--replace"] + declared)]
            for round_ in range(6):
                document = json.loads(questions.read_text(encoding="utf-8")) if questions.is_file() else {}
                open_ = [entry for entry in document.get("asked", []) if not f"{entry.get('your_answer') or ''}"]
                if not open_:
                    break
                for entry in open_:
                    entry["your_answer"] = _answered(entry)
                given = folder / f"answers-{round_ + 1}.json"
                given.write_text(json.dumps(document), encoding="utf-8", newline="\n")
                exits += [cli.main(["profile", f"{table}", "--out-dir", f"{out}", "--replace", "--replace-description",
                                    "--answers", f"{given}"] + declared)]
            exits += [cli.main(["generate", f"{out / 'keyed-profile.json'}", "--out-dir", f"{out}", "--seed", "0",
                                "--replace"])]
    finally:
        cli._there_is_somebody_to_ask = asked
    with open(out / "keyed-twin.csv", encoding="utf-8", newline="") as handle:
        twin = list(csv.reader(handle))
    return {"exits": exits, "rows": rows, "twin": twin,
            "profile": json.loads((out / "keyed-profile.json").read_text(encoding="utf-8"))}


@pytest.fixture(scope="module")
def keyed(tmp_path_factory: pytest.TempPathFactory) -> "dict[str, object]":
    folder = tmp_path_factory.mktemp("keyed-ages")
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(cli, "_INSIDE_RECORD_SHIPPED", True)
        patch.setattr(inside, "default_places", lambda: S.places(folder))
        return _run(folder)


def _blocks(result: "dict[str, object]") -> "dict[str, dict[str, object]]":
    document = result["profile"]
    assert isinstance(document, dict)
    found: "dict[str, dict[str, object]]" = {}
    for column in document["columns"]:
        by_key = column.get("by_key")
        if isinstance(by_key, dict):
            for entry in by_key["key_blocks"]:
                found[f"{entry['key']}"] = entry["block"]
    return found


def _twin_values(result: "dict[str, object]", key: str) -> "list[float]":
    twin = result["twin"]
    assert isinstance(twin, list)
    out: "list[float]" = []
    for row in twin[1:]:
        # ...a key block is named by its level, folded (`Age at visit` is the block `age at visit`).
        if row[1].casefold() == key.casefold() and row[2].strip():
            try:
                out += [float(row[2])]
            except ValueError:
                continue
    return out


def test_a_key_block_of_laboratory_numbers_is_not_capped(keyed: "dict[str, object]") -> None:
    assert set(keyed["exits"]) <= {0, 3}, keyed["exits"]  # type: ignore[arg-type]
    blocks = _blocks(keyed)
    assert set(blocks) >= {"2075-0", "6690-2", "9917-4"}, sorted(blocks)
    assert "top_coded" not in blocks["2075-0"], "the chloride's results are no ages"
    assert "top_coded" not in blocks["6690-2"], "a white-cell count's few high results are no ages"
    chloride = _twin_values(keyed, "2075-0")
    assert chloride and sum(1 for value in chloride if value > 90) > 0.9 * len(chloride)
    assert max(chloride) <= 112 and min(chloride) >= 95


def test_ages_under_a_key_naming_nothing_or_named_so_stay_capped(keyed: "dict[str, object]") -> None:
    blocks = _blocks(keyed)
    assert blocks["9917-4"].get("top_coded") == 90
    named = [key for key in blocks if key.lower().startswith("age")]
    assert named and all(blocks[key].get("top_coded") == 90 for key in named), named
    for key in ["9917-4"] + named:
        values = _twin_values(keyed, key)
        assert values and max(values) <= 90, (key, max(values))


def test_the_rule_is_one_switch() -> None:
    assert profile.KEY_BLOCK_AGES_BY_VALUES is True
