"""Free text: a sentence many people write whole keeps its rows' length in the twin (lane CAT-D).

The zoo's notes write a few short sentences on hundreds of rows each
(`Lungs clear to auscultation bilaterally.`) beside long notes each held
once. Every word of such a sentence is one many people write, so its
template holds no slot: one value, written once, and every other value the
description's twin dealt to it had gone to the template with the most rows
left -- a long one -- so the twin's 10th percentile of length read 122
against the real 81. Such a value is now drawn from the chain at the
template's own length, never with fewer words than the column's fewest.
Its mutants are source mutants (lane CAT-D's mutants MD24 and MD25).
"""

from __future__ import annotations

import random

from synthtwin import inside_text, parsing

ROWS = 6000
SHORT = (
    "Lungs clear to auscultation bilaterally.", "Denies fever, chills, or night sweats.",
    "Heart rate regular without murmur today.", "Abdomen soft and nontender on exam today.",
)
WORDS = ("patient", "reports", "pain", "improved", "since", "last", "visit", "plan", "continue", "current", "therapy",
         "follow", "up", "weeks", "labs", "reviewed", "stable", "denies", "new", "symptoms", "today", "with", "and")


def _notes(seed: int = 41) -> "list[str]":
    """A fifth of the rows one of four short sentences, the rest long notes of everyday words each held once."""
    draw = random.Random(seed)
    out: "list[str]" = []
    for _row in range(ROWS):
        if draw.random() < 0.2:
            out += [draw.choice(SHORT)]
        else:
            out += [" ".join(draw.choice(WORDS) for _ in range(draw.randint(20, 60))) + "."]
    return out


def _tenth(cells: "list[str]") -> int:
    lengths = sorted(len(cell) for cell in cells)
    return lengths[len(lengths) // 10]


def _twin(real: "list[str]") -> "list[str]":
    entry = inside_text.entry_of(real, inside_text.MODE_FREE, [], None, 11)
    assert entry is not None
    # The description's twin of free text holds no repeat census: a value of its own a row, each as long as the real.
    described = [f"{cell[:-1]} {at}." for at, cell in enumerate(real)]
    twin = inside_text.write_column(inside_text.zone_of({"note": entry}), "note", described, 5)
    assert twin is not None
    return twin


def test_a_sentence_many_people_write_whole_keeps_its_rows_length() -> None:
    real = _notes()
    twin = _twin(real)
    assert abs(_tenth(twin) - _tenth(real)) <= _tenth(real) // 4
    fewest = min(parsing.token_count(cell) for cell in real)
    assert min(parsing.token_count(cell) for cell in twin) >= fewest


def test_a_draw_of_fewer_words_than_the_column_s_fewest_is_drawn_again(monkeypatch) -> None:  # type: ignore[no-untyped-def]
    # A chain draw at a short sentence's length may come out with fewer words than any real cell (`Plan: continue
    # metformin 7`, four words where the fewest are five): such a draw is let go. Forced here on every such draw.
    real = _notes()
    drawn = inside_text._value_for
    forced: "list[str]" = []

    def short_first(writer, original, key, bounds, anchor=(), target=0):  # type: ignore[no-untyped-def]
        if not key and 0 < target <= 45 and len(forced) < 50:
            forced.append(original)
            return inside_text._take(writer, f"brief{len(forced)}")
        return drawn(writer, original, key, bounds, anchor, target)

    monkeypatch.setattr(inside_text, "_value_for", short_first)
    twin = _twin(real)
    assert forced
    assert min(parsing.token_count(cell) for cell in twin) >= min(parsing.token_count(cell) for cell in real)
