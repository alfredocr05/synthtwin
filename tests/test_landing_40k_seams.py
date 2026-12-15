"""Landing 40k: where lanes FIX-A1, FIX-C1 and FIXB1 meet, each seam pinned.

Release 40k takes three lanes built side by side on release 40j: FIX-A1 (ages under `num_`, `number_`, `no_`, `nbr_`,
`numb_` and `nr_` read with their values; an ID-number answer given before the patient is named waits for the
patient), FIX-C1 on it (the owner's second ruling of 2026-12-14: Enter answers nothing at any question) and FIXB1 (who
counts as people; the last screen read off the table described again with the round's answers). Where they meet:

- THE LAST SCREEN'S NEW DESCRIPTION AND THE NO-ENTER RULE. FIXB1 describes the table again before the last screen,
  each time the answers change (`cli._round_refreshed`); FIX-C1 takes no line that holds no answer there. A blank line
  changes no answer, so it describes nothing again; at the keyboard it is asked again, handed in it stops the run.
- THE WAITING ID NUMBERS IN THAT DESCRIPTION. FIX-A1 and FIX-C1 take an ID-number answer given before the patient was
  named once the round names one (`cli._ids_taken_once_named`); the last screen's description takes them too
  (`cli._round_described`), so the columns the last screen calls hidden are the columns the written description
  holds -- the diagnosis code only the ID numbers' count held is not called hidden -- and what that description notes
  for the run's last block is given back (`_Session.records_at_enter`), so an answer changed at the last screen
  leaves no trace of the reading it replaced.
- THE OPEN QUESTION OF A COLUMN THAT CANNOT NAME A PERSON. FIXB1 counts nobody in a column only offered as the person
  whose cells are free text in words; since FIX-C1 such a question stays open only by its typed "not sure". At its
  question a blank is asked again or, handed in, refused; "not sure" typed gives FIXB1's reading.

Each case is red on its mutant, named in its docstring. Every table is invented here, at run time; nothing is
committed.
"""

from __future__ import annotations

import pathlib
import random
import re

import pytest

import keyboard
import test_fixa1_count_names_and_enter_ids as fixa1
import test_q_flow_one_round as flow
from synthtwin import cli, parsing, results, taxonomy


@pytest.fixture
def _small_floors(monkeypatch: pytest.MonkeyPatch) -> None:
    """The table floor at 1,000 rows and 100 people, for this file's small tables only."""
    monkeypatch.setattr(parsing, "TABLE_ROW_FLOOR", 1000)
    monkeypatch.setattr(parsing, "TABLE_PEOPLE_FLOOR", 100)


class _Script:
    """The person at the terminal: a blank line first at every prompt put, then the next answer this script names for
    the prompt's heading, else the answer that does what Enter did (`keyboard.as_enter_did`).

    An answer `#WHO` is typed as the number the round gave WHO IS EACH ROW ABOUT?, read off its heading.
    """

    def __init__(self, plan: "dict[str, list[str]]") -> None:
        self.plan = {key: list(answers) for key, answers in plan.items()}
        self.blanks = 0
        self.typed: "list[str]" = []
        self.who = ""
        self._last = ""

    def __call__(self, _prompt: str) -> "str | None":
        session = cli._current()
        assert session is not None
        here = f"{(session.heading_now, session.options_now)}"
        numbered = re.match(r"QUESTION (\d+) OF \d+: WHO IS EACH ROW ABOUT", session.heading_now)
        if numbered is not None:
            self.who = numbered.group(1)
        if here != self._last:
            self._last = here
            self.blanks += 1
            return ""
        answer = ""
        for key in self.plan:
            if key in session.heading_now and self.plan[key]:
                answer = self.plan[key].pop(0)
                break
        if not answer:
            answer = keyboard.as_enter_did()
        if answer == "#WHO":
            answer = self.who
        self.typed += [answer]
        return answer


def _twin_at_the_terminal(
    table: pathlib.Path, script: _Script, monkeypatch: pytest.MonkeyPatch
) -> "tuple[results.Result, str]":
    """`synthtwin twin TABLE` at the terminal, ``script`` typing: its result and every line it printed."""
    monkeypatch.setattr(cli, "_terminal_ask", script)
    screen: "list[tuple[str, str]]" = []
    result = cli.run(["twin", f"{table}"], screen=screen, ask=cli.TERMINAL)
    return result, "".join(text for _stream, text in screen)


def _refreshes_counted(monkeypatch: pytest.MonkeyPatch) -> "list[int]":
    """Each description `cli._round_refreshed` makes, by the number of answers it was given; the real one runs."""
    calls: "list[int]" = []
    real = cli._round_refreshed

    def counted(given: "dict[tuple[str, str, str, str], tuple[results.Asked, str]]") -> None:
        calls.append(len(given))
        real(given)

    monkeypatch.setattr(cli, "_round_refreshed", counted)
    return calls


def _hidden_on(section: str) -> "list[str]":
    """The columns a last screen lists under "hidden, n column(s)", each by its name, in the order listed."""
    lines = section.split("\n")
    start = next(at for at, line in enumerate(lines) if line.startswith("  hidden, "))
    names: "list[str]" = []
    for line in lines[start + 1:]:
        if line.startswith("        "):
            continue
        if line.startswith("      "):
            names += [line.strip().split(" (")[0]]
            continue
        if line.startswith("    ") and not names:
            continue
        break
    return names


def _items_on(section: str) -> "list[str]":
    """A last screen's items, each a line opening with two spaces and the lines under it, its words joined."""
    items: "list[str]" = []
    for line in section.split("\n"):
        if line.startswith("  ") and not line.startswith("   "):
            items += [line.strip()]
        elif line.startswith("   ") and items:
            items[len(items) - 1] = items[len(items) - 1] + " " + line.strip()
    return items


def _sections(said: str, head: str) -> "list[str]":
    """Every showing of one prompt on screen, from its heading to the next heading."""
    found: "list[str]" = []
    at = said.find(head)
    while at >= 0:
        found += [flow._section(said[at:], head)]
        at = said.find(head, at + len(head))
    return found


# -- the last screen's new description and the no-Enter rule ---------------------------------------------------------


def test_a_blank_at_the_last_screen_describes_nothing_again_and_is_asked_again(monkeypatch: pytest.MonkeyPatch) -> None:
    """At the terminal, the last screen with the table described again before it (FIXB1): two blank lines, then `go`.
    The table is described again once -- the blanks changed no answer --, the screen says twice that an answer is
    needed, and `go` hands back the answers.

    MUTANTS: the blank taken as going on (lane FIXB1's head: `if not typed: return given`) -- no "An answer is
    needed", the answers handed back at the first blank; the description made again at every line read -- three."""
    calls: "list[int]" = []
    monkeypatch.setattr(cli, "_round_refreshed", lambda given: calls.append(len(given)))
    lines = iter(["", "", cli._GO_ON])
    monkeypatch.setattr(cli, "_terminal_ask", lambda _prompt: next(lines))
    screen: "list[tuple[str, str]]" = []
    session = cli._Session(screen, cli.TERMINAL)  # type: ignore[arg-type]
    cli._OPEN.sessions += [session]
    try:
        given = cli._the_one_round([], None, True)
    finally:
        del cli._OPEN.sessions[len(cli._OPEN.sessions) - 1]
    said = "".join(text for _stream, text in screen)
    assert given == {} and calls == [0], (given, calls)
    assert said.count("An answer is needed here") == 2, said[-1500:]
    assert not session.blank_refused


def test_a_blank_handed_in_at_the_last_screen_stops_after_one_description(monkeypatch: pytest.MonkeyPatch) -> None:
    """The same last screen, its lines handed in (a script's, a pipe's): the blank stops the run -- no answers handed
    back, the run marked refused at BEFORE ANYTHING IS WRITTEN -- after the one description made for the screen.

    MUTANT: the blank taken as going on -- the answers handed back, the run not marked."""
    calls: "list[int]" = []
    monkeypatch.setattr(cli, "_round_refreshed", lambda given: calls.append(len(given)))
    screen: "list[tuple[str, str]]" = []
    session = cli._Session(screen, ["", cli._GO_ON])
    cli._OPEN.sessions += [session]
    try:
        given = cli._the_one_round([], None, True)
    finally:
        del cli._OPEN.sessions[len(cli._OPEN.sessions) - 1]
    assert given is None and calls == [0], (given, calls)
    assert session.blank_refused and session.blank_heading == "BEFORE ANYTHING IS WRITTEN", session.blank_heading


# -- the waiting ID numbers in the last screen's description ---------------------------------------------------------


@pytest.mark.usefixtures("_small_floors")
def test_the_last_screen_reads_the_id_numbers_taken_once_the_patient_is_named(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """CMS SynPUF-shaped claims at the terminal, a blank first at every prompt: the list of ID numbers' [1] typed
    before any column is named the patient, then the beneficiary at WHO IS EACH ROW ABOUT?. The last screen is drawn
    from the table described again with those answers, the three waiting ID numbers taken in it: the columns it calls
    hidden are exactly the columns the written description holds -- the diagnosis code one physician's claims alone
    hold is not among them (lane FIX-A1's head listed it, read off the description made before the patient was
    named) --, it says the three are taken in its lists, and the run's last block names them once. Every blank was
    asked again.

    MUTANT: `cli._ids_taken_once_named` taking nothing in the held description the last screen reads (the screen
    lists `dx1` hidden while the written description keeps it)."""
    table, _real = fixa1._claims(tmp_path / "named")
    calls = _refreshes_counted(monkeypatch)
    script = _Script({"LOOK LIKE ID NUMBERS": ["1"], "WHO IS EACH ROW ABOUT": ["bene_key"]})
    result, said = _twin_at_the_terminal(table, script, monkeypatch)
    assert result.verdict in (results.NO_MISS, results.MISSED), said[-3000:]
    assert script.blanks >= 4 and said.count("An answer is needed here") == script.blanks, said[-3000:]
    assert all(script.typed), script.typed
    assert len(calls) == 1, calls
    document, questions, _twin = fixa1._outputs(table)
    roles = fixa1._roles(document)
    held = sorted(name for name in roles if roles[name] == taxonomy.ROLE_IDENTIFIER)
    last = flow._section(said, "BEFORE ANYTHING IS WRITTEN")
    assert sorted(_hidden_on(last)) == held, (_hidden_on(last), held, last)
    assert "dx1" not in held and fixa1._person_columns(document) == ["bene_key"], (held, document["settings"])
    words = " ".join(last.split())
    assert "the patient being named: claim_no, at_npi, ddctbl_amt -- taken as ID numbers in the lists above" in words
    before = fixa1._answers(questions, "answered_before")
    assert {name: before.get(name) for name in fixa1._IDS} == {name: "identifier" for name in fixa1._IDS}, before
    end = said[said.rindex("MADE-UP COLUMNS:"):]
    kept = [line for line in end.split("\n") if line.startswith("  Kept hidden as ID numbers by your answer at the list")]
    assert len(kept) == 1 and all(kept[0].count(name) == 1 for name in fixa1._IDS), end[:2000]


@pytest.mark.usefixtures("_small_floors")
def test_an_answer_changed_at_the_last_screen_leaves_no_trace_of_the_reading_it_replaced(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The same claims, the beneficiary named at WHO IS EACH ROW ABOUT?, then at the last screen that question asked
    again and answered "not sure": the table is described again for the new answers (two descriptions for the screen),
    the screen then says no column is named the patient, and the written description names none. The last screen's
    first description took the three ID numbers as the patient's and noted them for the run's last block; given back,
    the last block says the claim number taken (each of its numbers on one row) and the two whose numbers repeat kept
    hidden as answered, and nothing "the patient being known". Every blank was asked again.

    MUTANT: `cli._round_refreshed` not giving back `_Session.records_at_enter` -- the last block names the three
    taken "the patient being known", which the written description contradicts."""
    table, _real = fixa1._claims(tmp_path / "changed")
    calls = _refreshes_counted(monkeypatch)
    script = _Script({
        "LOOK LIKE ID NUMBERS": ["1"],
        "WHO IS EACH ROW ABOUT": ["bene_key", "3"],
        "BEFORE ANYTHING IS WRITTEN": ["#WHO", cli._GO_ON],
    })
    result, said = _twin_at_the_terminal(table, script, monkeypatch)
    assert result.verdict in (results.NO_MISS, results.MISSED), said[-3000:]
    assert said.count("An answer is needed here") == script.blanks, said[-3000:]
    assert len(calls) == 2, calls
    screens = _sections(said, "BEFORE ANYTHING IS WRITTEN")
    assert len(screens) >= 2, len(screens)
    assert "the patient being named" in " ".join(screens[0].split())
    final = " ".join(screens[len(screens) - 1].split())
    assert "the patient being named" not in final and "no column named as the patient" in final, final
    document, questions, _twin = fixa1._outputs(table)
    assert fixa1._person_columns(document) == []
    asked = fixa1._answers(questions, "asked")
    before = fixa1._answers(questions, "answered_before")
    # ...the two left open by the list answered `not sure` in the file, the person's typed answer written beside each
    # (lane FIXD1, the owner's ruling of 2026-12-14): the reading that keeps them hidden.
    assert before.get("claim_no") == "identifier" and asked.get("at_npi") == "not sure" and (
        asked.get("ddctbl_amt") == "not sure"
    ), (asked, before)
    end = " ".join(said[said.rindex("MADE-UP COLUMNS:"):].split())
    assert "the patient being known" not in end, end[:2000]
    kept = end[end.index("Kept hidden as you answered at the list of ID numbers"):]
    assert "at_npi" in kept[: kept.index(".")] and "ddctbl_amt" in kept[: kept.index(".")], kept[:600]


@pytest.mark.usefixtures("_small_floors")
@pytest.mark.parametrize(("subject", "counted"), [("2", False), ("3", True)])
def test_the_last_screen_says_what_a_waiting_id_number_counts_by_the_answer_about_the_rows(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, subject: str, counted: bool
) -> None:
    """The claims, `hide` typed for the four at the list, no patient named, then at WHO IS EACH ROW ABOUT? [2]
    (several rows a person, no column says whose) or [3] (not sure). By lane FIXB1's rule the answer [2] counts
    nobody in a repeating ID number whose name does not say the patient, so the diagnosis code one physician alone
    wrote is published with its rows; "not sure" keeps the physician's number a possible patient, and the code is
    held back in the column's pool. The last screen says each as the written description holds it.

    MUTANT: the line for [2] said as for [3] (lane FIX-C1's words: "also read as a possible patient number, so a
    value of another column few of its numbers share stays hidden too") while the description publishes the code."""
    table, _real = fixa1._claims(tmp_path / f"rows{subject}")
    every_one = "bene_key hide, claim_no hide, at_npi hide, ddctbl_amt hide"
    script = _Script({"LOOK LIKE ID NUMBERS": [every_one], "WHO IS EACH ROW ABOUT": [subject]})
    result, said = _twin_at_the_terminal(table, script, monkeypatch)
    assert result.verdict in (results.NO_MISS, results.MISSED), said[-3000:]
    assert said.count("An answer is needed here") == script.blanks, said[-3000:]
    document, _questions, _twin = fixa1._outputs(table)
    assert fixa1._person_columns(document) == []
    code = next(block for block in document["columns"] if block["name"] == "dx1")  # type: ignore[union-attr]
    labels = [f"{entry['label']}" for entry in code["levels"]]
    assert ("z99.8" in labels) is not counted, (labels, code.get("suppressed_levels"))
    items = _items_on(flow._section(said, "BEFORE ANYTHING IS WRITTEN"))
    possible = [item for item in items if "is also read as a possible patient number" in item]
    nobody = [item for item in items if "no patient is counted in their numbers" in item]
    physician = "at_npi"
    if counted:
        assert len(possible) == 1 and physician in possible[0].split(" -- ")[0] and not nobody, items
    else:
        assert len(nobody) == 1 and all(name in nobody[0].split(" -- ")[0] for name in (physician, "ddctbl_amt")), items
        assert not [item for item in possible if physician in item.split(" -- ")[0]], items


# -- the open question of a column that cannot name a person ----------------------------------------------------------


def _reports(folder: pathlib.Path) -> pathlib.Path:
    """A registry of reports with no patient column: a note in free text ('12 MG BID') on 2,400 rows, 1,200 notes of
    two rows each and one more pair holding 60 rows, and an item; the item 'steady' on those 60 rows, which two notes
    hold. The note repeats and holds a thousand values and more, so its "is this the patient?" question is put."""
    draw = random.Random(1214)
    kinds = ("amber", "basalt", "cobalt", "dune", "ember")
    rows: "list[tuple[str, str]]" = []
    for who in range(1200):
        for row in range(2):
            rows += [(f"{who + 1} MG {('QD', 'BID', 'TID', 'Q6H')[who % 4]}", kinds[(who + row) % len(kinds)])]
    for row in range(60):
        rows += [(f"{row % 2 + 1} MG QD", "steady")]
    draw.shuffle(rows)
    folder.mkdir(parents=True, exist_ok=True)
    table = folder / "reports.csv"
    table.write_text("entry_words,item\n" + "".join(f"{note},{item}\n" for note, item in rows), encoding="utf-8",
                     newline="\n")
    return table


@pytest.mark.usefixtures("_small_floors")
def test_the_open_question_of_a_note_in_words_takes_not_sure_typed_and_counts_nobody(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """At the terminal: the note's "is this the patient?" question given a blank is asked again; "not sure" typed
    leaves it open, the note held (and, since lane FIXD1, is written beside its question in the file). FIXB1's reading follows: a note in words names nobody, so the item is counted in
    rows and 'steady' is published with its 60 rows -- and the last screen calls hidden exactly the written
    description's held column.

    MUTANT: `profile._mostly_could_name_a_person` reading every column as naming people -- 'steady', two notes',
    is never named."""
    table = _reports(tmp_path / "typed")
    script = _Script({})
    result, said = _twin_at_the_terminal(table, script, monkeypatch)
    assert result.verdict in (results.NO_MISS, results.MISSED), said[-3000:]
    assert script.blanks >= 2 and said.count("An answer is needed here") == script.blanks, said[-3000:]
    assert "Column 1 of 1: 'entry_words'" in said
    document, questions, _twin = fixa1._outputs(table)
    roles = fixa1._roles(document)
    assert roles["entry_words"] == taxonomy.ROLE_IDENTIFIER and roles["item"] != taxonomy.ROLE_IDENTIFIER, roles
    item = next(block for block in document["columns"] if block["name"] == "item")  # type: ignore[union-attr]
    assert [entry["count"] for entry in item["levels"] if entry["label"] == "steady"] == [60], item
    asked = fixa1._answers(questions, "asked")
    # ...the "not sure" typed written beside its question (lane FIXD1): the note held, as the open question held it.
    assert asked.get("entry_words") == "not sure", asked
    last = flow._section(said, "BEFORE ANYTHING IS WRITTEN")
    assert _hidden_on(last) == ["entry_words"], last


@pytest.mark.usefixtures("_small_floors")
def test_a_blank_handed_in_at_the_open_question_refuses_the_run(tmp_path: pathlib.Path) -> None:
    """The same registry, its answers handed in, the first line blank: refused at the note's question, exit status 1,
    nothing written, the question listed with its answers to type -- never left open by the blank.

    MUTANT: the blank taken as the question's standing reading -- the run goes on and writes its files."""
    table = _reports(tmp_path / "piped")
    screen: "list[tuple[str, str]]" = []
    result = cli.run(["twin", f"{table}"], screen=screen, ask=["", "3", cli._GO_ON])
    said = " ".join("".join(text for _stream, text in screen).split())
    assert result.verdict == results.REFUSED and results.exit_code(result) == 1, said[-2000:]
    assert "A line handed in held no answer at 'Column 1 of 1: 'entry_words''" in said, said[-3000:]
    assert not (table.parent / f"{table.stem}-synthtwin").exists()
    listed = said[said.index("Each question still unanswered"):]
    assert "'entry_words'" in listed and "not sure" in listed, listed[:1500]


def test_the_waiting_answers_are_the_same_in_both_descriptions() -> None:
    """`cli._round_described` takes the waiting ID numbers whichever description it makes, the last screen's held one
    or the one that writes the files: read from its source, the taking stands before the description is made and is
    not switched by ``held``.

    MUTANT: the taking made only where ``held`` is false -- red."""
    import ast
    import inspect

    tree = ast.parse(inspect.getsource(cli._round_described).lstrip())
    called = [
        node for node in ast.walk(tree)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "_ids_taken_once_named"
    ]
    assert len(called) == 1
    for node in ast.walk(tree):
        if isinstance(node, (ast.If, ast.IfExp)) and any(
            isinstance(inner, ast.Call) and isinstance(inner.func, ast.Name)
            and inner.func.id == "_ids_taken_once_named" for inner in ast.walk(node)
        ):
            raise AssertionError("the waiting ID numbers are taken under a condition")
