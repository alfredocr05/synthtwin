"""The last check reads a serial behind joined words, and places in their plain forms (plan P4-D773).

`HIP-STEM-94287150` was compared whole, so the same serial behind other words was met by nothing. A pair of coordinates
with `and` between its two, or written as a message writes it, was no pair; `zip on file: 10001` was no postal code.
Invented serials and streets only."""

from __future__ import annotations

import random

import pytest

from synthtwin import inside_text, twin_checks

KINDS = ("HIP-STEM", "KNEE-TRAY", "BONE-SCREW", "HEAD-LINER")
PAIR = ("40.75113", "-73.98712")


def _serials(kinds: int, width: int) -> "list[str]":
    rng = random.Random(width)
    pool = [rng.randrange(10 ** (width - 1), 10 ** width) for _each in range(900)]
    return [f"{KINDS[rng.randrange(kinds)]}-{rng.choice(pool)}" for _row in range(3_000)]


@pytest.mark.parametrize("width", [5, 6, 8])
def test_a_real_serial_behind_other_words_is_met_and_the_tools_own_is_not(width: int) -> None:
    cells = _serials(4, width)
    held = twin_checks._runs_held(cells)
    assert held
    moved = [f"{KINDS[(KINDS.index(cell[:cell.rindex('-')]) + 1) % 4]}{cell[cell.rindex('-'):]}" for cell in cells]
    met = twin_checks._runs_met(moved, held)
    assert met[0] == len(cells) and met[3] < len(cells) // 10
    entry = inside_text.entry_of(cells, inside_text.MODE_IDENTIFIER, [], list(range(len(cells))), 11)
    assert entry is not None
    own = inside_text.write_column(inside_text.zone_of({"implant": entry}), "implant", [f"K{at}" for at in range(3_000)], 0)
    assert own is not None
    mine = twin_checks._runs_met(own, held)
    assert mine[0] <= mine[3]


def test_keys_with_one_opening_are_compared_whole_as_before() -> None:
    assert twin_checks._runs_held(_serials(1, 8)) == set()
    assert twin_checks._runs_held([f"A{number}" if number % 2 else f"B{number}" for number in range(10_000_000, 10_000_400)]) == set()


@pytest.mark.parametrize("text, words", [
    ("HIP-STEM-94287150", " hip stem"), ("tray_94287150", " tray"), ("A94287150", ""), ("94287150", ""),
    ("HIP STEM 94287150", ""), ("HIP-STEM", ""), ("HIP-A94287150", " hip"), ("12-94287150", ""),
])
def test_the_words_before_a_joined_number(text: str, words: str) -> None:
    assert twin_checks._words_joined(text) == words


@pytest.mark.parametrize("form", [
    "lat {0} and lon {1}", "latitude of {0} and longitude of {1}", "{0} and {1}", "Lat. {0}, Long. {1}",
    '{{"lat": {0}, "lng": {1}}}', "{{'lat': {0}, 'lon': {1}}}", "<lat>{0}</lat><lon>{1}</lon>", "lat={0}&lon={1}",
    "{0} deg N, 73.98712 deg W", "{0} degrees north, 73.98712 degrees west", "{0} North, 73.98712 West",
    "{0}, \u201373.98712", "{0}\u00ba N, 73.98712\u00ba W", "{0}, {1}", "{0} N 73.98712 W",
])
def test_a_pair_of_coordinates_in_its_plain_forms(form: str) -> None:
    assert twin_checks._pairs_in(form.format(*PAIR)) == ["40.75113 73.98712"]


@pytest.mark.parametrize("text", [
    "ratio 40.75113 and 73.98712", "sodium 40.75113 then chloride 73.98712", "40.75113 by 73.98712",
    "40.75113 x 73.98712", "dose 40.75113 mg and 73.98712 mg", "1.2345, 2.3456, 3.4567",
])
def test_two_results_are_no_pair_of_coordinates(text: str) -> None:
    assert twin_checks._pairs_in(text) == []


@pytest.mark.parametrize("text", [
    "zip on file: 10001", "zip-code 10001", "zip updated to 10001", "ZIP for pt 10001", "zip code listed as 10001",
    "zip code on file is 10001", "12 Mill Ridge 10001", "12 Mill Hill 10001", "Oldford\\NY\\10001",
])
def test_a_postal_code_in_its_plain_forms(text: str) -> None:
    assert twin_checks._places_held([text], False)[0] == {hash("10001")}


@pytest.mark.parametrize("text", [
    "6 minute walk 10001", "platelets on file 10001", "alveolar ridge 10001", "count updated to 10001", "in row 10001",
])
def test_a_count_behind_such_words_is_no_postal_code(text: str) -> None:
    assert twin_checks._places_held([text], False) == (set(), set())
