"""A record number that differs from another only in its capitals is FOUND, not searched for (plan P4-D651).

THE DEFECT. A column in which two real values differ only in their
capitals is given that many pairs in the twin (method G9.3). On a column
publishing its layouts each second value of a pair was searched for: every
other value of the column asked in turn, each to one spelling past every
one the column had written, for a partner wearing a published layout with
rows left. A column of 9,942 dose texts answered "another ID number, or
not sure" had no such partner to give, and `synthtwin generate` was
stopped after two hours: 3 seconds a value at 100 texts, 32 at 250, about
2,550 at 2,000.

THE RULE. What such a partner must be is known before any is made, so it
is looked up (`generation._partner_found`), and the answer is the search's
own, character for character.

THE CHECKS:

- THE SAME ANSWER: random columns of record numbers (plain and
  hexadecimal, a prefix for the column or for a layout or none, holes,
  edge spaces, every window) answered slot by slot by the search as
  version 0.1.0 made it, kept here as `_searched`, and by the lookup;
- THE WORK GROWS WITH THE COLUMN: the readings of a layout and the
  partners made for a column of texts, counted, are bounded by a fixed
  number for each value, and four times the texts cost no more than about
  four times as much. On 0.1.0 the smaller column passes the bound.
"""

from __future__ import annotations

import pathlib
import random
import typing

import pytest

import fixtures
from synthtwin import contract, generation, parsing, profile, reading, taxonomy


# -- the same answer ------------------------------------------------------------------------------------------------


def _member_searched(
    parent: str,
    used: "dict[str, int]",
    window: "tuple[int, int | None]",
    worn: "tuple[str, dict[str, int], int] | None",
    holes: "tuple[str, ...]",
    prefixes: "tuple[str, dict[str, str]] | None",
    named_only: bool,
) -> "str | None":
    """One parent's family read from its start, as version 0.1.0 read it."""
    unnamed: "str | None" = None
    first: "str | None" = None
    unopened: "str | None" = None
    for order in range(1, len(used) + 2):
        candidate = generation._partner_at(parent, order, window[0], window[1])
        if candidate is None:
            break
        if not generation._unused(candidate, used):
            continue
        if holes and generation._is_a_hole_spelling(candidate, holes):
            continue
        if prefixes is not None and generation._breaks_a_prefix(candidate, prefixes[0], prefixes[1]):
            unopened = unopened or candidate
            continue
        if worn is None:
            return candidate
        first = first or candidate
        layout = generation._layout_worn(candidate, worn[0], worn[1])
        if layout in worn[1]:
            if worn[1][layout] >= worn[2]:
                return candidate
            continue
        unnamed = unnamed or candidate
    if named_only:
        return None
    return unnamed or first or unopened


def _searched(
    place: int,
    folded: int,
    family: str,
    spellings: "list[str]",
    families: "list[str]",
    used: "dict[str, int]",
    window: "tuple[int, int | None]",
    worn: "tuple[str, dict[str, int], int] | None",
    holes: "tuple[str, ...]",
    prefixes: "tuple[str, dict[str, str]] | None",
) -> "str | None":
    """The partner version 0.1.0 searched for: every parent of the family in turn, those with a letter first."""
    for named_only in (True, False) if prefixes is not None and worn is not None else (False,):
        for lettered in (True, False):
            for step in range(folded):
                at = (place + step) % folded
                holds = any(character in generation._LETTERS for character in spellings[at])
                if families[at] != family or holds != lettered:
                    continue
                found = _member_searched(spellings[at], used, window, worn, holes, prefixes, named_only)
                if found is not None:
                    return found
    return None


class _Column:
    """A random column of record numbers part-way laid out: its identities, and what its census publishes."""

    def __init__(self, seed: int) -> None:
        self.draw = draw = random.Random(seed)
        self.convention = draw.choice([parsing.LAYOUT_PLAIN] * 3 + [parsing.LAYOUT_HEX_LOWER, parsing.LAYOUT_HEX_UPPER])
        opening = draw.choice(["", "", "AB", "ab-", "Ab ", "B", "aBa-", "ABABAB"])
        self.spellings = self._identities(opening)
        self.folded = len(self.spellings)
        self.used: "dict[str, int]" = {}
        for spelling in self.spellings:
            generation._claim(spelling, self.used)
        lengths = [len(spelling) for spelling in self.spellings]
        self.window: "tuple[int, int | None]" = (min(lengths), max(lengths) + draw.choice([0, 0, 1, 2, 5]))
        mixed = draw.random() < 0.5
        self.families = [draw.choice("ffh") if mixed else "f" for _each in range(self.folded)]
        self.quotas: "dict[str, int]" = {}
        self.prefixes: "dict[str, str]" = {}
        self._census(opening)
        self.holes: "tuple[str, ...]" = ()
        if draw.random() < 0.25:
            around = [spelling.swapcase() for spelling in self.spellings] + [f"{text} " for text in self.spellings]
            self.holes = tuple(draw.sample(around + ["a", "B", "AB"], draw.randint(1, 3)))

    def _identities(self, opening: str) -> "list[str]":
        draw = self.draw
        letters = "abxyzABXYZ" if self.convention == parsing.LAYOUT_PLAIN else "abcABC"
        shapes = [
            "".join(
                draw.choice("LLLDD-. " if draw.random() < 0.8 else "LD")
                for _place in range(draw.randint(1, draw.choice([3, 5, 9])))
            )
            for _shape in range(draw.randint(1, 4))
        ]
        found: "list[str]" = []
        seen: "set[str]" = set()
        wanted = draw.randint(1, draw.choice([2, 5, 14]))
        for _try in range(wanted * 6):
            if len(found) == wanted:
                break
            text = "".join(
                draw.choice(letters) if mark == "L" else draw.choice("0123456789") if mark == "D" else mark
                for mark in draw.choice(shapes)
            )
            text = draw.choice([text, text.upper(), text.lower()])
            if draw.random() < 0.8:
                text = opening + text
            text = " ".join(parsing.trimmed(text).split()) or "a"
            if draw.random() < 0.06:
                text = " " * draw.randint(0, 2) + text + " " * draw.randint(0, 2)
            if parsing.folded(text) not in seen:
                seen.add(parsing.folded(text))
                found += [text]
        return found

    def _census(self, opening: str) -> None:
        """Layouts some identities or their case flips wear, few rows left in each, and a prefix or none."""
        draw = self.draw
        worn: "dict[str, str]" = {}
        for spelling in self.spellings:
            body = parsing.trimmed(spelling)
            flips = [body, body.upper(), body.lower(), generation._case_variant(body, draw.randint(1, 6)) or body]
            for text in flips:
                worn[parsing.layout_form(text, self.convention)] = text
        layouts = sorted(layout for layout in worn if layout)
        layouts = draw.sample(layouts, min(len(layouts), draw.randint(0, 5)))
        if draw.random() < 0.3:
            worn[parsing.layout_form("zz-99", self.convention)] = "zz-99"
            layouts += [parsing.layout_form("zz-99", self.convention)]
        by = draw.choice(["none", "column", "layout"] if opening else ["none", "none", "layout"])
        if by == "column":
            self.prefixes[parsing.PREFIX_OF_THE_COLUMN] = opening
        for layout in layouts:
            left = draw.randint(0, 4)
            literal = ""
            if by == "column" and parsing.prefix_layout(opening, self.convention) == layout[: len(opening)]:
                literal = opening
            if by == "layout" and draw.random() < 0.7:
                literal = worn[layout][: draw.randint(1, 4)]
                if len(literal) >= len(layout) or not parsing.is_a_literal_prefix(literal):
                    literal = ""
                else:
                    self.prefixes[layout] = literal
            self.quotas[literal + layout[len(literal) :]] = left


def test_the_partner_found_is_the_partner_searched_for() -> None:
    """1,500 random columns, slot after slot: the lookup answers what the search of 0.1.0 answers."""
    asked = 0
    answered = 0
    for seed in range(1500):
        column = _Column(seed)
        draw = column.draw
        paired = bool(column.quotas) and draw.random() < 0.85
        if not paired and not column.prefixes:
            continue
        book = generation._partner_book(
            column.convention, column.quotas if paired else {}, column.prefixes, column.holes
        )
        spellings = list(column.spellings)
        families = list(column.families)
        for slot in range(draw.randint(1, draw.choice([4, 12, 40]))):
            index = column.folded + slot
            families += [draw.choice(column.families) if draw.random() < 0.95 else "none"]
            covering = draw.choice([1, 1, 1, 2, 3])
            low, high = column.window
            window = draw.choice([(low, high)] * 6 + [(low, low), (high, high), (low, None)])
            before = _searched(
                slot, column.folded, families[index], spellings, families, column.used, window,
                (column.convention, column.quotas, covering) if paired else None, column.holes,
                (column.convention, column.prefixes) if column.prefixes else None,
            )
            found = generation._partner_found(
                index, column.folded, spellings, families, column.used, window, covering, book
            )
            assert found == before, (seed, slot, column.spellings, column.quotas, column.prefixes)
            asked += 1
            if found is None:
                spellings += ["none"]
                continue
            answered += 1
            spellings += [generation._take(found, column.used)]
            if paired:
                layout = generation._layout_worn(found, column.convention, column.quotas)
                if layout in column.quotas:
                    column.quotas[layout] -= covering
            if column.quotas and draw.random() < 0.3:
                column.quotas[draw.choice(sorted(column.quotas))] += 1
    assert asked > 10_000 and answered > 7_000, (asked, answered)


# -- the work grows with the column ---------------------------------------------------------------------------------


def _texts(count: int) -> "list[str]":
    """``count`` texts of a dose and how it is taken, one in five of them another's words with other capitals.

    A third open with the same word, so that some layouts publish a prefix.
    """
    words = ["daily", "twice daily", "at bedtime", "with water", "as needed", "once", "weekly", "by infusion"]
    every = [f"{number} {unit} {word}" for number in range(1, 400) for unit in ("mg", "ml") for word in words]
    draw = random.Random(7)
    draw.shuffle(every)
    pairs = count // 5
    plain = [("Take " if place % 3 == 0 else "") + text for place, text in enumerate(every[: count - pairs])]
    again = [text.upper() if place % 2 else text.title() for place, text in enumerate(draw.sample(plain, pairs))]
    return plain + again


def _work(folder: pathlib.Path, count: int, monkeypatch: pytest.MonkeyPatch, bound: int) -> int:
    """Describe a column of ``count`` texts as record numbers, lay out its twin, and count the readings made."""
    texts = _texts(count)
    draw = random.Random(count)
    cells = texts + draw.choices(texts, weights=[1 / (place + 5) for place in range(count)], k=11 * count)
    draw.shuffle(cells)
    folder.mkdir()
    table = fixtures.write(folder, "table.csv", "\n".join(["note"] + cells) + "\n")
    document = profile.build_document(reading.read_table(str(table)), taxonomy.Settings(), ["note"], [])
    loaded = contract.load_profile(str(fixtures.write_profile(folder, "table.json", document)))
    block = loaded.columns[0]
    assert isinstance(block.facts, contract.IdentifierFacts)
    assert block.n_distinct_folded == count - count // 5, "a fifth of the texts differ from another only in capitals"
    assert block.facts.layout_prefixes, "and some layouts publish the word their texts open with"
    done = [0]
    for home, name in ((generation, "_partner_at"), (generation, "_case_variant"), (parsing, "layout_form")):
        original = getattr(home, name)

        def counted(*given: typing.Any, _original: typing.Any = original) -> typing.Any:
            done[0] += 1
            assert done[0] <= bound, f"more than {bound} readings for a column of {count} texts"
            return _original(*given)

        monkeypatch.setattr(home, name, counted)
    twin = generation.generate(loaded, 0).columns[0]
    monkeypatch.undo()
    assert len({parsing.folded(cell) for cell in twin}) == count - count // 5
    assert len(set(twin)) == count, "every pair is given its two spellings"
    assert not set(twin) & set(texts), "and no made-up text is a real one"
    return done[0]


def test_a_column_of_texts_is_laid_out_in_step_with_its_length(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Texts answered as another ID number: 60, then four times as many."""
    small = _work(tmp_path / "small", 60, monkeypatch, 60 * 12 * 30)
    large = _work(tmp_path / "large", 240, monkeypatch, 240 * 12 * 30)
    assert large <= 5 * small, (small, large)
