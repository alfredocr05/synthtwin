"""The seams of release 40l's four lanes, each where two of them meet (landing 40l).

Lane FIXD1 (no question about a column answered by the tool; plan P4-D603), lane FIXE1 (long tables tied to their
patients; P4-D604), lane FIXF1 (dates keep their timing in every spelling, code columns keep their common codes;
P4-D605) and lane FIXG1 (no value fewer than 11 patients hold written in the twin as it stands, names of things not
asked; P4-D602) were built apart on release 40k's sealed head. Where two meet:

* FIXD1 x FIXG1: a column of names of things, which lane FIXG1 no longer asks "is this the patient number?", puts no
  question a person must answer, while the patient's own key does -- nobody at the keyboard, the run stops at the
  questions file with the key's question and no question about the names; answered in the file, it runs to the twin.
  A key written in words, which lane FIXG1 still asks, needs a person: a blank handed in at its question refuses the
  run and writes nothing (lane FIX-C1's rule beside lane FIXD1's).
* FIXF1 x FIXG1: the code columns lane FIXF1 now keeps -- procedure codes whose rare tail holds cells read as numbers
  out of range, diagnosis codes of ICD-9's shape beside V and E codes -- write in the twin drawn from the inside
  record no code fewer than 11 patients hold that holds a part few patients write (a code built wholly of common
  parts may come back, lane FIXG1's stated limit), and their common codes at their published counts.
* FIXE1 x FIXG1: a keyed laboratory table drawn by lane FIXE1's keyed zone writes no unit and no test fewer than 11
  patients hold, and two tests of a stay still move together.
* FIXF1 x FIXE1: a long table whose stays carry an admission and a discharge written `3/14/21 7:05` beside a time
  column of hours keeps both: no discharge before its admission (lane FIXF1's dates zone), and a falling test falls
  over the twin's own hours (lane FIXE1's time column, which the dates written in a layout do not take from it).

Every table is invented at run time by the standard library's `random` from a seed; nothing is committed. Counts
only.
"""

from __future__ import annotations

import collections
import csv
import datetime
import io
import json
import pathlib
import random

import pytest

import test_codes_common_values_kept as fixf1_codes
import test_fixd1_column_questions_need_a_person as fixd1
import test_long_tables_tied as fixe1
import test_names_of_things_not_asked as fixg1_names
from synthtwin import cli, contract, inside, inside_text, installation, parsing, results


def _places(folder: pathlib.Path) -> inside.Places:
    return inside.Places(pathlib.Path(folder, "installation", "synthtwin", "inside"), (), (),
                         installation.system_name(), ())


def _written(columns: "dict[str, list[str]]", path: pathlib.Path) -> None:
    names = list(columns)
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(names)
        for row in range(len(columns[names[0]])):
            writer.writerow([columns[name][row] for name in names])


def _twin_from_the_record(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, columns: "dict[str, list[str]]", stem: str,
    options: "list[str]",
) -> "dict[str, list[str]]":
    """`synthtwin twin` with the inside record written as on a person's computer; the twin's columns."""
    table = tmp_path / f"{stem}.csv"
    _written(columns, table)
    monkeypatch.setattr(cli, "_INSIDE_RECORD_SHIPPED", True)
    monkeypatch.setattr(inside, "default_places", lambda: _places(tmp_path))
    out = tmp_path / "out"
    out.mkdir()
    code = cli.main(["twin", f"{table}", "--out-dir", f"{out}", "--seed", "0", *options], small_tables_refused=True)
    assert code in (0, 3), code
    assert sorted(_places(tmp_path).private.glob(f"*{inside.SUFFIX}")), "no inside record was written"
    rows = list(csv.DictReader(io.StringIO((out / f"{stem}-twin.csv").read_text(encoding="utf-8"))))
    return {name: [row[name] for row in rows] for name in columns}


def _held_by(columns: "dict[str, list[str]]", person: str, name: str) -> "dict[str, set[str]]":
    held: "dict[str, set[str]]" = collections.defaultdict(set)
    for who, value in zip(columns[person], columns[name]):
        held[value].add(who)
    return held


def _rare_cells(real: "dict[str, list[str]]", twin: "dict[str, list[str]]", person: str, name: str) -> int:
    """The twin's cells of a column holding a real value of that column fewer than 11 of the table's patients hold."""
    held = _held_by(real, person, name)
    rare = {value for value in held if len(held[value]) < 11 and value.strip()}
    return sum(1 for cell in twin[name] if cell in rare)


def _rare_cells_with_a_rare_part(
    real: "dict[str, list[str]]", twin: "dict[str, list[str]]", person: str, name: str
) -> "tuple[int, int]":
    """The twin's cells holding a real value fewer than 11 patients hold, as (those holding a part -- a word or a
    number -- fewer than 11 patients write, or a detail; those built wholly of parts 11 patients or more write).

    Lane FIXG1's rule (plan P4-D602, rule (2) and limit (d)): a value few people hold is never written where something
    in it is rare or private; one built wholly of common parts is a combination of common values, which the twin may
    write as it writes any -- a code `L10.0` one patient holds, its letter, its `10` and its `0` each written by
    hundreds."""
    held = _held_by(real, person, name)
    rare = {value for value in held if len(held[value]) < 11 and value.strip()}
    writers: "dict[str, set[str]]" = collections.defaultdict(set)
    for who, value in zip(real[person], real[name]):
        for part in inside_text._value_parts(value):
            writers[part].add(who)
    with_rare_part = common_parts = 0
    for cell in twin[name]:
        if cell not in rare:
            continue
        if inside_text._a_detail(cell) or [part for part in inside_text._value_parts(cell) if len(writers[part]) < 11]:
            with_rare_part += 1
        else:
            common_parts += 1
    return with_rare_part, common_parts


# -- FIXD1 x FIXG1: the question gate beside the patient question lane FIXG1 changed ------------------------------------


def test_a_column_of_names_of_things_puts_no_question_a_person_must_answer(tmp_path: pathlib.Path) -> None:
    """Nobody at the keyboard, the owner's rule on: the twin stops at the questions file with the patient key's
    question open and NO question about the 1,500 diagnosis names (lane FIXG1: a column of names of things is not
    asked "is this the patient number?"); answered in the file, the run goes to the twin with nobody there.

    MUTANT: `asking._names_of_things` always False (release 40k) -- the names' question is open in the file."""
    table = fixg1_names._table(tmp_path / "things")
    result, said = fixd1._unattended(["twin", f"{table}"])
    assert result.verdict == results.REFUSED, said[-2000:]
    assert "QUESTIONS ABOUT YOUR COLUMNS NEED A PERSON" in said
    questions = fixd1._questions_path(table)
    open_now = fixd1._open_column_questions(questions)
    assert "patient_key" in open_now, open_now
    assert "diagnosis_name" not in open_now, open_now
    assert "'diagnosis_name'" not in said
    # ...answered in the file, round by round where the answers raise more, with nobody at the keyboard.
    for _round in range(4):
        assert fixd1._answer_every_open(questions) > 0
        again, said = fixd1._unattended(["twin", f"{table}", "--replace", "--answers", f"{questions}"])
        assert "diagnosis_name" not in fixd1._open_column_questions(questions)
        if again.verdict != results.REFUSED:
            break
    assert again.verdict in (results.NO_MISS, results.MISSED), said[-2000:]
    assert (fixd1._folder(table) / "visits-twin.csv").is_file()
    document = json.loads(questions.read_text(encoding="utf-8"))
    assert not [entry for _section, entry in contract.answer_entries(document) if entry.get("column") == "diagnosis_name"
                and _section != "answered_before"]


def _worded_keys(folder: pathlib.Path) -> pathlib.Path:
    """20,000 visits of 1,250 patients keyed by a key written in words (`participant AB registry`), each visit's
    diagnosis named; nobody said which column is the patient."""
    draw = random.Random(20261215)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "visits.csv"
    letters = "ABCDEFGHJKLMNPQRSTUVWXYZ"
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["registry_entry", "diagnosis_name"])
        for who in range(1_250):
            key = f"participant {letters[who % 24]}{letters[who // 24 % 24]}{who // 576} registry"
            for _visit in range(16):
                writer.writerow([key, draw.choice(fixg1_names._MANY_THINGS)])
    return path


def test_a_key_written_in_words_still_needs_a_person(tmp_path: pathlib.Path) -> None:
    """A key written in words is asked as before (lane FIXG1), so the gate holds the run for it (lane FIXD1), and a
    blank line handed in at its question at the keyboard refuses the run with nothing written (lane FIX-C1).

    MUTANT: the frame of a key written in words not read (`asking.THINGS_FRAME_SHARE_TENTHS` past ten) -- the key is
    read as names of things and no question about it is open."""
    table = _worded_keys(tmp_path / "worded")
    result, said = fixd1._unattended(["twin", f"{table}"])
    assert result.verdict == results.REFUSED, said[-2000:]
    open_now = fixd1._open_column_questions(fixd1._questions_path(table))
    assert "registry_entry" in open_now, open_now
    blank_folder = tmp_path / "blank"
    blank_folder.mkdir()
    copy = blank_folder / "visits.csv"
    copy.write_bytes(table.read_bytes())
    refused, said = fixd1._unattended(["twin", f"{copy}"], ask=[""])
    assert refused.verdict == results.REFUSED, said[-2000:]
    assert results.exit_code(refused) == 1
    assert "'registry_entry'" in said, said[-2000:]
    made = fixd1._folder(copy)
    assert not made.exists() or not [one for one in made.iterdir() if one.name.endswith(("-profile.json", "-twin.csv"))]


# -- FIXF1 x FIXG1: the code columns lane FIXF1 keeps write no code fewer than 11 patients hold ------------------------


def test_procedure_codes_kept_with_their_stragglers_write_no_rare_code(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`synthtwin twin --code proc_codes` drawn from the inside record: every common code at its published count and
    cells read as numbers out of range (lane FIXF1), and no code fewer than 11 patients hold that holds a part fewer
    than 11 patients write -- the out-of-range spellings, a figure, `E` and five figures, among them -- written as it
    stands (lane FIXG1). A rare code built wholly of common parts may be written (lane FIXG1's stated limit (d) of
    plan P4-D602; measured by the landing: 29 twin cells, each a code one patient holds, of the pool's 7,800-odd).

    MUTANT: the text zone's filter and the last guard off (`inside_text._rare_hit` False, `cli.RARE_VALUES_GUARDED`
    False) -- codes holding a rare part reach the twin."""
    real = fixf1_codes._procedures(6)
    twin = _twin_from_the_record(tmp_path, monkeypatch, real, "procedures",
                                 ["--person", "patient_key", "--code", "proc_codes"])
    held = _held_by(real, "patient_key", "proc_codes")
    common = {code for code in held if len(held[code]) >= 11}
    real_rows = collections.Counter(real["proc_codes"])
    twin_rows = collections.Counter(twin["proc_codes"])
    assert {code: twin_rows[code] for code in common} == {code: real_rows[code] for code in common}
    assert fixf1_codes._out_of_range(twin["proc_codes"]) >= fixf1_codes._out_of_range(real["proc_codes"]) > 0
    with_rare_part, common_parts = _rare_cells_with_a_rare_part(real, twin, "patient_key", "proc_codes")
    assert with_rare_part == 0, (with_rare_part, common_parts)
    assert common_parts < 0.01 * len(twin["proc_codes"]), common_parts


def test_diagnosis_codes_kept_unasked_write_no_rare_code(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """ICD-9 codes beside V and E codes under a name that says a diagnosis, kept unasked (lane FIXF1), drawn from the
    inside record: no code fewer than 11 patients hold in the twin (lane FIXG1), the common codes present."""
    real = fixf1_codes._diagnoses("diagnosis_codes", 3)
    twin = _twin_from_the_record(tmp_path, monkeypatch, real, "diagnoses", ["--person", "patient_key"])
    held = _held_by(real, "patient_key", "diagnosis_codes")
    common = {code for code in held if len(held[code]) >= 11}
    assert common and common <= set(twin["diagnosis_codes"])
    assert _rare_cells(real, twin, "patient_key", "diagnosis_codes") == 0


# -- FIXE1 x FIXG1: the keyed zone's twin writes no label fewer than 11 patients hold ----------------------------------


def _labs_with_rare_labels(seed: int) -> "dict[str, list[str]]":
    """Lane FIXE1's keyed laboratory table (1,400 stays) with a unit four stays hold and a test three stays had."""
    real = fixe1._labs(1400, seed)
    stays = sorted(set(real["stay"]))
    rare_unit = set(stays[:4])
    rare_test = set(stays[10:13])
    seen: "set[str]" = set()
    for row in range(len(real["stay"])):
        stay = real["stay"][row]
        if stay in rare_unit:
            real["unit"][row] = "annex"
        if stay in rare_test and stay not in seen:
            real["test"][row] = "ZZQ"
            seen.add(stay)
    real["pid"] = real.pop("stay")
    return real


def test_a_keyed_table_s_twin_writes_no_unit_or_test_few_patients_hold(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Lane FIXE1's keyed zone draws the twin of a laboratory table; a unit four stays hold and a test three stays had
    are written nowhere in it (lane FIXG1), and two tests of a stay still move together (lane FIXE1)."""
    real = _labs_with_rare_labels(12)
    twin = _twin_from_the_record(tmp_path, monkeypatch, real, "labs", ["--person", "pid"])
    assert "annex" not in twin["unit"] and "ZZQ" not in twin["test"]
    assert _rare_cells(real, twin, "pid", "unit") == 0 and _rare_cells(real, twin, "pid", "test") == 0
    for cells in (real, twin):
        cells["stay"] = cells["pid"]

    def tie(cells: "dict[str, list[str]]") -> float:
        first, second = fixe1._stay_means(cells, "AAA"), fixe1._stay_means(cells, "BBB")
        both = sorted(set(first) & set(second))
        return fixe1._spearman([first[key] for key in both], [second[key] for key in both])

    assert tie(twin) > 0.7 * tie(real), (tie(twin), tie(real))


# -- FIXF1 x FIXE1: dates written in a layout beside the table's own time column ----------------------------------------


def _laid(moment: datetime.datetime) -> str:
    return f"{moment.month}/{moment.day}/{moment.year % 100:02d} {moment.hour}:{moment.minute:02d}"


def _labs_with_stay_dates(seed: int) -> "dict[str, list[str]]":
    """Lane FIXE1's keyed laboratory table with each stay's admission and discharge written `3/14/21 7:05`, the
    discharge one to fourteen days after the admission."""
    real = fixe1._labs(1400, seed)
    draw = random.Random(f"landing-40l-stays-{seed}")
    first = datetime.datetime(2018, 1, 1)
    dates: "dict[str, tuple[str, str]]" = {}
    for stay in sorted(set(real["stay"])):
        admitted = first + datetime.timedelta(days=draw.randint(0, 1400), hours=draw.randint(0, 23),
                                              minutes=draw.randint(0, 59))
        left = admitted + datetime.timedelta(days=draw.randint(1, 14), hours=draw.randint(0, 12))
        dates[stay] = (_laid(admitted), _laid(left))
    real["admitted"] = [dates[stay][0] for stay in real["stay"]]
    real["went_home"] = [dates[stay][1] for stay in real["stay"]]
    real["pid"] = real.pop("stay")
    return real


def _moment(cell: str) -> "datetime.datetime | None":
    found = parsing.parse_datetime(cell, "layout {M}/{D}/{YY} {H}:{MI}")
    return None if found is None else datetime.datetime.fromisoformat(found[0])


def test_dates_in_a_layout_and_the_time_column_hold_together(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A keyed laboratory table whose stays carry an admission and a discharge written `3/14/21 7:05` beside its
    hours: the twin discharges no stay before its admission (lane FIXF1's dates zone reads the layout), and test DDD
    falls over the twin's own hours within a stay (lane FIXE1's time column stays the keyed zone's axis).

    MUTANT: `inside_dates.LAYOUTS_READ` off -- the two dates drawn apart, about half the rows gone home first."""
    real = _labs_with_stay_dates(12)
    twin = _twin_from_the_record(tmp_path, monkeypatch, real, "stays",
                                 ["--person", "pid", "--century", "admitted=1969", "--century", "went_home=1969"])
    read = [(_moment(a), _moment(d)) for a, d in zip(twin["admitted"], twin["went_home"])]
    both = [(a, d) for a, d in read if a is not None and d is not None]
    assert len(both) > 0.9 * len(read)
    assert sum(1 for a, d in both if d < a) == 0
    for cells in (real, twin):
        cells["stay"] = cells["pid"]

    def slope(cells: "dict[str, list[str]]") -> float:
        by: "dict[str, list[tuple[float, float]]]" = {}
        for row in range(len(cells["test"])):
            if cells["test"][row] == "DDD":
                by.setdefault(cells["stay"][row], []).append((float(cells["hours"][row]), float(cells["result"][row])))
        sxy = sxx = 0.0
        for pairs in by.values():
            mean_t = sum(t for t, _v in pairs) / len(pairs)
            mean_v = sum(v for _t, v in pairs) / len(pairs)
            sxy += sum((t - mean_t) * (v - mean_v) for t, v in pairs)
            sxx += sum((t - mean_t) * (t - mean_t) for t, _v in pairs)
        return sxy / sxx

    assert slope(real) < -0.015 and slope(twin) < 0.5 * slope(real), (slope(twin), slope(real))
    records = sorted(_places(tmp_path).private.glob(f"*{inside.SUFFIX}"))
    zones = inside.load_record(records[0])["zones"]
    assert zones["keyed"]["axis"] == "number" and zones["keyed"]["anchor"] == "hours", (
        zones["keyed"]["axis"], zones["keyed"]["anchor"])
