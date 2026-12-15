"""An age under 90 is no Safe Harbor element: a rare spelling naming one is carried by the inside record (lane TYPES-25).

FOUND BY THE DATA-TYPE BATTERY (`tests/types_zoo.py`, the clinical table at
20,000 rows, release 39): the inside record's screen of a label's rare
spellings (`inside_holds.held_spelling`) held EVERY spelling that names an
age by a word, a unit or an affix, and an age's unit letters are a
duration's and a score's too -- `PT10H42M` (its M), `25w3d` (weeks and
days), `E1V1M1` (a coma score's M). None of those columns' rare spellings
was carried, so the rows that held them took the published spellings: the
ISO duration lost every value past six hours (twin mean 87.6 minutes
against the real 100.7, spread 70.9 against 95.5, the form of a duration
of ten hours or more on 0 cells against 32), the gestational age its 9
rarest weeks, the coma score its 49 rarest parts (none of the 220 rows).

THE RULE (`taxonomy.could_name_an_age_past_89`): a spelling naming an age
is held only where it could name one past 89 years -- it writes no figure,
any number it writes is at or past 89.9959 (the smallest reading of 90
years), a figure stands against an `o` (a nought written as a letter), a
figure of another script is written, an age past 89 or a date is written
in words, the reach reads a band past 89, or a unit longer than a year is
written (`9 decades old`). Every other such spelling writes only numbers
under 90 counted in a year or less: an age under 90.

Each clause below is a GENERATED sweep over layouts, and each is red on a
mutant: the old screen (every spelling naming an age held) loses the
durations' tail; a screen that never holds an age lets a rare `1100 mo`
(91 years and eight months) through (`95 years` is held by the person's
details reader as well).
"""

from __future__ import annotations

import ast
import pathlib
import random

import numpy.random
import pytest

import age_phrase_counts
from synthtwin import inside_holds, inside_relations, taxonomy

_CEILING = 18446744073709551615

# One-number layouts an age is written in, each with the number in its place.
_AGE_LAYOUTS = (
    "{n} y", "{n} yrs", "{n} years", "{n} years old", "Age {n}", "age: {n}", "{n} y/o", "{n}yo", "{n}y", "{n} mo",
    "{n} months", "{n} weeks", "{n} wk", "{n} d", "{n} days", "({n} yrs)", "{n}M", "{n} M",
)


def _words(count: int, seed: int) -> "list[int]":
    return [int(word) for word in numpy.random.default_rng(seed).integers(0, _CEILING, size=count, dtype="uint64",
                                                                         endpoint=True)]


def test_a_generated_sweep_of_age_layouts_is_held_exactly_from_90() -> None:
    """Every layout, every whole number 0 to 130 and a decimal either side of the cut: held from 90, carried below."""
    named = 0
    for layout in _AGE_LAYOUTS:
        for value in [*range(0, 131), 89.5, 89.99, 89.9986, 90.0, 104.25]:
            written = f"{value:g}" if isinstance(value, float) else f"{value}"
            text = layout.format(n=written)
            if not taxonomy.ages_named_in_cells([text], False, frozenset()):
                continue
            named += 1
            past = float(written) >= taxonomy.AGE_DECIMAL_CUTS[taxonomy.TOP_CODE]
            assert inside_holds.held_spelling(text) == past, (text, past)
    assert named >= 2000, named


def test_durations_gestational_ages_and_scores_are_carried() -> None:
    """The battery's three columns' layouts, swept whole: an ISO duration to 23 hours and 59 minutes, a gestational
    age of 20 to 44 weeks and its days, every coma score's parts; each names an age by its letters, none past 89."""
    spellings = [f"PT{h}H{m}M" for h in range(1, 24) for m in range(1, 60)] + [f"PT{m}M" for m in range(1, 60)]
    spellings += [f"{w}w{d}d" for w in range(20, 45) for d in range(7)]
    spellings += [f"E{e}V{v}M{m}" for e in range(1, 5) for v in range(1, 6) for m in range(1, 7)]
    named = [text for text in spellings if taxonomy.ages_named_in_cells([text], False, frozenset())]
    assert len(named) >= 1000, len(named)
    assert [text for text in spellings if inside_holds.held_spelling(text)] == []


def test_an_age_past_89_written_any_other_way_stays_held() -> None:
    for text in (
        "PT95M", "95M", "92 y/o", "92yo", "age 95", "1100 months", "89.9986 years", "90-94 y", "ninety years",
        "age ninety", "ninety-two 3 mo", "eighty-nine years", "Age: 9O", "Age 9o", "٩٥ y", "4٥ y",
        "1,100 months", "104.5 years", "9 decades old", "4 score and 10 years",
    ):
        assert inside_holds.held_spelling(text), text
    for text in ("89 y", "89.5 y", "85-89 y", "45 y", "Age 72", "1 yr 2 mo", "7 weeks", "PT10H42M", "39w2d"):
        assert not inside_holds.held_spelling(text), text


def _phrase_families() -> "tuple[dict[str, str], dict[str, float]]":
    """The age phrase families of `K-HZ-35`'s driver (lane HB3-a), read from its source without running it."""
    driver = pathlib.Path(__file__).resolve().parents[1] / "tools" / "measurements" / "kpi_age_phrases_key_rooms.py"
    found: "dict[str, object]" = {}
    for node in ast.parse(driver.read_text(encoding="utf-8")).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            if node.targets[0].id in ("FAMILIES", "SHARES"):
                found[node.targets[0].id] = ast.literal_eval(node.value)
    return found["FAMILIES"], found["SHARES"]  # type: ignore[return-value]


def test_no_phrase_of_the_age_drivers_families_past_89_is_carried() -> None:
    """Every family of the age phrase driver, every age 0 to 125, both gender letters: a spelling the independent counter reads
    90 years or more (`age_phrase_counts.years_of`: its largest run of figures over its unit's share of a year) and
    that names an age stays held; thousands under 90 are carried."""
    families, shares = _phrase_families()
    assert len(families) >= 25
    carried = 0
    for family, template in families.items():
        for age in range(126):
            for letter in "MF":
                text = template.format(a=age, g=letter, w="male" if letter == "M" else "female", m=age % 12,
                                       b=max(1, age - 5), mw="man" if letter == "M" else "woman", mo=age * 12 + 3,
                                       gs=letter.lower(), mg="m" if letter == "M" else "girl")
                if not taxonomy.ages_named_in_cells([text], False, frozenset()):
                    continue
                held = inside_holds.held_spelling(text)
                if age_phrase_counts.years_of(text, shares.get(family, 1.0)) >= 90:
                    assert held, (family, text)
                carried += 0 if held else 1
    assert carried >= 3000, carried


def _durations(rows: int, seed: int) -> "list[str]":
    """The battery's ISO durations: minutes from an exponential of mean 95 past 5, written `PT<h>H<m>M`."""
    draw = random.Random(f"types25-durations-{seed}")
    cells = []
    for _row in range(rows):
        hours, minutes = divmod(int(draw.expovariate(1 / 95)) + 5, 60)
        cells += ["PT" + (f"{hours}H" if hours else "") + (f"{minutes}M" if minutes else "")]
    return cells


def _minutes(text: str) -> int:
    body = text[2:]
    hours = int(body.split("H")[0]) if "H" in body else 0
    rest = body.split("H")[1] if "H" in body else body
    return 60 * hours + (int(rest[:-1]) if rest else 0)


def _ten_hours_and_minutes(text: str) -> bool:
    """A duration of ten hours or more with its minutes written (`PT10H42M`): the form the battery's check found lost."""
    return len(text) > 5 and text[2:4].isdigit() and text[4:5] == "H" and text[-1:] == "M"


def _drawn(cells: "list[str]", seed: int) -> "list[str]":
    """The column through the record's carried label (`carried_spec`, `encode`, `fit_zone`, `draw_label`), its
    published spellings those eleven rows or more hold, as the description publishes them."""
    rows = len(cells)
    counts: "dict[str, int]" = {}
    for cell in cells:
        counts[cell] = counts.get(cell, 0) + 1
    published = tuple(sorted(cell for cell in counts if counts[cell] >= 11))
    spec = inside_relations.ColumnSpec("iso_duration", 0, inside_relations.LABEL, 0, published, "")
    carried = inside_holds.carried_spec(spec, {"name": "iso_duration", "role": "categorical"}, cells, None, 11)
    found = inside_relations.encode(carried, cells, inside_relations.sample_rows(rows), None)
    assert found is not None
    zone = inside_relations.fit_zone([found], rows, rows)
    drawn = inside_relations.draw_label(zone["columns"][0], {}, rows, _words(rows, seed), set(published),  # type: ignore[index]
                                        spill=True)
    return [cell for cell in drawn.cells if cell is not None]


def test_a_column_of_durations_keeps_its_long_tail_and_its_spread() -> None:
    """The record carries every duration eleven rows or more hold, and since lane FIXG1 (plan P4-D602) no duration
    fewer rows hold (each row its own person on a table naming none): the long tail, each of its durations on a few
    rows, is the text zone's to write, in the column's template (`inside_text.MODE_TAIL`), so the twin keeps the
    tail's durations of ten hours and more, its mean and its spread. A duration few rows hold is built wholly of hours
    and minutes many rows write -- a combination of common parts, which the zone's filter of rare values does not
    hold (rule (2) of P4-D602) -- so the tail may hold such a duration as a fresh draw would."""
    from synthtwin import inside_text

    cells = _durations(20_000, 1)
    counts: "dict[str, int]" = {}
    for cell in cells:
        counts[cell] = counts.get(cell, 0) + 1
    published = sorted(cell for cell in counts if counts[cell] >= 11)
    spec = inside_relations.ColumnSpec("iso_duration", 0, inside_relations.LABEL, 0, tuple(published), "")
    carried = inside_holds.carried_spec(spec, {"name": "iso_duration", "role": "categorical"}, cells, None, 11)
    assert set(carried.spellings) == set(published)
    written = _drawn(cells, 7)
    assert len(written) == len(cells) and set(written) <= set(published)
    # ...the tail, written again by the text zone from the description's twin's stand-ins for it.
    entry = inside_text.entry_of(cells, inside_text.MODE_TAIL, published, None, 11)
    assert entry is not None
    stand_ins = [cell if cell in counts and counts[cell] >= 11 else f"group-{counts[cell]}-{cell[2:]}" for cell in cells]
    rewritten = inside_text.write_column(inside_text.zone_of({"iso_duration": entry}), "iso_duration", stand_ins, 7)
    assert rewritten is not None
    twin = [_minutes(cell) for cell in rewritten if cell[:2] == "PT"]
    real = [_minutes(cell) for cell in cells]
    assert len(twin) >= 0.99 * len(real)
    assert sum(1 for cell in cells if _ten_hours_and_minutes(cell)) >= 20
    assert sum(1 for cell in rewritten if _ten_hours_and_minutes(cell)) >= 10, max(twin)
    mean_real, mean_twin = sum(real) / len(real), sum(twin) / len(twin)
    assert abs(mean_twin - mean_real) <= 0.05 * mean_real, (mean_twin, mean_real)
    spread_real = (sum((value - mean_real) ** 2 for value in real) / len(real)) ** 0.5
    spread_twin = (sum((value - mean_twin) ** 2 for value in twin) / len(twin)) ** 0.5
    assert abs(spread_twin - spread_real) <= 0.10 * spread_real, (spread_twin, spread_real)


def _ages_in_months(seed: int) -> "list[str]":
    """Ages written in months (`212 mo`), from infants to elders, with six rare ages past 89 years (1,080 months and
    more: `1100 mo` is 91 years and eight months), each on fewer than eleven rows."""
    draw = random.Random(f"types25-months-{seed}")
    cells = [f"{min(1070, max(1, int(draw.gauss(420, 260))))} mo" for _row in range(20_000 - 12)]
    return cells + ["1100 mo"] * 4 + ["1150 mo"] * 3 + ["1210 mo"] * 2 + ["1090 mo"] * 1 + ["1300 mo"] * 2


def test_an_age_column_written_with_its_unit_never_carries_an_age_past_89() -> None:
    cells = _ages_in_months(1)
    written = _drawn(cells, 11)
    counts: "dict[str, int]" = {}
    for cell in cells:
        counts[cell] = counts.get(cell, 0) + 1
    past = {cell for cell in counts if int(cell.split()[0]) >= 1080}
    assert past and all(counts[cell] < 11 for cell in past)
    assert not past & set(written)
    # ...and since lane FIXG1 (plan P4-D602) no rare age at all, under 90 years too: a value fewer than 11 rows hold.
    rare_under = {cell for cell in counts if counts[cell] < 11 and int(cell.split()[0]) < 90}
    assert rare_under and not rare_under & set(written), sorted(rare_under & set(written))


def test_mutant_every_spelling_naming_an_age_held_loses_the_durations_tail(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(taxonomy, "could_name_an_age_past_89", lambda _cell: True)
    written = _drawn(_durations(20_000, 1), 7)
    assert [cell for cell in written if _ten_hours_and_minutes(cell)] == []


def test_mutant_an_age_never_held_lets_a_rare_age_past_89_through(monkeypatch: pytest.MonkeyPatch) -> None:
    """The age screen is what holds an age past 89 that eleven rows or more hold (since lane FIXG1 the floor holds a
    rarer one first): `1100 mo` on twelve rows is carried by the mutant and by no screen that holds it."""
    cells = _ages_in_months(1)[:-12] + ["1100 mo"] * 12
    spec = inside_relations.ColumnSpec("age_months", 0, inside_relations.LABEL, 0, (), "")
    block = {"name": "age_months", "role": "categorical"}
    assert "1100 mo" not in inside_holds.carried_spec(spec, block, cells, None, 11).spellings
    monkeypatch.setattr(taxonomy, "could_name_an_age_past_89", lambda _cell: False)
    assert not inside_holds.held_spelling("1100 mo")
    assert "1100 mo" in inside_holds.carried_spec(spec, block, cells, None, 11).spellings
