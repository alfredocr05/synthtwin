"""Two words near each other that few people write, and the remarks a twin makes up (version 0.1.1, plan P4-D754).

A made-up remark puts one word after another as the real remarks do. The people of each word were counted and never
those of two together, so where a given name stands in the remarks of forty patients and a family name in those of
fifty, the twin wrote the full name that stands in one patient's. Every text here is invented, from a seed.
"""

from __future__ import annotations

import random
import re
import typing

import pytest

from synthtwin import inside_text, parsing

ROWS = 3000
PEOPLE = 750
FLOOR = 11
GIVEN = ("Maria", "James", "Linda", "Robert", "Susan", "David", "Karen", "Michael", "Laura", "Thomas")
FAMILY = ("Gonzalez", "Whitfield", "Okafor", "Lindqvist", "Marchetti", "Delacroix", "Yamamoto", "Petrov", "Haddad", "Nguyen")
WORDS = ("slept", "ate", "walked", "called", "wants", "stairs", "garden", "window", "evening", "blanket", "slowly", "again",
         "quiet", "hungry", "tired", "letter", "visitors", "church", "dog", "warm")
WORD = re.compile(r"[^\W\d_]+")
NAMES = {(min(one, two), max(one, two)) for one in [each.casefold() for each in GIVEN] for two in [each.casefold() for each in FAMILY]}


def _full_name(at: int) -> "tuple[str, str]":
    """The at-th of a hundred full names: each given name with every family name."""
    return GIVEN[at % 10], FAMILY[(at // 10 + at) % 10]


def _table(between: str = " ", write: "typing.Callable[[str], str]" = str, turned: bool = False) -> "tuple[list[str], list[int]]":
    """Remarks of ordinary words, one in five with a full name in it, each full name on six patients' rows; one in three
    with `chest pain`. Returns the remarks and each row's patient."""
    draw = random.Random("side by side")
    cells: "list[str]" = []
    people: "list[int]" = []
    for row in range(ROWS):
        words = [draw.choice(WORDS) for _word in range(draw.randint(3, 6))]
        person = row % PEOPLE
        if row < 600:
            given, family = _full_name(row % 100)
            person = row
            words.insert(draw.randint(0, len(words)), f"{family}{between}{given}" if turned else f"{given}{between}{family}")
        elif row % 3 == 0:
            words.insert(draw.randint(0, len(words)), "chest pain")
        cells += [write(" ".join(words))]
        people += [person]
    return cells, people


def _entry(cells: "list[str]", people: "list[int]") -> "dict[str, object]":
    entry = inside_text.entry_of(cells, inside_text.MODE_FREE, [], people, FLOOR)
    assert entry is not None and "free" in entry
    return entry


def _twin(cells: "list[str]", people: "list[int]", seed: int = 5) -> "list[str]":
    stand_in = ["x" * (len(cell) - len(f"{row}")) + f"{row}" for row, cell in enumerate(cells)]
    twin = inside_text.write_column(inside_text.zone_of({"note": _entry(cells, people)}), "note", stand_in, seed, people)
    assert twin is not None
    return twin


def _met(cells: "list[str]") -> "set[tuple[str, str]]":
    """Every two words one after the other in made-up texts, past words of up to three letters; read here on its own."""
    found = set()
    for cell in cells:
        words = [word.casefold() for word in WORD.findall(cell)]
        for at, word in enumerate(words):
            for back in range(at - 1, max(-1, at - 4), -1):
                found.add((min(words[back], word), max(words[back], word)))
                if len(words[back]) > 3:
                    break
    return found


@pytest.mark.parametrize("between", [" ", "-", "  ", ", ", " J ", " de la ", " O'", " (", " - "])
@pytest.mark.parametrize("write", [str, str.upper, str.lower])
def test_no_full_name_of_few_people_comes_back(between: str, write: "typing.Callable[[str], str]") -> None:
    cells, people = _table(between, write, turned=between == ", ")
    assert not _met(_twin(cells, people)) & NAMES


def test_each_word_is_written_as_often_and_a_common_pair_stays() -> None:
    cells, people = _table()
    twin = _twin(cells, people)

    def share(texts: "list[str]", words: "tuple[str, ...]") -> float:
        return sum(1 for text in texts for word in WORD.findall(text) if word in words) / sum(len(WORD.findall(text)) for text in texts)

    # ...the cells' own lengths cost the rarer, longer words some of their places, as they did before.
    for words in (GIVEN, FAMILY, ("walked",), ("garden",), ("chest",), ("pain",)):
        assert 0.42 < share(twin, words) / share(cells, words) < 1.3, words
    real, made = [sum("chest pain" in text for text in texts) / len(texts) for texts in (cells, twin)]
    assert real > 0.2 and abs(made - real) < 0.08


def test_a_full_name_of_enough_people_stays() -> None:
    cells, people = _table()
    cells = [cell + " Maria Nguyen" if 600 <= row < 800 else cell for row, cell in enumerate(cells)]
    assert sum("Maria Nguyen" in cell for cell in _twin(cells, people)) > 30


def test_the_people_are_counted_not_the_rows() -> None:
    """One patient's hundred remarks that name one relative are one patient's."""
    cells, people = _table()
    for row in range(800, 900):
        cells[row], people[row] = "again Maria Nguyen called", 77
    assert ("maria", "nguyen") not in _met(_twin(cells, people))


def test_the_people_of_few_are_what_keeps_the_words_apart(monkeypatch: "pytest.MonkeyPatch") -> None:
    cells, people = _table()
    monkeypatch.setattr(inside_text, "_may_stand", lambda _writer, _chain, _lately, _word: True)
    assert _met(_twin(cells, people)) & NAMES


def test_a_record_that_counted_no_pairs_leaves_the_column_as_described() -> None:
    cells, people = _table()
    entry = _entry(cells, people)
    del typing.cast("dict[str, object]", entry["free"])[inside_text.PAIRS_OF_FEW]
    assert inside_text.write_column(inside_text.zone_of({"note": entry}), "note", cells, 5, people) is None


def test_people_are_counted_side_by_side_and_near_each_other() -> None:
    places = inside_text._places_of_words({"Maria", "MARIA", "Nguyen", "seen", ""})
    assert places == {"maria": 0, "nguyen": 1, "seen": 2}
    cells = ["", "seen MARIA nguyen", "maria j nguyen", "nguyen, Maria", "Maria one two nguyen", "maria one two three nguyen"]
    beside, near, others = inside_text._pairs_counted(cells, [0, 1, 1, 2, 3, 4], FLOOR, places)
    # ...one person writes the two side by side; three write them near each other, and seen near both once.
    assert list(beside) == [0, 1, 0, 0, 0, 0, 1, 0, 0]
    assert list(near) == [0, 3, 1, 0, 0, 1, 0, 0, 0]
    assert others == {"one", "two", "three"}
    assert max(inside_text._pairs_counted(["maria nguyen"] * 40, [*range(40)], FLOOR, places)[0]) == FLOOR


def test_one_reading_serves_the_writer_and_the_last_check() -> None:
    """`words_near` finds in any text the pairs the writer counts, and in a made-up one those it asks of."""
    draw = random.Random("near")
    pieces = [*WORDS[:8], "Maria", "de", "la", "J", "O'Brien", ",", " ", " ", " ", " - ", "(", "12", "3.5", "\n", ".", "  "]
    texts = ["".join(draw.choice(pieces) for _piece in range(draw.randint(2, 30))) for _text in range(400)]
    words = {parsing.folded(word) for text in texts for word in WORD.findall(text)}
    places = inside_text._places_of_words(words)
    spelled = sorted(places, key=lambda word: places[word])
    _beside, near, others = inside_text._pairs_counted(texts, [*range(len(texts))], 255, places)
    held: "dict[tuple[str, str], int]" = {}
    for text in texts:
        for pair in set(inside_text.words_near(text, False)):
            held[pair] = held.get(pair, 0) + 1
    size = len(places)
    assert not others
    assert held == {(spelled[at // size], spelled[at % size]): count for at, count in enumerate(near) if count}
    assert inside_text.words_near("Maria J de Nguyen", True) == [("j", "maria"), ("de", "j"), ("de", "maria"),
                                                                 ("de", "nguyen"), ("j", "nguyen"), ("maria", "nguyen")]
    assert inside_text.words_near("Maria then Nguyen", True) == [("maria", "then"), ("nguyen", "then")]
    assert inside_text.words_near("Maria ... Nguyen", True) == [("maria", "nguyen")]


def test_a_letter_beside_an_apostrophe_is_no_word_of_its_own() -> None:
    tokens = inside_text.word_tokens("Nguyen's dog and O'Brien")
    places = inside_text._places_of_words({"Nguyen", "s", "dog", "and", "O", "Brien"})
    size = len(places)
    pairs = {pair for _at, pair in inside_text._side_by_side(tokens, inside_text._words_placed(tokens, places, {}), size)}
    assert places["s"] * size + places["dog"] in pairs and places["dog"] * size + places["and"] in pairs
    assert places["nguyen"] * size + places["s"] not in pairs and places["o"] * size + places["brien"] not in pairs


def test_a_made_up_or_cut_word_is_no_word_of_the_column() -> None:
    letters = "abcdefghijklmnopqrstuvwxyz"
    real = {one + two + three for one in letters[:13] for two in letters for three in letters}
    cells, people = _table()
    rare = sorted(real)
    cells = [f"{cell} {rare[(3 * row) % len(rare)]} {rare[(3 * row + 1) % len(rare)]} {rare[(3 * row + 2) % len(rare)]}"
             for row, cell in enumerate(cells)]
    entry = _entry(cells, people)
    writer = inside_text._writer_of(entry, [7])
    slot: "dict[str, object]" = {"lengths": {"3": 1}, "cases": {"lower": 1}}
    made = [inside_text._word_drawn(writer, slot) for _word in range(500)]
    held = {word for cell in cells for word in WORD.findall(cell)}
    assert len(held & real) > 8000 and not held & set(made)
    capitals: "dict[str, object]" = {"lengths": {"3": 1}, "cases": {"upper": 1}}
    assert not {word.upper() for word in held} & {inside_text._word_drawn(writer, capitals) for _word in range(200)}
    kept = sorted(writer.kept & {"walked", "garden"})
    assert kept == ["garden", "walked"]
    assert inside_text._cut(writer, "he gardens", 9) != "he garden" and inside_text._cut(writer, "he garden", 9) == "he garden"
    assert inside_text._cut(writer, "he aaax", 6) != "he aaa" and inside_text._cut(writer, "he aaa x", 7) == "he aaa."


def _waiting(writer: "inside_text._Writer") -> "list[str]":
    """The words that wait for a place, the one refused longest ago first."""
    return [word for word, _since in writer.waiting]


def test_a_word_that_may_not_stand_here_waits_for_its_place() -> None:
    cells, people = _table()
    entry = _entry(cells, people)
    writer = inside_text._writer_of(entry, [7])
    chain = typing.cast("dict[str, object]", entry["free"])
    assert inside_text._word_to_stand(writer, chain, ["Maria"], "Nguyen", False) not in ("Nguyen", "")
    assert _waiting(writer)[:1] == ["Nguyen"] and "Nguyen" not in _waiting(writer)[1:]
    inside_text._text_begins(writer)
    assert inside_text._word_to_stand(writer, chain, [], "", False) == "Nguyen" and "Nguyen" not in _waiting(writer)
    # ...a remark begins with the chain's own word, and where very many wait with the one refused longest ago, if it may be offered.
    writer.waiting = [("Okafor", 0)] + [("Maria", 0)] * inside_text.WAITING_LONG
    assert inside_text._word_to_stand(writer, chain, [], "garden", False) == "Okafor" and _waiting(writer)[-1] == "garden"
    writer.waiting = [("Okafor", writer.asked_for)] * (inside_text.WAITING_LONG + 1)
    assert inside_text._word_to_stand(writer, chain, [], "garden", False) == "garden" and "garden" not in _waiting(writer)
    writer.waiting = [("Okafor", 0)] * inside_text.WAITING_LONG
    assert inside_text._word_to_stand(writer, chain, [], "garden", False) == "garden" and "garden" not in _waiting(writer)
    # ...a word the floor's people write after the nearest is asked of the words before it, any other of the nearest too.
    writer.waiting = [("Okafor", 0)]
    assert inside_text._word_to_stand(writer, chain, ["Maria"], "Nguyen", True) == "Nguyen" and _waiting(writer) == ["Okafor"]
    assert inside_text._word_to_stand(writer, chain, ["J", "Maria"], "Nguyen", True) not in ("Nguyen", "Okafor")


def test_a_word_refused_beside_a_name_is_not_offered_again_for_some_words(monkeypatch: "pytest.MonkeyPatch") -> None:
    """The family names refused beside `Maria` are hers, and so is the one the chain drew after her: none of them is offered at the next places
    of the same remark. `WAITING_REST` words on they are, and at once where a new remark begins, the one refused longest ago first."""
    hers = ("Nguyen", "Okafor", "Haddad")
    monkeypatch.setattr(inside_text, "_may_stand", lambda _writer, _chain, lately, word: lately != ["Maria"] or word not in hers)
    monkeypatch.setattr(inside_text, "_drawn_apart", lambda _writer, _chain: "window")
    entry = _entry(*_table())
    writer = inside_text._writer_of(entry, [7])
    chain = typing.cast("dict[str, object]", entry["free"])
    writer.waiting = [(word, 0) for word in ("Nguyen", "Okafor", "garden", "Petrov")]
    inside_text._text_begins(writer)
    assert inside_text._word_to_stand(writer, chain, ["Maria"], "Haddad", False) == "garden"
    assert _waiting(writer) == ["Petrov", "Nguyen", "Okafor", "Haddad"]
    later = [inside_text._word_to_stand(writer, chain, ["garden"], "", False) for _word in range(inside_text.WAITING_REST + 1)]
    assert later == ["Petrov"] + ["window"] * (inside_text.WAITING_REST - 1) + ["Nguyen"]
    assert inside_text._word_to_stand(writer, chain, ["Maria"], "", False) == "window"
    assert _waiting(writer) == ["Okafor", "Haddad"]
    inside_text._text_begins(writer)
    assert [inside_text._word_to_stand(writer, chain, [], "", False) for _word in range(3)] == ["Okafor", "Haddad", "window"]


def test_a_full_name_comes_back_past_a_longer_word_no_more_often_than_by_chance() -> None:
    """Half of the hundred full names that ten given and ten family names can make are real, each in the remarks of six patients. A twin may
    write `Maria quietly Nguyen` as often as it would with the given names dealt anew among such places, and no oftener. Red with a refused
    family name offered again one word on: a third more often here, twenty times the spread of the deals; and with only the one just drawn
    held back: a fifth more often."""
    draw = random.Random("one word on")
    others = [begin + end for begin in ("morn", "even", "gard", "wind", "quiet", "blank")
              for end in ("ing", "er", "ows", "ly", "et", "ish", "ard", "ent", "ous", "al")]
    cells: "list[str]" = []
    people: "list[int]" = []
    for row in range(8000):
        given = draw.randrange(10)
        family = (given + 2 * draw.randrange(5)) % 10
        words = [draw.choice(others) for _word in range(4)]
        named = row % 5 < 3
        cells += [" ".join([draw.choice(WORDS[:7])] + ([GIVEN[given], FAMILY[family]] + words[:2] if named else words))]
        people += [given * 100 + family * 10 + row % 10 if named else 1000 + row]
    real = {(GIVEN[at], FAMILY[(at + 2 * by) % 10]) for at in range(10) for by in range(5)}
    writer = inside_text._writer_of(_entry(cells, people), [5])
    texts = [WORD.findall(inside_text._free_words(writer, 5)) for _text in range(30000)]
    places = {step: [(text[at], text[at + step]) for text in texts for at in range(len(text) - step)
                     if text[at] in GIVEN and text[at + step] in FAMILY and all(len(word) > 3 for word in text[at + 1:at + step])]
              for step in (1, 2)}
    assert len(places[1]) > 2000 and not set(places[1]) & real
    assert len(places[2]) > 2000
    met = sum(place in real for place in places[2])
    firsts = [first for first, _second in places[2]]
    dealt = []
    for _deal in range(200):
        draw.shuffle(firsts)
        dealt += [sum((first, place[1]) in real for first, place in zip(firsts, places[2]))]
    middle = sum(dealt) / len(dealt)
    spread = (sum((each - middle) ** 2 for each in dealt) / len(dealt)) ** 0.5
    assert met < middle + 3 * spread, (met, middle, spread)


def test_a_long_remark_ends_with_its_own_words_and_the_waiting_ones_keep_their_cap(monkeypatch: "pytest.MonkeyPatch") -> None:
    """A column of one long remark: no next one comes for the words refused in it. They take a later place in it, so few wait at its end, and it
    ends at its length. A column whose words may stand nowhere keeps no more of them waiting than the cap."""
    cells, people = _table()
    entry = _entry(cells, people)
    held: "list[inside_text._Writer]" = []
    begin = inside_text._text_begins
    monkeypatch.setattr(inside_text, "_text_begins", lambda writer: (held.append(writer), begin(writer))[1])
    alone = inside_text.write_column(inside_text.zone_of({"note": entry}), "note", ["x" * 9000], 5, [0])
    assert alone is not None and [len(cell) for cell in alone] == [9000] and "xx" not in alone[0]
    assert held and len(held[-1].waiting) < inside_text.WAITING_ASKED
    most: "list[int]" = []
    monkeypatch.setattr(inside_text, "WAITING_MOST", 30)
    monkeypatch.setattr(inside_text, "_text_begins", lambda writer: (most.append(len(writer.waiting)), begin(writer))[1])
    monkeypatch.setattr(inside_text, "_may_stand", lambda _writer, _chain, lately, _word: not lately)
    _twin(cells[:600], people[:600])
    assert len(most) >= 600 and max(most) == 30
