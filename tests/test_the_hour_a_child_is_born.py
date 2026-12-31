"""The hour a child is born, typed in a note without a colon, stays its hour (plan P4-D917).

`born 1105, 3420 g` says five past eleven. The one reader of old births (plan
P4-D771) took every number from 1000 to 1937 behind a word of birth for the
year in which somebody past 89 was born, and a made-up note got a later one:
of 100 births of a delivery room the 40 between 10:00 and 19:36 stood in the
evening, in a twin that all five checks let go. `born by section. EBL 1200`
lost its litre of blood the same way. Nobody born before 1860 lived in the last
fifty years, and no clock shows a number from 1860 to 1899: before 1860 a number
is a year of birth only where the text says that it is a year. From 1860 on
every year keeps its guard. Every note is invented, from a seed.
"""

from __future__ import annotations

import csv
import datetime
import io
import pathlib
import random
import re
import statistics

import pytest

import check_tables as tables
import test_few_rows_a_patient as few_rows
import test_numbers_of_few_in_texts as remarks
from synthtwin import inside_text, taxonomy, twin_checks

ROWS = 20_000
DAY = 1440
# The hours the program moved, and the 37 minutes of the evening that may be somebody's year of birth (`born 1925`).
FROM, YEARS, TO = 600, 1140, 1177


def _typed(minute: int, colon: bool = False) -> str:
    return f"{minute // 60:02d}{':' if colon else ''}{minute % 60:02d}"


# -- the one reader, asked by the writer and by the last check ---------------------------------------------------------------------

# What says a year: from 1860 on a word of birth is enough, before it `in`, `year` or a date.
YEARS_OF_BIRTH = (
    ("born 1925", 1925), ("Pt born 1899, lives alone", 1899), ("born 1860", 1860), ("DOB 3/4/1926", 1926), ("D.O.B. 4-Mar-1926", 1926), ("year of birth 1931", 1931), ("born 4 March 1926", 1926),
    ("born in 1894", 1894), ("born in 1553", 1553), ("born in Oldford in 1553", 1553), ("born in \u0661\u0665\u0665\u0663 seen", 1553), ("born in the year 1879", 1879), ("Pt, year of birth 1853", 1853),
    ("year of birth: 1200", 1200), ("Birth year 1105", 1105), ("YOB 1105", 1105), ("Y.O.B. 1105", 1105), ("y o b: 1105", 1105), ("birthyear 1105", 1105), ("DOB 3/4/1853", 1853), ("DOB 4-Mar-1105", 1105),
    ("nacida en 1853", 1853), ("nascido em 1853", 1853), ("nato nel 1853", 1853), ("geboren im Jahr 1853", 1853), ("nacido el a\u00f1o 1853", 1853), ("n\u00e9 l'ann\u00e9e 1853", 1853),
    ("nato, anno 1853", 1853), ("nascida no ano 1853", 1853),
)
# ...and what says none: a time of the day, a loss of blood, a weight without its unit, a count.
NO_YEARS_OF_BIRTH = (
    "Born 1105, 3420 g", "Time of birth 1105", "Baby born 1105 by section", "Infant born vaginally 1430, cried at once", "Birth 3/14 1105", "born 3/14/2026 1105", "DOB 3/14/2026 1105", "Born: 1105",
    "Born 1000", "Born 1859", "Born 1850, Apgar 7", "Born 1275 and well", "Born by section. EBL 1200, uterus firm", "Born 39w, WBC 1250", "Mother is 38 year old. Born 1105", "DOB 1105", "Born in OR 2, 1105",
    "Born in room 1105", "Born in 2 1105", "Born 0005", "Born 0937", "Born 2359", "Born 1937 g", "born at 1925", "Mother is a year older. Child of birth 1105", "Year 2 birth 1105",
)


def _asked_by_the_writer(text: str) -> "set[int]":
    tokens = inside_text._tokens_read(text)
    return {inside_text._old_birth(tokens, at) for at in range(len(tokens)) if inside_text._figured(tokens[at])} - {0}


@pytest.mark.parametrize("text, year", YEARS_OF_BIRTH)
def test_a_year_of_birth_keeps_its_guard(text: str, year: int) -> None:
    """Read by both sides, as before this plan. Mutants: no question whether a year is said (`born in 1553` is let go); each word of `_SAYS_A_YEAR` left out; no `year of
    birth`, no `Y.O.B.`, no date; the first year 1861 or 1900 (`born 1860` is let go)."""
    assert (text, taxonomy.old_years_of_birth(text), twin_checks._old_ages_in(text), _asked_by_the_writer(text)) == (text, (year,), {year}, {year})


@pytest.mark.parametrize("text", NO_YEARS_OF_BIRTH)
def test_a_time_or_an_amount_behind_a_birth_is_no_year(text: str) -> None:
    """Red before for twenty of them. Mutants: the first year 1859 (`Born 1859`) or 1000; the figure between the word and the number passed over (`in 2 1105`); two of
    the three words of `year of birth` taken for all."""
    assert (text, taxonomy.old_years_of_birth(text), twin_checks._old_ages_in(text), _asked_by_the_writer(text)) == (text, (), set(), set())


def test_a_year_written_as_b_is_read_by_neither_side_as_before() -> None:
    """A limit of plan P4-D771, pinned there too (`NOT_SEEN` of `test_one_reader_of_old_ages`)."""
    assert taxonomy.old_years_of_birth("b. 1928") == () and twin_checks._old_ages_in("b. 1928") == set()


# -- a column of notes, learned and written again ----------------------------------------------------------------------------------


def _hours(cells: "list[str]") -> "list[int]":
    """The minute of the day each note gives a birth; one that is no time fails the test."""
    found = [re.search(r"(?:[Bb]orn|birth) (\d\d):?(\d\d)\b", cell) for cell in cells]
    times = [(int(each[1]), int(each[2])) for each in found if each]
    assert all(hour < 24 and minute < 60 for hour, minute in times)
    return [60 * hour + minute for hour, minute in times]


def _shares(minutes: "list[int]") -> "list[float]":
    """Of all births those of the night, the morning, the hours the program moved, and the evening."""
    ends = (0, 480, FROM, TO, DAY)
    return [sum(ends[at] <= minute < ends[at + 1] for minute in minutes) / len(minutes) for at in range(4)]


def _alike(real: "list[int]", twin: "list[int]") -> None:
    """No hour of the day lost: each stretch within .07 of its share -- the limit's .026 and what a draw of 1,500 varies by -- and mean and spread within half an hour."""
    assert len(twin) == len(real) and min(twin) < 30 and max(twin) > DAY - 30
    assert all(abs(there - here) < 0.07 for here, there in zip(_shares(real), _shares(twin))), (_shares(real), _shares(twin))
    assert abs(statistics.fmean(twin) - statistics.fmean(real)) < 30 and abs(statistics.pstdev(twin) - statistics.pstdev(real)) < 30


@pytest.mark.parametrize("colon", [False, True])
def test_the_hour_a_child_is_born_stays_in_its_note(colon: bool) -> None:
    """1,500 births at any hour, one a mother, told in three ways. Red before for those typed without a colon: none of the 600 between 10:00 and 19:36 is left there. With the colon the last 37 minutes
    stay as well, which is the way round the limit."""
    draw = random.Random(f"hours {colon}")
    cells = []
    for _row in range(1500):
        told = draw.choice(("Born {}, {} g", "Time of birth {}, {} g", "Baby born {} by section, {} g")).format(_typed(draw.randrange(DAY), colon), round(draw.gauss(3350, 480)))
        cells += [f"{told}, Apgar {draw.choice((7, 8, 8, 9, 9, 10))}. BP {round(draw.gauss(126, 14))}/{round(draw.gauss(76, 9))}"]
    twin, _entry = remarks._twin(cells, list(range(1500)))
    _alike(_hours(cells), _hours(twin))
    evening = [sum(YEARS <= minute < TO for minute in _hours(some)) / 1500 for some in (cells, twin)]
    assert abs(evening[1] - evening[0]) < 0.025 if colon else evening[1] == 0.0


def test_a_loss_of_blood_and_a_count_behind_a_birth_stay_amounts() -> None:
    """Typed without a unit right after the birth. Red before: every loss of 1,000 to 1,900 ml became one of 1,938 or more."""
    draw = random.Random(17)
    cells = [f"Born by {draw.choice(('section', 'forceps', 'SVD'))}. EBL {50 * round(max(100.0, draw.lognormvariate(6.4, 0.5)) / 50)}, {round(draw.gauss(3350, 480))} g, Apgar {draw.choice((7, 8, 9, 9))}. "
             f"BP {round(draw.gauss(116, 14))}/{round(draw.gauss(70, 9))}" for _row in range(1500)]
    twin, _entry = remarks._twin(cells, list(range(1500)))
    real, false = ([int(found[1]) for found in (re.search(r"EBL (\d+)", cell) for cell in some) if found] for some in (cells, twin))
    assert len(false) > 1450 and abs(statistics.fmean(false) / statistics.fmean(real) - 1) < 0.06
    assert all(abs(sum(low <= loss < high for loss in false) / len(false) - sum(low <= loss < high for loss in real) / len(real)) < 0.04 for low, high in ((0, 1000), (1000, 1880), (1880, 99999)))


def test_hours_of_birth_and_years_of_birth_in_one_column_each_stay_what_they_are() -> None:
    """The notes of a practice that sees newborns and the very old: the hours stay, and no made-up note shows a year before 1938."""
    draw = random.Random(23)
    cells = []
    for row in range(2500):
        old = draw.randrange(1890, 1938) if draw.random() < 0.3 else draw.randrange(1938, 2000)
        cells += [f"Born {_typed(draw.randrange(DAY))}, {round(draw.gauss(3350, 480))} g, cried at once" if row % 2 else
                  f"Pt {draw.choice((f'born in {old}', f'DOB {draw.randrange(1, 13)}/{draw.randrange(1, 29)}/{old}', f'year of birth {old}'))}, lives alone, walks with a cane"]
    twin, _entry = remarks._twin(cells, list(range(2500)))
    said = [int(year) for cell in twin for year in re.findall(r"(?:born in|DOB \d+/\d+/|year of birth) ?(\d{4})", cell)]
    assert len(said) > 800 and min(said) > taxonomy.year_cutoff(taxonomy.SAFE_HARBOR_REFERENCE_YEAR)
    assert not any(taxonomy.old_years_of_birth(cell) for cell in twin)
    hours = [[60 * int(found[1]) + int(found[2]) for found in (re.match(r"Born (\d\d)(\d\d), ", cell) for cell in some) if found] for some in (cells, twin)]
    assert all(abs(there - here) < 0.08 for here, there in zip(_shares(hours[0]), _shares(hours[1]))), [_shares(some) for some in hours]


# -- the shipped commands ----------------------------------------------------------------------------------------------------------


def _delivery_room() -> str:
    """20,000 births of some 11,000 mothers: sections planned by day, the rest at any hour, one birth in 30 of twins five minutes apart; the hour in the note in three ways and in a column of its own,
    the weight and the Apgar score beside it."""
    draw = random.Random(917)
    lines: "list[list[str]]" = []
    person = 0
    while len(lines) < ROWS:
        person += 1
        day = datetime.date(2017, 1, 1) + datetime.timedelta(days=draw.randrange(1500))
        for _birth in range(draw.choice((1, 1, 1, 2, 2, 3))):
            planned = draw.random() < 0.25
            first = min(DAY - 10, max(0, round(draw.gauss(660, 120)))) if planned else draw.randrange(DAY - 5)
            for minute in ((first, first + 5) if draw.random() < 1 / 30 else (first,)):
                grams = round(draw.gauss(3350, 480))
                told = draw.choice((f"Baby girl born {_typed(minute)}, {grams} g, cried at once", f"Baby boy born {_typed(minute)}, {grams} g, to the breast", f"Time of birth {_typed(minute)}, {grams} g"))
                lines += [[f"{10_000_000 + 37 * person}", f"{day}", _typed(minute, True), f"{grams}", f"{draw.choice((7, 8, 8, 9, 9, 10))}", told]]
            day += datetime.timedelta(days=draw.randrange(400, 1200))
    text = io.StringIO()
    csv.writer(text, lineterminator="\n").writerows([["pid", "delivered", "born_at", "grams", "apgar", "note"], *lines[:ROWS]])
    return text.getvalue()


def test_a_delivery_room_keeps_its_births_by_day_through_the_shipped_commands(tmp_path: pathlib.Path) -> None:
    """Described, answered and written. Red before: of the births that the notes put between 10:00 and 19:36 none was left there. The hour in a column of its own keeps the last 37 minutes too."""
    made = few_rows._made(tmp_path, "births", _delivery_room(), {"grams": "measurement", "apgar": "measurement", "note": "text"})
    _alike(_hours(made.real["note"]), _hours(made.twin["note"]))
    own = [_shares([60 * int(cell[:2]) + int(cell[3:5]) for cell in some["born_at"]]) for some in (made.real, made.twin)]
    assert all(abs(there - here) < 0.02 for here, there in zip(*own)), own
    assert not any(twin_checks._old_ages_in(cell) for cell in made.twin["note"])


def _practice(seed: int, first: int) -> tables.Rows:
    """Visits of 700 people, four each, some of them born before 1938: each such year is few people's."""
    draw = random.Random(seed)
    lines: tables.Rows = []
    for person in range(700):
        born = draw.randrange(1915, 1938) if draw.random() < 0.08 else draw.randrange(1938, 2005)
        for _visit in range(4):
            told = draw.choice((f"born {born}, lives alone", f"Pt born {born}, walks well", f"born {born}, eats well"))
            lines += [[f"{first + 37 * person}", f"{born}", f"{told}, {' '.join(draw.choice(remarks.WORDS) for _word in range(4))}"]]
    return lines


def test_the_last_check_refuses_a_birth_of_1925_and_lets_five_past_eleven_go(tmp_path: pathlib.Path) -> None:
    """`born 1925` of few people stands in five cells of a twin: refused, as before. `Born 1105` in five others: let go; before this plan it was refused as a birth of the year 1105."""
    head = ["pid", "birth_year", "note"]
    real = _practice(1, 10_000_000)
    twin = [[pid, f"{max(1938, int(year))}", re.sub(r"born (\d{4})", lambda found: f"born {max(1938, int(found[1]))}", note)] for pid, year, note in _practice(2, 90_000_000)]

    def said_of(name: str, rows: tables.Rows) -> str:
        (tmp_path / name).mkdir()
        return tables.lines_of(tables.checked(tmp_path / name, head, real, rows, person="pid"), "C4")

    clean = said_of("clean", twin)
    assert "an exact age above" not in clean, clean
    held = [year for _pid, year, note in real if "born 1925" in note]
    assert 0 < len(held) < 11 * 4
    for text, refused in (("born 1925", True), ("Born 1105", False)):
        spoilt = [[*row[:2], re.sub(r"born \d{4}", text, row[2])] if at % 500 == 3 else row for at, row in enumerate(twin)]
        said = said_of(text.replace(" ", ""), spoilt)
        assert ("an exact age above" in said) is refused, (text, said)
