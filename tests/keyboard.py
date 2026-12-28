"""A person at the keyboard who keeps every reading synthtwin made, by answering (plan P4-D401).

Where nobody is at the keyboard, a column put a question offering
`identifier` is described as record numbers until the question is
answered (lane HX). A test about something else -- how a long tail writes
its stand-ins, how a padded number is spelled -- whose column such a
question reaches takes the reading the rules made by answering every
question with that reading, which is what a person who knows the columns
are read right does: the description is the one a scripted run wrote
before lane HX, byte for byte, since that answer keeps every reading and
declares nothing. Enter is no such answer since lane TT's repair (the
orchestrator's LANE TT RULINGS 2 (1)): it leaves the question open, as a
run with nobody at the keyboard leaves it.
"""

from __future__ import annotations

import pytest

from synthtwin import asking, cli, taxonomy


def every_reading_kept(monkeypatch: pytest.MonkeyPatch) -> None:
    """Somebody is there, and every answer they give keeps the reading and declares nothing.

    The reader hands back a word no key reaches and no question names,
    which the prompt takes as an answer that declares nothing (Enter's
    own word, `cli._LEFT_OPEN`, leaves the question open instead).
    """
    monkeypatch.setattr(cli, "_there_is_somebody_to_ask", lambda: True)
    monkeypatch.setattr(cli, "_read_one_answer", lambda *_given: "")


def safe_harbor_answered_no(monkeypatch: pytest.MonkeyPatch) -> None:
    """The person answers `no` to every Safe Harbor question (plan P4-D427).

    A test about something else -- how a number's widths, marks, styles
    or windows come back -- whose column the Safe Harbor reach takes
    (amounts from 100.00 to 103.87, weights in kilograms, counts of five
    figures written as ZIP codes are) takes the description `no` gives
    back, byte for byte: the one written before lane SH, the reach then
    reaching nothing. The questions put to the column are those the rules
    put; the answer is the person's.
    """
    monkeypatch.setattr(taxonomy, "safe_harbor_reach", lambda *_given, **_named: "")
    # ...and to lane SH2's (plan P4-D434): every Safe Harbor question.
    sh2_answered_no(monkeypatch)


def identifier_forms_answered_no(monkeypatch: pytest.MonkeyPatch) -> None:
    """The person answers `no` to every Safe Harbor question the identifier forms put (plan P4-D445).

    A test about something else -- how a padded key of nineteen figures is
    spelled, how a column named `lot` pools its held-back codes -- whose
    column the identifier forms' hold takes (whole numbers of fifteen
    figures or more, a name that says a device's lot) takes the
    description `no` gives back, byte for byte: the one written before
    lane CZ-A, the hold then reaching nothing. Lane SH2's own holds are
    untouched.
    """
    monkeypatch.setattr(taxonomy, "identifier_form_hold", lambda *_given, **_named: "")
    monkeypatch.setattr(taxonomy, "named_as_device_numbers", lambda *_given, **_named: False)


def sh2_answered_no(monkeypatch: pytest.MonkeyPatch) -> None:
    """The person answers `no` to every Safe Harbor question lane SH2 puts (plan P4-D434).

    A test about something else -- how counted days crossing 1900 come
    back, how a placeholder day is judged, how dates of a few patients
    are pooled in people -- whose column lane SH2's reach takes (dates of
    1890 to 1935, a column named `address`) takes the description `no`
    gives back, byte for byte: the one written before lane SH2, the reach
    then reaching nothing. Lane SH's own reach is untouched.
    """
    monkeypatch.setattr(taxonomy, "safe_harbor_years", lambda *_given, **_named: False)
    monkeypatch.setattr(taxonomy, "safe_harbor_hold", lambda *_given, **_named: "")
    # ...and the pairs of coordinates read from their cells (its close round).
    monkeypatch.setattr(taxonomy, "coordinates_held", lambda *_given, **_named: [])


def dates_in_disguise_answered_no(monkeypatch: pytest.MonkeyPatch) -> None:
    """The person answers `no` to every Safe Harbor question about dates in disguise (plan P4-D446).

    A test about something else -- how a number's widths, marks, styles,
    censuses or windows come back -- whose column holds five-figure numbers
    in a day-counting band (`12,345`, an income of 45,000), nine or ten
    figures in a seconds band, or a date as text beside its other values,
    takes the description `no` gives back, byte for byte: the one written
    before lane CZ-H, the value rule then holding nothing. The hold itself is
    pinned by `tests/test_zoo_dates_in_disguise.py` and K-HZ-16.
    """
    from synthtwin import date_counts

    monkeypatch.setattr(date_counts, "dated_values_blanked", lambda cells, *held: None)


def keyed_answered_as_read(monkeypatch: pytest.MonkeyPatch) -> None:
    """The person answers `keyed` to every question Q-KEYED, as the describe read the pair (plan P4-D487).

    A test about something else -- answers kept across the rounds of the
    questions file -- whose value column Q-KEYED reaches takes the
    description `keyed` gives back, byte for byte: the question holds
    nothing and its blank leaves the reading standing, so it is not put,
    and the description, its summary and the twin are those the answer
    gives; only the questions file keeps no answer to it. Q-KEYED waits a
    round behind a value column's own question offering `identifier` (one
    question a column, that one first), and no option types it. The
    question itself is pinned by `tests/test_key_value.py` and K-HZ-37, and
    the bytes this answer gives back by
    `tests/test_answers_across_rounds.py`.
    """
    monkeypatch.setattr(asking, "keyed_questions", lambda *_given, **_named: [])


def as_enter_did() -> str:
    """The answer a stand-in for the person TYPES where it pressed Enter before the owner's ruling of 2026-12-14.

    THE OWNER'S RULING OF 2026-12-14 (lane FIX-C1): "Let's simply not allow
    the Enter." No prompt takes a line that holds no answer, and a line
    handed in that holds none stops the run (`cli._an_answer_is_needed`). A
    test that pressed Enter to keep synthtwin's reading of a prompt types,
    through this helper, the answer that does what Enter did there, read
    off the prompt on screen (`cli._Session.heading_now`, `offered_now`,
    `options_now`) -- never off a default the product keeps, since it keeps
    none:

    - the last screen: `go`;
    - the medicines or tests of a long table (plan P4-D672): its "not
      sure", which keeps their numbers hidden, as they were before a
      question was put about them;
    - a list (`QUESTION n OF m: ...`, the ID numbers' list): its [1], the
      key its answers open with;
    - a column's question: the patient's answer where the column's name says
      the patient (said beside it), the typed "not sure" where the column is
      held or may be the patient, the one way of counting dates where said
      beside it, else the reading the question stands on (`question.taken`);
    - a question several columns raised: the reading they stand on;
    - an entry (`(k of n in this round)`): its typed "not sure" where it
      takes one, else the reading it stands on (`read_as_now`);
    - WHO ARE THE ROWS ABOUT? and the subject question: the answer that names
      none ("not sure"), or the column whose name says the patient;
    - a second asking: the answer that keeps the column hidden or capped, or
      takes the patient where its name says so.

    '' where no prompt is on screen. Raises nothing.
    """
    import re

    session = cli._current()
    if session is None:
        return ""
    heading = session.heading_now
    offered = dict(session.offered_now)
    options = session.options_now
    open_key = next((key for key, answer in session.offered_now if answer == cli._LEFT_OPEN), "")
    whole = re.search(r"\[([^\]]+)\]", options)
    if heading == "BEFORE ANYTHING IS WRITTEN":
        return cli._GO_ON
    if heading.endswith("asked once more"):
        took = re.search(r"or type (.+) to take it\.", " ".join(options.split()))
        if took:
            return took.group(1)
        if "hide to keep it hidden" in options:
            named = re.search(r"type (.+) hide to keep it hidden", " ".join(options.split()))
            return f"{named.group(1)} hide" if named else ""
        kept = re.search(r"type (\S+) to keep (?:it|them) read as an age", " ".join(options.split()))
        if kept:
            return kept.group(1)
        if "if it is the patient after all" in options and session.people_by_name:
            return next((key for key, answer in session.offered_now if answer == asking.ANSWER_IDENTIFIER), open_key)
        return open_key
    if "WHO IS EACH ROW ABOUT?" in heading:
        by_name = cli._subject_by_its_name()
        return by_name if by_name else open_key
    if heading == "WHO ARE THE ROWS ABOUT?":
        return open_key
    if heading.endswith("MEDICINES OR TESTS: ARE THEY ALL MEASUREMENTS?"):
        kept = re.search(r"\[([^\]]+)\] not sure", options)
        return kept.group(1) if kept else ""
    if heading.startswith("QUESTION") or heading.endswith("LOOK LIKE ID NUMBERS OR SHORT CODE LISTS"):
        return whole.group(1) if whole else "1"
    column = re.match(r"Column \d+ of \d+: '(.*)'$", heading)
    if column is not None:
        name = column.group(1)
        question = next((one for one in session.first_questions if cli._shown(one.name) == name), None)
        shown = "".join(text for _stream, text in session.screen) if isinstance(session.screen, list) else ""
        here = " ".join(shown[shown.rfind("Column ") :].split())
        if open_key and question is not None and name in [cli._shown(one) for one in session.people_by_name]:
            if "Its name says it is the patient number" in here:
                return next((key for key, answer in session.offered_now if answer == asking.ANSWER_IDENTIFIER), open_key)
        # ...decision 4's one way of counting dates, said beside the question, is what Enter took -- before the
        # "not sure" a held column's question offers.
        note = re.search(r"of the last \d+ years: (.+?)\.(?: |$)", here) if question is not None else None
        if note is not None and question is not None:
            for key, answer in offered.items():
                for choice in question.choices:
                    if choice.answer == answer and note.group(1) in " ".join(choice.means.split()):
                        return key
        if open_key:
            return open_key
        if question is not None:
            return cli._key_shown(question.taken, question)
        return "1"
    if heading.startswith("Columns "):
        first = next((one for one in session.first_questions if one.name in session.group_now), None)
        return cli._key_shown(first.taken, first) if first is not None else "1"
    if open_key:
        return open_key
    about = re.search(r"in this round\)(?:: (.*))?$", heading)
    if about is not None:
        subject = (about.group(1) or "").strip("'")
        # ...a question about how the file is read, put before the round's own (plan P4-D746), first.
        for record in list(session.file_on_screen) + list(session.questions):
            if cli._shown(record.subject) == subject and record.read_as_now in offered.values():
                return next(key for key, answer in session.offered_now if answer == record.read_as_now)
        group = [record for record in session.questions if record.subject in session.group_now]
        for record in group:
            if record.read_as_now in offered.values():
                return next(key for key, answer in session.offered_now if answer == record.read_as_now)
    return "1"


class Typed(list):  # type: ignore[type-arg]
    """Lines handed in to `cli.run`, where each "" types what Enter did at the prompt on screen when it is read.

    THE OWNER'S RULING OF 2026-12-14 (lane FIX-C1): a line handed in that
    holds no answer stops the run. A test that handed in "" to press Enter
    wraps its lines in this list: an "" is read as `as_enter_did()` at the
    moment the prompt reads it; every other line (an answer, None for the
    end of input) is handed in as written.
    """

    def __getitem__(self, place):  # type: ignore[no-untyped-def]
        got = super().__getitem__(place)
        if isinstance(place, int) and got == "":
            return as_enter_did()
        return got
