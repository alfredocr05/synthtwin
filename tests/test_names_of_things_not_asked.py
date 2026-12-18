""""Is this the patient number?" is not put to a column of names of things (lane FIXG1, plan P4-D602).

Round 3 of the public-data trials, class G9: the per-column patient question was put to drug, operation and diagnosis
names and to the descriptions of billing codes, because many different values repeating is also what a patient number
does. A patient number is a key, a whole number, figures and marks, or a person's name; a name of a thing is words. A
column nine in ten or more of whose different values read as words that could name nobody (`asking._names_of_things`,
lane FIXB1's reader `profile._could_name_a_person`) is no longer asked; codes, keys, numbers, values holding a date or
a telephone number and persons' names are asked as before (HIPAA first).

MUTANT: `asking._names_of_things` always False (release 40k): the diagnosis names are asked.
"""

from __future__ import annotations

import contextlib
import csv
import io
import json
import pathlib
import random

import pytest

from synthtwin import asking, cli

_THINGS = [f"{first} {second}" for first in ("Essential", "Chronic", "Acute", "Benign", "Primary", "Secondary",
                                             "Mixed", "Unspecified", "Recurrent", "Severe")
           for second in ("hypertension", "kidney disease", "heart failure", "asthma", "migraine", "anemia",
                          "hypothyroidism", "osteoarthritis", "pneumonia", "cellulitis")]


_PERSONS = [f"{given} {family}" for given in ("John", "Mary", "James", "Linda", "Robert")
            for family in ("Smith", "Jones", "Brown", "Davis", "Miller", "Wilson", "Moore", "Taylor")]


_MEDICINES = [f"{drug} {dose} mg {form}" for drug in ("propofol", "fentanyl", "ondansetron", "cefazolin", "heparin",
                                                   "glycopyrrolate", "ketorolac", "midazolam", "rocuronium", "labetalol")
          for dose, form in ((10, "injection"), (20, "solution"), (40, "tablet"), (80, "emulsion"))]


@pytest.mark.parametrize("values, things", [
    (_THINGS, True),
    (_MEDICINES, True),
    # ...A KEY WRITTEN IN WORDS: one layout, a code alone apart -- asked as before (HIPAA first). MUTANT: the
    # layout not read (`THINGS_FRAME_SHARE_TENTHS` past ten): both read as names of things.
    ([f"participant {first}{second} registry" for first in "ABCDE" for second in "FGHJK"], False),
    ([f"propofol {dose} mg/mL emulsion" for dose in range(1, 40)], False),
    (_PERSONS, False),
    ([f"P{100000 + k}" for k in range(40)], False),
    ([f"E{k}.9" for k in range(10, 50)], False),
    ([f"{k}" for k in range(1000, 1040)], False),
    ([f"PIV left arm placed {1 + k % 12}/{1 + k % 28}/19" for k in range(40)], False),
    (_PERSONS + _THINGS, False),
])
def test_names_of_things_are_words_that_could_name_nobody(values: "list[str]", things: bool) -> None:
    assert asking._names_of_things(values * 3) is things


_SITES = ("of the knee", "of the hip", "of the lung", "of the liver", "of the skin", "of the eye", "of the ear",
          "of the spine", "of the colon", "of the heart", "of the kidney", "of the brain", "of the hand", "of the foot",
          "of the neck")
# 1,500 names of diagnoses in words: more different values than a set of categories may hold at 20,000 rows, each
# on about thirteen rows -- what route one of the person rule reads as a patient number.
_MANY_THINGS = [f"{name} {site}" for name in _THINGS for site in _SITES]


def _table(folder: pathlib.Path, named: str = "diagnosis_name") -> pathlib.Path:
    """20,000 visits of 1,250 patients by their key, each visit's diagnosis named in words (1,500 names, each
    repeating on many rows) in a column called ``named``, and nobody said which column is the patient."""
    draw = random.Random(20261218)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "visits.csv"
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["patient_key", named])
        for who in range(1_250):
            for _visit in range(16):
                writer.writerow([f"K{500000 + who}", draw.choice(_MANY_THINGS)])
    return path


def _asked_the_person(folder: pathlib.Path, named: str = "diagnosis_name") -> "list[str]":
    table = _table(folder, named)
    asked = cli._there_is_somebody_to_ask
    cli._there_is_somebody_to_ask = lambda: False
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            # ...the second description of the same table in one test says its first was never shared.
            code = cli.main(["profile", f"{table}", "--out-dir", f"{folder}", "--replace", "--replace-description"])
    finally:
        cli._there_is_somebody_to_ask = asked
    assert code == 0, code
    document = json.loads((folder / "visits-questions.json").read_text(encoding="utf-8"))
    entries = document.get("asked", []) + document.get("answered_before", [])
    return sorted({f"{entry['column']}" for entry in entries
                   if "stand on more than one row each on average" in f"{entry.get('what_synthtwin_saw', '')}"})


def test_through_the_command_the_names_are_not_asked_and_the_key_is(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    asked = _asked_the_person(tmp_path / "rule")
    assert "diagnosis_name" not in asked, asked
    # ...but a column whose NAME says the person is asked whatever it holds (HIPAA first). MUTANT: the name not
    # read -- `subject` freed as names of things.
    assert "subject" in _asked_the_person(tmp_path / "named", "subject")
    monkeypatch.setattr(asking, "_names_of_things", lambda _present: False)
    assert "diagnosis_name" in _asked_the_person(tmp_path / "mutant")
