"""No remark about one patient, typed among numbers, stands in the twin (version 0.1.1, plan P4-D743).

A column of counts, scores or results holds what somebody typed where a number was expected: `not detected`, `<0.15`,
and also a remark about one patient with a name in it. A measurement of a thousand different spellings or fewer is dealt
back spelling by spelling, so version 0.1.0 wrote such a remark into the twin word for word, on one row or on all the rows
of that patient, wherever no other cell of the column held a telephone number, a date or a long number.

Now the describing step reads each text that fewer than eleven people share as `text-1`, `text-2`, ... before any part of
the private record reads the column, so nothing the twin is worked out from holds it. What stays: a word the floor's people
share, with its count of rows; a sign beside a number (`<0.15`); every number.
"""

from __future__ import annotations

import collections
import copy
import datetime
import json
import random
import typing

import pytest

import rare_values_shapes as S
from synthtwin import cli, contract, generation, inside, inside_text, twinstore

FLOOR = 11
ROWS = 20_000
Table = dict[str, typing.Any]


# -- what is set aside -----------------------------------------------------------------------------------------------


def test_two_texts_are_one_where_they_differ_by_their_numbers_alone() -> None:
    """Mutants: the decimals left apart -- `12.5 mg` and `5 mg` two texts; a dotted chain read as one number -- a network
    address in the form of a plain number."""
    for one, other in (("5 mg", "12.5  MG"), ("7", "1,234.56"), ("-3", "-12.0"), ("<0.15", "<2"), ("room 3 bed 12", "Room 10 bed 1")):
        assert inside_text.typed_form(one) == inside_text.typed_form(other), (one, other)
    for one, other in (("5 mg", "5 mL"), ("192.0.2.12", "12"), ("5-10", "5"), ("mar 4", "4 mar"), ("", "0")):
        assert inside_text.typed_form(one) != inside_text.typed_form(other), (one, other)


def _column(texts: "list[tuple[str, list[int]]]", numbers: int = 400) -> "tuple[list[str], list[int]]":
    """A column of whole numbers, ten rows a person, and texts, each on one row of each person named beside it."""
    cells = [f"{70 + (row * 7) % 60}" for row in range(numbers)]
    persons = [row // 10 for row in range(numbers)]
    for text, holders in texts:
        cells += [text] * len(holders)
        persons += holders
    return cells, persons


def test_which_texts_are_set_aside() -> None:
    """Mutants: a text counted in rows -- the remark on twelve rows of one person would stay; the floor's people taken as
    one more or one less -- a word of eleven would go, one of ten would stay; the missing spellings not asked."""
    eleven, ten = [*range(11)], [*range(10)]
    cells, persons = _column([
        ("refused", eleven), ("hemolyzed", ten), ("ask Kukun Velegin", [3]), ("wife Gapesam called", [5] * 12),
        ("<0.15", [1]), ("5-10", [2]), ("2+", [4]), ("+++", [6]), ("1,25", [7]), ("1.5e3", [8]), ("N/A", [9]),
        ("not done", [2]), ("3/14", [2]), ("14 Mar", [4])])
    found = inside_text.texts_of_few(cells, ["not done"], persons, FLOOR)
    assert {*found} == {"hemolyzed", "ask Kukun Velegin", "wife Gapesam called", "3/14", "14 Mar"}
    assert sorted(found.values()) == [f"text-{step}" for step in range(1, 6)]
    # ...where no column names the person each row is its own, as everywhere in the product.
    assert "wife Gapesam called" not in inside_text.texts_of_few(cells, [], None, FLOOR)
    assert inside_text.set_aside(cells, found).count(found["wife Gapesam called"]) == 12
    assert inside_text.set_aside(cells, {}) is cells


# Twelve texts of one form each, a person's own in every one of them: a day, a number to call, a number that names.
TELLING: "tuple[typing.Callable[[int], str], ...]" = (
    lambda at: f"Mar {at + 1} 2021", lambda at: f"{at % 12 + 1}/14/2022", lambda at: f"{at + 1}.03.2022",
    lambda at: f"2022-03-{at + 1:02d}", lambda at: f"{at % 12 + 1}/2021", lambda at: f"seen {at + 1} March",
    lambda at: f"call 319-555-01{at:02d}", lambda at: f"319-555-01{at:02d}", lambda at: f"(319) 555-01{at:02d}",
    lambda at: f"319 555 01{at:02d}", lambda at: f"+131955501{at:02d}", lambda at: f"555-01{at:02d}",
    lambda at: f"123 45 67{at:02d}", lambda at: f"123-45-67{at:02d}", lambda at: f"192.0.2.{at + 20}",
    lambda at: f"52240-11{at:02d}", lambda at: f"41.6{at:02d}, -91.53", lambda at: f"chart {1200 + at}",
    lambda at: f"KRN {1200 + at}", lambda at: f"#{at + 1}", lambda at: f"visit {at + 1}", lambda at: f"{90 + at} years", lambda at: f"age {90 + at}",
    lambda at: f"no {7001200 + at}", lambda at: f"{at + 1}.03.2022.", lambda at: f"ref {90210 + at}.", lambda at: f"({at + 1}.03.2022)",
    lambda at: f"ref {90210 + at}, called")
# ...and what a clinic writes a number in, which names nobody.
ORDINARY: "tuple[typing.Callable[[int], str], ...]" = (
    lambda at: f"{at + 1} mg", lambda at: f"<0.{at + 10}", lambda at: f"> {at + 1}000", lambda at: f"${at + 1}2,500.00",
    lambda at: f"{at + 10}*", lambda at: f"{at + 10} %", lambda at: f"{at}-{at + 5}", lambda at: f"{at}/10",
    lambda at: f"1:{at * 40}", lambda at: f"{at}+", lambda at: f"week {at}", lambda at: f"{at + 40} years",
    lambda at: f"{at}-{at + 5} per field", lambda at: f"room {at}", lambda at: f"{at + 1}.234.567", lambda at: f"+{at + 1}",
    lambda at: f"{at + 100}.1234 kg", lambda at: f"{at + 10}.5 x 3.2 cm",
    lambda at: f"{at + 1200} ml", lambda at: f"about {at + 1}.2500", lambda at: f"{at + 1}.5.", lambda at: f"({at + 1},250)")


@pytest.mark.parametrize("own", [0, 1])
def test_a_shared_form_whose_numbers_point_to_one_person_is_set_aside_cell_by_cell(own: int) -> None:
    """Twelve people with a day each, a telephone number, a chart number: the words are shared, the numbers are not, with a
    letter in them or without. Amounts, limits, scores, ranges and shares are in the same case and stay, and so does the day
    that eleven people share. One person alone (``own``): the same texts go, whatever they are.

    Mutants: forms asked alone -- twelve real days would stand in the twin; asked only of the forms that hold a letter --
    `3/14/2022` stands; the point's chains read as numbers -- `14.03.2022` stands; the figures not counted --
    `123 45 6789` stands; those of one number counted -- `100.1234 kg` goes; two bare numbers read as a day -- the pain
    scores `5/10` go."""
    for write in TELLING:
        texts = [write(at) for at in range(12)]
        held = [(text, [at]) for at, text in enumerate(texts)] if not own else [(texts[0], [3])]
        cells, persons = _column([*held, ("Mar 20 2021", [*range(20, 31)])])
        found = inside_text.texts_of_few(cells, [], persons, FLOOR)
        assert {*found} == {text for text, _who in held}, texts[0]
    for write in ORDINARY:
        cells, persons = _column([(write(at), [at]) for at in range(12)])
        assert inside_text.texts_of_few(cells, [], persons, FLOOR) == {}, write(3)


def test_a_day_written_late_among_many_texts_of_its_form_is_found() -> None:
    """The form of `45 years` is shared by hundreds of people before one row says `95 years`.

    Mutant: only the first cells of a form asked -- the age past 89 stands in the twin."""
    cells, persons = _column([(f"{at % 60 + 20} years", [at % 40]) for at in range(300)] + [("95 years", [7]), ("45 years", [8])])
    assert {*inside_text.texts_of_few(cells, [], persons, FLOOR)} == {"95 years"}


def test_an_amount_is_no_text_whoever_wrote_it() -> None:
    """One person's `<10000`, `$1,250,000.00` or `12500*` is a number with its signs. A day, a telephone number and a chart
    number of one person are none, though a number's readers take three of them for one."""
    amounts = ["<10000", ">= 100000", "$1,250,000.00", "12500*", "40 %", "\u2264 0.5", "~20000", "+5", "1.234.567", "123 456 789"]
    others = ["14.03.2022", "+13195550142", "192.0.2.40", "#12", "123-45-6789", "15.03.2022.", "(16.03.2022)", "+13195550143."]
    cells, persons = _column([(text, [at]) for at, text in enumerate(amounts + others)])
    assert {*inside_text.texts_of_few(cells, [], persons, FLOOR)} == {*others}


def test_the_column_s_own_form_is_never_set_aside() -> None:
    """Every cell of a column of amounts is a text by its letters, and one of seven figures would tell; a pressure such as
    `12/8` reads as a day: where half the cells wear the form it is how the column writes its values. A date in another
    format is no remark in a column of dates.

    Mutant: `_OWN_FORM_PART` not asked -- the long amounts go; `dated` not asked -- the date in words goes."""
    amounts = [f"{1_000_000 + 7 * row} units" for row in range(300)] + ["see Kukun Velegin"]
    assert {*inside_text.texts_of_few(amounts, [], [*range(301)], FLOOR)} == {"see Kukun Velegin"}
    pressures = [f"{12 + row % 9}/{4 + row % 6}" for row in range(300)] + ["left arm, Gapesam"]
    assert {*inside_text.texts_of_few(pressures, [], [*range(301)], FLOOR)} == {"left arm, Gapesam"}
    first = datetime.date(2023, 1, 1)
    dates = [f"{first + datetime.timedelta(days=row)}" for row in range(300)] + ["4-Mar-2023", "10:35 PM", "moved by Gapesam"]
    assert {*inside_text.texts_of_few(dates, [], [*range(303)], FLOOR, True)} == {"moved by Gapesam"}
    assert "4-Mar-2023" in inside_text.texts_of_few(dates, [], [*range(303)], FLOOR)


def test_a_day_among_hours_and_a_long_number_among_dates_are_somebody_s() -> None:
    """A column of hours is read by no rule of dates, so a day typed there would stand in the twin as it was typed; a number
    of seven figures or more among dates or hours may be a telephone number. One written by eleven people stays, a year and
    a short number too.

    Mutants: ``hours`` not asked -- `1934-03-17` stays; the long number read as an amount -- `3195550721` stays."""
    hours = [f"{row % 24:02d}:{row * 7 % 60:02d}" for row in range(300)]
    typed = ["1934-03-17", "3/4/2021 10:35", "3195550721", "2021", "10:35 PM", "7"]
    cells, persons = hours + typed + ["5551234"] * 11, [*range(300 + len(typed) + 11)]
    assert {*inside_text.texts_of_few(cells, [], persons, FLOOR, True, True)} == {"1934-03-17", "3/4/2021 10:35", "3195550721"}
    first = datetime.date(2023, 1, 1)
    cells[:300] = [f"{first + datetime.timedelta(days=row)}" for row in range(300)]
    assert {*inside_text.texts_of_few(cells, [], persons, FLOOR, True)} == {"3195550721"}


def test_what_stands_for_a_text_is_new_to_the_column_and_as_many() -> None:
    """Mutant: the column not looked at -- a real `text-1` would take one more row."""
    cells, persons = _column([("text-1", [*range(12)]), ("Text-3", [*range(12)]), ("see Gapesam", [1]), ("SEE GAPESAM", [1]),
                              ("See Gapesam", [2]), ("ask Velegin", [3])])
    found = inside_text.texts_of_few(cells, [], persons, FLOOR)
    assert len(found) == 4 and len(set(found.values())) == 4 and not {*found.values()} & {*cells}
    after = inside_text.set_aside(cells, found)
    assert len(set(after)) == len(set(cells)) and len({cell.lower() for cell in after}) == len({cell.lower() for cell in cells})


def test_no_word_of_few_people_stays_in_any_generated_column() -> None:
    """600 columns of numbers in six writings, texts of one to twenty people on one row or several: a text is set aside
    where ten people or fewer write its words, and left where eleven do; the numbers all stand."""
    draw = random.Random(20261225)
    writings: "list[typing.Callable[[float], str]]" = [
        lambda value: f"{value:.0f}", lambda value: f"{value:.2f}", lambda value: f"{value:.1f}".replace(".", ","),
        lambda value: f"{value:.0f} kg", lambda value: f"${value:,.2f}", lambda value: f"{value:.2E}"]
    words = ("see", "Kukun", "Velegin", "refused", "Gapesam", "bed", "left", "not detected", "ß", "é", "口")
    for column in range(600):
        write = writings[column % len(writings)]
        cells = [write(draw.uniform(1, 90_000)) for _row in range(200)]
        persons = [draw.randrange(60) for _row in range(200)]
        for _text in range(draw.randint(1, 6)):
            text = " ".join(draw.choice(words) for _word in range(draw.randint(1, 3)))
            if draw.random() < 0.4:
                text = f"{text} {draw.randint(1, 400)}"
            for who in draw.sample(range(60), draw.randint(1, 20)):
                many = draw.choice((1, 1, 3))
                cells += [text if draw.random() < 0.8 else text.upper()] * many
                persons += [who] * many
        found = inside_text.texts_of_few(cells, [], persons, FLOOR)
        after = inside_text.set_aside(cells, found)
        assert after[:200] == cells[:200], column
        people: "dict[str, set[int]]" = collections.defaultdict(set)
        for cell, who in zip(cells, persons):
            people[inside_text.typed_form(cell)].add(who)
        for was, now in zip(cells[200:], after[200:]):
            few = len(people[inside_text.typed_form(was)]) < FLOOR
            assert (was != now) == few, (column, was)


# -- the whole way, on an invented clinic ----------------------------------------------------------------------------

ONCE = "ask Kukun Velegin"
ALWAYS = "daughter Gapesam present"
DAYS = [f"Mar {day} 2021" for day in range(1, 14)]
NUMBERS = ("falls", "result", "cost", "weight", "comma", "assay")


def _clinic() -> "tuple[list[str], list[list[str]], Table]":
    """Rows of 1,600 invented patients: a count, a result of two decimals, an amount of money, a weight beside its unit, a
    dose with a comma, an assay with a sign beside one number in fifty, a date and a pressure. In each column `refused` on
    40 patients' rows, `<0.15` on one, a remark on one row of one patient and another on every row of a second one; in the
    results the day of 13 patients' last meal."""
    draw = random.Random(743)
    header = ["patient", "falls", "result", "cost", "weight", "comma", "assay", "seen", "pressure"]
    people = [who for who in range(1_600) for _row in range(13)][:ROWS]
    first = datetime.date(2022, 1, 1)
    rows = [[f"P{300000 + 7 * who}", f"{min(4, int(draw.expovariate(1)))}", f"{draw.lognormvariate(.5, .5):.2f}",
             f"${draw.randint(40, 400) / 4:.2f}", f"{draw.gauss(80, 12):.0f} kg", f"{draw.uniform(1, 9):.1f}".replace(".", ","),
             draw.choice(("<0.10", ">20")) if draw.random() < .02 else f"{draw.lognormvariate(.4, .5):.2f}",
             f"{first + datetime.timedelta(days=draw.randrange(700))}", f"{draw.gauss(128, 14):.0f}/{draw.gauss(76, 9):.0f}"]
            for who in people]
    for at in range(1, len(header)):
        for row in range(len(rows)):
            if people[row] == 7 + at:
                rows[row][at] = ALWAYS
        free = [row for row in range(len(rows)) if people[row] > 100]
        draw.shuffle(free)
        for text in ["refused"] * 40 + [ONCE, "<0.15"] + (DAYS if header[at] == "result" else []):
            rows[free.pop()][at] = text
    kinds = {name: S.VALUE for name in header[1:]}
    return header, rows, {"person": "patient", "declared": ["--person", "patient", "--decimal-comma", "comma"], "kinds": kinds}


@pytest.fixture(scope="module")
def clinic(tmp_path_factory: pytest.TempPathFactory) -> Table:
    folder = tmp_path_factory.mktemp("clinic")
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(cli, "_INSIDE_RECORD_SHIPPED", True)
        patch.setattr(inside, "default_places", lambda: S.places(folder))
        found = typing.cast(Table, S.run(folder, _clinic()))
        found["record"] = inside.load_record(sorted(S.places(folder).private.glob(f"*{inside.SUFFIX}"))[0])
    found["path"] = f"{folder / 'out' / 'sweep-profile.json'}"
    return found


def _drawn(table: Table, record: object, seed: int) -> "dict[str, list[str]]":
    twin, _inside = cli._twin_drawn(table["path"], contract.load_profile(table["path"]), record, seed)
    return {name: twinstore.column_cells(twin.held_columns[at]) for at, name in enumerate(twin.names)}


def _remarks(twin: "dict[str, list[str]]") -> "set[str]":
    return {f"{name}: {cell}" for name in twin for cell in twin[name] if cell in (ONCE, ALWAYS, *DAYS)}


def _dealt(table: Table) -> "dict[str, Table]":
    """The columns the record deals back spelling by spelling."""
    entries = table["record"]["zones"][inside_text.ZONE]["columns"]
    return {name: entries[name] for name in NUMBERS if name in entries and entries[name]["mode"] == inside_text.MODE_CENSUS}


def test_no_remark_of_one_patient_stands_in_the_record_or_in_a_twin(clinic: Table) -> None:
    """Mutant: `cli._texts_set_aside` answering nothing -- version 0.1.0's twins: both remarks in the counts, the results,
    the amounts, the weights and the volumes, on 1 and 12 or 13 rows, and the thirteen days."""
    assert set(clinic["exits"]) <= {0, 3}
    stored = json.dumps(clinic["record"], ensure_ascii=False).lower()
    for text in (ONCE, ALWAYS, *DAYS):
        assert text.lower() not in stored, text
    assert len(_dealt(clinic)) == len(NUMBERS)
    for seed in range(2):
        assert not _remarks(_drawn(clinic, clinic["record"], seed)), seed


def test_the_words_the_clinic_shares_stand_with_their_rows(clinic: Table) -> None:
    """Version 0.1.0 wrote every text of a column `text-1` where one of them held a telephone number or a day: the words an
    analysis has to read were lost with the one it may not see."""
    twin = _drawn(clinic, clinic["record"], 0)
    for name in _dealt(clinic):
        at = clinic["header"].index(name)
        real = collections.Counter(row[at] for row in clinic["real"])
        held = collections.Counter(twin[name])
        assert held["refused"] == real["refused"] >= 38 and held["<0.15"] == real["<0.15"] == 1, name
        aside = [cell for cell in held if inside_text.typed_form(cell) == "text-0"]
        texts = [ONCE, ALWAYS, *(DAYS if name == "result" else [])]
        assert sorted(held[cell] for cell in aside) == sorted(real[text] for text in texts), name


def test_a_census_that_never_set_a_text_aside_is_not_dealt(clinic: Table) -> None:
    """The record of version 0.1.0 holds the remark and no word that nobody counted its people: none of the column's
    spellings is dealt. A column with no text in it is dealt as before.

    Mutant: the word not asked for -- the remark stands in the twin, as the first half shows."""
    record = copy.deepcopy(clinic["record"])
    entries = record["zones"][inside_text.ZONE]["columns"]
    for name in _dealt(clinic):
        for pair in entries[name]["census"]:
            if pair[0] == "text-1":
                pair[0] = ONCE
    assert _remarks(_drawn(clinic, record, 0))
    for name in _dealt(clinic):
        del entries[name][inside_text.TEXTS_ASIDE]
    twin = _drawn(clinic, record, 0)
    assert not _remarks(twin)
    for name in _dealt(clinic):
        entries[name]["census"] = [pair for pair in entries[name]["census"]
                                   if pair[0] not in (ONCE, "refused") and not f"{pair[0]}".startswith("text-")]
    again = _drawn(clinic, record, 0)
    assert "<0.15" in again["falls"] and "<0.15" not in twin["falls"]


def test_the_report_says_what_stands_for_them(clinic: Table) -> None:
    assert generation.INSIDE_TYPED_NOTE[:60] in " ".join(clinic["report"].split())


def test_which_columns_are_read_for_them() -> None:
    """Numbers, dates and times; every other column's texts are the rare zone's or its own.

    Mutants: a role left out -- its remarks reach the record; the description's count of cells left out of its statistics
    asked -- it is nought in a column that writes a sign beside some of its numbers, whatever words stand among them."""
    cells = [f"{at}" for at in range(300)] + [ONCE]
    for role in (contract.ROLE_COUNT, contract.ROLE_CONTINUOUS, contract.ROLE_AFFIXED, contract.ROLE_COMPOUND,
                 contract.ROLE_JOINED, contract.ROLE_UNREPRESENTABLE, contract.ROLE_DATETIME, contract.ROLE_CLOCK):
        assert cli._texts_set_aside(cells, {"role": role}, None, FLOOR, ()) == {ONCE: "text-1"}, role
        # ...whatever the description counts, but a column of numbers alone.
        for count in ("n_unparsed", "n_left_out_of_statistics", "n_core_not_numeric"):
            assert cli._texts_set_aside(cells, {"role": role, count: 0}, None, FLOOR, ()), (role, count)
        assert not cli._texts_set_aside(cells, {"role": role, "n_numeric": 301, "n_present": 301}, None, FLOOR, ()), role
        assert not cli._texts_set_aside(cells, {"role": role}, None, FLOOR, (ONCE,)), role
    for role in (contract.ROLE_TEXT, contract.ROLE_LONG_TAIL, contract.ROLE_CATEGORICAL, contract.ROLE_BINARY,
                 contract.ROLE_CONSTANT, contract.ROLE_IDENTIFIER, contract.ROLE_EMPTY):
        assert not cli._texts_set_aside(cells, {"role": role}, None, FLOOR, ()), role
