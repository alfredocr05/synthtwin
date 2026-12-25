"""A person who knows what each column of an invented table holds, and answers synthtwin's questions so: at the keyboard and in the questions file (lane ASK).

``truth`` says of each column what it is, in the words of `WORDS`: the
patient's number, the number of a stay, another ID number, an amount, an
age, two numbers in one cell, a code, or dates kept as a count (the word of
their counting system). At every prompt the person reads what is on the screen
alone -- the heading, the answers it offers, the names it lists -- and
types the answer the truth gives; in the questions file, the word an entry
offers. Every question put is noted as `(column, what it asks)`, `READING`
or `POINTS_TO_A_PATIENT`, whichever way it was put, so the two ways can be
set beside each other. A prompt the person cannot answer fails the test
that put it.
"""

from __future__ import annotations

import json
import pathlib
import re

from synthtwin import cli, results

# What a column is, and the words that say so, the first one a question offers taken.
WORDS = {
    "patient": ("identifier", "yes"),
    "stay": ("record", "identifier", "yes"),
    "id": ("identifier", "yes"),
    "amount": ("measurement", "no", "joined", "keep", "keyed"),
    "age": ("measurement", "yes", "keep", "keyed"),
    "joined": ("joined", "measurement", "no", "keep", "keyed"),
    "code": ("code", "no", "keep", "keyed"),
    "excel-1900": ("excel-1900", "dates", "yes"),
}
# ...and at a list whose words are typed after a column's name.
TYPED = {
    "patient": "hide", "id": "hide", "stay": "stay", "amount": "measurement", "age": "measurement", "joined": "measurement",
    "code": "code",
}
# What a question asks of a column: how it is read, or whether a value of it may point to a patient (`yes` or `no`).
READING = "how it is read"
POINTS_TO_A_PATIENT = "what a value may name"
WHO = "WHO IS EACH ROW ABOUT?"
LAST_PAGE = "BEFORE ANYTHING IS WRITTEN"
IS_IT_THE_PATIENT = "Is this the patient (or participant) number"
_HEADING_OF_IDS = "LOOK LIKE ID NUMBERS OR SHORT CODE LISTS"


def word_for(kind: str, offered: "list[str]", about: str) -> str:
    """The word of ``offered`` that says ``kind``; a question that offers none fails."""
    for word in WORDS[kind]:
        if word in offered:
            return word
    raise AssertionError(f"{about}: a column that is '{kind}' is offered none of its words: {offered}")


class Careful(list):  # type: ignore[type-arg]
    """The person at the keyboard: every line read off the prompt on screen."""

    def __init__(self, truth: "dict[str, str]") -> None:
        super().__init__([""] * 200)
        self.truth = truth
        self.seen = 0
        self.heads: "list[str]" = []
        self.asked: "set[tuple[str, str]]" = set()
        self.on_the_list_of_ids: "set[str]" = set()
        self.last_page = ""

    def _listed(self, screen: str) -> "list[str]":
        """The columns a list names: each on a line of its own, first on its line, or several with commas between."""
        found: "list[str]" = []
        for line in screen.split("\n"):
            if re.match(r"^  \S", line):
                found += re.split(r"\s{2,}", line.strip())[0].split(", ")
        return [name for name in self.truth if name in [one.strip(",") for one in found]]

    def __getitem__(self, place):  # type: ignore[no-untyped-def]
        if not isinstance(place, int):
            return super().__getitem__(place)
        session = cli._current()
        assert session is not None and isinstance(session.screen, list)
        shown = "".join(text for _stream, text in session.screen)
        screen, self.seen = shown[self.seen :], len(shown)
        head = session.heading_now
        self.heads += [head]
        assert len(self.heads) < 60, self.heads
        if head == LAST_PAGE:
            self.last_page = shown.rsplit(LAST_PAGE, 1)[1]
            return "go"
        offered = {word: key for key, word in session.offered_now}
        if head.startswith("Column") or "in this round)" in head:
            return self._at_its_question(head, screen, offered)
        if WHO in head:
            patient = next(name for name in self.truth if self.truth[name] == "patient")
            self.asked.add((WHO, patient))
            return patient
        named = self._listed(screen)
        assert named, f"{head}: no column is listed in\n{screen}"
        if head.endswith(_HEADING_OF_IDS):
            self.asked |= {(name, READING) for name in named}
            self.on_the_list_of_ids |= set(named)
            return self._typed(named, screen)
        if "MEASUREMENTS OR CODES" in head:
            self.asked |= {(name, READING) for name in named}
            # ...the columns the list says are codes already stand after that sentence.
            before, _mark, after = screen.partition("read as codes already")
            otherwise = [
                name for name in named
                if (self.truth[name] in ("amount", "age", "joined") and name in self._listed(after))
                or (self.truth[name] == "code" and name in self._listed(before))
                or self.truth[name] in ("id", "stay", "patient")
            ]
            return self._typed(otherwise, screen) if otherwise else "1"
        assert head.startswith("QUESTION "), head
        # ...a list of what may point to a patient: the columns that hold none of it are typed, an age never.
        self.asked |= {(name, POINTS_TO_A_PATIENT) for name in named}
        free = [name for name in named if self.truth[name] in ("amount", "joined", "code")]
        return ", ".join(free) if free else "1"

    def _at_its_question(self, head: str, screen: str, offered: "dict[str, str]") -> str:
        """A question of one column, or of several that raised the same one: the number beside the answer, each column's own where they differ."""
        alone = re.search(r"'([^']+)'(, asked once more)?$", head)
        names = [alone.group(1)] if alone else re.findall(r"^ +'([^']+)': ", screen, re.M)
        assert names and all(name in self.truth for name in names), f"{head}: no column is named in\n{screen}"
        self.asked |= {(name, READING) for name in names}
        words = [word_for(self.truth[name], list(offered), head) for name in names]
        if IS_IT_THE_PATIENT in " ".join(screen.split()) and self.truth[names[0]] in ("stay", "id") and words[0] != "record":
            # ...`identifier` says the patient there: another ID number is the answer "neither".
            words = [cli._LEFT_OPEN]
        keys = [offered[word] for word in words]
        apart = [f"{names[at]} {keys[at]}" for at in range(1, len(names)) if keys[at] != keys[0]]
        return ", ".join([keys[0]] + apart)

    def _typed(self, answered: "list[str]", screen: str) -> str:
        """The columns ``answered`` of a list, each with its word, one the screen says."""
        flat = " ".join(screen.split())
        typed: "list[str]" = []
        for name in answered:
            word = TYPED[self.truth[name]] if self.truth[name] in TYPED else self.truth[name]
            assert re.search(rf"\b{re.escape(word)}\b", flat), f"the list never says the word {word}:\n{screen}"
            typed += [f"{name} {word}"]
        return ", ".join(typed)


class Hasty(Careful):
    """Somebody in a hurry: the first answer of every prompt, whatever it asks, and `go`."""

    def __getitem__(self, place):  # type: ignore[no-untyped-def]
        typed = super().__getitem__(place)
        return typed if typed == "go" else "1"


class SecondThoughts(Careful):
    """The careful person, who first answers the list whose heading holds ``again`` with ``at_first`` and, on the last page, asks for that list again by its number."""

    def __init__(self, truth: "dict[str, str]", again: str, at_first: str) -> None:
        super().__init__(truth)
        self.again = again
        self.at_first = at_first
        self.asked_again = False

    def __getitem__(self, place):  # type: ignore[no-untyped-def]
        typed = super().__getitem__(place)
        head = self.heads[-1]
        if self.again in head and not self.asked_again:
            return self.at_first
        if head == LAST_PAGE and not self.asked_again:
            self.asked_again = True
            wanted = [one for one in self.heads if self.again in one]
            assert wanted, self.heads
            found = re.match(r"QUESTION (\d+) OF", wanted[0])
            assert found, wanted
            return found.group(1)
        return typed


def entries(node: object) -> "list[dict[str, object]]":
    """Every question of a questions file, in its order."""
    found: "list[dict[str, object]]" = []
    if isinstance(node, dict):
        if "your_answer" in node:
            found += [node]
        for one in node.values():
            found += entries(one)
    elif isinstance(node, list):
        for one in node:
            found += entries(one)
    return found


def through_the_file(
    words: "list[str]", questions: pathlib.Path, truth: "dict[str, str]", folder: pathlib.Path
) -> "tuple[results.Result, set[tuple[str, str]], int]":
    """The run ``words`` with nobody at the keyboard, its questions file answered by the truth and handed back until the run is done.

    Returns the last result, every question put, and how many times the
    file was handed back.
    """
    asked: "set[tuple[str, str]]" = set()
    patient = next(name for name in truth if truth[name] == "patient")
    handed: "list[str]" = []
    for turn in range(1, 9):
        screen: "list[tuple[str, str]]" = []
        result = cli.run(words + handed, screen=screen, questions_need_a_person=True)
        said = "".join(text for _stream, text in screen)
        assert questions.exists(), said[-3000:]
        document = json.loads(questions.read_text(encoding="utf-8"))
        blank = [entry for entry in entries(document) if not entry["your_answer"]]
        if not blank:
            assert result.verdict != results.REFUSED, said[-3000:]
            return result, asked, turn - 1
        for entry in blank:
            choices = entry["answers_you_can_give"]
            assert isinstance(choices, list)
            offered = [f"{one['answer']}" for one in choices]
            if "column" not in entry:
                entry["your_answer"] = patient
                asked.add((WHO, patient))
                continue
            name = f"{entry['column']}"
            entry["your_answer"] = word_for(truth[name], offered, f"{name} in the questions file")
            asked.add((name, POINTS_TO_A_PATIENT if "no" in offered else READING))
        answered = folder / f"answered-{turn}.json"
        answered.write_text(json.dumps(document), encoding="utf-8", newline="\n")
        handed = ["--answers", f"{answered}", "--replace"]
    raise AssertionError(f"the questions file still holds a question after eight rounds: {said[-3000:]}")


def through_a_text_file(
    words: "list[str]", questions: pathlib.Path, truth: "dict[str, str]", folder: pathlib.Path
) -> "tuple[results.Result, list[str], str]":
    """The run ``words`` with nobody at the keyboard, each question answered by one line more, `column = answer`, of a text file of the person's own, until the run is done.

    Returns the last result, the lines, and what every run that stopped
    said.
    """
    patient = next(name for name in truth if truth[name] == "patient")
    answers = folder / "answers.txt"
    lines: "list[str]" = []
    said = ""
    for _turn in range(8):
        screen: "list[tuple[str, str]]" = []
        result = cli.run(
            words + (["--answers", f"{answers}", "--replace"] if lines else []), screen=screen, questions_need_a_person=True
        )
        shown = "".join(text for _stream, text in screen)
        blank = [entry for entry in entries(json.loads(questions.read_text(encoding="utf-8"))) if not entry["your_answer"]]
        if result.verdict != results.REFUSED:
            assert not blank, shown[-3000:]
            return result, lines, said
        said += shown
        assert "ABOUT YOUR COLUMNS" in shown and blank, shown[-3000:]
        for entry in blank:
            choices = entry["answers_you_can_give"]
            assert isinstance(choices, list)
            name = f"{entry['column']}" if "column" in entry else "rows_per_person"
            offered = [f"{one['answer']}" for one in choices]
            lines += [f"{name} = {patient if name not in truth else word_for(truth[name], offered, name)}"]
        answers.write_text("".join(f"{line}\n" for line in lines), encoding="utf-8", newline="\n")
    raise AssertionError(f"the run still stops for a question after eight rounds of {lines}:\n{shown[-3000:]}")
