"""A made-up remark with several numbers is no patient's whole remark (plan P4-D773).

A template's numbers take one real row's ranks, moved a little, so their relation holds. A temperature or a saturation has
few values and came back as it was: `98 F, HR 82, RR 20, SpO2 92% RA, sleeps` stood in the twin as one patient's remark did.
The filter of values few people hold leaves such a remark out, for each of its parts is common. Invented data only."""

from __future__ import annotations

import random

from synthtwin import inside_text

ENDINGS = ("sleeps", "walks", "eats", "rests")


def _vitals(rows: int, seed: int) -> "list[str]":
    """Vital signs in one form; the pulse follows the breaths."""
    rng = random.Random(seed)
    cells: "list[str]" = []
    for _row in range(rows):
        breaths = rng.randrange(12, 24)
        cells += [f"{rng.choice((97, 98, 98, 99, 100))} F, HR {4 * breaths + rng.randrange(8, 20)}, RR {breaths}, "
                  f"SpO2 {rng.randrange(90, 100)}% RA, {rng.choice(ENDINGS)}"]
    return cells


def _written(cells: "list[str]", mode: str = inside_text.MODE_FREE) -> "list[str]":
    entry = inside_text.entry_of(cells, mode, [], list(range(len(cells))), 11)
    assert entry is not None and entry["templates"]
    twin = [f"remark {at} of the description, none real" for at in range(len(cells))]
    written = inside_text.write_column(inside_text.zone_of({"note": entry}), "note", twin, 0)
    assert written is not None
    return written


def test_no_whole_remark_of_one_patient_is_written_again() -> None:
    cells = _vitals(2_500, 3)
    written = _written(cells)
    formed = [cell for cell in written if " F, HR " in cell and "% RA, " in cell]
    assert len(formed) > 1_200, "the remarks are still written in their form"
    held: "dict[str, int]" = {}
    for cell in cells:
        held[cell] = held.get(cell, 0) + 1
    assert [cell for cell in formed if 0 < held.get(cell, 0) < 11] == []


def test_the_numbers_of_a_remark_keep_their_relation() -> None:
    """Drawn again, a remark takes another real row's ranks first: the pulse still follows the breaths."""
    formed = [cell for cell in _written(_vitals(2_500, 5)) if " F, HR " in cell and "% RA, " in cell]
    pairs = [(int(cell.split("HR ")[1].split(",")[0]), int(cell.split("RR ")[1].split(",")[0])) for cell in formed]
    near = sum(1 for pulse, breaths in pairs if abs(pulse - (4 * breaths + 14)) <= 14)
    assert near > 0.9 * len(pairs), (near, len(pairs))


def test_a_form_whose_every_value_is_real_is_still_written() -> None:
    """Eight remarks are all the form has: the draws end, and the form stands."""
    cells = [f"grade {1 + at % 2} of {1 + at // 2 % 2} on {1 + at // 4 % 2} views" for at in range(4_000)]
    keyed = inside_text._numbered_remarks(cells, [], [at % 5 for at in range(4_000)], 11)
    assert keyed is not None
    entry = inside_text.entry_of(cells, inside_text.MODE_FREE, [], list(range(4_000)), 11)
    assert entry is not None
    entry["numbered"] = keyed
    written = inside_text.write_column(inside_text.zone_of({"note": entry}), "note", [f"none {at}" for at in range(400)], 0)
    assert written is not None and len(written) == 400


def test_which_remarks_the_filter_takes() -> None:
    """Three numbers and a word, held by fewer than the floor; no pair, no list of numbers, no remark many people have."""
    cells = ["98 F, HR 82, RR 20"] + ["BP 120/80"] + ["1, 2, 3"] + ["97 F, HR 80, RR 18"] * 11 + ["96 F, HR 70, RR 16"]
    persons = list(range(len(cells)))
    found = inside_text._numbered_remarks(cells, ["96 F, HR 70, RR 16"], persons, 11)
    assert found is not None
    holds = [inside_text._filter_holds(found, inside_text.parsing.folded(cell)) for cell in (
        "98 F, HR 82, RR 20", "BP 120/80", "1, 2, 3", "97 F, HR 80, RR 18", "96 F, HR 70, RR 16")]
    assert holds == [True, False, False, False, False]
    # ...eleven rows of one patient are one patient.
    assert inside_text._numbered_remarks(["97 F, HR 80, RR 18"] * 11, [], [0] * 11, 11) is not None
    assert inside_text._numbered_remarks(["BP 120/80", "fever"], [], [0, 1], 11) is None
