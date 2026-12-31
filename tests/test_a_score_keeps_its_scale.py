"""`strength 4/5` keeps its five, whoever else has `strength 0/5` (plan P4-D918).

A number that one to ten people have in a column of notes is never written into a made-up one. Who has a number was counted where it stands as a
number: `0/5` said a nought and a five, while `4/5` reads as the fourth of May and was read whole. So where three patients were paralysed the five was
theirs alone, and it was taken out of everybody's strength: every one of 20,000 made-up notes said `strength 4/3` or `4/7`. Now whoever says the
number in either way is counted. What few people have in both ways together is theirs as before; so are a whole pair, a day, a room, and an age above
89. Every table here is invented."""

from __future__ import annotations

import collections
import datetime
import random
import re
import statistics
import typing

import pytest

from synthtwin import inside_text

C, V = "bcdfghjklmnprstvw", "aeiou"
FLOOR = 11


def _phrases(many: int) -> "list[str]":
    rng = random.Random(5)
    return sorted({f"{rng.choice(C)}{rng.choice(V)}{rng.choice(C)}{rng.choice(V)}{rng.choice(C)} {rng.choice(C)}{rng.choice(V)}{rng.choice(C)}{rng.choice(V)}" for _ in range(2 * many)})[:many]


def _entry(cells: "list[str]", who: "list[int]") -> "dict[str, object]":
    held: "dict[str, set[int]]" = collections.defaultdict(set)
    for cell, person in zip(cells, who):
        held[cell] |= {person}
    entry = inside_text.entry_of(cells, inside_text.MODE_FREE, [cell for cell in held if len(held[cell]) >= FLOOR], who, FLOOR)
    assert entry is not None
    return entry


def _made(cells: "list[str]", entry: "dict[str, object]") -> "list[str]":
    """The column written once; every note of the tables here is one patient's own."""
    names: "dict[str, str]" = {}
    stand = [names.setdefault(cell, f"group-{len(names) + 1}") for cell in cells]
    return inside_text.write_column(inside_text.zone_of({"note": entry}), "note", stand, 7, list(range(len(cells))))


def _few(entry: "dict[str, object]", said: str) -> bool:
    """Whether the entry holds a number, or a stretch of them, as one that few people have."""
    return inside_text._filter_holds(typing.cast("dict[str, object]", entry[inside_text.NUMBERS_OF_FEW]), said)


def _day(rng: random.Random) -> str:
    typed = datetime.date(2001, 1, 1) + datetime.timedelta(days=rng.randrange(365))
    return f"{typed.month}/{typed.day}"


def _nodes(rng: random.Random) -> str:
    taken = rng.randrange(8, 30)
    return f"nodes {rng.randrange(1, min(taken, 12) + 1)}/{taken}"


def _born(rng: random.Random) -> str:
    carried = rng.randrange(1, 10)
    return f"gravida {carried}/{rng.randrange(1, carried + 1)}"


# Each kind's notes, those of a few patients that read as no day, and which pairs there are.
SCORES: "dict[str, tuple[typing.Callable[[random.Random], str], tuple[str, ...], typing.Callable[[int, int], bool]]]" = {
    "strength": (lambda rng: f"strength {rng.choice((2, 3, 4, 4, 5, 5, 5))}/5", ("strength 0/5",) * 3, lambda first, last: 1 <= first <= 5 and last == 5),
    "pain": (lambda rng: f"pain {rng.randrange(1, 11)}/10", ("pain 0/10",) * 3, lambda first, last: 1 <= first <= 10 and last == 10),
    "nodes": (_nodes, ("nodes 0/17", "nodes 15/17", "nodes 0/12", "nodes 14/28", "nodes 0/9"), lambda first, last: 1 <= first <= last <= 40),
    "Apgar": (lambda rng: f"Apgar {rng.randrange(4, 9)}/{rng.randrange(8, 11)}", ("Apgar 0/9", "Apgar 0/8", "Apgar 0/10"), lambda first, last: 1 <= first <= last <= 10),
    "births": (_born, ("gravida 0/0", "gravida 6/0", "gravida 7/0", "gravida 8/0"), lambda first, last: 1 <= last <= first <= 9),
    "tablets": (lambda rng: f"takes {rng.choice(('1/2', '1/2', '1/4', '1/3'))} of a tablet", ("takes 2 tablets", "takes 4 tablets"), lambda first, last: first == 1 and last in (2, 3, 4)),
    "pressure": (lambda rng: f"BP {round(rng.gauss(118, 9))}/{round(rng.gauss(72, 6))}", ("BP 190/120",) * 3, lambda first, last: 40 <= last < first < 200),
    "vision": (lambda rng: f"vision 20/{rng.choice((20, 25, 30, 40, 50, 70, 100, 200))}", ("vision 20/10", "vision 20/12"), lambda first, last: first == 20 and last in (20, 25, 30, 40, 50, 70, 100, 200)),
}


@pytest.mark.parametrize("kind", sorted(SCORES))
def test_a_score_keeps_its_scale(kind: str) -> None:
    """Of 3,000 notes a third say the score, a third a day without its year, `seen 3/14`, a third neither; a few patients have a score that reads as no day.
    No score of the twin is one that cannot be, and its numbers have their means. Mutant: who says the number in a pair that reads as a day is not counted, and
    three paralysed patients take the five out of everybody's strength."""
    rng = random.Random(f"{kind} 3")
    write, rare, possible = SCORES[kind]
    said = _phrases(30)
    firsts = [write(rng) if row % 3 == 0 else f"seen {_day(rng)}" if row % 3 == 1 else "sat up" for row in range(3_000)] + list(rare)
    cells = [f"{first}, HR {round(rng.gauss(80, 12))}, {rng.choice(said)}" for first in firsts]
    pairs = []
    for texts in (cells, _made(cells, _entry(cells, list(range(len(cells)))))):
        found = [re.match(write(rng).split(" ")[0] + r" (\d+)/(\d+)", text) for text in texts]
        pairs += [[(int(each.group(1)), int(each.group(2))) for each in found if each]]
    assert len(pairs[1]) > 900
    wrong = [pair for pair in pairs[1] if not possible(*pair)]
    assert len(wrong) < 0.005 * len(pairs[1]), collections.Counter(wrong).most_common(6)
    for place in range(2):
        one, other = [[float(pair[place]) for pair in each] for each in pairs]
        assert abs(statistics.fmean(one) - statistics.fmean(other)) < 0.06 * statistics.fmean(one), kind


def _nodes_of(taken: "list[int]", rng: random.Random) -> "list[str]":
    """A note of each patient, so many nodes examined."""
    said = _phrases(12)
    return [f"nodes {rng.randrange(1, 9)}/{each}, {rng.choice(said)}" for each in taken]


def test_what_few_people_have_in_both_ways_is_theirs() -> None:
    """Three patients have a drain of 23 ml, and five others 23 nodes examined: eight people say 23, and nobody else's note may. Three say 21, and nine
    others, twelve in all: it is nobody's, and so is 17, which forty say. Mutants: a number that stands in a pair once is everybody's; of the two
    ways only the one is counted."""
    rng = random.Random(11)
    cells = _nodes_of([17] * 40 + [21] * 9 + [23] * 5 + [rng.randrange(8, 17) for _row in range(1_500)], rng) + [f"drain {number} ml, sat up" for number in (17, 21, 23) for _row in range(3)]
    entry = _entry(cells, list(range(len(cells))))
    assert [_few(entry, number) for number in ("17", "21", "23")] == [False, False, True]
    assert not any(cell.startswith("drain 23") for cell in _made(cells, entry))


def test_a_number_that_stands_in_such_pairs_alone_is_asked_of_nobody() -> None:
    """Four patients had 29 nodes examined, and no note says 29 by itself: the pair is asked whole, as a day of few people is, and the ends of a scale stay.
    Mutant: the two numbers of such a pair are asked as numbers are."""
    rng = random.Random(13)
    cells = _nodes_of([29] * 4 + [rng.randrange(8, 26) for _row in range(1_500)], rng) + [f"drain {number} ml, sat up" for number in range(40, 60)]
    entry = _entry(cells, list(range(len(cells))))
    assert not _few(entry, "29") and _few(entry, "41")


def test_an_age_above_89_is_not_counted_with_the_years() -> None:
    """Three patients are 92, and forty were seen on a day of 1992: `seen 3/14/92` says no age, and nobody else is made 92. Mutant: every number of a
    day is counted, its year too."""
    rng = random.Random(17)
    said = _phrases(12)
    cells = [f"seen {_day(rng)}/92, {rng.choice(said)}" for _row in range(40)] + [f"seen {_day(rng)}/{rng.randrange(80, 90)}, {rng.choice(said)}" for _row in range(600)]
    cells += [f"{age}/F, {rng.choice(said)}" for age in [92] * 3 + [rng.randrange(40, 80) for _row in range(900)]]
    entry = _entry(cells, list(range(len(cells))))
    assert _few(entry, "92")
    made = _made(cells, entry)
    assert sum(1 for cell in made if re.match(r"\d+/F, ", cell)) > 800 and not any(re.match(r"9\d/F|1\d\d/F", cell) for cell in made)
