"""The question screens after the owner's first own trial of the twin (12-10), each rule red on its own mutant.

THE OWNER, A PHYSICIAN, RAN `synthtwin twin` ON THE PUBLIC DIABETES TABLE AND
SAID WHAT STOPPED HIM. The patient question showed its answers as [1] and
[3], and he took the answer Enter gives for "option 2"; the list of ID
numbers and short code lists grouped four columns well, but did not say what
else he could type, or how to disagree about one column alone; a drug column
was listed hidden on the last screen, and no question had asked him about
it; releasing the rare values of fourteen columns took fourteen names typed
by hand; arrow keys pressed at a prompt went into the answer as `^[[A`; and
every screen was a wall of sentences, one sentence a line of three hundred
characters. He called the screen of number columns ("measurements or
codes") amazing, and it keeps its words.

What each case pins, with the mutant that turns it red:

- a key code a terminal sends for an arrow key is taken out of a typed
  line, and a line of nothing else holds no answer -- asked again at the
  keyboard since the owner's ruling of 2026-12-14 (`cli._without_key_codes`
  left out of `cli._asked`);
- a question's answers are numbered 1 to n, none marked as the one Enter
  gives since that ruling (`cli._key_shown` giving each answer's old fixed
  number);
- each column of the list of ID numbers says what synthtwin reads it as and
  what to type to change it alone, and that line, after the list's [1],
  changes that column alone (the lines left out);
- the word `all` at the rare values answers every column listed as its
  name typed does, byte for byte, and the list's [1] releases none
  (`cli._every_word` giving no word);
- a column hidden with no question put is said so on the last screen, with
  why and that no answer about it changes it, and where its name is typed
  at a list it is not on (`cli._hidden_unasked_said` giving '';
  `cli._not_on_the_list_said` giving nothing);
- a column of a question several columns raised is answered on its own by
  its name and a number (`cli._read_one_answer` reading no name);
- the ages question says what 90 means (the owner's rule of 12-11);
- no line of a question screen is longer than 100 characters, and the
  screen of number columns keeps every sentence it had.

Every table is invented here, small, with the owner's two floors lowered by
this file alone, as tests/test_askfix_round.py lowers them.
"""

from __future__ import annotations

import csv
import json
import pathlib
import random
import types

import pytest

import keyboard
import test_askfix_round as askfix
import test_q_flow_one_round as flow
from synthtwin import asking, cli, parsing, taxonomy

# The longest line a question screen may print (the owner's first trial: "about 80 to 100 characters").
LONGEST = 100


@pytest.fixture(autouse=True)
def _small_floors(monkeypatch: pytest.MonkeyPatch) -> None:
    """The table floor at 1,000 rows and 100 people, for this file's small tables only."""
    monkeypatch.setattr(parsing, "TABLE_ROW_FLOOR", askfix.ROW_FLOOR)
    monkeypatch.setattr(parsing, "TABLE_PEOPLE_FLOOR", askfix.PEOPLE_FLOOR)


def _flat(text: str) -> str:
    """Words of a screen with every run of spaces and line feeds read as one space: a sentence cut into short lines."""
    return " ".join(text.split())


def _visits(folder: pathlib.Path, seed: int = 7, rows: int = 2400, rare_only: bool = False) -> pathlib.Path:
    """Visits of patients shaped as the public diabetes table's drug columns: `drug_a` and `drug_b` hold a few values
    on 4 to 6 rows each (rare values, put the rare values question), `drug_c` holds one value on 15 rows of 3 patients
    beside `No` everywhere else (the owner's glipizide-metformin: since his ruling of 12-11, lane STATREV-2, it keeps
    `No` and pools the rare value, with no question put), three laboratory codes written with a leading zero, and a
    count of days; patient numbers all six figures wide, so the patient is named at WHO IS EACH ROW ABOUT?. ``seed``
    draws another table of the same shape: this computer's record refuses a second, different summary of one table,
    and each case runs with its own record. ``rare_only`` writes `drug_c` as five values, each on 15 rows of 3
    patients, and blank on every other row: no value of it is one 11 patients hold, so none can be kept and the column
    is hidden whatever the answer, with no question put."""
    draw = random.Random(seed)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "visits.csv"
    held = 75 if rare_only else 15
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["patient_nbr", "lab_a", "lab_b", "lab_c", "drug_a", "drug_b", "drug_c", "time_in_hospital"])
        for row in range(rows):
            patient = f"{900000 + row // 5}" if row < held else f"{100000 + draw.randint(0, 1600)}"
            if rare_only:
                drug_c = ("Up", "Down", "Steady", "Low", "High")[row // 15] if row < held else ""
            else:
                drug_c = "Up" if row < held else "No"
            writer.writerow([
                patient,
                *[f"{draw.randint(1, 999):04d}" for _ in range(3)],
                "Up" if row in (20, 40, 60, 80, 100, 120) else "Down" if row in (30, 50, 70, 90) else "No",
                "Steady" if row in (25, 45, 65, 85, 105) else "No",
                drug_c,
                f"{draw.randint(1, 14)}",
            ])
    return path


def _clocks(folder: pathlib.Path, rows: int = 2400) -> pathlib.Path:
    """Three columns of times of day whose hour is 1 to 12, with no AM or PM, beside a patient number: the three raise
    the same question, put once for the three."""
    draw = random.Random(11)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "vitals.csv"
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["patient_nbr", "seen_at", "dosed_at", "fed_at"])
        for _row in range(rows):
            writer.writerow(
                [f"{135 + 1777 * draw.randint(0, 1600)}"]
                + [f"{draw.randint(1, 12)}:{draw.randint(0, 59):02d}" for _ in range(3)]
            )
    return path


def _ages(folder: pathlib.Path, rows: int = 2400) -> pathlib.Path:
    """A column of ages in years, some past 89, beside a patient number and a count of days."""
    draw = random.Random(13)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "stays.csv"
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["patient_nbr", "age", "time_in_hospital"])
        for _row in range(rows):
            writer.writerow([f"{135 + 1777 * draw.randint(0, 1600)}", f"{draw.randint(18, 99)}", f"{draw.randint(1, 14)}"])
    return path


def _age_groups(folder: pathlib.Path, top: "tuple[str, ...]", seed: int = 17, rows: int = 2400) -> pathlib.Path:
    """Ages written as ten-year groups, `[0-10)` to `[80-90)`, and ``top`` for the ages from 90 (split evenly among its
    groups), beside a patient number: as the public diabetes table writes its ages."""
    draw = random.Random(seed)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "stays.csv"
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["patient_nbr", "age", "time_in_hospital"])
        for _row in range(rows):
            age = draw.randint(18, 99)
            group = f"[{age // 10 * 10}-{age // 10 * 10 + 10})" if age < 90 else top[draw.randrange(len(top))]
            writer.writerow([f"{135 + 1777 * draw.randint(0, 1600)}", group, f"{draw.randint(1, 14)}"])
    return path


def _screens(said: str) -> str:
    """The question screens of a run: from its first question to the end of its last screen."""
    start = min(said.index(head) for head in ("COLUMN(S) CAN BE READ", "QUESTION 1 OF", "COLUMN(S) LOOK LIKE") if head in said)
    last = said.index("BEFORE ANYTHING IS WRITTEN", start)
    # ...the last screen's last answer, "or stop here: press Ctrl+C or Ctrl+D" since the owner's ruling of 2026-12-14,
    # with the indented lines it runs onto.
    end = said.find("stop here: press Ctrl+C", last)
    if end < 0:
        return said[start:]
    after = said[end:].split("\n")
    kept = 1
    while kept < len(after) and after[kept].startswith(" "):
        kept += 1
    return said[start: end + len("\n".join(after[:kept]))]


# -- arrow keys at a prompt -------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("typed", "read"),
    [
        ("\x1b[A\x1b[B", ""),
        ("gen\x1b[Dder", "gender"),
        ("\x1bOA2", "2"),
        ("\x1b[1;5C3", "3"),
        ("\x1b[3~drug_a", "drug_a"),
        ("\x1bx", "x"),
        ("drug_a, drug_b", "drug_a, drug_b"),
        ("", ""),
    ],
)
def test_the_key_codes_of_arrow_keys_are_taken_out_of_a_typed_line(typed: str, read: str) -> None:
    """An arrow, Home, End, Delete or a function key typed at a prompt reaches the line as ESC and the characters after
    it (the owner's trial screen held `^[[A^[[B` after a prompt); each such sequence is taken out, and every other
    character is kept as typed."""
    assert cli._without_key_codes(typed) == read


def test_arrow_keys_then_enter_at_a_question_is_no_answer(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Arrow keys typed at the patient question, then Enter, hold no answer: at the keyboard the question says an
    answer is needed and is put again, never refused as a wrong word, and the answer typed after it is taken (the
    owner's ruling of 2026-12-14: Enter alone answered the question until then).

    MUTANT: `cli._asked` handing the typed line on as it came -- the question refuses it as a wrong word ("Please
    type one of the numbers offered").
    """
    table, _patients = askfix._encounters(tmp_path / "arrows")
    typed = iter(["\x1b[A\x1b[B", "2"])

    def terminal(_prompt: str) -> "str | None":
        session = cli._current()
        if session is not None and session.heading_now.startswith("Column 1 of 1"):
            return next(typed, keyboard.as_enter_did())
        return keyboard.as_enter_did()

    monkeypatch.setattr(cli, "_terminal_ask", terminal)
    screen: "list[tuple[str, str]]" = []
    result = cli.run(["twin", f"{table}"], screen=screen, ask=cli.TERMINAL)
    said = "".join(text for _stream, text in screen)
    assert result.verdict in ("no-miss", "missed"), said[-3000:]
    asked = flow._section(said, "Column 1 of 1: 'patient_nbr'")
    assert "Please type" not in asked and "An answer is needed here" in asked, asked
    assert askfix._settings_named(askfix._described(table)) == ["patient_nbr"]


def test_a_line_is_read_as_typed_where_a_column_name_holds_a_key_code(monkeypatch: pytest.MonkeyPatch) -> None:
    """Codex's review of release 40g, item 2: beside a column `marker` of real ages, a column named `mark`, ESC, `[A`,
    `er` typed at the ages list was read as `marker` once its arrow's code was taken out, and the real ages past 89 of
    `marker` were published. Where a column of the table holds an ESC in its name, a typed line is read as typed;
    elsewhere the arrow keys are taken out as before.

    MUTANT: `cli._key_codes_out` taking the key codes out whatever the names -- the first line reads `marker`: red.
    """
    odd = "mark\x1b[Aer"
    session = cli._Session(screen=[], ask=[odd])
    session.table_names = ("marker", odd)
    monkeypatch.setattr(cli._OPEN, "sessions", [session])
    assert cli._asked("> ") == odd
    plain = cli._Session(screen=[], ask=["gen\x1b[Dder"])
    plain.table_names = ("gender", "marker")
    monkeypatch.setattr(cli._OPEN, "sessions", [plain])
    assert cli._asked("> ") == "gender"


# -- numbered answers, none marked -------------------------------------------------------------------------------------


def test_the_answers_are_numbered_from_one_and_none_is_marked(tmp_path: pathlib.Path) -> None:
    """The patient question of an encounters extract: its answers are [1] to [4] -- the question's two, the typed "not
    sure" that keeps it hidden, the owner's ruling of 2026-12-14, and the number of a stay -- never an old fixed
    number; no answer is marked as the one Enter gives; and the last line says the numbers to type.

    MUTANT: `cli._key_shown` giving each answer's old fixed number (`identifier` is [3]).
    """
    table, _patients = askfix._encounters(tmp_path / "numbered")
    result, said, _keyboard = flow._twin(table, {})
    assert result.verdict in ("no-miss", "missed"), said[-3000:]
    asked = flow._section(said, "Column 1 of 1: 'patient_nbr'")
    assert "[1] no, not the patient" in asked and "[2] yes, the patient or participant" in asked, asked
    assert "[3] neither, or you are not sure" in asked and "[4] the number of a stay" in asked, asked
    assert "Enter ->" not in asked and "(the default)" not in asked, asked
    assert "To answer, type the number of the answer that fits: 1, 2, 3 or 4." in _flat(asked), asked


def test_the_number_shown_beside_an_answer_is_the_answer_typed(monkeypatch: pytest.MonkeyPatch) -> None:
    """A person question offering `keep` and `identifier` reads 2 as `identifier` -- the number shown beside it -- and
    refuses 3, which no answer of it shows; the answer's own word is taken too, and `m`, the letter release 40f took
    there for `keep` (Codex's review of release 40g, item 4).

    MUTANT: `cli._key_shown` giving each answer's old fixed number -- 2 is refused; `m` read only where
    `measurement` is offered -- it is asked again: red.
    """
    question = asking.Question(
        "member_ref", taxonomy.ROLE_IDENTIFIER, asking.BECAUSE_REPEATS_AND_MANY, "repeats",
        [choice for choice in asking._person_choices(taxonomy.ROLE_IDENTIFIER, 11)
         if choice.answer in (asking.ANSWER_KEEP, asking.ANSWER_IDENTIFIER)],
        asking.ANSWER_KEEP,
    )
    assert cli._keys_of(question) == (("1", asking.ANSWER_KEEP), ("2", asking.ANSWER_IDENTIFIER))
    # ...3 is the typed "not sure" since the owner's ruling of 2026-12-14 (a person question keeps it hidden), and 4 is
    # no answer of it.
    for typed, expected in ((["2"], [question.name]), (["4", "3"], []), (["identifier"], [question.name]), (["m"], [])):
        said: "list[str]" = []
        keys = iter(typed)
        monkeypatch.setattr(cli, "_say", lambda text, end="\n": said.append(text))
        monkeypatch.setattr("builtins.input", lambda _prompt: next(keys))
        put = cli._put_the_questions([question])
        assert put is not None and put[1] == expected, (typed, said)
        assert ("Please type one of the numbers offered" in " ".join(said)) == (typed[0] == "4"), said


def test_an_entry_s_answers_are_numbered_from_one() -> None:
    """An entry of the questions file put at the keyboard numbers its answers 1 to n, as a column's question does.

    MUTANT: `cli._entry_keys` giving each answer its old fixed number or its word (`no` and `yes` in brackets).
    """
    record = types.SimpleNamespace(
        section="asked", read_as_now="", offers=[types.SimpleNamespace(answer=word) for word in ("no", "yes", "keep")]
    )
    assert cli._entry_keys(record) == (("1", "no"), ("2", "yes"), ("3", "keep"))  # type: ignore[arg-type]


# -- the list of ID numbers, a column at a time -------------------------------------------------------------------------


def test_each_column_of_the_id_list_says_what_enter_does_and_what_to_type_for_it_alone(tmp_path: pathlib.Path) -> None:
    """Each column of the list of ID numbers and short code lists says, under its name, what synthtwin reads it as (the
    list's [1]; Enter until the owner's ruling of 2026-12-14) and what to type to change it alone -- for a column kept
    hidden, the words to type after its name, only if it holds codes or a measurement, never its name and `code` as a
    line to copy (a list of serials copied so would write every serial); that line typed after [1] changes that column
    alone.

    MUTANT: the lines left out -- the list says what [1] does to all of them at once.
    """
    table, _patients = askfix._encounters(tmp_path / "enter")
    result, said, _keyboard = flow._twin(table, {})
    assert result.verdict in ("no-miss", "missed"), said[-3000:]
    listed = flow._section(said, "COLUMN(S) LOOK LIKE ID NUMBERS")
    lines = listed.split("\n")
    at = lines.index("  encounter_id")
    block = lines[at: lines.index("", at)]
    # ...an ID number as its line reads it (lane FIX-A1's ruling, typed since lane FIX-C1's).
    assert "      synthtwin reads it as: an ID number, kept hidden." in block, block
    assert (
        "If it holds codes or a measurement: type its name, then code or measurement."
        in " ".join(" ".join(block).split())
    ), block
    # ...and never the column's name and `code` as one line to copy (the physician's second reading of 12-08).
    assert "encounter_id code" not in said
    at = lines.index("  admission_kind_id")
    block = lines[at: lines.index("", at)]
    assert "      its name is read as: the hospital admission" in block, block
    assert "      synthtwin reads it as: codes." in block, block
    assert "      To keep it hidden instead, type:  admission_kind_id hide" in block, block
    # ...the line typed changes that column alone.
    other, _patients = askfix._encounters(tmp_path / "typed", 2401)
    typed, said_typed, _keyboard = flow._twin(other, {"LOOK LIKE ID NUMBERS": "1, discharge_disposition_id hide"})
    assert typed.verdict in ("no-miss", "missed"), said_typed[-3000:]
    roles = askfix._roles(askfix._described(other))
    assert roles["discharge_disposition_id"] == taxonomy.ROLE_IDENTIFIER
    assert roles["admission_kind_id"] != taxonomy.ROLE_IDENTIFIER
    assert roles["admission_source_id"] != taxonomy.ROLE_IDENTIFIER


# -- the rare values: every column at once, by a word typed -------------------------------------------------------------


def _released_columns(table: pathlib.Path) -> "dict[str, object]":
    """The description's column blocks and the questions file's answers, as written."""
    folder = table.parent / f"{table.stem}-synthtwin"
    described = json.loads((folder / f"{table.stem}-profile.json").read_text(encoding="utf-8"))
    questions = json.loads((folder / f"{table.stem}-questions.json").read_text(encoding="utf-8"))
    answered = sorted(
        (f"{entry.get('column')}", f"{entry.get('your_answer')}")
        for section in ("asked", "answered_before")
        for entry in questions.get(section, [])
        if entry.get("your_answer")
    )
    return {"columns": described["columns"], "answered": answered}


def test_all_answers_every_column_of_the_rare_values_as_their_names_typed(tmp_path: pathlib.Path) -> None:
    """`all` typed at the rare values is every column of the list typed by name: the same description and the same
    answers, and the last screen says both released; the list's [1] there releases none.

    MUTANT: `cli._every_word` giving no word -- `all` is refused and, [1] typed after it, nothing is released.

    The second table is the first's bytes, so it is described on a computer of its own (`fixtures.another_installation`):
    since the owner's ruling of 2026-12-14 Enter answers the laboratory codes' ID-number questions `identifier`, the
    patient being named, so the description publishes relations between columns, and this computer's record refuses a
    second, different summary of the same table -- the one the second run's questions are first worked out on -- as
    it refuses one on release 40j wherever relations are published.
    """
    import fixtures

    words, said, _keyboard = flow._twin(_visits(tmp_path / "all"), {"COLUMNS WITH RARE VALUES": "all"})
    assert words.verdict in ("no-miss", "missed"), said[-3000:]
    asked = flow._section(said, "COLUMNS WITH RARE VALUES")
    assert "or type the word all to show the rare values of every column listed above" in _flat(asked), asked
    last = _flat(flow._section(said, "BEFORE ANYTHING IS WRITTEN"))
    assert "released by your answers, said to name nothing the rule protects: drug_a, drug_b" in last, last
    with fixtures.another_installation(tmp_path / "second-computer"):
        names, said_names, _keyboard = flow._twin(
            _visits(tmp_path / "names"), {"COLUMNS WITH RARE VALUES": "drug_a drug_b"}
        )
    assert names.verdict == words.verdict, said_names[-3000:]
    assert _released_columns(tmp_path / "all" / "visits.csv") == _released_columns(tmp_path / "names" / "visits.csv")
    _enter, said_enter, _keyboard = flow._twin(_visits(tmp_path / "enter", 8), {})
    assert "released by your answers: none" in flow._section(said_enter, "BEFORE ANYTHING IS WRITTEN")


def test_a_list_holding_a_column_named_all_takes_no_such_word() -> None:
    """A column named `all`, whatever its capitals, is typed by its name: the word is not offered beside it."""
    assert cli._every_word(("drug_a", "drug_b")) == "all"
    assert cli._every_word(("drug_a", "ALL")) == ""


# -- a column hidden with no question put ------------------------------------------------------------------------------

_HIDDEN_WHY = (
    "drug_c not asked, because no answer about it can change this: a value in it belongs to fewer than 11 patients "
    "(however many rows it is on), and synthtwin never shows such a value, as it could point to them."
)


def test_a_column_hidden_with_no_question_is_said_why_on_the_last_screen(tmp_path: pathlib.Path) -> None:
    """The owner: "Why is glipizide-metformin showing up as hidden? I made no option on that." A column hidden whatever
    the answer -- a value in it that fewer than 11 patients hold -- is listed hidden on the last screen with one
    sentence under it: why, and that no answer about it changes it. A column hidden by the answer typed at its question
    has no such sentence. (Glipizide-metformin itself keeps its `No` since the owner's ruling of 12-11, lane STATREV-2:
    the column hidden here holds no value 11 patients have, `rare_only`.)

    MUTANT: `cli._hidden_unasked_said` giving '' -- the column is listed with no word of why.
    """
    table = _visits(tmp_path / "why", rare_only=True)
    result, said, _keyboard = flow._twin(table, {})
    assert result.verdict in ("no-miss", "missed"), said[-3000:]
    last = flow._section(said, "BEFORE ANYTHING IS WRITTEN")
    assert _HIDDEN_WHY in _flat(last), last
    assert _flat(last).count("not asked, because") == 1, last
    assert askfix._roles(askfix._described(table))["drug_c"] == taxonomy.ROLE_IDENTIFIER


def test_a_column_typed_at_a_list_it_is_not_on_is_told_why(tmp_path: pathlib.Path) -> None:
    """`drug_c` typed with `drug_a` at the rare values, which do not list it: the line is refused, and the screen says
    `drug_c` is not on the list and why it is hidden; nothing typed in the refused line is released.

    MUTANT: `cli._not_on_the_list_said` giving nothing -- only "Please type the names of columns listed above".
    """
    result, said, _keyboard = flow._twin(
        _visits(tmp_path / "typed", rare_only=True), {"COLUMNS WITH RARE VALUES": "drug_a, drug_c"}
    )
    assert result.verdict in ("no-miss", "missed"), said[-3000:]
    asked = _flat(flow._section(said, "COLUMNS WITH RARE VALUES"))
    assert (
        "'drug_c' is not on this list: it is hidden, and no answer about it can change this: a value in it belongs "
        "to fewer than 11 patients"
    ) in asked, asked
    assert "Please type 1 to keep the rare values hidden, or the names of columns listed above" in asked
    assert "released by your answers: none" in flow._section(said, "BEFORE ANYTHING IS WRITTEN")


# -- a question several columns raised, one of them answered alone -----------------------------------------------------


def test_one_column_of_a_question_several_raised_is_answered_alone_by_its_name(tmp_path: pathlib.Path) -> None:
    """Three columns of times with no AM or PM raise one question, put once; `1, dosed_at 2` answers `dosed_at` alone
    as a 12-hour clock, the number shown beside that answer, and the two others the reading [1] keeps (Enter's until
    the owner's ruling of 2026-12-14: every column of the question needs its answer on the line now).

    MUTANT: `cli._read_one_answer` reading no column's name (`_Session.group_now` never read) -- the line is refused
    and, the reading kept typed after it, no column is read on a 12-hour clock.
    """
    table = _clocks(tmp_path / "group")
    result, said, _keyboard = flow._twin(table, {"Columns 2 to 4 of 4": "1, dosed_at 2"})
    assert result.verdict in ("no-miss", "missed"), said[-3000:]
    asked = flow._section(said, "Columns 2 to 4 of 4")
    assert "[2] a 12-hour clock written without AM or PM" in asked, asked
    assert (
        "To answer one column on its own, type the number for all the others, then its name and the number of its "
        "answer"
    ) in _flat(asked), asked
    assert "Please type" not in asked, asked
    settings = askfix._described(table)["settings"]
    assert isinstance(settings, dict) and settings["forced_twelve_hour_clocks"] == ["dosed_at"]


def test_the_example_of_one_column_s_own_answer_is_typed_as_printed() -> None:
    """Codex's review of release 40g, item 3: beside a column `dose time`, the example for `dose  time` was cut into
    short lines with its sentence, which read its two spaces as one, so typed as printed it answered the other column.
    Where cutting would change the name, the example stands on a line of its own, as written; an ordinary name keeps
    the one sentence.

    MUTANT: the example cut with its sentence whatever the name -- `dose  time 2` is not on the screen: red.
    """
    odd = cli._one_column_alone_said("dose  time", "2")
    assert "\n      1, dose  time 2\n" in odd, odd
    plain = cli._one_column_alone_said("dosed_at", "2")
    assert "for example: 1, dosed_at 2 (several: put a comma between them)" in _flat(plain), plain
    assert "\n      " not in plain, plain


# -- what 90 means, on the ages question and the last screen ------------------------------------------------------------


def test_the_ages_question_says_that_90_means_90_or_older(tmp_path: pathlib.Path) -> None:
    """The owner's rule of 12-11: an age of 90 or more written as a number is written 90, meaning "90 or older"; the
    ages question says so, and the last screen says it beside the ages capped.

    MUTANT: the old Enter line ("the twin writes every value from 90 up as 90") -- no word of "90 or older".
    """
    result, said, _keyboard = flow._twin(_ages(tmp_path / "ages"), {})
    assert result.verdict in ("no-miss", "missed"), said[-3000:]
    asked = _flat(flow._section(said, "AGES OVER 89"))
    assert 'an age of 90 or more written as a number is written 90, which means "90 or older"' in asked, asked
    assert "if it is NOT an age, type" in asked, asked
    last = _flat(flow._section(said, "BEFORE ANYTHING IS WRITTEN"))
    assert 'ages capped at 90 (90 means "90 or older"): age' in last, last


@pytest.mark.parametrize(
    ("top", "enter", "last"),
    [
        (("[90-100)",), "keep its groups as written",
         "age groups kept as your table writes them (one group holds every age of 90 or more): age"),
        (("90-94", "95+"), "join its groups from 90", "age groups from 90 joined into one group: age"),
    ],
)
def test_the_ages_list_and_the_last_screen_say_what_enter_does_to_age_groups(
    tmp_path: pathlib.Path, top: "tuple[str, ...]", enter: str, last: str
) -> None:
    """The owner's rulings of 12-11 on the screens: a column of age groups only one of which holds the ages of 90 or more
    (his table's `[90-100)`) is kept as the table writes it, and the ages' list and the last screen say so of that
    column; two groups from 90 (`90-94`, `95+`) are joined into one, said so; neither is said "capped at 90".

    MUTANT: the screens reading no column of age groups apart (`_Session.held_ages_kept` and `held_ages_joined` left
    empty) -- each is said read as an age and capped at 90.
    """
    result, said, _keyboard = flow._twin(_age_groups(tmp_path / "groups", top), {})
    assert result.verdict in ("no-miss", "missed"), said[-3000:]
    asked = _flat(flow._section(said, "AGES OVER 89"))
    assert f"age {enter} age" in asked, asked
    final = _flat(flow._section(said, "BEFORE ANYTHING IS WRITTEN"))
    assert last in final, final
    assert "ages capped at 90: none" in final, final


# -- short lines, and the screen of number columns as it was ----------------------------------------------------------


@pytest.mark.parametrize("kind", ["encounters", "visits", "clocks", "ages"])
def test_no_line_of_a_question_screen_is_longer_than_a_hundred_characters(tmp_path: pathlib.Path, kind: str) -> None:
    """Every line from the first question to the end of the last screen, what Enter did typed at every prompt, is at most 100
    characters (the owner's first trial: sentences of three hundred characters on one line).

    MUTANT: `cli._short_lines` handing its text back whole.
    """
    table = (
        askfix._encounters(tmp_path / kind)[0] if kind == "encounters"
        else _visits(tmp_path / kind) if kind == "visits"
        else _clocks(tmp_path / kind) if kind == "clocks"
        else _ages(tmp_path / kind)
    )
    result, said, _keyboard = flow._twin(table, {})
    assert result.verdict in ("no-miss", "missed"), said[-3000:]
    long = [line for line in _screens(said).split("\n") if len(line) > LONGEST]
    assert long == [], long


def test_the_screen_of_number_columns_keeps_every_sentence_it_had(tmp_path: pathlib.Path) -> None:
    """The owner called the screen of number columns ("measurements or codes") amazing: its sentences and their order
    are those of release 40f, cut into short lines and nothing else -- but Enter's line, the list's [1] typed since the
    owner's ruling of 2026-12-14, said with what it does to the twin and what it shows under HIPAA.

    MUTANT: any of its sentences reworded.
    """
    result, said, _keyboard = flow._twin(_visits(tmp_path / "numbers"), {})
    assert result.verdict in ("no-miss", "missed"), said[-3000:]
    asked = _flat(flow._section(said, "NUMBER COLUMNS: MEASUREMENTS OR CODES?"))
    kept = [
        (
            "These columns are read as measurements, so the twin keeps their averages, their spreads and how they "
            "move with the other columns: time_in_hospital A coding system and a column of counts are written alike, "
            "so only you know which these are. [1] keep these readings -- the twin keeps each measurement's average, "
            "spread and how it moves with the other columns, and each column read as codes keeps its codes as said "
            "above -- HIPAA: real numbers of the measurements -- their averages, spreads and the values at their ends "
            f"that {shared} share -- are shown in the summary of your table To change one, type its "
            f"name and code (a coding system: the twin writes a value as it is only where {shared} share it) or hide "
            "(an ID number: the twin shows none of its values), for example: time_in_hospital code"
        )
        for shared in (asking.shared_by(11, True), asking.shared_by(11, False))
    ]
    assert kept[0] in asked or kept[1] in asked, asked
