"""The numbers one to ten people have, and the texts a twin makes up (plan P4-D745).

A remark of the twin is made up from what the private record keeps of the real
ones. The people of a word and of a sentence's form were always counted; those
of a number were not, so a made-up remark could hold the year one patient was
born in, the last four figures of a telephone, or a chart number with its first
figure changed. Every column here is invented, from a seed: ordinary remarks
with twenty-eight kinds of a person's numbers typed inside a sentence, each by
twelve patients, no two the same.
"""

from __future__ import annotations

import collections
import json
import random
import re
import statistics
import types
import typing

import pytest

from synthtwin import inside_text, taxonomy

ROWS = 3000
PEOPLE = 1000
FLOOR = 11
HOLDERS = 12
WORDS = ("drain", "dry", "left", "clean", "seen", "today", "again", "better", "walks", "sleeps", "eats", "calm", "warm",
         "moved", "told", "family", "waits", "rested", "awake", "asked")
MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November",
          "December")
LABELS = ("given", "held", "delayed", "refused", "late", "early", "asked", "stopped")


def _of_nobody(found: object) -> bool:
    """Whether a column's filter holds no number of few people: none at all, or one with nothing in it but its own mark, which stands, since
    plan P4-D771, wherever a number made up there may come out as one of 90 or more, for the writer to ask."""
    return found in ({}, inside_text._filter_of([inside_text._SEP]))


def _figures(draw: random.Random, size: int) -> str:
    return draw.choice("123456789") + "".join(draw.choice("0123456789") for _ in range(size - 1))


def _a_persons_texts(draw: random.Random) -> "list[tuple[str, str]]":
    """A sentence of each kind with what must not come back: the number as the person's text writes it, or its telling part."""
    year, month, day = draw.randrange(1927, 1936), draw.randrange(1, 13), draw.randrange(1, 29)
    seven, ten = f"{_figures(draw, 3)}-{_figures(draw, 4)}", f"{_figures(draw, 3)}-{_figures(draw, 3)}-{_figures(draw, 4)}"
    five = [_figures(draw, 5) for _ in range(4)]
    four = [_figures(draw, 4) for _ in range(4)]
    long = [_figures(draw, 8) for _ in range(2)]
    social = f"{_figures(draw, 3)}-{_figures(draw, 2)}-{_figures(draw, 4)}"
    card = f"{draw.randrange(1, 10)}EG{draw.randrange(1, 10)}-TE{draw.randrange(1, 10)}-MK{draw.randrange(10, 99)}"
    net = ".".join(f"{draw.randrange(20, 250)}" for _ in range(4))
    here = f"{draw.randrange(30, 48)}.{_figures(draw, 4)}, -{draw.randrange(70, 99)}.{_figures(draw, 4)}"
    row = _figures(draw, 10)
    old = draw.randrange(91, 106)
    return [
        (f"called {seven} twice", seven), (f"rang {ten} twice", ten), (f"phoned ({ten[:3]}) {ten[4:]}", ten[4:]),
        (f"phone {row} left", row), (f"seen {month}/{day}/{year} there", f"{month}/{day}/{year}"),
        (f"seen on {year}-{month:02d}-{day:02d}", f"{year}-{month:02d}-{day:02d}"), (f"back {month}/{day}/{year % 100} again", f"{month}/{day}/{year % 100}"),
        (f"came {MONTHS[month - 1]} {day}, {year} again", f"{MONTHS[month - 1]} {day}, {year}"),
        (f"left {day}-{MONTHS[month - 1][:3]}-{year}", f"{day}-{MONTHS[month - 1][:3]}-{year}"),
        (f"moved in {year}-{month:02d} there", f"{year}-{month:02d}"), (f"born in {year}", f"born in {year}"),
        (f"aged {old} today", f"aged {old}"), (f"{old} years old", f"{old} years old"), (f"chart {five[0]} lost", five[0]),
        (f"folder {four[0]} lost", four[0]), (f"case 7{five[1]} closed", f"7{five[1]}"), (f"record {long[0]} moved", long[0]),
        (f"number {social} asked", social), (f"moved to {five[2]}", five[2]), (f"code {five[3]}-{four[1]}", f"{five[3]}-{four[1]}"),
        (f"lives at {four[2]} Elm Street", four[2]), (f"room {four[3]} window", four[3]), (f"plate QXZ {four[0]}", four[0]),
        (f"member K{long[1]}", long[1]), (f"card {card}", card), (f"device 00{five[0]} back", f"00{five[0]}"),
        (f"at {net} online", net), (f"at {here}", here),
    ]


def _an_ordinary_number(draw: random.Random) -> str:
    """The numbers of an ordinary chart, each of enough people or with a tail of few."""
    return draw.choice((
        f"pain {draw.randrange(0, 11)}/10", f"BP {round(draw.gauss(124, 14))}/{round(draw.gauss(74, 9))}",
        f"{draw.choice((5, 5, 10, 20, 40))} mg", f"POD {draw.randrange(1, 7)}", f"x{draw.randrange(1, 6)} days",
        f"#{draw.choice((16, 18, 18, 20))} IV", f"temp {draw.gauss(36.9, 0.4):.1f}", f"HR {round(draw.gauss(82, 12))}",
        f"L{draw.choice((3, 4))}-L5",
    ))


def _remarks(personal: bool, seed: int = 5, rows: int = ROWS) -> "tuple[list[str], list[int], list[str]]":
    """Invented remarks, each row's person, and what no made-up remark may hold."""
    draw = random.Random(seed)
    cells = []
    for _row in range(rows):
        words = [draw.choice(WORDS) for _ in range(draw.randrange(3, 9))]
        if draw.random() < 0.6:
            words.insert(draw.randrange(len(words)), _an_ordinary_number(draw))
        cells += [" ".join(words)]
    persons = [row % PEOPLE for row in range(rows)]
    theirs: "list[str]" = []
    if personal:
        places = draw.sample(range(PEOPLE), HOLDERS * 28)
        for turn in range(HOLDERS):
            for at, (text, number) in enumerate(_a_persons_texts(draw)):
                cells[places[turn * 28 + at]] = text
                theirs += [number]
    return cells, persons, theirs


def _stand_in(cells: "list[str]", keep: "tuple[str, ...]" = ()) -> "list[str]":
    """The description's twin of a column: a filler of a value's length for each that is not published."""
    names: "dict[str, str]" = {spelling: spelling for spelling in keep}
    for cell in cells:
        if cell not in names:
            mark = f"~{len(names):x}"
            names[cell] = "!" * max(1, len(cell) - len(mark)) + mark
    return [names[cell] for cell in cells]


def _twin(cells: "list[str]", persons: "list[int]", mode: str = inside_text.MODE_FREE, keep: "tuple[str, ...]" = (),
          seed: int = 7) -> "tuple[list[str], dict[str, object]]":
    entry = inside_text.entry_of(cells, mode, list(keep), persons, FLOOR)
    assert entry is not None
    written = inside_text.write_column(inside_text.zone_of({"c": entry}), "c", _stand_in(cells, keep), seed)
    assert written is not None
    return written, entry


def _shared_numbers(cells: "list[str]", persons: "list[int]") -> "set[str]":
    """The whole numbers of four figures or more eleven people or more have."""
    who: "dict[str, set[int]]" = {}
    for cell, person in zip(cells, persons):
        for number in re.findall(r"(?<!\d)\d{4,}(?!\d)", cell):
            who.setdefault(number, set()).add(person)
    return {number for number in who if len(who[number]) >= FLOOR}


def _parts(theirs: "list[str]", shared: "set[str]") -> "list[str]":
    """The whole numbers of four figures or more in them, but the years nobody of 90 was born in and what eleven people have."""
    found = {part for number in theirs for part in re.findall(r"(?<![\d.])\d{4,}(?!\.?\d)", number)} - shared
    return sorted(part for part in found if len(part) > 4 or not 1938 <= int(part) < 2100)


def _told(twin: "list[str]", theirs: "list[str]", shared: "set[str]") -> "list[str]":
    """The numbers of one patient a twin's column holds, whole or in a part of four figures or more, in any case of letters. Both
    are looked for as `_parts` takes a part, behind no point: the four decimals of a made-up place are somebody's last four figures
    in one draw of three, or somebody's folder."""
    text = "\n".join(twin).casefold()
    numbers = [number.casefold() for number in theirs if number not in shared]
    return ([number for number in numbers if re.search(rf"(?<![\d.]){re.escape(number)}(?!\d)", text)]
            + [part for part in _parts(theirs, shared) if re.search(rf"(?<![\d.]){part}(?!\d)", text)])


def _opened_otherwise(twin: "list[str]", theirs: "list[str]") -> int:
    """How many long numbers of one patient stand in the twin with their first figure alone changed."""
    ends = {(len(number), number[1:]) for cell in twin for number in re.findall(r"\d{5,}", cell)}
    longs = {piece for number in theirs for piece in re.findall(r"\d{5,}", number)}
    return sum(1 for number in longs if (len(number), number[1:]) in ends or (len(number) + 1, number) in ends)


# -- none of them comes back ---------------------------------------------------------------------------------------------


def test_a_made_up_remark_holds_no_number_of_one_patient() -> None:
    cells, persons, theirs = _remarks(True)
    twin, _entry = _twin(cells, persons)
    assert _told(twin, theirs, _shared_numbers(cells, persons)) == []
    assert _opened_otherwise(twin, theirs) == 0


def test_mutant_without_the_count_of_people_the_numbers_come_back(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(inside_text, "_numbers_of_few", lambda cells, tokens_of, persons, floor, labels, *_more: {})
    cells, persons, theirs = _remarks(True)
    twin, _entry = _twin(cells, persons)
    assert len(_told(twin, theirs, _shared_numbers(cells, persons))) >= 10
    assert _opened_otherwise(twin, theirs) >= 10


def _labels(seed: int = 9) -> "tuple[list[str], list[int], list[str]]":
    """A short list eight usual labels fill, and beside them the same sentences of twelve patients a kind."""
    draw = random.Random(seed)
    cells = [draw.choice(LABELS) for _ in range(ROWS)]
    persons = [row % PEOPLE for row in range(ROWS)]
    theirs: "list[str]" = []
    places = draw.sample(range(PEOPLE), HOLDERS * 28)
    for turn in range(HOLDERS):
        for at, (text, number) in enumerate(_a_persons_texts(draw)):
            cells[places[turn * 28 + at]] = text
            theirs += [number]
    return cells, persons, theirs


def test_a_made_up_label_holds_no_number_of_one_patient() -> None:
    cells, persons, theirs = _labels()
    twin, entry = _twin(cells, persons, inside_text.MODE_TAIL, LABELS)
    assert _told(twin, theirs, _shared_numbers(cells, persons)) == []
    assert _opened_otherwise(twin, theirs) == 0
    assert entry[inside_text.NUMBERS_OF_FEW]


def test_mutant_labels_whose_numbers_nobody_counts_hold_them(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(inside_text, "_numbers_of_few", lambda cells, tokens_of, persons, floor, labels, *_more: {})
    cells, persons, theirs = _labels()
    twin, _entry = _twin(cells, persons, inside_text.MODE_TAIL, LABELS)
    assert _told(twin, theirs, _shared_numbers(cells, persons))


def test_a_code_a_size_and_a_dose_of_few_people_stay_in_a_list() -> None:
    """A label that is no text in words is learned as it was: a rare code or size is no person's number (the owner's ruling)."""
    draw = random.Random(4)
    keep = tuple(f"size {size}" for size in range(1, 9))
    cells = [draw.choice(keep) for _ in range(ROWS)]
    for row in range(0, 900):
        cells[row] = draw.choice((f"{draw.randrange(10, 99)}G X {draw.randrange(1, 9)}.{draw.randrange(0, 9)}CM",
                                  f"K{draw.randrange(10, 99)}.{draw.randrange(100, 999)}", f"{draw.randrange(2, 90) * 5} mg"))
    persons = [row % PEOPLE for row in range(ROWS)]
    entry = inside_text.entry_of(cells, inside_text.MODE_TAIL, list(keep), persons, FLOOR)
    assert entry is not None and _of_nobody(entry[inside_text.NUMBERS_OF_FEW])


def test_the_private_record_keeps_none_of_them_in_figures() -> None:
    for cells, persons, theirs, mode, keep in ((*_remarks(True), inside_text.MODE_FREE, ()), (*_labels(), inside_text.MODE_TAIL, LABELS)):
        entry = inside_text.entry_of(cells, mode, list(keep), persons, FLOOR)
        assert entry is not None
        # ...but the two filters, whose letters and figures are no numbers of anybody.
        record = json.dumps({key: entry[key] for key in entry if key not in (inside_text.NUMBERS_OF_FEW, "rare")})
        parts = _parts(theirs, _shared_numbers(cells, persons))
        assert [part for part in parts if re.search(rf"(?<![\d.]){part}(?!\d)", record)] == []


# -- the others stay what they were ------------------------------------------------------------------------------------


def test_a_column_of_shared_numbers_is_written_as_before(monkeypatch: pytest.MonkeyPatch) -> None:
    """Byte for byte: where every number is of eleven people or more there is nothing to stand in."""
    draw = random.Random(8)
    cells = [f"{draw.choice(WORDS)} pain {draw.randrange(0, 11)}/10 {draw.choice(WORDS)} {draw.choice((5, 10, 20))} mg"
             f" {draw.choice(WORDS)}" for _ in range(ROWS)]
    persons = [row % PEOPLE for row in range(ROWS)]
    twin, entry = _twin(cells, persons)
    assert _of_nobody(entry[inside_text.NUMBERS_OF_FEW])
    monkeypatch.setattr(inside_text, "_numbers_of_few", lambda cells, tokens_of, persons, floor, labels, *_more: {})
    monkeypatch.setattr(inside_text, "_tells_of_few", lambda writer, text: False)
    assert _twin(cells, persons)[0] == twin


def _counted(cells: "list[str]") -> "collections.Counter[str]":
    return collections.Counter(number for cell in cells for number in re.findall(r"(?<![\d.])\d+(?:\.\d+)?(?!\.?\d)", cell))


def test_the_ordinary_numbers_of_a_chart_keep_their_frequencies(monkeypatch: pytest.MonkeyPatch) -> None:
    """`pain 7/10`, `BP 120/80`, `5 mg`, `L4-L5`, `POD 2`, `x3 days`, `#18 IV`: written as often as without the count of people."""
    cells, persons, _theirs = _remarks(True)
    twin, _entry = _twin(cells, persons)
    monkeypatch.setattr(inside_text, "_numbers_of_few", lambda cells, tokens_of, persons, floor, labels, *_more: {})
    before, _entry = _twin(cells, persons)
    now, then = _counted(twin), _counted(before)
    for number, _times in _counted(cells).most_common(20):
        most = max(now[number], then[number])
        assert abs(now[number] - then[number]) <= 5 * most ** 0.5 + 5, (number, then[number], now[number])
    small = [sorted(float(number) for number in counted.elements() if float(number) < 200) for counted in (now, then)]
    for part in (0.1, 0.25, 0.5, 0.75, 0.9):
        one, other = (each[int(part * len(each))] for each in small)
        assert abs(one - other) <= 0.15 * other + 1, (part, one, other)
    figures = [sum(1 for cell in column if any(each.isdigit() for each in cell)) / ROWS for column in (twin, before)]
    assert abs(figures[0] - figures[1]) < 0.02


# -- an age of 90 or more, and what stands in ----------------------------------------------------------------------------


def test_an_age_of_90_or_more_is_in_no_made_up_remark_however_many_have_it() -> None:
    draw = random.Random(6)
    cells = []
    for row in range(ROWS):
        words = [draw.choice(WORDS) for _ in range(draw.randrange(3, 7))]
        said = draw.choice((f"aged {draw.randrange(60, 99)}", f"{draw.randrange(60, 99)} years old", f"born in {draw.randrange(1927, 1965)}", ""))
        cells += [" ".join([*words, said, draw.choice(WORDS)]).replace("  ", " ")]
    persons = [row % PEOPLE for row in range(ROWS)]
    twin, _entry = _twin(cells, persons)
    ages = [int(found) for cell in twin for found in re.findall(r"\baged (\d+)", cell) + re.findall(r"\b(\d+) years old", cell)]
    years = [int(found) for cell in twin for found in re.findall(r"\bborn in (\d{4})", cell)]
    assert len(ages) > 150 and len(years) > 50
    # ...the twin puts a year where an age stood, as it always did (`aged 1964`): nobody's age.
    assert [age for age in ages if taxonomy.TOP_CODE <= age <= 125] == []
    assert min(years) > taxonomy.year_cutoff(taxonomy.SAFE_HARBOR_REFERENCE_YEAR)


def _few(*numbers: str) -> "dict[str, object]":
    """The filter that holds these numbers."""
    found = inside_text._filter_new(len(numbers))
    for number in numbers:
        inside_text._filter_add(found, number)
    return inside_text._filter_written(found)


def test_what_stands_in_is_drawn_and_is_never_an_old_year_or_a_small_postal_area() -> None:
    """One reading back the twin's number cannot say which it was: always the next one up would tell."""
    steps = collections.Counter()
    for each in range(300):
        other = inside_text._another_number("142", _few("142"), [each + 1], inside_text._NEAR, {})
        assert other != "142"
        steps[int(other) - 142] += 1
    assert len(steps) >= 6 and max(steps.values()) < 100 and min(steps) < 0 < max(steps)
    state = [11]
    few = _few("142")
    for how in (inside_text._NEAR, inside_text._TENTH, inside_text._ANEW, inside_text._PART):
        for written in ("1937", "1931", "1899", "20399", "03655", "1938", "2031", "05912", "821550123", "7", "0142", "12.5", "88213"):
            for _turn in range(200):
                other = inside_text._another_number(written, few, state, how, {})
                assert other != written and len(other) == len(written), (written, other)
                assert not 1900 <= int(other.replace(".", "")) <= 1937 or "." in other or other[:1] == "0"
                assert not (len(other) in (5, 9) and other[:3] in inside_text._SMALL_POSTAL_AREAS)


def test_a_scale_whose_every_value_few_people_have_keeps_its_shape() -> None:
    """Three hundred different glucose readings in a small column: each is of few people, and none says who."""
    draw = random.Random(12)
    cells = [f"glucose {round(draw.gauss(150, 30))} {draw.choice(WORDS)}" for _ in range(1200)]
    persons = [row % 600 for row in range(1200)]
    twin, entry = _twin(cells, persons)
    real, made = [[int(found) for cell in column for found in re.findall(r"glucose (\d+)", cell)] for column in (cells, twin)]
    assert abs(statistics.fmean(real) - statistics.fmean(made)) < 4
    assert 0.85 < statistics.pstdev(made) / statistics.pstdev(real) < 1.15


@pytest.mark.parametrize("longest", [1_200, 2_000, 4_000])
def test_hours_and_minutes_stay_hours_and_minutes(longest: int) -> None:
    """A length of stay in hours and minutes past a day (`96:40`), most of its minutes somebody's but not all: enough of them
    may stand for the twin to write every one as hours and minutes, off no template and about as long (plan
    P4-D761). Red where every minute around one must be somebody's (then the writer finds none left and keeps the
    description's own signs, `$!!R`)."""
    draw = random.Random(longest)
    real = [f"{minutes // 60}:{minutes % 60:02d}" for minutes in (draw.randint(7, longest) for _row in range(ROWS))]
    persons = list(range(ROWS))
    twin, _entry = _twin(real, persons)
    odd = [cell for cell in twin if not re.fullmatch(r"\d{1,2}:[0-5]\d", cell) or int(cell.split(":")[0]) > longest // 60]
    assert not odd, odd[:5]
    assert abs(statistics.median(int(cell.split(":")[0]) for cell in twin)
               - statistics.median(int(cell.split(":")[0]) for cell in real)) <= longest // 400


def test_a_minute_that_stands_alone_is_no_minute_of_the_twin() -> None:
    """Where few of the minutes around one are somebody's, one patient's own is still in no made-up text (plan P4-D761)."""
    beside = [f"{hour}:30" for hour in range(12)]
    held = {each: [1] for each in beside[:3]}
    assert not inside_text._all_somebodys(beside, held, True)
    assert inside_text._all_somebodys(beside, {**held, beside[5]: [2]}, True)
    assert not inside_text._all_somebodys(beside, {each: [1] for each in beside[:11]}, False)
    assert inside_text._all_somebodys(beside, {each: [1] for each in beside}, False)


def test_a_day_among_days_that_all_are_somebody_s_stays_a_day(monkeypatch: pytest.MonkeyPatch) -> None:
    """Remarks with a day of one year each, most days of one to ten people: another day would be another patient's as well,
    so the days are written as often as without the count of people. Red without `_beside_in_time`: a third of them go."""
    draw = random.Random(13)
    cells = [f"seen on {draw.randrange(1, 13)}/{draw.randrange(1, 29)}/2022 {draw.choice(WORDS)}" if draw.random() < 0.7
             else " ".join(draw.choice(WORDS) for _ in range(5)) for _ in range(ROWS)]
    persons = [row % PEOPLE for row in range(ROWS)]
    of_few = [day for day, times in collections.Counter(cell.split()[2] for cell in cells if "/" in cell).items() if times < FLOOR]
    assert len(of_few) > 200
    twin, _entry = _twin(cells, persons)
    monkeypatch.setattr(inside_text, "_numbers_of_few", lambda cells, tokens_of, persons, floor, labels, *_more: {})
    before, _entry = _twin(cells, persons)
    share = [sum(1 for cell in column if re.search(r"\d+/\d+/2022", cell)) / ROWS for column in (before, twin)]
    assert share[0] > 0.4 and share[0] - share[1] < 0.02, share


# -- the same numbers in other writings ------------------------------------------------------------------------------------


ARABIC = "".maketrans("0123456789", "\u0660\u0661\u0662\u0663\u0664\u0665\u0666\u0667\u0668\u0669")
PLAIN = "".maketrans("\u0660\u0661\u0662\u0663\u0664\u0665\u0666\u0667\u0668\u0669", "0123456789")


@pytest.mark.parametrize("writing", ["{}.0", "{}.5", "+{}", "{},5", "arabic"])
def test_no_writing_of_an_age_of_90_or_more_brings_it_into_a_remark(writing: str) -> None:
    """`aged 94.0`, `+94`, `94,5 years old`, and the figures of another alphabet: read as the age they say, however many
    people have it. Version 0.1.0 and the first draft of 0.1.1 wrote the sentence as it stood."""
    draw = random.Random(16)
    cells = []
    for _row in range(ROWS):
        age, year = draw.randrange(60, 99), draw.randrange(1927, 1965)
        number = f"{age}".translate(ARABIC) if writing == "arabic" else writing.format(age)
        born = f"{year}".translate(ARABIC) if writing == "arabic" else f"+{year}" if writing[0] == "+" else f"{year}"
        said = draw.choice((f"aged {number}", f"{number} years old", f"born in {born}", ""))
        cells += [" ".join([*(draw.choice(WORDS) for _ in range(draw.randrange(3, 7))), said, draw.choice(WORDS)]).replace("  ", " ")]
    persons = [row % PEOPLE for row in range(ROWS)]
    twin = [cell.translate(PLAIN) for cell in _twin(cells, persons)[0]]
    ages = [int(found) for cell in twin for found in re.findall(r"\baged [+]?(\d+)", cell) + re.findall(r"(?<![\d.,])(\d+)(?:[.,]\d)? years old", cell)]
    years = [int(found) for cell in twin for found in re.findall(r"\bborn in [+]?(\d{4})", cell)]
    assert len(ages) > 150 and len(years) > 50
    assert [age for age in ages if taxonomy.TOP_CODE <= age <= 125] == []
    assert min(years) > taxonomy.year_cutoff(taxonomy.SAFE_HARBOR_REFERENCE_YEAR)


@pytest.mark.parametrize("text, told", [("knee pain, born in 1894", True), ("born in \u0661\u0665\u0665\u0663 seen", True),
                                        ("born in 1960", False), ("serial 1894 of the pump", False)])
def test_a_year_of_birth_before_1900_is_never_made_up(text: str, told: bool) -> None:
    """Drawn between the ages and the years of a column, `born in 1553` is nobody's and still says an age above 89."""
    tokens = inside_text._tokens_read(text)
    assert any(inside_text._born_long_ago(tokens, at) for at in range(len(tokens)) if tokens[at][0] == "n") is told


@pytest.mark.parametrize("sentence", ["The patient aged 94.0 was seen today.", "The patient aged +94 was seen today.",
                                      "The patient aged \u0669\u0664 was seen today.", "born in \u0661\u0669\u0663\u0661, seen today",
                                      "The patient aged \u0669\u0664\u066b\u0665 was seen today.", "The patient aged ninety-four was seen today.",
                                      "Ninety six years old, seen today", "one hundred and two years old, seen today",
                                      "A nonagenarian, seen today", "lives alone in her late nineties, seen today",
                                      "A man in his 90s, seen today", "Centenarian, seen today"])
def test_a_sentence_many_share_does_not_bring_the_age_in_it(sentence: str) -> None:
    """In figures of any kind and in words: forty people share the sentence, and none of the twin's has the age in it. It stays with another age, but where the age has three figures, for no age under 90 has."""
    draw = random.Random(17)
    cells = [" ".join(draw.choice(WORDS) for _ in range(draw.randrange(4, 9))) for _ in range(ROWS)]
    for person in range(40):
        cells[person] = sentence
    twin, _entry = _twin(cells, [row % PEOPLE for row in range(ROWS)])
    assert not any(sentence in cell for cell in twin)
    ending = sentence[-10:]
    assert any(cell[-10:] == ending for cell in twin) or "hundred" in sentence or "Centen" in sentence, "the sentence itself is common and stays, with another age"
    assert not any(taxonomy.identifier_words_form(cell, False) == taxonomy.WORDS_AGE_PAST_89 for cell in twin)


@pytest.mark.parametrize("label", ["aged ninety-five", "aged \u0669\u0665", "aged \u0669\u0665\u066b\u0665", "ninety-five years old", "one hundred and two years old", "seen today, aged ninety-five, well",
                                   "nonagenarian", "Centenarian", "in her nineties", "in his late 90s", "in their mid- to late 90\u2019s"])
def test_a_label_that_writes_an_old_age_out_is_asked_about_and_capped(label: str) -> None:
    """A label many people share, its age in words or in another alphabet's figures: found where the program looks for what to ask, and written 90 in a column of ages, as `aged 95` is. Version 0.1.0 published it and wrote it."""
    absent: "frozenset[str]" = frozenset()
    cells = ["adult"] * 40 + ["aged 71"] * 40 + ["aged 93"] * 20 + [label] * 20
    assert taxonomy.parsing.folded(label) in taxonomy.levels_holding_identifier_words(cells, absent, FLOOR)
    capped = taxonomy.top_coded_cells(cells)
    assert capped[:100] == ["adult"] * 40 + ["aged 71"] * 40 + ["aged 90"] * 20
    assert not any(taxonomy.identifier_words_form(cell) for cell in capped[100:] if "90" not in cell) and "90" in capped[-1]
    assert not taxonomy._ages_left_after_the_top_code(cells, absent, FLOOR)


@pytest.mark.parametrize("text", ["well, aged ninety-five", "a nonagenarian", "in her late nineties"])
def test_a_made_up_remark_that_joins_an_old_age_in_letters_is_drawn_again(text: str) -> None:
    """Two common pieces can meet in an age (`aged ninety` and `five`): a made-up remark without one figure in it is asked too."""
    writer = types.SimpleNamespace(entry={inside_text.NUMBERS_OF_FEW: inside_text._filter_written(inside_text._filter_new(1))}, mode=inside_text.MODE_FREE, told={}, asked={})
    assert inside_text._tells_of_few(typing.cast("typing.Any", writer), text)
    assert not inside_text._tells_of_few(typing.cast("typing.Any", writer), "well, in her eighties")


def test_a_warm_patient_a_weight_and_a_share_are_no_ages() -> None:
    for text in ("temp 98.6 F", "SpO2 97.5 %", "wt 92.5 kg", "MAP 93.3", "glucose 95.5", "weight-for-age 95.5 percentile",
                 "aged 84.5", "age 125.5 days", "94,95,96 kg", "visit 98.6", "ninety percent", "aged ninety days", "a hundred beds",
                 "weight-for-age ninety-fifth percentile", "aged eighty-nine", "one hundred thirty years old", "\u0669\u0665 kg",
                 "sats in the 90s", "since the nineties", "SBP in the low 90s", "in her eighties", "in his late 80s", "octogenarian",
                 "in his 190s", "her pressure 90s systolic", "his centenary"):
        tokens = inside_text._tokens_read(text)
        assert not any(inside_text._says_90(tokens, at) for at in range(len(tokens))), text


@pytest.mark.parametrize("mode", [inside_text.MODE_TAIL, inside_text.MODE_FREE])
@pytest.mark.parametrize("writing", ["point", "comma", "lakh", "year", "hash"])
def test_a_chart_number_written_with_a_point_or_in_groups_is_one_number(writing: str, mode: str) -> None:
    """`chart 12.268`, `chart 12,268`, `case 1,23,456`, `case 22.0415`, `#12.268`: each of one patient, in a short list and
    in remarks. The point made it a measure and the comma two small numbers, which a list keeps as they stand."""
    draw = random.Random(18)
    cells = [draw.choice(LABELS) if mode == inside_text.MODE_TAIL else " ".join(draw.choice(WORDS) for _ in range(6)) for _ in range(ROWS)]
    theirs = []
    for person in draw.sample(range(PEOPLE), 100):
        five, six, four = _figures(draw, 5), _figures(draw, 6), _figures(draw, 4)
        number = {"point": f"{five[:2]}.{five[2:]}", "comma": f"{five[:2]},{five[2:]}", "lakh": f"{six[:1]},{six[1:3]},{six[3:]}",
                  "year": f"2{draw.randrange(1, 6)}.{four}", "hash": f"{five[:2]}.{five[2:]}"}[writing]
        word = {"point": "chart ", "comma": "chart no. ", "lakh": "case ", "year": "case ", "hash": "#"}[writing]
        cells[person] = f"{word}{number} {draw.choice(('back', 'lost'))} pain {draw.randrange(1, 4)} today"
        theirs += [number]
    persons = [row % PEOPLE for row in range(ROWS)]
    twin, _entry = _twin(cells, persons, mode, LABELS if mode == inside_text.MODE_TAIL else ())
    text = "\n".join(twin)
    assert [number for number in theirs if re.search(rf"(?<![\d.,]){re.escape(number)}(?![\d,])", text)] == []
    assert sum(1 for cell in twin if "pain" in cell and "today" in cell) >= 20, "the labels themselves are not lost"


def test_a_measure_after_a_visit_a_list_of_visits_and_an_amount_are_no_chart_numbers() -> None:
    for text in ("visit 36.8 warm", "visit 1,2,3 done", "visit 12.268 mg given", "labs 1,200, 1,300 back", "visit 101.5 fever",
                 "sample 12,268 cells measured", "specimen 1,250 ml sent"):
        assert not inside_text._points_in_words(inside_text.dated(inside_text.word_tokens(text)), {}), text


def test_a_count_written_with_a_comma_keeps_its_size() -> None:
    """`sample 12,268 cells measured`, each count of one patient: a measure beside its unit, and no number of a sample. It was written as another number of its width, up to six times as large (outside reading H)."""
    draw = random.Random(9)
    held = [draw.randrange(5000, 21000) for _ in range(100)]
    cells = [f"sample {held[row]:,} cells measured" if row < 100 else "sample measured today" for row in range(ROWS)]
    twin, _entry = _twin(cells, [row % PEOPLE for row in range(ROWS)], inside_text.MODE_TAIL, ("sample measured today",))
    counts = [int(found.replace(",", "")) for cell in twin for found in re.findall(r"sample ([\d,]+) cells", cell)]
    assert len(counts) > 60
    assert min(held) - 1000 <= min(counts) and max(counts) <= max(held) + 1000
    assert abs(sorted(counts)[len(counts) // 2] - sorted(held)[50]) < 2000


# -- a record version 0.1.0 wrote ----------------------------------------------------------------------------------------


def _older(entry: "dict[str, object]") -> "dict[str, object]":
    return {key: entry[key] for key in entry if key != inside_text.NUMBERS_OF_FEW}


def test_a_record_that_never_counted_the_people_brings_no_number_back(monkeypatch: pytest.MonkeyPatch) -> None:
    """Its columns with numbers keep the description's own cells; one of words alone is written as it was."""
    monkeypatch.setattr(inside_text, "_numbers_of_few", lambda cells, tokens_of, persons, floor, labels, *_more: {})
    for (cells, persons, _theirs), mode, keep in ((_remarks(True), inside_text.MODE_FREE, ()), (_labels(), inside_text.MODE_TAIL, LABELS)):
        entry = inside_text.entry_of(cells, mode, list(keep), persons, FLOOR)
        assert entry is not None
        zone = inside_text.zone_of({"c": _older(entry)})
        assert inside_text.write_column(zone, "c", _stand_in(cells, tuple(keep)), 7) is None
    words = [" ".join(random.Random(row).choice(WORDS) for _ in range(6)) for row in range(ROWS)]
    entry = inside_text.entry_of(words, inside_text.MODE_FREE, [], [row % PEOPLE for row in range(ROWS)], FLOOR)
    assert entry is not None
    assert inside_text.write_column(inside_text.zone_of({"c": _older(entry)}), "c", _stand_in(words), 7) is not None
