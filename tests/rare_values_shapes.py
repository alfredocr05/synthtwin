"""Invented tables for lane FIXG1's sweep: label, code, text and keyed columns beside values one to ten people hold.

Round 3 of the public-data trials (class G4) found the tool's rule -- a value fewer than 11 people hold is never
written -- broken in the twin for label columns the person released. These seeded tables hold, in every kind of
column the twin writes as labels, values many people hold beside values one to ten people hold (some of those on 11
rows or more, as a device one patient keeps for a fortnight is), some of them holding a date, a long run of figures
or a telephone-like number inside the words. `long_table` is several rows a person with the person column declared;
`one_row_table` is one row a person with no person column. `run` describes a table through the command with nobody
at the keyboard, answers every question as a physician who trusts the codebook would (each label `no` at its Safe
Harbor question, a code `code`, a keyed value `keep`), and generates the twin with the inside record on. `rare_cells`
counts the twin cells holding a real value fewer than 11 people hold. Nothing here reads a real table.
"""

from __future__ import annotations

import contextlib
import csv
import io
import json
import pathlib
import random
import typing

from synthtwin import cli, contract, inside, installation, parsing

ROWS = 20_000
PEOPLE = 1_250
ROWS_A_PERSON = 16
FLOOR = 11

_DEVICES = [f"{kind} {gauge}G {side} {limb}" for kind in ("Peripheral IV", "Arterial line", "PICC")
            for gauge in (18, 20, 22) for side in ("Left", "Right") for limb in ("Arm", "Hand")][:30]
_MEDICINES = [f"{name} {dose} mg" for name in ("propofol", "fentanyl", "rocuronium", "ondansetron", "cefazolin",
                                            "glycopyrrolate", "midazolam", "ketamine", "labetalol", "esmolol")
          for dose in (1, 2, 5, 10)]
_CODES = [f"{1000 + 37 * k}-{k % 10}" for k in range(25)]
_UNITS = ["mg", "mcg", "mL", "units", "mmol/L", "g/dL"]
_NOTES = ["tolerated procedure well", "no complications noted", "patient stable on arrival",
          "airway secured without difficulty", "lines flushed and patent", "family updated at bedside"]
_TESTS = ["sodium", "potassium", "chloride", "glucose", "creatinine", "hemoglobin", "hematocrit", "platelets",
          "urea", "albumin"]
_RANGES = {"sodium": (130.0, 150.0), "potassium": (3.0, 5.5), "chloride": (95.0, 112.0), "glucose": (70.0, 250.0),
           "creatinine": (0.5, 3.0), "hemoglobin": (8.0, 16.0), "hematocrit": (25.0, 48.0),
           "platelets": (100.0, 400.0), "urea": (5.0, 60.0), "albumin": (2.5, 5.0)}
_DIAGNOSES = [f"Common condition {chr(65 + k // 26)}{chr(65 + k % 26)}" for k in range(50)]

# The kind each column is answered as (the codebook's word).
LABEL, CODE, TEXT, NUMBER_CODE, KEY, VALUE = "label", "code", "text", "number code", "key", "value"


def rare_values(prefix: str, count: int) -> "list[str]":
    """Spellings one to ten people hold: plain, holding a date, a long run of figures or a telephone-like number."""
    out: "list[str]" = []
    for k in range(count):
        shape = k % 5
        if shape == 0:
            out += [f"{prefix} rare {k:03d} placed {1 + k % 12:02d}/{1 + k % 28:02d}/2019"]
        elif shape == 1:
            out += [f"{prefix} rare {k:03d} lot {4400000 + 37 * k}"]
        elif shape == 2:
            out += [f"{prefix} rare {k:03d} call 319-555-{1000 + k:04d}"]
        else:
            out += [f"{prefix} rare item {k:03d} variant {chr(97 + k % 26)}"]
    return out


def long_table() -> "tuple[list[str], list[list[str]], dict[str, object]]":
    """20,000 rows of 1,250 people, 16 rows each: labels, a code, a unit, free text, a label fixed a person, a number code
    and a keyed pair, each holding values many people hold beside values one to ten hold."""
    draw = random.Random(20261214)
    owner = [who for who in range(PEOPLE) for _row in range(ROWS_A_PERSON)]
    rows_of: "dict[int, list[int]]" = {}
    for row, who in enumerate(owner):
        rows_of.setdefault(who, []).append(row)

    def column(common: "list[str]", rare: "list[str]") -> "list[str]":
        cells = [draw.choice(common) for _row in range(ROWS)]
        for k, value in enumerate(rare):
            for who in draw.sample(range(PEOPLE), 1 + k % 10):
                for row in rows_of[who][:(12 if k % 2 == 0 else 1)]:
                    cells[row] = value
        return cells

    device = column(_DEVICES, rare_values("Device", 120))
    drug = column(_MEDICINES, [f"rare drug {k:02d} {5 * k} mg" for k in range(40)])
    code = column(_CODES, [f"{9000 + 13 * k}-{k % 10}" for k in range(15)])
    unit = column(_UNITS, ["mmol/kg/h", "drops/min", "puffs"])
    notes = [f"{draw.choice(_NOTES)}; {draw.choice(_NOTES)}" for _row in range(ROWS)]
    for k, value in enumerate(rare_values("Note", 60)):
        for who in draw.sample(range(PEOPLE), 1 + k % 10):
            for row in rows_of[who][:(12 if k % 2 == 0 else 1)]:
                notes[row] = value
    fixed = ["U" if who < 6 else ("F" if who % 2 else "M") for who in owner]
    disposition = [str(draw.choice((1, 2, 3, 6))) for _row in range(ROWS)]
    for k in range(7):
        for who in draw.sample(range(PEOPLE), 1 + k):
            for row in rows_of[who][:12]:
                disposition[row] = str(40 + k)
    tests = [draw.choice(_TESTS) for _row in range(ROWS)]
    for k, value in enumerate(["rare assay alpha", "rare assay beta", "rare assay gamma", "rare assay delta"]):
        for who in draw.sample(range(PEOPLE), 2 + 2 * k):
            for row in rows_of[who][:6]:
                tests[row] = value
    results = []
    for test in tests:
        low, high = _RANGES[test] if test in _RANGES else (1.0, 9.0)
        results += [f"{draw.uniform(low, high):.1f}"]
    header = ["patient_key", "device_label", "drug_name", "lab_code", "dose_units", "note_words", "fixed_group", "disp_code",
              "test_label", "test_result"]
    columns = [device, drug, code, unit, notes, fixed, disposition, tests, results]
    rows = [[f"P{100000 + owner[row]}"] + [cells[row] for cells in columns] for row in range(ROWS)]
    kinds = {"device_label": LABEL, "drug_name": LABEL, "lab_code": CODE, "dose_units": LABEL, "note_words": TEXT,
             "fixed_group": LABEL, "disp_code": NUMBER_CODE, "test_label": KEY, "test_result": VALUE}
    return header, rows, {"person": "patient_key", "declared": ["--person", "patient_key"], "kinds": kinds}


def one_row_table() -> "tuple[list[str], list[list[str]], dict[str, object]]":
    """20,000 rows, one a person, no person column: a long tail of diagnoses, an ethnicity with two levels five and
    eight people hold, five-figure procedure codes with a long tail, and a comment with whole sentences few write."""
    draw = random.Random(20261215)
    diagnosis = [draw.choice(_DIAGNOSES) for _row in range(ROWS)]
    spots = list(range(ROWS))
    draw.shuffle(spots)
    at = 0
    for k, value in enumerate(rare_values("Diagnosis", 300)):
        for _n in range(1 + k % 10):
            diagnosis[spots[at]] = value
            at += 1
    ethnicity = [draw.choice(("Group A", "Group B", "Group C", "Group D", "Group E")) for _row in range(ROWS)]
    for value, held in (("Group F", 5), ("Group G", 8)):
        for _n in range(held):
            ethnicity[spots[at]] = value
            at += 1
    procedure = [str(draw.choice([10000 + 211 * k for k in range(40)])) for _row in range(ROWS)]
    for k in range(200):
        for _n in range(1 + k % 10):
            procedure[spots[at % ROWS]] = str(60000 + 7 * k)
            at += 1
    comment = [draw.choice(_NOTES) for _row in range(ROWS)]
    for k, value in enumerate(rare_values("Comment", 80)):
        for _n in range(1 + k % 10):
            comment[spots[at % ROWS]] = value
            at += 1
    ages = [str(draw.randint(18, 89)) for _row in range(ROWS)]
    header = ["age_in_years", "diagnosis", "ethnicity", "procedure_code", "comment"]
    rows = [[ages[row], diagnosis[row], ethnicity[row], procedure[row], comment[row]] for row in range(ROWS)]
    kinds = {"diagnosis": LABEL, "ethnicity": LABEL, "procedure_code": CODE, "comment": TEXT}
    return header, rows, {"person": None, "declared": [], "kinds": kinds}


def places(folder: pathlib.Path) -> inside.Places:
    """A private folder for the inside record under ``folder``, with no temporary root (a test's folder is one)."""
    return inside.Places(pathlib.Path(folder, "installation", "synthtwin", "inside"), (), (),
                         installation.system_name(), ())


def _chosen(entry: "dict[str, object]", kinds: "dict[str, str]") -> str:
    """The answer a physician who trusts the codebook types: a label names nobody, a code is a code, a keyed value
    is kept, a two-figure year is read 1969 to 2068."""
    offered = [f"{choice['answer']}" for choice in entry.get("answers_you_can_give", [])]  # type: ignore[union-attr]
    kind = kinds[f"{entry.get('column')}"] if f"{entry.get('column')}" in kinds else ""
    wanted = ["no", "code", "keep", "measurement", "1969-2068"]
    if kind == KEY:
        wanted = ["code", "no", "keep"]
    if kind == VALUE:
        wanted = ["measurement", "keep", "no"]
    for word in wanted:
        if word in offered:
            return word
    return offered[0] if offered else ""


def run(folder: pathlib.Path, shape: "tuple[list[str], list[list[str]], dict[str, object]]",
        seed: int = 0) -> "dict[str, object]":
    """Profile with nobody at the keyboard, answer every question put round by round, generate at ``seed`` with the
    inside record on (the caller points `inside.default_places` at `places(folder)`). Returns the exits, the answers,
    the real and twin tables and the description."""
    header, rows, spec = shape
    folder.mkdir(parents=True, exist_ok=True)
    table = folder / "sweep.csv"
    with open(table, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)
    out = folder / "out"
    out.mkdir(exist_ok=True)
    questions = out / "sweep-questions.json"
    declared = [f"{each}" for each in spec["declared"]]  # type: ignore[attr-defined]
    kinds = spec["kinds"]
    assert isinstance(kinds, dict)
    exits: "list[int]" = []
    answers: "list[tuple[str, str]]" = []
    asked = cli._there_is_somebody_to_ask
    cli._there_is_somebody_to_ask = lambda: False
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            exits += [cli.main(["profile", f"{table}", "--out-dir", f"{out}", "--replace"] + declared)]
            for round_ in range(6):
                if not questions.is_file():
                    break
                document = json.loads(questions.read_text(encoding="utf-8"))
                open_ = [entry for entry in document.get("asked", []) if not f"{entry.get('your_answer') or ''}"]
                if not open_:
                    break
                for entry in open_:
                    entry["your_answer"] = _chosen(entry, kinds)
                    answers += [(f"{entry.get('column')}", f"{entry['your_answer']}")]
                given = folder / f"answers-{round_ + 1}.json"
                given.write_text(json.dumps(document), encoding="utf-8", newline="\n")
                exits += [cli.main(["profile", f"{table}", "--out-dir", f"{out}", "--replace", "--replace-description",
                                    "--answers", f"{given}"] + declared)]
            exits += [cli.main(["generate", f"{out / 'sweep-profile.json'}", "--out-dir", f"{out}", "--seed",
                                f"{seed}", "--replace"])]
    finally:
        cli._there_is_somebody_to_ask = asked
    with open(out / "sweep-twin.csv", encoding="utf-8", newline="") as handle:
        twin = list(csv.reader(handle))
    return {"exits": exits, "answers": answers, "header": header, "real": rows, "twin": twin, "spec": spec,
            "profile": json.loads((out / "sweep-profile.json").read_text(encoding="utf-8")),
            "report": (out / "sweep-twin-report.txt").read_text(encoding="utf-8")}


def twin_drawn(path: str, record: object, seed: int) -> "typing.Any":
    """The finished twin of the description `run` left at ``path``, drawn beside ``record`` (None: from the description
    alone)."""
    return cli._twin_drawn(path, contract.load_profile(path), record, seed)[0]


def rare_cells(result: "dict[str, object]", column: str) -> "tuple[int, int, int]":
    """For one column: its twin cells holding a real value fewer than `FLOOR` people hold (each row its own person
    where the table names none), the different such values, and its twin cells holding a real value `FLOOR` people or
    more hold.

    A VALUE IS COUNTED AS THE RULE COUNTS IT (landing 40m): its level, letter case and the spaces at its ends folded
    (`parsing.folded`), as the description counts one and as the rare zone's filter reads it
    (`inside_text.rare_values_entry`). A spelling of a value the floor's people hold -- in another case, or with a
    space at an end -- is a spelling of a common value, which the description publishes as a variant of its level; it
    was counted rare when cells were matched as written (the public rerun of release 40l: 30, 55 and 692 such cells)."""
    header = result["header"]
    real = result["real"]
    twin = result["twin"]
    spec = result["spec"]
    assert isinstance(header, list) and isinstance(real, list) and isinstance(twin, list) and isinstance(spec, dict)
    place = header.index(column)
    person = spec["person"]
    held: "dict[str, set[object]]" = {}
    for at, row in enumerate(real):
        value = row[place]
        if value.strip():
            held.setdefault(parsing.folded(value), set()).add(row[header.index(person)] if person else at)
    few = {value for value in held if len(held[value]) < FLOOR}
    twin_place = twin[0].index(column)
    cells = [parsing.folded(row[twin_place]) for row in twin[1:]]
    hits = [cell for cell in cells if cell in few]
    common = sum(1 for cell in cells if cell in held and cell not in few)
    return len(hits), len(set(hits)), common
