"""A column of remarks is not asked whether it holds the numbers of a patient's stays (plan P4-D912).

A note that says a patient's own times and amounts, copied forward on that patient's
rows, stands on the rows of one patient only, as the number of a stay does. The
question put to such a number offers three answers, and each of them makes up every
word of the column: a column of notes asked so was lost whole. It is asked what
version 0.1.0 asked, whether a value could name a person, and `no` keeps the notes.
Every table is invented, from a seed.
"""

from __future__ import annotations

import contextlib
import csv
import io
import json
import pathlib
import random
import re
import statistics

import pytest

from synthtwin import cli, inside, installation

FLOOR = 11
SHARED = "routine follow up"
ENDINGS = ("uses a walker", "needs a ride", "walks well", "no stairs")
GIVEN = [first + last for first in "Lu In To Ra Mi Ke Pe Su Do Ha".split() for last in ("na", "ro", "sel")]
FAMILY = [first + last for first in "Val Kor Bren Tash Mor Zel Quin".split() for last in "be mak ner vik dale".split()]

REMARKS = ("incision 0937 closed 1142, HR 82", "blood loss 320 ml, urine 600 ml", "HR 82, walks well", "slept well; ate lunch", "Valbe, Luna Miro",
           "28 Oak Lane, Millbrook", "visit no 101")
NUMBERS = ("Visit 101", "2019 10001", "E0012345", "212 555 0142", "100 200 300", "E 0012 345", "KVB 48 213", "12 34 56 78 90", "visit KVB4821")


def test_a_remark_is_told_from_a_number_typed_in_groups() -> None:
    """Two blanks or more and two words of letters make a remark; a number typed in groups, or behind one word, is none. Mutants: the
    blanks alone counted (`212 555 0142` would lose the question of stays), or the words alone (`Visit E0012345`)."""
    assert [value for value in REMARKS if not cli._remarks([value])] == []
    assert [value for value in NUMBERS if cli._remarks([value])] == []
    assert not cli._remarks([])


@pytest.mark.parametrize("form", ["remarks", "numbers"])
def test_only_a_number_can_be_a_stays(form: str) -> None:
    """Thirty patients, three values each: numbers typed in groups are counted as those of stays, remarks are not. Mutant: the count of
    the remarks not asked."""
    made = {"remarks": "blood loss {} ml, urine {} ml", "numbers": "E {} {}"}[form]
    cells = [made.format(1000 + 31 * person + turn, 100 + turn) for person in range(30) for turn in (0, 0, 1, 2)]
    counted = cli._values_inside_the_patients(cells, [person for person in range(30) for _turn in range(4)], 0.01)
    assert counted == {"remarks": None, "numbers": (90, 30, True)}[form]


def _open_questions(questions: pathlib.Path) -> "tuple[object, list[tuple[dict[str, object], list[str]]]]":
    """The questions file read, and each question in it that is open, with the answers it offers."""
    document = json.loads(questions.read_text(encoding="utf-8"))
    found = []
    stack = [document]
    while stack:
        each = stack.pop()
        if isinstance(each, dict):
            offered = [a["answer"] if isinstance(a, dict) else a for a in each.get("answers_you_can_give", [])]
            if "column" in each and not each.get("your_answer") and offered:
                found += [(each, offered)]
            if isinstance(each.get("all_at_once"), dict) and not each["all_at_once"].get("your_answer"):
                each["all_at_once"]["your_answer"] = "yes"
            stack += list(each.values())
        elif isinstance(each, list):
            stack += each
    return document, found


def test_notes_copied_forward_stay_notes_through_the_shipped_commands(tmp_path: pathlib.Path) -> None:
    """1,000 patients of twenty rows, half of them with two notes each, copied forward on fourteen rows and on six: two times and a pulse.
    The column is asked whether it names anybody, and answered `no` it keeps its wording, its times and its pulse. Beside it a number typed
    in groups is asked as before whether it numbers the stays; and of full names each one patient's, answered `no`, none comes out. Mutant:
    the count of the remarks not asked, by which every word of the notes is made up."""
    draw = random.Random(12)
    people, rows = 1000, 20
    lines = []
    for person in range(people):
        kept = []
        for _turn in range(2):
            at = max(420, min(1079, round(draw.gauss(750, 160))))
            end = at + draw.randrange(30, 240)
            kept += [(f"incision {at // 60:02d}{at % 60:02d} closed {end // 60:02d}{end % 60:02d}, HR {round(draw.gauss(80, 12))}, {draw.choice(ENDINGS)}",
                      f"E {draw.randrange(10000):04d} {draw.randrange(1000):03d}", f"{draw.choice(FAMILY)}, {draw.choice(GIVEN)} {draw.choice(GIVEN)} {draw.choice(FAMILY)}")]
        for visit in range(rows):
            told = kept[0 if visit < 14 else 1] if person % 2 else (SHARED, "not known", "not known")
            lines += [[f"P{100000 + 7 * person}", visit + 1, round(draw.gauss(50, 12), 1), *told]]
    table, out = tmp_path / "notes.csv", tmp_path / "out"
    out.mkdir()
    with table.open("w", encoding="utf-8", newline="") as file:
        csv.writer(file, lineterminator="\n").writerows([["patient_id", "visit", "score", "remark", "slip", "relative"], *lines])
    questions, twin = out / "notes-questions.json", out / "notes-twin.csv"
    places = inside.Places(tmp_path / "installation" / "synthtwin" / "inside", (), (), installation.system_name(), ())
    said = io.StringIO()
    asked: "dict[str, list[str]]" = {}
    with pytest.MonkeyPatch.context() as patch, contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
        patch.setattr(cli, "_INSIDE_RECORD_SHIPPED", True)
        patch.setattr(inside, "default_places", lambda: places)
        call = [str(table), "--out-dir", str(out), "--person", "patient_id"]
        described, ended = cli.main(["profile", *call, "--replace"]), -1
        for _turn in range(8):
            document, opened = _open_questions(questions)
            for each, offered in opened:
                asked.setdefault(str(each["column"]), offered)
                each["your_answer"] = next((word for word in ("no", "record", "measurement", "keep") if word in offered), offered[0])
            if not opened and twin.exists():
                break
            questions.write_text(json.dumps(document), encoding="utf-8", newline="\n")
            ended = cli.main(["twin", *call, "--replace", "--replace-description", "--seed", "7", "--answers", str(questions)])
        checked = cli.main(["check", *call])
    assert described == 0 and ended in (0, 3) and checked == 0, (described, ended, checked, said.getvalue()[-3000:])
    assert "no" in asked["remark"] and "record" not in asked["remark"] and "record" in asked["slip"]
    made = list(csv.DictReader(io.StringIO(twin.read_text(encoding="utf-8"))))
    notes = r"incision (\d+) closed (\d+), HR (\d+), (.+)"
    real, false = [[found.groups() for found in (re.fullmatch(notes, text) for text in texts) if found]
                   for texts in ([line[3] for line in lines], [line["remark"] for line in made])]
    assert len(false) > 0.95 * len(real) and {each[3] for each in false} == set(ENDINGS)
    for place, near, wide in ((0, 40, 0.15), (2, 1.5, 0.15)):
        true, drawn = [[int(each[place]) for each in side] for side in (real, false)]
        assert abs(statistics.fmean(drawn) - statistics.fmean(true)) < near
        assert abs(statistics.pstdev(drawn) / statistics.pstdev(true) - 1) < wide
    held: "dict[str, set[str]]" = {}
    for line in lines:
        held.setdefault(str(line[5]).rsplit(" ", 2)[0], set()).add(str(line[0]))
    assert not [line for line in made if len(held.get(line["relative"].rsplit(" ", 2)[0], range(FLOOR))) < FLOOR]
