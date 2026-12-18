#!/usr/bin/env python3
"""Write the answers to synthtwin's questions as a person writes them.

Plan P4-D483 (lane WIN of the December plan). The Windows rehearsal (the
workflow file windows-bundle.yml in the repository's workflow folder)
answers the questions `synthtwin profile` put about the invented tables
the way the how-to tells a person to, then describes the table again
with `--answers`, round after round until nothing is open (an answer can
bring a new question: a column of five-figure codes answered `code` is
then asked whether its values could be ZIP codes). Each column is given
its answers in order of preference, and each open question takes the
first one it offers:

    python tools/bundle/fill_answers.py json QUESTIONS COLUMN=ANSWER[,ANSWER]...
    python tools/bundle/fill_answers.py text ANSWERS QUESTIONS COLUMN=ANSWER[,ANSWER]...
    python tools/bundle/fill_answers.py settled QUESTIONS COLUMN=ANSWER[,ANSWER]...
    python tools/bundle/fill_answers.py rounds TABLE COLUMN=ANSWER[,ANSWER]... -- COMMAND [WORD...]

`json` writes each answer beside `your_answer` in the questions file
itself, as a person does in a text editor; `text` writes the plain-text
answers file, one `column = answer` line for each open question, ended
as Windows Notepad ends them (synthtwin reads it once its plain-text
route is on the line). Both refuse an open question none of whose
offered answers the column was given, so the rehearsal notices a
question it was not written for. EVERY QUESTION ABOUT A COLUMN IS
ANSWERED, THE CHECKLIST'S TOO (lane FIXD1; the owner's ruling of
2026-12-14: no question about a column is answered by synthtwin on its
own, and a file handed back with one left blank is refused with nothing
written): the questions about the file, the `asked` section, each column
of the checklist, the question who each row is about (named
`rows_per_person`, as a plain-text line names it; its answer may be the
name of the person column) and each measurement's own question (named by
the measurement, as a line names it). `settled` reads the questions file
the last run wrote and exits 0 only when no question is open and every
answer written is kept: among `answered_before`, beside the question who
each row is about, or beside a measurement's question.

`rounds` runs the whole of it as a person does with nobody at the
keyboard: `COMMAND [WORD...] profile TABLE` first, which writes the
questions file alone and stops (exit 1) where a question about a column
is open, then each open question answered in the questions file (`json`)
and `COMMAND [WORD...] profile TABLE --answers QUESTIONS` again, round
after round, until a run ends with exit 0 having written the description
(`ROUNDS` answered rounds at most). Any other ending -- an exit other
than 0 or 1, an exit 1 that left the questions file as it was, a question
none of the answers given fits -- is refused, named, and the route exits
1. Standard library only; it opens no network connection (the commands
it starts are the caller's).
"""

import hashlib
import json
import pathlib
import subprocess
import sys
from collections.abc import Callable

# The sections of a questions file that hold questions a person must answer, each a list of entries.
OPEN_SECTIONS = ("about_your_file", "about_your_table", "asked")
# The checklist's entries stand under its `columns`; the question who each
# row is about under `between_columns`, by the name a plain-text line gives
# it; each measurement's own question under `measurements_asked`.
CHECKLIST = "checklist"
BETWEEN_COLUMNS = "between_columns"
ROWS_PER_PERSON = "rows_per_person"
MEASUREMENTS_ASKED = "measurements_asked"
# The answer of the question who each row is about that stands for the
# name of the column identifying the person: a name given for it is taken.
A_COLUMN_NAME = "the name of a column"
# The answered rounds `rounds` runs at most after the first.
ROUNDS = 3


def preferences(words: "list[str]") -> "dict[str, tuple[str, ...]]":
    """COLUMN=ANSWER[,ANSWER...] words, read as each column's answers in order of preference."""
    found: "dict[str, tuple[str, ...]]" = {}
    for word in words:
        column, mark, answers = word.partition("=")
        chosen = tuple(answer.strip() for answer in answers.split(",") if answer.strip())
        if not mark or not column.strip() or not chosen:
            raise ValueError(f"{word!r} is not COLUMN=ANSWER[,ANSWER...]")
        found[column.strip()] = chosen
    if not found:
        raise ValueError("give at least one COLUMN=ANSWER")
    return found


def _entries(document: "dict[str, object]") -> "list[tuple[str, dict[str, object]]]":
    """Every question of the file that takes an answer, by the name a plain-text line gives it, in the file's order."""
    found: "list[tuple[str, dict[str, object]]]" = []
    for section in OPEN_SECTIONS:
        listed = document.get(section)
        if isinstance(listed, list):
            found += [(str(entry.get("column")), entry) for entry in listed if isinstance(entry, dict)]
    checklist = document.get(CHECKLIST)
    listed = checklist.get("columns") if isinstance(checklist, dict) else None
    if isinstance(listed, list):
        found += [(str(entry.get("column")), entry) for entry in listed if isinstance(entry, dict)]
    between = document.get(BETWEEN_COLUMNS)
    subject = between.get(ROWS_PER_PERSON) if isinstance(between, dict) else None
    if isinstance(subject, dict):
        found += [(ROWS_PER_PERSON, subject)]
    measured = document.get(MEASUREMENTS_ASKED)
    listed = measured.get("measurements") if isinstance(measured, dict) else None
    if isinstance(listed, list):
        found += [(str(entry.get("measurement")), entry) for entry in listed if isinstance(entry, dict)]
    return found


def _open(document: "dict[str, object]") -> "list[tuple[str, dict[str, object]]]":
    """`_entries` that offer answers and hold none."""
    return [
        (name, entry)
        for name, entry in _entries(document)
        if _offered(entry) and not str(entry.get("your_answer") or "").strip()
    ]


def open_questions(document: "dict[str, object]") -> "list[dict[str, object]]":
    """Every question a person must answer that has no answer yet."""
    return [entry for _name, entry in _open(document)]


def _offered(entry: "dict[str, object]") -> "list[str]":
    choices = entry.get("answers_you_can_give")
    if not isinstance(choices, list):
        return []
    return [str(choice.get("answer")) for choice in choices if isinstance(choice, dict)]


def choose(
    document: "dict[str, object]", answers: "dict[str, tuple[str, ...]]"
) -> "tuple[list[tuple[str, str]], list[str]]":
    """(column, answer) for every open question, written into ``document``, and the problems."""
    chosen: "list[tuple[str, str]]" = []
    problems: "list[str]" = []
    for column, entry in _open(document):
        offered = _offered(entry)
        fitting = [
            answer for answer in answers.get(column, ())
            if answer in offered or (column == ROWS_PER_PERSON and A_COLUMN_NAME in offered)
        ]
        if not fitting:
            problems += [
                f"the question about {column!r} offers {', '.join(offered) or 'nothing'}, "
                f"and the rehearsal gives it {', '.join(answers.get(column, ())) or 'no answer'}"
            ]
            continue
        entry["your_answer"] = fitting[0]
        chosen += [(column, fitting[0])]
    return chosen, problems


def settled(document: "dict[str, object]", written: "list[tuple[str, str]]") -> "list[str]":
    """What, in the questions file the last run wrote, is not settled."""
    problems = [f"the question about {column!r} is still open" for column, _entry in _open(document)]
    before = document.get("answered_before")
    kept = {
        (str(entry.get("column")), str(entry.get("your_answer")))
        for entry in (before if isinstance(before, list) else [])
        if isinstance(entry, dict)
    }
    # The question who each row is about, and a measurement's own question, keep their answer where it was given.
    kept |= {
        (name, str(entry.get("your_answer")))
        for name, entry in _entries(document)
        if entry is _subject(document) or entry.get("measurement") is not None
    }
    problems += [
        f"the answer {answer!r} about {column!r} is not kept among answered_before"
        for column, answer in written
        if (column, answer) not in kept
    ]
    return problems


def _subject(document: "dict[str, object]") -> "dict[str, object] | None":
    between = document.get(BETWEEN_COLUMNS)
    subject = between.get(ROWS_PER_PERSON) if isinstance(between, dict) else None
    return subject if isinstance(subject, dict) else None


def load(path: pathlib.Path) -> "dict[str, object]":
    loaded = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(loaded, dict):
        raise ValueError(f"{path.name} is not a questions file")
    return loaded


def write_json(path: pathlib.Path, document: "dict[str, object]") -> None:
    path.write_bytes((json.dumps(document, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))


def write_plain(path: pathlib.Path, chosen: "list[tuple[str, str]]") -> None:
    """The plain-text answers file: one `column = answer` line each, ended as Notepad ends them."""
    path.write_bytes("".join(f"{column} = {answer}\r\n" for column, answer in chosen).encode("utf-8"))


def _digest(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else ""


def rounds(
    run: "Callable[[pathlib.Path | None], int]",
    questions: pathlib.Path,
    described: pathlib.Path,
    answers: "dict[str, tuple[str, ...]]",
    plain: "pathlib.Path | None" = None,
    limit: int = ROUNDS,
) -> "tuple[list[tuple[str, str]], list[str]]":
    """A person's runs of `synthtwin profile` with nobody at the keyboard, the questions answered between them.

    ``run(None)`` is the first run, ``run(FILE)`` a run handed the answers
    in FILE (the questions file, or the plain-text answers file ``plain``),
    each returning the run's exit status. The first run, and each answered
    round that raised more questions, write the questions file alone and
    end with exit 1 (lane FIXD1, the owner's ruling of 2026-12-14); a run
    that ends with exit 0 wrote ``described``. Returns every answer written
    and the problems: an exit other than 0 or 1, an exit 1 that left the
    questions file as it was or wrote the description, a question the
    answers do not fit, a question still open after ``limit`` answered
    rounds, and, once the description is written, what `settled` finds.
    """
    written: "list[tuple[str, str]]" = []
    before = _digest(questions)
    status = run(None)
    answered = 0
    while status != 0:
        if status != 1:
            return written, [f"the run ended with exit {status}, not 0 or 1"]
        if described.exists():
            return written, [f"the run ended with exit 1 and {described.name} stands: not the questions alone"]
        if _digest(questions) in ("", before):
            return written, [f"the run ended with exit 1 and did not write {questions.name}: a refusal, not questions"]
        try:
            document = load(questions)
        except (OSError, ValueError) as error:
            return written, [f"{questions.name} could not be read: {error}"]
        chosen, problems = choose(document, answers)
        if problems:
            return written, problems
        if not chosen:
            return written, [f"the run ended with exit 1 and {questions.name} holds no open question"]
        if answered == limit:
            return written, [f"questions were still open after {limit} answered rounds"]
        answered += 1
        written += chosen
        if plain is not None:
            write_plain(plain, chosen)
        else:
            write_json(questions, document)
        before = _digest(questions)
        status = run(plain if plain is not None else questions)
    if not described.is_file():
        return written, [f"the run ended with exit 0 and {described.name} was not written"]
    try:
        document = load(questions)
    except (OSError, ValueError) as error:
        return written, [f"{questions.name} could not be read: {error}"]
    return written, settled(document, written)


def _rounds_main(arguments: "list[str]") -> int:
    """The `rounds` route: TABLE COLUMN=ANSWER[,ANSWER]... -- COMMAND [WORD...]."""
    if "--" not in arguments[1:]:
        print(__doc__.split("\n\n")[1])
        return 2
    cut = arguments.index("--", 1)
    table = pathlib.Path(arguments[1])
    command = arguments[cut + 1 :]
    if not command:
        print("fill_answers: give the command after --")
        return 2
    answers = preferences(arguments[2:cut])
    questions = table.with_name(f"{table.stem}-questions.json")
    described = table.with_name(f"{table.stem}-profile.json")

    def run(given: "pathlib.Path | None") -> int:
        words = command + ["profile", str(table)] + (["--answers", str(given)] if given is not None else [])
        print("$ " + " ".join(words), flush=True)
        status = subprocess.run(words, stdin=subprocess.DEVNULL, check=False).returncode
        print(f"(exit {status})", flush=True)
        return status

    written, problems = rounds(run, questions, described, answers)
    if problems:
        print("fill_answers: " + "; ".join(problems))
        return 1
    print(f"{table.name}: described after {len(written)} answers; nothing is open and every answer is kept")
    return 0


def main(argv: "list[str] | None" = None) -> int:
    arguments = sys.argv[1:] if argv is None else argv
    route = arguments[0] if arguments else ""
    least = 4 if route in ("text", "rounds") else 3
    if route not in ("json", "text", "settled", "rounds") or len(arguments) < least:
        print(__doc__.split("\n\n")[1])
        return 2
    try:
        if route == "rounds":
            return _rounds_main(arguments)
        answers = preferences(arguments[least - 1 :])
        questions = pathlib.Path(arguments[2] if route == "text" else arguments[1])
        document = load(questions)
        if route == "settled":
            written = [(column, given[0]) for column, given in answers.items()]
            problems = settled(document, written)
        else:
            chosen, problems = choose(document, answers)
    except (OSError, ValueError) as error:
        print(f"fill_answers: {error}")
        return 1
    if problems:
        print("fill_answers: " + "; ".join(problems))
        return 1
    if route == "json":
        write_json(questions, document)
        print(f"wrote {len(chosen)} answers into {questions.name}")
    elif route == "text":
        write_plain(pathlib.Path(arguments[1]), chosen)
        print(f"wrote {len(chosen)} answers to {pathlib.Path(arguments[1]).name}")
    else:
        print(f"{questions.name}: nothing is open and every answer is kept")
    return 0


if __name__ == "__main__":
    sys.exit(main())
