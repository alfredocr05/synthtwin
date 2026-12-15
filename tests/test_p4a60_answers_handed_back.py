"""The questions file is filled in and handed back with `--answers`.

AMENDMENT A-P4-58 built the file; A-P4-60 makes it answerable. Together
they are how the owner's standing principle -- "it's better to ask the
user than make wrong guesses" -- is kept for somebody who is not at a
keyboard, which is most runs.

**AND THIS FILE IS ALSO THE RECORD OF A RULING THAT WAS WITHDRAWN.**
A-P4-59 clause 3 ruled that an unanswered column of figures should be
read as CODES rather than as numbers. It was built, narrowed to the
padded signal alone on a measurement, and then run against the suite,
which returned three results that settle it:

* the owner had already settled it the other way. Review item P1-R6-F7
  deleted a rule routing on width AND ON THE LEADING ZERO, and
  `tests/test_p1r6f7_one_policy.py` names `00501` and `000000`..`000049`
  among the columns that must land where the ordinary rules put them;
* the harm was already prevented, and better. Plan decision P4-D14
  publishes the FIELD WIDTH of a padded column, so the twin of `00100`
  is written `00100` -- which is what a length check or a join on the
  code needs. The argument for routing was that the twin loses the
  padding; it has not since P4-D14, and `tests/test_p4d14_pad_widths.py`
  is the record of that;
* and routing costs the distribution. A genuine padded measurement
  would have lost its average, its spread and its ends.

So the tests below hold the two halves that DID ship: a padded column
is asked about and reads as a measurement until somebody says
otherwise, and the answer can now be given in a file.
"""

import json
import os
import pathlib
import random
import tempfile

import pytest

import keyboard

import fixtures
import written_words
from synthtwin import asking, cli, contract, profile, reading, taxonomy


def _table(
    folder: pathlib.Path, columns: "dict[str, list[str]]"
) -> pathlib.Path:
    names = sorted(columns)
    rows: list[list[str]] = []
    deep = len(columns[names[0]])
    for place in range(deep):
        rows += [[columns[name][place] for name in names]]
    return fixtures.write(
        folder, "clinic.csv", fixtures.rows_to_csv(names, rows)
    )


def _columns() -> "dict[str, list[str]]":
    """Three columns of digits, none of them separable from the others."""
    draw = random.Random(11)
    return {
        # padded: a procedure code register written five wide, with a
        # DIFFERENT code on every row. It held five codes over 120 rows
        # until plan P4-D341: answering `identifier` on that column is
        # answering that five people wrote the table, and the
        # population floor then refuses it -- correctly, and nowhere
        # near what this file is about. A register whose codes are all
        # different raises the same padded question, is the shape
        # `--identifier` exists for, and names a ROW rather than a
        # person, so the population stays the 120 rows it always was.
        "padded_code": [f"{index:05d}" for index in range(120)],
        # fixed width and not padded: a real reading, 100 to 999
        "reading": [f"{draw.randint(100, 999)}" for _index in range(120)],
        # fixed width and not padded: a year
        "born": [f"{draw.randint(1930, 1999)}" for _index in range(120)],
    }


def _role_of(document: "dict[str, object]", name: str) -> str:
    for block in document["columns"]:
        if block["name"] == name:
            return f"{block['role']}"
    raise AssertionError(f"no column named {name}")


def _described(
    codes: "list[str] | None" = None,
    identifiers: "list[str] | None" = None,
    measurements: "list[str] | None" = None,
) -> "tuple[dict, object, taxonomy.Settings]":
    folder = pathlib.Path(tempfile.mkdtemp())
    table = _table(folder, _columns())
    read = reading.read_table(f"{table}")
    settings = taxonomy.Settings()
    document = profile.build_document(
        read,
        settings,
        [] if identifiers is None else identifiers,
        [] if codes is None else codes,
        [] if measurements is None else measurements,
    )
    return document, read, settings


# ---------------------------------------------------------------------
# 1. nothing is routed, and the file says the reading that is taken
# ---------------------------------------------------------------------


def test_no_column_of_figures_is_routed_by_its_shape() -> None:
    """A-P4-59 clause 3, withdrawn: all three stay measurements.

    One is padded, two are fixed width. Under the withdrawn rule the
    padded one became labels; under the rule as first written all three
    did, taking a genuine reading and a column of years with it.
    """
    document, _read, _settings = _described()
    for name in ("padded_code", "reading", "born"):
        assert _role_of(document, name) in asking.NUMERIC_ROLES, (
            f"'{name}' is read by the ordinary rules, which is review "
            f"item P1-R6-F7's settled policy"
        )


def test_the_questions_file_states_the_reading_the_run_takes() -> None:
    """The one promise this file may never break.

    Every column here is asked about -- one for its padding, two for
    their width -- and every one of them says `measurement`, because
    that is what the run does with it.
    """
    document, read, settings = _described()
    asked = asking.questions_for(document, read.columns, settings, [])
    named = sorted(question.name for question in asked)
    assert named == ["born", "padded_code", "reading"]
    for question in asked:
        assert question.taken == asking.ANSWER_MEASUREMENT, (
            f"'{question.name}' is described as a measurement, so the "
            f"file may not name any other reading for it"
        )
    for question in asked:
        assert asking.ANSWER_CODE in [
            choice.answer for choice in question.choices
        ], "and `code` is offered, which is how the person corrects it"


def test_a_declared_measurement_is_not_asked_about_again() -> None:
    """A declaration is an answer, and asking again unsays it."""
    document, read, settings = _described(measurements=["padded_code"])
    asked = asking.questions_for(
        document, read.columns, settings, ["padded_code"]
    )
    assert "padded_code" not in [question.name for question in asked]


# ---------------------------------------------------------------------
# 2. the hand-back
# ---------------------------------------------------------------------


def _run(folder: pathlib.Path, *options: str) -> int:
    table = _table(folder, _columns())
    return cli.main(["profile", f"{table}", "--replace", *options])


def _answered(
    questions: pathlib.Path, name: str, answer: str
) -> pathlib.Path:
    document = json.loads(questions.read_text(encoding="utf-8"))
    for entry in document["asked"]:
        if entry["column"] == name:
            entry["your_answer"] = answer
    for entry in document["checklist"]["columns"]:
        if entry["column"] == name:
            entry["your_answer"] = answer
    questions.write_text(
        json.dumps(document, indent=2), encoding="utf-8", newline="\n"
    )
    return questions


def test_a_questions_file_is_written_on_every_run(
    tmp_path: pathlib.Path, capsys
) -> None:
    """Unconditionally, which is why the handling rule needs no hedge."""
    assert _run(tmp_path) == 0
    capsys.readouterr()
    written = sorted(path.name for path in tmp_path.iterdir())
    assert "clinic-questions.json" in written
    document = json.loads(
        (tmp_path / "clinic-questions.json").read_text(encoding="utf-8")
    )
    # Read over the DECODED file, every key, string and number whole and
    # word by word (batch 4r's tests-and-tools round HYG-1): the needle
    # this replaced, `f'"{value}"'` in the serialized file, saw a cell
    # only as a string of its own, never inside a sentence.
    seen = written_words.seen_in(document)
    for column in _columns().values():
        for value in column[:20]:
            assert value not in seen, (
                "the file travels and a cell of the table may not"
            )


def test_a_cell_inside_a_sentence_of_the_file_is_seen() -> None:
    """HYG-1, machine-free: the reading above sees a cell inside a sentence, before a mark or as a number.

    MUTATION: the whole-string needle it replaced sees none of these.
    """
    for value, said in (
        ("00017", "a code such as 00017, written five wide"),
        ("1957", "born in (1957)."),
        ("412", 412),
    ):
        document = {"asked": [{"column": "reading", "said": said}]}
        assert value in written_words.seen_in(document), (value, said)
        assert f'"{value}"' not in json.dumps(document), (value, said)


def test_an_answer_in_the_file_becomes_the_declaration(
    tmp_path: pathlib.Path, capsys
) -> None:
    """The whole round trip: run, answer the file, run again."""
    assert _run(tmp_path) == 0
    capsys.readouterr()
    questions = tmp_path / "clinic-questions.json"
    _answered(questions, "padded_code", asking.ANSWER_CODE)
    assert _run(tmp_path, "--answers", f"{questions}") == 0
    capsys.readouterr()
    document = json.loads(
        (tmp_path / "clinic-profile.json").read_text(encoding="utf-8")
    )
    assert _role_of(document, "padded_code") not in asking.NUMERIC_ROLES, (
        "the person answered `code`, so no average is published over it"
    )
    assert document["settings"]["forced_codes"] == ["padded_code"], (
        "and the answer is recorded as the declaration it stands for, "
        "so the description says who decided"
    )
    # A COLUMN THEY DID NOT ANSWER ABOUT IS UNTOUCHED by that answer: it
    # stands as an unanswered column stands, held as record numbers until
    # its own question is answered (plan P4-D401).
    assert _role_of(document, "reading") == taxonomy.ROLE_IDENTIFIER, (
        "a column they did not answer about is untouched"
    )
    assert "reading" in document["settings"]["forced_identifiers"]


def test_each_answer_reaches_its_own_declaration(
    tmp_path: pathlib.Path, capsys
) -> None:
    assert _run(tmp_path) == 0
    capsys.readouterr()
    questions = tmp_path / "clinic-questions.json"
    _answered(questions, "padded_code", asking.ANSWER_IDENTIFIER)
    _answered(questions, "reading", asking.ANSWER_MEASUREMENT)
    assert _run(tmp_path, "--answers", f"{questions}") == 0
    capsys.readouterr()
    settings = json.loads(
        (tmp_path / "clinic-profile.json").read_text(encoding="utf-8")
    )["settings"]
    # `born`, left unanswered, is held as record numbers until it is
    # answered (plan P4-D401), beside the column answered `identifier`.
    assert settings["forced_identifiers"] == ["born", "padded_code"]
    assert settings["forced_measurements"] == ["reading"]


def test_an_answer_that_was_not_offered_is_refused(
    tmp_path: pathlib.Path, capsys
) -> None:
    """Refused, never ignored: the person has said something.

    Dropping a word nobody could read would describe the table the old
    way while the file on disk said otherwise -- so they would have
    corrected their description and been told nothing.
    """
    assert _run(tmp_path) == 0
    capsys.readouterr()
    description = tmp_path / "clinic-profile.json"
    before = description.read_bytes()
    questions = tmp_path / "clinic-questions.json"
    _answered(questions, "padded_code", "codes")
    assert _run(tmp_path, "--answers", f"{questions}") == 2
    said = capsys.readouterr().err
    assert "padded_code" in said, "the message names the column"
    assert "codes" in said, "and the word they wrote"
    assert "measurement" in said, "and what they could write instead"
    assert description.read_bytes() == before, (
        "and nothing was written: the answers are read before the "
        "table is opened, so a refusal costs the person one edit and "
        "not a run over their real data"
    )


def test_a_file_that_is_not_a_questions_file_is_refused(
    tmp_path: pathlib.Path, capsys
) -> None:
    assert _run(tmp_path) == 0
    capsys.readouterr()
    other = tmp_path / "clinic-profile.json"
    assert _run(tmp_path, "--answers", f"{other}") == 2
    said = capsys.readouterr().err
    assert "not a synthtwin questions file" in said
    assert "-questions.json" in said, (
        "and it says what the right file is called"
    )


def test_a_blank_answer_changes_nothing(
    tmp_path: pathlib.Path, capsys
) -> None:
    """The commonest case by far, and it must cost nothing."""
    assert _run(tmp_path) == 0
    capsys.readouterr()
    questions = tmp_path / "clinic-questions.json"
    read = asking.answers_in(
        contract.load_answers(f"{questions}"), f"{questions}"
    )
    assert read.codes == ()
    assert read.identifiers == ()
    assert read.measurements == ()


def test_the_answer_replaces_a_declaration_typed_earlier(
    tmp_path: pathlib.Path, capsys
) -> None:
    """The file is the newer statement, and the pair it could make is
    the pair the command line refuses.

    SINCE LANDING 40l (plan P4-D606) the typed `--code padded_code` beside
    the file's `measurement` is not dropped in silence: the run is
    refused, nothing written, its words naming the column, the file's
    answer and the option. The file's answer, handed back without the
    option, is what the run acts on, as before.
    """
    assert _run(tmp_path) == 0
    capsys.readouterr()
    questions = tmp_path / "clinic-questions.json"
    _answered(questions, "padded_code", asking.ANSWER_MEASUREMENT)
    before = {one.name: one.read_bytes() for one in tmp_path.iterdir() if one.is_file()}
    assert (
        _run(tmp_path, "--code", "padded_code", "--answers", f"{questions}")
        == 2
    )
    said = capsys.readouterr()
    words = " ".join((said.out + said.err).split())
    assert (
        "'padded_code': the file says 'measurement', the command line "
        "types --code padded_code"
    ) in words
    assert {
        one.name: one.read_bytes() for one in tmp_path.iterdir() if one.is_file()
    } == before
    assert _run(tmp_path, "--answers", f"{questions}") == 0
    capsys.readouterr()
    settings = json.loads(
        (tmp_path / "clinic-profile.json").read_text(encoding="utf-8")
    )["settings"]
    assert settings["forced_codes"] == []
    assert settings["forced_measurements"] == ["padded_code"]


def test_the_run_says_the_answered_file_is_written_again(
    tmp_path: pathlib.Path, capsys, monkeypatch
) -> None:
    """A person who spent ten minutes filling it in is told first."""
    # THE SAFE HARBOR REACH (plan P4-D427, its second repair) holds five
    # figures padded with zeros until `no` whatever else they are
    # answered, and asks its own question; these are codes of no place,
    # so the person answers `no`.
    keyboard.safe_harbor_answered_no(monkeypatch)
    assert _run(tmp_path) == 0
    capsys.readouterr()
    questions = tmp_path / "clinic-questions.json"
    _answered(questions, "padded_code", asking.ANSWER_CODE)
    assert _run(tmp_path, "--answers", f"{questions}") == 0
    said = capsys.readouterr().out
    assert "written again" in said
    assert said.index("written again") < said.index("Written:"), (
        "before the write, not after it"
    )
    fresh = json.loads(questions.read_text(encoding="utf-8"))
    assert "padded_code" not in [
        entry["column"] for entry in fresh["asked"]
    ], "and the successor no longer asks what was answered"


# ---------------------------------------------------------------------
# 3. what review round 1 of this landing found
# ---------------------------------------------------------------------


def test_the_questions_file_never_survives_a_terminal_answer(
    tmp_path: pathlib.Path, capsys, monkeypatch
) -> None:
    """L17b-R1-3: the file is computed from the FINISHED description.

    It was worked out before the interview and reused after it, so a
    person who answered `code` at the terminal got a rebuilt
    description holding labels and a questions file still asking about
    that column under `read_as_now: measurement` -- a file naming a
    reading the run did not take, which is the one thing it may never
    do.
    """
    # THE SAFE HARBOR REACH (plan P4-D427) takes this column; its numbers
    # are measurements, so the person answers `no`.
    keyboard.safe_harbor_answered_no(monkeypatch)
    monkeypatch.setattr(cli, "_there_is_somebody_to_ask", lambda: True)
    answers = iter([asking.ANSWER_CODE, "", ""])
    monkeypatch.setattr(
        cli, "_read_one_answer", lambda standing: next(answers, "")
    )
    assert _run(tmp_path) == 0
    capsys.readouterr()
    document = json.loads(
        (tmp_path / "clinic-profile.json").read_text(encoding="utf-8")
    )
    assert document["settings"]["forced_codes"] == ["born"], (
        "the first question is the first column in the table's order"
    )
    questions = json.loads(
        (tmp_path / "clinic-questions.json").read_text(encoding="utf-8")
    )
    asked = [entry["column"] for entry in questions["asked"]]
    listed = [entry["column"] for entry in questions["checklist"]["columns"]]
    assert "born" not in asked and "born" not in listed, (
        "the answered column is settled and may not be asked again"
    )
    for entry in questions["asked"]:
        assert entry["read_as_now"] == asking.ANSWER_MEASUREMENT
        assert _role_of(document, entry["column"]) in asking.NUMERIC_ROLES, (
            "every reading the file names is the one the run took"
        )


def test_the_questions_file_may_not_land_on_the_table(
    tmp_path: pathlib.Path, capsys
) -> None:
    """L17b-R1-1: the worst outcome this tool has.

    On POSIX a link left at the questions file's name resolves to a
    permitted local path, so the locality gate cannot catch it. The
    pair above was guarded against the table and this write was not,
    so a run could replace the person's own data with questions JSON.

    **THE TWO PLATFORMS REFUSE IT IN DIFFERENT PLACES, AND WINDOWS
    REFUSES IT HARDER.** CI found this: the first version of this test
    asserted the POSIX outcome everywhere and went red on every Windows
    cell. `validate_local_path` refuses a link on Windows OUTRIGHT --
    "a link can quietly lead to a network location" -- so the run stops
    at the path gate with exit 1 and writes nothing at all. On POSIX no
    such lexical rule exists, the gate cannot see it, and the guard
    this review item added is what catches it: the run goes on, writes
    the description and its summary, and says which file the questions
    name landed on.

    What must hold on BOTH, and is asserted on both, is the thing that
    matters: **the table is untouched and the link is never followed.**
    """
    table = _table(tmp_path, _columns())
    link = tmp_path / "clinic-questions.json"
    link.symlink_to(table)
    before = table.read_bytes()
    code = cli.main(["profile", f"{table}", "--replace"])
    told = capsys.readouterr()
    # The invariant, on every platform.
    assert table.read_bytes() == before, "the table is untouched"
    assert link.is_symlink(), "and the link was never followed"
    if os.name == "nt":
        assert code == 1, (
            "Windows refuses a link at the path gate, before anything "
            "is opened or written"
        )
        assert "is a link" in told.err
        assert not (tmp_path / "clinic-profile.json").exists(), (
            "and nothing at all is written, which is the stronger "
            "outcome of the two"
        )
        return
    assert code == 0, (
        "the description is still written: a questions file nothing is "
        "built from is a caution, not a failure of the run"
    )
    assert "will not write its questions" in told.err
    assert "table you asked synthtwin to describe" in told.err, (
        "the message says WHICH file the name landed on"
    )
    # AND IT IS SAID BEFORE ANYTHING EXISTS. A run that announces
    # "these three files will be written" and names the person's own
    # table among them has said the frightening thing already.
    assert "These two files will be written" in told.out
    assert f"{table}" not in told.out.split("Written:")[0].split(
        "will be written"
    )[1], "the table is never announced as an output"


def test_a_stop_during_the_questions_write_is_not_a_finished_run(
    tmp_path: pathlib.Path, capsys, monkeypatch
) -> None:
    """L17b-R1-4: Ctrl-C was swallowed and became exit 0.

    `except BaseException` caught the person stopping their own
    command, printed a caution, and returned 0 -- telling them the run
    had finished.
    """
    import synthtwin.writing as writing_module

    def stopped(*arguments: object, **named: object) -> "list[str]":
        raise KeyboardInterrupt

    monkeypatch.setattr(writing_module, "write_one_file", stopped)
    with pytest.raises(KeyboardInterrupt):
        cli.main(["profile", f"{_table(tmp_path, _columns())}", "--replace"])
    capsys.readouterr()


def test_a_question_that_offers_nothing_is_refused(
    tmp_path: pathlib.Path, capsys
) -> None:
    """L17b-R1-5: malformed choices turned the check off.

    `offered` was gathered from whatever was there and the membership
    test ran only when it came back non-empty -- so an entry whose
    choices were a mapping, or an empty list, accepted ANY word.
    """
    assert _run(tmp_path) == 0
    capsys.readouterr()
    questions = tmp_path / "clinic-questions.json"
    for broken in ({"answer": "identifier"}, [], [{"means": "x"}], "code"):
        document = json.loads(questions.read_text(encoding="utf-8"))
        document["asked"][0]["your_answer"] = asking.ANSWER_CODE
        document["asked"][0]["answers_you_can_give"] = broken
        questions.write_text(
            json.dumps(document, indent=2), encoding="utf-8", newline="\n"
        )
        assert _run(tmp_path, "--answers", f"{questions}") == 2, broken
        said = capsys.readouterr().err
        assert "lost the list of answers it offers" in said


def test_one_key_written_twice_is_refused(
    tmp_path: pathlib.Path, capsys
) -> None:
    """L17b-R1-2: a parse keeps the last value, silently.

    `"column": "x"` followed by `"column": "y"` declared `y` and left
    `x` alone, with nothing said -- and both can be real columns of the
    table, so no later check saw anything wrong. Dropping
    `_round_tripped` for this file dropped that protection with it.
    """
    assert _run(tmp_path) == 0
    capsys.readouterr()
    questions = tmp_path / "clinic-questions.json"
    text = questions.read_text(encoding="utf-8")
    twice = text.replace(
        '"column": "born"', '"column": "born", "column": "reading"', 1
    )
    assert twice != text, "the fixture must actually hold that key"
    questions.write_text(twice, encoding="utf-8", newline="\n")
    assert _run(tmp_path, "--answers", f"{questions}") == 1
    said = capsys.readouterr().err
    assert "twice" in said and "column" in said


def test_an_edited_layout_is_still_read(
    tmp_path: pathlib.Path, capsys
) -> None:
    """The other half of the same rule, and the reason for it.

    This file is handed to a person to edit. A text editor that
    re-indents on save, or a person who adds blank lines, must not have
    their answers refused for the formatting -- which is why the
    canonical-bytes check a description is held to is not applied here,
    and why the duplicate-key check above is applied on its own.
    """
    assert _run(tmp_path) == 0
    capsys.readouterr()
    questions = tmp_path / "clinic-questions.json"
    document = json.loads(questions.read_text(encoding="utf-8"))
    document["asked"][0]["your_answer"] = asking.ANSWER_CODE
    questions.write_text(
        "\n" + json.dumps(document, indent=8) + "\n\n",
        encoding="utf-8",
        newline="\n",
    )
    assert _run(tmp_path, "--answers", f"{questions}") == 0
    capsys.readouterr()
    settings = json.loads(
        (tmp_path / "clinic-profile.json").read_text(encoding="utf-8")
    )["settings"]
    assert settings["forced_codes"] == ["born"]


def test_a_key_typed_at_the_prompt_stands_over_a_blank_handed_back_under_identifier(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, capsys
) -> None:
    """Batch 4q's merge of lane CZ-A: a blank under `identifier` held a column whose question was answered at the prompt.

    Incomes in hundreds at the table floor, 20,000 rows, the person at the
    keyboard typing `1` (not a person, the reading it has now is right)
    at every question the prompt puts, in both runs. The first run holds
    the column as record numbers until the Safe Harbor question, which the
    prompt does not put, is answered; the file goes back with it answered
    `no` and the person question left blank under `identifier`. The second
    run reads the column as the count it is: the key typed stands (LANE TT
    RULINGS 2 (1); the plan's rule holds a blank's column until its
    question is answered). MUTANT, the merged head b93f128a, where the
    blank held whoever was at the keyboard: the column stayed held as
    record numbers, and validate of the real table against its own
    description exited 3.
    """
    keyboard.dates_in_disguise_answered_no(monkeypatch)
    monkeypatch.setattr(cli, "_there_is_somebody_to_ask", lambda: True)
    lines = {"read": 0}

    def typed(*_given: object) -> "str | None":
        # ...the prompt's own reader maps the key; past four lines the
        # input ends, so a prompt asking again cannot hold the run.
        lines["read"] += 1
        return "1" if lines["read"] <= 4 else None

    monkeypatch.setattr(cli, "_asked", typed)
    # ...and no round after the files (lane EZ-a, plan P4-D479): it would put
    # the Safe Harbor question this case answers in the file.
    monkeypatch.setattr(cli, "_ANSWER_ROUNDS_AT_MOST", 1)
    draw = random.Random(17)
    cells = [str(int(round(draw.lognormvariate(10.8, 0.7), -2))) for _row in range(20000)]
    table = fixtures.write(tmp_path, "incomes.csv", "value\n" + "".join(cell + "\n" for cell in cells))
    assert cli.main(["profile", f"{table}", "--replace"]) == 0
    first = json.loads((tmp_path / "incomes-profile.json").read_text(encoding="utf-8"))
    assert first["columns"][0]["role"] == taxonomy.ROLE_IDENTIFIER
    questions = tmp_path / "incomes-questions.json"
    document = json.loads(questions.read_text(encoding="utf-8"))
    for entry in document["asked"]:
        # (`not sure` follows `no` and `yes` since lane FIXD1: a Safe Harbor question offers it.)
        offered = [choice["answer"] for choice in entry["answers_you_can_give"] if choice["answer"] != asking.ANSWER_NOT_SURE]
        if offered == [asking.ANSWER_SAFE_HARBOR_NO, asking.ANSWER_SAFE_HARBOR_YES]:
            entry["your_answer"] = asking.ANSWER_SAFE_HARBOR_NO
    questions.write_text(json.dumps(document), encoding="utf-8", newline="\n")
    assert cli.main(["profile", f"{table}", "--replace", "--answers", f"{questions}"]) == 0
    capsys.readouterr()
    second = json.loads((tmp_path / "incomes-profile.json").read_text(encoding="utf-8"))
    assert second["columns"][0]["role"] == taxonomy.ROLE_COUNT
