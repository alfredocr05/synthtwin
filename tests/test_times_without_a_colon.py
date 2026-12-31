"""Times of day typed without a colon stay times of day (plan P4-D910).

`incision 0937 closed 1142` says two times. One minute of the day is few people's,
so the rule that keeps the numbers of few patients out of a twin took 0937, opened
by a nought, for a record's number: a quarter of the made-up times stood outside
the real ones and as many were no time at all. Here invented notes with a time in
each usual way of typing are learned and written again, and the times are read
back as a study would read them. Beside them stand numbers that only look like
times, a patient's own among them (`study 0937`), and those keep their guard.
Every note is invented, from a seed.
"""

from __future__ import annotations

import ast
import contextlib
import csv
import io
import json
import math
import pathlib
import random
import re
import statistics
import typing

import pytest

from synthtwin import cli, inside, inside_text, installation

FLOOR = 11
PEOPLE = 1000
VISITS = 4
ENDINGS = ("uses a walker", "needs a ride", "walks well", "no stairs")
SHARED = "routine follow up"


def _typed(minute: int, nought: bool = True) -> str:
    return f"{minute // 60:02d}{minute % 60:02d}" if nought else f"{minute // 60}{minute % 60:02d}"


def _minute(written: str) -> int:
    return 60 * int(written[:-2] or "0") + int(written[-2:])


def _in_surgery(draw: random.Random) -> "tuple[int, int]":
    """The minute an invented operation starts, and a heart rate that goes with it."""
    how = draw.gauss(0, 1)
    return max(420, min(1079, round(750 + 160 * how))), round(80 + 12 * (0.6 * how + 0.8 * draw.gauss(0, 1)))


def _round_the_clock(draw: random.Random) -> "tuple[int, int]":
    how = draw.gauss(0, 1)
    return min(1439, int(720 * (1 + math.erf(how / math.sqrt(2))))), round(80 + 12 * (0.6 * how + 0.8 * draw.gauss(0, 1)))


MANY = "began cut opened closed seen back told moved awake asleep fed bathed walked turned dressed called paged found left came".split()


def _behind_many_words(at: int, end: int, rate: int, last: str) -> str:
    """A time behind one of twenty words, none of which has enough of them to say so by itself; and a count of cells here and there."""
    count = f"WBC {6000 + 40 * (end % 90)}, " if (at + 7 * end) % 40 == 0 else ""
    return f"{count}{MANY[(at + end) % 20]} {_typed(at)}, HR {rate}, {last}"


# Each usual way of typing: whose minutes, the note, and where its first time and its second are read.
WAYS = {
    "with its nought": (_in_surgery, lambda at, end, rate, last: f"incision {_typed(at)}, HR {rate}, {last}", r"incision (\d+)"),
    "without its nought": (_in_surgery, lambda at, end, rate, last: f"incision {_typed(at, False)}, HR {rate}, {last}", r"incision (\d+)"),
    "two times": (_in_surgery, lambda at, end, rate, last: f"incision {_typed(at)} closed {_typed(end)}, HR {rate}, {last}", r"incision (\d+) closed (\d+)"),
    "from and to": (_in_surgery, lambda at, end, rate, last: f"OR {_typed(at)}-{_typed(end)}, HR {rate}, {last}", r"OR (\d+)-(\d+)"),
    "midnight": (_round_the_clock, lambda at, end, rate, last: f"seen {'2400' if at < 9 else _typed(at)}, HR {rate}, {last}", r"seen (\d+)"),
    "first in its note": (_in_surgery, lambda at, end, rate, last: f"{_typed(at)}h incision, HR {rate}, {last}", r"^(\d+)h"),
    "items": (_in_surgery, lambda at, end, rate, last: f"incision {_typed(at)}; HR {rate}; {last}", r"incision (\d+)"),
    "in and out of a room": (_in_surgery, lambda at, end, rate, last: f"in room {_typed(at)} to floor {_typed(end)}, HR {rate}, {last}", r"in room (\d+) to floor (\d+)"),
    "on the quarter": (_in_surgery, lambda at, end, rate, last: f"incision {_typed(at // 15 * 15)}, HR {rate}, {last}", r"incision (\d+)"),
    "beside a year": (_in_surgery, lambda at, end, rate, last: f"CABG {1980 + end % 36}, incision {_typed(at)}, HR {rate}, {last}", r"incision (\d+)"),
    "behind many words": (_in_surgery, _behind_many_words, r"[a-z] (\d{4}), HR"),
    "with its colon": (_in_surgery, lambda at, end, rate, last: f"incision {at // 60:02d}:{at % 60:02d}, HR {rate}, {last}", r"incision (\d+:\d+)"),
}


def _notes(way: str, kept: bool = True, seed: int = 1) -> "tuple[list[str | None], list[int]]":
    """Invented notes of one way of typing, on the first half of the people, and each row's person."""
    draw = random.Random(f"{way} {seed}")
    minutes, note, _read = WAYS[way]
    cells: "list[str | None]" = []
    for person in range(PEOPLE):
        mine = (*minutes(draw), draw.randrange(30, 240))
        for visit in range(VISITS):
            at, rate, long = mine if kept else (*minutes(draw), draw.randrange(30, 240))
            cells += [note(at, min(1439, at + long), rate, ENDINGS[(person + visit) % 4]) if person < PEOPLE // 2 else None]
    return cells, [row // VISITS for row in range(PEOPLE * VISITS)]


def _written(cells: "list[str | None]", persons: "list[int]", mode: str) -> "tuple[list[str], dict[str, object]]":
    """The notes a twin writes for these: with a phrase many people share beside them, as labels, or with nothing beside them, as free text."""
    other = SHARED if mode == inside_text.MODE_TAIL else ""
    real = [other if cell is None else cell for cell in cells]
    entry = inside_text.entry_of(real, mode, [other] if other else [], persons, FLOOR)
    assert entry is not None
    names: "dict[str, str]" = {}
    held = [cell if cell == other else names.setdefault(cell, f"group-{len(names) + 1}") for cell in real]
    made = inside_text.write_column(inside_text.zone_of({"c": entry}), "c", held, 7, persons)
    return [cell for cell in made if cell != other], entry


def _learned(texts: "typing.Sequence[str | None]", persons: "typing.Sequence[int]") -> "dict[str, list[int]]":
    """Behind which words these texts type times without a colon, as a column of them is learned."""
    read = [inside_text._like_times(inside_text.dated(inside_text.word_tokens(text or ""))) for text in texts]
    return inside_text._times_learned(read, persons, FLOOR)


def _read(way: str, cells: "list[str]") -> "list[tuple[list[str], int]]":
    found = []
    for cell in cells:
        times, rate = re.search(WAYS[way][2], cell), re.search(r"HR (\d+)", cell)
        if times and rate:
            found += [([each.replace(":", "") for each in times.groups()], int(rate[1]))]
    return found


def _link(one: "list[int]", other: "list[int]") -> float:
    here, there = statistics.fmean(one), statistics.fmean(other)
    return sum((a - here) * (b - there) for a, b in zip(one, other)) / len(one) / statistics.pstdev(one) / statistics.pstdev(other)


@pytest.mark.parametrize("way, mode, kept", [(way, inside_text.MODE_TAIL, True) for way in WAYS] + [
    (way, inside_text.MODE_FREE, True) for way in WAYS if way not in ("two times", "items", "in and out of a room", "beside a year")] + [
    (way, inside_text.MODE_TAIL, False) for way in ("with its nought", "from and to", "midnight", "behind many words")])
def test_a_time_typed_without_its_colon_stays_one(way: str, mode: str, kept: bool) -> None:
    """No made-up time has a minute past 59 or lies outside the real ones; their mean, spread and link with the heart rate of the same
    note are the real ones', and so is the length between two times: of those that a note copied forward keeps on all of its patient's
    rows, which are taken for his own number, and of those new at each visit. Mutants: `_times_learned` finds none (the spread of `with
    its nought` is 1.4 times the real one); `_times_righted` hands every text back (`1193` is written), or those alone that may be a
    person's; the walk to a free number passes no-times too; no key for the opening of a text;
    a place's word among `_NO_TIME_BEHIND`, or its times left to noughts alone; no times on the quarters alone; times that many people have
    taken for a person's (`on the quarter` leaves the quarters); `_typed_with_colons` names
    none (`11:62` in free text); two times with a dash drawn each alone; the counts of cells taken among the numbers of the whole column."""
    cells, persons = _notes(way, kept)
    real, made = _read(way, [cell for cell in cells if cell]), _read(way, _written(cells, persons, mode)[0])
    rarely = way == "behind many words"  # ...of a wording that 25 people have the numbers are drawn coarser, in version 0.1.0 as well.
    assert len(made) >= (0.75 if rarely else 0.98) * len(real)
    for place in range(len(real[0][0])):
        true, false = [int(times[place]) for times, _rate in real], [int(times[place]) for times, _rate in made]
        assert all(number % 100 < 60 and number <= 2400 for number in false)
        assert min(true) <= min(false) and max(false) <= max(true)
    if way == "on the quarter" and mode == inside_text.MODE_TAIL:  # ...a free note's time of few people goes to a minute near it, as `17:45` does.
        assert all(int(times[0]) % 100 % 15 == 0 for times, _rate in made)
    if rarely:
        return
    true, false = [_minute(times[0]) for times, _rate in real], [_minute(times[0]) for times, _rate in made]
    assert abs(statistics.fmean(false) - statistics.fmean(true)) < 20
    assert 0.92 < statistics.pstdev(false) / statistics.pstdev(true) < 1.08
    assert abs(_link(false, [rate for _times, rate in made]) - _link(true, [rate for _times, rate in real])) < 0.12
    if len(real[0][0]) == 2:
        lengths = [[_minute(times[1]) - _minute(times[0]) for times, _rate in each] for each in (real, made)]
        assert abs(statistics.fmean(lengths[1]) - statistics.fmean(lengths[0])) < 15
        assert statistics.pstdev(lengths[1]) < 1.25 * statistics.pstdev(lengths[0])


# Numbers that are no times: behind a word that names a thing by its number, however they read; and those most of which read as times.
NO_TIMES = {
    "a chart's": ("chart {}", lambda draw: _typed(draw.randrange(1440))),
    "a case's": ("case no {}", lambda draw: _typed(draw.randrange(1440))),
    "an extension's": ("ext {}", lambda draw: _typed(draw.randrange(1440))),
    "a room's": ("in room {}", lambda draw: f"{draw.randrange(1, 24)}{draw.randrange(1, 60):02d}"),
    "a bay's, its floor with a nought": ("bay {}", lambda draw: f"{draw.randrange(1, 24):02d}{draw.randrange(1, 60):02d}"),
    "nine in ten read as times": ("gate {}", lambda draw: _typed(draw.randrange(1440)) if draw.random() < 0.9 else f"{draw.randrange(24):02d}{draw.randrange(60, 100)}"),
    "floor and door": ("spot {}", lambda draw: f"{draw.randrange(1, 24):02d}{draw.randrange(1, 41):02d}"),
    "two floors": ("spot {}", lambda draw: f"{draw.randrange(10, 12)}{draw.randrange(60):02d}"),
    "a series": ("spot {}", lambda draw: f"{draw.randrange(1000, 2600)}"),
    "a year": ("there since {}", lambda draw: f"{draw.randrange(1995, 2027)}"),
    "amounts to the nearest fifty": ("lost {}", lambda draw: f"{50 * draw.randrange(2, 47)}"),
    "a month and a day": ("due {}", lambda draw: f"{draw.randrange(1, 13):02d}{draw.randrange(1, 29):02d}"),
    "an amount": ("in {}", lambda draw: f"{max(400, min(3900, round(draw.gauss(1900, 500))))}"),
    "with a unit": ("gave {} ml", lambda draw: _typed(draw.randrange(600, 1440))),
    "a plate's": ("KVB{}", lambda draw: _typed(draw.randrange(1440))),
}


def _numbered(kind: str) -> "tuple[list[str | None], list[int]]":
    draw = random.Random(kind)
    form, number = NO_TIMES[kind]
    cells: "list[str | None]" = []
    for person in range(PEOPLE):
        mine = form.format(number(draw))
        cells += [f"{mine}, HR {round(draw.gauss(80, 12))}, {ENDINGS[(person + visit) % 4]}" if person < PEOPLE // 2 else None for visit in range(VISITS)]
    return cells, [row // VISITS for row in range(PEOPLE * VISITS)]


@pytest.mark.parametrize("kind", list(NO_TIMES))
def test_a_number_that_only_reads_as_a_time_keeps_its_guard(kind: str) -> None:
    """None of these is learned as a time, so each keeps the guard it had. Mutants: `_NO_TIME_BEHIND` empty; no nought or no word of coming
    asked for behind the word of a place; `_TIMES_OFF` 5; no hours or no tens of minutes asked for; a year counted as a time; a unit or
    a letter beside the number not looked at."""
    assert _learned(*_numbered(kind)) == {}


@pytest.mark.parametrize("mode", [inside_text.MODE_TAIL, inside_text.MODE_FREE])
@pytest.mark.parametrize("kind", ["a chart's", "an extension's", "nine in ten read as times"])
def test_no_patients_own_number_comes_back_as_a_time(kind: str, mode: str) -> None:
    """Of the numbers that one to ten people have behind these words none is written. Mutant: read as times behind any word, and as nobody's own."""
    cells, persons = _numbered(kind)
    word = NO_TIMES[kind][0].split(" ")[0]
    held: "dict[str, set[int]]" = {}
    for cell, person in zip(cells, persons):
        if cell:
            held.setdefault(re.search(rf"{word} (?:no )?(\d+)", cell)[1], set()).add(person)
    made, _entry = _written(cells, persons, mode)
    said = [found[1] for found in (re.search(rf"{word} (?:no )?(\d+)", cell) for cell in made) if found]
    assert len(said) > 0.9 * len(made)
    assert not [number for number in said if number in held and len(held[number]) < FLOOR]


@pytest.mark.parametrize("mode", [inside_text.MODE_TAIL, inside_text.MODE_FREE])
def test_the_number_of_a_room_beside_a_time_keeps_its_guard(mode: str) -> None:
    """`seen 2146, room 1420`, a patient's own room on each of the rows: the first is a time and the second is none, though it reads as
    one, for it does not go with the time as the hour a patient came to a floor goes with the hour of the operation. No room that one
    to ten people have is written. Mutants: `_go_with_times` always answers yes, or never."""
    draw = random.Random(9)
    cells: "list[str | None]" = []
    for person in range(PEOPLE):
        mine = f"seen {_typed(draw.randrange(1440))}, room {draw.randrange(1, 24)}{draw.randrange(1, 60):02d}"
        cells += [f"{mine}, HR {round(draw.gauss(80, 12))}, {ENDINGS[(person + visit) % 4]}" if person < PEOPLE // 2 else None for visit in range(VISITS)]
    persons = [row // VISITS for row in range(PEOPLE * VISITS)]
    made, entry = _written(cells, persons, mode)
    timed = typing.cast("dict[str, list[int]]", entry[inside_text.TIMED])
    assert "seen" in timed and not [behind for behind in timed if "room" in behind]
    held: "dict[str, set[int]]" = {}
    for cell, person in zip(cells, persons):
        if cell:
            held.setdefault(re.search(r"room (\d+)", cell)[1], set()).add(person)
    said = [found[1] for found in (re.search(r"room (\d+)", cell) for cell in made) if found]
    assert len(said) > 0.9 * len(made)
    assert not [number for number in said if number in held and len(held[number]) < FLOOR]
    came = [f"seen {_typed(at)} to floor {_typed(at + draw.randrange(30, 240))}" for at in (draw.randrange(720, 1080) for _row in range(400))]
    assert "to floor" in _learned(came, range(400))


def test_a_time_is_nobodys_own_number_for_the_last_check_either() -> None:
    """The reader that the writer and the last check share finds a telling form in a chart's numbers, however many patients there are, and in
    the times that 300 patients keep on all their rows; none in those of 3,000, who fill the day, slips of the hand among them, nor in a
    table longer than the rows a column is learned from. Mutants: `own_forms` reads no times; slips are left typed; no full day; what was
    read before the times were known is not read again."""
    draw = random.Random(3)
    slips = [f"{draw.randrange(7, 18):02d}{draw.randrange(60, 100)}" for _slip in range(20)]
    times = slips + [_typed(draw.randrange(1440)) for _person in range(3 * PEOPLE - 20)]
    for people, rows, word, told in ((3000, 4, "incision", False), (3000, 8, "incision", False), (3000, 4, "chart", True), (300, 4, "incision", True)):
        persons = [3 * PEOPLE - 1 - row // rows for row in range(people * rows)]
        assert bool(inside_text.own_forms([f"{word} {times[person]}, walks well" for person in persons], persons, FLOOR)) == told, (people, rows, word)


# A patient's own number that reads as a time: a place of 1 to 20 and a patient of it of 1 to 59; the note, and where the number is read.
OWN = {
    "of a study": (lambda own, last: f"study {own}, {last}", r"study (\d+)"),
    "of a house": (lambda own, last: f"Oakwood {int(own)}, {last}", r"Oakwood (\d+)"),
    "of a visit": (lambda own, last: f"seen {own}, {last}", r"seen (\d+)"),
    "behind the sign of a time": (lambda own, last: f"seen @{own}, {last}", r"seen @(\d+)"),
    "of a room": (lambda own, last: f"to room {own}, {last}", r"to room (\d+)"),
    "first in its note": (lambda own, last: f"{own} enrolled, {last}", r"^(\d+) enrolled"),
    "beside the partner's": (lambda own, last: f"study {own}, partner {int(own) // 100:02d}{int(own) % 100 % 59 + 1:02d}, {last}", r"study (\d+), partner"),
    "beside a new one": (lambda own, last: f"old {own} new {int(own) // 100 % 20 + 1:02d}{own[2:]}, {last}", r"old (\d+) new"),
    "joined to another": (lambda own, last: f"KV {own}-{int(own) * 7 % 20 + 1:02d}{int(own) * 11 % 59 + 1:02d}, {last}", r"KV (\d+)-"),
    "beside a time": (lambda own, last: f"study {own} seen {_typed(600 + 7 * int(own) % 400)}, {last}", r"study (\d+) seen"),
}
EVERY = [f"{place:02d}{one:02d}" for place in range(1, 21) for one in range(1, 60)]


def _of_their_own(note: "typing.Callable[[str, str], str]", numbers: "list[str]", others: int, rows: int) -> "tuple[list[str | None], list[int]]":
    """Notes of patients who each carry one of these numbers on all of their rows, beside patients who carry none."""
    cells: "list[str | None]" = [note(numbers[person], ENDINGS[(person + visit) % 4]) if person < len(numbers) else None
                                 for person in range(len(numbers) + others) for visit in range(rows)]
    return cells, [row // rows for row in range(len(cells))]


@pytest.mark.parametrize("way, mode", [(way, inside_text.MODE_TAIL) for way in OWN] + [
    (way, inside_text.MODE_FREE) for way in ("of a study", "of a visit", "beside a new one")])
def test_a_patients_own_number_that_reads_as_a_time_is_never_written(way: str, mode: str) -> None:
    """`study 0937` is the thirty-seventh patient of the ninth place. Every such number reads as a time of day, and it stays with its patient:
    with half of them in use none of the real ones is written, whatever word or second number stands beside it, but as many different
    made-up ones, each a time of day; and the last check finds them their patients' own. Mutants: `_nobodys_own` says yes to every word;
    numbers behind the word of a place left out of it; a number walked to that is no time."""
    own = random.Random(way).sample(EVERY[59:649] if way == "of a house" else EVERY[:590], 295)
    cells, persons = _of_their_own(OWN[way][0], own, 700, VISITS)
    made = _written(cells, persons, mode)[0]
    said = [found[1] for found in (re.search(OWN[way][1], cell) for cell in made) if found]
    assert len(said) > 0.9 * len(own) * VISITS and len(set(said)) > 100
    assert not {int(number) for number in said} & {int(number) for number in own}
    assert all(int(number) % 100 < 60 and int(number) <= 2400 for number in said)
    assert inside_text.own_forms([cell or "" for cell in cells], persons, FLOOR)


@pytest.mark.parametrize("sharing", [1, 2])
def test_no_number_of_a_full_study_is_written_in_another_dress(sharing: int) -> None:
    """Every number of twenty places is in use, by one patient or by a couple: none of them is written, nor `959` for `0959`, for the noughts
    of a column are typed by what stands in for one too. Mutants: the walk from `1000` down, or that of a whole series, types no nought;
    a full day of one person's or a couple's numbers taken for nobody's."""
    numbers = random.Random(sharing).sample(EVERY, len(EVERY))
    cells, persons = _of_their_own(lambda own, last: f"study {own} HR {60 + int(own) % 40} {last}", [each for each in numbers for _one in range(sharing)], 600, 3)
    made = _written(cells, persons, inside_text.MODE_TAIL)[0]
    said = [found[1] for found in (re.search(r"study (\d+)", cell) for cell in made) if found]
    assert len(said) > 0.9 * len(EVERY) * sharing * 3
    assert not {int(number) for number in said} & {int(number) for number in EVERY}


def test_whose_the_numbers_are_that_read_as_times() -> None:
    """Of 500 patients the numbers behind a word are times where they are new at each visit, and may be the patients' own where each keeps
    his, or where nobody can say so; those of 1,500 patients who keep a time of the working hours each are nobody's, for they fill
    the day; those of 1,180 patients of a study are theirs however full it is, a couple's too, and those of families of three until
    nearly all are in use. Mutants: numbers that change taken for the patient's; those that more than four share; no full day; a full day
    without asking how many share a number, or how full it is; years counted."""
    draw = random.Random(11)
    hours = [_typed(_in_surgery(draw)[0]) for _one in range(6000)]
    study = draw.sample(EVERY, len(EVERY))
    for what, numbers, people, rows, theirs in (
            ("new at each visit", hours[:400], 100, 4, False), ("kept", [hours[row // 4] for row in range(2000)], 500, 4, True), ("one row each", hours[:500], 500, 1, True),
            ("the working hours", [hours[row // 2] for row in range(3000)], 1500, 2, False), ("half as many", [hours[row // 2] for row in range(1500)], 750, 2, True),
            ("on the quarter", [f"{each[:2]}{int(each[2:]) // 15 * 15:02d}" for each in hours[:500] for _row in range(4)], 500, 4, False),
            ("a full study", [study[row // 2] for row in range(2360)], 1180, 2, True), ("couples", [study[row // 4] for row in range(4720)], 2360, 2, True),
            ("families, seven in ten", [study[row // 6] for row in range(6 * 826)], 3 * 826, 2, True),
            ("families, all", [study[row // 6] for row in range(6 * 1180)], 3 * 1180, 2, False)):
        assert len(numbers) == people * rows, what
        timed = _learned([f"told {number}, walks well" for number in numbers], [row // rows for row in range(len(numbers))])
        assert timed["told"][4] == (1 if theirs else 0), what
        for doubted in (False, True):
            assert bool(inside_text._times_in(inside_text.dated(inside_text.word_tokens("told 0937, walks well")), timed, doubted)) == (doubted == theirs), what
    years = [f"in {1950 + row // 4 % 50 if row % 2 else hours[row]}, walks well" for row in range(4000)]
    assert _learned(years, [row // 4 for row in range(4000)])["in"][3:] == [1, 0]


def test_a_full_day_keeps_its_hours() -> None:
    """1,500 patients who each keep one time on two rows leave two minutes in a hundred free where most are: taken for their own numbers the
    made-up times pile up at the ends of the day (818 (177) minutes for 749 (154)); and those of 850 patients, taken for their own, keep
    their mean and spread, for one of the nearest free times is learned in the place of each. Mutants: no full day; what is learned in a
    time's place is any number near it (178 for 161)."""
    for people, theirs in ((1500, 0), (850, 1)):
        draw = random.Random(people)
        cells: "list[str | None]" = []
        for person in range(people):
            at, rate = _in_surgery(draw)
            cells += [f"incision {_typed(at)}, HR {rate}, {ENDINGS[(person + visit) % 4]}" for visit in range(2 + person % 2)]
        persons = [person for person in range(people) for _visit in range(2 + person % 2)]
        made, entry = _written(cells, persons, inside_text.MODE_TAIL)
        assert typing.cast("dict[str, list[int]]", entry[inside_text.TIMED])["incision"][4] == theirs
        true, false = [_read("with its nought", [cell for cell in each if cell]) for each in (cells, made)]
        assert len(false) == len(true) and all(int(times[0]) % 100 < 60 for times, _rate in false)
        minutes = [[_minute(times[0]) for times, _rate in each] for each in (true, false)]
        assert abs(statistics.fmean(minutes[1]) - statistics.fmean(minutes[0])) < 16
        assert 0.92 < statistics.pstdev(minutes[1]) / statistics.pstdev(minutes[0]) < 1.08


def test_a_note_met_again_keeps_its_minute() -> None:
    """A note the column holds already gives place to one of the same minute, its pulse at most three values off, where its times may be the
    patients' own and few minutes are free; where they are nobody's, or no other number stands in it, it is drawn anew as before. Mutants:
    the time moved in place of the pulse; asked whosever the times are."""
    for way, kept, near in (("with its nought", True, True), ("with its nought", False, False)):
        cells, persons = _notes(way, kept)
        writer = inside_text._writer_of(_written(cells, persons, inside_text.MODE_TAIL)[1], inside_text._stream(7, "c", "text"))
        pulses = sorted({rate for _times, rate in _read(way, [cell for cell in cells if cell])})
        moved = 0
        for _draw in range(60):
            text = inside_text._cell_of(writer, writer.keys[0])
            if not inside_text._fresh(writer, text):
                continue
            another = inside_text._beside_it(writer, writer.keys[0], inside_text._take(writer, text))
            (times, rate), (its, other) = _read(way, [text])[0], _read(way, [another])[0]
            assert times == its and another[-10:] == text[-10:]
            assert abs(pulses.index(other) - pulses.index(rate)) <= 3 and (another == text or inside_text._fresh(writer, another))
            moved += another != text
        assert moved > 20 if near else moved == 0
    cells, persons = _of_their_own(lambda own, last: f"study {own}, {last}", EVERY[:295], 700, VISITS)
    writer = inside_text._writer_of(_written(cells, persons, inside_text.MODE_TAIL)[1], inside_text._stream(7, "c", "text"))
    text = inside_text._take(writer, inside_text._cell_of(writer, writer.keys[0]))
    assert inside_text._beside_it(writer, writer.keys[0], text) == text


def test_the_crowded_middle_of_a_day_keeps_its_notes() -> None:
    """900 patients keep one time and one pulse each on four rows with four endings: from 10 to 15 h hardly a minute is free, and the notes
    written there again and again ended where minutes are free, in the late afternoon (4 in 100 of all). Mutant: a note met again is drawn
    until one is new."""
    draw = random.Random(3)
    cells: "list[str | None]" = []
    for person in range(900):
        at, rate = _in_surgery(draw)
        cells += [f"incision {_typed(at)}, HR {rate}, {ENDINGS[(person + visit) % 4]}" for visit in range(4)]
    made, entry = _written(cells, [row // 4 for row in range(len(cells))], inside_text.MODE_TAIL)
    assert typing.cast("dict[str, list[int]]", entry[inside_text.TIMED])["incision"][4] == 1
    minutes = [[_minute(times[0]) for times, _rate in _read("with its nought", [cell for cell in each if cell])] for each in (cells, made)]
    middle = [sum(1 for minute in each if 600 <= minute < 900) / len(each) for each in minutes]
    assert abs(middle[1] - middle[0]) < 0.025
    assert abs(statistics.fmean(minutes[1]) - statistics.fmean(minutes[0])) < 12
    assert 0.95 < statistics.pstdev(minutes[1]) / statistics.pstdev(minutes[0]) < 1.05


def test_a_rare_word_says_itself_whose_its_numbers_are() -> None:
    """Twenty-five patients carry `enr 0937` in a column whose other notes type a time, new at each visit, behind one of 160 words. No word
    has enough of them to show times by itself, all together do; the times are nobody's and the twenty-five numbers are not. Mutant: a
    rare word is not asked by itself."""
    draw = random.Random(12)
    own = draw.sample(EVERY, 25)
    words = [f"{word}{more}" for word in MANY for more in ("", "s", "ing", "ly", "er", "est", "ish", "um")]
    cells: "list[str | None]" = [f"enr {own[row // VISITS]}, {ENDINGS[0]}" if row < 25 * VISITS else
                                 f"{words[row % 160]} {_typed(_in_surgery(draw)[0])}, {ENDINGS[row % 4]}" for row in range(PEOPLE * VISITS)]
    persons = [row // VISITS for row in range(PEOPLE * VISITS)]
    timed = _learned(cells, persons)
    assert timed[inside_text._ANYWHERE][4] == 0 and timed["enr"][4] == 1
    said = {found[1] for found in (re.search(r"enr (\d+)", cell) for cell in _written(cells, persons, inside_text.MODE_TAIL)[0]) if found}
    assert len(said) > 5 and not {int(number) for number in said} & {int(number) for number in own}


def test_no_module_gives_a_name_twice() -> None:
    """A second value for a name that a module has already is read by everybody who asks for the first: so `the start of a text` was written
    over the brackets and quotes that may open one, and a telephone number in brackets was no longer found among measurements. Mutant:
    `_AT_THE_START` named `_OPENS_A_TEXT`."""
    twice = []
    for path in sorted(pathlib.Path(inside_text.__file__).parent.glob("*.py")):
        met: "set[str]" = set()
        for node in ast.parse(path.read_text(encoding="utf-8")).body:
            targets = node.targets if isinstance(node, ast.Assign) else [node.target] if isinstance(node, ast.AnnAssign) else []
            names = [each.id for target in targets for each in ast.walk(target) if isinstance(each, ast.Name)]
            names += [node.name] if isinstance(node, (ast.FunctionDef, ast.ClassDef)) else []
            twice += [f"{path.name}:{node.lineno} {each}" for each in names if each in met]
            met |= set(names)
    assert twice == []


def test_a_time_few_people_have_is_none_of_a_free_note() -> None:
    """Where a column's times are few and far between, a made-up one is none of the real ones, as with a colon; here each visit has another of
    them, so they are nobody's own. Mutant: `_time_of_few` answers no."""
    draw = random.Random(4)
    minutes = draw.sample(range(0, 1440), 90)
    cells = [f"seen {_typed(minutes[(row // 4 + 23 * (row % 4)) % 90])}, HR {round(draw.gauss(80, 12))}, {draw.choice(ENDINGS)}" if row < 360 else ""
             for row in range(PEOPLE * 4)]
    persons = [row // 4 for row in range(PEOPLE * 4)]
    made, entry = _written([cell or None for cell in cells], persons, inside_text.MODE_FREE)
    assert typing.cast("dict[str, list[int]]", entry[inside_text.TIMED])["seen"][4] == 0
    said = [found[1] for found in (re.search(r"seen (\d+)", cell) for cell in made) if found]
    assert len(said) > 300
    assert not {_minute(number) for number in said} & set(minutes)


def test_a_record_without_times_is_read_and_a_damaged_one_is_not() -> None:
    """A private record written before the times were learned is written from as before; one whose times are no spans is refused. Mutant:
    `_times_of_entry` hands on what it finds."""
    cells, persons = _notes("with its nought")
    made, entry = _written(cells, persons, inside_text.MODE_TAIL)
    held = [SHARED if cell is None else cell for cell in cells]
    older = {word: entry[word] for word in entry if word != inside_text.TIMED}
    assert len(inside_text.write_column(inside_text.zone_of({"c": older}), "c", held, 7, persons)) == len(cells)
    for damaged in ("x", {"incision": "x"}, {"incision": [1, 2, 0, 0]}, {"incision": [1, 2, 0, 0, "x"]}):
        with pytest.raises(inside_text.TextError):
            inside_text.write_column(inside_text.zone_of({"c": {**entry, inside_text.TIMED: damaged}}), "c", held, 7, persons)


@pytest.mark.parametrize("mode", [inside_text.MODE_TAIL, inside_text.MODE_FREE])
def test_two_times_across_midnight_keep_their_order(mode: str) -> None:
    """`in 2350 out 0015`: as many made-up pairs cross midnight as real ones, and nine in ten last as long as some real one. Mutant:
    two numbers drawn each alone."""
    draw = random.Random(7)
    persons = [row // VISITS for row in range(PEOPLE * VISITS)]
    cells: "list[str | None]" = []
    for person in range(PEOPLE):
        at, long, rate = round(draw.gauss(0, 100)), draw.randrange(30, 240), round(draw.gauss(80, 12))
        cells += [f"in {_typed(at % 1440)} out {_typed((at + long) % 1440)}, HR {rate}, {ENDINGS[(person + visit) % 4]}" for visit in range(VISITS)]
    read = r"in (\d{4}) out (\d{4})"
    real, made = [[(int(found[1]), int(found[2])) for found in (re.search(read, cell or "") for cell in each) if found]
                  for each in (cells, _written(cells, persons, mode)[0])]
    assert len(made) == len(real)
    assert all(number % 100 < 60 and number <= 2400 for times in made for number in times)
    over = [sum(1 for first, last in each if last < first) / len(each) for each in (real, made)]
    assert abs(over[1] - over[0]) < 0.05
    lengths = [(_minute(f"{last:04d}") - _minute(f"{first:04d}")) % 1440 for first, last in made]
    assert sum(1 for length in lengths if 30 <= length < 240) > 0.9 * len(lengths)


def test_years_and_times_behind_one_word_are_told_apart() -> None:
    """`in 0937` and `in 1998` in one column: the word stands before times, and no year that a clock does not show is one. Mutants: years
    counted as times or as none; the mark of the years left out, by which `in 1998` becomes `in 1759`."""
    draw = random.Random(8)
    texts = [f"in {_typed(_in_surgery(draw)[0])}, walks well" for _row in range(600)] + [f"in {year}, walks well" for year in range(1950, 2000) for _row in range(12)]
    timed = _learned(texts, [row // VISITS for row in range(len(texts))])
    assert timed["in"][3:] == [1, 0]
    for text, times in (("in 0937, walks well", 1), ("in 1998, walks well", 0), ("in 1175, walks well", 1)):
        assert len(inside_text._times_in(inside_text.dated(inside_text.word_tokens(text)), timed)) == times, text


def test_a_year_and_a_far_number_beside_times_stay_what_they_are() -> None:
    """In a column of times a year is none, nor is a count whose first figures are no hour, and a year of birth that shows an age of 90 is
    not written; neither is the number of a house. Mutants: `_ANYWHERE` given to a year (`wed 2004` is taken for four minutes past eight in
    the evening) or to `WBC 8900`; no `_says_90` asked; no `_addresses` asked."""
    draw = random.Random(5)
    persons = [row // VISITS for row in range(PEOPLE * VISITS)]
    cells: "list[str | None]" = []
    for person in range(PEOPLE):
        first = ("CABG 1998", "CABG 2004", "born 1934", "WBC 8900")[0 if person % 25 else draw.randrange(1, 4)]
        cells += [f"{first}, incision {_typed(_in_surgery(draw)[0])}, HR {round(draw.gauss(80, 12))}, {ENDINGS[(person + visit) % 4]}" for visit in range(VISITS)]
    timed = _learned(cells, persons)
    assert timed["incision"][4] == 0 and timed[inside_text._ANYWHERE][4] == 0
    for text, times in (("CABG 1998, incision 0937", 1), ("born 1934, incision 0937", 1), ("WBC 8900, incision 0937", 1), ("told 1142, incision 0937", 2),
                        ("wed 2004, incision 0937", 1), ("1142 Oak Lane, incision 0937", 1), ("28 Oak Lane, told 1142, incision 0937", 2)):
        assert len(inside_text._times_in(inside_text.dated(inside_text.word_tokens(text)), timed)) == times, text
    newborns = [f"born {_typed(draw.randrange(1440))}" for _row in range(400)]
    timed = _learned(newborns, [row // VISITS for row in range(400)])
    for text, times in (("born 0937", 1), ("born 1934", 0)):
        assert len(inside_text._times_in(inside_text.dated(inside_text.word_tokens(text)), timed)) == times, text
    made = _written(cells, persons, inside_text.MODE_TAIL)[0]
    said = {found[1] for found in (re.search(r"CABG (\d+)", cell) for cell in made) if found}
    assert said <= {"1998", "2004"}
    assert "1934" not in " ".join(made)


# -- the shipped commands ----------------------------------------------------------------------------------------------------------


def _answered(questions: pathlib.Path) -> int:
    """Each open question of the file answered: a note is text and names nobody, a number is a measurement; how many were open."""
    if not questions.exists():
        return 0
    opened = 0
    document = json.loads(questions.read_text(encoding="utf-8"))
    stack = [document]
    while stack:
        each = stack.pop()
        if isinstance(each, dict):
            offered = [a["answer"] if isinstance(a, dict) else a for a in each.get("answers_you_can_give", [])]
            if "column" in each and not each.get("your_answer") and offered:
                each["your_answer"] = next((word for word in ("no", "text", "measurement", "keep") if word in offered), offered[0])
                opened += 1
            if isinstance(each.get("all_at_once"), dict) and not each["all_at_once"].get("your_answer"):
                each["all_at_once"]["your_answer"] = "yes"
            stack += list(each.values())
        elif isinstance(each, list):
            stack += each
    questions.write_text(json.dumps(document), encoding="utf-8", newline="\n")
    return opened


def test_the_times_of_a_twin_of_the_shipped_commands(tmp_path: pathlib.Path) -> None:
    """The whole road on 1,000 patients of twenty rows, half of them with the time of an operation and a pulse in each remark: describe,
    answer, make the twin, check it. Every time is one of the day, inside the real ones, and mean, spread and link hold. Mutant: no
    times learned."""
    draw = random.Random(6)
    people, rows = 1000, 20
    kept = [_in_surgery(draw) for _person in range(people)]
    lines = []
    for person in range(people):
        for visit in range(rows):
            at, usual = kept[person]
            own, rate = person < people // 2, usual + round(draw.gauss(0, 4))
            lines += [[f"P{100000 + 7 * person}", visit + 1, round(draw.gauss(50, 12), 1),
                       f"incision {_typed(at)}, HR {rate}, {ENDINGS[(person + visit) % 4]}" if own else SHARED]]
    table, out = tmp_path / "visits.csv", tmp_path / "out"
    out.mkdir()
    with table.open("w", encoding="utf-8", newline="") as file:
        csv.writer(file, lineterminator="\n").writerows([["patient_id", "visit", "score", "remark"], *lines])
    questions, twin = out / "visits-questions.json", out / "visits-twin.csv"
    places = inside.Places(tmp_path / "installation" / "synthtwin" / "inside", (), (), installation.system_name(), ())
    said = io.StringIO()
    with pytest.MonkeyPatch.context() as patch, contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
        patch.setattr(cli, "_INSIDE_RECORD_SHIPPED", True)
        patch.setattr(inside, "default_places", lambda: places)
        call = [str(table), "--out-dir", str(out), "--person", "patient_id"]
        described = cli.main(["profile", *call, "--replace"])
        ended = -1
        for turn in range(8):
            if not _answered(questions) and turn and twin.exists():
                break
            ended = cli.main(["twin", *call, "--replace", "--replace-description", "--seed", "7", *(["--answers", str(questions)] if questions.exists() else [])])
        checked = cli.main(["check", *call])
    assert described == 0 and ended in (0, 3) and checked == 0, (described, ended, checked, said.getvalue()[-3000:])
    made = [line["remark"] for line in csv.DictReader(io.StringIO(twin.read_text(encoding="utf-8")))]
    real, false = [[(int(found[1]), int(found[2])) for found in (re.search(r"incision (\d+), HR (\d+)", text) for text in texts) if found]
                   for texts in ([line[3] for line in lines], made)]
    assert len(false) == len(real) == people // 2 * rows
    assert all(time % 100 < 60 for time, _rate in false)
    assert min(real)[0] <= min(false)[0] and max(false)[0] <= max(real)[0]
    minutes = [[_minute(f"{time:04d}") for time, _rate in each] for each in (real, false)]
    assert abs(statistics.fmean(minutes[1]) - statistics.fmean(minutes[0])) < 20
    assert 0.92 < statistics.pstdev(minutes[1]) / statistics.pstdev(minutes[0]) < 1.08
    assert abs(_link(minutes[1], [rate for _time, rate in false]) - _link(minutes[0], [rate for _time, rate in real])) < 0.12
