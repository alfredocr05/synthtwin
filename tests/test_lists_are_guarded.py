"""A made-up list says of nobody what a made-up remark may not (version 0.1.1, plan P4-D781).

A column of lists (`cough;fever`, `given;family;stable`, `age;30;weight;80`) is written item by item, each item one that
eleven patients or more write. It had a way of its own past every protection a remark has: a given name was put beside the
family name of the one patient who has both, an age beside the weight of another (`age;106;weight;30`), and a telephone
number, a doctor's name and a postal code stood in the twin as they are. Every way that makes up a text now ends in one last
look (`inside_text._somebodys`), and the items of a list are drawn so that a list is still found: each as often as in the
table, and those that go together together. Every text here is invented, from a seed.
"""

from __future__ import annotations

import collections
import contextlib
import csv
import hashlib
import io
import json
import pathlib
import random
import re
import typing

import check_tables as made
import pytest

from synthtwin import cli, inside, inside_text, installation, twin_checks

FLOOR = 11
MARKS = [";", "|", ",", "; ", " | ", ", "]
GIVEN = ("Lu", "Bo", "Al", "Ed", "Jo", "Li", "Mo", "Ty", "Cy", "Di", "Vi", "Oz")
FAMILY = tuple(first + last for first in ("Val", "Dor", "Kel", "Mar", "Tor") for last in ("be", "vik", "ston", "ley", "mund"))
WORD = re.compile(r"[^\W\d_]+")
Make = typing.Callable[[int], "tuple[str, ...]"]


def _column(make: Make, others: "tuple[str, ...]", mark: str = ";", people: int = 600, named: int = 300, rows: int = 4) -> "tuple[list[str], list[int]]":
    """A text of their own for the first ``named`` patients, the same one for the others, on each of a patient's rows."""
    texts = [mark.join(make(person) if person < named else others) for person in range(people)]
    return [text for text in texts for _row in range(rows)], [person for person in range(people) for _row in range(rows)]


def _keep(cells: "list[str]", people: "list[int]") -> "list[str]":
    """The texts eleven patients or more hold, which the description publishes."""
    held: "dict[str, set[int]]" = {}
    for cell, person in zip(cells, people):
        held.setdefault(cell, set()).add(person)
    return sorted(cell for cell in held if len(held[cell]) >= FLOOR)


def _entry(cells: "list[str]", people: "list[int]") -> "dict[str, typing.Any]":
    entry = inside_text.entry_of(cells, inside_text.MODE_TAIL, _keep(cells, people), people, FLOOR)
    assert entry is not None and "list" in entry, "the column takes the way of the lists"
    return entry


def _written(entry: "dict[str, typing.Any]", cells: "list[str]", people: "list[int]", seed: int = 7) -> "list[str]":
    """The cells made up for the texts that few people hold."""
    keep, names = set(_keep(cells, people)), dict[str, str]()
    stand_in = [cell if cell in keep else names.setdefault(cell, f"group-{len(names) + 1}") for cell in cells]
    twin = inside_text.write_column(inside_text.zone_of({"note": entry}), "note", stand_in, seed, people)
    assert twin is not None
    return [cell for cell in twin if cell not in keep]


def _twin(cells: "list[str]", people: "list[int]", seed: int = 7) -> "list[str]":
    return _written(_entry(cells, people), cells, people, seed)


def _stand_ins(cells: "list[str]") -> int:
    return sum(1 for cell in cells if cell.startswith("group-"))


def _full_names(cells: "list[str]", words: int = 3) -> "list[str]":
    """The cells with a given name and a family name at most so many words apart: read here on its own."""
    given, family = {name.lower() for name in GIVEN}, {name.lower() for name in FAMILY}
    found = []
    for cell in cells:
        said = [word.lower() for word in WORD.findall(cell)]
        if any({one, two} & given and {one, two} & family for at, one in enumerate(said) for two in said[at + 1:at + 1 + words]):
            found += [cell]
    return found


def _named(person: int) -> "tuple[str, str]":
    """The full name of one patient alone: each given name stands with twenty-five family names, each family name with twelve given ones."""
    return GIVEN[person % 12], FAMILY[person // 12 % 25]


ROUTINE = ("routine", "stable", "followup")
NAMES: "dict[str, Make]" = {
    "alone": lambda person: (*_named(person), "stable"),
    "family name first": lambda person: (*_named(person)[::-1], "stable"),
    "among words": lambda person: (f"seen by {_named(person)[0]}", f"{_named(person)[1]} improving", "stable"),
    "with a word between": lambda person: (_named(person)[0], "met", _named(person)[1], "stable"),
}


@pytest.mark.parametrize("mark", MARKS)
@pytest.mark.parametrize("way", sorted(NAMES))
def test_no_patients_given_name_stands_beside_the_family_name(way: str, mark: str) -> None:
    """Three hundred patients whose full name is theirs alone, of names that twelve or twenty-five share. Mutants: the items put together
    without the words of few (`_items_beside` and `_few_near` both gone: every sixth cell held one patient's full name); the pairs
    of a list not counted when its column is learned."""
    cells, people = _column(NAMES[way], ROUTINE, mark)
    assert len(_full_names(cells)) == 1200, "the table's own"
    twin = _twin(cells, people)
    assert len(twin) == 1200 and _stand_ins(twin) == 0
    assert _full_names(twin) == []
    # ...and no name is lost for it: each stands there, about as often as in the table.
    for names in (GIVEN, FAMILY):
        said = [sum(1 for cell in texts for word in WORD.findall(cell) if word in names) for texts in (cells, twin)]
        assert 0.6 < said[1] / said[0] < 1.3, (way, said)


def test_the_last_look_holds_where_the_drawing_does_not(monkeypatch: pytest.MonkeyPatch) -> None:
    """The items drawn as if any may stand anywhere: the last look at the whole text still lets no full name through. Mutant: `_few_near` left out of
    `_somebodys`."""
    cells, people = _column(NAMES["alone"], ROUTINE)
    monkeypatch.setattr(inside_text, "_item_stands", lambda *_asked: True)
    twin = _twin(cells, people)
    assert _full_names(twin) == [] and _stand_ins(twin) < len(twin)


def test_a_name_that_eleven_patients_have_stays_whole() -> None:
    """Mutants: the rows counted in place of the people (a name on forty rows of one patient would stay), or no pair let stand."""
    cells, people = _column(NAMES["alone"], ROUTINE)
    cells += [f"Lu;Valbe;ward {at}" for at in range(12) for _row in range(3)] + [f"Bo;Dorvik;ward {at % 12}" for at in range(40)]
    people += [900 + at for at in range(12) for _row in range(3)] + [950] * 40
    entry = _entry(cells, people)
    twin = [cell for seed in range(4) for cell in _written(entry, cells, people, seed)]
    assert {"Lu", "Valbe"} <= {word for cell in _full_names(twin) for word in WORD.findall(cell)}
    assert all({"Lu", "Valbe"} <= set(WORD.findall(cell)) for cell in _full_names(twin))


# -- ages, years of birth, numbers ----------------------------------------------------------------------------------------


def _aged(cells: "list[str]", mark: str) -> "list[str]":
    """The cells whose item `age` or `aged` stands before one of 90 to 125, or whose `born` before a year up to 1936: read here on its own."""
    found = []
    for cell in cells:
        items = [item.strip() for item in cell.split(mark.strip())]
        for one, two in zip(items, items[1:]):
            if two.isdigit() and ((one in ("age", "aged") and 90 <= int(two) <= 125) or (one == "born" and 1900 <= int(two) <= 1936)):
                found += [cell]
                break
    return found


AGES: "dict[str, tuple[Make, tuple[str, ...]]]" = {
    "a weight beside": (lambda person: ("age", f"{20 + person % 25}", "weight", f"{90 + person // 25}"), ("age", "30", "weight", "80")),
    "a saturation beside": (lambda person: ("aged", f"{20 + person % 25}", "sat", f"{88 + person // 25}", "seen"), ("aged", "30", "sat", "97", "seen")),
    "a length beside": (lambda person: ("age", f"{20 + person % 25}", "weight", f"{100 + person // 25}", "length", f"{150 + person % 15}"), ("age", "30", "weight", "80", "length", "165")),
    "a year beside": (lambda person: ("built", f"{1905 + person % 25}", "born", f"{1950 + person // 25}"), ("built", "1960", "born", "1980")),
}


@pytest.mark.parametrize("mark", MARKS)
@pytest.mark.parametrize("way", sorted(AGES))
def test_no_age_past_89_is_put_together(way: str, mark: str) -> None:
    """No patient is past 64 or born before 1950: the twin said `age;106;weight;30` on every tenth cell. Mutants: a list's entry without the
    look at its numbers (`NUMBERS_OF_FEW`); the marks not opened before the ages are read (`cough;age;108` reads as no age); the comma
    between two figures of a comma's list left shut (`weight,age,108,155`: a hundred and eight thousand)."""
    cells, people = _column(*AGES[way], mark)
    assert _aged(cells, mark) == []
    twin = _twin(cells, people)
    assert _aged(twin, mark) == []
    assert _stand_ins(twin) == 0 and len(set(twin)) > 200
    assert max(collections.Counter(len(cell.split(mark)) for cell in twin).values()) == len(twin), "as many items as the real lists"


@pytest.mark.parametrize("way", ["a weight beside", "a year beside"])
def test_a_list_that_says_an_old_age_stands_in_another_order(way: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """Where `age;106;weight;30` was drawn the same four items stand in another order, so the weights of 90 or more are as many as where nobody looks at the ages. Mutant: such a draw
    given up (`LIST_ORDERS` of 1), which made them a tenth to a fifth fewer."""
    cells, people = _column(*AGES[way])
    entry, met = _entry(cells, people), []
    for looked in (True, False):
        if not looked:
            monkeypatch.setattr(inside_text, "_old_age_said", lambda *_asked: False)
            monkeypatch.setattr(inside_text, "_tells_of_few", lambda *_asked: False)
        twin = [cell for seed in range(4) for cell in _written(entry, cells, people, seed)]
        assert (_aged(twin, ";") == []) == looked
        met += [sum(1 for cell in twin for item in cell.split(";") if item.isdigit() and (90 <= int(item) <= 125 or 1900 <= int(item) <= 1936))]
    assert met[0] > 0.95 * met[1], met


@pytest.mark.parametrize("mark", [";", "|", ",", "; ", ", "])
def test_a_temperature_in_a_list_is_no_age(mark: str) -> None:
    """`97 F;92 %;HR 74` is a temperature, as `97 F, 92 %` is in a remark. Read with its marks shut too, it was a woman of 97. Mutant: a list read with its marks shut, by the writer
    (`_old_age_said`)."""
    said = mark.join(("97 F", "92 %", "HR 74"))
    assert not inside_text._old_age_said(said, mark)
    assert inside_text._old_age_said(mark.join(("cough", "age", "97")), mark) and inside_text._old_age_said(mark.join(("97 F", "fell")), mark)


def test_the_marks_of_a_list_are_opened_for_the_readers_of_words() -> None:
    """Mutants: a mark forgotten; the comma of `94,5` opened in a list of another mark; one that stands before a space opened twice."""
    for text, mark, opened in (
        ("cough;age;95", "", "cough; age; 95"), ("cough|age|95", "|", "cough| age| 95"), ("cough,age,95", "", "cough, age, 95"),
        ("94,5;age;30", ";", "94,5; age; 30"), ("weight,age,95,40", "", "weight, age, 95,40"), ("weight,age,95,40", ",", "weight, age, 95, 40"),
        ("94,5, 37,2", ", ", "94,5, 37,2"), ("a; b;c ;", ";", "a; b; c ;"), ("", ";", ""), (";;a", ";", ";; a"), ("no mark", ";", "no mark"),
    ):
        assert inside_text.marks_opened(text, mark) == opened, (text, mark)
        assert inside_text.marks_opened(opened, mark) == opened


@pytest.mark.parametrize("mark", MARKS)
def test_a_number_that_is_a_chart_s_beside_its_word_is_not_put_there(mark: str) -> None:
    """`chart;4017` of four patients, where `4017` is the bed of twelve more: both items may stand, and never one after the other, for that says whose chart it is.
    Mutants: a list's entry without the numbers of few; the numbers read with the marks shut, which refused every bed's number too."""
    make: Make = lambda person: ("chart", f"{4000 + person % 25}", "kg", f"{60 + person % 12}") if person < 100 else ("bed", f"{4000 + person % 25}", "kg", f"{60 + person % 12}", ("clean", "free")[person // 25 % 2])  # noqa: E731
    cells, people = _column(make, ROUTINE, mark)
    beside = f"chart{mark}4"
    assert sum(beside in cell for cell in cells) == 400
    twin = _twin(cells, people)
    assert not [cell for cell in twin if beside in cell]
    assert _stand_ins(twin) == 0 and sum("chart" in cell for cell in twin) > 100 and sum(re.search(r"\b40\d\d\b", cell) is not None for cell in twin) > 300


@pytest.mark.parametrize("mark", MARKS)
def test_a_label_that_holds_no_space_is_read_as_a_text_in_words(mark: str) -> None:
    """`chart;4017;3`, each chart one patient's, is no list: its form is written with another number. Where no space stood in it the number was not asked for, and one cell in twelve
    held a real one. Mutant: `_a_text_in_words` asks for a space alone."""
    draw = random.Random(3)
    cells, people = _column(lambda person: ("chart", f"{4000 + 7 * person}", f"{person % 9}"), ("routine", "visit"), mark)
    cells = [cell[:-1] + f"{draw.randrange(1, 9)}" if "chart" in cell else cell for cell in cells]
    entry = inside_text.entry_of(cells, inside_text.MODE_TAIL, _keep(cells, people), people, FLOOR)
    assert entry is not None and "list" not in entry
    twin, theirs = _written(entry, cells, people), {f"{4000 + 7 * person}" for person in range(300)}
    assert not [cell for cell in twin if theirs & set(re.findall(r"\d{4,}", cell))]
    assert _stand_ins(twin) == 0


def test_a_whole_list_with_several_numbers_is_drawn_again() -> None:
    """`bp 114;hr 80;rr 20`: three numbers of one patient. Lists put together from shared items meet a real one by chance; the writer gives such a
    draw up a few times. Mutant: `_whole_again` not asked of a list."""
    make: Make = lambda person: (f"bp {110 + person % 12}", f"hr {70 + person * 7 % 13}", f"rr {12 + person * 5 % 9}")  # noqa: E731
    cells, people = _column(make, ("bp 120", "hr 80", "rr 16"), people=700, named=500)
    entry, theirs = _entry(cells, people), set(cells) - set(_keep(cells, people))
    assert "numbered" in entry
    met = sum(1 for cell in _written(entry, cells, people) if cell in theirs)
    del entry["numbered"]
    before = sum(1 for cell in _written(entry, cells, people) if cell in theirs)
    assert before > 40 and met <= before // 8, (met, before)


# -- what names somebody by itself ----------------------------------------------------------------------------------------


@pytest.mark.parametrize("own", ["Dr Valbe", "mother Lu", "212-555-0142", "aged 93", "born in 1926"])
def test_an_item_that_tells_by_itself_is_in_no_made_up_list(own: str) -> None:
    """Twenty patients hold it and it is still a doctor, a relative, a telephone number, an old age: no remark is learned from one, and no list writes one.
    Mutant: `_items_to_write` keeps every item that eleven patients write."""
    things = ("cough", "fever", "rash", "itch", "chills", "sweats", "vertigo", "hiccups", "tremor")
    make: Make = lambda person: (own, things[person % 9]) if person % 15 == 0 else (things[person % 9], things[(person + 1 + person // 9 % 8) % 9], f"day {person // 9 % 12}")  # noqa: E731
    cells, people = _column(make, ROUTINE)
    assert sum(own in cell for cell in cells) == 80
    twin = _twin(cells, people)
    assert not [cell for cell in twin if own in cell]
    assert _stand_ins(twin) == 0


@pytest.mark.parametrize("make, place, like", [
    (lambda person: ("lives in Harborview", "NY", f"{10001 + person % 25}", f"unit {person // 25}"), r"\b100(?:0[1-9]|1\d|2[0-5])\b", r"\b100\d\d\b"),
    (lambda person: ("home", f"40.7{500 + person % 25}", f"-73.9{800 + person // 25}"), r"40\.75\d\d\D+73\.98\d\d", r"40\.75\d\d\D+73\.98\d\d"),
])
def test_a_list_that_writes_a_place_is_learned_as_any_label(make: Make, place: str, like: str) -> None:
    """A postal code and a pair of coordinates that twelve patients share are a place all the same (plan P4-D760): the items of a list stand as they
    are, so such a column is learned by its templates, which write the number off the real. Mutants: `may_write_a_place` never True; ``lists`` not heeded.

    WHAT IS ASKED OF THE POSTAL CODES, changed with plan P4-D789 (its limit 13). BEFORE: in one twin, no code from 10000 to 10039 at all. NOW: in none of
    twelve twins one of the 25 real codes, 10001 to 10025, without a tolerance; and of codes that only open like a real one, and are nobody's, at most
    2 in 100. The old demand was wider than the sentence above. Where no draw gives a new text, a last resort older than both plans (`_searched`)
    counts through the numbers of the record: these stand off the real ones already, but they keep their first figures. P4-D789 refuses more draws,
    so it is reached more often. Measured on made-up codes, version 0.1.0 | before P4-D789 | now:

        real codes, patients, typed as   a real one of the column            nobody's, that opens like one
        25,   600, a list                640 of 640 | 0 of 1,200 | 0         0 | 0 | 0
        25, 2,000, a list                6,040 of 6,040 | 0 of 10,000 | 0    0 | 0 | 0
        100, 2,000, a list               0 of 10,000 | 0 | 0                 0 | 0 | 0
        400, 2,000, a list               0 of 10,000 | 0 | 0                 0 | 140 | 270
        25, 2,000, a remark              6,070 of 6,070 | 0 of 10,000 | 0    0 | 0 | 0
        100, 2,000, a remark             0 of 10,000 | 0 | 0                 0 | 0 | 0
        400, 2,000, a remark             0 of 10,000 | 0 | 0                 0 | 0 | 0

    Over ten twins of each column, before | now: a real one 0 of 612,000 | 0; in the fourth column 1,780 of 100,000 | 2,430 open like one, elsewhere 0.
    """
    cells, people = _column(make, ROUTINE)
    entry = _entry(cells, people)
    assert inside_text.may_write_a_place(entry) and twin_checks.places_written("note", cells)
    other = inside_text.entry_of(cells, inside_text.MODE_TAIL, _keep(cells, people), people, FLOOR, lists=False)
    assert other is None or "list" not in other
    if other is not None:
        made = [cell for seed in range(1, 13) for cell in _written(other, cells, people, seed)]
        assert not [cell for cell in made if re.search(place, cell)]
        assert 100 * sum(1 for cell in made if re.search(like, cell)) <= 2 * len(made)


def test_a_list_of_procedure_codes_is_no_place() -> None:
    """`99213;80061;93306`: five figures each and no place, so the list stays one. Mutant: every item of five figures taken for a postal code."""
    codes = [f"{80000 + 37 * at}" for at in range(40)]
    cells, people = _column(lambda person: tuple(sorted({codes[person % 40], codes[(person * 7 + 3) % 40]})), (codes[0], codes[1]))
    assert inside_text.may_write_a_place(_entry(cells, people)) and not twin_checks.places_written("note", cells)


# -- one last look, whatever way made the text ----------------------------------------------------------------------------


def _remarks(rows: int = 1500) -> "tuple[list[str], list[int]]":
    """Remarks of ordinary words, some in one form with a number."""
    draw = random.Random(5)
    words = ("slept", "walked", "garden", "window", "evening", "slowly", "again", "quiet", "tired", "warm", "called", "stairs")
    cells = [f"pain {draw.randrange(1, 9)} of 10 today" if row % 3 == 0 else " ".join(draw.choice(words) for _word in range(draw.randint(4, 7))) for row in range(rows)]
    return cells, [row % (rows // 3) for row in range(rows)]


def test_every_way_of_making_up_a_text_ends_in_the_last_look(monkeypatch: pytest.MonkeyPatch) -> None:
    """With a last look that lets nothing pass, no way writes a text: remarks (forms and a chain of words), a label's rarer texts by their forms, lists, a person's
    details, the blank cells of a held column. Mutant: any way that takes a text without asking `_somebodys`, as the lists did."""
    remarks, people = _remarks()
    lists, whose = _column(NAMES["alone"], ROUTINE)
    labels = [f"bed {row % 40} side {row % 7} of {row % 11}" for row in range(300)]
    homes = [f"{100 + row} Oak Lane, apt {row % 9}" for row in range(300)]
    zones = {}
    for name, cells, mode, who in (("remarks", remarks, inside_text.MODE_FREE, people), ("lists", lists, inside_text.MODE_TAIL, whose),
                                   ("labels", labels, inside_text.MODE_TAIL, people[:300]), ("homes", homes, inside_text.MODE_DETAIL, people[:300])):
        entry = inside_text.entry_of(cells, mode, [], who, FLOOR)
        assert entry is not None, name
        zones[name] = (entry, [f"stand-in {at}" for at in range(len(cells))])
    held = inside_text.entry_of(remarks, inside_text.MODE_HELD, [], people, FLOOR, [True] * len(remarks))
    assert held is not None
    zones["held"] = (held, [""] * len(remarks))
    for name, (entry, cells) in zones.items():
        plain = inside_text.write_column(inside_text.zone_of({"c": entry}), "c", cells, 3)
        assert plain is not None and sum(1 for one, two in zip(plain, cells) if one != two) > 0.4 * len(cells), name
    monkeypatch.setattr(inside_text, "_somebodys", lambda _writer, _text: True)
    monkeypatch.setattr(inside_text, "LIST_LOOKED", 4000)
    for name, (entry, cells) in zones.items():
        nothing = inside_text.write_column(inside_text.zone_of({"c": entry}), "c", cells, 3)
        assert nothing is None or nothing == cells, name


def test_a_held_columns_blank_cells_ask_for_words_of_few(monkeypatch: pytest.MonkeyPatch) -> None:
    """The cells a held column fills are texts made up as any other. Mutant: `_held_filled` asks for whole values and numbers alone, as it did."""
    remarks, people = _remarks()
    for row in range(0, 60, 2):
        remarks[row], people[row] = "again Maria called", 2000 + row
        remarks[row + 1], people[row + 1] = "again Nguyen called", 2001 + row
    remarks[70], people[70] = "again Maria Nguyen called", 3000
    entry = inside_text.entry_of(remarks, inside_text.MODE_HELD, [], people, FLOOR, [True] * len(remarks))
    assert entry is not None and "free" in entry
    for text, stands in (("warm Maria Nguyen again", False), ("warm Maria again", True)):
        monkeypatch.setattr(inside_text, "_free_drawn", lambda _writer, _length, said=text: said)
        filled = inside_text.write_column(inside_text.zone_of({"c": entry}), "c", [""] * len(remarks), 3)
        assert filled is not None and (text in filled) is stands


# -- what the protections cost a list of complaints: nothing ---------------------------------------------------------------


TOGETHER = (("cough", "fever", "chills", "sore throat"), ("chest pain", "palpitations", "shortness of breath", "sweating"), ("nausea", "vomiting", "abdominal pain", "diarrhea"),
            ("headache", "blurred vision", "neck stiffness", "photophobia"), ("knee pain", "swelling", "limping", "bruising"))


def _complaints(rows: int = 12000) -> "tuple[list[str], list[int]]":
    """One to four complaints a visit, three in four of one kind of illness, the first of each kind the commonest."""
    draw = random.Random(17)
    cells = []
    for _row in range(rows):
        kind, items = draw.choice(TOGETHER), list[str]()
        for _item in range(draw.choice((1, 2, 2, 3, 3, 4))):
            pool = kind if draw.random() < 0.75 else draw.choice(TOGETHER)
            item = draw.choices(pool, (6, 4, 2, 1))[0]
            items += [item] if item not in items else []
        cells += [";".join(items)]
    return cells, [row // 2 for row in range(rows)]


def _shares(cells: "list[str]") -> "tuple[dict[str, float], dict[tuple[str, str], float], float]":
    """How often each item stands in a list of ``cells``, how often each two stand in one, and the items a list."""
    lists = [cell.split(";") for cell in cells]
    items = collections.Counter(item for each in lists for item in each)
    pairs = collections.Counter(pair for each in lists for pair in {(min(one, two), max(one, two)) for one in each for two in each if one != two})
    return {item: items[item] / len(cells) for item in items}, {pair: pairs[pair] / len(cells) for pair in pairs}, sum(items.values()) / len(cells)


def test_complaints_keep_their_shares_their_number_and_their_pairs(monkeypatch: pytest.MonkeyPatch) -> None:
    """Each complaint as often as in the rarer lists of the table, as many a list, and the ten commonest pairs at least as often as when any item stood beside any
    other. Mutants: an item that may not stand is dropped for good (the rarer complaints, which stand beside few, fall by a quarter and more); the pairs of eleven people not let stand."""
    cells, people = _complaints()
    keep = set(_keep(cells, people))
    rarer = [cell for cell in cells if cell not in keep]
    entry = _entry(cells, people)
    assert len(rarer) > 1000 and inside_text._any_few(inside_text._writer_of(entry, inside_text._stream(1, "note", "text"), []), entry["list"])
    twin = [cell for seed in range(4) for cell in _written(entry, cells, people, seed)]
    monkeypatch.setattr(inside_text, "_any_few", lambda _writer, _counted: False)
    before = [cell for seed in range(4) for cell in _written(entry, cells, people, seed)]
    (real_items, real_pairs, real_size), (items, pairs, size), (_items, freely, _size) = _shares(rarer), _shares(twin), _shares(before)
    assert abs(size - real_size) < 0.12
    assert {item: round(items[item] / real_items[item], 2) for item in real_items if not 0.75 < items[item] / real_items[item] < 1.3} == {}
    commonest = sorted(real_pairs, key=lambda pair: -real_pairs[pair])[:10]
    kept, was = [sum(which.get(pair, 0.0) / real_pairs[pair] for pair in commonest) / 10 for which in (pairs, freely)]
    assert kept >= 0.85 * was, (kept, was)
    # ...and no two words of few people stand near each other.
    held: "dict[tuple[str, str], set[int]]" = {}
    for cell, person in zip(cells, people):
        for pair in inside_text.words_near(cell, False):
            held.setdefault(pair, set()).add(person)
    few = {pair for pair in held if len(held[pair]) < FLOOR}
    assert len(few) > 20 and not [cell for cell in twin if few & set(inside_text.words_near(cell, False))]
    assert [cell for cell in before if few & set(inside_text.words_near(cell, False))]


def test_a_list_of_codes_alone_is_written_as_before(monkeypatch: pytest.MonkeyPatch) -> None:
    """`E11.9;I10;K21.0` names nobody and no two codes are asked for: the twin is that of the version before, cell by cell (its digest). Mutants: the letters of a code read as words;
    the codes drawn the way of the words."""
    draw = random.Random(23)
    codes = [f"{letter}{number:02d}.{digit}" for letter in "EIKMJ" for number in (10, 21, 45, 78, 95) for digit in range(3)]
    cells = [";".join(draw.sample(codes, draw.choice((2, 2, 3, 3)))) for _row in range(3000)]
    people = [row // 2 for row in range(3000)]
    entry = _entry(cells, people)
    assert entry["kept"] == "" and entry["list"][inside_text.PAIRS_OF_FEW] == ""
    monkeypatch.setattr(inside_text, "_items_beside", None)
    twin = _written(entry, cells, people)
    assert hashlib.sha256("\n".join(twin).encode()).hexdigest()[:16] == "1591179bb7cde6bd"


# -- records of before, and time -------------------------------------------------------------------------------------------


def test_a_record_that_counted_no_pairs_of_a_list_leaves_its_words_as_described() -> None:
    """A record version 0.1.0 wrote says nothing of the pairs: a list of words keeps the description's own cells, a list of codes is written. Mutant: `_pairs_not_counted` asks for a remark's
    chain alone."""
    cells, people = _column(NAMES["alone"], ROUTINE)
    codes, whose = _column(lambda person: (f"E{10 + person % 25}.1", f"I{10 + person // 25}.2"), ("E11.9", "I10.0"))
    for texts, who, written in ((cells, people, False), (codes, whose, True)):
        entry = _entry(texts, who)
        older = {name: entry[name] for name in entry if name not in ("kept", inside_text.NUMBERS_OF_FEW)}
        older["kept"], older["list"] = "", {name: entry["list"][name] for name in entry["list"] if name != inside_text.PAIRS_OF_FEW}
        stand_in = [f"group-{who[row]}" for row in range(len(texts))]
        assert (inside_text.write_column(inside_text.zone_of({"c": older}), "c", stand_in, 5, who) is not None) is written


def test_a_list_that_has_no_other_ends(monkeypatch: pytest.MonkeyPatch) -> None:
    """Every two of thirty items are few people's together and every text is one item with another, so no list is left: the search ends, for all the values, after `LIST_LOOKED`
    lists, and the cells keep their stand-ins. Mutants: a size asked for again for every value (`LIST_FAILED`), the lists looked through once for each."""
    names = [first + last for first in ("Val", "Dor", "Kel", "Mar", "Tor", "Bren") for last in ("be", "vik", "ston", "ley", "mund")]
    pairs = [(one, two) for one in names for two in names if one != two]
    cells, people = _column(lambda person: pairs[person], ("routine", "visit"), people=1200, named=len(pairs), rows=2)
    asked = [0]
    fresh = inside_text._fresh

    def counted(writer: typing.Any, text: str) -> bool:
        asked[0] += 1
        return fresh(writer, text)

    monkeypatch.setattr(inside_text, "_fresh", counted)
    entry = _entry(cells, people)
    entry["list"]["runs"] = [[2, 10_000]]
    twin = _written(entry, cells, people)
    assert not [cell for cell in twin if not cell.startswith("group-") and {*cell.split(";")} <= set(names)]
    assert asked[0] < 12_000, asked[0]


# -- the last check ---------------------------------------------------------------------------------------------------------


REMARK = made.ASKED_HEAD.index("remark")
ANSWERS = {"asked": "no", "patient_name": "identifier", "patient_no": "identifier"}


def _tables(make: Make, others: "tuple[str, ...]", mark: str, named: int = 300) -> "tuple[made.Rows, made.Rows]":
    """A real table whose remarks are lists, four rows a patient, and the twin the tool writes of that column."""
    real, twin = made.asked_infusions(1, 100000, "bcdaeiou", 600), made.asked_infusions(2, 900000, "fghkaeio", 600)
    cells, people = _column(make, others, mark, named=named)
    entry, keep = _entry(cells, people), set(_keep(cells, people))
    made_up = iter(_written(entry, cells, people))
    for row, cell in enumerate(cells):
        real[row][REMARK], twin[row][REMARK] = cell, cell if cell in keep else next(made_up)
    return real, twin


def _c4(folder: pathlib.Path, real: made.Rows, twin: made.Rows, answer: str = "") -> "tuple[list[str], str]":
    outcome = made.checked(folder, made.ASKED_HEAD, real, twin, {**ANSWERS, "remark": answer} if answer else ANSWERS)
    return made.failed(outcome), made.lines_of(outcome, "C4")


@pytest.mark.parametrize("mark, answer, few", [(";", "no", False), (", ", "", False), (" | ", "no", False), ("|", "", True), (";", "no", True)])
def test_the_last_check_refuses_a_name_of_two_letters_in_a_list(tmp_path: pathlib.Path, mark: str, answer: str, few: bool) -> None:
    """The twin the tool writes passes; one more cell that holds one patient's given name of two letters beside his family name does not: where nearly every patient has a list of his own and
    where the column has ``few`` different ones, answered or not. Mutants: words of three letters or more read alone, as in a remark; a list of short texts judged whole, as a medicine's name
    is; a list of three words, or a column of few different values, not read at all (`_in_words`)."""
    make: Make = (lambda person: (GIVEN[person // 4 % 6], FAMILY[(person // 24 + person // 4) % 6], "stable")) if few else NAMES["alone"]
    real, twin = _tables(make, ROUTINE, mark, 72 if few else 300)
    refused, said = _c4(tmp_path, real, twin, answer)
    assert refused == [], said
    given, family, _stable = make(5)
    twin[4 * 400][REMARK] = mark.join(("stable", given, family))
    refused, said = _c4(tmp_path, real, twin, answer)
    assert refused == ["C4"] and "two words stand near each other" in said, said
    assert family not in said


@pytest.mark.parametrize("mark", [";", ",", "|"])
def test_the_last_check_refuses_an_old_age_that_no_real_cell_says(tmp_path: pathlib.Path, mark: str) -> None:
    """The oldest patient is 44: the twin the tool writes passes, and `age;106;weight;90` in one more cell does not. Mutants: only the ages the real column says looked for; the marks left shut."""
    real, twin = _tables(*AGES["a weight beside"], mark)
    refused, said = _c4(tmp_path, real, twin)
    assert refused == [], said
    twin[4 * 400][REMARK] = mark.join(("weight", "30", "age", "106"))
    refused, said = _c4(tmp_path, real, twin)
    assert refused == ["C4"] and "1 twin cells say an exact age above 89" in said and "No real cell of this column says one" in said, said


def test_the_last_check_lets_a_list_with_temperatures_go(tmp_path: pathlib.Path) -> None:
    """`97 F;92 %;HR 74` on every second row, in the table and in its twin. Mutant: a list read with its marks shut (`_old_ages_met`), which found women of 97 and refused the twin."""
    make: Make = lambda person: (f"{97 + person % 2} F", f"{92 + person // 2 % 7} %", f"HR {60 + person % 25}")  # noqa: E731
    real, twin = _tables(make, ("98 F", "97 %", "HR 80"), ";")
    assert sum(row[REMARK].startswith("97 F;") for row in twin) > 40
    refused, said = _c4(tmp_path, real, twin, "no")
    assert refused == [], said


def test_which_columns_the_check_reads_as_lists() -> None:
    """Mutants: any column with a mark in half its texts; the first mark of the row taken, whatever stands between."""
    lists = _column(NAMES["alone"], ROUTINE)[0]
    assert twin_checks._a_list(lists) == ";"
    assert twin_checks._a_list([cell.replace(";", ", ") for cell in lists]) == ", "
    draw = random.Random(9)
    remarks = [", ".join(" ".join(draw.choice("abcdefghij") * 3 + draw.choice("klmno") for _word in range(4)) for _part in range(3)) for _row in range(900)]
    assert twin_checks._a_list(remarks) == "" == twin_checks._a_list(["cough", "fever", "", "12"] * 50) == twin_checks._a_list([])


# -- a catalogue of names of things is no list of items ------------------------------------------------------------------------


DX_NAME = made.DIAGNOSES_HEAD.index("dx_name")
PLACES, FAULTS = (tuple(sorted({name.split()[at].rstrip(",") for _code, name in made.DIAGNOSES})) for at in (0, 1))
SYLLABLES = ("ba", "ce", "di", "fo", "gu", "la", "me", "ni", "po", "ru", "sa", "te", "vi", "xo", "zu")


def _catalogue(kind: str, mark: str) -> "tuple[list[tuple[str, str]], list[float]]":
    """The codes of a catalogue, each with its name, whose parts ``mark`` sets apart, and how usual each is: ``usual``, `Radial Fracture, type 1`; ``rare``, 800 names of three words, some of which stand
    in no usual name; ``few``, a hundred names."""
    if kind == "usual":
        return [(code, name.replace(", ", mark)) for code, name in made.DIAGNOSES], made.tailed(len(made.DIAGNOSES), 0.7)
    draw = random.Random(4)
    if kind == "few":
        names = [mark.join((place, fault)) for place in PLACES[:10] for fault in FAULTS[:10]]
        draw.shuffle(names)
    else:
        words = sorted({"".join(draw.choice(SYLLABLES) for _part in range(3)) for _word in range(200)})
        words = [word for word in words if not twin_checks._holds_a_given_name(word)]
        draw.shuffle(words)
        parts = (words[:80], words[80:100], ["left", "right", "bilateral", "unspecified"])
        names = list(dict.fromkeys(mark.join(draw.choice(part) for part in parts) for _name in range(1000)))[:800]
    return [(f"{101 + at}.{at % 10}", name) for at, name in enumerate(names)], made.tailed(len(names), 1.2 if kind == "few" else 0.8)


def _diagnosed(kind: str, mark: str, seed: int, prefix: str) -> made.Rows:
    """Six to sixteen names of the catalogue for each of 600 patients; from another seed, an honest twin."""
    (listed, weights), draw = _catalogue(kind, mark), random.Random(seed)
    return [[f"{prefix}{person:05d}", f"{prefix}{7 * person:05d}", *listed[at]]
            for person in range(600) for at in draw.choices(range(len(listed)), weights, k=draw.randint(6, 16))]


def _typed_names(rows: made.Rows, mark: str, families: "tuple[str, ...]", own: bool) -> "list[str]":
    """A given name and a family name typed for the name of a diagnosis, on one row each of the patients of ``rows``, a name a patient: every family with eleven of the twelve given names; in a twin, not
    their ``own``, with the twelfth, which no real patient has. None of the given names is on the program's list of common ones: their patients alone tell what they are."""
    assert not any(twin_checks._holds_a_given_name(given) for given in GIVEN)
    names = [mark.join((given, family)) for at, family in enumerate(families) for place, given in enumerate(GIVEN) if (place == at % len(GIVEN)) != own]
    first: "dict[str, int]" = {}
    for at, row in enumerate(rows):
        first.setdefault(row[0], at)
    assert len(names) <= len(first)
    for at, name in zip(first.values(), names):
        rows[at][DX_NAME] = name
    return names


def _c4_of_diagnoses(folder: pathlib.Path, real: made.Rows, twin: made.Rows, answer: str = "no") -> "tuple[list[str], str]":
    answers = {**made.ANSWERS["diagnoses"], "dx_name": answer}
    if not answer:
        del answers["dx_name"]
    outcome = made.checked(folder, made.DIAGNOSES_HEAD, real, twin, answers)
    return made.failed(outcome), made.lines_of(outcome, "C4")


@pytest.mark.parametrize("kind, mark, answer", [
    ("usual", ", ", "no"), ("usual", ";", "no"), ("usual", " | ", "no"), ("usual", " / ", "no"), ("rare", ", ", "no"), ("rare", ";", "no"), ("few", ", ", "no"), ("few", "|", ""),
])
def test_the_last_check_lets_a_catalogue_of_names_of_things_go(tmp_path: pathlib.Path, kind: str, mark: str, answer: str) -> None:
    """The names of other patients' diagnoses, drawn from the same catalogue: `Radial Fracture, type 3` is parted by a comma and most of its parts stand in other names too, as in a list of items, and two
    of its words are few patients' together. Red where every two words of such a column were asked about. Mutants: that again; a word the catalogue's own only where more than ten people have an entry
    with it (``rare``); labels asked about as remarks are (``few``)."""
    real, twin = _diagnosed(kind, mark, 1, "P"), _diagnosed(kind, mark, 2, "T")
    assert twin_checks._a_list([row[DX_NAME] for row in real]) == ("" if mark == " / " else mark)
    refused, said = _c4_of_diagnoses(tmp_path, real, twin, answer)
    assert refused == [], said


@pytest.mark.parametrize("kind, families, mark, held", [
    ("usual", FAMILY, ", ", 1000000), ("usual", PLACES, ";", 1000000), ("rare", (), ";", 1000000), ("usual", FAMILY, "|", 10),
], ids=["a family", "a word of the catalogue", "a word of a catalogue of rare words", "too many pairs to hold"])
def test_a_name_typed_into_a_catalogue_is_refused(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, kind: str, families: "tuple[str, ...]", mark: str, held: int
) -> None:
    """`Lu, Valbe` for the name of a diagnosis, on one row each of some hundred patients: an honest twin with names nobody has passes, and one of theirs more does not; so too where the family name is a word
    of the catalogue (`Lu;Radial`), and where the pairs are too many to be ``held`` at once. Mutants: a catalogue's cells of few words asked about nothing, as before; one own word enough to let two go;
    a word of any one patient's entry its own."""
    monkeypatch.setattr(twin_checks, "BESIDE_SOUGHT_MOST", held)
    families = families or tuple(sorted({name.split(mark)[1] for _code, name in _catalogue(kind, mark)[0]}))
    real, twin = _diagnosed(kind, mark, 1, "P"), _diagnosed(kind, mark, 2, "T")
    names = _typed_names(real, mark, families, True)
    _typed_names(twin, mark, families, False)
    refused, said = _c4_of_diagnoses(tmp_path, real, twin)
    assert refused == [], said
    twin[-1][DX_NAME] = names[41]
    refused, said = _c4_of_diagnoses(tmp_path, real, twin)
    assert refused == ["C4"] and "1 times two words stand near each other" in said, said


@pytest.mark.parametrize("mark, behind", [(";", ("stable",)), (", ", ())], ids=["read as texts", "read as names"])
def test_a_name_on_every_row_of_its_patient_is_no_entry_of_a_catalogue(tmp_path: pathlib.Path, mark: str, behind: "tuple[str, ...]") -> None:
    """`lu;valbe;stable`, in small letters, on all twelve rows of each of 275 patients, which the form tells from no thing, and `Lu, Valbe`, which it does: twelve rows are one person. Mutant: what recurs
    counted in rows."""
    tables: "list[made.Rows]" = []
    for own, prefix in ((True, "P"), (False, "T")):
        each: made.Rows = [[f"{prefix}{person:05d}", f"{prefix}{7 * person:05d}", "101.1", mark.join((("routine", "checked", "seen")[person % 3], *behind, "followup"))]
                           for person in range(550)]
        names = _typed_names(each, mark, FAMILY, own)
        for row in each[:len(names)]:
            row[DX_NAME] = mark.join((row[DX_NAME].lower(), *behind)) if behind else row[DX_NAME]
        tables += [[list(row) for row in each for _row in range(12)]]
        assert len(names) == (275 if own else 25)
    real, twin = tables
    refused, said = _c4_of_diagnoses(tmp_path, real, twin)
    assert "C4" not in refused, said
    twin[-1][DX_NAME] = real[12 * 41][DX_NAME]
    refused, said = _c4_of_diagnoses(tmp_path, real, twin)
    assert "C4" in refused and "1 times two words stand near each other" in said, said


def test_a_common_given_name_is_no_word_of_a_catalogue(tmp_path: pathlib.Path) -> None:
    """Twelve patients are called `Maria, Valbe`, twelve `Anna, Dorvik` and one `Maria, Dorvik`, each typed for a diagnosis: his name in other words is refused, though all three words stand in entries that
    more than ten patients have. Mutant: a given name of the list taken for a word of the catalogue."""
    real, twin = _diagnosed("usual", ", ", 1, "P"), _diagnosed("usual", ", ", 2, "T")
    rows = {row[0]: row for row in real}
    for row, name in zip(rows.values(), ["Maria, Valbe"] * 12 + ["Anna, Dorvik"] * 12 + ["Maria, Dorvik"]):
        row[DX_NAME] = name
    twin[41][DX_NAME] = "type 2, Maria, Dorvik"
    refused, said = _c4_of_diagnoses(tmp_path, real, twin)
    assert refused == ["C4"] and "1 times two words stand near each other" in said, said


def test_which_words_are_a_column_of_lists_own() -> None:
    """Mutants: eleven people, three people or one entry in four one off; the rows counted; an entry of three people's enough in a column that is mostly not its own words."""
    held = {"cough;fever": (11, 1), "cough;rash": (10, 1), "chills;fever": (3, 1), "wheeze;fever": (2, 10)}
    words = ("cough", "fever", "rash", "chills", "wheeze", "anna", "sneeze")

    def own(entries: "dict[str, tuple[int, int]]") -> "dict[str, int]":
        cells = [cell for cell in entries for _row in range(entries[cell][0] * entries[cell][1])]
        people = [person for cell in entries for person in range(entries[cell][0]) for _row in range(entries[cell][1])]
        found = twin_checks._own_words(cells, people, sorted(entries), ";")
        return {word: found[hash(word) & twin_checks._MASK] for word in words if hash(word) & twin_checks._MASK in found}

    assert own(held) == {"cough": 2, "fever": 2, "rash": 1, "chills": 1}
    assert own({**held, "Anna;sneeze": (12, 1)}) == {"cough": 2, "fever": 2}
    assert own({}) == {}


# -- the shipped commands ----------------------------------------------------------------------------------------------------


def _answered(questions: pathlib.Path) -> None:
    """Each open question of the file answered: a text names nobody, a number is a measurement."""
    document = json.loads(questions.read_text(encoding="utf-8"))
    stack = [document]
    while stack:
        each = stack.pop()
        if isinstance(each, dict):
            offered = [a["answer"] if isinstance(a, dict) else a for a in each.get("answers_you_can_give", [])]
            if "column" in each and not each.get("your_answer") and offered:
                each["your_answer"] = next((word for word in ("no", "measurement", "keep") if word in offered), offered[0])
            if isinstance(each.get("all_at_once"), dict) and not each["all_at_once"].get("your_answer"):
                each["all_at_once"]["your_answer"] = "yes"
            stack += list(each.values())
        elif isinstance(each, list):
            stack += each
    questions.write_text(json.dumps(document), encoding="utf-8", newline="\n")


SHIPPED: "dict[str, tuple[Make, tuple[str, ...]]]" = {
    "note": (NAMES["alone"], ROUTINE),
    "signs": (lambda person: ("age", f"{20 + person % 25}", "weight", f"{90 + person // 12 % 25}", "pulse", f"{88 + (person + person // 25) % 25}"), ("age", "30", "weight", "80", "pulse", "70")),
    "remark": (lambda person: ("lives in Harborview", "NY", f"{10001 + person % 25}", f"unit {person // 25}"), ROUTINE),
}


@pytest.fixture(scope="module")
def shipped(tmp_path_factory: pytest.TempPathFactory) -> "tuple[list[str], dict[str, list[str]], int, str]":
    """The whole road, as a person walks it, on 1,020 patients of twenty rows with three columns of lists: describe, answer that they name nobody, make the twin, check it. The arguments that
    name the table, the twin's columns, and what the check ends with and says."""
    tmp = tmp_path_factory.mktemp("lists")
    table, folder = tmp / "visits.csv", tmp / "out"
    folder.mkdir()
    draw = random.Random(2)
    columns = {name: _column(*SHIPPED[name], people=1020, rows=20)[0] for name in SHIPPED}
    with table.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["patient_id", "visit", "score", *columns])
        writer.writerows([f"P{100000 + 7 * (row // 20)}", row % 20 + 1, round(draw.gauss(50, 12), 1), *(columns[name][row] for name in columns)] for row in range(20400))
    questions, twin = folder / "visits-questions.json", folder / "visits-twin.csv"
    call = [str(table), "--out-dir", str(folder), "--person", "patient_id"]
    places = inside.Places(tmp / "installation" / "synthtwin" / "inside", (), (), installation.system_name(), ())
    said = io.StringIO()
    with pytest.MonkeyPatch.context() as patch, contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
        patch.setattr(cli, "_INSIDE_RECORD_SHIPPED", True)
        patch.setattr(inside, "default_places", lambda: places)
        described = cli.main(["profile", *call, "--replace"])
        made = -1
        for _turn in range(6):
            if questions.exists():
                _answered(questions)
            made = cli.main(["twin", *call, "--replace", "--replace-description", "--seed", "7", *(["--answers", str(questions)] if questions.exists() else [])])
            if twin.exists():
                break
        # ...the table is described, and the last turn, with every question answered, writes the twin (3: its report names a fact that it misses).
        assert described == 0 and made in (0, 3), (described, made, said.getvalue()[-3000:])
        assert twin.exists() and sorted(places.private.glob(f"*{inside.SUFFIX}")), said.getvalue()[-3000:]
        ended = cli.main(["check", *call])
    rows = list(csv.DictReader(twin.open(encoding="utf-8", newline="")))
    return call, {name: [row[name] for row in rows] for name in SHIPPED}, ended, said.getvalue()


def test_a_twin_of_the_shipped_commands_holds_none_and_passes(shipped: "tuple[list[str], dict[str, list[str]], int, str]") -> None:
    """No patient's name put together, no old age, no real postal code, and the twin goes. Mutants: the three of the parts above; the caller reads a list that writes a place as a list all the
    same (`cli._writes_a_place`)."""
    _call, twin, ended, said = shipped
    assert all(len(twin[name]) == 20400 for name in twin)
    assert _full_names(twin["note"]) == []
    assert _aged(twin["signs"], ";") == []
    assert not {re.sub(r"\D", "", item) for cell in twin["remark"] for item in cell.split(";")} & {f"{code}" for code in range(10001, 10026)}
    assert ended == 0, said[-3000:]
    # ...and the lists are made up as lists, not left to stand-ins.
    for name, item in (("note", "Valbe"), ("signs", "weight")):
        assert sum(item in cell for cell in twin[name]) > 100, name
