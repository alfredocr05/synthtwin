"""Gate file of lane ASK: what synthtwin asks a person, at the keyboard and in the questions file (plan P4-D630 to P4-D639).

ONE FAMILY OF INVENTED TABLES, ONE PERSON WHO KNOWS THEM. Patient numbers with a dash, a slash, a letter or in figures
alone; stays numbered in letters and figures, in hexadecimal figures, in figures alone, in five or ten figures, with a
dash; a value column of tablet amounts, blood pressures as `120/80`, titres as `1:40` or ranges; each with and without a
value that reads as a date and with and without values few rows, or few patients, hold; the patient's column first or the
stay's. A careful person
(`careful_person`) answers what the screen asks, reading the screen alone, or the questions file. After the last
screen:

* no column stands unanswered in the description (`taxonomy.EVIDENCE_UNANSWERED_IDENTITY`), and no question of the
  questions file is open, the one about who the rows are about among them;
* the last page lists as released only what the description releases, and as hidden every column it hides;
* the keyboard asks what the questions file asks, and the description is the same one, byte for byte;
* the order of the columns in the table changes nothing that is asked.

Each fault this lane repaired has its own small case besides, red on release 0.1.0 for the reason its docstring gives,
and red again with the one line it names put back.

Every table is drawn by the standard library's `random` from a seed at run time; nothing is committed.
"""

from __future__ import annotations

import csv
import json
import pathlib
import random
import re
from collections.abc import Callable

import pytest

import careful_person
from synthtwin import asking, cli, parsing, results, taxonomy

PEOPLE = 1100
ROWS = 3300
# The same table is described more than once in a test, on one computer: said never shared, as synthtwin asks.
NEVER_SHARED = "--replace-description"


@pytest.fixture(autouse=True)
def _as_the_installed_command_asks(monkeypatch: pytest.MonkeyPatch) -> None:
    """`profile` puts its questions in the one round, as the installed command does (the suite turns it off elsewhere), and the row floor, 20,000 as shipped, is the invented tables' size, so a stay is read as in a table the command describes."""
    monkeypatch.setattr(cli, "_PROFILE_ONE_ROUND", True)
    monkeypatch.setattr(parsing, "TABLE_ROW_FLOOR", ROWS)


# -- the family's tables ----------------------------------------------------------------------------------------------


def _patient_number(form: str, at: int) -> str:
    area, count = 11 + at * 7 % 83, 10000 + at * 137 % 89989
    return {"dash": f"{area:03d}-{count}", "slash": f"{area:03d}/{count}", "letter": f"P{100000 + at * 37}",
            "six": f"{100000 + at * 37}"}[form]


def _stay_number(form: str, at: int, stay: int) -> str:
    count = at * 4 + stay
    wide = 700000 + (at * 40 + stay) * 53
    return {
        "letter": f"E{wide}",
        "hex": f"{random.Random(wide).getrandbits(64) | (10 << 60):016x}",
        "figures": f"{wide * 11}",
        "five": f"{31000 + count * 6}",
        "ten": f"{1500000000 + count * 97}",
        "dash": f"{wide // 1000}-{wide % 1000:03d}-{stay}",
        "before": f"2019/{count + 10000}",
        "word": f"Visit {count + 100}",
        "after": f"{count + 10000}A",
        "padded": f"{count + 17:08d}",
    }[form]


_COMMON = {
    "strength": ("5", "10", "20", "25", "40", "100", "400/5", "1.5/0.5", "250", "500"),
    "pressure": ("120/80", "110/70", "130/85", "140/90", "125/75", "118/76", "135/88", "150/95"),
    "titre": ("1:10", "1:20", "1:40", "1:80", "1:160", "1:320", "1:640"),
    "range": ("0-4", "5-9", "10-19", "20-49", "50-99", "100-499"),
    "plain": ("5", "10", "20", "25", "40", "100", "250"),
}
# ...one value of each that reads as a date: a count of days, or a day written out.
_DATED = {"strength": "50000", "plain": "50000", "pressure": "1/2/2020", "titre": "1:15:30", "range": "2020-01-05"}
# ...and what each is, for the person who knows the table.
_IS = {"strength": "amount", "plain": "amount", "pressure": "joined", "titre": "code", "range": "code"}


def _few(value: str, at: int) -> str:
    """A value of the column only a few patients hold."""
    return {
        "strength": f"{at + 3}/{at % 4 + 1}" if at % 2 else f"{at + 3}.125",
        "plain": f"{at + 3}.125",
        "pressure": f"{151 + at}/{61 + at}",
        "titre": f"1:{640 + 7 * (at + 1)}",
        "range": f"{500 + at}-{700 + 3 * at}",
    }[value]


def _table(
    folder: pathlib.Path, patient: str = "letter", stay: str = "letter", value: str = "plain", dated: bool = False,
    rare: str = "", days: bool = False, first: str = "patient", whose: str = "chart_no", dated_stay: str = "", busy: bool = True,
) -> "tuple[pathlib.Path, dict[str, str]]":
    """One table of the family, and what each of its columns is (`careful_person.WORDS`). ``rare``: `rows`, twenty-five values few rows hold; `patients`, one that seven patients hold on some twenty rows, enough to be shown; `both`. ``whose``: the name of the patient's column, `whose` one that says nothing of a number. ``busy``: some patients come often, a few of their stays standing on eleven rows and more; else each patient has three rows."""
    draw = random.Random("ask-7")
    # ...one stay or two a patient, so that a stay stands on two rows and more on average, as a column asked "is this
    # the patient?" does.
    persons = [(_patient_number(patient, at), draw.randint(24, 80), draw.choice("AB"), draw.randint(1, 2))
               for at in range(PEOPLE)]
    written: "list[dict[str, str]]" = []
    for row in range(ROWS):
        at = int(PEOPLE * draw.random() ** 1.5) if busy and row >= PEOPLE else row % PEOPLE
        number, age, arm, stays = persons[at]
        amount = draw.choices(_COMMON[value], weights=range(len(_COMMON[value]), 0, -1))[0]
        written += [{
            "chart_no": number,
            "visit_no": _stay_number(stay, at, draw.randrange(stays)) if stay else "",
            "age": f"{age}",
            "arm": arm,
            "medicine": draw.choice(("alpha", "beta", "gamma", "delta")),
            "amount": _DATED[value] if dated and draw.random() < 0.02 else amount,
            "seen": f"{43500 + draw.randrange(900)}",
        }]
    if rare in ("rows", "both"):
        for at in range(25):
            for _patient in range(draw.randint(2, 6)):
                written[draw.randrange(ROWS)]["amount"] = _few(value, at)
    if rare in ("patients", "both"):
        seven = [person[0] for person in persons[500:507]]
        for one in written:
            if one["chart_no"] in seven:
                one["amount"] = _few(value, 25)
    if dated_stay:
        # ...one stay of one patient numbered as a date is written, on every one of its rows.
        old = written[5]["visit_no"]
        for one in written:
            one["visit_no"] = dated_stay if one["visit_no"] == old else one["visit_no"]
    names = ["chart_no", "visit_no", "age", "arm", "medicine", "amount", "seen"]
    if first == "stay":
        names = ["visit_no", "chart_no"] + names[2:]
    elif first == "last":
        names = names[2:] + ["chart_no", "visit_no"]
    names = [name for name in names if (name != "seen" or days) and (name != "visit_no" or stay)]
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "table.csv"
    called = {name: whose if name == "chart_no" else name for name in names}
    with open(path, "w", encoding="utf-8", newline="") as handle:
        out = csv.writer(handle, lineterminator="\n")
        out.writerow([called[name] for name in names])
        out.writerows([[one[name] for name in names] for one in written])
    truth = {"chart_no": "patient", "visit_no": "stay", "age": "age", "arm": "code", "medicine": "code",
             "amount": _IS[value], "seen": "excel-1900"}
    return path, {called[name]: truth[name] for name in names}


def _with_column(table: pathlib.Path, name: str, value: "Callable[[int, list[str]], str]", instead: str = "") -> None:
    """The table with the column ``name`` after its last, or in the place of the column ``instead``: ``value`` of a row's patient, numbered in the order the table meets them, and of the row."""
    rows = [line.split(",") for line in table.read_text(encoding="utf-8").splitlines()]
    patients = rows[0].index("chart_no" if "chart_no" in rows[0] else "whose")
    met: "dict[str, int]" = {}
    for row in rows[1:]:
        met.setdefault(row[patients], len(met))
    put = [name] + [value(met[row[patients]], row) for row in rows[1:]]
    place = rows[0].index(instead) if instead else len(rows[0])
    lines = [rows[at][:place] + [put[at]] + rows[at][place + 1 :] for at in range(len(rows))]
    table.write_text("".join(",".join(line) + "\n" for line in lines), encoding="utf-8", newline="\n")


# -- the person at the keyboard, and through the file -----------------------------------------------------------------


def _at_the_keyboard(
    table: pathlib.Path, truth: "dict[str, str]", *options: str
) -> "tuple[careful_person.Careful, dict[str, object], dict[str, object]]":
    """`synthtwin profile` answered at the keyboard: the person, the description and the questions file."""
    person = careful_person.Careful(truth)
    screen: "list[tuple[str, str]]" = []
    result = cli.run(
        ["profile", f"{table}", NEVER_SHARED, *options], screen=screen, ask=person, questions_need_a_person=True
    )
    assert result.verdict == results.NO_MISS, "".join(text for _stream, text in screen)[-3000:]
    return person, _document(table), _questions(table)


def _document(table: pathlib.Path) -> "dict[str, object]":
    found = json.loads((table.parent / "table-profile.json").read_text(encoding="utf-8"))
    assert isinstance(found, dict)
    return found


def _questions(table: pathlib.Path) -> "dict[str, object]":
    found = json.loads((table.parent / "table-questions.json").read_text(encoding="utf-8"))
    assert isinstance(found, dict)
    return found


def _roles(document: "dict[str, object]") -> "dict[str, str]":
    columns = document["columns"]
    assert isinstance(columns, list)
    return {f"{block['name']}": f"{block['role']}" for block in columns}


def _unanswered(document: "dict[str, object]") -> "list[str]":
    """The columns the description holds because a question about them stands unanswered."""
    columns = document["columns"]
    assert isinstance(columns, list)
    words = f"{taxonomy.note(taxonomy.EVIDENCE_UNANSWERED_IDENTITY)}"
    return [f"{block['name']}" for block in columns if block["detection_evidence"] == words]


def _last_page_lists(page: str) -> "tuple[list[str], list[str]]":
    """The columns the last page says are hidden, and those it says are released by an answer."""
    # ...the hidden ones each on a line of its own, down to the next line of the page.
    hidden_part = re.split(r"\n {2}(?=\S)", page[page.index("  hidden, ") + 2 :])[0]
    hidden = [line.split(" (")[0].strip() for line in hidden_part.split("\n") if re.match(r"^ {6}\S", line)]
    released: "list[str]" = []
    for part in re.findall(r"released by your answers, [^:]*:((?:[^\n]*\n)(?: {6,}[^\n]*\n)*)", page):
        released += [name.strip() for name in " ".join(part.split()).split(",") if name.strip()]
    return hidden, released


def _nothing_left_over(
    person: careful_person.Careful, document: "dict[str, object]", questions: "dict[str, object]"
) -> None:
    """After the last screen: no column unanswered, no question open, and the last page true of the description."""
    assert _unanswered(document) == []
    assert person.heads[-1] == careful_person.LAST_PAGE, person.heads
    open_now = [entry for entry in careful_person.entries(questions) if not entry["your_answer"]]
    assert open_now == [], [entry.get("column", entry.get("question")) for entry in open_now]
    roles = _roles(document)
    hidden, released = _last_page_lists(person.last_page)
    assert sorted(hidden) == sorted(name for name in roles if roles[name] == taxonomy.ROLE_IDENTIFIER), person.last_page
    for name in released:
        assert roles[name] != taxonomy.ROLE_IDENTIFIER, f"{name} is said released, and the description hides it"


def _the_same_columns_asked_about(one: "set[tuple[str, str]]", other: "set[tuple[str, str]]") -> None:
    """A question put in one of two ways alone is about a column the other way asked the other question of."""
    beside = {
        careful_person.READING: careful_person.POINTS_TO_A_PATIENT, careful_person.POINTS_TO_A_PATIENT: careful_person.READING
    }
    for name, what in one ^ other:
        there = other if (name, what) in one else one
        assert what in beside and (name, beside[what]) in there, (name, what, sorted(one), sorted(other))


# -- the family -------------------------------------------------------------------------------------------------------

# Every form of patient number beside every form of value, in a column whose name says a number or says nothing; the
# stay's form, a value that reads as a date, values few patients hold, a column of day counts and the order of the
# columns dealt so that each two of them meet.
FAMILY = (
    ("dash", "letter", "strength", True, "rows", False, "patient", "chart_no"),
    ("dash", "hex", "pressure", False, "patients", False, "stay", "whose"),
    ("dash", "figures", "titre", True, "", True, "last", "whose"),
    ("dash", "five", "range", False, "", False, "patient", "chart_no"),
    ("slash", "ten", "strength", False, "", False, "stay", "whose"),
    ("slash", "dash", "pressure", True, "both", False, "patient", "chart_no"),
    ("slash", "letter", "titre", False, "rows", False, "last", "chart_no"),
    ("slash", "hex", "range", True, "rows", True, "patient", "whose"),
    ("letter", "figures", "strength", True, "patients", False, "stay", "chart_no"),
    ("letter", "five", "pressure", True, "rows", True, "last", "whose"),
    ("letter", "ten", "titre", True, "both", False, "patient", "chart_no"),
    ("letter", "dash", "range", True, "patients", False, "stay", "whose"),
    ("six", "letter", "strength", True, "both", False, "patient", "whose"),
    ("six", "figures", "pressure", True, "patients", True, "last", "chart_no"),
)


@pytest.mark.parametrize("patient,stay,value,dated,rare,days,first,whose", FAMILY)
def test_every_question_is_put_and_answered_the_same_way_by_the_screen_and_by_the_file(
    tmp_path: pathlib.Path, patient: str, stay: str, value: str, dated: bool, rare: str, days: bool, first: str, whose: str
) -> None:
    """One table of the family, answered at the keyboard and through the questions file by the person who knows it.

    THE SAME QUESTIONS EITHER WAY: who the rows are about, and of the same columns how each is read or whether a value of
    it may point to a patient. One of those two is asked of a column in one way alone only where the other way asked the
    other of it: the keyboard's first prompt names the patient before the lists are made, the file asks both at once.
    """
    table, truth = _table(tmp_path / "keyboard", patient, stay, value, dated, rare, days, first, whose)
    person, document, questions = _at_the_keyboard(table, truth)
    _nothing_left_over(person, document, questions)

    again, _truth = _table(tmp_path / "file", patient, stay, value, dated, rare, days, first, whose)
    _result, asked, _turns = careful_person.through_the_file(
        ["profile", f"{again}", NEVER_SHARED], again.parent / "table-questions.json", truth, tmp_path
    )
    _the_same_columns_asked_about(person.asked, asked)
    assert _document(again)["columns"] == document["columns"]


@pytest.mark.parametrize("patient,stay,value,dated,rare,days,first,whose", (FAMILY[0], FAMILY[5], FAMILY[8], FAMILY[9]))
def test_somebody_in_a_hurry_leaves_no_question_open_and_reads_a_true_last_page(
    tmp_path: pathlib.Path, patient: str, stay: str, value: str, dated: bool, rare: str, days: bool, first: str, whose: str
) -> None:
    """The first answer typed at every prompt: every question of the file is answered, a column held for a question is one that answer hid, at the list of ID numbers or of what may name a person, no question comes after the last page, and that page is true of the description.

    In the second table the dates of a column of blood pressures are left blank, and it is then read as codes: the
    question about its dates came once more after the last page. DELIBERATE BREAK:
    `cli._answered_under_another_role` answering False.
    """
    table, truth = _table(tmp_path, patient, stay, value, dated, rare, days, first, whose)
    person = careful_person.Hasty(truth)
    screen: "list[tuple[str, str]]" = []
    result = cli.run(["profile", f"{table}"], screen=screen, ask=person, questions_need_a_person=True)
    assert result.verdict == results.NO_MISS, "".join(text for _stream, text in screen)[-3000:]
    document, questions = _document(table), _questions(table)
    assert [entry for entry in careful_person.entries(questions) if not entry["your_answer"]] == [], person.heads
    roles = _roles(document)
    hidden, released = _last_page_lists(person.last_page)
    assert sorted(hidden) == sorted(name for name in roles if roles[name] == taxonomy.ROLE_IDENTIFIER), person.last_page
    assert not [name for name in released if roles[name] == taxonomy.ROLE_IDENTIFIER], person.last_page
    hid = person.on_the_list_of_ids | {name for name, what in person.asked if what == careful_person.POINTS_TO_A_PATIENT}
    assert set(_unanswered(document)) <= hid, (_unanswered(document), person.heads)
    assert person.heads[-1] == careful_person.LAST_PAGE, person.heads


@pytest.mark.parametrize("dates_first,dates_then", (("1", "amount"), ("amount", "1")))
def test_a_list_answered_again_from_the_last_page_leaves_the_column_as_if_answered_so_at_first(
    tmp_path: pathlib.Path, dates_first: str, dates_then: str
) -> None:
    """The dates of a column of tablet amounts left blank and then released, or released and then left blank, from the last page: the questions that follow are those the later answer raises, and the column is described as where that answer came first."""
    table, truth = _table(tmp_path / "again", "letter", "", "strength", dated=True)
    person = careful_person.SecondThoughts(truth, "NUMBERS THAT MAY BE DATES", dates_first)
    person.truth = truth if dates_then == "amount" else {**truth, "amount": "excel-1900"}
    screen: "list[tuple[str, str]]" = []
    result = cli.run(["profile", f"{table}"], screen=screen, ask=person, questions_need_a_person=True)
    said = "".join(text for _stream, text in screen)
    assert result.verdict == results.NO_MISS and person.asked_again, said[-3000:]
    document = _document(table)
    _nothing_left_over(person, document, _questions(table))
    amount = _block(document, "amount")
    assert (amount["n_missing"] == 0) == (dates_then == "amount"), (amount["role"], amount["n_missing"], person.heads)

    straight, _truth = _table(tmp_path / "straight", "letter", "", "strength", dated=True)
    once = careful_person.Careful(person.truth)
    result = cli.run(["profile", f"{straight}", NEVER_SHARED], screen=[], ask=once, questions_need_a_person=True)
    assert result.verdict == results.NO_MISS
    assert _document(straight)["columns"] == document["columns"]


# -- the order of the columns, and the patient or the stay named on the command ---------------------------------------


@pytest.mark.parametrize("patient,stay", (("slash", "letter"), ("letter", "hex"), ("dash", "five"), ("letter", "figures")))
def test_the_order_of_the_columns_changes_nothing_that_is_asked(tmp_path: pathlib.Path, patient: str, stay: str) -> None:
    """One table with its patient first, its stay first, and both last: the same questions are put, the stay is kept as the patient's and each column is described the same."""
    seen: "list[tuple[set[tuple[str, str]], dict[str, object]]]" = []
    for first in ("patient", "stay", "last"):
        table, truth = _table(tmp_path / first, patient, stay, "strength", True, "", False, first)
        person, document, questions = _at_the_keyboard(table, truth)
        _nothing_left_over(person, document, questions)
        assert _said_of_the_rows(questions) == {"person": ["chart_no"], "record": ["visit_no"]}, (first, person.heads)
        assert ("visit_no", careful_person.READING) in person.asked, (first, person.heads)
        blocks = document["columns"]
        assert isinstance(blocks, list)
        seen += [(person.asked, {f"{block['name']}": {**block, "position": 0} for block in blocks})]
    assert seen[1] == seen[0]
    assert seen[2] == seen[0]


@pytest.mark.parametrize("stay", ("letter", "hex", "dash", "five", "ten", "figures", "before", "word", "after", "padded"))
def test_a_stay_inside_the_patient_named_on_the_command_is_asked_about(tmp_path: pathlib.Path, stay: str) -> None:
    """`--person` on the command: a repeating ID number whose every value stands on one patient's rows is put a question that offers the stay, however its numbers are written and wherever it stands, at the keyboard and in the questions file. `--stay` says it without a question, and describes the same columns."""
    options = ("--person", "chart_no")
    first = "stay" if stay in ("hex", "five", "figures", "word", "padded") else "patient"
    # ...hexadecimal numbers none of which stands on eleven rows are read as text, the other forms as a list of labels.
    busy = stay != "hex"
    table, truth = _table(tmp_path / "keyboard", "letter", stay, first=first, busy=busy)
    person, document, questions = _at_the_keyboard(table, truth, *options)
    _nothing_left_over(person, document, questions)
    assert ("visit_no", careful_person.READING) in person.asked, person.heads
    assert _said_of_the_rows(questions) == {"person": ["chart_no"], "record": ["visit_no"]}

    again, _truth = _table(tmp_path / "file", "letter", stay, first=first, busy=busy)
    _result, asked, _turns = careful_person.through_the_file(
        ["profile", f"{again}", NEVER_SHARED, *options], again.parent / "table-questions.json", truth, tmp_path
    )
    _the_same_columns_asked_about(person.asked, asked)
    assert _said_of_the_rows(_questions(again)) == _said_of_the_rows(questions)
    assert _document(again)["columns"] == document["columns"]

    named, _truth = _table(tmp_path / "named", "letter", stay, first=first, busy=busy)
    sure, told, kept = _at_the_keyboard(named, truth, *options, "--stay", "visit_no")
    assert not [name for name, _what in sure.asked if name in ("chart_no", "visit_no")], sure.heads
    assert _said_of_the_rows(kept) == _said_of_the_rows(questions)
    assert told["columns"] == document["columns"]


def _said_of_the_rows(questions: "dict[str, object]") -> object:
    """Which columns the questions file keeps as the patient's and as the patient's stays, for the next run."""
    kept = questions["between_columns"]
    assert isinstance(kept, dict)
    return kept["columns_said"]


# -- each fault on its own: red on release 0.1.0 for the reason its docstring gives ------------------------------------


def _block(document: "dict[str, object]", name: str) -> "dict[str, object]":
    columns = document["columns"]
    assert isinstance(columns, list)
    return next(block for block in columns if block["name"] == name)


@pytest.mark.parametrize("numbers", ("a stay", "a batch"))
def test_an_id_number_is_not_asked_about_as_a_date_and_none_of_its_numbers_is_left_blank(
    tmp_path: pathlib.Path, numbers: str
) -> None:
    """E0. One number of a column of hexadecimal ID numbers is `12dec3a20190304b`, which reads as a date among others that do not: the number of a stay, first in the table, or of a batch three patients share, the patient named on the command. Every number of the column is made up, so it is not on the list of values that may be dates, and none of its cells is blank.

    On 0.1.0 the list named the column, and its careful answer left those rows blank in the twin: a join by the number
    lost them. DELIBERATE BREAK, red for the batch, which no question is put about: `cli._made_up_whole_in` answering
    False.
    """
    options: "tuple[str, ...]" = ()
    if numbers == "a stay":
        table, truth = _table(tmp_path, "letter", "hex", first="stay", dated_stay="12dec3a20190304b")
    else:
        table, truth = _table(tmp_path, "letter", "letter")
        _with_column(
            table, "visit_no", lambda at, _row: _stay_number("hex", at // 3, 0) if at // 3 != 7 else "12dec3a20190304b",
            "visit_no",
        )
        truth, options = {**truth, "visit_no": "id"}, ("--person", "chart_no")
    person, document, questions = _at_the_keyboard(table, truth, *options)
    assert ("visit_no", careful_person.POINTS_TO_A_PATIENT) not in person.asked, person.heads
    column = _block(document, "visit_no")
    assert (column["role"], column["n_missing"], column["n_present"]) == (taxonomy.ROLE_IDENTIFIER, 0, ROWS)
    _nothing_left_over(person, document, questions)


def test_who_each_row_is_about_is_asked_wherever_nobody_is_named(tmp_path: pathlib.Path) -> None:
    """E0b. A patient number with a dash (`011-10000`) in a column whose name says nothing of it, hidden at the list of ID numbers, beside a stay number of seven or eight figures: WHO IS EACH ROW ABOUT? is put, and the patient named there is taken.

    On 0.1.0 the question never came, nobody was the patient, and columns were hidden for it. DELIBERATE BREAK:
    `person_waits` left out of `cli._chained_description`.
    """
    table, truth = _table(tmp_path, "dash", "figures", whose="whose")
    person, document, questions = _at_the_keyboard(table, truth)
    assert (careful_person.WHO, "whose") in person.asked, person.heads
    assert _said_of_the_rows(questions) == {"person": ["whose"], "record": ["visit_no"]}
    _nothing_left_over(person, document, questions)


def test_who_each_row_is_about_is_asked_of_a_table_of_few_columns(tmp_path: pathlib.Path) -> None:
    """E0b, in a table of three columns. The report number (six figures) is hidden at the list of ID numbers and repeats; read as a possible patient it hides `part`, which holds one name seven reports share on some twenty rows. WHO IS EACH ROW ABOUT? is put, and frees it.

    On 0.1.0 the question was left out, as one column alone has no chain with another whatever the answer.
    DELIBERATE BREAK: `hidden_keys` in `cli._chained_description` empty.
    """
    table, truth = _table(tmp_path, "six", "", "strength", rare="patients")
    rows = [line.split(",") for line in table.read_text(encoding="utf-8").splitlines()]
    number, arm, medicine, amount = (rows[0].index(name) for name in ("chart_no", "arm", "medicine", "amount"))
    few = _few("strength", 25)
    lines = [["chart_no", "arm", "part"]] + [
        [row[number], row[arm], "epsilon" if row[amount] == few else row[medicine]] for row in rows[1:]
    ]
    table.write_text("".join(",".join(line) + "\n" for line in lines), encoding="utf-8", newline="\n")
    person, document, questions = _at_the_keyboard(table, {"chart_no": "patient", "arm": "code", "part": "code"})
    assert (careful_person.WHO, "chart_no") in person.asked, person.heads
    _nothing_left_over(person, document, questions)
    assert _roles(document)["part"] != taxonomy.ROLE_IDENTIFIER, _roles(document)


def test_a_column_released_from_the_dates_is_asked_what_its_numbers_are(tmp_path: pathlib.Path) -> None:
    """E0d and E0i (b). A column of tablet amounts, 2 in 100 of them 50000, which reads as a day: released at the list of dates, it is asked whether it holds measurements or codes before the last screen, and is described with every value.

    On 0.1.0 that second question stood open in the questions file, and no screen put it. ONE LIST OF THE NUMBER
    COLUMNS, not two: that of `tablets`, which nothing holds back, waits for the releases. DELIBERATE BREAKS:
    `cli._raised_by_the_answers` answering nothing; the wait of the list left out of `cli._the_one_round`.
    """
    table, truth = _table(tmp_path, "letter", "", "strength", dated=True, rare="rows")
    draw = random.Random("ask-tablets")
    _with_column(table, "tablets", lambda _at, _row: f"{draw.choice((14, 28, 30, 56, 60, 84, 90, 112, 120))}")
    truth["tablets"] = "amount"
    person, document, questions = _at_the_keyboard(table, truth)
    assert {("amount", careful_person.POINTS_TO_A_PATIENT), ("amount", careful_person.READING)} <= person.asked
    assert len([head for head in person.heads if "MEASUREMENTS OR CODES" in head]) == 1, person.heads
    _nothing_left_over(person, document, questions)
    amount = _block(document, "amount")
    assert amount["role"] != taxonomy.ROLE_IDENTIFIER and amount["n_missing"] == 0


# A result under what the method measures, written as its limit, or a whole number, as laboratories and bills write them:
# the column's name, the limit, the numbers, one few rows of which lie past, and what is asked of the column first.
_LIMITED: "dict[str, tuple[str, str, Callable[[random.Random], int], int, tuple[str, ...]]]" = {
    # ...most of them small, a few from 100 to 190: read as ages, some past 89
    "ages": ("result", "<5", lambda draw: draw.randrange(100, 191) if draw.random() < 0.06 else draw.randrange(5, 60), 100,
             (careful_person.POINTS_TO_A_PATIENT,)),
    # ...in five figures: read as ZIP codes
    "places": ("copies", "<10000", lambda draw: draw.randrange(750, 1000) * 100, 90000, (careful_person.POINTS_TO_A_PATIENT,)),
    # ...and in four, under a name that says money, which is no ZIP code
    "money": ("cost", "<1000", lambda draw: draw.randrange(100, 300) * 10, 2500, ()),
}


def _with_limits(folder: pathlib.Path, read_as: str) -> "tuple[pathlib.Path, dict[str, str]]":
    name, limit, number, _high, _first = _LIMITED[read_as]
    table, truth = _table(folder, "letter", "")
    draw = random.Random("ask-limits")
    _with_column(table, name, lambda _at, _row: limit if draw.random() < 0.25 else f"{number(draw)}")
    return table, {**truth, name: "amount"}


@pytest.mark.parametrize("read_as", tuple(_LIMITED))
def test_numbers_beside_their_limit_are_asked_whether_they_are_amounts(tmp_path: pathlib.Path, read_as: str) -> None:
    """A result written `<5` or as a number, some past 89, is asked whether it holds ages (in five figures, places), and once that is answered `no`, before the last page, whether its numbers are amounts: at the keyboard and in the questions file alike. Answered `measurement`, the twin holds the high results at about their real share.

    On 0.1.0 the second question was never put, and a cost was put neither: the column stayed a list of labels, its
    high values, each on a few rows, were pooled, and the twin held none. DELIBERATE BREAKS in `asking.unit_questions`:
    `harbor_no` not read (ages, places); `zip_free` left out (money).
    """
    name, _limit, _number, high, first = _LIMITED[read_as]
    table, truth = _with_limits(tmp_path / "keyboard", read_as)
    person, document, questions = _at_the_keyboard(table, truth)
    assert {what for column, what in person.asked if column == name} == {*first, careful_person.READING}
    _nothing_left_over(person, document, questions)
    assert _block(document, name)["role"] == taxonomy.ROLE_AFFIXED

    again, _truth = _with_limits(tmp_path / "file", read_as)
    folder = again.parent / "table-synthtwin"
    _result, asked, _turns = careful_person.through_the_file(
        ["twin", f"{again}", "--seed", "1", NEVER_SHARED], folder / "table-questions.json", truth, tmp_path
    )
    assert {what for column, what in asked if column == name} == {*first, careful_person.READING}
    assert json.loads((folder / "table-profile.json").read_text(encoding="utf-8"))["columns"] == document["columns"]

    def high_ones(path: pathlib.Path) -> float:
        with open(path, encoding="utf-8", newline="") as handle:
            cells = [row[name] for row in csv.DictReader(handle)]
        return sum(1 for cell in cells if cell.isdigit() and int(cell) > high) / len(cells)

    real, made = high_ones(again), high_ones(folder / "table-twin.csv")
    assert real > 0.02 and abs(made - real) < real / 4, (real, made)


@pytest.mark.parametrize("answer", ("yes", "not sure", "weeks"))
def test_ages_are_not_asked_whether_they_are_amounts(tmp_path: pathlib.Path, answer: str) -> None:
    """The same column answered `yes`, `not sure` or with the unit of its ages is put no second question and stays as it was: no answer about amounts takes the place of the one about ages, and nothing it holds back is shown.

    DELIBERATE BREAK: every column put its amount question whatever its Safe Harbor question was answered.
    """
    table, truth = _with_limits(tmp_path, "ages")
    handed: "list[str]" = []
    put: "list[list[str]]" = []
    for turn in range(5):
        cli.run(["profile", f"{table}", NEVER_SHARED, *handed], screen=[], questions_need_a_person=True)
        document = _questions(table)
        blank = [entry for entry in careful_person.entries(document) if not entry["your_answer"]]
        for entry in blank:
            name = f"{entry['column']}"
            choices = entry["answers_you_can_give"]
            assert isinstance(choices, list)
            offered = [f"{one['answer']}" for one in choices]
            put += [offered] if name == "result" else []
            entry["your_answer"] = answer if name == "result" else careful_person.word_for(truth[name], offered, name)
        if not blank:
            break
        answered = tmp_path / f"answered-{turn}.json"
        answered.write_text(json.dumps(document), encoding="utf-8", newline="\n")
        handed = ["--answers", f"{answered}"]
    assert blank == [] and len(put) == 1 and "no" in put[0], put
    # ...labels with the ages over 89 in one group, or, answered `yes` where only the answer says ages, hidden whole.
    assert _block(_document(table), "result")["role"] in (taxonomy.ROLE_CATEGORICAL, taxonomy.ROLE_IDENTIFIER)


def test_an_answer_about_dates_answers_no_other_question_of_the_column(tmp_path: pathlib.Path) -> None:
    """E0d, its severe form. The patient's number is hidden at the list of ID numbers and named at WHO IS EACH ROW ABOUT?, and one tablet amount (`28/2`) stands on rows enough to be shown but with seven patients. The column, some of its amounts 50000, is released at the list of dates; whether a value few patients hold may name somebody is asked next, before the last screen, and the column is described with every value. The questions file holds that question blank, for the person to answer.

    On 0.1.0 it was put to nobody and the column was held whole, said released on the last page. DELIBERATE BREAK:
    `dates` empty in `asking.offered_key` -- the `no` about dates is shown beside the next question, which offers `no`
    too, so nobody is asked it, at the keyboard or in the file, and the column stands held for it.
    """
    table, truth = _table(tmp_path / "keyboard", "six", "", "strength", dated=True, rare="patients")
    person, document, questions = _at_the_keyboard(table, truth)
    listed = [head for head in person.heads if "MAY BE DATES" in head or "MAY NAME A PERSON" in head]
    assert len(listed) == 2 and "MAY BE DATES" in listed[0], person.heads
    _nothing_left_over(person, document, questions)
    amount = _block(document, "amount")
    assert amount["role"] != taxonomy.ROLE_IDENTIFIER and amount["n_missing"] == 0

    again, _truth = _table(tmp_path / "file", "six", "", "strength", dated=True, rare="patients")
    careful_person.through_the_file(
        ["profile", f"{again}", NEVER_SHARED], again.parent / "table-questions.json", truth, tmp_path
    )
    assert _unanswered(_document(again)) == [] and _document(again)["columns"] == document["columns"]


def test_an_answer_about_places_answers_no_question_about_dates(tmp_path: pathlib.Path) -> None:
    """A column of names of trees beside some numbers of five figures (`43977`), released where it is asked whether they are ZIP codes: whether they are dates is asked next, blank in the questions file, and answered so too every cell is described.

    On 0.1.0 the questions file showed the first `no` beside the second question, the run went to its end, and those
    cells were blank in the twin, nobody having been asked. DELIBERATE BREAK: `dates` empty in `asking.offered_key`.
    """
    draw = random.Random("ask-trees")
    trees = ("alder", "birch", "cedar", "elder", "hazel", "maple")
    described: "list[object]" = []
    for way in ("keyboard", "file"):
        table, truth = _table(tmp_path / way, "letter", "")
        rows = table.read_text(encoding="utf-8").splitlines()
        if not described:
            wood = [f"{draw.randrange(43500, 44400)}" if draw.random() < 0.03 else draw.choice(trees) for _row in rows]
        lines = [f"{rows[0]},wood"] + [f"{rows[at]},{wood[at]}" for at in range(1, len(rows))]
        table.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
        if way == "keyboard":
            person, document, questions = _at_the_keyboard(table, {**truth, "wood": "code"})
            _nothing_left_over(person, document, questions)
        else:
            careful_person.through_the_file(
                ["profile", f"{table}", NEVER_SHARED], table.parent / "table-questions.json", {**truth, "wood": "code"},
                tmp_path,
            )
        described += [_document(table)["columns"]]
        block = _block(_document(table), "wood")
        assert (block["role"], block["n_missing"]) == (taxonomy.ROLE_CATEGORICAL, 0), way
    assert described[0] == described[1]


def test_a_released_column_the_description_hides_is_said_hidden_on_the_last_page(tmp_path: pathlib.Path) -> None:
    """E0i (c). The numbers of 110 sites, of two figures or three, each the site of ten patients on some thirty rows, said to name nothing the rule protects: too few patients share any of them for one to be shown, so the last page lists the column as hidden and not as released.

    On 0.1.0 the page listed it as released. DELIBERATE BREAK: `settled` in `cli._the_last_screen` answering False.
    """
    table, truth = _table(tmp_path, "six", "")
    _with_column(table, "site", lambda at, _row: f"{at // 10 + (11 if at < PEOPLE // 2 else 646)}")
    person, document, questions = _at_the_keyboard(table, {**truth, "site": "code"})
    hidden, released = _last_page_lists(person.last_page)
    assert ("site", careful_person.POINTS_TO_A_PATIENT) in person.asked, person.heads
    assert _block(document, "site")["role"] == taxonomy.ROLE_IDENTIFIER
    assert "site" in hidden and "site" not in released, person.last_page
    _nothing_left_over(person, document, questions)


def test_dates_kept_as_day_numbers_are_called_dates_at_the_list_of_id_numbers(tmp_path: pathlib.Path) -> None:
    """E0n. A column of days counted from 1899 (`43500` to `44399`): the list says the years they run over and takes `excel-1900`, the column is described as dates, and it is not asked whether its five figures are ZIP codes.

    On 0.1.0 the list refused the word. DELIBERATE BREAKS: `cli._date_words_of` answering nothing;
    `taxonomy._a_said_day_count_stands` answering False (the ZIP question comes back).
    """
    table, truth = _table(tmp_path, "letter", "", days=True)
    person, document, questions = _at_the_keyboard(table, truth)
    _nothing_left_over(person, document, questions)
    assert ("seen", careful_person.READING) in person.asked
    assert ("seen", careful_person.POINTS_TO_A_PATIENT) not in person.asked, person.heads
    assert _block(document, "seen")["role"] == taxonomy.ROLE_DATETIME
    page = " ".join(person.last_page.split())
    assert "not asked whether its numbers are ZIP codes, as you said they are dates: seen (read as dates" in page, page
    # ...and said on the command, it is asked nothing at all, and described the same.
    again, _truth = _table(tmp_path / "said", "letter", "", days=True)
    sure, told, _kept = _at_the_keyboard(again, truth, "--date-count", "seen", "excel-1900")
    assert not [what for name, what in sure.asked if name == "seen"], sure.heads
    assert _block(told, "seen") == _block(document, "seen")


def test_a_key_hidden_before_the_patient_is_named_stays_hidden(tmp_path: pathlib.Path) -> None:
    """A column named as a key, of 30 different values many patients share, answered `hide` at the list of ID numbers while nobody is the patient yet: it is an ID number of the description once WHO IS EACH ROW ABOUT? names the patient, and none of its values is shown.

    The answer waited as an open question, and the description made with the patient named asks such a column nothing,
    so nothing held it. DELIBERATE BREAK: `cli._ids_the_round_declares` answering nothing.
    """
    table, truth = _table(tmp_path, "dash", "", whose="whose")
    draw = random.Random("ask-wards")
    _with_column(table, "ward_id", lambda _at, _row: f"W-{draw.randrange(30) + 101}")
    person, document, questions = _at_the_keyboard(table, {**truth, "ward_id": "id"})
    assert (careful_person.WHO, "whose") in person.asked, person.heads
    _nothing_left_over(person, document, questions)
    assert _block(document, "ward_id")["role"] == taxonomy.ROLE_IDENTIFIER, person.heads
    assert "W-1" not in (table.parent / "table-profile.json").read_text(encoding="utf-8")


@pytest.mark.parametrize("command", ("profile", "twin"))
def test_a_run_stopped_by_a_blank_answer_names_the_questions_file_handed_in(tmp_path: pathlib.Path, command: str) -> None:
    """A questions file of the person's own, handed in with one question left blank: nothing is written, and each command the screen ends with names that file, where the answers are.

    On 0.1.0 `profile` named the questions file of the output folder, which was not written, and `twin` the one of its
    folder, which holds none of the answers. DELIBERATE BREAK: `cli._a_file_of_their_own` answering False, and the
    file handed in left out of `cli._questions_need_a_person_said`.
    """
    table, truth = _table(tmp_path / "table", "letter", "")
    cli.run([command, f"{table}"], screen=[], questions_need_a_person=True)
    folder = table.parent if command == "profile" else table.parent / "table-synthtwin"
    written = json.loads((folder / "table-questions.json").read_text(encoding="utf-8"))
    blank = [entry for entry in careful_person.entries(written) if not entry["your_answer"]]
    assert len(blank) >= 2
    for entry in blank[1:]:
        choices = entry["answers_you_can_give"]
        assert isinstance(choices, list)
        offered = [f"{one['answer']}" for one in choices]
        entry["your_answer"] = (
            careful_person.word_for(truth[f"{entry['column']}"], offered, "the file") if "column" in entry else "chart_no"
        )
    handed = tmp_path / "answered-questions.json"
    handed.write_text(json.dumps(written), encoding="utf-8", newline="\n")
    other = tmp_path / "elsewhere"
    other.mkdir()
    screen: "list[tuple[str, str]]" = []
    result = cli.run(
        [command, f"{table}", "--answers", f"{handed}"]
        + (["--out-dir", f"{other}"] if command == "profile" else ["--replace"]),
        screen=screen, questions_need_a_person=True,
    )
    said = "".join(text for _stream, text in screen)
    assert result.verdict == results.REFUSED and "nothing was written" in said, said[-3000:]
    assert not list(other.iterdir())
    named = re.findall(r"--answers (\S*questions\.json)", said)
    assert named and set(named) == {f"{handed}"}, said[-3000:]
    assert all(pathlib.Path(name).exists() for name in re.findall(r"/\S*questions\.json", said)), said[-3000:]


@pytest.mark.parametrize("command", ("profile", "twin"))
def test_the_lines_of_a_text_file_alone_answer_every_question(tmp_path: pathlib.Path, command: str) -> None:
    """With nobody at the keyboard and one line of a text file more for each question: a column of steps walked in a day, some of which read as days, is asked about ages and then about dates, and a column of tablet amounts about dates and then about values few patients hold. `steps = no` written twice answers both, as the screen says, and the run goes on to its end, described as the questions file's answers describe it.

    With one line for every question of a column, the second `steps = no` said again the answer the file keeps, and the
    run ended in the same words for good. On 0.1.0 the first `no` was taken for the second question, put to nobody.
    DELIBERATE BREAK: `next_ones` empty in `contract._line_targets`.
    """
    def made(folder: pathlib.Path) -> "tuple[pathlib.Path, dict[str, str]]":
        table, truth = _table(folder, "letter", "", "strength", dated=True, rare="patients")
        draw = random.Random("ask-steps")
        _with_column(table, "steps", lambda _at, _row: f"{draw.randrange(1200, 21000) if draw.random() < 0.97 else 43977}")
        return table, {**truth, "steps": "amount"}

    table, truth = made(tmp_path / "lines")
    folder = table.parent if command == "profile" else table.parent / "table-synthtwin"
    result, lines, said = careful_person.through_a_text_file(
        [command, f"{table}"] + ([NEVER_SHARED] if command == "profile" else []), folder / "table-questions.json", truth,
        tmp_path,
    )
    assert result.verdict != results.REFUSED
    assert sorted(line for line in lines if lines.count(line) > 1) == ["amount = no"] * 2 + ["steps = no"] * 2, lines
    flat = " ".join(said.split())
    assert "write one line for each question:" in flat and "'steps = no' twice" in flat, said[-3000:]
    described = json.loads((folder / "table-profile.json").read_text(encoding="utf-8"))
    assert _unanswered(described) == []

    again, _truth = made(tmp_path / "file")
    careful_person.through_the_file(
        ["profile", f"{again}", NEVER_SHARED], again.parent / "table-questions.json", truth, tmp_path
    )
    assert _document(again)["columns"] == described["columns"]
    if command == "twin":
        assert (folder / "table-twin.csv").exists()


def test_a_run_stopped_by_a_text_file_asks_for_a_line_of_it(tmp_path: pathlib.Path) -> None:
    """Lines `column = answer` that leave a question open: nothing is written, and the screen ends with the command that names that text file, to which a line is added. It asks for no answer beside `your_answer` in it.

    DELIBERATE BREAK: `contract.answers_are_lines` answering False.
    """
    table, truth = _table(tmp_path, "letter", "")
    cli.run(["profile", f"{table}"], screen=[], questions_need_a_person=True)
    blank = [entry for entry in careful_person.entries(_questions(table)) if not entry["your_answer"]]
    lines: "list[str]" = []
    for entry in blank:
        if "column" not in entry or truth[f"{entry['column']}"] == "patient":
            continue
        choices = entry["answers_you_can_give"]
        assert isinstance(choices, list)
        name = f"{entry['column']}"
        offered = [f"{one['answer']}" for one in choices]
        lines += [f"{name} = {careful_person.word_for(truth[name], offered, name)}"]
    answers = tmp_path / "answers.txt"
    answers.write_text("".join(f"{line}\n" for line in lines), encoding="utf-8", newline="\n")
    screen: "list[tuple[str, str]]" = []
    result = cli.run(["profile", f"{table}", "--answers", f"{answers}"], screen=screen, questions_need_a_person=True)
    said = " ".join("".join(text for _stream, text in screen).split())
    assert lines and result.verdict == results.REFUSED and "nothing was written" in said, said[-3000:]
    assert re.search(rf"No line of {re.escape(f'{answers}')} answers [12] question\(s\) about your columns", said), said[-3000:]
    assert f"write a line 'column = answer' for each question in {answers} " in said, said[-3000:]
    assert re.findall(r"--answers (\S+)", said) == [f"{answers}"], said[-3000:]
    assert f"'your_answer' of each in {table.parent / 'table-questions.json'})" in said, said[-3000:]


# -- the patient, or a stay of the patient, never both (the outside review of version 0.1.1, item 3) -------------------


def _handed_back(
    table: pathlib.Path, truth: "dict[str, str]", who: str, lines: bool, *options: str, turns: int = 4
) -> "tuple[results.Result, str]":
    """`profile` with nobody at the keyboard: a first run without ``options``, every question it writes answered by ``truth`` and who each row is about by ``who``, in the questions file or as ``lines`` of a text file, and handed back beside ``options``; again while the answers raise questions, ``turns`` times at most. The last run and what it said."""
    questions, folder = table.parent / "table-questions.json", table.parent / "answers"
    folder.mkdir(exist_ok=True)
    answers, written = folder / ("answers.txt" if lines else "answered.json"), ""
    words = ["profile", f"{table}"]
    cli.run(words, screen=[], questions_need_a_person=True)
    for _turn in range(turns):
        document = json.loads(questions.read_text(encoding="utf-8"))
        for entry in careful_person.entries(document):
            if entry["your_answer"]:
                continue
            choices = entry["answers_you_can_give"]
            assert isinstance(choices, list)
            name = f"{entry['column']}" if "column" in entry else "rows_per_person"
            offered = [f"{one['answer']}" for one in choices]
            entry["your_answer"] = careful_person.word_for(truth[name], offered, name) if name in truth else who
            written += f"{name} = {entry['your_answer']}\n"
        answers.write_text(written if lines else json.dumps(document), encoding="utf-8", newline="\n")
        screen: "list[tuple[str, str]]" = []
        result = cli.run([*words, *options, "--answers", f"{answers}", "--replace"], screen=screen, questions_need_a_person=True)
        said = " ".join("".join(text for _stream, text in screen).split())
        if "MORE QUESTION(S) ABOUT YOUR COLUMNS" not in said:
            break
    return result, said


@pytest.mark.parametrize("lines", (False, True), ids=("questions file", "text file"))
@pytest.mark.parametrize(
    ("options", "visit", "chart", "who", "patient", "stay"),
    (
        (("--person", "chart_no", "--stay", "visit_no"), "patient", "patient", "chart_no", "the answer 'identifier' in ", "--stay visit_no"),
        (("--stay", "visit_no"), "stay", "stay", "visit_no", "the answer 'visit_no' to who each row is about, in ", "--stay visit_no"),
        (("--person", "visit_no"), "stay", "patient", "chart_no", "--person visit_no", "the answer 'record' in "),
        ((), "stay", "stay", "visit_no", "the answer 'visit_no' to who each row is about, in ", "the answer 'record' in the same file"),
    ),
    ids=("stay typed, patient answered", "stay typed, who the row is about", "patient typed, stay answered", "both in the file"),
)
def test_a_column_said_to_be_the_patient_and_a_stay_is_refused_in_one_sentence(
    tmp_path: pathlib.Path, options: "tuple[str, ...]", visit: str, chart: str, who: str, patient: str, stay: str, lines: bool
) -> None:
    """The stay's number stands before the patient's. Its question, just answered in the file, says it is the patient, and `--stay` on the command that it numbers a stay; or the two are said the other way round, or by two answers of one file. The first run handed both answers ends in one sentence that names the column and both answers, says what to change for each, and writes nothing.

    The check read what an earlier run had kept, missed the answer just written, and took both columns for the patient:
    the first in the table became the one whose rows the twin keeps together. DELIBERATE BREAK:
    `asking.patients_and_stays_said` answering `asking.columns_said`.
    """
    table, truth = _table(tmp_path, first="stay")
    # ...WHO IS EACH ROW ABOUT? stands in the file the first answers make: its answer is handed over one run later.
    turns = 1 if who == "chart_no" else 2
    result, said = _handed_back(table, {**truth, "visit_no": visit, "chart_no": chart}, who, lines, *options, turns=turns)
    path = table.parent / "answers" / ("answers.txt" if lines else "answered.json")
    assert result.verdict == results.UNUSABLE, said[-3000:]
    patient, stay = (f"{one}{path}" if one.endswith(" in ") else one for one in (patient, stay))
    assert (
        f"The column 'visit_no' is said to be two things: the patient each row is about ({patient}), and a stay, a visit or "
        f"an operation of that patient ({stay}). If it is the patient, " in said
    ), said[-3000:]
    assert said.endswith("Then run the command again. Nothing was written."), said[-3000:]
    assert not (table.parent / "table-profile.json").exists()


@pytest.mark.parametrize("lines", (False, True), ids=("questions file", "text file"))
def test_a_stay_typed_and_answered_so_is_said_twice_and_not_refused(tmp_path: pathlib.Path, lines: bool) -> None:
    """`--person chart_no --stay visit_no` beside a file that has just answered the same of both: one statement made twice. The table is described as the file alone describes it.

    It was refused as a disagreement, over an option nobody had typed (`--identifier visit_no`). DELIBERATE BREAK: the
    answer `record` set against `--stay` in `asking.typed_against_answered`.
    """
    table, truth = _table(tmp_path / "both", first="stay")
    result, said = _handed_back(table, truth, "chart_no", lines, "--person", "chart_no", "--stay", "visit_no")
    assert result.verdict == results.NO_MISS, said[-3000:]
    assert _said_of_the_rows(_questions(table)) == {"person": ["chart_no"], "record": ["visit_no"]}
    again, _truth = _table(tmp_path / "file", first="stay")
    result, said = _handed_back(again, truth, "chart_no", lines)
    assert result.verdict == results.NO_MISS, said[-3000:]
    assert _said_of_the_rows(_questions(again)) == _said_of_the_rows(_questions(table))
    assert _document(again)["columns"] == _document(table)["columns"]


class _NamesTheStay(careful_person.Careful):
    """The careful person who reads WHO IS EACH ROW ABOUT? in haste and types the stay's column first, then ``then``."""

    def __init__(self, truth: "dict[str, str]", then: str) -> None:
        super().__init__(truth)
        self.then = then
        self.asked_who: "list[str]" = []

    def __getitem__(self, place):  # type: ignore[no-untyped-def]
        typed = super().__getitem__(place)
        if careful_person.WHO not in self.heads[-1]:
            return typed
        session = cli._current()
        assert session is not None and isinstance(session.screen, list)
        self.asked_who += [" ".join("".join(text for _stream, text in session.screen[-2:]).split())]
        return "visit_no" if len(self.asked_who) == 1 else self.then


@pytest.mark.parametrize("then", ("chart_no", "visit_no"), ids=("the patient's column", "the same again"))
@pytest.mark.parametrize("typed", (False, True), ids=("answered", "typed"))
def test_a_stay_typed_as_who_the_rows_are_about_is_asked_once_more(tmp_path: pathlib.Path, typed: bool, then: str) -> None:
    """The stay's column typed at WHO IS EACH ROW ABOUT?, after `--stay` on the command or `stay` answered at its own question: the screen says both answers in one sentence and asks once more. The patient's column typed then is the patient; the same column typed again is, and no stay any more.

    After `--stay` the round went on to its last page and was refused there with every answer given; after an answer
    each visit became a patient without a word. DELIBERATE BREAKS: `cli._a_stay_by` answering ''; the answers of the
    round set against `--stay` in `cli._run_profile_body`.
    """
    table, truth = _table(tmp_path, "dash", first="stay")
    options = ("--stay", "visit_no") if typed else ()
    person = _NamesTheStay(truth, then)
    screen: "list[tuple[str, str]]" = []
    result = cli.run(["profile", f"{table}", NEVER_SHARED, *options], screen=screen, ask=person, questions_need_a_person=True)
    assert result.verdict == results.NO_MISS, "".join(text for _stream, text in screen)[-3000:]
    assert len(person.asked_who) == 2, person.heads
    said_by = "--stay visit_no" if typed else "your answer to its own question"
    assert (
        f"'visit_no' is said to be two things: a stay, a visit or an operation of the patient ({said_by}), and here the "
        "patient each row is about." in person.asked_who[1]
    ), person.asked_who[1]
    kept = _said_of_the_rows(_questions(table))
    assert kept == {"person": [then], "record": ["visit_no"] if then == "chart_no" else []}
    _nothing_left_over(person, _document(table), _questions(table))


def test_who_is_the_patient_is_read_by_what_each_answer_means() -> None:
    """`asking.typed_against_answered` on hand-made files. `identifier` is the patient at the question that asks who the person is, and an ID number, which a patient's number and a stay's both are, at the list of ID numbers; the answer just written stands over the one an earlier run kept; and an option is named as it was typed.

    DELIBERATE BREAK: `asking._says_the_patient` answering True.
    """
    def file(means: str, answer: str, person: "list[str]", record: "list[str]") -> "dict[str, object]":
        stay = asking.RECORD_ANSWER_MEANS if means == asking.PERSON_ANSWER_MEANS else asking.RECORD_STAY_MEANS
        return {
            "asked": [{"column": "visit", "read_as_now": "keep", "your_answer": answer, "answers_you_can_give": [
                {"answer": "keep", "means": "as it stands"}, {"answer": "identifier", "means": means},
                {"answer": "record", "means": stay},
            ]}],
            asking.BETWEEN_COLUMNS: {asking.COLUMNS_SAID: {"person": person, "record": record}},
        }

    def against(document: "dict[str, object]", option: str) -> "tuple[tuple[str, str, str], ...]":
        persons = ("visit",) if option == asking.TYPED_PERSON else ()
        stays = ("visit",) if option == asking.TYPED_STAY else ()
        return asking.typed_against_answered(document, (("visit", "identifier"),), persons, stays)

    patient, number = asking.PERSON_ANSWER_MEANS, "ID numbers"
    for option, answer, means, expected in (
        (asking.TYPED_STAY, "identifier", patient, "identifier"), (asking.TYPED_STAY, "identifier", number, ""),
        (asking.TYPED_STAY, "record", patient, ""), (asking.TYPED_STAY, "keep", patient, "keep"),
        (asking.TYPED_PERSON, "identifier", patient, ""), (asking.TYPED_PERSON, "identifier", number, ""),
        (asking.TYPED_PERSON, "record", number, "record"), (asking.TYPED_PERSON, "keep", number, "keep"),
    ):
        found = against(file(means, answer, [], []), option)
        assert found == ((("visit", option, expected),) if expected else ()), (option, answer, means)
        assert [asking.patient_and_a_stay(one) for one in found] == [expected != "keep"] * len(found)
    # ...kept by an earlier run, and answered again now.
    assert against(file(patient, "", ["visit"], []), asking.TYPED_STAY) == (("visit", asking.TYPED_STAY, "identifier"),)
    assert against(file(patient, "record", ["visit"], []), asking.TYPED_STAY) == ()
    assert against(file(patient, "identifier", [], ["visit"]), asking.TYPED_PERSON) == ()
