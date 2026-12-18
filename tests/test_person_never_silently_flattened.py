"""Gate file of lane VALUES, item 2: a table whose patient column nobody named is never flattened in silence.

THE DEFECT (release 40c's catalogue, kind `undeclared_record_number_long`,
20,000 rows on the shipped route). A visits table's record number repeats --
4,913 patients over 20,000 rows, 1 to 14 visits each -- and its question
(does it name the patient?) is left open, as it is wherever nobody is at the
keyboard. It is then described as record numbers with the census its printed
counts imply (lane HX's review, item 5: nobody named it, so its real census is
not published), and the twin gave every patient 4 or 5 visits and kept no
patient's rows together. Nothing said so: the screen and the report spoke of
the column as one "you named", and `synthtwin twin` under nohup or a job built
the flattened twin and ended with 0.

THE SAFE BEHAVIOUR (`rendering.persons_not_named`): synthtwin does not guess
whose rows they are, and says so in words wherever such a twin is built --
`synthtwin generate`, and so every `synthtwin twin` run, at the keyboard or
with nobody there (its screen goes to the log a job keeps) -- under its own
caution key and high in the twin's report: which column, that the twin gives
each of its values the same number of rows and keeps no patient's rows
together, what that does to visits per patient, a first visit, repeated
measures, clustering and random effects, and how to answer. With `--person`
the twin gives each patient their own number of visits and says nothing. A
record number that never repeats, or a description that names the person, is
said nothing of (every other run and report keeps its bytes). A run with
nobody at the keyboard writes what one pressing Enter at every question writes
(lane TT's rule), so it is not stopped: the journey and the job script, which
never ask, already refuse to start until their line says who the rows are
about (lane POLISH-1).

Each case is red on its mutant (the lane's report lists each run).
"""

from __future__ import annotations

import os
import pathlib
import random
import typing

import keyboard
from synthtwin import cli, contract, rendering, results

ROWS = 2400


def _visits(rows: int, seed: int, repeat: bool = True) -> str:
    """An invented visits table: a visit number, a record number naming the patient (1 to 10 visits each, or one row
    each), a date, a department."""
    draw = random.Random(seed)
    lines = ["visit_ref,med_rec_no,visit_date,department"]
    patient = 0
    while len(lines) <= rows:
        patient += 1
        for _visit in range(draw.randint(1, 10) if repeat else 1):
            if len(lines) > rows:
                break
            lines += [
                f"V{500000 + len(lines)},A{1000000 + patient * 37:07d},"
                f"2024-{draw.randint(1, 12):02d}-{draw.randint(1, 28):02d},"
                f"{draw.choice(('cardiology', 'oncology', 'clinic', 'surgery'))}"
            ]
    return "\n".join(lines) + "\n"


def _run(argv: "typing.Sequence[str]", folder: pathlib.Path,
         ask: "list[str | None] | None" = None) -> "tuple[results.Result, list[tuple[str, str]]]":
    """One command line through `cli.run` in ``folder``, below the table floor (the internal switch)."""
    here = os.getcwd()
    os.chdir(folder)
    try:
        screen: "list[tuple[str, str]]" = []
        found = cli.run(list(argv), screen=screen, ask=ask, small_tables_refused=False)
    finally:
        os.chdir(here)
    return found, screen


def _said(screen: "list[tuple[str, str]]") -> str:
    return "".join(text for _stream, text in screen)


def _per_patient(path: pathlib.Path) -> "list[int]":
    """How many rows each record number holds in a written table."""
    counts: "dict[str, int]" = {}
    for line in path.read_text(encoding="utf-8").splitlines()[1:]:
        key = line.split(",")[1]
        counts[key] = counts.get(key, 0) + 1
    return sorted(counts.values())


def test_nobody_at_the_keyboard_is_told_in_words_on_the_screen_and_in_the_report(tmp_path: pathlib.Path) -> None:
    """Unattended, no `--person`: the twin is built, flattened, and the run says so -- the caution under its own key
    naming the column, the visits per patient and both answers, on the screen and high in the report (mutants: the
    screen's caution removed; the report's section removed)."""
    (tmp_path / "v.csv").write_text(_visits(ROWS, 1), encoding="utf-8", newline="\n")
    found, screen = _run(["twin", "v.csv", "--out-dir", "."], tmp_path, ask=None)
    assert found.verdict in (results.NO_MISS, results.MISSED), _said(screen)
    per_patient = _per_patient(tmp_path / "v-twin.csv")
    assert max(per_patient) - min(per_patient) <= 1
    cautions = [one for one in found.warnings if one.key == results.CAUTION_PERSON_NOT_NAMED]
    assert len(cautions) == 1
    words = cautions[0].words
    assert "'med_rec_no' repeats" in words and "visits per patient" in words and "random effects" in words
    # RELEASE 40F (lane FIX-C, the physician review's item 18): a twin's screen says it in a physician's words and
    # sends the person to the line the run ends with; the twin's report keeps the answers and the option.
    assert "say there that it is the patient" in words and "--person" not in words, words
    assert "visit_ref" not in words
    assert words in _said(screen)
    report = (tmp_path / "v-twin-report.txt").read_text(encoding="utf-8")
    assert "WHO THE ROWS ARE ABOUT: NOBODY HAS SAID" in report and "'med_rec_no' repeats" in report
    assert "--person med_rec_no" in report and "`identifier`" in report and "`record`" in report


def test_the_patient_named_on_the_line_builds_the_twin_with_each_patients_visits(tmp_path: pathlib.Path) -> None:
    """Unattended with `--person`: the twin is built and its patients' visit counts are the table's own (mutant: the
    stop taken whatever the line says)."""
    (tmp_path / "v.csv").write_text(_visits(ROWS, 2), encoding="utf-8", newline="\n")
    found, screen = _run(["twin", "v.csv", "--out-dir", ".", "--person", "med_rec_no"], tmp_path, ask=None)
    assert found.verdict in (results.NO_MISS, results.MISSED), _said(screen)
    real = _per_patient(tmp_path / "v.csv")
    twin = _per_patient(tmp_path / "v-twin.csv")
    assert len(twin) == len(real) and min(real) == 1
    assert min(twin) < 3 < max(twin)
    assert not [one for one in found.warnings if one.key == results.CAUTION_PERSON_NOT_NAMED]


def test_a_question_left_open_at_the_keyboard_is_said_on_the_screen_and_in_the_report(tmp_path: pathlib.Path) -> None:
    """At the keyboard, every question left open (Enter): the twin is built and the caution names the column, on the
    screen under its own key and high in the report (mutants: the screen's caution removed; the report's section
    removed)."""
    (tmp_path / "v.csv").write_text(_visits(ROWS, 3), encoding="utf-8", newline="\n")
    found, _screen = _run(["twin", "v.csv", "--out-dir", "."], tmp_path, ask=keyboard.Typed([""] * 40))
    assert (tmp_path / "v-twin.csv").is_file()
    cautions = [one for one in found.warnings if one.key == results.CAUTION_PERSON_NOT_NAMED]
    assert len(cautions) == 1 and "'med_rec_no' repeats" in cautions[0].words
    report = (tmp_path / "v-twin-report.txt").read_text(encoding="utf-8")
    assert "WHO THE ROWS ARE ABOUT: NOBODY HAS SAID" in report
    assert report.index("WHO THE ROWS ARE ABOUT") < report.index("'visit_date'")
    loaded = contract.load_profile(f"{tmp_path / 'v-profile.json'}")
    [(name, present, different, fewest, most)] = rendering.persons_not_named(loaded)
    assert (name, present) == ("med_rec_no", ROWS) and fewest < most <= fewest + 1
    assert f"{fewest} or {most} rows" in cautions[0].words


def test_a_record_number_that_never_repeats_is_said_nothing_of(tmp_path: pathlib.Path) -> None:
    """One row a record number: no stop, no caution, no section (mutant: every open record number read as a person)."""
    (tmp_path / "v.csv").write_text(_visits(ROWS, 4, repeat=False), encoding="utf-8", newline="\n")
    found, screen = _run(["twin", "v.csv", "--out-dir", "."], tmp_path, ask=None)
    assert found.verdict in (results.NO_MISS, results.MISSED), _said(screen)
    assert not [one for one in found.warnings if one.key == results.CAUTION_PERSON_NOT_NAMED]
    assert "WHO THE ROWS ARE ABOUT" not in (tmp_path / "v-twin-report.txt").read_text(encoding="utf-8")


def test_a_description_that_names_the_person_is_said_nothing_of(tmp_path: pathlib.Path) -> None:
    """A description naming its person column holds no unnamed person, whatever else is held: here an order number
    two or three visits share, its own question left open (mutant: the person columns not read)."""
    lines = _visits(ROWS, 5).splitlines()
    lines = [lines[0] + ",order_ref"] + [f"{line},R{700000 + place // 3}" for place, line in enumerate(lines[1:])]
    (tmp_path / "v.csv").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    found, screen = _run(["profile", "v.csv", "--person", "med_rec_no"], tmp_path, ask=None)
    assert found.verdict in (results.NO_MISS, results.MISSED), _said(screen)
    loaded = contract.load_profile(f"{tmp_path / 'v-profile.json'}")
    [order] = [column for column in loaded.columns if column.name == "order_ref"]
    assert isinstance(order.facts, contract.IdentifierFacts) and max(
        int(key) for key in order.facts.n_distinct_by_occurrences) >= 2
    assert loaded.settings.person_columns == ("med_rec_no",)
    assert rendering.persons_not_named(loaded) == []
    assert rendering.person_not_named_warning(loaded) == ""
    assert rendering.rows_said(4, 5) == "4 or 5" and rendering.rows_said(3, 3) == "3"
    assert rendering.rows_said(2, 6) == "2 to 6"
