"""One question for all the medicines or tests whose numbers wait for a person (plan P4-D672, lane TYPED).

In a table with one column for the medicine or test and one for its number, a dose of 1,000 units or more is a whole
number of four or five figures, as a ZIP code is written: release 0.1.0 held such an item, asked nobody and made its
numbers up, and asked about a sodium result (figures of one length) in the questions file alone, never at the keyboard.
One question now, there and at the keyboard: are they all measurements? `yes`, or the exceptions by name.

...and the highest results of a test whose numbers pass ten thousand, left blank since they read as dates counted in
days, come back with the same answer.

HIPAA first, each held here: an item whose name says a ZIP code, a record number, an account or a phone stays held
whatever is answered; one whose numbers are each person's own, or may be dates counted in days, is not reached by the
`yes`; what is freed is described, part by part, as a whole column of such numbers answered `no` is, and nothing more.
Every table is invented, small, the owner's two floors lowered here alone.
"""

from __future__ import annotations

import csv
import io
import json
import pathlib
import random

import pytest

import keyboard
import test_key_block_questions as key_blocks
import test_q_flow_one_round as flow
from synthtwin import asking, cli, contract, errors, parsing, profile, reading, results, taxonomy

FLOOR = 11
VALUE = "amount"
KEY = "given"
# Amounts given and results: whole numbers of four or five figures, one of them of two sizes, one nearly all different, and one of three figures.
AMOUNTS = {"VIAL": (1000, 2000, 2000), "UNITS": (5000, 7500, 10000, 12500)}
MEASURED = ("COUNT", "MARKER", "SALT", "UNITS", "VIAL")
# ...MARKER described already but for its highest results, five figures as a count of days has.
HELD = ("COUNT", "SALT", "UNITS", "VIAL")
# Row labels that say a number given to a person, or a place.
NAMED = ("ACCOUNT NO", "HOME PLACE", "PATIENT URN", "PHONE EXT", "ZIP CODE")
# ...and four whose names say nothing: a number of each person's own, one a few people share as a ZIP code is, days
# counted from 1970, and numbers of four and five figures nearly all different, as a sample's number is.
AREA = "AREA"
BADGE = "BADGE"
LAST = "LAST SEEN"
SAMPLE = "TITER"
APART = (AREA, BADGE, LAST, SAMPLE)
YES = "MEDICINES OR TESTS"
LAST_SCREEN = "BEFORE ANYTHING IS WRITTEN"


def orders(people: int = 130, seed: int = 3) -> "tuple[list[str], list[list[str]]]":
    """An invented long table: a person, an age, what was given or measured, and its number."""
    draw = random.Random(f"orders-{seed}")
    rows: "list[list[str]]" = []
    for place in range(people):
        person = f"Q{7000 + 3 * place}"
        age = f"{draw.randint(20, 80)}"
        own = {"ACCOUNT NO": 20000 + 37 * place, "HOME PLACE": 52000 + place % 90, "PATIENT URN": 30000 + 11 * place,
               "PHONE EXT": 2000 + 13 * place, "ZIP CODE": 52201 + place % 60, BADGE: 61000 + 17 * place,
               AREA: 52301 + 7 * (place % 60)}
        for _visit in range(4):
            rows += [[person, age, "PULSE", f"{max(40, round(draw.gauss(78, 9)))}"]]
            rows += [[person, age, "SALT", f"{min(152, max(128, round(draw.gauss(140, 3))))}"]]
            rows += [[person, age, "COUNT", f"{max(20, round(draw.lognormvariate(9.0, 2.0)))}"]]
            rows += [[person, age, SAMPLE, f"{round(1100 * 85 ** draw.random())}"]]
            rows += [[person, age, "MARKER", f"{round(draw.lognormvariate(6.9, 1.4))}"]]
            for name in AMOUNTS:
                rows += [[person, age, name, f"{draw.choice(AMOUNTS[name])}"]]
            rows += [[person, age, LAST, f"{19000 + draw.randrange(1500)}"]]
        rows += [[person, age, name, f"{own[name]}"] for name in own for _twice in range(2)]
    return ["person_id", "age", KEY, VALUE], rows


# ...and phones among the results of a smaller table: one of three figures and one of seven, each a patient's or two's,
# and one of three that many patients share. No ZIP code is so wide, so what holds them is their one length alone.
CALLS = ("FAX", "PHONE EXT", "WARD PHONE")


def calls(people: int = 143) -> "tuple[list[str], list[list[str]]]":
    """An invented long table: a person, what was written down, and its number."""
    draw = random.Random("calls")
    rows: "list[list[str]]" = []
    for place in range(people):
        person = f"Q{7000 + 3 * place}"
        own = {"FAX": 5550000 + 13 * place, "PHONE EXT": 100 + 11 * (place % 80), "WARD PHONE": 201 + 7 * (place % 11)}
        for _visit in range(2):
            rows += [[person, name, f"{own[name]}"] for name in CALLS]
            rows += [[person, "PULSE", f"{max(40, round(draw.gauss(78, 9)))}"]]
            rows += [[person, "SALT", f"{min(152, max(128, round(draw.gauss(140, 3))))}"]]
            rows += [[person, "RATE", f"{draw.uniform(0.1, 2.5):.2f}"]]
    return ["person_id", KEY, VALUE], rows


def _written(folder: pathlib.Path, header: "list[str]", rows: "list[list[str]]", name: str = "orders.csv") -> pathlib.Path:
    folder.mkdir(parents=True, exist_ok=True)
    text = io.StringIO()
    writer = csv.writer(text, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    path = folder / name
    path.write_text(text.getvalue(), encoding="utf-8", newline="\n")
    return path


@pytest.fixture(scope="module")
def table(tmp_path_factory: pytest.TempPathFactory) -> reading.Table:
    return reading.read_table(str(_written(tmp_path_factory.mktemp("orders"), *orders())), small_cell_floor=FLOOR)


def _described(
    table: reading.Table, answered: "tuple[tuple[str, str, str], ...]" = (), **more: object
) -> "tuple[dict[str, dict[str, object]], list[asking.MeasurementAsked], dict[str, object]]":
    """The table described as the command describes it, with each item's own answer: the items' descriptions by name,
    the items asked about, and the whole description."""
    asked: "list[asking.MeasurementAsked]" = []
    document = profile.build_document(
        table, taxonomy.Settings(small_cell_floor=FLOOR), ["person_id"], subjects=["person_id"], top_code=True,
        harbor_year=taxonomy.SAFE_HARBOR_REFERENCE_YEAR, keyed_kept=[], keyed_answered=answered, keyed_asked=asked,
        **more,  # type: ignore[arg-type]
    )
    column = next(block for block in document["columns"] if block["name"] == VALUE)  # type: ignore[union-attr, index]
    blocks = {f"{entry['block']['name']}": entry["block"] for entry in column["by_key"]["key_blocks"]}  # type: ignore[index]
    return blocks, asked, document


def _held(block: "dict[str, object]") -> bool:
    return block["role"] == taxonomy.ROLE_IDENTIFIER


def _measured(names: "tuple[str, ...]") -> "tuple[tuple[str, str, str], ...]":
    return tuple((VALUE, name, asking.ANSWER_MEASUREMENT) for name in names)


@pytest.fixture(scope="module")
def open_table(table: reading.Table) -> "tuple[dict[str, dict[str, object]], list[asking.MeasurementAsked], dict[str, object]]":
    return _described(table)


# -- which items are asked about ---------------------------------------------------------------------------------


def test_every_dose_and_result_that_waits_is_in_the_one_question(open_table) -> None:  # type: ignore[no-untyped-def]
    """The amounts given, the count nearly all different and the salt result are held, asked about, and answered by one `yes`, and so is the marker, described but for its results of five figures; the pulse is described and not asked. RED on 0.1.0: the amounts, the count and the marker asked nothing. MUTANTS: the width of the numbers, or the counts of days, not added to what a block saw (`seen` in `profile._key_block`)."""
    blocks, asked, _document = open_table
    by = {one.measurement: one for one in asked}
    assert [name for name in MEASURED if name not in by] == []
    assert sorted(name for name in by if asking.freed_by_the_yes(by[name])) == list(MEASURED)
    assert [name for name in MEASURED if _held(blocks[name])] == list(HELD) == [n for n in MEASURED if by[n].held]
    assert not _held(blocks["PULSE"]) and "PULSE" not in by
    assert int(f"{blocks['MARKER']['n_missing']}") > 0


def test_an_item_of_numbers_each_one_persons_or_dates_is_not_reached_by_the_yes(open_table) -> None:  # type: ignore[no-untyped-def]
    """A badge number, a number a few people share that never changes for one of them, as a ZIP code, the days counted from 1970 and the numbers nearly all different are asked by themselves, saying why, with the years the days run over. RED on 0.1.0: asked nothing, or by an entry that says no such thing. MUTANTS: `_given_out` ''; `asking.may_be_dates` ''; round amounts read as dates (`_mostly_tens` False on amounts of five figures)."""
    _blocks_, asked, _document = open_table
    by = {one.measurement: one for one in asked}
    assert not [name for name in APART if asking.freed_by_the_yes(by[name])]
    assert by[BADGE].alone == by[AREA].alone == asking.ALONE_EACH_PERSONS
    assert "dates" in by[LAST].alone and "from 2022 to 202" in by[LAST].alone
    assert by[SAMPLE].alone == asking.ALONE_ALL_DIFFERENT
    assert profile._mostly_tens(["12500", "25000", "25000", "37500"]) and not profile._mostly_tens(["19004", "19871"])


def test_days_beside_a_nought_are_asked_by_themselves(tmp_path: pathlib.Path) -> None:
    """Days counted from 1900 with a nought in a fifth of the rows, where none is known: too many noughts for the reader of whole columns to take the item for dates, and it is asked by itself all the same. MUTANT: `_days_stand_apart` not read."""
    header, rows = orders()
    draw = random.Random("review")
    kept = [row for row in rows if row[2] in ("PULSE", "SALT", "UNITS", "VIAL")]
    seen = [[row[0], row[1], "REVIEW", "0" if draw.random() < 0.2 else f"{45001 + draw.randrange(400)}"]
            for row in [row for row in kept if row[2] == "PULSE"][::6]]
    table = reading.read_table(str(_written(tmp_path, header, kept + seen)), small_cell_floor=FLOOR)
    _blocks_, asked, _document = _described(table)
    by = {one.measurement: one for one in asked}
    assert by["REVIEW"].alone == asking.ALONE_SOME_DATES and not asking.freed_by_the_yes(by["REVIEW"])
    assert asking.freed_by_the_yes(by["UNITS"]) and asking.freed_by_the_yes(by["VIAL"])


def test_which_numbers_look_like_numbers_given_out() -> None:
    """A result that changes from visit to visit does not, nor a dose that never changes, nor results nearly all different over three widths, as a viral load's; a number each person keeps does, though a few people share it, and so do numbers nearly all different of one width or two, with a column of persons or none. MUTANTS: the widths not read; the round numbers not read; the persons written again not read."""
    twice = [f"Q{place // 2}" for place in range(80)]
    kept = [f"{4001 + 7 * (place // 2 % 5)}" for place in range(80)]
    apart = [f"{4001 + 7 * place}" for place in range(80)]
    assert profile._given_out(kept, twice, False) == profile._given_out(kept, twice, True) == asking.ALONE_EACH_PERSONS
    assert profile._given_out(apart, twice, True) == profile._given_out(apart, None, True) == asking.ALONE_ALL_DIFFERENT
    assert profile._given_out(kept, None, False) == profile._given_out(apart, twice, False) == ""
    assert profile._given_out([("2000", "5000")[place // 2 % 2] for place in range(80)], twice, False) == ""
    assert profile._given_out([f"{137 * 10 ** (place % 3) + place}" for place in range(80)], None, True) == ""
    assert profile._given_out([], None, False) == profile._given_out([], [], False) == ""


def test_which_numbers_stand_apart_as_days_do() -> None:
    """Days counted beside a few codes stand apart; a result that passes ten thousand and a dose do not; and only bare numbers of five figures are asked about: a date as text, a stamp or a moment in seconds is no number of a measurement. MUTANTS: the numbers beside not read; a date as text read as a number."""
    assert profile._days_stand_apart(["1", "2", "3"] * 10 + [f"{45001 + 7 * place}" for place in range(30)])
    assert not profile._days_stand_apart([f"{round(2000 * 1.05 ** place)}" for place in range(80)])
    assert not profile._days_stand_apart(["25000", "12500"] * 20 + ["1"] * 20)
    assert not profile._days_stand_apart(["5", "7000", ""])
    assert profile._only_counts_of_days(["12", "14312", "POSITIVE", "", "3.5"])
    for cell in ("2023-04-05", "5 Mar 2024", "66274,43200", "1712345678"):
        assert not profile._only_counts_of_days(["12", "14312", cell]), cell


def test_an_item_named_for_a_number_given_to_a_person_is_held_whatever_is_answered(table: reading.Table, open_table) -> None:  # type: ignore[no-untyped-def]
    """A ZIP code, a record number, an account, a phone and a home place: asked nothing, named as hidden, and held as they were with `measurement` and with `code` written for each. RED on 0.1.0: the record number asked about and freed. MUTANT: `_named_for_a_person` False."""
    blocks, asked, document = open_table
    assert not [one.measurement for one in asked if one.measurement in NAMED]
    assert sorted(profile.measurements_held_for_their_name(document)) == list(NAMED)
    for word in (asking.ANSWER_MEASUREMENT, asking.ANSWER_CODE):
        after, still, _document = _described(table, tuple((VALUE, name, word) for name in NAMED))
        for name in NAMED:
            assert _held(blocks[name]) and after[name] == blocks[name], (name, word)
        assert not [one.measurement for one in still if one.measurement in NAMED]


@pytest.mark.parametrize("name", (
    "PATIENT URN", "Medical record number", "HRN#", "PHONE EXT", "Phone2", "FAX", "Hospital No.", "NHS number",
    "ACCOUNT NO", "Insurance policy", "Postal code", "PLZ", "N\u00famero de tel\u00e9fono", "Num\u00e9ro de dossier",
    "Telefonnummer", "Krankenkassennummer", "CPF", "Prontu\u00e1rio", "Historia cl\u00ednica", "Date of last dose", "DOB",
))
def test_a_name_that_says_a_persons_number_is_read_so(name: str) -> None:
    """In several languages, whatever the capitals and marks. MUTANT: the words read with their marks."""
    assert asking.names_a_persons_number(name) and profile._named_for_a_person(name)


@pytest.mark.parametrize("name", (
    "HEPARIN", "ACETAMINOPHEN PRN", "CEFAZOLIN", "SODIUM", "HIV VIRAL LOAD", "WBC ABSOLUTE", "EPOETIN", "CD4 CELL COUNT", "Blood pH",
    "Birth weight (g)", "Urine output", "PHONE CALL MINUTES", "Hospital days", "Heparina s\u00f3dica", "VANCOMYCIN 1 G",
    "NT-proBNP", "Lactated Ringer's mL", "Contact precautions", "Home oxygen", "Leucocitos",
))
def test_a_medicine_or_a_test_is_not_named_for_a_persons_number(name: str) -> None:
    """...so it can be asked about. MUTANT: a word such as `home` or `contact` read alone."""
    assert not asking.names_a_persons_number(name)


# -- what the answer frees ---------------------------------------------------------------------------------------


def test_a_dose_said_to_be_a_measurement_is_described_as_a_whole_column_answered_no(
    table: reading.Table, tmp_path: pathlib.Path
) -> None:
    """`measurement` describes each dose and result as numbers; each is, part by part, the description a whole column of that name and those cells takes where the person answers that it holds no ZIP code, so nothing is published by it that such a column's own answer does not publish. RED on 0.1.0: the amounts given stay held. MUTANT: the width still holding (`freed` False in `profile._key_block`)."""
    blocks, still, _document = _described(table, _measured(MEASURED))
    _header, rows = orders()
    for name in MEASURED:
        assert not _held(blocks[name]), name
        cells = [[row[0], row[3]] for row in rows if row[2] == name]
        alone = reading.read_table(
            str(_written(tmp_path / name, ["person_id", name], cells)), small_cell_floor=FLOOR)
        whole = profile.build_document(
            alone, taxonomy.Settings(small_cell_floor=FLOOR), ["person_id"], subjects=["person_id"], top_code=True,
            harbor_year=taxonomy.SAFE_HARBOR_REFERENCE_YEAR, safe_harbor_no=[name], forced_measurements=[name],
            five_figures=[], harbor_reasons={},
        )
        column = next(block for block in whole["columns"] if block["name"] == name)  # type: ignore[union-attr, index]
        assert "mean" in column or "levels" in column, name
        assert {**blocks[name], "position": 0} == {**column, "position": 0}, name
    assert not [one.measurement for one in still if one.measurement in MEASURED]


def test_nothing_said_of_the_whole_column_frees_an_item_named_for_a_persons_number(tmp_path: pathlib.Path) -> None:
    """THE OUTSIDE REVIEW OF 2026-12-24, ITEM 1: the numbers' column declared a measurement freed a phone extension of three figures, held where nothing is said, the item's name read before its own answer alone. Each item so named is described as where nothing is said of the column, named among those hidden, whether the column is declared a measurement or codes, its Safe Harbor question answered `no` or not; the salt result and the pulse take the declaration as before. MUTANTS: the column's `measurement`, or its `code`, still reaching an item so named."""
    table = reading.read_table(str(_written(tmp_path, *calls())), small_cell_floor=FLOOR)
    for no in ([], [VALUE]):
        unsaid, _asked, _document = _described(table, safe_harbor_no=no)
        assert [name for name in CALLS + ("SALT",) if not _held(unsaid[name])] == []
        for more in ({"forced_measurements": [VALUE]}, {"forced_codes": [VALUE]}):
            blocks, asked, document = _described(table, safe_harbor_no=no, **more)
            assert [name for name in CALLS if blocks[name] != unsaid[name]] == [], (no, more)
            assert profile.measurements_held_for_their_name(document) == CALLS
            assert not [one.measurement for one in asked if one.measurement in CALLS]
            assert not _held(blocks["SALT"]) and not _held(blocks["PULSE"])
            assert ("mean" in blocks["SALT"]) == ("forced_measurements" in more)


def test_an_item_so_named_that_nothing_holds_is_described_as_before(tmp_path: pathlib.Path) -> None:
    """A name that says a phone or a date over numbers no question holds, of two and three figures: described with nothing said, and as a measurement where the column is declared one, as every other item is. MUTANT: every item so named held where the column is declared."""
    header, rows = calls()
    kept = [row if row[1] != "PHONE EXT" else row[:2] + [f"{40 + int(row[2]) // 5}"] for row in rows]
    table = reading.read_table(str(_written(tmp_path, header, kept)), small_cell_floor=FLOOR)
    for more in ({}, {"forced_measurements": [VALUE]}):
        blocks, _asked, _document = _described(table, **more)
        assert not _held(blocks["PHONE EXT"]) and _held(blocks["FAX"]), more


def test_an_item_asked_by_itself_is_freed_by_its_own_answer(table: reading.Table) -> None:
    """`measurement` beside the entry of the days, or of the shared number, frees it: it is nobody's but the person's to say. The numbers nearly all different are freed so too, where 0.1.0 left them held whatever was answered (they look like record numbers to the twin checks). `not sure` leaves each as it stands and asks no more. MUTANTS: the checks' reading still barring an item held for its width alone; `not sure` read as `identifier`."""
    blocks, _asked, _document = _described(table, _measured(APART))
    assert not [name for name in APART if _held(blocks[name])]
    before, _asked, _document = _described(table)
    after, still, _document = _described(table, ((VALUE, "MARKER", asking.ANSWER_NOT_SURE),))
    assert after["MARKER"] == before["MARKER"] and "MARKER" not in [one.measurement for one in still]


def test_a_date_written_as_text_is_never_freed_by_the_answer(tmp_path: pathlib.Path) -> None:
    """An item of amounts given with a date typed in one row of fifty: `measurement` describes it, every such date blank and none written in the description. MUTANT: every value that reads as a date freed with the counts of days."""
    header, rows = orders()
    places = [place for place, row in enumerate(rows) if row[2] == "UNITS"]
    for place in places[49::50]:
        rows[place][3] = "2023-04-05"
    table = reading.read_table(str(_written(tmp_path, header, rows)), small_cell_floor=FLOOR)
    blocks, asked, _document = _described(table)
    after, _asked, _document = _described(table, _measured(("UNITS",)))
    assert "UNITS" in [one.measurement for one in asked] and _held(blocks["UNITS"]) and not _held(after["UNITS"])
    assert int(f"{after['UNITS']['n_missing']}") >= len(places[49::50]) and "2023" not in json.dumps(after["UNITS"])


def test_a_dose_of_one_or_two_sizes_waits_for_no_other_answer(table: reading.Table) -> None:
    """A dose given in two sizes reads as labels, which wait for the value column's own question; the person's `measurement` describes it all the same, its levels plain numbers. MUTANT: `_levels_are_numbers` False."""
    numbers = {"role": taxonomy.ROLE_BINARY, "levels": [{"label": "1000"}, {"label": "2000", "variants": {"2000.0": 3}}]}
    assert profile._levels_are_numbers(numbers)
    assert not profile._levels_are_numbers({**numbers, "levels": [{"label": "1000"}, {"label": "yes"}]})
    assert not profile._levels_are_numbers({**numbers, "levels": []})
    assert not profile._levels_are_numbers({**numbers, "role": taxonomy.ROLE_DATETIME})


# -- the questions file ------------------------------------------------------------------------------------------


def _file(open_table: "tuple[object, list[asking.MeasurementAsked], dict[str, object]]") -> "dict[str, object]":
    _blocks_, asked, document = open_table
    section = asking.measurement_section(asked, (), FLOOR, profile.measurements_held_for_their_name(document))
    assert section is not None
    return {asking.MEASUREMENTS_ASKED: section, "asked": [], "checklist": {"columns": []}}


def _together(file: "dict[str, object]") -> "dict[str, object]":
    return file[asking.MEASUREMENTS_ASKED][asking.MEASUREMENTS_TOGETHER]  # type: ignore[index, return-value]


def _entries(file: "dict[str, object]") -> "list[dict[str, object]]":
    return file[asking.MEASUREMENTS_ASKED][asking.MEASUREMENTS_ENTRIES]  # type: ignore[index, return-value]


def test_the_file_puts_one_question_naming_every_item_it_answers(open_table) -> None:  # type: ignore[no-untyped-def]
    """The section opens with one question a physician can answer, the names it is about, those hidden whatever is answered, and no value of the table; each item's own entry stands below, saying whether the `yes` answers it. MUTANT: the hidden names not listed."""
    file = _file(open_table)
    one = _together(file)
    assert "Are they all measurements, such as the dose given or the result?" in f"{one['question']}"
    assert one[asking.MEASUREMENTS_NAMED] == [entry["measurement"] for entry in _entries(file)
                                              if entry[asking.MEASUREMENTS_BY_THE_YES]]
    assert sorted(one[asking.MEASUREMENTS_NAMED]) == list(MEASURED)  # type: ignore[call-overload]
    assert sorted(one[asking.MEASUREMENTS_HIDDEN]) == list(NAMED)  # type: ignore[call-overload]
    assert [choice["answer"] for choice in one["answers_you_can_give"]] == ["yes", "not sure"]  # type: ignore[union-attr, index]
    _header, rows = orders()
    words = json.dumps(file)
    assert not [row[3] for row in rows if len(row[3]) > 4 and row[3] in words]


def test_yes_answers_all_of_them_and_an_entrys_own_answer_stands(open_table) -> None:  # type: ignore[no-untyped-def]
    """`yes` answers `measurement` for each item it names left blank, not for the badge, the shared number nor the days; an entry's own answer stands; `not sure` leaves every one left blank as it stands; nothing written answers nothing; another word is refused. MUTANT: the entry's mark not read (every blank entry freed)."""
    file = _file(open_table)
    assert asking.measurement_answers(file, "q.json") == ()
    _together(file)["your_answer"] = " Yes "
    read = {name: answer for _column, name, answer in asking.measurement_answers(file, "q.json")}
    assert read == {name: asking.ANSWER_MEASUREMENT for name in MEASURED}
    for entry in _entries(file):
        if entry["measurement"] == "UNITS":
            entry["your_answer"] = asking.ANSWER_IDENTIFIER
        if entry["measurement"] == BADGE:
            entry["your_answer"] = asking.ANSWER_MEASUREMENT
    read = {name: answer for _column, name, answer in asking.measurement_answers(file, "q.json")}
    assert read["UNITS"] == asking.ANSWER_IDENTIFIER and read[BADGE] == asking.ANSWER_MEASUREMENT and LAST not in read
    file = _file(open_table)
    _together(file)["your_answer"] = "not sure"
    read = {name: answer for _column, name, answer in asking.measurement_answers(file, "q.json")}
    assert read == {name: asking.ANSWER_IDENTIFIER if name != "MARKER" else asking.ANSWER_NOT_SURE
                    for name in MEASURED + APART}
    _together(file)["your_answer"] = "measurement"
    with pytest.raises(ValueError, match="q.json"):
        asking.measurement_answers(file, "q.json")


def test_one_line_of_a_plain_text_file_answers_all_of_them(tmp_path: pathlib.Path, open_table) -> None:  # type: ignore[no-untyped-def]
    """`measurements_asked = yes`, with an exception by its name; the line written twice, or another word, is refused. MUTANT: the line read as a column's name."""
    beside = tmp_path / "orders-questions.json"
    beside.write_text(json.dumps(_file(open_table), indent=2), encoding="utf-8", newline="\n")
    answers = tmp_path / "answers.txt"

    def read(lines: str) -> "dict[str, str]":
        answers.write_text(lines, encoding="utf-8", newline="\n")
        document = contract.load_answers(str(answers), str(beside))
        return {name: answer for _column, name, answer in asking.measurement_answers(document, "answers.txt")}

    assert read("measurements_asked = yes\nUNITS = identifier\n") == {
        name: asking.ANSWER_IDENTIFIER if name == "UNITS" else asking.ANSWER_MEASUREMENT for name in MEASURED}
    with pytest.raises(errors.ProfileError, match="line 1"):
        read("measurements_asked = yes\nmeasurements_asked = not sure\n")
    with pytest.raises((errors.ProfileError, ValueError)):
        read("measurements_asked = perhaps\n")


def test_the_line_about_all_of_them_answers_the_same_ones_again(tmp_path: pathlib.Path, open_table) -> None:  # type: ignore[no-untyped-def]
    """THE OUTSIDE REVIEW OF 2026-12-24, ITEM 5: the questions file written after `measurements_asked = yes` held no such question any more, so the same text file was refused. It answers the same ones again now, run after run and to the same bytes, an exception by its line among them; `not sure` in its place hides them again, but for one answered by its own line; an answer written since beside an entry stands; and a word the question does not offer is refused. RED before the mend: the second reading. MUTANTS: the line refused; what it gave each not kept from one file to the next; an entry's own answer, or its own line, taken for the one given to all."""
    beside = tmp_path / "orders-questions.json"
    answers = tmp_path / "answers.txt"

    def again(lines: str, change: "dict[str, str] | None" = None) -> "dict[str, str]":
        """The answers read off the text file, the questions file beside it written again from them, each entry of ``change`` answered in it by hand first."""
        file = json.loads(beside.read_text(encoding="utf-8"))
        for entry in _entries(file):
            if change and entry["measurement"] in change:
                entry["your_answer"] = change[f"{entry['measurement']}"]
        beside.write_text(json.dumps(file), encoding="utf-8", newline="\n")
        answers.write_text(lines, encoding="utf-8", newline="\n")
        document = contract.load_answers(str(answers), str(beside))
        together: "dict[tuple[str, str], str]" = {}
        read = asking.measurement_answers(document, "answers.txt", together)
        section = asking.measurement_section(open_table[1], read, FLOOR, (), together)
        beside.write_text(json.dumps({**file, asking.MEASUREMENTS_ASKED: section}), encoding="utf-8", newline="\n")
        return {name: answer for _column, name, answer in read}

    yes, unsure = asking.ANSWER_MEASUREMENT, asking.ANSWER_NOT_SURE
    beside.write_text(json.dumps(_file(open_table)), encoding="utf-8", newline="\n")
    lines = "UNITS = identifier\nmeasurements_asked = yes\n"
    first = again(lines)
    assert first == {name: asking.ANSWER_IDENTIFIER if name == "UNITS" else yes for name in MEASURED}
    written = beside.read_bytes()
    for _run_again in range(2):
        assert again(lines) == first and beside.read_bytes() == written
    # ...the exception's line gone, its own answer stands; `not sure` hides the others, one said again by its line aside.
    assert again("measurements_asked = yes\n") == first
    assert again("SALT = measurement\nmeasurements_asked = not sure\n") == {
        name: asking.ANSWER_IDENTIFIER if name == "UNITS" else yes if name == "SALT" else unsure for name in MEASURED}
    # ...and one answered since in the questions file is that answer's, whatever is said of all.
    assert again("measurements_asked = yes\n", {"VIAL": asking.ANSWER_IDENTIFIER}) == {
        name: asking.ANSWER_IDENTIFIER if name in ("UNITS", "VIAL") else yes for name in MEASURED}
    with pytest.raises(errors.ProfileError, match="Line 1"):
        again("measurements_asked = perhaps\n")
    with pytest.raises(errors.ProfileError, match="Line 2"):
        again("measurements_asked = yes\nmeasurements_asked = not sure\n")


def test_the_line_about_all_of_them_reaches_none_found_since(tmp_path: pathlib.Path, open_table) -> None:  # type: ignore[no-untyped-def]
    """An item the table gained since stays open, though the line that answered the others stands: the person never saw it when they wrote it. The one question is put about the new ones alone; a line of its own answers each in the text file, `yes` in the questions file all of them, and the text file goes on answering the ones it answered. MUTANT: the line given to the question still open where the others' answers are kept."""
    beside = tmp_path / "orders-questions.json"
    answers = tmp_path / "answers.txt"
    answers.write_text("measurements_asked = yes\n", encoding="utf-8", newline="\n")
    known = [one for one in open_table[1] if one.measurement not in ("SALT", "VIAL")]
    beside.write_text(json.dumps({asking.MEASUREMENTS_ASKED: asking.measurement_section(known, (), FLOOR), "asked": []}),
                      encoding="utf-8", newline="\n")

    def again(handed: pathlib.Path) -> "dict[str, str]":
        """The answers read off the file handed back, the questions file written again from them over the whole table."""
        document = contract.load_answers(str(handed), str(beside))
        together: "dict[tuple[str, str], str]" = {}
        read = asking.measurement_answers(document, "answers.txt", together)
        section = asking.measurement_section(open_table[1], read, FLOOR, (), together)
        beside.write_text(json.dumps({**document, asking.MEASUREMENTS_ASKED: section}), encoding="utf-8", newline="\n")
        return {name: answer for _column, name, answer in read}

    first = {name: asking.ANSWER_MEASUREMENT for name in ("COUNT", "MARKER", "UNITS")}
    for _run_again in range(3):
        assert again(answers) == first
        file = json.loads(beside.read_text(encoding="utf-8"))
        assert _together(file)[asking.MEASUREMENTS_NAMED] == ["SALT", "VIAL"] and _together(file)["your_answer"] == ""
        assert [name for name in ("SALT", "VIAL") if name not in contract.items_left_open(file)] == []
    answers.write_text("measurements_asked = yes\nVIAL = measurement\n", encoding="utf-8", newline="\n")
    assert again(answers) == {**first, "VIAL": asking.ANSWER_MEASUREMENT}
    file = json.loads(beside.read_text(encoding="utf-8"))
    _together(file)["your_answer"] = "yes"
    beside.write_text(json.dumps(file), encoding="utf-8", newline="\n")
    everyone = {name: asking.ANSWER_MEASUREMENT for name in MEASURED}
    assert again(beside) == again(answers) == everyone


# -- the commands, from the file and at the keyboard ---------------------------------------------------------------


@pytest.fixture
def _small_floors(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(parsing, "TABLE_ROW_FLOOR", 1000)
    monkeypatch.setattr(parsing, "TABLE_PEOPLE_FLOOR", 100)


def _roles(path: pathlib.Path) -> "dict[str, str]":
    document = json.loads(path.read_text(encoding="utf-8"))
    column = next(block for block in document["columns"] if block["name"] == VALUE)
    return {entry["block"]["name"]: entry["block"]["role"] for entry in column["by_key"]["key_blocks"]}


def _run(argv: "list[str]", ask: object = None) -> "tuple[results.Result, str]":
    screen: "list[tuple[str, str]]" = []
    result = cli.run(argv, screen=screen, ask=ask, questions_need_a_person=True)  # type: ignore[arg-type]
    return result, "".join(text for _stream, text in screen)


def _answer(entry: "dict[str, object]") -> str:
    """What a person who knows the table writes beside a question about one of its columns."""
    offered = [f"{choice['answer']}" for choice in entry["answers_you_can_give"]]  # type: ignore[union-attr, index]
    wanted = {"person_id": ("identifier",), "age": ("measurement", "years"), KEY: ("no", "code"),
              VALUE: ("keyed", "no", "measurement")}[f"{entry['column']}"]
    return next(word for word in wanted + ("keep", "not sure") if word in offered)


def _from_the_file(
    path: pathlib.Path, together: str, options: "tuple[str, ...]" = (), column: str = "", named: str = ""
) -> "tuple[results.Result, str]":
    """`profile` with nobody at the keyboard, its questions file answered round after round as a person who knows the table does: ``together`` beside the one question about the medicines and tests, `identifier` beside each asked by itself; ``column``, where given, beside the value column's own kept answer; ``named``, where given, in entries written by hand for the items of `CALLS`."""
    questions = path.parent / f"{path.stem}-questions.json"
    argv = ["profile", f"{path}", "--person", "person_id"]
    result, said = _run(argv + list(options))
    for _round in range(4):
        document = json.loads(questions.read_text(encoding="utf-8"))
        for section, entry in contract.answer_entries(document):
            if section in ("asked", "checklist") and not entry["your_answer"]:
                entry["your_answer"] = _answer(entry)  # type: ignore[arg-type]
            if column and section == "answered_before" and entry["column"] == VALUE:
                entry["your_answer"] = column
        section = document.get("measurements_asked", {})
        section.get("all_at_once", {})["your_answer"] = together
        entries = section.get("measurements", [])
        for entry in entries:
            if not entry["your_answer"] and not entry.get("answered_by_yes_to_all"):
                entry["your_answer"] = "identifier"
        if named and entries and not [entry for entry in entries if entry["measurement"] in CALLS]:
            entries += [{**entries[0], "measurement": name, "your_answer": named, "answers_you_can_give": [
                {"answer": word} for word in ("identifier", "measurement", "code")]} for name in CALLS]
        questions.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8", newline="\n")
        result, said = _run(argv + ["--answers", f"{questions}", "--replace"])
        if result.verdict == results.NO_MISS:
            break
    return result, said


@pytest.mark.usefixtures("_small_floors")
def test_one_yes_in_the_questions_file_describes_every_dose(tmp_path: pathlib.Path) -> None:
    """`profile` with nobody at the keyboard, its questions file answered as a person who knows the table does, one `yes` for the medicines and tests: every dose and result described whole, the items named for a person's number held, and so are the badge, the shared number and the days, answered by themselves. RED on 0.1.0: every amount and the salt result held, no such question in the file. MUTANT: the one answer not read (`_answer_about_all` '')."""
    path = _written(tmp_path / "file", *orders())
    result, said = _from_the_file(path, "yes")
    assert result.verdict == results.NO_MISS, said[-2500:]
    roles = _roles(path.parent / "orders-profile.json")
    assert [name for name in MEASURED if roles[name] == taxonomy.ROLE_IDENTIFIER] == []
    assert [name for name in NAMED + APART if roles[name] != taxonomy.ROLE_IDENTIFIER] == []


class _Kept(flow._Planned):
    """The planned keyboard, keeping the screen each heading was read off, and typing a heading's own lines one after another."""

    def __init__(self, lines: "dict[str, list[str]]", folder: pathlib.Path) -> None:
        super().__init__({"ZIP": f"{VALUE} no"}, folder)
        self.shown: "dict[str, str]" = {}
        self.lines = {heading: list(typed) for heading, typed in lines.items()}

    def __getitem__(self, place):  # type: ignore[no-untyped-def]
        answer = super().__getitem__(place)
        session = cli._current()
        if self.heads and session is not None and isinstance(session.screen, list):
            said = "".join(text for _stream, text in session.screen)
            self.shown[self.heads[-1]] = said[said.rfind(self.heads[-1]):]
        for heading in self.lines:
            if self.heads and heading in self.heads[-1] and self.lines[heading]:
                return self.lines[heading].pop(0)
        return answer


def _at_the_keyboard(
    folder: pathlib.Path, *typed: str, last: "tuple[str, ...]" = (),
    table: "tuple[list[str], list[list[str]]] | None" = None, options: "tuple[str, ...]" = (),
) -> "tuple[results.Result, str, _Kept, pathlib.Path]":
    """`profile` in its one round, the medicines' and tests' question answered by the lines ``typed`` and the last screen by those of ``last``, then `go`; every other question answered to keep the readings. Over ``table``, `orders()` where none is given."""
    path = _written(folder, *(orders() if table is None else table))
    keys = _Kept({YES: list(typed), LAST_SCREEN: list(last)}, folder / "none")
    result, said = _run(["profile", f"{path}", "--person", "person_id", *options], keys)
    return result, said, keys, path


def _from_a_text_file(path: pathlib.Path, options: "tuple[str, ...]", lines: str) -> "tuple[results.Result, str]":
    """`profile` once with nothing answered, then with the plain-text answers file ``lines``, nobody at the keyboard."""
    argv = ["profile", f"{path}", "--person", "person_id"]
    _run(argv + list(options))
    answers = path.parent / "answers.txt"
    answers.write_text(lines, encoding="utf-8", newline="\n")
    return _run(argv + ["--answers", f"{answers}", "--replace"])


# EVERY ROAD BY WHICH AN ANSWER ABOUT THE NUMBERS REACHES THE DESCRIPTION, each as a person takes it, and whether it is the
# whole column's answer, the one for all the items, or an item's own.
ROADS = {
    "the option --measurement": lambda path: _from_the_file(path, "not sure", ("--measurement", VALUE)),
    "the option --code": lambda path: _from_the_file(path, "not sure", ("--code", VALUE)),
    "the questions file, measurement for the column": lambda path: _from_the_file(path, "not sure", ("--code", VALUE), "measurement"),
    "the questions file, code for the column": lambda path: _from_the_file(path, "not sure", ("--measurement", VALUE), "code"),
    "the questions file, yes for all": lambda path: _from_the_file(path, "yes"),
    "the questions file, measurement for the item": lambda path: _from_the_file(path, "yes", named="measurement"),
    "the questions file, code for the item": lambda path: _from_the_file(path, "yes", named="code"),
    "a text file, measurement for the column": lambda path: _from_a_text_file(
        path, ("--code", VALUE), f"{VALUE} = measurement\n{VALUE} = keyed\n"),
    "a text file, yes for all": lambda path: _from_a_text_file(path, (), f"{VALUE} = keyed\nmeasurements_asked = yes\n"),
    "the keyboard, yes for all": lambda path: _at_the_keyboard(path.parent, "1", table=calls())[:2],
    "the keyboard, measurement for the item": lambda path: _at_the_keyboard(
        path.parent, "PHONE EXT measurement", "1", table=calls())[:2],
    "the keyboard, the column declared": lambda path: _at_the_keyboard(
        path.parent, table=calls(), options=("--measurement", VALUE))[:2],
}


@pytest.mark.usefixtures("_small_floors")
@pytest.mark.parametrize("road", tuple(ROADS))
def test_no_road_an_answer_takes_frees_an_item_named_for_a_persons_number(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, road: str
) -> None:
    """The phones stay hidden whatever is answered, by whatever road (`ROADS`, each once), while the same answer describes the salt result; at the keyboard the last screen names them. RED before the mend: every road that declares the whole column. MUTANTS: those of the test of the whole column; `_named_for_a_person` False."""
    monkeypatch.setattr(cli, "_PROFILE_ONE_ROUND", True)
    path = _written(tmp_path / "calls", *calls())
    result, said = ROADS[road](path)
    assert result.verdict == results.NO_MISS, said[-2500:]
    roles = _roles(path.parent / "orders-profile.json")
    assert [name for name in CALLS if roles[name] != taxonomy.ROLE_IDENTIFIER] == []
    assert roles["SALT"] != taxonomy.ROLE_IDENTIFIER
    if "keyboard" in road:
        last = " ".join(said[said.rfind(LAST_SCREEN):].split())
        assert "hidden whatever you answer" in last and [name for name in CALLS if name not in last] == []


@pytest.mark.usefixtures("_small_floors")
def test_the_same_text_file_runs_again_and_a_test_added_since_is_asked(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The commands, one text file: it describes the salt result, and does so again to the same bytes; the table then gains a test of three figures, and the same file is stopped for that one, named with the line to write for it, nothing freed. Answered at the keyboard, the same file beside it, both are described, and so they are by the same file with nobody there. RED before the mend: the second run, refused. MUTANT: what the line gave lost where the keyboard answers another."""
    header, rows = calls()
    path = _written(tmp_path / "calls", header, rows)
    argv = ["profile", f"{path}", "--person", "person_id", "--answers", f"{path.parent / 'answers.txt'}", "--replace"]
    lines = f"{VALUE} = keyed\nmeasurements_asked = yes\n"
    described = path.parent / "orders-profile.json"
    result, said = _from_a_text_file(path, (), lines)
    assert result.verdict == results.NO_MISS and _roles(described)["SALT"] != taxonomy.ROLE_IDENTIFIER, said[-2500:]
    first = [described.read_bytes(), (path.parent / "orders-questions.json").read_bytes()]
    result, said = _run(argv)
    assert result.verdict == results.NO_MISS, said[-2500:]
    assert [described.read_bytes(), (path.parent / "orders-questions.json").read_bytes()] == first
    draw = random.Random("iron")
    _written(path.parent, header, rows + [[row[0], "IRON", f"{draw.randrange(230, 480)}"] for row in rows if row[1] == "SALT"])
    result, said = _run(argv)
    assert result.verdict == results.REFUSED and described.read_bytes() == first[0], said[-2500:]
    assert "'IRON'" in said and "'SALT'" not in said, said[-2500:]
    assert "for example 'IRON = measurement', or 'IRON = identifier' to keep its numbers hidden" in " ".join(said.split())
    monkeypatch.setattr(cli, "_PROFILE_ONE_ROUND", True)
    keys = _Kept({YES: ["1"]}, path.parent / "none")
    for ask in (keys, None):
        result, said = _run(argv, ask)
        assert result.verdict == results.NO_MISS, said[-2500:]
        roles = _roles(described)
        assert roles["IRON"] != taxonomy.ROLE_IDENTIFIER and roles["SALT"] != taxonomy.ROLE_IDENTIFIER
    shown = next(keys.shown[head] for head in keys.shown if YES in head)
    assert "IRON" in shown and "SALT" not in shown


@pytest.mark.usefixtures("_small_floors")
def test_a_line_naming_an_item_no_answer_frees_is_refused(tmp_path: pathlib.Path) -> None:
    """`PHONE EXT = measurement` in a plain-text answers file: refused, the line named and nothing written, for no question of the file is about it."""
    path = _written(tmp_path / "calls", *calls())
    result, said = _from_a_text_file(path, (), f"{VALUE} = keyed\nPHONE EXT = measurement\n")
    assert result.verdict != results.NO_MISS and "Line 2" in said, said[-1500:]
    assert not (path.parent / "orders-profile.json").exists()


@pytest.mark.usefixtures("_small_floors")
@pytest.mark.parametrize("line, freed", (
    ("1", MEASURED), ("2", ()), ("UNITS, COUNT", ("MARKER", "SALT", "VIAL"))), ids=("yes", "not-sure", "exceptions"))
def test_the_keyboard_puts_the_same_question_once(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, line: str, freed: "tuple[str, ...]"
) -> None:
    """At the keyboard, one question names them all, says in clinical words what each answer does, and names the items hidden whatever is answered: [1] describes every one, [2] none, the names typed are the exceptions; the last screen lists them and the questions file written holds each one's answer. RED on 0.1.0: no such question, the salt result lost. MUTANTS: the question not put (`_items_left` none); a name typed read as a measurement."""
    monkeypatch.setattr(cli, "_PROFILE_ONE_ROUND", True)
    result, said, keys, path = _at_the_keyboard(tmp_path / "k", line)
    assert result.verdict == results.NO_MISS, said[-2500:]
    put = [head for head in keys.shown if YES in head]
    assert len(put) == 1, keys.heads
    shown = " ".join(keys.shown[put[0]].split())
    assert "Are they all measurements, such as the dose given or the result?" in shown
    for name in MEASURED + NAMED + APART:
        assert name in shown, name
    roles = _roles(path.parent / "orders-profile.json")
    assert tuple(name for name in HELD if roles[name] != taxonomy.ROLE_IDENTIFIER) == tuple(
        name for name in freed if name in HELD)
    assert roles["MARKER"] != taxonomy.ROLE_IDENTIFIER
    assert [name for name in NAMED + APART if roles[name] != taxonomy.ROLE_IDENTIFIER] == []
    last = " ".join(keys.shown[LAST_SCREEN].split())
    assert "hidden whatever you answer" in last
    if freed:
        assert "read as measurements by your answer: " + ", ".join(sorted(freed)) in last
    document = json.loads((path.parent / "orders-questions.json").read_text(encoding="utf-8"))
    kept = {name: answer for _column, name, answer in asking.measurement_answers(document, "q.json")}
    assert {name for name in kept if kept[name] == asking.ANSWER_MEASUREMENT} == set(freed)
    assert set(kept) == set(MEASURED + APART)


@pytest.mark.usefixtures("_small_floors")
def test_an_item_asked_by_itself_is_typed_with_its_word(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """`LAST SEEN measurement` says that one alone, and the others are asked about again: typed `1` then, they are described, the badge and the shared number still hidden. MUTANT: the line that says measurement of one read as the answer for all."""
    monkeypatch.setattr(cli, "_PROFILE_ONE_ROUND", True)
    result, said, keys, path = _at_the_keyboard(tmp_path / "k", f"{LAST} measurement", "1")
    assert result.verdict == results.NO_MISS, said[-2500:]
    assert keys.lines[YES] == [] and "And the others" in " ".join(said.split())
    roles = _roles(path.parent / "orders-profile.json")
    assert [name for name in MEASURED + (LAST,) if roles[name] == taxonomy.ROLE_IDENTIFIER] == []
    assert roles[BADGE] == roles[AREA] == roles[SAMPLE] == taxonomy.ROLE_IDENTIFIER


@pytest.mark.usefixtures("_small_floors")
def test_the_question_answered_again_gives_up_its_first_answers(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The last screen offers this question's number as it does the others': typed, the question comes back and its new answer stands, for the screen and the files; another question answered again brings it back too, its numbers perhaps read otherwise. MUTANTS: its number refused; its first answers kept when another question is answered again."""
    monkeypatch.setattr(cli, "_PROFILE_ONE_ROUND", True)
    result, said, keys, path = _at_the_keyboard(tmp_path / "k", "1", "1", "UNITS", last=("1", "3"))
    assert result.verdict == results.NO_MISS, said[-2500:]
    assert len([head for head in keys.heads if YES in head]) == 3 and keys.lines == {YES: [], LAST_SCREEN: []}
    assert "read as measurements by your answer: COUNT, MARKER, SALT, VIAL" in " ".join(keys.shown[LAST_SCREEN].split())
    roles = _roles(path.parent / "orders-profile.json")
    assert [name for name in HELD if roles[name] == taxonomy.ROLE_IDENTIFIER] == ["UNITS"]


@pytest.mark.parametrize("codes, yes, unsure", ((("1", "SALT"), "2", "3"), (("PULSE", "SALT"), "1", "2")), ids=("called-1", "named"))
def test_a_run_stopped_at_the_question_says_the_keys_the_screen_showed(codes: "tuple[str, ...]", yes: str, unsure: str) -> None:
    """A laboratory may call a test `1`, so the question takes the next numbers; the words where a run stops with it unanswered give those same numbers. MUTANT: the words' numbers 1 and 2 whatever the tests are called."""
    session = cli._Session([], [""])
    session.measured = tuple(
        asking.MeasurementAsked(VALUE, "item", code, "every value is four figures", ((asking.ANSWER_MEASUREMENT, taxonomy.ROLE_COUNT),))
        for code in codes)
    cli._OPEN.sessions += [session]
    try:
        cli._put_the_items(1)
        allotted, said = session.options_now, " ".join(cli._unanswered_listed(False))
    finally:
        del cli._OPEN.sessions[len(cli._OPEN.sessions) - 1]
    assert f"[{yes}] yes, they are all measurements" in allotted and f"[{unsure}] not sure" in allotted, allotted[:900]
    assert f"{yes} = they are all measurements; {unsure} = not sure" in said, said[:600]


def test_not_sure_says_what_stays_hidden_of_an_item_held_in_part(open_table) -> None:  # type: ignore[no-untyped-def]
    """THE OUTSIDE REVIEW OF 2026-12-24, ITEM 6: the marker is described but for its results that could be dates, and "not sure" said at the keyboard that all of them are kept hidden and none of their numbers is shown. It names the marker and says which of its numbers stay hidden and that its others are shown; where every item listed is held whole, the words stand as they were; the questions file says as much. RED before the mend. MUTANTS: the items held in part not told apart; the same words where a run stops with the question unanswered."""
    blocks, asked, _document = open_table
    marker = blocks["MARKER"]
    assert "mean" in marker and int(f"{marker['n_missing']}") > 0
    assert [one.measurement for one in asked if not one.held] == ["MARKER"]

    def shown(items: "list[asking.MeasurementAsked]") -> "tuple[str, str]":
        """What the keyboard shows for these items, and what a run stopped there says."""
        said: "list[tuple[str, str]]" = []
        session = cli._Session(said, [""])
        session.measured = tuple(items)
        cli._OPEN.sessions += [session]
        try:
            cli._put_the_items(1)
            stopped = " ".join(cli._unanswered_listed(False))
        finally:
            del cli._OPEN.sessions[len(cli._OPEN.sessions) - 1]
        return " ".join("".join(text for _stream, text in said).split()), stopped

    for items in (asked, [one for one in asked if not one.held]):
        screen, stopped = shown(items)
        assert "MARKER: the twin leaves blank the numbers that could be dates; the other numbers are read as measurements" in screen
        assert "none of the numbers kept hidden is shown" in screen
        for wrong in ("keep them all hidden", "none of their numbers is shown"):
            assert wrong not in screen and wrong not in stopped
        assert "not sure, keep hidden what could be a ZIP code, an ID number or a date" in stopped
        assert ("the others: the twin makes up every number" in screen) == (len(items) > 1)
    screen, stopped = shown([one for one in asked if one.held])
    assert "keep them all hidden" in screen and "keep them all hidden" in stopped and "none of their numbers is shown" in screen
    assert "no value" not in json.dumps(_together(_file(open_table))["answers_you_can_give"][1])  # type: ignore[index]
    assert "the values that could be one are held back" in " ".join(cli._measurements_waiting_said(VALUE, asked, "q.json").split())


def test_a_table_with_no_such_item_is_asked_nothing_more(tmp_path: pathlib.Path) -> None:
    """The invented table of `test_key_block_questions` without its salt result and pressures: nothing asked, no section written, nothing named hidden but its account number. MUTANT: the section written for a table with nothing to ask."""
    header, rows = key_blocks.long_table()
    kept = [row for row in rows if row[1] in ("pulse", "chart_seq")]
    alone = reading.read_table(str(_written(tmp_path, header, kept, "long.csv")), small_cell_floor=FLOOR)
    document, asked = key_blocks._described(alone)
    assert asked == [] and profile.measurements_held_for_their_name(document) == ()
    assert asking.measurement_section(asked, (), FLOOR, ()) is None


def test_the_stand_in_keyboard_answers_not_sure() -> None:
    """The keyboard of the suite's other cases types this question's "not sure", which keeps what they were written on."""
    assert "not sure" in (keyboard.as_enter_did.__doc__ or "")
