"""What few patients' texts a twin may never write, counted column by column (plan P4-D625).

A rare NAME may stand in a twin: a medicine or a diagnosis that four patients
have points at nobody. A TEXT that could describe one person may not. The two
look alike to a program that reads how rare a cell is, and a trial that kept
rare names "as they stand" was found to copy typed notes, full dates and all.
So this counts, in a twin and against its real table, the four things of
fewer than 11 patients that make a text point at a person:

* `days`: a day, unless it stands in another column of the same twin row (it
  is then the row's own);
* `numbers`: seven figures or more in a run, or five in typed text (days left
  out);
* `contacts`: an e-mail or web address, or a telephone number;
* `words`: only in typed text: a word without figures that some real rows
  hold and fewer than 11 patients hold, as a person's name is.

HOW A DAY, A NUMBER OR A CONTACT IS FOUND. A twin's text that is a whole real
text of fewer than 11 patients, spaces, capitals and punctuation left out,
counts with all it holds, where the sentence around its days, numbers and
contacts is of so few patients too. In every other text each of them is
compared BY ITSELF, whatever stands around it: a record number copied into
another sentence, or one that now ends in a point, is the same record number.

CHANCE. A made-up day or telephone number meets a real one now and then. A
twin that makes its texts up writes the numbers BESIDE a real one as often as
the real one itself, so the chance of each real one is read there: the share
the twin writes of what stands around it and is not few patients' own (around
a number, 10 to 10,000 to each side, in the steps it may have been given in;
around a day, those whole weeks or whole months away). What the twin holds
counts where so much would come by chance less than once in `ONCE_IN` times,
asked twice: of all it writes, and of what it writes ten times as often as the
rest. A twin that makes its texts up stays at nought; a record number copied
into every row does not. Where every day of the period stands in some
patient's text, or most patients share their numbers of one kind with others,
as amounts and codes are shared, one of them by itself tells nobody anything,
and only the whole text counts.

TYPED TEXT is a column where 1 in 100 of the filled real rows holds a day or a
clock time, or 1 in 20 of its texts of fewer than 11 patients is longer than
120 characters: read on thirteen public tables of hospital data, typed columns
reach 22 to 53 in 100 on one of the two and columns of names at most 1.5.

Counts only: nothing here returns or prints a cell of either table.
"""

from __future__ import annotations

import bisect
import collections
import csv
import datetime
import io
import itertools
import math
import re
from collections.abc import Iterable

FEW = 11
ONCE_IN = 1000
AROUND = (10, 100, 1000, 10000)  # how many numbers to each side of one stand beside it
STEPS = (1, 5, 10, 15, 25, 30, 50, 60, 75, 100, 125, 150, 250, 300, 500, 600, 750, 1000, 2500, 5000, 10000)  # ...in the steps amounts are given in
WEEKS, MONTHS = 13, 12  # how far the days beside one stand, whole weeks and whole months away
_MONTHS = {name: place + 1 for place, name in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split())}
_SLASHED = re.compile(r"(?<![\d.])(\d{1,2})([/.-])(\d{1,2})\2(\d{4}|\d{2})(?![\d.]*\d)")
_ISO = re.compile(r"(?<!\d)(\d{4})-(\d{1,2})-(\d{1,2})(?!\d)")
_NAMED = re.compile(r"(?<![a-z])(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(\d{4})")
_CLOCK = re.compile(r"(?<!\d)\d{1,2}:\d{2}(?!\d)")
_CONTACT = re.compile(r"@|www\.|https?:|\(\d{3}\)\s*\d{3}|(?<!\d)\d{3}-\d{3}-\d{4}(?!\d)")
_COMPACT = re.compile(r"(?<!\d)((?:19|20)\d\d)(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])(?:\d{4}|\d{6})?(?!\d)")
_TELEPHONE = re.compile(r"(?<!\d)(?:\((\d{3})\)[ .-]{0,2}|(\d{3})[ .-])(\d{3})[ .-]?(\d{4})(?!\d)")
_LONG, _LONGER = re.compile(r"\d{5,}"), re.compile(r"\d{7,}")  # in typed text, and in every other
_ADDRESS = re.compile(r"[\w.+-]+@[\w.-]*\w|(?:https?://|www\.)\S*\w")
_FIGURES_ALONE = re.compile(r"[\s\d.,:/+tz%<>=-]*\Z")
_WORD = re.compile(r"[a-z][a-z'’-]*[a-z]")
WAYS = ("days", "numbers", "contacts", "words")


def _plain(cell: str) -> str:
    return " ".join(cell.split()).lower()


def _days(text: str) -> "list[set[tuple[int, int, int]]]":
    """Every day a text holds: its year in the century, month and day, a day written in figures in both orders."""
    found: "list[set[tuple[int, int, int]]]" = []
    for one, _mark, other, year in _SLASHED.findall(text):
        a, b, y = int(one), int(other), int(year) % 100
        if 1 <= min(a, b) <= 12 and max(a, b) <= 31:
            found.append({(y, a, b), (y, b, a)})
    found += [{(int(year) % 100, int(month), int(day))} for year, month, day in _ISO.findall(text)]
    found += [{(int(year) % 100, _MONTHS[month], int(day))} for month, day, year in _NAMED.findall(text)]
    return found


def _without_days(text: str) -> str:
    return _ISO.sub(" ", _SLASHED.sub(" ", text))


def _words(text: str) -> "set[str]":
    return set(_WORD.findall(_without_days(text)))


def _said_alone(text: str) -> str:
    """A text's words and figures in their order: punctuation, as spaces and capitals, does not make another text of it."""
    return " ".join(re.findall(r"\w+", text))


# -- each day, number and contact by itself --------------------------------------------------


def _every_day(text: str) -> "list[frozenset[tuple[int, int, int]]]":
    """`_days`, and the days written as eight figures in a run (a clock time after them or none)."""
    compact = [{(int(year) % 100, int(month), int(day))} for year, month, day in _COMPACT.findall(_without_days(text))]
    return [frozenset(day) for day in _days(text) + compact]


def _figures(text: str, typed: bool) -> "tuple[set[int], set[int]]":
    """The numbers of a text by themselves (seven figures or more, five in typed text), and its telephone numbers."""
    rest = _COMPACT.sub(" ", _without_days(text))
    telephones = {int("".join(one)) for one in _TELEPHONE.findall(rest)}
    return {int(run) for run in (_LONG if typed else _LONGER).findall(_TELEPHONE.sub(" ", rest))}, telephones


def _around(text: str, typed: bool) -> str:
    """The sentence around a text's days, numbers and contacts, a mark in the place of each."""
    for form in (_ADDRESS, _SLASHED, _ISO, _NAMED, _COMPACT, _TELEPHONE, _LONG if typed else _LONGER):
        text = form.sub(" _ ", text)
    return _said_alone(text)


def _moved(day: "tuple[int, int, int]", weeks: int = 0, months: int = 0) -> "tuple[int, int, int] | None":
    """The day so many weeks or months away, or None where that month has no such day."""
    years, month = divmod(12 * day[0] + day[1] - 1 + months, 12)
    try:
        moved = datetime.date(2000 + years, month + 1, day[2]) + datetime.timedelta(weeks=weeks)
    except ValueError:
        return None
    return moved.year % 100, moved.month, moved.day


def _kind(number: int) -> "tuple[int, bool]":
    """How many figures a number has, and whether it is a round one: a record number and an amount in one column are two kinds."""
    return len(str(number)), number % 5 == 0


class Pieces:
    """The days, numbers and contacts of one column's real texts, each by itself: which of them fewer than 11 patients' texts hold."""

    def __init__(self, texts: "Iterable[tuple[str, set[str]]]", typed: bool) -> None:
        holders: "dict[object, set[str]]" = {}
        days: "set[frozenset[tuple[int, int, int]]]" = set()
        for said, people in texts:
            numbers, telephones = _figures(said, typed)
            days.update(_every_day(said))
            for piece in {*(one for day in _every_day(said) for one in day), *numbers, *telephones, *_ADDRESS.findall(said)}:
                holders.setdefault(piece, set()).update(people)
        self.of_few = {piece for piece, people in holders.items() if len(people) < FEW}
        self.of_many = set(holders) - self.of_few
        self.days = {day for day in days if self.holds(day)}
        self.first, self.last = (end((reading for day in days for reading in day), default=()) for end in (min, max))
        self.numbers = {piece for piece in self.of_few if isinstance(piece, int)}
        # Of each kind of number, the share of patients' numbers that another patient holds too, where it is half or more: amounts and codes.
        held, shared = collections.Counter(), collections.Counter()
        for piece, people in holders.items():
            if isinstance(piece, int):
                held[_kind(piece)] += len(people)
                shared[_kind(piece)] += len(people) if len(people) > 1 else 0
        self.shared = {kind: shared[kind] / patients for kind, patients in held.items() if 2 * shared[kind] >= patients}

    def holds(self, piece: object) -> bool:
        """Whether few patients' texts alone hold it: a day read in either order."""
        if isinstance(piece, frozenset):
            return not self.of_few.isdisjoint(piece) and self.of_many.isdisjoint(piece)
        return piece in self.of_few

    def by_chance(self, written: "set[object]") -> float:
        """How many of few patients' days and numbers a twin that writes these would write by chance."""
        readings = {reading for day in written if isinstance(day, frozenset) for reading in day}
        numbers = {number for number in written if isinstance(number, int)}
        return self._days_by_chance(readings) + self._numbers_by_chance(numbers)

    def _days_by_chance(self, readings: "set[tuple[int, int, int]]") -> float:
        """Each real day's share: of the days beside it in the real days' period that few patients' texts do not hold, how many the twin writes; all, where there is none."""
        expected = 0.0
        for day in self.days if readings else ():
            shares = [0.0]
            for unit, most in (("weeks", WEEKS), ("months", MONTHS)):
                beside = [frozenset(filter(None, (_moved(one, **{unit: step}) for one in day))) for step in range(-most, most + 1) if step]
                beside = [one for one in beside if any(self.first <= reading <= self.last for reading in one)]
                free = [one for one in beside if not self.holds(one)]
                shares.append(sum(not readings.isdisjoint(one) for one in free) / len(free) if free else float(bool(beside)))
            expected += max(shares)
        return expected

    def _numbers_by_chance(self, numbers: "set[int]") -> float:
        """Each real number's share: of the numbers around it, in each of the `STEPS` that divide it, that few patients' texts do not hold, how many
        the twin writes; none, where there is none. Of a kind of number that patients share with one another, as many as they share."""
        expected, first, last = sum(self.shared.get(_kind(number), 0.0) for number in numbers), min(numbers, default=0), max(numbers, default=0)
        in_steps: "dict[int, tuple[list[int], list[int]]]" = {}
        for number in self.numbers if numbers - self.numbers else ():
            share = 0.0
            for step in STEPS if _kind(number) not in self.shared else ():
                if number % step:
                    continue
                if step not in in_steps:
                    in_steps[step] = (sorted(one for one in numbers - self.numbers if one % step == 0), sorted(one for one in self.numbers if one % step == 0))
                made_up, real = in_steps[step]
                for most in AROUND:
                    low, high = max(first, number - most * step), min(last, number + most * step)
                    free = high // step - (low - 1) // step - (bisect.bisect_right(real, high) - bisect.bisect_left(real, low))
                    if free > 0:
                        share = max(share, (bisect.bisect_right(made_up, high) - bisect.bisect_left(made_up, low)) / free)
            expected += share
        return expected


def _beyond_chance(written: "collections.Counter[object]", held: Pieces) -> int:
    """How often a twin writes few patients' own, where chance does not explain it, and 0 where it does.

    Of the different things it writes ``many`` are few patients' own and
    ``expected`` would be by chance, and the chance of so many is at most
    e^(many - expected) x (expected / many)^many (Chernoff's bound for a
    count of rare events). Asked of all it writes, then of what it writes
    more than ten times as often as the mean: one number copied into every
    row, among many made up.
    """
    often = 10 * sum(written.values()) / max(1, len(written))
    for least in (0.0, often):
        pieces = {piece for piece, times in written.items() if times > least}
        theirs = [piece for piece in pieces if held.holds(piece)]
        many, expected = len(theirs), held.by_chance(pieces) if theirs else 0.0
        if many > expected and (not expected or many - expected - many * math.log(many / expected) < -math.log(ONCE_IN)):
            return sum(written[piece] for piece in theirs)
    return 0


def _of_few(held: "Iterable[tuple[set[str], set[str]]]") -> "set[str]":
    """The words, or the texts, that fewer than 11 patients hold, from each text's own and its patients."""
    people_of: "dict[str, set[str]]" = {}
    for words, people in held:
        for word in words:
            people_of.setdefault(word, set()).update(people)
    return {word for word, people in people_of.items() if len(people) < FEW}


class Real:
    """The real table read once: per column, its texts of fewer than 11 patients and what they hold, and where it is typed text its words of so few."""

    def __init__(self, text: str, person: str) -> None:
        rows = csv.reader(io.StringIO(text))
        self.header = next(rows)
        who = self.header.index(person)
        holders: "list[dict[str, set[str]]]" = [{} for _ in self.header]
        filled, dated = [0] * len(self.header), [0] * len(self.header)
        for row in rows:
            for place, cell in enumerate(row):
                said = _plain(cell)
                filled[place] += bool(said)
                if not said or _FIGURES_ALONE.match(said):
                    continue
                dated[place] += bool(_CLOCK.search(said) or _days(said))
                holders[place].setdefault(said, set()).add(row[who])
        self.texts: "dict[int, set[str]]" = {}
        self.words: "dict[int, set[str]]" = {}
        for place, texts in enumerate(holders):
            few = [said for said, people in texts.items() if len(people) < FEW]
            if few:
                if dated[place] * 100 >= filled[place] or sum(1 for said in few if len(said) > 120) * 20 >= len(few):
                    self.words[place] = _of_few((_words(said), people) for said, people in texts.items())
                typed = place in self.words
                sentences = _of_few(({_around(said, typed)}, people) for said, people in texts.items())
                self.texts[place] = _of_few(({_said_alone(said)}, people) for said, people in texts.items())
                self.texts[place] &= {_said_alone(said) for said in texts if _around(said, typed) in sentences}
        for row in itertools.islice(csv.reader(io.StringIO(text)), 1, None) if self.words else ():
            for place in self.words:  # in typed text a cell of figures alone is a number, a telephone number or a day by itself
                said = _plain(row[place])
                if said and _FIGURES_ALONE.match(said):
                    holders[place].setdefault(said, set()).add(row[who])
        self.pieces = {place: Pieces(holders[place].items(), place in self.words) for place in self.texts}

    @property
    def typed(self) -> "list[str]":
        """The columns read as typed text."""
        return [self.header[place] for place in sorted(self.words)]


def counted(real: Real, twin: str) -> "dict[str, int]":
    """How often the twin's cells hold each of the four things (`WAYS`)."""
    rows = csv.reader(io.StringIO(twin))
    if next(rows) != real.header:
        raise ValueError("the twin's columns are not the real table's")
    found = dict.fromkeys(WAYS, 0)
    alone: "dict[tuple[int, str], collections.Counter[object]]" = collections.defaultdict(collections.Counter)
    for row in rows:
        for place in real.pieces:
            said = _plain(row[place])
            typed = place in real.words
            if not said or (not typed and _FIGURES_ALONE.match(said)):
                continue
            days = set(_every_day(said))
            if days:
                elsewhere = {day for spot, cell in enumerate(row) if spot != place for one in _every_day(_plain(cell)) for day in one}
                days = {day for day in days if day.isdisjoint(elsewhere)}
            numbers, telephones = _figures(said, typed)
            contacts = {*telephones, *_ADDRESS.findall(said)}
            if _said_alone(said) in real.texts[place]:
                found["days"] += bool(days)
                found["numbers"] += bool(numbers)
                found["contacts"] += bool(contacts or _CONTACT.search(said))
            else:
                for way, pieces in (("days", days), ("numbers", numbers), ("contacts", contacts)):
                    alone[place, way].update(pieces)  # type: ignore[arg-type]
            if typed and _words(said) & real.words[place]:
                found["words"] += 1
    for (place, way), written in alone.items():
        found[way] += _beyond_chance(written, real.pieces[place])
    return found
