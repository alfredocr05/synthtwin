"""A keyed value column's held key blocks: words and rare layouts written in place of the description's filler (lane CAT-D).

A long table's key blocks the description holds as record numbers (an
open question offering `identifier`) were written by lane CAT-C in their
real layout -- but only in a layout the floor of people wear, and never a
block of words. On the zoo's questionnaire every free-text answer (`denies
back well`) came out as filler (`!           4QAAAA...`), and on its
flowsheet a pressure written `99/64` or `135/106` on a few of a key's rows,
beside the commoner `127/51`, stayed filler on those rows. A level of words
is now written as a column of words held as record numbers is -- made-up
everyday words at the real cells' lengths, only its layout's words kept
(`inside_text.keyed_entry`, `MODE_DETAIL`) -- and a level of record numbers
keeps its rare layouts that keep no letter as written (`<n>/<n>`), so no
row of it stays filler. Each guard has a mutant that turns its case red.
"""

from __future__ import annotations

import random
import re

import pytest

from synthtwin import inside_text

FLOOR = 11
WORDS = ("pain", "fever", "denies", "back", "well", "walking", "diet", "family", "education", "requests", "cough")


def _answers(seed: int = 21, rows: int = 4000) -> "tuple[list[str], list[str]]":
    """A questionnaire: free-text answers under `Q2001`, whole numbers under `Q4001`."""
    draw = random.Random(seed)
    keys: "list[str]" = []
    values: "list[str]" = []
    for _row in range(rows):
        key = draw.choice(("Q2001", "Q4001"))
        keys += [key]
        values += [" ".join(draw.choice(WORDS) for _ in range(draw.randint(3, 9))) if key == "Q2001"
                   else f"{draw.randint(0, 20)}"]
    return keys, values


def _filler(keys: "list[str]", values: "list[str]", held: str) -> "list[str]":
    """The description's twin of a held block: a filler a row (each different), every other row as it stands."""
    return [f"!   {at:06d}AAAAAAAA" if key == held else value for at, (key, value) in enumerate(zip(keys, values))]


def test_a_held_level_of_words_is_written_as_made_up_words_at_its_real_lengths() -> None:
    keys, values = _answers()
    entry = inside_text.keyed_entry(values, keys, {"q2001"}, [], None, FLOOR)
    assert entry is not None
    entry["key"] = "question_code"
    described = _filler(keys, values, "Q2001")
    twin = inside_text.write_keyed(inside_text.zone_of({"answer_value": entry}), "answer_value", described, keys, 5)
    assert twin is not None
    real = [value for key, value in zip(keys, values) if key == "Q2001"]
    written = [new for key, new in zip(keys, twin) if key == "Q2001"]
    assert all(re.fullmatch(r"[a-z]+( [a-z]+)*", cell) for cell in written)
    assert not set(written) & set(real)
    assert not {word for cell in written for word in cell.split()} & set(WORDS)
    assert min(len(cell) for cell in real) <= min(len(cell) for cell in written)
    assert max(len(cell) for cell in written) <= max(len(cell) for cell in real)
    assert [new for key, new in zip(keys, twin) if key != "Q2001"] == [v for k, v in zip(keys, values) if k != "Q2001"]


def _pressures(seed: int = 22) -> "tuple[list[str], list[str]]":
    """One key of 36 rows: 22 pressures `ddd/dd`, seven `dd/dd` and seven `ddd/ddd`, each row its own person."""
    draw = random.Random(seed)
    values = ([f"{draw.randint(100, 180)}/{draw.randint(50, 99)}" for _ in range(22)]
              + [f"{draw.randint(85, 99)}/{draw.randint(50, 70)}" for _ in range(7)]
              + [f"{draw.randint(140, 199)}/{draw.randint(100, 120)}" for _ in range(7)])
    return ["F10066"] * len(values), values


def test_a_held_level_s_rare_layouts_without_letters_replace_the_filler() -> None:
    keys, values = _pressures()
    entry = inside_text.keyed_entry(values, keys, {"f10066"}, [], None, FLOOR)
    assert entry is not None
    entry["key"] = "flow_key"
    # The description's twin as the zoo's showed it: the common layout's 22 rows written in it, off the real values
    # (`2dd/9d`), and the rare layouts' 14 rows filler.
    described = [f"2{at:02d}/9{at % 10}" for at in range(22)] + [f"!   {at:06d}AAAAAAAA" for at in range(14)]
    twin = inside_text.write_keyed(inside_text.zone_of({"result_value": entry}), "result_value", described, keys, 5)
    assert twin is not None
    assert all(re.fullmatch(r"\d{2,3}/\d{2,3}", cell) for cell in twin), twin
    assert not set(twin) & set(values)


def test_a_rare_layout_keeping_letters_is_never_kept() -> None:
    # Seven rows `SN` and five figures beside 29 pressures: `SN` is a run of letters seven people write, so its layout
    # is no layout of figures and marks alone and stays under the floor.
    keys, values = _pressures()
    values = values[:29] + [f"SN{10000 + at}" for at in range(7)]
    entry = inside_text.keyed_entry(values, keys, {"f10066"}, [], None, FLOOR)
    assert entry is not None
    templates = entry["levels"]["f10066"]["templates"]  # type: ignore[index]
    assert templates and all(inside_text._no_letters_kept(key) for key in templates)
    assert inside_text._no_letters_kept("\x05d3\x00\x01/\x00\x05d2")
    assert not inside_text._no_letters_kept("\x01SN\x00\x05d5")


# -- the mutants -----------------------------------------------------------------------------------------


def test_mutant_a_level_of_words_not_read_keeps_its_filler(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(inside_text, "wordy", lambda cells: False)
    with pytest.raises(AssertionError):
        test_a_held_level_of_words_is_written_as_made_up_words_at_its_real_lengths()


def test_mutant_rare_layouts_not_kept_leave_filler(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(inside_text, "_no_letters_kept", lambda key: False)
    with pytest.raises(AssertionError):
        test_a_held_level_s_rare_layouts_without_letters_replace_the_filler()


def test_mutant_every_rare_layout_kept_keeps_letters_under_the_floor(monkeypatch: pytest.MonkeyPatch) -> None:
    real = inside_text._no_letters_kept
    monkeypatch.setattr(inside_text, "_no_letters_kept", lambda key: True if "SN" in key else real(key))
    with pytest.raises(AssertionError):
        test_a_rare_layout_keeping_letters_is_never_kept()
