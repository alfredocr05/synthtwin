"""What few patients' texts a twin may never write, counted column by column (plan P4-D625).

A rare NAME may stand in a twin: a medicine or a diagnosis that four patients
have points at nobody. A TEXT that could describe one person may not. The two
look alike to a program that reads how rare a cell is, and a trial that kept
rare names "as they stand" was found to copy typed notes, full dates and all.
So this counts, in a twin and against its real table, the four things that
make a text point at a person:

* `days`: the twin writes a real text of fewer than 11 patients that holds a
  day, and that day stands in no other column of the same twin row (a made-up
  day that meets a real text by chance is the row's own);
* `numbers`: the real text it writes holds seven figures or more in a run, or
  five in typed text (days left out);
* `contacts`: the real text holds an @, a web address or a telephone form;
* `words`: only in typed text, over every row: a word without figures that
  some real rows hold and fewer than 11 patients hold, as a person's name is.

TYPED TEXT is a column where 1 in 100 of the filled real rows holds a day or a
clock time, or 1 in 20 of its texts of fewer than 11 patients is longer than
120 characters: read on thirteen public tables of hospital data, typed columns
reach 22 to 53 in 100 on one of the two and columns of names at most 1.5.
Spaces and capitals are ignored when texts are compared.

Counts only: nothing here returns or prints a cell of either table.
"""

from __future__ import annotations

import csv
import io
import re

FEW = 11
_MONTHS = {name: place + 1 for place, name in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split())}
_SLASHED = re.compile(r"(?<![\d.])(\d{1,2})([/.-])(\d{1,2})\2(\d{4}|\d{2})(?![\d.]*\d)")
_ISO = re.compile(r"(?<!\d)(\d{4})-(\d{1,2})-(\d{1,2})(?!\d)")
_NAMED = re.compile(r"(?<![a-z])(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(\d{4})")
_CLOCK = re.compile(r"(?<!\d)\d{1,2}:\d{2}(?!\d)")
_CONTACT = re.compile(r"@|www\.|https?:|\(\d{3}\)\s*\d{3}|(?<!\d)\d{3}-\d{3}-\d{4}(?!\d)")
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


class Real:
    """The real table read once: per column, its texts of fewer than 11 patients, and where it is typed text its words of so few."""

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
        self.few = [{said for said, people in texts.items() if len(people) < FEW} for texts in holders]
        self.words: "dict[int, set[str]]" = {}
        for place, few in enumerate(self.few):
            if few and (dated[place] * 100 >= filled[place] or sum(1 for said in few if len(said) > 120) * 20 >= len(few)):
                people_of: "dict[str, set[str]]" = {}
                for said, people in holders[place].items():
                    for word in _words(said):
                        people_of.setdefault(word, set()).update(people)
                self.words[place] = {word for word, people in people_of.items() if len(people) < FEW}

    @property
    def typed(self) -> "list[str]":
        """The columns read as typed text."""
        return [self.header[place] for place in sorted(self.words)]


def counted(real: Real, twin: str) -> "dict[str, int]":
    """How many twin rows' cells hold each of the four things (`WAYS`)."""
    rows = csv.reader(io.StringIO(twin))
    if next(rows) != real.header:
        raise ValueError("the twin's columns are not the real table's")
    found = dict.fromkeys(WAYS, 0)
    columns = [place for place, few in enumerate(real.few) if few]
    for row in rows:
        for place in columns:
            said = _plain(row[place])
            typed = place in real.words
            if said and said in real.few[place]:
                days = _days(said)
                if days:
                    elsewhere = {day for spot, cell in enumerate(row) if spot != place for one in _days(_plain(cell)) for day in one}
                    found["days"] += any(not (day & elsewhere) for day in days)
                found["numbers"] += bool(re.search(r"\d{5}" if typed else r"\d{7}", _without_days(said)))
                found["contacts"] += bool(_CONTACT.search(said))
            if typed and _words(said) & real.words[place]:
                found["words"] += 1
    return found
