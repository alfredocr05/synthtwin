"""Results typed side by side in a remark, and the personal numbers that look like them (plan P4-D786).

`I/O 2200/1800 ml`, `EBL 350. 1800 ml given`, `CD4 480 5200 copies`, `goal 1500-2000 ml`: since plan P4-D745 two numbers side by
side that have seven figures or more together were read as somebody's telephone number, and each was drawn anew across its
width. Of 5,000 such notes of what went in and what came out the mean intake rose from 1,908 to 4,754 ml, and the relation of the two
fell from .82 to .32; a test's own name went with them (`CD4 480 5200` came out as `CD7 812 1057`). They are one person's number
where they are typed as one. Every table here is invented, from a seed.
"""

from __future__ import annotations

import collections
import random
import re
import statistics
import typing

import pytest

from synthtwin import inside_text

FLOOR = 11
PEOPLE = 1000
ROWS = 20
NOTES = 5
PHRASES = ("stable", "no change", "seen today")
MODES = (inside_text.MODE_TAIL, inside_text.MODE_FREE)

Drawn = typing.Callable[[random.Random, float], "tuple[int, ...]"]


def _stepped(value: float, step: int, least: int, most: int) -> int:
    return max(least, min(most, round(value / step) * step))


def _in_and_out(draw: random.Random, severity: float) -> "tuple[int, ...]":
    went_in = _stepped(1900 + 350 * severity + draw.gauss(0, 450), 10, 300, 6000)
    return went_in, _stepped(0.75 * went_in + draw.gauss(150, 300), 10, 200, 6000)


def _lost_and_given(draw: random.Random, severity: float) -> "tuple[int, ...]":
    lost = _stepped(420 + 90 * severity + draw.gauss(0, 170), 10, 100, 990)
    return lost, _stepped(1100 + 2.1 * lost + draw.gauss(0, 350), 50, 1000, 9000)


def _cells_and_copies(draw: random.Random, severity: float) -> "tuple[int, ...]":
    cells = _stepped(480 + 90 * severity + draw.gauss(0, 150), 1, 100, 999)
    return cells, _stepped(5400 - 6 * (cells - 480) + draw.gauss(0, 900), 10, 1000, 9900)


def _twice(draw: random.Random, severity: float) -> "tuple[int, ...]":
    usual = 1450 + 420 * severity
    return _stepped(usual + draw.gauss(0, 200), 1, 100, 9000), _stepped(usual + draw.gauss(0, 200), 1, 100, 9000)


def _pressure_and_given(draw: random.Random, severity: float) -> "tuple[int, ...]":
    upper = _stepped(125 + 9 * severity + draw.gauss(0, 9), 1, 70, 220)
    return (upper, _stepped(0.45 * upper + 20 + draw.gauss(0, 6), 1, 30, 130),
            _stepped(1900 - 13 * (upper - 125) + draw.gauss(0, 300), 50, 1000, 6000))


def _pressure_and_pulse(draw: random.Random, severity: float) -> "tuple[int, ...]":
    upper = _stepped(128 + 11 * severity + draw.gauss(0, 11), 1, 70, 220)
    return (upper, _stepped(0.45 * upper + 20 + draw.gauss(0, 6), 1, 30, 130),
            _stepped(170 - 0.7 * upper + draw.gauss(0, 8), 1, 40, 180))


# How each is typed, what a remark of it reads as, and the numbers it is made of.
RESULTS: "dict[str, tuple[str, str, Drawn]]" = {
    "in and out with a slash": ("I/O {}/{} ml", r"I/O (\d+)/(\d+) ml", _in_and_out),
    "in and out with a space": ("I/O {} {}", r"I/O (\d+) (\d+)", _in_and_out),
    "two sentences": ("EBL {}. {} ml LR given", r"EBL (\d+)\. (\d+) ml LR given", _lost_and_given),
    "a dash with spaces": ("EBL {} - {} ml LR", r"EBL (\d+) - (\d+) ml LR", _lost_and_given),
    "a name with its number": ("CD4 {} {} copies", r"CD4 (\d+) (\d+) copies", _cells_and_copies),
    "the same test twice": ("BNP {} {}", r"BNP (\d+) (\d+)", _twice),
    "a pressure and an amount": ("BP {}/{} {} ml", r"BP (\d+)/(\d+) (\d+) ml", _pressure_and_given),
    "a pressure behind the patient's word": ("Pt {}/{} HR {}", r"Pt (\d+)/(\d+) HR (\d+)", _pressure_and_pulse),
}


def _remarks(typed: str, drawn: Drawn, seed: int = 5) -> "tuple[list[str], list[int]]":
    """A column of remarks and whose row each is: five of a patient's twenty rows hold the results, the others a phrase."""
    draw = random.Random(seed)
    cells: "list[str]" = []
    people: "list[int]" = []
    for patient in range(PEOPLE):
        severity = draw.gauss(0, 1)
        held = set(draw.sample(range(ROWS), NOTES))
        for row in range(ROWS):
            cells += [typed.format(*drawn(draw, severity)) if row in held else draw.choice(PHRASES)]
            people += [patient]
    return cells, people


def _written(cells: "list[str]", people: "list[int]", mode: str) -> "list[str]":
    """The column a twin writes from the record of these cells: a text that eleven patients share stands, every other is made up."""
    held: "dict[str, set[int]]" = collections.defaultdict(set)
    for cell, person in zip(cells, people):
        held[cell] |= {person}
    keep = [cell for cell in held if len(held[cell]) >= FLOOR]
    entry = inside_text.entry_of(cells, mode, keep, people, FLOOR)
    assert entry is not None
    names: "dict[str, str]" = {}
    described = [cell if cell in keep else names.setdefault(cell, f"group-{len(names) + 1}") for cell in cells]
    made = inside_text.write_column(inside_text.zone_of({"note": entry}), "note", described, 7, people)
    assert made is not None
    return made


def _numbers(cells: "list[str]", form: str) -> "list[tuple[int, ...]]":
    found = [re.fullmatch(form, cell) for cell in cells]
    return [tuple(int(each) for each in one.groups()) for one in found if one]


def _relation(rows: "list[tuple[int, ...]]", which: int) -> float:
    return statistics.correlation([float(row[0]) for row in rows], [float(row[which]) for row in rows])


@pytest.mark.parametrize(("mode", "name"), [(inside_text.MODE_FREE, name) for name in RESULTS] + [
    (inside_text.MODE_TAIL, name) for name in ("in and out with a slash", "two sentences", "a name with its number")])
def test_results_typed_side_by_side_keep_their_mean_their_spread_and_their_relation(mode: str, name: str) -> None:
    """Red before plan P4-D786 for every one of them: means two to four times the real ones and relations near nought, or the
    name of the test gone from the note."""
    typed, form, drawn = RESULTS[name]
    cells, people = _remarks(typed, drawn)
    real, made = _numbers(cells, form), _numbers(_written(cells, people, mode), form)
    assert len(real) == PEOPLE * NOTES and len(made) >= 0.99 * len(real)
    for which in range(len(real[0])):
        asked, got = [row[which] for row in real], [row[which] for row in made]
        assert abs(statistics.fmean(got) / statistics.fmean(asked) - 1) <= 0.08, which
        assert abs(statistics.pstdev(got) / statistics.pstdev(asked) - 1) <= 0.15, which
        assert which == 0 or abs(_relation(made, which) - _relation(real, which)) <= 0.1, which


@pytest.mark.parametrize("typed", ["CA-125 {}", "CA 19-9 {}"])
def test_a_marker_keeps_the_number_in_its_name(typed: str) -> None:
    """`CA-125 1065` was a telephone number of seven figures: of 5,000 notes that name the marker 925 still did in the twin."""
    cells, people = _remarks(typed, lambda draw, severity: (max(4, round(draw.lognormvariate(6.2 + 0.5 * severity, 0.9))),))
    made = [cell for cell in _written(cells, people, inside_text.MODE_FREE) if cell not in PHRASES]
    named = [cell for cell in made if re.fullmatch(re.escape(typed.format("x")).replace("x", r"\d+"), cell)]
    assert len(made) == PEOPLE * NOTES and len(named) >= 0.93 * len(made)


def test_a_range_stays_a_range() -> None:
    """`goal 1500-2000 ml`: the second number the larger, and both as large as they were."""
    def drawn(draw: random.Random, severity: float) -> "tuple[int, ...]":
        least = _stepped(1700 + 250 * severity + draw.gauss(0, 200), 10, 500, 6000)
        return least, least + draw.choice((200, 250, 300, 500))

    cells, people = _remarks("goal {}-{} ml", drawn)
    form = r"goal (\d+)-(\d+) ml"
    real, made = _numbers(cells, form), _numbers(_written(cells, people, inside_text.MODE_FREE), form)
    assert len(made) >= 0.99 * len(real)
    for which in (0, 1):
        asked, got = [row[which] for row in real], [row[which] for row in made]
        assert abs(statistics.fmean(got) / statistics.fmean(asked) - 1) <= 0.05, which
        assert abs(statistics.pstdev(got) / statistics.pstdev(asked) - 1) <= 0.15, which


@pytest.mark.parametrize(("typed", "least", "usual"), [("specimen {} g", 20, 420), ("Pt {} lbs", 90, 182), ("pt {} ml out", 50, 620)])
def test_an_amount_behind_a_patients_or_a_specimens_word_is_an_amount(typed: str, least: int, usual: int) -> None:
    """The unit behind it says so: `pt 300 ml out` was the number of a patient, and drawn among all numbers of three figures."""
    cells, people = _remarks(typed, lambda draw, severity: (
        _stepped(usual * (1 + 0.2 * severity) + draw.gauss(0, usual / 9), 5, least, 9000),))
    form = re.escape(typed.format("x")).replace("x", r"(\d+)")
    real, made = _numbers(cells, form), _numbers(_written(cells, people, inside_text.MODE_FREE), form)
    asked, got = [row[0] for row in real], [row[0] for row in made]
    assert abs(statistics.fmean(got) / statistics.fmean(asked) - 1) <= 0.08
    assert statistics.pstdev(got) <= 1.5 * statistics.pstdev(asked)


def _read(text: str) -> "tuple[list[str], set[int]]":
    """The stretches of a text that are read whole, and how its numbers point to one person."""
    whole, places = inside_text._numbers_said(inside_text.dated(inside_text.word_tokens(text)), {}, False)
    return [said for said, _first, _last in whole], set(places.values())


DRAWN_ANEW = {inside_text._PART, inside_text._ANEW, inside_text._ADDRESS}


@pytest.mark.parametrize("text", [
    "I/O 2200/1800", "I/O 850/1200", "I/O 2200 850", "I/O 2200/1800/400", "EBL 350. 1800 ml given", "HR 72. 120/80. 98%", "CD4 350. 4200 copies",
    "CD4 350/1200", "CA-125 1065", "CA125 1065", "CA 125: 1065", "CA 19-9 1250", "CA-19-9 1250", "CA-125 176. 4 of 17 nodes positive", "IL-6 145 2300",
    "BP 120/80 1200 ml", "BP 128/76 88 1200", "39+2 3250 g", "39 2/7 3250 g", "G2P1 38 5/7 3410", "T10-11 1200", "325-1000 mg", "1500-2000 ml",
    "1800-2200 kcal", "given 500 1000 ml", "ferritin 1200 450", "WBC 11200 9800", "Pt 128/76 HR 88", "pt 128/76 1900 ml", "specimen 450 g",
    "case 1250 ml EBL", "sample 1200 cells", "Pt 165 lbs", "BNP 1250 > 890 > 640", "BNP 1250->890->640", "BNP 1250 / 890 / 640", "chemo 2019-2021",
    "1430: 128/76 88 16", "BG 145 @1200", "BP128/76 1900 ml", "Protocol 2017-6977", "IV 1000 @ 125/hr", "CD4 480 5200 copies", "CA-125 1065 980",
    "drains 0/1250 1890", "WBC 9800 4 120", "fax 2; 1250 890 ml given",
])
def test_these_are_results_and_nobodys_number(text: str) -> None:
    whole, how = _read(text)
    assert whole == [] and not how & DRAWN_ANEW


@pytest.mark.parametrize("text", [
    "212 555 0142", "212-555-0142", "(212) 555-0142", "1 212 555 0142", "+1 (212) 555-0142", "555-0142", "555 0142", "call 555-1234", "call 555 1234",
    "tel 212. 555. 0142", "fax 212. 555. 0142", "fax-212 555 0142", "H212 555 0142", "tel 4010 2260", "+33 1 42 68 53 00", "+61 2 9374 4000", "36 1 234 5678",
    "123-45-6789", "123 45 6789", "123 - 45 - 6789", "SSN 123. 45. 6789", "ssn-123 45 6789", "485 777 3456", "chart 1234 5678", "chart 1234. 5678",
    "acct-123 4567", "acct 1 234 5678", "case 128/76", "case 345/12", "case 4417 L knee", "subject 101 2 3456", "pt 4471/2260", "pt 345-120",
    "19-00123", "12-3456-789", "1234-5678-9012", "12-345/67", "123-456-789", "(212) 555-1234", "(212)555 1234", "(02) 9374 4000", "030/12 34 56",
    "+44 (0)20 7946 0958", "tel no. 4010 2260", "tel 12 3 4567", "72-5-6789", "7 401 2260", "pt 417 5 mg given", "pt 76/128", "pt 345/12", "pt 4417 l knee",
    "+49 89/2180 5473", "HN4471 2260 118", "4471(22)609", "locker 44712-20",
])
def test_these_are_typed_as_one_persons_number(text: str) -> None:
    whole, how = _read(text)
    assert whole and how <= DRAWN_ANEW


@pytest.mark.parametrize(("text", "number"), [
    ("pt 4417 M 54", ["4417"]), ("patient 4417 g2p1", ["4417"]), ("chart 4417. 1250 ml drained", ["4417"]), ("visit 44719. 1800 ml given", ["44719"]),
    ("locker 44712-20. 1800 ml drained", ["44712", "20"]), ("chart 4417. 120 g given", ["4417"]), ("chart 4417. 5678 M", ["4417", "5678"]),
])
def test_what_is_said_behind_a_persons_number_is_no_part_of_it(text: str, number: "list[str]") -> None:
    """An age, a week of a pregnancy, and an amount that opens the next sentence stay near themselves."""
    tokens = inside_text.dated(inside_text.word_tokens(text))
    _whole, places = inside_text._numbers_said(tokens, {}, False)
    assert [tokens[at][1] for at in sorted(places) if places[at] in DRAWN_ANEW] == number


@pytest.mark.parametrize("text", ["0800 128/76 88 16 97%", "BG 145 @ 0800", "BG 145 (0800)", "0800: 128/76 88 16"])
def test_a_time_of_the_day_makes_no_number_of_the_results_beside_it(text: str) -> None:
    """The time is asked for by itself, and stays where eleven patients share it; the results beside it stay near themselves."""
    tokens = inside_text.dated(inside_text.word_tokens(text))
    whole, places = inside_text._numbers_said(tokens, {}, False)
    assert whole == [] and [tokens[at][1] for at in places if places[at] in DRAWN_ANEW] == ["0800"]


def test_the_word_before_two_numbers_is_asked_each_time() -> None:
    """The same two numbers are somebody's behind a telephone's word and two results without one, whichever was read first."""
    told: "dict[str, int]" = {}
    for text, theirs in (("call 555 1234", True), ("glucose 555 1234", False), ("call 555 1234", True)):
        whole, _places = inside_text._numbers_said(inside_text.dated(inside_text.word_tokens(text)), told, False)
        assert bool(whole) == theirs, text


def test_a_long_number_written_by_pairs_is_read_whole_and_a_day_is_a_day() -> None:
    assert _read("33 1 42 68 53 00")[0] == ["33 1 42 68 53 00"]
    assert _read("22 34 56 78")[0] == ["22 34 56 78"]
    assert _read("HN-123 456 789")[0] == ["123 456 789"]
    for text in ("3 4 1987", "3/4/1987", "4 March 1987"):
        assert _read(text)[1] == {inside_text._DAY}


def _figures(draw: random.Random, size: int) -> str:
    return draw.choice("123456789") + "".join(draw.choice("0123456789") for _ in range(size - 1))


# How a number that one patient alone has is typed, and how many figures each of its groups is drawn with.
PERSONAL: "dict[str, tuple[int, ...]]" = {
    "tel 3{}. 4{}. {}": (2, 2, 4), "4{}-{}": (2, 4), "4{} {}": (2, 4), "wife 4{}-{}": (2, 4), "{} {}": (4, 4), "locker {} {}": (4, 4),
    "chart {}. {}": (4, 4), "acct 1 5{} {}": (2, 4), "SSN 6{}. 72. {}": (2, 4), "6{} 72 {}": (2, 4), "HN-{} {}": (4, 4), "S19-{}": (5,),
}


@pytest.mark.parametrize("mode", MODES)
@pytest.mark.parametrize("typed", list(PERSONAL))
def test_no_patients_own_number_comes_back_whole(typed: str, mode: str) -> None:
    """Read as two results or as one number, what one patient alone has is not written whole: a number of four figures that few
    have is another, even where the two side by side say nothing (`555-1234` with no word before it)."""
    draw = random.Random(11)
    own = [typed.format(*[_figures(draw, size) for size in PERSONAL[typed]]) for _patient in range(PEOPLE)]
    people = [patient for patient in range(PEOPLE) for _row in range(4)]
    cells = [own[patient] if row % 2 else draw.choice(PHRASES) for patient in range(PEOPLE) for row in range(4)]
    held = set(own)
    made = _written(cells, people, mode)
    assert [cell for cell in made if cell in held] == []
    assert sum(1 for cell in made if cell not in PHRASES) >= 0.9 * 2 * PEOPLE
