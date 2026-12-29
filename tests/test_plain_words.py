"""The owner's rule of 12-08: every question `synthtwin twin` asks, and every notice it prints while it builds a twin, is
in a physician researcher's words -- no programming word and no word of synthtwin's own making unless the same sentence
says it plainly (lanes ASKFIX and FIX-C).

Each case drives `synthtwin twin` through `cli.run` at a scripted keyboard (the one-round flow's `_Planned`), or with
nobody at it, on a table of the suite's own, and reads THE WHOLE SCREEN but the three reports the run prints after the
questions -- the summary of the table, the twin's report and the quality report, documents of their own that are
written to files too and are cut here by their files' own text (lane FIX-C: the physician review of release 40f found
the test read only the screen before the summary and the run's last block, so the rounds after the files, the date
notices, the hold and the end of the run went unread). In it no word of `CODER_WORDS` may stand, and no command-line
option inside a sentence. A command line printed for the person to copy (a line that opens with `synthtwin`, or a line
of options to add), a word in backticks to type as it stands, and a file's path are left out of the reading: they are
things to copy, not words to understand. Left out too is the notice of a table of fewer than a thousand people, which
a run at the owner's floor never prints (the command refuses such a table); the suite's small tables lower the floor
for their own cases.

Each question is also read for its form: it says what it asks and what each answer does to the twin, and since the
owner's ruling of 2026-12-14 names no answer Enter gives and marks none (cases named ", Enter" type what Enter did:
`keyboard.as_enter_did`). Each case's screen is made once and read by every test below.
"""
from __future__ import annotations

import csv
import dataclasses
import pathlib
import random
import re
import shutil

import pytest

import keyboard_answers_measures as measures
import test_askfix_round as lane
import test_q_flow_one_round as flow
from synthtwin import installation, results
from test_askfix_round import _small_floors  # noqa: F401  (the floors the lane's small tables need)

# The words a physician researcher does not use, or uses otherwise: synthtwin's own terms and programming words.
CODER_WORDS = (
    "identifier", "identifiers", "record number", "record numbers", "key", "keys", "obligation", "obligations",
    "floor", "pool", "pooled", "pools", "held", "description", "descriptions", "described", "describes",
    "private record", "inside record", "column kind", "profile", "json", "chain", "family table",
    "placeholder", "placeholders", "layout", "layouts", "smallest group size", "subject", "candidate",
    "categorical", "fingerprint", "token", "schema", "commit", "branch", "repository", "git", "stdout",
    "argument", "arguments", "flag", "flags",
    # ...and the words the physician review of 40f found on the screens the test did not read (lane FIX-C).
    "questions file", "private key", "exit code", "posix", "bash", "zsh",
)
_WORDS = re.compile(r"(?<![a-z0-9_-])(" + "|".join(re.escape(word) for word in sorted(CODER_WORDS, key=len, reverse=True))
                    + r")(?![a-z0-9_])")
_OPTION = re.compile(r"(?<![a-z0-9/])--[a-z]")
_COMMAND = re.compile(r"\s*synthtwin (twin|profile|generate|validate|check) ")

# Every heading a question opens with: the one-round flow's, and the entries of 'HOW SOME COLUMNS ARE READ' and of the
# rounds after the files (lane FIX-C).
_ASKED_HEADS = re.compile(
    flow._HEADS.pattern
    + r"|(?:Question \d+ )?\(\d+ of \d+ in this round\): [^\n]*|\d+ MORE QUESTION\(S\)"
    + r"|\d+ columns raised the same question \(\d+ to \d+ of \d+ in this round\)"
)

# The three reports, by the ending of the file each is written to.
_REPORTS = ("-profile.txt", "-twin-report.txt", "-twin-quality.txt")


def _interactive(said: str, folder: "pathlib.Path | None" = None) -> str:
    """The whole screen less the three reports (each cut from the first lines of its file to its last), and less the
    notice of a table of fewer than a thousand people (`ABOUT THE SIZE OF THIS TABLE`), wherever it stands.

    The quality report's screen copy names fewer of its family tables than its file does, so a report is cut from
    where its file's opening stands to where its file's closing stands after it, never by its whole text.
    """
    out = said
    for ending in _REPORTS:
        found = sorted(folder.glob(f"*{ending}")) if folder is not None and folder.is_dir() else []
        if not found:
            continue
        document = found[0].read_text(encoding="utf-8").strip("\n")
        opening, closing = document[:300], document[len(document) - 300:]
        start = out.find(opening)
        stop = out.find(closing, start) if start >= 0 else -1
        if start >= 0 and stop >= 0:
            out = out[:start] + "\n" + out[stop + len(closing):]
    while True:
        small = out.find("ABOUT THE SIZE OF THIS TABLE\n")
        if small < 0:
            break
        ends = out.find("This notice is on the screen", small)
        stop = out.find("\n\n", ends) if ends >= 0 else -1
        out = out[:small] + (out[stop:] if stop >= 0 else "")
    return out


def coder_words(text: str) -> "list[tuple[str, str]]":
    """Each coder word or option standing in a sentence of ``text``, with its line; commands and paths left out."""
    found: "list[tuple[str, str]]" = []
    for line in text.splitlines():
        if _COMMAND.match(line) or (line.strip().startswith("--") and not line.strip().startswith("-- ")):
            continue
        line = re.sub(r"`[^`]*`", " ", line)
        words = " ".join(token for token in line.split() if "/" not in token and "\\" not in token)
        low = words.lower()
        for hit in _WORDS.findall(low):
            found += [(hit, line.strip())]
        if _OPTION.search(low):
            found += [("--option", line.strip())]
    return found


def _clinic(folder: pathlib.Path) -> pathlib.Path:
    """1,500 visits of about 1,070 patients: a visit date written with two-figure years (70 to 99), a laboratory date
    with 'unknown' on about one row in 25, and a C-reactive protein."""
    draw = random.Random(5)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "clinic.csv"
    patients = lane._keys(1500, 1.4, 29)
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["patient_nbr", "visit_date", "lab_date", "crp"])
        for place in range(1500):
            year = draw.randint(70, 99)
            lab = (
                "unknown" if draw.random() < 0.04
                else f"20{draw.randint(10, 23):02d}-{draw.randint(1, 12):02d}-{draw.randint(1, 28):02d}"
            )
            writer.writerow([patients[place], f"{draw.randint(1, 12):02d}/{draw.randint(1, 28):02d}/{year:02d}", lab,
                             f"{draw.uniform(4.5, 11.0):.1f}"])
    return path


def _shifts(folder: pathlib.Path) -> pathlib.Path:
    """1,500 rows: two clock columns whose hours are 1 to 12 with no AM or PM (one question for both), and a count."""
    draw = random.Random(7)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "shifts.csv"
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["admit_time", "discharge_time", "stay_days"])
        for _ in range(1500):
            writer.writerow([f"{draw.randint(1, 12)}:{draw.randint(0, 59):02d}",
                             f"{draw.randint(1, 12)}:{draw.randint(0, 59):02d}", f"{draw.randint(1, 30)}"])
    return path


def _patient_alone(folder: pathlib.Path) -> pathlib.Path:
    """The encounters extract without its encounter number and its code columns (tests/test_askfix_round.py's ruling
    Q1 case): with nobody at the keyboard the patient is taken by its name, and only the number columns' list stays."""
    draw = random.Random(53)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "encounters.csv"
    patients = lane._keys(2400, 1.4, 29)
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["patient_nbr", "origin_group", "time_in_hospital"])
        for place in range(2400):
            writer.writerow([patients[place], draw.choice(("Caucasian", "AfricanAmerican", "Hispanic", "Other")),
                             f"{draw.randint(1, 14)}"])
    return path


def _two_columns(folder: pathlib.Path) -> pathlib.Path:
    """1,500 rows of an encounter number and a glucose: nothing between columns is published (no chain)."""
    draw = random.Random(3)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "visits.csv"
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["encounter_id", "glucose"])
        for place in range(1500):
            writer.writerow([f"{3000000 + place * 17}", f"{draw.uniform(70, 180):.0f}"])
    return path


def _labs(folder: pathlib.Path) -> pathlib.Path:
    """1,500 laboratory visits of about 1,070 patients under a row that names the columns' units."""
    draw = random.Random(9)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "labs.csv"
    patients = lane._keys(1500, 1.4, 29)
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["patient_nbr", "glucose", "sbp", "ward"])
        writer.writerow(["", "mg/dL", "mmHg", ""])
        for place in range(1500):
            writer.writerow([patients[place], f"{draw.uniform(70, 180):.0f}", f"{draw.uniform(90, 170):.0f}",
                             draw.choice(("A", "B", "C"))])
    return path


def _bookings(folder: pathlib.Path) -> pathlib.Path:
    """1,500 visits whose `booking` repeats over about 480 values: a column whose name does not say the patient, put
    the person question, where Enter leaves each row counted as a patient (lane FIX-A, the coordinator's decision (b)
    of 12-09)."""
    draw = random.Random(11)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "visits.csv"
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["booking", "site", "score"])
        for _ in range(1500):
            writer.writerow([f"B{draw.randrange(500):04d}", draw.choice(("north", "south", "east", "west")),
                             f"{draw.uniform(1, 40):.1f}"])
    return path


def _run(words: "list[str]", table: pathlib.Path, plan: "dict[str, str] | None") -> str:
    """`synthtwin` with ``words`` at the planned keyboard (None: nobody at it); every line it printed."""
    screen: "list[tuple[str, str]]" = []
    keyboard = None if plan is None else flow._Planned(plan, table.parent / f"{table.stem}-synthtwin")
    result = flow.cli.run(words, screen=screen, ask=keyboard) if keyboard is not None else flow.cli.run(words, screen=screen)
    said = "".join(text for _stream, text in screen)
    assert result.verdict in (results.NO_MISS, results.MISSED), (result.refusal, said[-2000:])
    return said


def _table_of(case: str, tmp_path: pathlib.Path) -> "tuple[pathlib.Path, list[str], dict[str, str] | None]":
    """The case's table, the command's words after `twin` and the table, and the keyboard's plan (None: nobody)."""
    if case in ("encounters, Enter", "encounters, nobody", "encounters, the patient answered 1 then kept",
                "encounters, --person encounter_id", "encounters, Enter, the private model written",
                "encounters, a word no answer is"):
        # ...Enter's in a folder whose name holds a space, as a person's often does: every line to copy is then
        # quoted, and says so in plain words (lane FIX-C).
        table, _patients = lane._encounters(tmp_path / ("the visits" if case == "encounters, Enter" else "enc"))
        plan: "dict[str, str] | None" = {"'patient_nbr'": "1"} if "answered 1" in case else {}
        # ...and a word no answer is, typed at the patient's question: asked again, then Enter (lane FIX-C).
        plan = {"'patient_nbr'": "yes"} if "a word" in case else plan
        return table, (["--person", "encounter_id"] if "--person" in case else []), None if "nobody" in case else plan
    if case == "questionnaire, Enter":
        return lane._questionnaires(tmp_path / "phq"), [], {}
    if case == "cohort, Enter":
        return flow._cohort(tmp_path / "cohort"), [], {}
    if case == "patients, Enter":
        return flow._zoo(tmp_path / "zoo", "patients"), [], {}
    if case == "perioperative, Enter":
        return flow._zoo(tmp_path / "zoo", "perioperative"), [], {}
    if case == "wards, Enter":
        table, _patients = lane._wards(tmp_path / "wards", "ward_id", ["11", "12", "13", "14", "15"], rare="16")
        return table, [], {}
    if case == "unit serials, Enter":
        table, _patients = lane._wards(tmp_path / "unit", "unit_id", [f"{10 + one}" for one in range(26)], holders=104)
        return table, [], {}
    if case in ("diagnoses, Enter", "diagnoses, 1 typed"):
        return lane._encounters_with_codes(tmp_path / "dx"), [], {"'dx_code'": "1"} if "1 typed" in case else {}
    if case == "two columns, Enter":
        return _two_columns(tmp_path / "two"), [], {}
    if case in ("units row, Enter", "units row, nobody"):
        return _labs(tmp_path / "labs"), [], None if "nobody" in case else {}
    if case in ("clinic, Enter", "clinic, nobody"):
        return _clinic(tmp_path / "clinic"), [], None if "nobody" in case else {}
    if case == "shifts, Enter":
        return _shifts(tmp_path / "shifts"), [], {}
    if case == "the patient alone, nobody":
        return _patient_alone(tmp_path / "plain"), [], None
    if case == "bookings, Enter":
        return _bookings(tmp_path / "bookings"), [], {}
    raise AssertionError(case)


# Each case's screen, made once for every test of this file: (the whole screen, its reading, the table).
_MADE: "dict[str, tuple[str, str, pathlib.Path]]" = {}


def _said(case: str, tmp_path: pathlib.Path) -> "tuple[str, str]":
    """The case's whole screen and its reading (`_interactive`), made once."""
    if case not in _MADE:
        table, words, plan = _table_of(case, tmp_path)
        if case.endswith("the private model written"):
            # ...written as on a person's computer: the suite's temporary folders write none (`inside.default_places`
            # given no temporary root, as tests/test_askfix_round.py gives it).
            import dataclasses

            from synthtwin import inside

            shipped = inside.default_places

            def places() -> "inside.Places":
                return dataclasses.replace(shipped(), temporary=())

            with pytest.MonkeyPatch.context() as patch:
                patch.setattr(inside, "default_places", places)
                said = _run(["twin", f"{table}"] + words, table, plan)
        else:
            said = _run(["twin", f"{table}"] + words, table, plan)
        _MADE[case] = (said, _interactive(said, table.parent / f"{table.stem}-synthtwin"), table)
    return _MADE[case][0], _MADE[case][1]


CASES = (
    "encounters, Enter", "encounters, nobody", "encounters, the patient answered 1 then kept", "questionnaire, Enter",
    "cohort, Enter", "patients, Enter", "wards, Enter",
    # ...and the screens the physician review of 40f found unread (lane FIX-C): 'HOW SOME COLUMNS ARE READ' and a
    # date counted from a day, the date notices at a keyboard and with nobody, a value fewer than 11 patients share,
    # a second person question, a typed --person, the number columns' list with no line at the end, a group question.
    "perioperative, Enter", "clinic, Enter", "clinic, nobody", "unit serials, Enter", "diagnoses, Enter",
    "encounters, --person encounter_id", "the patient alone, nobody", "shifts, Enter",
    # ...and the line every twin a person's computer draws from the private model prints.
    "encounters, Enter, the private model written",
    # ...and the screens its second review found (lane FIX-C): a diagnosis column answered 1, a word no answer is, a
    # table with nothing between its columns, a row of units at a keyboard and with nobody.
    "diagnoses, 1 typed", "encounters, a word no answer is", "two columns, Enter", "units row, Enter",
    "units row, nobody",
    # ...and Enter at the person question of a column whose name does not say the patient, told in one sentence that
    # each row was counted as a patient (lane FIX-A, the coordinator's decision (b) of 12-09).
    "bookings, Enter",
)


@pytest.mark.parametrize("case", CASES)
def test_the_round_speaks_a_physicians_words(tmp_path: pathlib.Path, case: str) -> None:
    """No coder word on the whole screen of a twin run but its three reports (the owner's rule of 12-08).

    MUTANTS: the person question's old words put back ("then the description publishes") -- red on the
    encounters' cases; the notices' plain words taken out (`_plain_notice` giving its text back as it came) -- red
    where a notice speaks of the description; the default unmarked at the ID numbers' list; an answer's twin sentence
    left out (`_twin_said` giving nothing). Lane FIX-C's: an entry's answers saying "then the description publishes"
    again (`_the_entry`) -- red on perioperative and clinic; the rounds after the files' old heading -- red on the
    questionnaire; the date notices' old way back (`_date_codes_notice`) -- red on clinic with nobody; the notices
    of values fewer than 11 people share in their old words -- red on unit serials and clinic; the twin's plain
    words for `generate` and `validate` taken out (`_twin_plain` giving its text back, `_verdict_lines` without its
    twin branch) -- red on every case; the hold's old paragraph on a twin's screen -- red on encounters with
    nobody; the end's old sentence on the record -- red where a question is open; the group question's old
    sentence -- red on shifts; the typed person's old way back -- red on --person encounter_id.
    """
    said, asked = _said(case, tmp_path)
    found = coder_words(asked)
    assert not found, "\n".join(f"{word!r}: {line}" for word, line in found[:40])
    # ...and no question names an answer Enter gives or marks one (the owner's ruling of 2026-12-14).
    for head in _ASKED_HEADS.finditer(asked):
        start = head.start()
        rest = asked[head.end():]
        after = _ASKED_HEADS.search(rest)
        section = asked[start: head.end() + (after.start() if after else len(rest))]
        assert "(the default)" not in section and "Enter ->" not in section, section[:900]
        # ...and each numbered answer of a column's question says, on the line under it, what it does to the twin.
        # ...the answer's own words may run onto lines of their own, and the answer Enter gives opens with
        # `Enter ->` (short lines and the marked answer, the owner's first trial of 12-10): what it does to the twin
        # comes before the next answer.
        lines = section.splitlines()
        for at in range(len(lines)):
            if re.match(r"\s+(?:Enter -> )?\[\w[^\]]*\] ", lines[at]) and not head.group(0).startswith(
                ("QUESTION", "BEFORE")
            ):
                follow = at + 1
                while (
                    follow < len(lines) and lines[follow].strip()
                    and not lines[follow].strip().startswith(("-- ", "[", "Enter ->"))
                ):
                    follow += 1
                assert follow < len(lines) and lines[follow].strip().startswith("-- the twin"), lines[at:follow + 1]


def test_the_coder_word_reader_reads_what_it_should(tmp_path: pathlib.Path) -> None:
    """The reader flags a coder word and an option in a sentence, and leaves commands and paths alone; and the whole
    screen is read but for the three reports, cut by their files (lane FIX-C).

    MUTANT: `_interactive` cutting at the summary's heading again, as before lane FIX-C -- the line after the
    reports below is not read.
    """
    assert coder_words("Its values stay hidden as record numbers.")
    assert coder_words("Run it again with --answers and the file.")
    assert coder_words("the description publishes none of them")
    assert not coder_words("  synthtwin twin /x/visits.csv --answers /x/visits-questions.json --replace")
    assert not coder_words("  --code ward_id --identifier patient_nbr")
    assert coder_words("          -- the twin keeps it; then the description publishes its values")
    assert not coder_words("adding `--replace-description` at the end of that line")
    assert not coder_words("written to /Users/x/visits-synthtwin/visits-questions.json")
    assert not coder_words("Press Enter to keep it hidden: the twin writes made-up values there.")
    assert not coder_words("the keyboard")
    assert coder_words("synthtwin cannot tell: each column is being described with an average")
    assert coder_words("The questions file named in that line keeps the answers no option repeats.")
    assert coder_words("Automation saw exit code 0: 0 means nothing was missed")
    folder = tmp_path / "t-synthtwin"
    folder.mkdir()
    report = "=" * 66 + "\nsynthtwin: what your table looks like\n" + "=" * 66 + "\n" + "".join(
        f"the description of column {number}.\n" for number in range(40)
    )
    (folder / "t-profile.txt").write_text(report, encoding="utf-8", newline="")
    said = "before\n" + report + "\nThese three files will be written:\nthe description after the report\n"
    read = _interactive(said, folder)
    assert "the description of column" not in read and "the description after the report" in read, read


# The notices printed after the questions that ask again what the round put (the coordinator's item 1 of 12-09):
# none of them may follow the last screen of a run whose round put the question.
_ASKED_AGAIN = (
    "THESE COLUMNS LOOK LIKE ID NUMBERS", "WHICH OF THESE COLUMNS HOLD CODES", "COLUMNS KEPT HIDDEN AT ENTER",
    "THE SAFE HARBOR QUESTION", "AND MIGHT BE CODES", "TWO NUMBERS IN ONE CELL", "MIGHT NAME THE PEOPLE",
    "HOW THIS RUN COUNTED YOUR TABLE",
    # ...and the date notices and the hold (lane FIX-C, the physician review of 40f, items 14 and 15).
    "BUT FOR A FEW REPEATED SPELLINGS", "WRITE THEIR YEARS WITH TWO FIGURES", "THESE COLUMNS MAY HOLD DATES",
    "THE ORDER OF THE DAY AND THE MONTH", "How the columns go together: the summary of your table shows none of it yet",
    # ...and the file's own notices, whose question the round's 'HOW SOME COLUMNS ARE READ' put (lane FIX-C, the
    # physician review of 40f, second review, item 10).
    "THE ROW UNDER YOUR COLUMN NAMES NAMES THEIR UNITS", "YOUR FILE READS EQUALLY WELL WITH MORE THAN ONE DELIMITER",
    "THE TWO ROWS UNDER YOUR COLUMN NAMES MAY DESCRIBE THE COLUMNS",
)
# ...and the second physician reading's five hardest passages, as they read before (12-08).
_FIVE_HARDEST = (
    "answer 'no' or 'yes' to the question about them in the questions file",
    "population was counted in ROWS",
    "the twin's cells are built from what is",
    "would be real codes",
    "Type the same answer again only if it is no number given to a person",
)


@pytest.mark.parametrize("case", CASES)
def test_the_notices_after_the_questions_ask_nothing_again_and_name_no_option_or_file(
    tmp_path: pathlib.Path, case: str
) -> None:
    """The notices printed after the questions (the coordinator's item 1 of 12-09): at a keyboard none repeats a
    question the round put; none, at a keyboard or not, sends the person to the questions file or to an option to
    type; a notice that promises the line at the end of the run is followed by that line (lane FIX-C); and the second
    physician reading's five hardest passages are gone, in his words now.

    MUTANTS: the notices said of every column again, asked at a prompt or not (`_columns_asked_this_run` giving
    nothing) -- red on every keyboard case that has a notice; a block's option line put back -- red on nobody's case;
    the last block's columns kept at Enter said "until you answer" again -- red on the keyboard cases that hold one.
    Lane FIX-C's: the date notices not filtered by the round's columns -- red on clinic at Enter; the hold printed at
    a keyboard -- red on cohort; the number columns' list promising the line at the end (`_listed_way_back` giving
    `_asked_at_the_end()`) -- red on the patient alone with nobody, whose run prints no such line; the file's notices
    not filtered by the round's questions -- red on the units row at Enter; the line that starts again not printed
    (`_ends_said` without it) -- red where a notice promised it (the patient alone, the diagnoses, units with nobody).
    The Safe Harbor notice's old way back is read by the unit case below.
    """
    said, asked = _said(case, tmp_path)
    # ...after the last screen's word that starts the writing (typed since the owner's ruling of 2026-12-14; "Press
    # Enter (the default) to make the summary of your table and the twin." before), read as words: its sentence is
    # cut into short lines.
    after = " ".join(asked.split()).split("synthtwin writes the files only then.", 1)
    if "BEFORE ANYTHING IS WRITTEN" in asked:
        assert len(after) == 2, asked[asked.find("BEFORE ANYTHING IS WRITTEN"):][:2000]
    if len(after) == 2:
        for heading in _ASKED_AGAIN:
            assert heading not in after[1], (heading, after[1][after[1].find(heading) - 200:][:1500])
        # ...and the run's last block says a column whose question the round put kept hidden at Enter, never
        # "until you answer" (the second reading: "Enter was pressed" beside "hidden until you answer").
        assert "Hidden until you answer their question" not in after[1], after[1][after[1].find("MADE-UP"):][:1200]
    assert "questions file" not in asked, asked[asked.find("questions file") - 400:][:900]
    for line in asked.splitlines():
        assert not line.strip().startswith("--") or line.strip().startswith("-- "), line
    for passage in _FIVE_HARDEST:
        assert passage not in said, passage
    # ...a notice that promises the line at the end of the run is followed by that line (lane FIX-C, the physician
    # review of 40f, item 17; its second review, items 7 and 13): the answering line, the line that starts again, the
    # line that makes the twin again with another patient column.
    if flow.cli._ASKED_AT_THE_END in asked:
        assert "can be answered on screen: run this at a terminal" in said, said[-2500:]
    if "the line at the end of this run that starts again" in asked:
        assert "\nTO START AGAIN, every question asked again:" in said, said[-2500:]
    if "the line at the end of this run makes the twin again with" in asked:
        assert "\nTO MAKE THE TWIN AGAIN WITH" in said, said[-2500:]


def test_each_notice_sends_the_person_to_the_line_at_the_end() -> None:
    """Each notice a run with nobody at the keyboard prints names no option and no questions file: the way back is
    the line the run prints at its end, which puts the open questions at a keyboard (the coordinator's item 1 of
    12-09), and the Safe Harbor notice says what to answer there in plain words; and the date notices (lane FIX-C,
    the physician review of 40f, item 14) and the hold a twin prints (item 15) likewise.

    MUTANTS (lane FIX-C): a date notice's old words (`_century_notice` sending to the file and --century); the
    twin's hold naming its file (`_hold_twin_said`).
    """
    notices = (
        flow.cli._safe_harbor_notice(("zip5",), True), flow.cli._safe_harbor_notice(("age",), False),
        flow.cli._safe_harbor_held_notice(("hometown",)), flow.cli._safe_harbor_years_notice(("yr_born",), 1936),
        flow.cli._withheld_notice(("encounter_id",)), flow.cli._counted_in_rows_notice(["patient_nbr"]),
    )
    for notice in notices:
        assert "questions file" not in notice and "--" not in notice, notice
        assert flow.cli._asked_at_the_end() in notice, notice
    assert "no name, birth date, age over 89, place, ZIP code or device number" in notices[0], notices[0]
    assert "no ages of people" in notices[1], notices[1]
    # ...and nothing at all of the columns Enter kept hidden at a prompt.
    assert flow.cli._withheld_notice(("encounter_id",), ("encounter_id",)) == ""
    question = flow.cli.asking.Question("visit_date", "datetime", "", "", [], "")
    dated = (
        flow.cli._century_notice([question]), flow.cli._date_column_notice([question]),
        flow.cli._date_codes_notice([question]),
    )
    for notice in dated:
        assert not coder_words(notice) and "questions file" not in notice, notice
        assert flow.cli._asked_at_the_end() in notice, notice
    for waiting, columns in ((flow.cli._WAITS_FOR_SUBJECT, ()), (flow.cli._WAITS_FOR_PERSON, ("patient_nbr",))):
        hold = flow.cli._hold_twin_said(waiting, columns)
        assert not coder_words(hold) and "questions file" not in hold and "--" not in hold, hold
    # ...and one name for the private model on a twin's screen, "record" kept for the record of earlier summaries
    # (lane FIX-C, the physician review of 40f, second review, item 11). MUTANT: the pair taken out of the plain words.
    said = flow.cli._plain_notice("In 1 more column(s) the record kept on this computer wrote again")
    assert said == "In 1 more column(s) the private model of your table wrote again", said


def test_the_record_and_key_messages_speak_a_physicians_words() -> None:
    """Every message of this computer's record of earlier summaries and of its secret file, as a twin run prints it
    (lane FIX-C, the physician review of 40f, item 24): no coder word, "private key" and "described" among them, and
    an option only in backticks, to type as it stands.

    MUTANT: `installation.words_key_missing` in its old words -- red.
    """
    said = (
        installation.words_changed("visits"), installation.words_other_name("visits"),
        installation.words_other_key("/x/chain-key"), installation.words_name_reused("visits"),
        installation.words_key_missing("/x/chain-key"), installation.words_key_made("/x/chain-key"),
        installation.words_ledger_started("/x/chain-key"), installation.words_ledger_unreadable("/x/chain-ledger"),
        installation.words_locked("/x/lock"), installation.words_key_open("/x/chain-key"),
        installation.words_new_key_refused(), installation.words_key_damaged("/x/chain-key", True),
        installation.words_key_damaged("/x/chain-key", False), installation.words_folder_open("/x"),
        installation.words_folder_open_on_a_share("/x"), installation.words_key_open_on_a_share("/x/chain-key"),
    )
    for words in said:
        assert not coder_words(words), (words, coder_words(words))


# WHAT EACH CASE'S SCREEN MUST SAY, AND MUST NOT, rule by rule (lane FIX-C, the physician review of 40f): the words
# made TRUE, each red on its own mutant.
_SAID = {
    # Item 7: Enter at "WHO IS EACH ROW ABOUT?" said the twin loses how the columns go together; a twin drawn from
    # the inside record keeps it. MUTANT: the old Enter line.
    "cohort, Enter": (
        "keeps no person's rows together, and the summary of your table shows nothing of how the columns go together",
    ),
    # Item 8: [1] of the patient number's question promised "values that enough rows share" of a column of numbers
    # whose percentiles are real patients' numbers. MUTANT: `_answer_twin_said` without its numbers' branch.
    "encounters, Enter": ("          -- " + flow.cli._PERSON_KEPT_AS_NUMBERS,),
    # Item 9: Enter at the second asking takes the patient, and said "to keep them hidden". MUTANT: the old words.
    "encounters, the patient answered 1 then kept": (
        "type 2 if it is the patient after all: its numbers stay hidden",
        "patient_nbr (the patient: its made-up numbers keep each patient's rows together)",
    ),
    # Item 10: the diagnosis column's Enter sent to an answer it does not offer; item 11: the last block's way back
    # for it named a list it is never on. MUTANTS: `_record_enter_said` without its answer; the column not noted
    # (`records_at_their_question` left empty).
    "diagnoses, Enter": (
        "If it holds codes, such as diagnoses, type 1",
        "Kept hidden as ID numbers by your answer at their own question",
        # Second review, item 6: 1 typed alone leaves the column hidden where the Safe Harbor list follows; both
        # places say to type its name there too. MUTANT: the old Enter line ("type 1: the twin then writes a code").
        "if the list that follows then asks about it once more (a code few patients share could point to a person), "
        "type its name there too",
        "and if the list that follows asks about it once more, type its name there too",
    ),
    # ...and, typed, the list does follow, with dx_code on it (the words above are true of this run).
    "diagnoses, 1 typed": ("QUESTION 1 OF 2: COLUMNS THAT MAY NAME A PERSON, A PLACE OR A DATE",),
    # Items 23 and 28: a date counted from a day says what the twin writes. MUTANT: `_answer_twin_said` without its
    # dates' branch.
    "perioperative, Enter": ("          -- " + flow.cli._DATE_COUNT_TWIN_SAID,),
    # Item 22: a held column of figures all one width is told it is hidden, never that its percentiles are printed.
    # MUTANT: the holding questions fall to the measurements' block again.
    "encounters, nobody": (
        "THESE COLUMNS LOOK LIKE ID NUMBERS.\n  'encounter_id'",
        # Item 5: the record said before the line it refuses, with the line that says no file has left this
        # computer. MUTANT: `_record_said_before` left out of the end. (Read where a question stays open and the end
        # gives the line that answers it: since the owner's ruling of 2026-12-14 Enter answers the encounter number's
        # ID-number question `identifier`, the patient being named, so no such line follows Enter here.)
        "This computer keeps a record of the summary of your table",
    ),
    # Item 20 and second review item 7: the typed person's way back is a line the end prints, which makes the twin
    # again with the column that repeats in its place (the same command alone was refused as printed). MUTANT: no
    # line at the end (`_Session.person_instead` never set).
    "encounters, --person encounter_id": (
        "if patient_nbr names the patients, the line at the end of this run makes the twin again with patient_nbr as "
        "the patient in place of encounter_id",
        "\nTO MAKE THE TWIN AGAIN WITH patient_nbr AS THE PATIENT, in place of encounter_id:",
    ),
    # Item 17 and second review item 13: the number columns' list, where no answering line follows, names the line
    # that starts again, which the end prints. MUTANT: `_ends_said` without the line that starts again.
    "the patient alone, nobody": (
        "If some hold codes or ID numbers, the line at the end of this run that starts again asks you about them",
        "\nTO START AGAIN, every question asked again:",
    ),
    # Second review item 8: a word no answer is, asked again (with no answer Enter gives since the owner's ruling of
    # 2026-12-14). MUTANT: the old retry line.
    "encounters, a word no answer is": ("Please type one of the numbers offered.",),
    # Second review item 9: nothing between the columns, in the twin's words. MUTANT: `_chain_line`'s old words.
    "two columns, Enter": ("How columns go together: the summary of your table shows none of it for this table",),
    # Second review item 12: the patient named at WHO IS EACH ROW ABOUT? carries the patient's note. MUTANT: the note
    # on the patient a rule took alone.
    "questionnaire, Enter": ("patient_key (the patient: its made-up numbers keep each patient's rows together)",),
    # Second review item 10: with nobody, the units-row notice points to the end's line (printed). MUTANT: covered by
    # the notices test (its old way back says "the questions below").
    "units row, nobody": ("If it names the columns' units, the line at the end of this run asks you about them",),
    # Item 18: the line a twin drawn from the private model prints, as a person's computer prints it. MUTANT: the
    # line in its old words ("The inside record ... synthtwin generate builds the twin from it").
    "encounters, Enter, the private model written": (
        "The private model of your table (it stays on this computer)",
    ),
    # The coordinator's decision (b) of 12-09 (lane FIX-A): Enter at the person question is told, after the questions,
    # the notice's first sentence alone -- the screen said nothing there. MUTANTS: the sentence kept unsaid where every
    # person question was put at a prompt; the one round's notice taken as said where it said nothing of the patient.
    "bookings, Enter": (flow.cli._COUNTED_IN_ROWS_SAID,),
}
_NOT_SAID = {
    "cohort, Enter": ("but not how the columns go together",),
    "encounters, the patient answered 1 then kept": ("press Enter (the default) to keep them hidden",),
    "diagnoses, Enter": (
        "type the number of the answer that says so", "dx_code (the patient:",
        "dx_code. If one of them holds codes or a measurement -- an admission type, a ward, a discharge code",
        # Second review, item 6: the old promise that 1 alone keeps the codes. MUTANT: the old Enter line.
        "type 1: the twin then writes a code",
    ),
    # Item 6: the patient's note on a date column the rule reads as dates, and on a column read as one more ID number.
    # MUTANT: the note on every column a rule decided.
    "perioperative, Enter": ("case_date_serial (the patient:", "the twin reads the column that way"),
    "encounters, --person encounter_id": ("patient_nbr (the patient:",),
    "encounters, nobody": ("AND MIGHT BE CODES.\n  'encounter_id'",),
    # Item 19: a column none of whose codes enough patients have is said hidden, never also "read as codes".
    # MUTANT: the codes' line naming every column Enter read as codes.
    "unit serials, Enter": ("read as codes at Enter",),
    # Second review item 10: at a keyboard, the units-row notice is left out, its question put in the round. MUTANT:
    # the file's notices not filtered by the round's questions.
    "units row, Enter": ("THE ROW UNDER YOUR COLUMN NAMES NAMES THEIR UNITS", "the questions below ask you about it"),
    "units row, nobody": ("the questions below ask you about it",),
    "encounters, a word no answer is": (
        "leave the question unanswered", "leave the question open", "press Enter for the answer",
    ),
    # ...and the sentence comes without the notice's heading and its question put again (decision (b)).
    "bookings, Enter": ("HOW THIS RUN COUNTED YOUR TABLE", "written as codes, as a patient number's do"),
}


@pytest.mark.parametrize("case", sorted(set(_SAID) | set(_NOT_SAID)))
def test_each_rule_of_the_physician_review_reads_true_on_its_screen(tmp_path: pathlib.Path, case: str) -> None:
    """What each screen must say and must not (lane FIX-C, the physician review of 40f): the rules in `_SAID` and
    `_NOT_SAID`, each red on the mutant named beside it."""
    said, _asked = _said(case, tmp_path)
    flat = said.replace("\r", "")
    # ...a sentence of a question screen is cut into short lines since the owner's first trial of 12-10, so each rule's
    # words are also read with every run of spaces and line feeds as one space.
    words_only = " ".join(flat.split())
    for words in _SAID.get(case, ()):
        assert words in flat or " ".join(words.split()) in words_only, (words, flat[:6000])
    for words in _NOT_SAID.get(case, ()):
        assert words not in flat and " ".join(words.split()) not in words_only, (
            words, flat[flat.find(words) - 600:][:1500]
        )


def test_the_refused_way_back_ends_with_a_line_to_copy(tmp_path: pathlib.Path) -> None:
    """The way back of a twin's last lines, run as printed, with an answer that changes the summary: this computer's
    record refuses it, and the run ends with one plain sentence and the line that says no file has left this computer
    -- which, run as printed, makes the twin (lane FIX-C, the physician review of 40f, item 5: the refusal named
    `--replace-description` and nothing more).

    MUTANT: `_refused_record_said` not printed -- no line to copy after the refusal.

    The same refusal's line that starts again, which a notice of it promised (the second review, item 13), comes
    before it: the person named the twin's folder (`--out-dir`), so the end says to move the twin's files out of it,
    leaving the folder where it is -- which done, the line runs as printed, its Enter answers changing the summary the
    refusal's line just made, so that only the word it carries lets it through.

    MUTANT: `_aside_said` saying "move this twin's folder aside" whatever the person typed -- the line, run so,
    names a folder that is not there. MUTANT: the line that starts again without `--replace-description` -- refused.
    """
    table, _patients = lane._encounters(tmp_path / "enc")
    # ...the first twin made with nobody at the keyboard, so a question stays open and its end gives the line that
    # answers it (since the owner's ruling of 2026-12-14 Enter answers the encounter number's ID-number question
    # `identifier`, the patient being named, and no question stays open after Enter here).
    said = _run(["twin", f"{table}"], table, None)
    taught = [line.strip() for line in said.split("\n") if line.strip().startswith("synthtwin twin ") and "--answers" in line]
    assert taught, said[-3000:]
    screen: "list[tuple[str, str]]" = []
    keyboard = flow._Planned({"LOOK LIKE ID NUMBERS": "1, encounter_id measurement"}, table.parent / "elsewhere")
    refused = flow.cli.run(measures.shell_words(taught[0])[1:], screen=screen, ask=keyboard)
    told = "".join(text for _stream, text in screen)
    assert refused.verdict == results.REFUSED, told[-3000:]
    lines = told.rstrip("\n").split("\n")
    assert lines[-2].startswith("If no file of the first twin of this table has left this computer"), lines[-4:]
    copied = lines[-1].strip()
    assert copied.startswith("synthtwin twin ") and copied.endswith("--replace-description"), copied
    started = [place for place in range(len(lines)) if lines[place].startswith("TO START AGAIN, every question")]
    assert started and lines[started[0]].startswith(
        "TO START AGAIN, every question asked again: move this twin's files out of its folder, if any are there, "
        "leaving the folder where it is, then run this line."
    ), lines[-6:]
    start = lines[started[0] + 1].strip()
    assert "--out-dir" in start and "--answers" not in start and start != copied, start
    folder = table.parent / "encounters-synthtwin"
    kept = table.parent / "kept"
    shutil.copytree(folder, kept)
    screen = []
    keyboard = flow._Planned({"LOOK LIKE ID NUMBERS": "1, encounter_id measurement"}, table.parent / "elsewhere")
    made = flow.cli.run(measures.shell_words(copied)[1:], screen=screen, ask=keyboard)
    assert made.verdict in (results.NO_MISS, results.MISSED), "".join(text for _stream, text in screen)[-3000:]
    shutil.rmtree(folder)
    shutil.copytree(kept, folder)
    (table.parent / "moved-out").mkdir()
    for one in folder.iterdir():
        one.rename(table.parent / "moved-out" / one.name)
    screen = []
    keyboard = flow._Planned({}, table.parent / "elsewhere")
    made = flow.cli.run(measures.shell_words(start)[1:], screen=screen, ask=keyboard)
    assert made.verdict in (results.NO_MISS, results.MISSED), "".join(text for _stream, text in screen)[-3000:]
    assert [head for head in keyboard.heads if "LOOK LIKE ID NUMBERS" in head], keyboard.heads


def test_a_refused_line_that_starts_again_is_said_once(tmp_path: pathlib.Path) -> None:
    """A run this computer's record refused, typed with no questions file and nothing to write over, whose notice
    promised the line that starts again (lane FIX-C, the physician review of 40f, second review, item 13): the
    refusal's own line is that line, so the end says both in one block -- never the same line twice under two
    headings, one sending the person to move a folder the run never made -- and the line, run as printed, makes the
    twin, every question asked again.

    MUTANT: the line that starts again printed beside the refusal's whatever they are -- the same line twice.
    """
    table, _patients = lane._encounters(tmp_path / "enc")
    _run(["twin", f"{table}"], table, {})
    (table.parent / "encounters-synthtwin").rename(table.parent / "encounters-synthtwin-first")
    screen: "list[tuple[str, str]]" = []
    keyboard = flow._Planned({"LOOK LIKE ID NUMBERS": "1, encounter_id measurement"}, table.parent / "elsewhere")
    refused = flow.cli.run(["twin", f"{table}"], screen=screen, ask=keyboard)
    told = "".join(text for _stream, text in screen)
    assert refused.verdict == results.REFUSED, told[-3000:]
    lines = told.rstrip("\n").split("\n")
    assert lines[-2] == (
        "TO START AGAIN, every question asked again: if no file of the first twin of this table has left this "
        "computer, run this line, which says so and makes the new summary and twin in place of the first:"
    ), lines[-6:]
    copied = lines[-1].strip()
    assert copied.endswith("--replace-description"), copied
    assert [line.strip() for line in lines].count(copied) == 1, lines[-8:]
    assert "aside" not in "\n".join(lines[-6:]), lines[-6:]
    screen = []
    keyboard = flow._Planned({}, table.parent / "elsewhere")
    made = flow.cli.run(measures.shell_words(copied)[1:], screen=screen, ask=keyboard)
    assert made.verdict in (results.NO_MISS, results.MISSED), "".join(text for _stream, text in screen)[-3000:]
    assert [head for head in keyboard.heads if "LOOK LIKE ID NUMBERS" in head], keyboard.heads


def test_the_lines_on_how_columns_go_together_speak_a_physicians_words_on_a_twins_screen(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The three lines on how the columns go together that a table with no chain, or one too large to relate whole,
    prints (lane FIX-C, the physician review of 40f, second review, item 9): on a twin's screen, no "family table",
    "published", "description" or "inside record"; `synthtwin profile` keeps its own words.

    MUTANT: `_degraded_line` without its twin branch -- red.
    """
    from synthtwin import chain

    sized = chain.size_decision(1000, 5, 5)
    monkeypatch.setattr(flow.cli, "_set_aside_for_size", lambda statistical: ("a", "b"))
    statistical: "dict[str, object]" = {"ladder": ["x", "y", "z"]}
    session = flow.cli._Session([], None)
    session.twin_step = True
    flow.cli._OPEN.sessions += [session]
    try:
        lines = (flow.cli._chain_line(None), flow.cli._guard_line(sized), flow.cli._degraded_line(sized, statistical))
    finally:
        del flow.cli._OPEN.sessions[len(flow.cli._OPEN.sessions) - 1]
    for line in lines:
        assert line.strip().startswith("How columns go together"), line
        assert not coder_words(line), (line, coder_words(line))
    assert "family table" in flow.cli._chain_line(None) and "description" in flow.cli._degraded_line(sized, statistical)


def test_the_last_blocks_way_back_with_no_line_to_answer_is_the_line_that_starts_again(tmp_path: pathlib.Path) -> None:
    """The last block of a twin whose columns wait for an answer while no line answers them -- no questions file was
    kept (lane FIX-C, the physician review of 40f, second review, item 13): "run synthtwin twin on your table again at
    a keyboard" was refused by the files already in the twin's folder; the block names the line that starts again,
    and marks the run, so the end prints it.

    MUTANT: the block's old sentence -- the run unmarked, no line at the end.
    """
    table, _patients = lane._encounters(tmp_path / "enc")
    _run(["twin", f"{table}"], table, None)
    described = table.parent / "encounters-synthtwin" / "encounters-profile.json"
    session = flow.cli._Session([], None)
    session.twin_step = True
    flow.cli._OPEN.sessions += [session]
    try:
        block = flow.cli._made_up_columns_said(f"{described}", "")
    finally:
        del flow.cli._OPEN.sessions[len(flow.cli._OPEN.sessions) - 1]
    assert (
        "To answer these questions now, the line at the end of this run that starts again asks every question again."
        in block
    ), block
    assert session.from_the_start and not coder_words(block), coder_words(block)


def test_a_typed_persons_line_counts_only_where_its_notice_is_shown() -> None:
    """The line a twin's end prints for a typed person different on every row follows a notice the person read (lane
    FIX-C, the physician review of 40f, second review, item 7): made while a held description's screen is held, the
    mark counts only where that screen is shown (`_Session.person_instead_held`, `_screen_given_back`), so a round
    that drops the held screen, and the notice with it, ends with no line for a notice nobody read.

    MUTANT: the mark made at once while the screen is held -- the line counted from a dropped screen.
    """
    for shown in (False, True):
        session = flow.cli._Session([], None)
        session.twin_step = True
        session.persons_typed = ["encounter_id"]
        session.screen_held = True
        session.real_screen = []
        flow.cli._OPEN.sessions += [session]
        try:
            flow.cli._rows_counted_said(["encounter_id"], ["patient_nbr"], ["patient_nbr"])
            flow.cli._screen_given_back(shown)
        finally:
            del flow.cli._OPEN.sessions[len(flow.cli._OPEN.sessions) - 1]
        assert session.person_instead == (("encounter_id", "patient_nbr") if shown else ("", "")), shown
        told = "".join(text for _stream, text in session.screen) if isinstance(session.screen, list) else ""
        assert ("the line at the end of this run makes the twin again with patient_nbr" in told) == shown, told


# A valid value for each option `synthtwin twin` reads (tests/test_table_floor.py's, on a table of `age` and `site`).
_TWIN_VALUES: "dict[str, list[str]]" = {
    "--out-dir": ["@out"], "--replace": [], "--seed": ["7"], "--person": ["age"], "--identifier": ["age"],
    "--code": ["site"], "--measurement": ["age"], "--decimal-comma": ["age"], "--date-column": ["age"],
    "--date-count": ["age", "excel-1900"], "--century": ["age=1900"], "--twelve-hour": ["age"], "--day-first": [],
    "--first-row": ["names"], "--metadata-rows": ["0"], "--delimiter": [","], "--sheet": ["Sheet1"],
    "--answers": ["@answers"], "--smallest-group": ["20"], "--keep-value": ["north"], "--missing-value": ["-999"],
    "--name": ["study-visits"], "--replace-description": [], "--new-key": [], "--private-folder": ["@private"],
    "--stay": ["site"],
}


def test_every_option_a_twin_reads_is_kept_in_the_lines_it_teaches(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Every option `synthtwin twin` reads, typed with a value, is in the command line its end teaches, which the parser
    reads back to the same options (lane FIX-C, the third Codex review of 40f, item 5: `--name` was left out, and this
    computer's record refuses a table's content under another name, `--replace-description` or not). The list is the
    parser's own (`_READ_BY`), so an option added later fails here until it is given a value. `--replace-description`
    is each line's own to add; `--new-key` is left out once a secret file stands, which refuses it.

    MUTANT: `_twin_again` without `--name` -- red.
    """
    assert sorted(_TWIN_VALUES) == sorted(flow.cli._READ_BY[flow.cli._TWIN])
    places = {"@out": f"{tmp_path / 'out'}", "@answers": f"{tmp_path / 'q.json'}", "@private": f"{tmp_path / 'mine'}"}
    typed = ["twin", f"{tmp_path / 'visits.csv'}"]
    for option, values in _TWIN_VALUES.items():
        typed += [option] + [places.get(value, value) for value in values]
    read = flow.cli._parse_arguments(typed, None)
    for stands in (True, False):
        monkeypatch.setattr(flow.cli, "_a_secret_file_stands", lambda: stands)
        again = flow.cli._parse_arguments(flow.cli._twin_again(f"{read.given}", read)[1:], None)
        for field in dataclasses.fields(read):
            if field.name not in ("replace_description", "new_key"):
                assert getattr(again, field.name) == getattr(read, field.name), field.name
        assert read.replace_description and not again.replace_description
        assert read.new_key and again.new_key == (not stands)


def _line_after(said: str, heading: str) -> str:
    """The line a twin's end prints under ``heading``, as the person copies it."""
    lines = said.split("\n")
    at = [place for place in range(len(lines)) if lines[place].startswith(heading)]
    assert at, said[-2500:]
    return lines[at[0] + 1].strip()


def test_the_lines_to_make_the_twin_again_keep_the_tables_name(tmp_path: pathlib.Path) -> None:
    """After `synthtwin twin TABLE --name ...`, the line that starts again and the line that makes the twin again with
    the column that repeats as the patient both carry the name, and each, run as printed once the folder is moved
    aside, is accepted by this computer's record (lane FIX-C, the third Codex review of 40f, item 5: the record holds
    the table's content under its typed name and refused both lines, which named it otherwise).

    MUTANT: `_twin_again` without `--name` -- both lines refused.
    """
    alone = _patient_alone(tmp_path / "plain")
    said = _run(["twin", f"{alone}", "--name", "study-visits"], alone, None)
    start = _line_after(said, "TO START AGAIN, every question asked again:")
    assert "--name study-visits" in start and start.endswith("--replace-description"), start
    (alone.parent / "encounters-synthtwin").rename(alone.parent / "encounters-synthtwin-first")
    screen: "list[tuple[str, str]]" = []
    made = flow.cli.run(measures.shell_words(start)[1:], screen=screen, ask=flow._Planned({}, alone.parent / "x"))
    assert made.verdict in (results.NO_MISS, results.MISSED), "".join(text for _stream, text in screen)[-3000:]
    table, _patients = lane._encounters(tmp_path / "enc")
    said = _run(["twin", f"{table}", "--person", "encounter_id", "--name", "study-encounters"], table, {})
    instead = _line_after(said, "TO MAKE THE TWIN AGAIN WITH patient_nbr AS THE PATIENT")
    assert "--name study-encounters" in instead and "--person patient_nbr" in instead, instead
    (table.parent / "encounters-synthtwin").rename(table.parent / "encounters-synthtwin-first")
    screen = []
    made = flow.cli.run(measures.shell_words(instead)[1:], screen=screen, ask=flow._Planned({}, table.parent / "x"))
    assert made.verdict in (results.NO_MISS, results.MISSED), "".join(text for _stream, text in screen)[-3000:]
    assert lane._settings_named(lane._described(table)) == ["patient_nbr"]


def _awkward(folder: pathlib.Path) -> pathlib.Path:
    """1,500 rows: a record number a row, and two columns of small whole numbers whose names hold an apostrophe before a
    space, a backtick, and a word the plain words change ("description")."""
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "scores.csv"
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["record_no", "a' description_score", "c`description_count"])
        for row in range(1500):
            writer.writerow([f"{100000 + row}", f"{row % 31}", f"{row % 17}"])
    return path


def test_an_unattended_run_prints_every_awkward_column_name_as_the_table_writes_it(tmp_path: pathlib.Path) -> None:
    """Nobody at the keyboard, a record number declared, two columns whose names hold an apostrophe before a space, a
    backtick and "description": the checklist and every other notice print each name as the table writes it (lane
    FIX-C, the third Codex review of 40f, item 4: the checklist printed `a' summary_score`, a column the table does not
    have, because the names a notice keeps were recorded only with the questions file, after it).

    MUTANT: the names not recorded at the read (`_Session.table_names` left empty there) -- red.
    """
    table = _awkward(tmp_path / "awkward")
    said = _run(["twin", f"{table}", "--identifier", "record_no"], table, None)
    assert "\n  'a' description_score' -- " in said, said[:5000]
    assert "c`description_count" in said, said[:5000]
    for converted in ("summary_score", "summary_count"):
        assert converted not in said, said[said.find(converted) - 800:][:1600]


def test_the_lines_the_end_promises_run_as_printed(tmp_path: pathlib.Path) -> None:
    """The two lines a twin's end prints for a notice's way back, each run as printed (lane FIX-C, the physician
    review of 40f, second review, items 7 and 13): the line that makes the twin again with the column that repeats
    as the patient, in place of a typed person different on every row, and the line that starts again where a notice
    sent the person to a question no answering line puts -- each after its folder is moved aside, as the end says,
    makes a twin, refused by nothing, the second asking every question again.

    MUTANT: the line that starts again without the word that says no file has left this computer -- red here, and
    refused by this computer's record where its answers change the summary (the refused case's line, run after it).
    """

    def line_after(said: str, heading: str) -> str:
        lines = said.split("\n")
        at = [place for place in range(len(lines)) if lines[place].startswith(heading)]
        assert at, said[-2500:]
        return lines[at[0] + 1].strip()

    table, _patients = lane._encounters(tmp_path / "enc")
    said = _run(["twin", f"{table}", "--person", "encounter_id"], table, {})
    taught = line_after(said, "TO MAKE THE TWIN AGAIN WITH patient_nbr AS THE PATIENT")
    assert taught.endswith("--replace-description") and "--person patient_nbr" in taught, taught
    (table.parent / "encounters-synthtwin").rename(table.parent / "encounters-synthtwin-first")
    screen: "list[tuple[str, str]]" = []
    again = flow.cli.run(measures.shell_words(taught)[1:], screen=screen, ask=flow._Planned({}, table.parent / "x"))
    assert again.verdict in (results.NO_MISS, results.MISSED), "".join(text for _stream, text in screen)[-2500:]
    assert lane._settings_named(lane._described(table)) == ["patient_nbr"]
    alone = _patient_alone(tmp_path / "plain")
    said = _run(["twin", f"{alone}"], alone, None)
    taught = line_after(said, "TO START AGAIN, every question asked again:")
    # ...each line saying that no file has left this computer, without which a run whose answers change the summary
    # is refused (the run of the refused case's line below changes it).
    assert taught.endswith("--replace-description"), taught
    (alone.parent / "encounters-synthtwin").rename(alone.parent / "encounters-synthtwin-first")
    keyboard = flow._Planned({}, alone.parent / "x")
    screen = []
    again = flow.cli.run(measures.shell_words(taught)[1:], screen=screen, ask=keyboard)
    shown = "".join(text for _stream, text in screen)
    assert again.verdict in (results.NO_MISS, results.MISSED), shown[-2500:]
    assert [head for head in keyboard.heads if "NUMBER COLUMNS" in head], keyboard.heads
    # ...and that run, at a keyboard, whose notices promised nothing, prints no such line: a notice of a held
    # description's screen that was never shown marks nothing (`_Session.from_the_start_held`).
    assert "TO START AGAIN" not in shown, shown[-2500:]


def test_the_line_that_starts_again_runs_as_printed_in_its_windows_form(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The line that starts again, printed in its Windows form on any computer (`cli._on_windows` giving True), for a
    table in a folder whose name holds a backslash -- a character that form prints bare, as it prints a Windows path's
    -- is read back whole as the shell it was printed for reads it, and, run once the folder is moved aside, makes the
    twin.

    CI run 48770468852 (release 40f): every Windows job of shards 3 and 5 failed where four cases of this file and one
    of tests/test_askfix_round.py split such a line with `shlex.split`, whose POSIX reading takes a bare backslash as
    an escape -- "There is no file at C:\\UsersrunneradminAppData..." -- while PowerShell runs the line as printed.
    Those cases split it with `measures.shell_words` now, which reads it as that shell does; this one reads the same
    form on this computer, so the POSIX reading of a Windows line is red here and not on Windows alone.

    MUTANT: the line split by `shlex.split` -- the folder's backslash read as an escape, the table not found: red.
    """
    monkeypatch.setattr(flow.cli, "_on_windows", lambda: True)
    alone = _patient_alone(tmp_path / "Ana\\Maria" / "plain")
    said = _run(["twin", f"{alone}"], alone, None)
    taught = _line_after(said, "TO START AGAIN, every question asked again:")
    assert f" {alone} " in f" {taught} " and taught.endswith("--replace-description"), taught
    (alone.parent / "encounters-synthtwin").rename(alone.parent / "encounters-synthtwin-first")
    screen: "list[tuple[str, str]]" = []
    again = flow.cli.run(measures.shell_words(taught)[1:], screen=screen, ask=flow._Planned({}, alone.parent / "x"))
    assert again.verdict in (results.NO_MISS, results.MISSED), "".join(text for _stream, text in screen)[-2500:]


def test_the_line_that_starts_again_runs_as_printed_in_command_prompt(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The line that starts again, in its Windows form on any computer, for a table in a folder whose name holds a
    space and an apostrophe -- `Ana Maria's visits`, as a Windows user's folders are named -- is read alike by Command
    Prompt and by PowerShell (models of each and of the C runtime's reading of a command line,
    `measures.command_prompt_words` and `measures.shell_words`), says so, and, run once the folder is moved aside,
    makes the twin.

    Lane CIFIX1: such a path was written in PowerShell's single quotes, which Command Prompt reads as letters, so the
    line reached the program there as three words, quote marks and all -- and Command Prompt is the window the
    bundle opens where PowerShell is blocked, and the one docs/TECHNICAL.md's install sends a Windows user to.

    MUTANT: every quoted value in PowerShell's single quotes, as before -- Command Prompt reads other words: red.
    """
    monkeypatch.setattr(flow.cli, "_on_windows", lambda: True)
    alone = _patient_alone(tmp_path / "Ana Maria's visits" / "plain")
    said = _run(["twin", f"{alone}"], alone, None)
    lines = said.split("\n")
    at = [place for place in range(len(lines)) if lines[place].startswith("TO START AGAIN, every question asked again:")]
    assert at, said[-2500:]
    taught = lines[at[0] + 1].strip()
    assert lines[at[0] + 2] == "  (copy the line as it is, quote marks and all: they keep each name whole)", lines[at[0]:]
    words = measures.command_prompt_words(taught)
    assert words == measures.shell_words(taught, windows=True), taught
    assert words[2] == f"{alone}" and words[-1] == "--replace-description", words
    (alone.parent / "encounters-synthtwin").rename(alone.parent / "encounters-synthtwin-first")
    screen: "list[tuple[str, str]]" = []
    again = flow.cli.run(words[1:], screen=screen, ask=flow._Planned({}, alone.parent / "x"))
    assert again.verdict in (results.NO_MISS, results.MISSED), "".join(text for _stream, text in screen)[-2500:]
