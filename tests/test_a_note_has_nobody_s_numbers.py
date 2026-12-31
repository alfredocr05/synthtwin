"""A short note with numbers is not one patient's note again, nor that note a little changed (plan P4-D789).

A wording that eleven people write is kept whole, and its numbers took one real row's ranks, moved by at most a twenty-fifth of the ranks
among the wording's own rows. Of a wording of seventeen rows that is less than one row's place: `right wrist weak, glucose 91, seen in week
3` was one patient's whole note again in half of the made-up cells, where chance makes one in three hundred. Now the numbers of such a note
are mixed from three rows of the wordings alike. What a study reads from them stays: means, spreads, ties, the time from a start to its end,
amounts far above the others, tens where tens were typed. Every table here is invented."""

from __future__ import annotations

import collections
import contextlib
import csv
import datetime
import io
import json
import math
import pathlib
import random
import re
import statistics
import typing

import pytest

from synthtwin import cli, inside, inside_text, installation, twin_checks

C, V = "bcdfghjklmnprstvw", "aeiou"
LAST = ("walks well", "sleeps badly", "eats little", "no pain")


def _phrases(many: int, seed: int = 5) -> "list[str]":
    rng = random.Random(seed)

    def word() -> str:
        return rng.choice(C) + rng.choice(V) + rng.choice(C) + rng.choice(V) + rng.choice(C)

    one = [word() for _ in range(max(2, round(many ** 0.5)))]
    two = [word() for _ in range(math.ceil(many / len(one)))]
    return [f"{first} {second}" for first in one for second in two][:many]


def _clock(minute: int, colon: str = "") -> str:
    return f"{minute // 60 % 24:02d}{colon}{minute % 60:02d}"


def _bound(value: float, least: float, most: float) -> float:
    return max(least, min(most, value))


def _notes(kind: str, people: int, rows: int, phrases: int, seed: int = 1) -> "tuple[list[str], list[int]]":
    """Notes of one kind, a phrase behind each. Another ``seed``, other notes of the same patients: what an honest second sample has."""
    rng, same = random.Random(f"{kind}{seed}"), random.Random(f"{kind} of the patients")
    said = _phrases(phrases)
    cells: "list[str]" = []
    who: "list[int]" = []
    for person in range(people):
        own = same.gauss(0, 1)
        for _row in range(rows):
            first = 0.5 * own + 0.87 * rng.gauss(0, 1)
            second = 0.6 * first + 0.8 * rng.gauss(0, 1)
            if kind == "sugar":
                note = f"glucose {round(_bound(130 + 35 * first, 50, 400))}"
            elif kind == "week":
                note = f"glucose {round(_bound(130 + 35 * first, 50, 400))}, seen in week {round(_bound(20 + 9 * second, 1, 39))}"
            elif kind == "pressure":
                note = f"BP {round(130 + 18 * first)}/{round(78 + 10 * second)}, HR {round(80 + 12 * rng.gauss(0, 1))}"
            elif kind == "colon" or kind == "times":
                start = round(_bound(750 + 140 * first, 425, 1_120))
                between = (":", " to ") if kind == "colon" else ("", " out ")
                note = f"in {_clock(start, between[0])}{between[1]}{_clock(start + round(_bound(70 + 25 * second, 5, 300)), between[0])}"
            elif kind == "night":
                start = round(1_390 + 50 * first)
                note = f"asleep {_clock(start)} awake {_clock(start + round(_bound(420 + 45 * second, 60, 700)))}"
            elif kind == "late":
                start = round(1_420 + 50 * first)
                end = start + round(_bound(40 + 14 * second, 5, 100))
                note = f"up at {start // 60 % 24}:{start % 60:02d} back at {end // 60 % 24}:{end % 60:02d}"
            elif kind == "apart":
                note = f"ate at {_clock(round(_bound(720 + 150 * first, 400, 1_000)), ':')}, walked at {_clock(round(_bound(720 + 150 * rng.gauss(0, 1), 400, 1_000)), ':')}"
            elif kind == "signs":
                note = (f"T {_bound(36.8 + 0.5 * first, 34.5, 41):.1f}, HR {round(80 + 12 * (0.4 * first + 0.92 * rng.gauss(0, 1)))}, BP {round(130 + 18 * first)}/"
                        f"{round(78 + 10 * (0.7 * first + 0.71 * rng.gauss(0, 1)))}, RR {round(16 + 3 * rng.gauss(0, 1))}, SpO2 {round(_bound(96 + 2 * rng.gauss(0, 1), 78, 100))}")
            elif kind == "birth":
                note = f"weight {_bound(3.3 + 0.5 * first, 1.4, 6):.1f} kg, length {round(50 + 2.2 * second)} cm"
            elif kind == "adult":
                note = f"weight {_bound(78 + 14 * first, 35, 170):.1f} kg, length {round(169 + 9 * second)} cm"
            elif kind == "loss":
                lost = math.exp(5.2 + 0.8 * first)
                note = f"EBL {round(_bound(10 * round(lost / 10) if lost < 200 else 50 * round(lost / 50), 10, 4_000))}, lactate {_bound(math.exp(0.5 + 0.5 * second), 0.3, 18):.1f}"
            else:
                assert kind == "stage"
                stage = 1 + min(3, int(2 * abs(first)))
                note = f"stage {stage}, depth {_bound(1.2 * stage + 0.8 * rng.gauss(0, 1), 0.2, 9):.1f} mm"
            cells += [f"{note}, {rng.choice(said)}"]
            who += [person]
    return cells, who


READ = {"sugar": r"glucose (\d+), ", "week": r"glucose (\d+), seen in week (\d+), ", "pressure": r"BP (\d+)/(\d+), HR (\d+), ",
        "colon": r"in (\d\d:\d\d) to (\d\d:\d\d), ", "times": r"in (\d{4}) out (\d{4}), ", "night": r"asleep (\d{4}) awake (\d{4}), ",
        "late": r"up at (\d+:\d\d) back at (\d+:\d\d), ",
        "apart": r"ate at (\d\d:\d\d), walked at (\d\d:\d\d), ", "loss": r"EBL (\d+), lactate (\d+\.\d), ", "stage": r"stage (\d), depth (\d\.\d) mm, ",
        "signs": r"T (\d\d\.\d), HR (\d+), BP (\d+)/(\d+), RR (\d+), SpO2 (\d+), ", "birth": r"weight (\d+\.\d) kg, length (\d+) cm, "}


def _read(kind: str, cells: "typing.Iterable[str]") -> "list[tuple[str, list[int]]]":
    """Of each note of a kind its phrase and its numbers, in units of the last figure typed, a time in minutes."""
    out: "list[tuple[str, list[int]]]" = []
    for cell in cells:
        found = re.fullmatch(READ[kind] + r"([a-z]+ [a-z]+)", cell)
        if found:
            numbers = [each.replace(".", "") for each in found.groups()[:-1]]
            if kind in ("colon", "times", "night", "late", "apart"):
                plain = [each.replace(":", "").rjust(4, "0") for each in numbers]
                assert all(int(each[:2]) < 24 and int(each[2:]) < 60 for each in plain), cell
                numbers = [f"{60 * int(each[:2]) + int(each[2:])}" for each in plain]
            out += [(found.groups()[-1], [int(each) for each in numbers])]
    return out


def _entry(cells: "list[str]", who: "list[int]", mode: str = inside_text.MODE_FREE, keep: "typing.Sequence[str]" = ()) -> "dict[str, object]":
    found = inside_text.entry_of(cells, mode, list(keep), who, 11)
    assert found is not None and found["style"] == "words"
    return found


def _made(cells: "list[str]", who: "list[int]", entry: "dict[str, object] | None" = None, seed: int = 7) -> "list[str]":
    """The twin's cells: one stand-in of the description for each different text, as the tool writes them."""
    names: "dict[str, str]" = {}
    stand = [names.setdefault(cell, f"group-{len(names) + 1}") for cell in cells]
    entry = _entry(cells, who) if entry is None else entry
    made = inside_text.write_column(inside_text.zone_of({"note": entry}), "note", stand, seed, who)
    assert made is not None
    return made


def _of_few(cells: "list[str]", who: "list[int]") -> "set[str]":
    held: "dict[str, set[int]]" = collections.defaultdict(set)
    for cell, person in zip(cells, who):
        held[cell].add(person)
    return {cell for cell in held if len(held[cell]) <= 10}


def _column(read: "list[tuple[str, list[int]]]", at: int) -> "list[float]":
    return [float(numbers[at]) for _phrase, numbers in read]


def _as_before(entry: "dict[str, object]") -> "dict[str, object]":
    """The entry a record held before this decision."""
    templates = typing.cast("dict[str, dict[str, object]]", entry["templates"])
    older = {said: {name: templates[said][name] for name in templates[said] if name != inside_text.MIXED} for said in templates}
    return {**{name: entry[name] for name in entry if name != inside_text.WHOLE_REMARKS}, "templates": older}


@pytest.mark.parametrize("kind", ["sugar", "week", "pressure", "colon", "times", "loss"])
def test_a_note_is_no_nearer_to_a_patient_s_than_chance_has_it(kind: str) -> None:
    """Notes in wordings of about seventeen rows: the whole notes of a few patients, and those with every number within 2 of one such note, beside
    what other notes of the same patients give. Mutants: a note takes one row's numbers (four in ten to nine in ten were near); the two others are one row."""
    cells, who = _notes(kind, 400, 10, 235)
    entry = _entry(cells, who)
    few = _of_few(cells, who)
    beside: "dict[str, list[list[int]]]" = collections.defaultdict(list)
    for phrase, numbers in _read(kind, few):
        beside[phrase] += [numbers]

    def near(texts: "list[str]") -> float:
        read = [each for each in _read(kind, texts) if each[0] in written]
        return sum(1 for phrase, numbers in read if any(all(abs(one - other) <= 2 for one, other in zip(numbers, real)) for real in beside[phrase])) / len(read)

    made = _made(cells, who, entry)
    written = {phrase for phrase, _numbers in _read(kind, made)}
    assert len(_read(kind, made)) > (0.8 if kind not in ("colon", "times") else 0.3) * len(made)
    anew = _notes(kind, 400, 10, 235, seed=2)[0]
    met, chance = sum(1 for cell in made if cell in few) / len(made), sum(1 for cell in anew if cell in few) / len(anew)
    assert met <= 1.25 * chance + 0.01, (met, chance)
    assert near(made) <= 1.35 * near(anew) + 0.02, (near(made), near(anew))
    assert near(_made(cells, who, _as_before(entry))) > 1.5 * near(made)


@pytest.mark.parametrize("kind", ["week", "pressure", "loss"])
def test_what_a_study_reads_from_the_notes_stays(kind: str) -> None:
    """Mutants: the mix is not drawn together by the root of three (the spread is 1.7 times the real one); each number has its own three
    rows (no tie is left); the numbers are mixed as they are and not as scores (an amount far above the others is lost in the middle)."""
    cells, who = _notes(kind, 400, 10, 235)
    real, twin = _read(kind, cells), _read(kind, _made(cells, who))
    assert len(twin) > 0.9 * len(real)
    for at in range(len(real[0][1])):
        one, other = _column(real, at), _column(twin, at)
        # ...within 2 in 100, or what chance alone moves the mean of so many by.
        assert abs(statistics.fmean(other) - statistics.fmean(one)) < max(0.02 * statistics.fmean(one), 3 * statistics.pstdev(one) / len(one) ** 0.5), (at, statistics.fmean(one), statistics.fmean(other))
        assert 0.93 < statistics.pstdev(other) / statistics.pstdev(one) < 1.07, (at, statistics.pstdev(one), statistics.pstdev(other))
        high = sorted(one)[int(0.9 * len(one))]
        assert abs(sum(1 for each in one if each > high) / len(one) - sum(1 for each in other if each > high) / len(other)) < 0.015
        assert abs(statistics.median(one) - statistics.median(other)) <= 0.03 * statistics.median(one) + (10 if kind == "loss" and not at else 1)
        # ...a number that few patients have, at the ends, makes way for one that nobody has (plan P4-D758).
        assert sum(1 for each in other if not min(one) <= each <= max(one)) < 0.005 * len(other)
    tied = [statistics.correlation(_column(read, 0), _column(read, 1)) for read in (real, twin)]
    assert abs(tied[0] - tied[1]) < 0.05, tied


@pytest.mark.parametrize("kind", ["colon", "times", "night", "late"])
def test_an_end_keeps_its_time_from_the_start(kind: str) -> None:
    """Beside the real notes of the wordings that are kept: `09:05` and `10:15` are typed otherwise, on every version, and a phrase that few write
    with an hour below ten is written with a later one. The start stays in its hours, those of a night too, and keeps its tie to the length.
    Mutants: an end is a time of its own (one in five came before its start), or two numbers, an hour and a minute; the time between two is not
    taken past midnight; the day opens at nought, and who is up at a quarter past twelve is the first of the day, not the last of the evening."""
    cells, who = _notes(kind, 400, 10, 60)
    made = _made(cells, who)

    def said(cell: str) -> str:
        return re.sub(r"\d", "#", re.sub(r"(?<!\d)0|(?<=:)0", "0-", cell))

    kept = {said(cell) for cell in made}
    noon = 720 if kind in ("night", "late") else 0
    read = [[((start - noon) % 1440, (end - start) % 1440) for _phrase, (start, end) in _read(kind, texts)]
            for texts in ([cell for cell in cells if said(cell) in kept], made)]
    real, twin = [[length for _start, length in each] for each in read]
    assert len(twin) > 0.6 * len(cells) and len(real) > 0.6 * len(cells)
    assert abs(statistics.fmean(twin) - statistics.fmean(real)) < 0.05 * statistics.fmean(real), (statistics.fmean(real), statistics.fmean(twin))
    assert 0.9 < statistics.pstdev(twin) / statistics.pstdev(real) < 1.1, (statistics.pstdev(real), statistics.pstdev(twin))
    assert min(real) - 10 <= min(twin) and max(twin) <= max(real) + 10
    starts = [[float(start) for start, _length in each] for each in read]
    assert min(starts[0]) - 10 <= min(starts[1]) and max(starts[1]) <= max(starts[0]) + 10
    tied = [statistics.correlation(one, [float(length) for length in other]) for one, other in zip(starts, (real, twin))]
    assert tied[0] > 0.35 and abs(tied[0] - tied[1]) < 0.06, tied


def test_a_time_few_people_have_gives_way_to_a_free_minute_and_its_end_goes_with_it() -> None:
    """Where the hours are full of patients' own times (`1310`, plan P4-D910), a mixed time takes one of the nearest minutes that few people have not,
    and its end is set from there. Mutants: the time left for the next rule, which moved it as a number to `1360`, an hour late; the end set
    from where the start was."""
    cells, who = _notes("times", 400, 10, 60)
    entry = _entry(cells, who)
    entry[inside_text.NUMBERS_OF_FEW] = inside_text._filter_of([_clock(minute) for minute in range(780, 810)])
    writer = inside_text._writer_of(entry, inside_text._stream(7, "note", "text"))
    assert [inside_text._free_minute(writer, minute, 1) for minute in (600, 779, 810)] == [600, 779, 810]
    for minute in range(780, 810):
        near = {inside_text._free_minute(writer, minute, 1) for _try in range(20)}
        nearest = min(minute - 779, 810 - minute)
        assert len(near) > 1 and not any(780 <= each < 810 or abs(each - minute) > nearest + 6 for each in near), (minute, near)
    key = [said for said in sorted(writer.templates) if inside_text.MIXED in writer.templates[said]][0]
    start = inside_text._Measure("t", 0, 0, "", numbers=[float(minute) for minute in range(780, 810)])
    length = inside_text._Measure("+", 1, 1, "", numbers=[70.0] * 30)
    writer.mixes = {key: inside_text._Mix([start, length], [([0.0, 0.0], [0.0, 0.0])], [[-1.0, 0.0], [0.0, 0.0], [1.0, 0.0]])}
    drawn = [inside_text._numbers_mixed(writer, key, False) for _draw in range(200)]
    times = [[60 * int(each[at][:2]) + int(each[at][2:]) for at in (0, 1)] for each in drawn]
    assert len({one for one, _end in times}) > 6 and not any(780 <= one < 810 for one, _end in times)
    assert {end - one for one, end in times} == {70}


def test_two_times_that_have_nothing_to_do_with_each_other_stay_in_their_hours() -> None:
    """A meal and a walk, each between 6:40 and 16:40. Mutant: the second is always taken from the first, and a patient walks at night."""
    cells, who = _notes("apart", 400, 10, 60)
    twin = _read("apart", _made(cells, who))
    assert len(twin) > 0.5 * len(cells)
    assert all(400 <= each <= 1_000 for _phrase, numbers in twin for each in numbers)
    assert abs(statistics.correlation(_column(twin, 0), _column(twin, 1))) < 0.06


ORDERS = {"month first": "{0}/{1}", "day first": "{1}/{0}", "with noughts": "{0:02d}/{1:02d}"}


def _day_typed(day: int, order: str) -> str:
    """A day of the year, counted from nought and past its end round, typed without the year."""
    typed = datetime.date(2001, 1, 1) + datetime.timedelta(days=day % 365)
    return ORDERS[order].format(typed.month, typed.day)


def _day_read(first: str, last: str, order: str) -> "int | None":
    """The day of the year that two numbers say, None where they say none."""
    month, day = (last, first) if order == "day first" else (first, last)
    try:
        return (datetime.date(2001, int(month), int(day)) - datetime.date(2001, 1, 1)).days
    except ValueError:
        return None


@pytest.mark.parametrize(("order", "middle"), [("month first", 200), ("day first", 200), ("with noughts", 200), ("month first", 365)])
def test_a_day_without_its_year_is_a_day_of_the_calendar(order: str, middle: int) -> None:
    """`seen 3/14, HR 82`: a month and a day drawn each by itself said the 31st of June, or the 32nd, in one note of twenty. Mutants: the two are two numbers;
    which of the two is the month is not asked; a nought is not typed again; the days of a winter are cut at New Year."""
    rng = random.Random(67)
    said = _phrases(60)
    cells = []
    for _row in range(4_000):
        first = rng.gauss(0, 1)
        day = round(_bound(200 + 70 * first, 0, 364)) if middle == 200 else round(_bound(middle + 25 * first, 290, 440))
        cells += [f"seen {_day_typed(day, order)}, HR {round(80 + 12 * (0.4 * first + 0.92 * rng.gauss(0, 1)))}, {rng.choice(said)}"]
    real, twin = [[(_day_read(each.group(1), each.group(2), order), float(each.group(3)), each.group(1) + each.group(2))
                   for each in (re.fullmatch(r"seen (\d+)/(\d+), HR (\d+), [a-z ]+", cell) for cell in texts) if each]
                  for texts in (cells, _made(cells, [row // 4 for row in range(4_000)]))]
    assert len(twin) > (3_800 if order != "with noughts" else 3_000)
    assert sum(1 for day, _pulse, _typed in twin if day is None) < 0.005 * len(twin), collections.Counter(typed for day, _pulse, typed in twin if day is None)
    assert order != "with noughts" or all(len(typed) == 4 for _day, _pulse, typed in twin)
    opens = 0 if middle == 200 else 182  # ...a winter is read from July to June.
    one, other = [[(float((day - opens) % 365), pulse) for day, pulse, _typed in read if day is not None] for read in (real, twin)]
    if order == "with noughts":  # ...of the four ways in which it is typed the rarest are written by few people, on every version.
        return
    assert abs(statistics.fmean([day for day, _pulse in one]) - statistics.fmean([day for day, _pulse in other])) < 5
    assert 0.93 < statistics.pstdev([day for day, _pulse in other]) / statistics.pstdev([day for day, _pulse in one]) < 1.07
    tied = [statistics.correlation([day for day, _pulse in read], [pulse for _day, pulse in read]) for read in (one, other)]
    assert abs(tied[0] - tied[1]) < 0.06, tied


def test_a_day_of_the_month_that_few_have_stays_a_day() -> None:
    """Eight of 400 patients were seen on a 31st, and one has drain 31: a number of few patients, for which another is written wherever it is a
    number and not a day. Mutant: the day is moved as a number that few people have, and patients are seen on the 42nd of a month."""
    rng = random.Random(97)
    said = _phrases(20)
    cells = [f"seen {_day_typed(rng.randrange(365), 'month first')}, {rng.choice(said)}" for _row in range(400)]
    cells += [f"drain {number} out, {said[0]}" for number in (29, 30, 31)] + [f"glucose {round(rng.gauss(140, 30))}, {rng.choice(said)}" for _row in range(597)]
    entry = _entry(cells, list(range(1_000)))
    assert inside_text._filter_holds(typing.cast("dict[str, object]", entry[inside_text.NUMBERS_OF_FEW]), "31")
    read = [_day_read(each.group(1), each.group(2), "month first") for each in (re.match(r"seen (\d+)/(\d+), ", cell) for cell in _made(cells, list(range(1_000)), entry)) if each]
    assert len(read) > 350 and sum(1 for day in read if day is None) < 3


@pytest.mark.parametrize("order", ["month first", "day first"])
def test_a_patient_does_not_leave_before_he_came(order: str) -> None:
    """`in 12/28 out 1/3`: a stay keeps its days, those over New Year too. Mutants: the second day is a day of its own, and four in ten patients
    leave before they came; the two are four numbers."""
    rng = random.Random(71)
    said = _phrases(100)
    cells = []
    for _row in range(4_000):
        start = rng.randrange(365)
        cells += [f"in {_day_typed(start, order)} out {_day_typed(start + max(1, min(25, round(rng.gammavariate(2, 3)))), order)}, {rng.choice(said)}"]
    stays = []
    for texts in (cells, _made(cells, [row // 2 for row in range(4_000)])):
        read = [[_day_read(each.group(1), each.group(2), order), _day_read(each.group(3), each.group(4), order)]
                for each in (re.fullmatch(r"in (\d+)/(\d+) out (\d+)/(\d+), [a-z ]+", cell) for cell in texts) if each]
        assert len(read) > 3_800 and sum(1 for each in read if None in each) < 0.005 * len(read)
        stays += [[(day[1] - day[0]) % 365 for day in read if day[0] is not None and day[1] is not None]]
    assert max(stays[0]) == 25 and sum(1 for each in stays[1] if not 1 <= each <= 29) < 0.01 * len(stays[1]), collections.Counter(stays[1])
    held = [[float(each) for each in read if 1 <= each <= 29] for read in stays]
    assert abs(statistics.fmean(held[0]) - statistics.fmean(held[1])) < 0.05 * statistics.fmean(held[0])
    assert 0.9 < statistics.pstdev(held[1]) / statistics.pstdev(held[0]) < 1.1


NO_DAYS = {
    "pain": lambda rng: f"pain {rng.randrange(0, 11)}/10",
    "strength": lambda rng: f"strength {rng.choice((2, 3, 4, 4, 5, 5, 5))}/5",
    "vision": lambda rng: f"vision 20/{rng.choice((20, 25, 30, 40, 50, 70, 100, 200))}",
    "pressure": lambda rng: f"BP {round(rng.gauss(128, 16))}/{round(rng.gauss(74, 9))}",
    "pressure in kPa": lambda rng: f"BP {round(rng.gauss(17, 2))}/{round(_bound(rng.gauss(9.5, 1), 7, 12))}",
    "Apgar": lambda rng: f"Apgar {rng.randrange(4, 10)}/{rng.randrange(7, 11)}",
    "tablets": lambda rng: f"takes {rng.choice(('1/2', '1/4', '1/3'))} tab",
    "births": lambda rng: (lambda all_of_them: f"gravida {all_of_them}/{rng.randrange(all_of_them + 1)}")(rng.randrange(1, 9)),
    "nodes": lambda rng: (lambda taken: f"nodes {rng.randrange(1, min(taken, 12) + 1)}/{taken}")(rng.randrange(4, 32)),
    "memory": lambda rng: f"MoCA {rng.randrange(2, 13)}/30",
    "gas": lambda rng: f"PEEP {rng.choice((5, 5, 8, 10, 12))}/{rng.choice((21, 25, 28, 30, 30))}",
    "breaths": lambda rng: f"vent {rng.randrange(8, 45)}/{rng.choice((5, 8, 10, 12))}",
}


@pytest.mark.parametrize("kind", sorted(NO_DAYS))
def test_two_numbers_are_a_day_only_where_they_can_be_nothing_else(kind: str) -> None:
    """Beside days in the same column, `seen 3/14`, the two numbers of a score, a pressure, a count are what they were: two numbers. In doubt they are. Mutants:
    the 28th of the month is not asked for, and a pain of ten is a day in October; no day need be smaller than its month, and three nodes of 17 are the 17th of March;
    any two numbers of the calendar's size are a day."""
    rng = random.Random(73)
    said = _phrases(40)
    cells = [f"{NO_DAYS[kind](rng) if row % 2 else 'seen ' + _day_typed(rng.randrange(365), 'month first')}, HR {round(rng.gauss(80, 12))}, {rng.choice(said)}" for row in range(3_000)]
    writer = inside_text._writer_of(_entry(cells, [row // 3 for row in range(3_000)]), inside_text._stream(7, "note", "text"))
    mixes = inside_text._mixes_of(writer)
    days = {said: [each.first for each in mixes[said].measures if each.order] for said in mixes}
    seen = [said for said in mixes if said.startswith(inside_text._LIT + "seen")]
    assert len(seen) > 30 and all(days[said] == [0] for said in seen)
    assert len(mixes) - len(seen) > 30 and all(days[said] == [] for said in mixes if said not in seen)


@pytest.mark.parametrize("kind", ["day {} of {}", "nodule {} x {} mm", "cyst {}x{} cm"])
def test_two_numbers_in_a_fixed_order_with_a_word_between_keep_it(kind: str) -> None:
    """The third day of five, a nodule twelve by eight: the order is as fixed as that of the two pressures. Mutants: only marks between two numbers
    are looked at, and one nodule in fifteen is wider than it is long; the day moves, for days are many, while the five stays: the sixth day of five."""
    rng = random.Random(79)
    said = _phrases(100)
    cells = []
    for _row in range(4_000):
        most = rng.choice((5, 7, 10, 14)) if kind.startswith("day") else round(_bound(rng.gauss(14, 6), 3, 45))
        less = rng.randrange(1, most + 1) if kind.startswith("day") else round(_bound(rng.gauss(0.7 * most, 0.2 * most), 1, most))
        cells += [f"{kind.format(less, most) if kind.startswith('day') else kind.format(most, less)}, HR {round(rng.gauss(80, 12))}, {rng.choice(said)}"]
    form = kind.replace("{}", r"(\d+)") + r", HR \d+, [a-z ]+"
    made = [(int(each.group(1)), int(each.group(2))) for each in (re.fullmatch(form, cell) for cell in _made(cells, [row // 4 for row in range(4_000)])) if each]
    assert len(made) > 3_700
    assert sum(1 for one, other in made if (one > other if kind.startswith("day") else one < other)) < 0.01 * len(made)
    assert not kind.startswith("day") or sum(1 for _one, other in made if other not in (5, 7, 10, 14)) < 0.02 * len(made)


GREATER_FIRST = {"nodule {} x {} mm": 0.7, "given {} of {}": 0.2, "MAP from {} to {}": 1.0}


@pytest.mark.parametrize("kind", sorted(GREATER_FIRST))
def test_an_order_that_is_not_fixed_keeps_its_share(kind: str) -> None:
    """Nodules of which three in ten are typed width first, a sixth tablet given of five, and a pressure that fell from 80 to 60. What always falls goes on
    falling. Where either order occurs its share moves towards a half, measured .70 to .63 and .20 to .23 (version 0.1.0: .69 and .20), for a note is mixed
    from three that need not have the same order: a stated limit of plan P4-D789. The tenth asked for below is what is let pass, not what is aimed at.
    Mutant: an order that most notes have is made the order of all of them."""
    rng = random.Random(89)
    said = _phrases(100)
    cells = []
    for _row in range(4_000):
        less = round(_bound(rng.gauss(14, 5), 3, 40)) if "MAP" not in kind else round(_bound(rng.gauss(64, 7), 45, 90))
        most = less + round(_bound(rng.gammavariate(3, 2), 1, 25))
        first, last = (most, less) if rng.random() < GREATER_FIRST[kind] else (less, most)
        cells += [f"{kind.format(first, last)}, HR {round(rng.gauss(80, 12))}, {rng.choice(said)}"]
    form = kind.replace("{}", r"(\d+)") + r", HR \d+, [a-z ]+"
    shares = []
    for texts in (cells, _made(cells, [row // 4 for row in range(4_000)])):
        read = [(int(each.group(1)), int(each.group(2))) for each in (re.fullmatch(form, cell) for cell in texts) if each]
        assert len(read) > 3_700
        shares += [sum(1 for first, last in read if first > last) / len(read)]
    assert abs(shares[0] - shares[1]) < (0.10 if GREATER_FIRST[kind] < 1 else 0.04), shares


def test_a_note_that_is_one_number_on_many_rows_is_drawn_from_their_scale() -> None:
    """`CA-125 257` and nothing more, on 3,000 rows: there is nothing to mix it with, and a draw from the scale of so many is what a second
    sample has. Mixed, it lay among the numbers in use, where nearly every one is somebody's: half of such notes were not written at all.
    Mutant: they are mixed as the others are."""
    rng = random.Random(83)
    phrases = _phrases(100)
    alone = [f"CA-125 {max(4, round(rng.lognormvariate(6.2, 1.0)))}" for _row in range(3_000)]
    beside = [f"K {_bound(rng.gauss(4.1, 0.5), 2.5, 7):.1f}, {rng.choice(phrases)}" for _row in range(3_000)]
    who = [row // 5 for row in range(3_000)]
    for cells, mixed in ((alone, False), (beside, True)):
        templates = typing.cast("dict[str, dict[str, object]]", _entry(cells, who)["templates"])
        assert len(templates) == (100 if mixed else 1) and all((inside_text.MIXED in templates[said]) == mixed for said in templates)
    assert sum(1 for cell in _made(alone, who) if re.fullmatch(r"CA-125 \d+", cell)) > 0.9 * 3_000


def test_a_depth_keeps_its_tie_to_the_stage_beside_it() -> None:
    """Four stages are no scale that a number moves on: a stage stays its row's, and the depth lies about what that stage has. Each stage is as
    frequent as it was, though four in ten of the notes that chance makes are real ones or written already. Mutants: the depth lies about what
    all have, and three fifths of the tie are left; a note refused is drawn anew, and the first stage, whose notes are the most alike, is
    written a tenth less often."""
    cells, who = _notes("stage", 400, 10, 100)
    real, twin = _read("stage", cells), _read("stage", _made(cells, who))
    assert len(twin) > 0.9 * len(real)
    shares = [[sum(1 for each in _column(read, 0) if each == stage) / len(read) for stage in range(1, 5)] for read in (real, twin)]
    assert max(abs(one - other) for one, other in zip(*shares)) < 0.03, shares
    tied = [statistics.correlation(_column(read, 0), _column(read, 1)) for read in (real, twin)]
    assert tied[0] > 0.7 and abs(tied[0] - tied[1]) < 0.05, tied


@pytest.mark.parametrize("order", ["the larger first", "either"])
def test_a_lower_pressure_is_never_the_higher(order: str) -> None:
    """A blood pressure whose two halves lie near each other, and the two pressures of a blood gas, of which now the one and now the other is the
    larger. Mutants: two numbers with a mark between them are taken as they come, and one in ten lower pressures is the higher; they stand as in
    the row that the note lies about, and one in ten of the first gases is far too high."""
    rng = random.Random(3)
    said = _phrases(100)
    cells = []
    for _row in range(4_000):
        second = round(rng.gauss(76, 11)) if order == "the larger first" else round(_bound(rng.gauss(25, 4), 8, 45))
        first = second + round(_bound(rng.gauss(9, 8), 1, 60)) if order == "the larger first" else round(_bound(rng.gauss(33, 6), 15, 70))
        cells += [f"{'BP' if order == 'the larger first' else 'gas'} {first}/{second}, {rng.choice(said)}"]
    real, twin = [[(int(each.group(1)), int(each.group(2))) for each in (re.fullmatch(r"(?:BP|gas) (\d+)/(\d+), [a-z ]+", cell) for cell in texts) if each]
                  for texts in (cells, _made(cells, list(range(4_000))))]
    assert len(twin) > 3_700
    fewer = [sum(1 for first, second in read if first < second) / len(read) for read in (real, twin)]
    assert fewer[1] == 0 if order == "the larger first" else 0.1 < fewer[0] < 0.2 and abs(fewer[0] - fewer[1]) < 0.03, fewer
    for each in (0, 1):
        one, other = [[float(pair[each]) for pair in read] for read in (real, twin)]
        assert abs(statistics.fmean(one) - statistics.fmean(other)) < 0.02 * statistics.fmean(one)
        assert 0.93 < statistics.pstdev(other) / statistics.pstdev(one) < 1.07, (each, statistics.pstdev(one), statistics.pstdev(other))


def test_numbers_are_typed_as_they_were() -> None:
    """Units given in twos and volumes in fifties, one in ten to the last figure. Mutant: a number that few rows have moves to where it falls."""
    rng = random.Random(5)
    said = _phrases(150)
    cells = []
    for _row in range(4_000):
        units, lost = rng.lognormvariate(3.6, 0.5), rng.lognormvariate(6, 0.6)
        near = rng.random() < 0.1
        cells += [f"insulin {max(1, round(units) if near else 2 * round(units / 2))} units, urine {max(10, round(lost) if near else 50 * round(lost / 50))} ml, {rng.choice(said)}"]
    real, made = [[(int(each.group(1)), int(each.group(2))) for each in (re.match(r"insulin (\d+) units, urine (\d+) ml, ", cell) for cell in texts) if each]
                  for texts in (cells, _made(cells, list(range(4_000))))]
    assert len(made) > 3_800
    for at, step in ((0, 2), (1, 50)):
        even = [sum(1 for each in read if each[at] % step == 0) / len(read) for read in (real, made)]
        assert abs(even[0] - even[1]) < 0.03, (step, even)


def test_an_amount_far_above_the_others_does_not_leave_the_scale() -> None:
    """A BNP goes from ten to forty thousand. A number of five figures is learned with another first figure than the real ones have, for it may be
    a record's, and 12,345 came out as 92,345: a few such notes in a thousand made the spread three times what it is and took half of the tie.
    Mutant: they stand on the scale as they were learned."""
    rng = random.Random(53)
    said = _phrases(150)
    cells = []
    for _row in range(4_000):
        first = rng.gauss(0, 1)
        cells += [f"Cr {_bound(math.exp(0.05 + 0.38 * first), 0.3, 9):.2f}, BNP {round(_bound(math.exp(5.6 + 1.3 * (0.6 * first + 0.8 * rng.gauss(0, 1))), 10, 40_000))}, {rng.choice(said)}"]
    real, twin = [[(float(each.group(1)), float(each.group(2))) for each in (re.match(r"Cr (\d\.\d\d), BNP (\d+), ", cell) for cell in texts) if each]
                  for texts in (cells, _made(cells, list(range(4_000))))]
    assert len(twin) > 3_800 and max(high for _low, high in real) > 10_000
    assert min(high for _low, high in real) <= min(high for _low, high in twin) and max(high for _low, high in twin) <= max(high for _low, high in real)
    spread = [statistics.pstdev([high for _low, high in read]) for read in (real, twin)]
    assert 0.7 < spread[1] / spread[0] < 1.3, spread
    tied = [statistics.correlation([low for low, _high in read], [high for _low, high in read]) for read in (real, twin)]
    assert abs(tied[0] - tied[1]) < 0.1, tied


def test_a_newborn_does_not_weigh_what_an_adult_does() -> None:
    """The weights and lengths of newborns and of adults are said with the same words, each in wordings of its own. Mutant: every wording is read
    from the scale of all, and adults of three kilograms are written, or newborns of two metres."""
    birth, first = _notes("birth", 80, 10, 40)
    adult, second = _notes("adult", 320, 10, 160)
    cells = [f"{cell} at birth" for cell in birth] + adult
    who = first + [80 + person for person in second]
    made = _made(cells, who)
    for texts in (cells, made):
        assert all((int(cell.split(" length ")[1].split(" ")[0]) < 80) == cell.endswith(" at birth") for cell in texts if " length " in cell)
    for at_birth in (True, False):
        real, twin = [_read("birth", [cell.replace(" at birth", "") for cell in texts if cell.endswith(" at birth") == at_birth]) for texts in (cells, made)]
        assert len(twin) > 0.75 * len(real)
        for at in (0, 1):
            assert 0.9 < statistics.pstdev(_column(twin, at)) / statistics.pstdev(_column(real, at)) < 1.12, (at_birth, at)
        tied = [statistics.correlation(_column(read, 0), _column(read, 1)) for read in (real, twin)]
        assert abs(tied[0] - tied[1]) < 0.12, (at_birth, tied)


TABLETS = {"metformin": (500, 850, 1000), "furosemide": (20, 40, 80), "prednisone": (5, 10, 30), "amoxicillin": (250, 500, 875), "sertraline": (25, 50, 100, 150)}


def test_the_tablets_of_a_medicine_are_not_another_s() -> None:
    """The medicine stands at the end of the note, so that all say the same of the number: it takes a value of its own wording, as often as there.
    Mutant: it is read from the scale of all (`WHOLE_FEW` is 0), and metformin comes in tablets of 875 mg."""
    rng = random.Random(43)
    said = _phrases(20)
    cells = []
    for _row in range(4_000):
        name = rng.choice(sorted(TABLETS))
        cells += [f"takes {rng.choices(TABLETS[name], (5, 3, 2, 1)[:len(TABLETS[name])])[0]} mg, day {rng.randrange(1, 400)} of it, {rng.choice(said)} {name}"]
    made = [each for each in (re.fullmatch(r"takes (\d+) mg, day \d+ of it, [a-z ]+ ([a-z]+)", cell) for cell in _made(cells, list(range(4_000)))) if each]
    assert len(made) > 3_600
    assert [each.group(0) for each in made if int(each.group(1)) not in TABLETS[each.group(2)]] == []
    often = [sum(1 for each in read if each.group(2) == "metformin" and each.group(1) == "500") / sum(1 for each in read if each.group(2) == "metformin")
             for read in ([typing.cast("re.Match[str]", re.fullmatch(r"takes (\d+) mg, day \d+ of it, [a-z ]+ ([a-z]+)", cell)) for cell in cells], made)]
    assert abs(often[0] - often[1]) < 0.06, often


def test_notes_that_chance_repeats_do_not_push_the_others_apart() -> None:
    """Two numbers of fifteen values each in wordings of sixty rows: a second sample of the same patients has one in four of its notes in common
    with the first, and those are the most common ones. None may come again: each moves a little. Mutant: such a note is drawn anew, and the
    made-up ones lie farther out, where fewer real ones are."""
    rng = random.Random(41)
    said = _phrases(100)
    cells = [f"SpO2 {round(_bound(rng.gauss(94, 2.4), 80, 100))}, RR {round(_bound(rng.gauss(17, 3.2), 6, 40))}, {rng.choice(said)}" for _row in range(6_000)]
    who = [row // 3 for row in range(6_000)]
    made = _made(cells, who)
    few = _of_few(cells, who)
    assert sum(1 for cell in made if cell in few) < 0.01 * len(made)
    for word in ("SpO2 ", "RR "):
        spread = [statistics.pstdev([int(cell.split(word)[1].split(",")[0]) for cell in texts if word in cell]) for texts in (cells, made)]
        assert 0.95 < spread[1] / spread[0] < 1.18, (word, spread)


def test_a_size_that_few_take_keeps_its_tie() -> None:
    """Ten rates of an infusion, the weakest and the strongest on a few dozen rows of 5,000, and a pulse that goes with them. A middle of so few is
    none, for one or two patients may make it: the rows of the nearest rates are taken with them. Mutant: such a rate lies about what
    all have, and a fifth of the tie is lost, that of its ends."""
    rng = random.Random(59)
    said = _phrases(40)
    cells = []
    for _row in range(5_000):
        first = rng.gauss(0, 1)
        cells += [f"infusion {5 * round(_bound(5 + 1.6 * first, 1, 10))} units and HR {round(80 + 12 * (0.62 * first + 0.78 * rng.gauss(0, 1)))}, {rng.choice(said)}"]
    real, twin = [[(float(each.group(1)), float(each.group(2))) for each in (re.match(r"infusion (\d+) units and HR (\d+), ", cell) for cell in texts) if each]
                  for texts in (cells, _made(cells, [row // 5 for row in range(5_000)]))]
    assert len(twin) > 4_800 and min(collections.Counter(size for size, _pulse in real).values()) < 100
    tied = [statistics.correlation([size for size, _pulse in read], [pulse for _size, pulse in read]) for read in (real, twin)]
    assert tied[0] > 0.55 and abs(tied[0] - tied[1]) < 0.07, tied


@pytest.mark.parametrize("kind", ["births", "scores"])
def test_a_note_with_small_numbers_alone_is_no_patient_s_either(kind: str) -> None:
    """Births, or a pain and a nausea from 0 to 10: such a number does not move, for between two of them there may be none. So the note takes all its
    numbers from a row of another wording, one whose numbers lie as its own do. No pregnancy is missing among the births, the two scores keep
    their tie, and much of the tie to the words is kept. Mutants: the wording takes a row of its own (nine in ten notes were one patient's
    whole one, where chance makes four to seven); each number is taken from another row, and a woman has more children than she had pregnancies."""
    rng = random.Random(61)
    said = _phrases(400)
    worse = {phrase: rng.gauss(0, 1) for phrase in said}
    cells = []
    for _row in range(10_000):
        phrase = rng.choice(said)
        first = round(_bound(4 + 1.2 * worse[phrase] + 1.6 * rng.gauss(0, 1), 1, 10))
        second = round(_bound(0.7 * first + (rng.gauss(0, 1.2) if kind == "scores" else -abs(rng.gauss(0, 1.2))), 0, 10 if kind == "scores" else first))
        cells += [f"{phrase}, {f'G{first}P{second}' if kind == 'births' else f'pain {first} and nausea {second}'}"]
    who = [row // 5 for row in range(10_000)]
    read = [[(each.group(1), int(each.group(2)), int(each.group(3))) for each in (re.fullmatch(r"([a-z ]+), (?:G|pain )(\d+)(?:P| and nausea )(\d+)", cell) for cell in texts) if each]
            for texts in (cells, _made(cells, who))]
    real, twin = read
    assert len(twin) > 0.95 * len(real)
    held = _of_few(cells, who)
    small = {(each.group(1), int(each.group(2)), int(each.group(3))) for each in (re.fullmatch(r"([a-z ]+), (?:G|pain )(\d+)(?:P| and nausea )(\d+)", cell) for cell in held) if each}
    pairs = [(first, second) for _phrase, first, second in real]
    rng.shuffle(pairs)
    chance = sum(1 for (phrase, _first, _second), pair in zip(real, pairs) if (phrase, *pair) in small) / len(real)
    met = sum(1 for each in twin if each in small) / len(twin)
    assert met < chance + 0.1, (met, chance)
    assert sum(1 for _phrase, first, second in twin if kind == "births" and second > first) < 0.005 * len(twin)
    for one, other, least in ((1, 2, 0.93), (0, 1, 0.7)):
        tied = [statistics.correlation([worse[row[0]] if one == 0 else float(row[1]) for row in each], [float(row[other]) for row in each]) for each in read]
        assert least * tied[0] < tied[1] < tied[0] + 0.04, (one, tied)


SCALES = {
    "grade": lambda rng: f"grade {rng.randrange(1, 5)}",
    "stage": lambda rng: f"stage {rng.randrange(1, 5)}",
    "births": lambda rng: f"G{rng.randrange(1, 7)}P{rng.randrange(0, 6)}",
    "tablets": lambda rng: f"metformin {rng.choice((500, 850, 1000))} mg",
    "sizes": lambda rng: f"levothyroxine {rng.choice((25, 50, 75, 88, 100, 112, 125, 150) * 30 + (137,))} mcg",
    "score": lambda rng: f"NYHA {rng.randrange(1, 5)}, pain {rng.randrange(0, 11)}",
    "year": lambda rng: f"knee replaced in {rng.randrange(1994, 2024)}",
    "clock": lambda rng: f"seen at {rng.randrange(7, 19)}:{5 * rng.randrange(12):02d}",
    "ratio": lambda rng: f"titre 1:{10 * 2 ** rng.randrange(7)}",
}


@pytest.mark.parametrize("kind", sorted(SCALES))
def test_no_note_says_a_stage_a_year_or_a_tablet_that_does_not_exist(kind: str) -> None:
    """Mutant: a number of any count of values is mixed (`WHOLE_SCALE` is 1), and a tablet that few take, 137 between 125 and 150, becomes one
    that nobody makes."""
    rng = random.Random(11)
    said = _phrases(200)
    cells = [f"{rng.choice(said)}, {SCALES[kind](rng)}" for _ in range(4_000)]
    who = list(range(4_000))
    known = {cell.split(", ", 1)[1] for cell in cells}
    form = {re.sub(r"\d+", "#", each) for each in known}
    made = [each for each in (cell.split(", ", 1)[1] for cell in _made(cells, who) if ", " in cell) if re.sub(r"\d+", "#", each) in form]
    assert len(made) > 3_000
    assert [each for each in made if each not in known] == []


def test_a_chart_number_is_drawn_alone() -> None:
    """A number that points to a person is no part of the mix: none is one, and none stands beside one. Mutant: the numbers of a chain, as a
    telephone number is, are mixed with the others."""
    rng = random.Random(29)
    said = _phrases(100)
    cells, who = [], []
    for person in range(400):
        chart = rng.randrange(10_000, 100_000)
        for _row in range(10):
            cells += [f"chart {chart}, glucose {round(rng.gauss(130, 30))}, {rng.choice(said)}"]
            who += [person]
    made = [found for found in (re.fullmatch(r"chart (\d+), glucose \d+, [a-z ]+", cell) for cell in _made(cells, who)) if found]
    assert len(made) > 3_000 and len({each.group(1) for each in made}) > 1_000
    charts = sorted({int(cell.split()[1][:-1]) for cell in cells})
    assert [each.group(0) for each in made if int(each.group(1)) in charts] == []
    # ...as near to a real one as numbers taken anywhere among ninety thousand are.
    near = sum(1 for each in made if min(abs(int(each.group(1)) - chart) for chart in charts) <= 2) / len(made)
    assert near < 0.05, near
    writer = inside_text._writer_of(_entry([re.sub(r"chart (\d\d)(\d\d\d),", r"kit \1-\2,", cell) for cell in cells], who), inside_text._stream(7, "note", "text"))
    mixes = inside_text._mixes_of(writer)
    assert len(mixes) > 50 and all(writer.loose[key] == {0, 1} and [measure.first for measure in mixes[key].measures] == [2] for key in mixes)


def test_six_numbers_of_one_note_are_nobody_s_in_a_wording_of_any_size() -> None:
    """A line of vital signs that a thousand rows share the words of: with six numbers each a little off, three in four notes were still one real
    note's, where a second sample has one in three. Mutant: only a wording of few rows is marked."""
    cells, who = _notes("signs", 300, 10, 3)
    entry = _entry(cells, who)
    real = _read("signs", cells)

    def near(texts: "list[str]") -> float:
        read = _read("signs", texts)
        return sum(1 for phrase, numbers in read if any(phrase == other and all(abs(one - each) <= 2 for one, each in zip(numbers, row)) for other, row in real)) / len(read)

    chance = near(_notes("signs", 300, 10, 3, seed=2)[0])
    assert near(_made(cells, who, entry)) <= 1.35 * chance + 0.02
    assert near(_made(cells, who, _as_before(entry))) > 1.6 * chance


def test_in_a_column_of_notes_nearly_all_different_none_is_a_patient_s() -> None:
    """The last check refuses a twin for one real note there. Mutant: the column's filter of whole notes is not kept."""
    cells, who = _notes("week", 4_000, 1, 235)
    entry = _entry(cells, who)
    assert inside_text.WHOLE_REMARKS in entry
    few = _of_few(cells, who)
    assert [cell for cell in _made(cells, who, entry) if cell in few] == []


def test_notes_beside_a_shared_phrase_are_read_as_the_last_check_reads_them() -> None:
    """Half of the rows say `routine follow up`, and nearly each of the others what one patient alone says: the check takes each of those for that
    patient's own, and one real one refuses the twin. Mutant: the different cells are counted, of all rows."""
    rng = random.Random(23)
    cells: "list[str]" = []
    who: "list[int]" = []
    for person in range(1_000):
        minute = min(1_130, max(425, round(rng.gauss(760, 150))))
        cells += [f"incision {_clock(minute)}, HR {round(rng.gauss(80, 12))}, {rng.choice(LAST)}" if person % 2 else "routine follow up" for _row in range(10)]
        who += [person] * 10
    entry = _entry(cells, who, inside_text.MODE_TAIL, ["routine follow up"])
    assert inside_text.WHOLE_REMARKS in entry
    few = _of_few(cells, who)
    notes = [cell for cell in _made(cells, who, entry) if cell.startswith("incision ")]
    assert len(notes) > 4_900 and [cell for cell in notes if cell in few] == []
    assert all(int(cell[9:11]) < 24 and int(cell[11:13]) < 60 for cell in notes)


def _checked(cells: "list[str]") -> "list[int]":
    """What the last check compares of each cell in a column nearly each of whose rows is one patient's own."""
    return twin_checks._read_cells(twin_checks.ColumnPlan("note", twin_checks.KIND_IDENTIFIER), cells, False).digests


@pytest.mark.parametrize("beside", ["", ", RR {}"])
def test_no_note_is_a_patient_s_to_the_last_check(beside: str) -> None:
    """The last check compares such notes without their marks: to it a made-up `seen 11/6, walks well` is the note of the patient who was seen on 1/16 and
    walks well, and one refuses the twin. None is made, with one number beside the day or with none. Mutant: a note is held, or asked for, as it is typed."""
    rng = random.Random(83)
    said = _phrases(40 if beside else 200)
    cells = [f"seen {_day_typed(rng.randrange(365), 'month first')}{beside.format(rng.randrange(12, 21))}, {rng.choice(said)}" for _row in range(6_000)]
    made = _made(cells, list(range(6_000)))
    assert sum(1 for cell in made if cell.startswith("seen ")) > 5_900
    theirs = set(_checked(cells))
    assert [cell for cell, read in zip(made, _checked(made)) if read in theirs] == []


def _typed_again(note: str, rng: random.Random) -> str:
    """The note with one thing typed otherwise: a mark, a blank, a nought, a capital, a figure, a letter or a word."""
    way = rng.choice(("moved", "moved", "other mark", "no mark", "blank", "nought", "capital", "figure", "letter", "words"))
    between = [each.start() for each in re.finditer(r"(?<=[0-9])[/.:-](?=[0-9])", note)]
    if way in ("moved", "other mark", "no mark") and between:
        at = rng.choice(between)
        if way == "moved":
            to = rng.choice([place for place in (at - 1, at + 1) if 0 < place < len(note) - 1])
            rest = note[:at] + note[at + 1:]
            return rest[:to] + note[at] + rest[to:]
        return note[:at] + (rng.choice("/.:- ") if way == "other mark" else "") + note[at + 1:]
    figures = [each.start() for each in re.finditer(r"[0-9]+", note)]
    if way == "nought":
        at = rng.choice(figures)
        return note[:at] + "0" + note[at:]
    if way == "figure":
        at = rng.choice(figures)
        return note[:at] + rng.choice("123456789") + note[at + 1:]
    if way == "capital":
        return rng.choice((note.upper(), note.title(), f"  {note} "))
    if way == "letter":
        at = rng.choice([place for place in range(len(note)) if note[place].isalpha()])
        return note[:at] + rng.choice("aeiou") + note[at + 1:]
    if way == "words":
        words = note.split(" ")
        at = rng.randrange(len(words) - 1)
        return " ".join([*words[:at], words[at + 1], words[at], *words[at + 2:]])
    return note.replace(", ", rng.choice((",", "; ", ",  ", " - ")), 1)


def test_the_filter_and_the_last_check_judge_a_note_alike() -> None:
    """Of 4,000 notes, each beside one of a patient's with one thing typed otherwise, the writer refuses those that the last check would take for a
    patient's, and no other: marks moved (`1/16`, `11/6`; `1.16`, `11.6`), marks changed or left out, blanks, noughts, capitals; another figure, letter or
    order of the words is another note to both. Notes of one number, of two, of three, and of more than 200 characters. Mutants: the notes of either filter
    are held, or a made-up one is asked for, as it is typed; so are the long ones."""
    rng = random.Random(89)
    said, long = _phrases(8), "came back with his wife, says that he eats and drinks and has had no more of it since he was seen here, wants to go home and to be left alone, will call if he must, and asks for a chair by the window"
    kinds: "tuple[typing.Callable[[], str], ...]" = (
        lambda: f"K {rng.randrange(100, 9_999) / 100:.2f}", lambda: f"seen {_day_typed(rng.randrange(365), 'month first')}, HR {rng.randrange(50, 120)}",
        lambda: f"BP {rng.randrange(90, 180)}/{rng.randrange(50, 90)}", lambda: f"in {_clock(rng.randrange(420, 900), ':')} out {_clock(rng.randrange(900, 1_300), ':')}",
        lambda: f"CK {rng.randrange(20, 9_000)}, ratio 1:{rng.randrange(2, 99)}", lambda: f"HR {rng.randrange(50, 80)}-{rng.randrange(80, 120)}, K {rng.randrange(20, 70) / 10}, {long}",
    )
    cells = [f"{kinds[row % len(kinds)]()}, {rng.choice(said)}" for row in range(6_000)]
    assert sum(1 for cell in cells if len(cell) > inside_text.FRESH_CAP) == 1_000
    who = list(range(6_000))
    theirs = set(_checked(cells))
    writer = inside_text._writer_of(_entry(cells, who), inside_text._stream(7, "note", "text"))
    pairs = [_typed_again(rng.choice(cells), rng) for _pair in range(4_000)]
    refused = [inside_text._whole_remark(writer, other) or inside_text._whole_again(writer, other) for other in pairs]
    known = [read in theirs for read in _checked(pairs)]
    assert 1_500 < sum(known) < 3_500
    assert [(other, said) for other, said, seen in zip(pairs, refused, known) if said != seen] == []


def test_a_list_nearly_every_row_has_alone_is_nobody_s() -> None:
    """Items that many patients have, one by one, and together nobody but the one: the column is written as lists, and the last check refuses a
    twin for one real one there too. Mutant: only the notes of a kept wording are held in the filter."""
    rng = random.Random(47)
    one, two = _phrases(36, 8), _phrases(36, 9)
    cells = [f"HR {round(rng.gauss(80, 12))};{rng.choice(one)};{rng.choice(two)}" for _row in range(4_000)]
    who = [row // 4 for row in range(4_000)]
    entry = _entry(cells, who, inside_text.MODE_TAIL)
    assert "list" in entry and inside_text.WHOLE_REMARKS in entry
    few = _of_few(cells, who)
    assert sum(1 for cell in _made(cells, who, _as_before(entry)) if cell in few) > 5
    made = _made(cells, who, entry)
    assert len(set(made)) > 0.95 * len(set(cells)) and [cell for cell in made if cell in few] == []
    spread = [statistics.pstdev([int(cell.split("HR ")[1].split(";")[0]) for cell in texts if "HR " in cell]) for texts in (cells, made)]
    assert 0.93 < spread[1] / spread[0] < 1.07, spread


@pytest.mark.parametrize("short", ["HR {a}", "propofol {a} mg", "BP {b}/{c}"])
def test_a_short_remark_that_many_people_write_is_left_as_it_was(short: str) -> None:
    """Nearly every row says what many say; the few others are the ends of the scale. Mutant: every wording is marked."""
    rng = random.Random(17)
    cells = [short.format(a=round(rng.gauss(120, 17)), b=10 * round(rng.gauss(13, 1.6)), c=10 * round(rng.gauss(7.5, 0.8))) for _ in range(4_000)]
    entry = _entry(cells, list(range(4_000)))
    assert inside_text.WHOLE_REMARKS not in entry and _as_before(entry) == entry


def test_a_note_one_patient_has_on_all_rows_is_one_patient_s() -> None:
    """Mutant: rows are counted for people, and a note on twelve rows counts as twelve patients'."""
    once, _who = _notes("week", 500, 1, 25)
    cells = [cell for cell in once for _row in range(12)]
    who = [person for person in range(500) for _row in range(12)]
    entry = _entry(cells, who)
    templates = typing.cast("dict[str, dict[str, object]]", entry["templates"])
    assert len(templates) > 15 and all(inside_text.MIXED in templates[said] for said in templates)


def test_a_record_of_before_writes_as_it_did() -> None:
    """A record of an earlier version marks no wording. Mutant: the mark is taken for granted."""
    cells, who = _notes("week", 400, 10, 235)
    made = _made(cells, who, _as_before(_entry(cells, who)))
    few = _of_few(cells, who)
    assert sum(1 for cell in made if cell in few) > 0.2 * len(made)


# -- the shipped commands ----------------------------------------------------------------------------------------------------------


def _answered(questions: pathlib.Path) -> int:
    """Each open question of the file answered: a note names nobody, a number is a measurement; how many were open."""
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


def test_a_table_of_short_notes_gets_a_twin_that_passes_the_check(tmp_path: pathlib.Path) -> None:
    """The whole road on 1,000 patients of twenty rows with a note of a glucose and a week on each: describe, answer, make the twin, check it. No
    made-up note is a patient's whole one, and the glucose keeps its mean, its spread and its link with the week. Before, one in two was, and the
    check refused every such twin. Mutant: the entry without the filter of whole notes."""
    cells, who = _notes("week", 1_000, 20, 200)
    draw = random.Random(31)
    table, out = tmp_path / "visits.csv", tmp_path / "out"
    out.mkdir()
    with table.open("w", encoding="utf-8", newline="") as file:
        csv.writer(file, lineterminator="\n").writerows([["patient_id", "visit", "score", "remark"], *(
            [f"P{100000 + 7 * person}", row % 20 + 1, round(draw.gauss(50, 12), 1), cells[row]] for row, person in enumerate(who))])
    questions, twin = out / "visits-questions.json", out / "visits-twin.csv"
    places = inside.Places(tmp_path / "installation" / "synthtwin" / "inside", (), (), installation.system_name(), ())
    said = io.StringIO()
    with pytest.MonkeyPatch.context() as patch, contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
        patch.setattr(cli, "_INSIDE_RECORD_SHIPPED", True)
        patch.setattr(inside, "default_places", lambda: places)
        call = [str(table), "--out-dir", str(out), "--person", "patient_id"]
        described, ended = cli.main(["profile", *call, "--replace"]), -1
        for turn in range(8):
            if not _answered(questions) and turn and twin.exists():
                break
            ended = cli.main(["twin", *call, "--replace", "--replace-description", "--seed", "7", *(["--answers", str(questions)] if questions.exists() else [])])
        checked = cli.main(["check", *call])
    assert described == 0 and ended in (0, 3) and checked == 0, (described, ended, checked, said.getvalue()[-3000:])
    made = [line["remark"] for line in csv.DictReader(io.StringIO(twin.read_text(encoding="utf-8")))]
    few = _of_few(cells, who)
    assert len(set(made)) > 0.8 * len(set(cells)) and [cell for cell in made if cell in few] == []
    real, false = _read("week", cells), _read("week", made)
    assert len(false) > 0.95 * len(real)
    assert abs(statistics.fmean(_column(false, 0)) - statistics.fmean(_column(real, 0))) < 0.02 * 130
    assert 0.95 < statistics.pstdev(_column(false, 0)) / statistics.pstdev(_column(real, 0)) < 1.05
    assert abs(statistics.correlation(_column(false, 0), _column(false, 1)) - statistics.correlation(_column(real, 0), _column(real, 1))) < 0.05
