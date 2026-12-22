"""Lane FIX-C1: the owner's ruling of 2026-12-14 -- no answer by Enter, at any question.

"Nobody should be able to just press Enter without looking at the answers. We are not responsible for someone else's
choice; we are responsible for providing the options and explaining them in clear language. Let's simply not allow the
Enter." And the tool must not suggest an answer that is accepted by pressing Enter.

What is pinned here:

- THE CLASS, CLOSED STRUCTURALLY: every function of the command that reads a typed line (`cli._asked`) also routes a
  line that holds no answer to `cli._an_answer_is_needed`, so a future prompt that reads a line cannot take a blank
  (`test_every_line_reader_refuses_a_blank`), and no other function reads the terminal.
- THE CLASS, CLOSED BY A GENERATED SWEEP OVER EVERY QUESTION KIND: each kind of the one round (`cli._KINDS_IN_ORDER`,
  read from the product, so a kind added later is swept or the sweep fails), and every other prompt -- a column's
  question (held, the person's, one with a reading of its own), a question several columns raised, the list of ID
  numbers, WHO ARE THE ROWS ABOUT?, the entries of the rounds after the files, the second askings and the last screen
  -- given a blank line: at the keyboard (the terminal) the prompt says an answer is needed, puts its answers again and
  takes the typed one after; where the lines are handed in, the prompt stops the run (`blank_refused`).
- END TO END: a twin run at the keyboard where every prompt is first given a blank line describes the table as the
  run typing every answer at once does; a run whose lines are handed in with a blank is refused, exit status 1,
  nothing written, and its screen lists each question still unanswered with how to answer it; a blank in a later
  round stops the run there, the files written before standing.
- THE ORDER PROBLEM (the coordinator's item 2): an ID-number column answered `hide` at the list before the patient is
  named waits for the round's end -- release 40j and lane FIX-A1's head refused CMS SynPUF-shaped claims for it
  ("reads as 1 person"); now the beneficiary typed at WHO IS EACH ROW ABOUT? takes the three as ID numbers, and with no
  patient named they stay hidden, their questions open.
- THE SCREENS: no "(the default)", no "Enter ->" mark, no "press Enter" for an answer; each answer of a question says
  what it shows under HIPAA where it changes what is shown.
"""
from __future__ import annotations

import ast
import json
import pathlib
import re
import typing

import pytest

import keyboard
import test_askfix_round as lane
import test_fixa1_count_names_and_enter_ids as fixa1
import test_q_flow_one_round as flow
from synthtwin import asking, cli, parsing, results, taxonomy

_SOURCE = pathlib.Path(cli.__file__)


@pytest.fixture
def _small_floors(monkeypatch: pytest.MonkeyPatch) -> None:
    """The table floor at 1,000 rows and 100 people, for this file's small tables only."""
    monkeypatch.setattr(parsing, "TABLE_ROW_FLOOR", 1000)
    monkeypatch.setattr(parsing, "TABLE_PEOPLE_FLOOR", 100)


# -- THE CLASS, CLOSED STRUCTURALLY -----------------------------------------------------------------------------------


def _functions_calling(tree: ast.Module, name: str) -> "dict[str, ast.FunctionDef]":
    """Every function of the module (nested ones by their own name) whose body calls ``name``."""
    found: "dict[str, ast.FunctionDef]" = {}
    for node in ast.walk(tree):
        if not isinstance(node, ast.FunctionDef):
            continue
        for inner in ast.walk(node):
            if isinstance(inner, ast.Call) and isinstance(inner.func, ast.Name) and inner.func.id == name:
                found[node.name] = node
    return found


def test_every_line_reader_refuses_a_blank() -> None:
    """Every function that reads a typed line (`cli._asked`) also calls `cli._an_answer_is_needed`, and only
    `cli._terminal_ask` calls `input`: a prompt added later that reads a line without refusing a blank fails here.

    MUTANT: `_an_answer_is_needed` taken out of `_read_a_list_line` (a blank there was every column as the list read
    it until the owner's ruling) -- red; and red on the behavioural sweep below.
    """
    tree = ast.parse(_SOURCE.read_text(encoding="utf-8"))
    readers = _functions_calling(tree, "_asked")
    assert set(readers) >= {"_read_one_answer", "_read_a_list_line", "_the_one_round"}, sorted(readers)
    refusing = set(_functions_calling(tree, "_an_answer_is_needed"))
    assert not set(readers) - refusing, sorted(set(readers) - refusing)
    assert set(_functions_calling(tree, "input")) == {"_terminal_ask"}


def test_no_screen_word_names_an_answer_by_enter() -> None:
    """No text the command composes says "(the default)", marks an answer `Enter ->` or tells the person to press
    Enter for an answer: the only words naming Enter are those saying it answers nothing, and the Windows keys that
    end the answers.

    MUTANT: any one old line put back ("Enter (the default) = keep these readings.") -- red.
    """
    tree = ast.parse(_SOURCE.read_text(encoding="utf-8"))
    documented: "set[int]" = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.Module)) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant):
                documented.add(id(first.value))
    allowed = ("Pressing Enter alone answers nothing", "pressing Enter alone answers nothing",
               "Ctrl+Z, then Enter", "like Enter pressed alone")
    found: "list[str]" = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in documented:
            text = node.value
            for word in allowed:
                text = text.replace(word, "")
            if re.search(r"\(the default\)|Enter ->|[Pp]ress Enter|Enter:|at Enter|Enter was pressed", text):
                found += [f"{node.lineno}: {node.value[:120]}"]
    assert not found, "\n".join(found)


# -- THE CLASS, CLOSED BY A GENERATED SWEEP OVER EVERY QUESTION KIND -------------------------------------------------


def _offer(answer: str, means: str) -> results.Offer:
    return results.Offer(answer, means, "what the summary publishes")


def _records_of(kind: str) -> "list[results.Asked]":
    """Two entries of the questions file of one kind of the one round, as `cli._round_kind` reads them."""
    harbor = (_offer(asking.ANSWER_SAFE_HARBOR_NO, "none of these"), _offer(asking.ANSWER_SAFE_HARBOR_YES, "yes"))
    if kind == cli._KIND_SUBJECT:
        return [results.Asked(
            asking.BETWEEN_COLUMNS, 1, "", "", asking.ROWS_PER_PERSON, "nobody said", "",
            (_offer(asking.ANSWER_ONE_ROW_EACH, "one row each"),
             _offer(asking.ANSWER_NO_PERSON_COLUMN, "several rows, no column says whose")),
            False, asking.ROWS_PER_PERSON,
        )]
    reasons = {
        cli._KIND_HARBOR: (results.SECTION_ASKED, asking.BECAUSE_SAFE_HARBOR_ZIPS, asking.ANSWER_IDENTIFIER, harbor),
        cli._KIND_AGES: (results.SECTION_ASKED, asking.BECAUSE_SAFE_HARBOR_AGES, asking.SAFE_HARBOR_TOP_CODED, harbor),
        cli._KIND_DATED: (results.SECTION_ASKED, asking.BECAUSE_SAFE_HARBOR_DATED_VALUES, "", harbor),
        cli._KIND_MORE: (results.SECTION_ASKED, asking.BECAUSE_SAFE_HARBOR_FEW_VALUES, "", harbor),
        cli._KIND_CHECKLIST: (
            results.SECTION_CHECKLIST, asking.BECAUSE_LISTED, asking.ANSWER_MEASUREMENT,
            (_offer(asking.ANSWER_MEASUREMENT, "measurements"), _offer(asking.ANSWER_CODE, "codes"),
             _offer(asking.ANSWER_IDENTIFIER, "ID numbers")),
        ),
        cli._KIND_OTHER: (
            results.SECTION_ASKED, asking.BECAUSE_COMMA, asking.ANSWER_MEASUREMENT,
            (_offer(asking.ANSWER_MEASUREMENT, "a decimal point"), _offer(asking.ANSWER_DECIMAL_COMMA, "a comma")),
        ),
    }
    section, reason, now, offers = reasons[kind]
    return [
        results.Asked(section, place, name, "continuous", reason, "a shape.", now, offers, False, name)
        for place, name in ((1, "lab_one"), (2, "lab_two"))
    ]


class _Terminal:
    """The person at the terminal: a blank line first at every prompt, then the answer that does what Enter did."""

    def __init__(self) -> None:
        self.blanks = 0
        self.typed: "list[str]" = []
        self._last = ""

    def __call__(self, _prompt: str) -> "str | None":
        session = cli._current()
        here = (session.heading_now, session.options_now) if session is not None else ("", "")
        if f"{here}" != self._last:
            self._last = f"{here}"
            self.blanks += 1
            return ""
        answer = keyboard.as_enter_did()
        self.typed += [answer]
        return answer


def _one_round_on() -> bool:
    """The session's one round on, so a question two columns raised is put as one (`cli._question_groups`)."""
    session = cli._current()
    assert session is not None
    session.one_round = True
    return True


def _in_a_session(ask: object, act: "typing.Callable[[], object]") -> "tuple[object, cli._Session, str]":
    """``act`` run inside a run's session with ``ask`` as its reader; what it returned, the session and its screen."""
    screen: "list[tuple[str, str]]" = []
    session = cli._Session(screen, ask)  # type: ignore[arg-type]
    session.subject_columns = ("lab_one", "lab_two", "patient_key")
    cli._OPEN.sessions += [session]
    try:
        got = act()
    finally:
        del cli._OPEN.sessions[len(cli._OPEN.sessions) - 1]
    return got, session, "".join(text for _stream, text in screen)


def _prompts() -> "list[tuple[str, typing.Callable[[], object]]]":
    """Every prompt of the command, each with a call that puts it on screen: the one round's kinds GENERATED from
    `cli._KINDS_IN_ORDER`, then every other prompt."""
    def asked(name: str, role: str, reason: str, shape: str, taken: str, choices: "list[asking.Choice]") -> asking.Question:
        return asking.Question(name=name, role=role, reason=reason, shape=shape, choices=choices, taken=taken)

    three = [
        asking.Choice(asking.ANSWER_MEASUREMENT, "measurements", "p"), asking.Choice(asking.ANSWER_CODE, "codes", "p"),
        asking.Choice(asking.ANSWER_IDENTIFIER, "ID numbers", "p"),
    ]
    question = asked(
        "lab_one", "continuous", asking.BECAUSE_EACH_ON_ONE_ROW, "the values are written in figures",
        asking.ANSWER_MEASUREMENT, three,
    )
    person = asked(
        "patient_key", "continuous", asking.BECAUSE_REPEATS_AND_MANY, "they repeat", asking.ANSWER_KEEP,
        [asking.Choice(asking.ANSWER_KEEP, "no, not the patient", "p"),
         asking.Choice(asking.ANSWER_IDENTIFIER, "yes, the patient", "p")],
    )
    two = [asking.Choice(asking.ANSWER_MEASUREMENT, "a decimal point", "p"),
           asking.Choice(asking.ANSWER_DECIMAL_COMMA, "a comma", "p")]
    comma = asked("lab_two", "continuous", asking.BECAUSE_COMMA, "a comma between figures", asking.ANSWER_MEASUREMENT, two)
    grouped = [
        asked(name, "continuous", asking.BECAUSE_COMMA, "a comma between figures", asking.ANSWER_MEASUREMENT, two)
        for name in ("lab_one", "lab_two")
    ]
    listed = [
        asked(name, "identifier", asking.BECAUSE_EACH_ON_ONE_ROW, "every value written in figures",
              asking.ANSWER_IDENTIFIER, three)
        for name in ("lab_one", "lab_two")
    ]
    prompts: "list[tuple[str, typing.Callable[[], object]]]" = [
        (f"the one round's {kind}", lambda kind=kind: cli._put_one_prompt(kind, _records_of(kind), 1, 1))
        for kind in cli._KINDS_IN_ORDER
    ]
    prompts += [
        ("a held column's question", lambda: cli._put_the_questions([question], ("lab_one",))),
        ("the person question", lambda: cli._put_the_questions([person], ("patient_key",))),
        ("a column's question with a reading of its own", lambda: cli._put_the_questions([comma])),
        ("a question several columns raised", lambda: _one_round_on() and cli._put_the_questions(grouped)),
        ("the list of ID numbers", lambda: cli._put_the_record_numbers(listed)),
        ("WHO ARE THE ROWS ABOUT?", lambda: cli._subject_question_on_screen(("lab_one", "lab_two"))),
        ("the entries after the files", lambda: cli._put_the_entries(_records_of(cli._KIND_OTHER) + _records_of(cli._KIND_SUBJECT))),
        ("an age asked once more", lambda: cli._an_age_released_again(["age"])),
        ("the person asked once more", lambda: cli._a_person_released_again(person, asking.ANSWER_KEEP, True)),
        ("the last screen", lambda: cli._the_one_round([])),
    ]
    return prompts


_PROMPT_NAMES = [name for name, _put in _prompts()]


def test_the_sweep_reads_every_kind_of_the_one_round() -> None:
    """The sweep's kinds are the product's own (`cli._KINDS_IN_ORDER`): a kind added later is swept, and every kind
    `cli._put_one_prompt` puts has a record that `cli._round_kind` reads as that kind."""
    for kind in cli._KINDS_IN_ORDER:
        assert {cli._round_kind(record) for record in _records_of(kind)} == {kind}, kind
    assert [name for name in _PROMPT_NAMES if name.startswith("the one round's")] == [
        f"the one round's {kind}" for kind in cli._KINDS_IN_ORDER
    ]


@pytest.mark.parametrize("name", _PROMPT_NAMES)
def test_a_blank_line_handed_in_stops_every_prompt(name: str) -> None:
    """A line handed in that holds no answer (a script's, a pipe's, a library run's list of lines): the prompt gives
    no answer and the run is marked to stop -- never Enter's old answer, at every prompt kind.

    MUTANT: `_an_answer_is_needed` answering True with nobody to ask (it puts the prompt again, reading the next line)
    -- red on every prompt."""
    put = dict(_prompts())[name]
    got, session, said = _in_a_session([""], put)
    assert session.blank_refused, (name, got, said[-1500:])
    assert got is None or got == ([], True) or (isinstance(got, tuple) and got[1] is True), (name, got)
    assert "An answer is needed here" not in said


@pytest.mark.parametrize("name", _PROMPT_NAMES)
def test_a_blank_line_at_the_keyboard_is_asked_again_at_every_prompt(name: str) -> None:
    """At the terminal: a blank line makes the prompt say an answer is needed and put its answers again, each with
    what it does, and the typed answer that follows is taken -- at every prompt kind.

    MUTANT: `_an_answer_is_needed` saying nothing (`_AN_ANSWER_IS_NEEDED` emptied) -- red; `_Session.options_now`
    not said again -- red."""
    put = dict(_prompts())[name]
    terminal = _Terminal()
    original = cli._terminal_ask
    cli._terminal_ask = terminal  # type: ignore[assignment]
    try:
        got, session, said = _in_a_session(cli.TERMINAL, put)
    finally:
        cli._terminal_ask = original  # type: ignore[assignment]
    assert not session.blank_refused, name
    assert got is not None, (name, said[-2000:])
    needed = said.count("An answer is needed here")
    assert needed >= 1 and needed == terminal.blanks, (name, needed, terminal.blanks, said[-2000:])
    assert all(answer for answer in terminal.typed), terminal.typed
    # ...and the answers said again after the words: the prompt's own answers, as it lists them.
    after = said[said.index("An answer is needed here"):]
    assert session.options_now.strip()[:40] in after or "type" in after, (name, after[:800])


# -- END TO END ------------------------------------------------------------------------------------------------------


@pytest.mark.usefixtures("_small_floors")
def test_a_twin_at_the_keyboard_with_a_blank_at_every_prompt_describes_as_the_typed_answers_do(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The encounters extract at the terminal, a blank line first at every prompt: each prompt says an answer is
    needed and is answered after, and the description is the one the run typing every answer at once writes (the
    roles of every column, the person named, the answers kept).

    The second run is a person's on another computer, with a data folder of its own: since lane FIXD1 (the owner's
    ruling of 2026-12-14) the [1] of the number columns is the person's answer for each column, written into the
    questions file and declared in the description, so on one computer its record of earlier summaries would hold
    the first run's finished summary against the second's after its first questions alone -- the start-again rule
    of release 40f (the physician review, second review, item 13), which is not what this case measures.

    MUTANT: the blank taken as the prompt's standing reading again (`_read_one_answer` returning ``standing``) -- the
    counts of blanks and of "An answer is needed" differ."""
    first, _people = lane._encounters(tmp_path / "blanks")
    terminal = _Terminal()
    screen: "list[tuple[str, str]]" = []
    original = cli._terminal_ask
    cli._terminal_ask = terminal  # type: ignore[assignment]
    try:
        result = cli.run(["twin", f"{first}"], screen=screen, ask=cli.TERMINAL)
    finally:
        cli._terminal_ask = original  # type: ignore[assignment]
    said = "".join(text for _stream, text in screen)
    assert result.verdict in (results.NO_MISS, results.MISSED), said[-3000:]
    assert terminal.blanks >= 4 and said.count("An answer is needed here") == terminal.blanks, said[-3000:]
    second, _people = lane._encounters(tmp_path / "typed")
    other = tmp_path / "another computer"
    other.mkdir()
    monkeypatch.setenv("XDG_DATA_HOME", f"{other}")
    monkeypatch.setenv("LOCALAPPDATA", f"{other}")
    typed, typed_said, _keyboard = flow._twin(second, {})
    assert typed.verdict in (results.NO_MISS, results.MISSED), typed_said[-3000:]

    def described(table: pathlib.Path) -> "tuple[object, ...]":
        folder = table.parent / f"{table.stem}-synthtwin"
        document = json.loads((folder / f"{table.stem}-profile.json").read_text(encoding="utf-8"))
        questions = json.loads((folder / f"{table.stem}-questions.json").read_text(encoding="utf-8"))
        roles = {f"{block['name']}": f"{block['role']}" for block in document["columns"]}
        kept = {f"{entry['column']}": f"{entry['your_answer']}" for entry in questions["answered_before"]}
        return roles, document["settings"]["person_columns"], kept

    assert described(first) == described(second)


@pytest.mark.usefixtures("_small_floors")
def test_a_blank_line_handed_in_refuses_the_run_and_lists_every_question_left(tmp_path: pathlib.Path) -> None:
    """The encounters extract, its answers handed in as a list whose first line is blank: the run is refused, its exit
    status 1, nothing written (no folder), and the screen says why and lists each question still unanswered -- the
    patient's question with its three answers in words, the list of ID numbers with how it is answered -- and how to
    answer them; no default is applied (no description, no questions file).

    MUTANT: the blank taken as Enter's old answer -- the run goes on and writes its files."""
    table, _people = lane._encounters(tmp_path / "piped")
    screen: "list[tuple[str, str]]" = []
    result = cli.run(["twin", f"{table}"], screen=screen, ask=["", "2", "1", "1", "go"])
    said = "".join(text for _stream, text in screen)
    assert result.verdict == results.REFUSED and results.exit_code(result) == 1, said[-2000:]
    assert not (table.parent / f"{table.stem}-synthtwin").exists()
    assert not result.files
    words = " ".join(said.split())
    assert "A line handed in held no answer at 'Column 1 of 1: 'patient_nbr''" in words, words[-3000:]
    assert "nothing was written and your table was not changed" in words
    assert "Each question still unanswered, and how to answer it" in words
    listed = words[words.index("Each question still unanswered"):]
    assert "'patient_nbr' (what it holds): 1 = no, not the patient" in listed, listed[:1500]
    assert "2 = yes, the patient or participant" in listed and "3 = neither, or you are not sure" in listed
    assert "the list COLUMN(S) LOOK LIKE ID NUMBERS OR SHORT CODE LISTS (encounter_id, admission_kind_id" in listed
    assert "then, at BEFORE ANYTHING IS WRITTEN, go makes the files" in listed
    assert "run the same command at a keyboard" in listed


@pytest.mark.usefixtures("_small_floors")
def test_a_blank_line_handed_in_at_the_last_screen_writes_nothing(tmp_path: pathlib.Path) -> None:
    """Every question answered, then a blank line at BEFORE ANYTHING IS WRITTEN, where Enter started the writing
    until the owner's ruling: refused, nothing written."""
    table, _people = lane._encounters(tmp_path / "last")
    screen: "list[tuple[str, str]]" = []
    result = cli.run(["twin", f"{table}"], screen=screen, ask=["2", "1", "1", ""])
    said = "".join(text for _stream, text in screen)
    assert result.verdict == results.REFUSED and results.exit_code(result) == 1, said[-2000:]
    assert "A line handed in held no answer at 'BEFORE ANYTHING IS WRITTEN'" in " ".join(said.split())
    assert not (table.parent / f"{table.stem}-synthtwin").exists()


def test_a_blank_line_handed_in_at_a_later_round_stops_there_the_files_standing(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`synthtwin profile` at a keyboard whose questions come after the files (the one round off, as the suite runs
    the rounds after the files): a blank line handed in at the later round's first question stops the run there --
    refused, exit status 1 -- and the three files the first description wrote stand, the questions left listed.

    MUTANT: a blank at a later round read as the end of the answers (the run goes on, exit 0)."""
    monkeypatch.setattr(cli, "_PROFILE_ONE_ROUND", False)
    table = tmp_path / "commas.csv"
    rows = ["lab_value,ward"] + [f"\"{10 + place % 90},{place % 7}\",W{place % 5}" for place in range(1200)]
    table.write_text("\n".join(rows) + "\n", encoding="utf-8", newline="\n")
    screen: "list[tuple[str, str]]" = []
    result = cli.run(["profile", f"{table}"], screen=screen, ask=[""], small_tables_refused=False)
    said = "".join(text for _stream, text in screen)
    if "MORE QUESTION(S)" not in said:
        pytest.skip("this table raised no question after the files on this platform")
    assert result.verdict == results.REFUSED and results.exit_code(result) == 1, said[-2000:]
    assert "the files written above stand as they are" in " ".join(said.split())
    assert (tmp_path / "commas-profile.json").is_file() and (tmp_path / "commas-questions.json").is_file()


# -- THE ORDER PROBLEM: AN ID NUMBER ANSWERED BEFORE THE PATIENT IS NAMED --------------------------------------------


_IDS = fixa1._IDS


def _claims_answered(folder: pathlib.Path, listed: str, subject: str) -> "tuple[results.Result, str, pathlib.Path]":
    table, _real = fixa1._claims(folder)
    result, said = fixa1._twin_on_a_computer(
        table, {"COLUMN(S) LOOK LIKE ID NUMBERS": listed, "WHO IS EACH ROW ABOUT": subject}
    )
    return result, said, table


_EVERY_ONE_HIDDEN = "bene_key hide, claim_no hide, at_npi hide, ddctbl_amt hide"


@pytest.mark.usefixtures("_small_floors")
@pytest.mark.parametrize("listed", [_EVERY_ONE_HIDDEN, "1", "2", "2, claim_no hide"])
def test_an_id_number_answered_before_the_patient_waits_for_the_patient(tmp_path: pathlib.Path, listed: str) -> None:
    """CMS SynPUF-shaped claims: `hide` typed for the claim number, the physician's number and the deductible at the
    list (the beneficiary's key is listed too) -- or the list's [1], or its [2], or [2] beside one name typed -- before
    any column is named the patient, then the beneficiary typed at
    WHO IS EACH ROW ABOUT?: the run is NOT refused (release 40j and lane FIX-A1's head refused it, "reads as 1 person",
    for `hide` typed, measured), the three are ID numbers held and joining nobody, the patient is the beneficiary and
    the diagnosis code one physician's claims alone hold is no longer made up; the last screen says the three were
    taken once the patient was named.

    MUTANT: `cli._ids_taken_once_named` returning [] (the three left open: the diagnosis made up whole); the answer
    taken at once, never waiting (refused, "reads as 1 person")."""
    result, said, table = _claims_answered(tmp_path / "named", listed, "bene_key")
    assert result.verdict in (results.NO_MISS, results.MISSED), said[-3000:]
    assert "reads as 1 person" not in said and "below its floor" not in said
    # ...every column of the list answered on the first line: never put again.
    assert "Each column of the list needs an answer" not in said
    document, questions, twin = fixa1._outputs(table)
    roles = fixa1._roles(document)
    for name in _IDS:
        assert roles[name] == taxonomy.ROLE_IDENTIFIER, (name, roles)
    assert roles["dx1"] != taxonomy.ROLE_IDENTIFIER, roles
    assert fixa1._person_columns(document) == ["bene_key"]
    before = fixa1._answers(questions, "answered_before")
    assert {name: before.get(name) for name in _IDS} == {name: "identifier" for name in _IDS}, before
    screen = " ".join(flow._section(said, "BEFORE ANYTHING IS WRITTEN").split())
    line = screen[screen.index("ID numbers by your answer at their list, the patient being named:"):]
    assert all(name in line[: line.index(" -- ")] for name in _IDS), line[:400]


@pytest.mark.usefixtures("_small_floors")
@pytest.mark.parametrize("subject", ["2", "3"])
def test_an_id_number_answered_with_no_patient_named_stays_hidden_its_question_open(
    tmp_path: pathlib.Path, subject: str
) -> None:
    """The same claims, `hide` typed for the four at the list, then [2] (several rows, no column says whose) or [3]
    (not sure) at WHO IS EACH ROW ABOUT?: not refused. The claim number, each of whose numbers is on one row, is an ID
    number all the same (the typed answer, as it was taken at once before); the physician's number and the deductible,
    whose numbers repeat, are held, no value of theirs in the twin, their questions open in the file (a repeating ID
    number declared with no patient named would be counted as the patients), answered `not sure` in the file (lane
    FIXD1: the typed answer written beside its question); the last screen says both, and the run's
    last block says the two kept hidden as answered at the list.

    MUTANTS: every waiting answer taken with no patient named (`cli._on_one_row_each` always true) -- refused
    ("reads as 1 person"); none taken (`_on_one_row_each` always false) -- the claim number's question left open."""
    result, said, table = _claims_answered(tmp_path / f"unnamed{subject}", _EVERY_ONE_HIDDEN, subject)
    assert result.verdict in (results.NO_MISS, results.MISSED), said[-3000:]
    document, questions, _twin = fixa1._outputs(table)
    roles = fixa1._roles(document)
    asked = fixa1._answers(questions, "asked")
    before = fixa1._answers(questions, "answered_before")
    for name in _IDS:
        assert roles[name] == taxonomy.ROLE_IDENTIFIER, (name, roles)
    assert before.get("claim_no") == "identifier" and "claim_no" not in asked, (asked, before)
    # ...their questions answered in the file as the person typed them (lane FIXD1, the owner's ruling of 2026-12-14:
    # every typed answer is written beside its question, so the file stays answered whole): `hide` is `not sure`,
    # the answer that keeps them hidden, as `read_as_now` says, until another answer is given.
    assert asked.get("at_npi") == "not sure" and asked.get("ddctbl_amt") == "not sure", asked
    assert fixa1._person_columns(document) == []
    screen = " ".join(flow._section(said, "BEFORE ANYTHING IS WRITTEN").split())
    once = screen[screen.index("ID numbers by your answer at their list, no column named as the patient:"):]
    assert once[: once.index(" -- ")].endswith(": claim_no"), once[:400]
    assert "each of their numbers is on one row only" in once[:300], once[:400]
    repeating = screen[screen.index("no column named as the patient, their numbers repeating:"):]
    assert all(name in repeating[: repeating.index(" -- ")] for name in ("at_npi", "ddctbl_amt")), repeating[:400]
    assert "claim_no" not in repeating[: repeating.index(" -- ")], repeating[:400]
    last = " ".join(said[said.index("MADE-UP COLUMNS"):].split())
    kept = last[last.index("Kept hidden as you answered at the list of ID numbers"):]
    assert "at_npi" in kept[: kept.index(".")] and "ddctbl_amt" in kept[: kept.index(".")], kept[:400]
    assert "Each column of the list needs an answer" not in said


# -- THE SCREENS ------------------------------------------------------------------------------------------------------


@pytest.mark.usefixtures("_small_floors")
def test_every_screen_of_a_twin_names_no_default_and_each_answer_its_hipaa_consequence(tmp_path: pathlib.Path) -> None:
    """The encounters extract and the cohort, every prompt answered: no "(the default)", no `Enter ->`, no "press
    Enter" for an answer anywhere on the screen; every numbered answer of a column's question is followed by what it
    does to the twin and, where it changes what is shown, a "-- HIPAA:" line; the lists' [1] says what it shows under
    HIPAA too."""
    for table in (lane._encounters(tmp_path / "enc")[0], flow._cohort(tmp_path / "cohort")):
        result, said, _keyboard = flow._twin(table, {})
        assert result.verdict in (results.NO_MISS, results.MISSED), said[-2000:]
        cleaned = said.replace("pressing Enter alone answers nothing", "").replace("Ctrl+Z, then Enter", "")
        assert "(the default)" not in cleaned and "Enter ->" not in cleaned, table
        assert not re.search(r"[Pp]ress Enter", cleaned), re.findall(r".{60}[Pp]ress Enter.{60}", cleaned)
        for block in re.finditer(r"\n  Column \d+ of \d+: '[^'\n]*'\n(?:.*\n)*?    To answer, type", said):
            answers = re.findall(r"\n    \[\d+\] ", block.group(0))
            assert answers and block.group(0).count("\n        -- HIPAA: ") == len(answers), block.group(0)
        # ...each list's [1], with every line under it up to its next answer or its "or type ..." line.
        for answers in re.finditer(r"The answers:\n    \[\w+\] [^\n]*\n(?:(?!    \[|    or )[^\n]*\n)*", said):
            assert "-- HIPAA: " in answers.group(0), answers.group(0)

