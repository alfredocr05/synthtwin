"""Gate file of lane FIXF1 (class G3 of the third public-data round): a released code column keeps its common codes.

WHAT WAS BROKEN (release 40k, measured on a perioperative record with the careful physician's answers of the round):
a column of codes with a long tail -- most of its codes held by fewer than 11 patients -- was made up whole, its
common codes with it, where the floor's pool should have kept every code 11 patients or more hold and pooled the rest:

* a past history's and a visit's diagnosis codes, ICD-9 written `401.9` beside `V45.81`, read as numbers with labels,
  a reading the pool counted in people never took: 438 and 279 codes held by 11 patients or more (68 and 64 per cent
  of the rows) were made up with the rest, every condition 0 per cent of the twin's patients;
* a billing record's procedure codes, released at the Safe Harbor question: 23 cells of five rare ICD-10-PCS codes (a
  figure, `E` and five figures) read as numbers too large to hold, no stand-in could pay that class, and the pool was
  refused -- the whole column held.

WHAT IS HELD (each clause red on release 40k's code and on its mutant, lane FIXF1's report):

* ICD-9 diagnosis codes read as numbers with labels, under a name that says a diagnosis, keep their codes 11 patients
  or more hold with their counts and pool the rest, never naming one, with nothing asked (the owner's ruling Q3 (b)
  of 2026-12-08) (mutant: `profile.CODES_BESIDE_NUMBERS_POOLED` off);
* the same codes under a neutral name stay held with no answer, and are pooled once the person answers `no` at their
  Safe Harbor question (the person's release) (mutant: the same);
* a released code column whose rare tail holds cells read as numbers out of range is pooled: its common codes kept,
  its count of such cells kept by a level of their own; through `synthtwin twin` the twin writes every common code at
  its published count and cells read as numbers out of range (mutant: `profile.STRAGGLERS_POOLED` off). What the
  inside record writes again in the pooled cells (rare real values, the orchestrator's decision 1 of 2026-12-09) is
  the privacy lane's to judge and is not asserted here.

Every table here is drawn by the standard library's `random` from a seed, at run time; nothing is committed. The
codes are invented in the shapes of the code systems named; none is meant as a real patient's.
"""

from __future__ import annotations

import collections
import csv
import io
import json
import pathlib
import random

import pytest

import test_levels_few_people_hold as pl
from synthtwin import cli, inside, installation, parsing, profile, taxonomy

PATIENTS = 2000
COMMON = 40


def _icd9(k: int) -> str:
    """An invented code of ICD-9's shape: three figures and two after a point, one code in twenty a `V` or an `E`
    code (so a column of them reads as numbers beside labels, as a record's past history does)."""
    if k % 20 == 4:
        return f"V{10 + k % 80:02d}.{k % 10}{k // 800 % 10}" if (k // 20) % 2 else f"E{800 + k % 190:03d}.{k // 190 % 10}"
    return f"{100 + k % 900:03d}.{k // 900 % 100:02d}"


def _diagnoses(name: str, seed: int) -> "dict[str, list[str]]":
    """2,000 patients of ten rows each: on each row a code, a common one (40 codes, each on many patients) six times
    in ten, else a rare one each held by one or two patients; read as numbers beside labels. Three patients hold one
    more `V` code on all their rows: 30 rows, which publish it in rows, of three people, so the count in people holds
    the column (as a record's past history repeats a patient's code)."""
    draw = random.Random(seed)
    common = sorted({_icd9(k) for k in range(COMMON)})
    rare_next = 1000
    person: "list[str]" = []
    codes: "list[str]" = []
    for who in range(PATIENTS):
        for _row in range(10):
            person += [f"P{100000 + who}"]
            if who < 3:
                codes += ["V99.99"]
            elif draw.random() < 0.6:
                codes += [common[draw.randrange(len(common))]]
            else:
                if draw.random() < 0.2 and rare_next > 1000:
                    codes += [_icd9(draw.randrange(1000, rare_next))]
                else:
                    codes += [_icd9(rare_next)]
                    rare_next += 1
    return {"patient_key": person, name: codes}


def _people_holding(columns: "dict[str, list[str]]", name: str) -> "dict[str, set[str]]":
    held: "dict[str, set[str]]" = collections.defaultdict(set)
    for who, code in zip(columns["patient_key"], columns[name]):
        held[code].add(who)
    return held


def _described(columns: "dict[str, list[str]]", **more: object) -> "dict[str, object]":
    """The description under the command's rules, the patient named."""
    return profile.build_document(  # type: ignore[no-any-return]
        pl._pool_table(columns), taxonomy.Settings(), ["patient_key"], subjects=["patient_key"], top_code=True,
        **more,  # type: ignore[arg-type]
    )


def _kept_and_pooled(block: "dict[str, object]", columns: "dict[str, list[str]]", name: str) -> None:
    """The block publishes exactly the codes 11 patients or more hold, each with its rows, and pools the rest, naming
    none of them."""
    held = _people_holding(columns, name)
    common = {code for code in held if len(held[code]) >= 11}
    rare = {code for code in held if len(held[code]) < 11}
    assert block["role"] in ("categorical", "long_tail_labels"), block["role"]
    levels = typing_levels(block)
    assert {label for label, _count in levels} == {parsing.folded(code) for code in common}
    rows = collections.Counter(parsing.folded(code) for code in columns[name])
    assert all(count == rows[label] for label, count in levels), levels[:5]
    assert block["suppressed_levels"] == len(rare)
    said = json.dumps(block)
    assert not [code for code in rare if f'"{code}"' in said]


def typing_levels(block: "dict[str, object]") -> "list[tuple[str, int]]":
    levels = block["levels"] if "levels" in block else []
    assert isinstance(levels, list)
    return [(f"{entry['label']}", int(entry["count"])) for entry in levels]


# -- diagnosis codes read as numbers with labels ------------------------------------------------------------------------


def test_diagnosis_codes_beside_v_and_e_codes_keep_their_common_codes_unasked() -> None:
    """ICD-9 codes under the name `diagnosis_codes`, read as numbers with labels: every code 11 or more patients hold
    kept with its rows, the rest pooled, none named, nothing asked. RED on release 40k (the column held whole, role
    `identifier`) and with `CODES_BESIDE_NUMBERS_POOLED` off."""
    columns = _diagnoses("diagnosis_codes", 3)
    block = pl._block_of(_described(columns), "diagnosis_codes")
    _kept_and_pooled(block, columns, "diagnosis_codes")


def test_the_same_codes_under_a_neutral_name_wait_for_the_person() -> None:
    """Under `item_ref`, with no answer, the column stays held as on release 40k (no pool made with no answer);
    answered `no` at its Safe Harbor question it keeps its common codes. RED on release 40k for the answered case."""
    columns = _diagnoses("item_ref", 4)
    held = pl._block_of(_described(columns), "item_ref")
    assert held["role"] == taxonomy.ROLE_IDENTIFIER, held["role"]
    released = pl._block_of(_described(columns, safe_harbor_no=["item_ref"]), "item_ref")
    _kept_and_pooled(released, columns, "item_ref")


# -- a pool's cells read as numbers out of range ------------------------------------------------------------------------


def _procedures(seed: int) -> "dict[str, list[str]]":
    """2,000 patients of ten rows each: a procedure code, a common one (30 codes of a letter, two figures, a point
    and a figure) six times in ten, else a rare code each held by one or two patients, one rare code in forty written
    as a figure, `E` and five figures (which reads as a number too large to hold); three patients hold one more code
    on all their rows."""
    draw = random.Random(seed)
    common = [f"{'ABCDEFGHJK'[k % 10]}{10 + k:02d}.{k % 7}" for k in range(30)]
    person: "list[str]" = []
    codes: "list[str]" = []
    rare_next = 0
    for who in range(PATIENTS):
        for _row in range(10):
            person += [f"P{100000 + who}"]
            if who < 3:
                # ...three patients' one code on all their rows: 30 rows of three people, so the count in people
                # holds the column (a billing record repeats a patient's code), and its pool is counted in people.
                codes += ["Z99.9"]
                continue
            if draw.random() < 0.6:
                codes += [common[draw.randrange(len(common))]]
                continue
            rare_next += 1
            if rare_next % 40 == 0:
                codes += [f"{rare_next % 9 + 1}E{10000 + rare_next}"]
            else:
                codes += [f"{'LMNPQRSTUW'[rare_next % 10]}{rare_next % 100:02d}.{rare_next // 100}"]
    return {"patient_key": person, "proc_codes": codes}


def _out_of_range(cells: "list[str]") -> int:
    return sum(1 for cell in cells if parsing.classify_number(cell) == parsing.NUMBER_OUT_OF_RANGE)


def test_a_released_code_column_whose_tail_reads_out_of_range_keeps_its_common_codes() -> None:
    """The procedure codes declared codes: pooled, every common code kept with its rows, the cells read as numbers
    out of range counted as the table holds them. RED on release 40k (the pool refused, the column held whole) and
    with `STRAGGLERS_POOLED` off."""
    columns = _procedures(5)
    assert _out_of_range(columns["proc_codes"]) > 0
    block = pl._block_of(_described(columns, forced_codes=["proc_codes"]), "proc_codes")
    _kept_and_pooled(block, columns, "proc_codes")
    assert block["n_out_of_range"] == _out_of_range(columns["proc_codes"])


def _places(folder: pathlib.Path) -> inside.Places:
    return inside.Places(pathlib.Path(folder, "installation", "synthtwin", "inside"), (), (),
                         installation.system_name(), ())


def test_through_the_twin_command_the_common_codes_come_back_at_their_counts(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`synthtwin twin --code proc_codes`: the twin writes every common code at its published count (the rows of the
    real table) and cells read as numbers out of range. RED on release 40k (no common code in the twin: the column
    made up whole)."""
    columns = _procedures(6)
    text = io.StringIO()
    writer = csv.writer(text, lineterminator="\n")
    writer.writerow(["patient_key", "proc_codes"])
    for who, code in zip(columns["patient_key"], columns["proc_codes"]):
        writer.writerow([who, code])
    table = tmp_path / "procedures.csv"
    table.write_text(text.getvalue(), encoding="utf-8", newline="\n")
    monkeypatch.setattr(cli, "_INSIDE_RECORD_SHIPPED", True)
    monkeypatch.setattr(inside, "default_places", lambda: _places(tmp_path))
    out = tmp_path / "out"
    out.mkdir()
    code = cli.main(["twin", f"{table}", "--out-dir", f"{out}", "--seed", "1", "--person", "patient_key",
                     "--code", "proc_codes"], small_tables_refused=True)
    assert code in (0, 3), code
    twin = [row["proc_codes"] for row in csv.DictReader(io.StringIO((out / "procedures-twin.csv").read_text(
        encoding="utf-8")))]
    held = _people_holding(columns, "proc_codes")
    common = {code for code in held if len(held[code]) >= 11}
    real_rows = collections.Counter(columns["proc_codes"])
    twin_rows = collections.Counter(twin)
    assert {code: twin_rows[code] for code in common} == {code: real_rows[code] for code in common}
    # (The rarer codes' cells: the description names none; what the inside record writes in them again is the
    # orchestrator's decision 1 of 2026-12-09 and the privacy lane's to judge, not this file's.)
    assert _out_of_range(twin) >= _out_of_range(columns["proc_codes"]) > 0


def test_the_description_s_own_twin_writes_the_stragglers(tmp_path: pathlib.Path) -> None:
    """The twin drawn from the description alone writes the pool's cells read as numbers out of range as their own
    level (method G10.3's `1e999`), as many as the column's published count, and every common code at its count.
    MUTANT: the generator paying no straggler class (`_with_pool_in_people` splitting as before) -- red."""
    columns = _procedures(7)
    document = _described(columns, forced_codes=["proc_codes"])
    block = pl._block_of(document, "proc_codes")
    twin = pl._twin_column(document, tmp_path, "proc_codes")
    assert _out_of_range(twin) == block["n_out_of_range"] == _out_of_range(columns["proc_codes"]) > 0
    held = _people_holding(columns, "proc_codes")
    real_rows = collections.Counter(columns["proc_codes"])
    twin_rows = collections.Counter(twin)
    assert {code: twin_rows[code] for code in held if len(held[code]) >= 11} == {
        code: real_rows[code] for code in held if len(held[code]) >= 11
    }


def _numbered_procedures(seed: int) -> "dict[str, list[str]]":
    """As `_procedures`, but every rare code a number of three figures (one in forty a figure, `E` and five figures),
    and the three patients' code on all their rows a number of four: the pool owes numbers and numbers out of range,
    and no word."""
    draw = random.Random(seed)
    common = [f"{'ABCDEFGHJK'[k % 10]}{10 + k:02d}.{k % 7}" for k in range(30)]
    person: "list[str]" = []
    codes: "list[str]" = []
    rare_next = 0
    for who in range(PATIENTS):
        for _row in range(10):
            person += [f"P{100000 + who}"]
            if who < 3:
                codes += ["9999"]
                continue
            if draw.random() < 0.8:
                codes += [common[draw.randrange(len(common))]]
                continue
            rare_next += 1
            codes += [f"{rare_next % 9 + 1}E{10000 + rare_next}" if rare_next % 40 == 0 else f"{100 + rare_next % 900}"]
    return {"patient_key": person, "proc_codes": codes}


def test_a_pool_of_numbers_and_stragglers_alone_is_loaded_and_written(tmp_path: pathlib.Path) -> None:
    """A pool whose held-back cells are numbers and numbers out of range, no word: the description names no start for
    words, and the loader's B4e check splits the pool as the profiler did, so the description loads and its twin
    writes both classes. MUTANT: B4e splitting as before (`_pool_walks_serve` reading every straggler row as a word,
    so it asks for a start of words) -- the description refused, red."""
    columns = _numbered_procedures(8)
    document = _described(columns, forced_codes=["proc_codes"])
    block = pl._block_of(document, "proc_codes")
    assert block["role"] in ("categorical", "long_tail_labels") and block["pool_in_people"]["word_from"] == ""
    twin = pl._twin_column(document, tmp_path, "proc_codes")
    assert _out_of_range(twin) == block["n_out_of_range"] > 0
