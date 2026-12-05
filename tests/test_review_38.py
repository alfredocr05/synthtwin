"""The fix round of release 38's landing: the outside review's items 1, 2, 3, 4 and 6.

WHY. The one outside review of release 38 (gpt-6-astra, ultra) returned REJECT with twelve items. The landing fixed
those that put a real value into the twin where the public head wrote none, and the one draw that reversed a group's
association on the default path; the rest are carried with their owners. Each clause below is red on its mutant.

* ITEM 1. A record number was read as a whole number only where its cell was at most forty characters long, so a
  column that wrote its keys as `201.` and thirty-seven noughts kept no reading `201` in its filter, and a column
  beside it written in its layout drew that real key. The noughts a number's value does not need are dropped before
  the length is read (mutant: the noughts kept).
* ITEM 2. The zone's filters left out the key blocks of a keyed value column held as record numbers, so one block
  written in its layout drew the real keys of another; and a column of record numbers no layout eleven people wear
  kept no entry, so no guard of its real keys, and a column beside it drew them. Every key block's filter is read, and
  such a column keeps its guard alone and stays as the description's twin wrote it (mutants: the keyed blocks left
  out; no guard kept).
* ITEM 3. The link cleared a linked person's key against the person columns' filters alone, so a cohort twin's
  persons drawn in the range of the child table's real encounter numbers were written into the child. Every
  record-number filter of both tables now clears a key (mutant: the other columns' filters not read).
* ITEM 4. A description's window narrower than four weeks left the dates zone no day to make up: a table of one day's
  times, each written by eleven rows, took the real day and time on every twin cell. A window narrows a column's room
  only where four weeks are left in it (mutant: any window narrows).
* ITEM 6. A count whose chance of nought underflows (a Poisson's mean past about 690) drew its least value at every
  share, so a group of mean 1,000 was drawn as ones. Such a count's draw walks its chances by their logarithms, and
  the zone keeps no count model whose largest fitted mean's chance of nought underflows (mutants: the walk on the
  chances; the smallest mean read).

Every table here is drawn by the standard library's `random` from a seed, at run time; nothing is committed.
"""

from __future__ import annotations

import datetime
import random

import pytest

from synthtwin import inside_dates, inside_links, inside_relations as R, inside_text, parsing

FLOOR = 11


def _readings(cells: "list[str]") -> "set[str]":
    found: "set[str]" = set()
    for cell in cells:
        found |= set(inside_text.key_readings(cell))
    return found


def _held(real: "list[str]", twin: "list[str]") -> "list[str]":
    """The twin cells one of whose readings is a reading of a real cell."""
    held = _readings(real)
    return [cell for cell in twin if set(inside_text.key_readings(cell)) & held]


def _wider(cells: "list[str]") -> "list[str]":
    """A stand-in for the description's twin of a record-number column written wider (lane CAT-C's gate file)."""
    names: "dict[str, str]" = {}
    width = max(len(cell) for cell in cells) + 2
    out: "list[str]" = []
    for cell in cells:
        if cell not in names:
            names[cell] = f"{9 * 10 ** (width - 1) + len(names)}"
        out += [names[cell]]
    return out


def _entry(real: "list[str]", people: "list[int] | None" = None,
           layout: bool = True) -> "dict[str, object]":
    entry = inside_text.entry_of(real, inside_text.MODE_IDENTIFIER, [], people or list(range(len(real))), FLOOR,
                                 None, layout)
    assert entry is not None
    return entry


# -- item 1: a whole number's redundant noughts ----------------------------------------------------------


def test_a_key_padded_past_forty_characters_still_reads_as_its_number() -> None:
    padded = "201." + "0" * 37
    assert "201" in inside_text.key_readings(padded)
    assert "201" in inside_text.key_readings("201." + "0" * 400)
    assert "201" in inside_text.key_readings("0" * 60 + "201.0")
    assert "201" in inside_text.key_readings("2.01" + "0" * 50 + "e0002")
    # ...a number that is no whole one still reads as none, padded or not
    assert len(inside_text.key_readings("201.5" + "0" * 50)) == 1


def test_a_column_beside_keys_padded_with_noughts_writes_none_of_their_numbers() -> None:
    rows = 20_000
    real = [f"{100 + row % 100}" for row in range(rows)]
    other = [f"{200 + row % 800}." + "0" * 37 for row in range(rows)]
    zone = inside_text.zone_of({"c": _entry(real), "d": _entry(other)})
    twin = inside_text.write_column(zone, "c", _wider(real), 5)
    assert twin is not None
    # ...read here as numbers by the test's own reading, not the product's
    numbers = {int(float(cell)) for cell in other}
    assert not [cell for cell in twin if cell.isdigit() and int(cell) in numbers]
    assert not _held(real, twin)


# -- item 2: every key block's filter, and a guard where no layout is kept ---------------------------------


def _blocks(rows: int) -> "tuple[list[str], list[str]]":
    keys = ["alpha" if row % 2 == 0 else "beta" for row in range(rows)]
    cells = [f"M{60000 + (row // 2) % 200}" if row % 2 == 0 else f"M{60200 + (row // 2) % 200}" for row in range(rows)]
    return cells, keys


def test_one_key_block_written_in_its_layout_draws_no_real_key_of_another() -> None:
    rows = 20_000
    cells, keys = _blocks(rows)
    entry = inside_text.keyed_entry(cells, keys, {"alpha", "beta"}, [], list(range(rows)), FLOOR)
    assert entry is not None
    described = [f"{9000000 + (row // 2) % 200 + (0 if row % 2 == 0 else 500)}" for row in range(rows)]
    twin = inside_text.write_keyed(inside_text.zone_of({"v": entry}), "v", described, keys, 5)
    assert twin is not None
    alpha = [cells[row] for row in range(rows) if keys[row] == "alpha"]
    beta = [cells[row] for row in range(rows) if keys[row] == "beta"]
    assert not _held(alpha + beta, twin)


def _templateless(rows: int) -> "list[str]":
    """A column of record numbers no template of which eleven people wear: one key ten times, and keys of 1,999 other
    shapes (runs of letters and of figures of every length) ten times each."""
    out = ["M60201"] * 10
    shapes = 0
    for letters in range(1, 41):
        for figures in range(1, 51):
            if shapes < 1999:
                out += [f"{'Q' * letters}{'7' * figures}"] * 10
                shapes += 1
    return out[:rows]


def test_a_column_no_layout_is_kept_for_keeps_a_guard_and_its_cells() -> None:
    other = _templateless(20_000)
    guard = _entry(other, list(range(len(other))))
    assert not guard["templates"] and "guard" in guard and "filter" not in guard
    # ...its own cells stay the description's twin's
    assert inside_text.write_column(inside_text.zone_of({"d": guard}), "d", _wider(other), 5) is None
    real = [f"M{60000 + row % 200}" for row in range(len(other))]
    zone = inside_text.zone_of({"c": _entry(real), "d": guard})
    for seed in range(6):
        twin = inside_text.write_column(zone, "c", _wider(real), seed)
        assert twin is not None
        assert "M60201" not in twin and not _held(other, twin) and not _held(real, twin)


def test_a_key_block_no_layout_is_kept_for_guards_its_keys_from_another_block() -> None:
    rows = 20_000
    keys = ["alpha" if row % 2 == 0 else "gamma" for row in range(rows)]
    gamma = _templateless(rows // 2)
    cells = [f"M{60000 + (row // 2) % 200}" if row % 2 == 0 else gamma[row // 2] for row in range(rows)]
    entry = inside_text.keyed_entry(cells, keys, {"alpha", "gamma"}, [], list(range(rows)), FLOOR)
    assert entry is not None
    levels = entry["levels"]
    # ...a held level now keeps its rare layouts that keep no letter as written (lane CAT-D), so gamma's `M60201`, ten
    # rows of `<a><n>`, gives it a layout and a filter; its filter guards alpha's keys as its guard did.
    assert isinstance(levels, dict) and "filter" in levels["alpha"] and ("guard" in levels["gamma"]
                                                                         or "filter" in levels["gamma"])
    described = [f"{9000000 + (row // 2) % 200}" if row % 2 == 0 else cells[row] for row in range(rows)]
    for seed in range(6):
        twin = inside_text.write_keyed(inside_text.zone_of({"v": entry}), "v", described, keys, seed)
        assert twin is not None
        written = [twin[row] for row in range(rows) if keys[row] == "alpha"]
        assert "M60201" not in written and not _held(gamma, written)


# -- item 3: the link reads every record-number filter of both tables ---------------------------------------


def _links_zone(keys: "list[str]") -> inside_links.Zone:
    parents = inside_links.persons_in(keys)
    sample = inside_links.fit_sample(len(parents.keys))
    draw = random.Random(6)
    flag = ["Y" if draw.random() < 0.3 else "N" for _ in keys]
    first = {"flag": [flag[parents.first[at]] for at in sample]}
    child: "list[str]" = []
    for at in range(len(keys)):
        child += [keys[at]] * (1 + at % 3)
    zone = inside_links.fit_zone("person_key", child, parents, sample, first, ["person_key", "flag"], "cohort.csv")
    found = inside_links.zone_of({"zones": {inside_links.ZONE: zone}})
    assert found is not None
    return found


def test_a_linked_person_is_never_a_real_encounter_number_of_the_child() -> None:
    cohort_real = [f"P{10000 + at}" for at in range(1000)]
    child_persons = [cohort_real[row % 1000] for row in range(20_000)]
    encounters = [f"P{11000 + row % 9000}" for row in range(20_000)]
    person = {key: at for at, key in enumerate(cohort_real)}
    cohort_entry = _entry(cohort_real)
    child_entry = _entry(child_persons, [person[key] for key in child_persons])
    encounter_entry = _entry(encounters)
    cohort_twin = inside_text.write_column(inside_text.zone_of({"c": cohort_entry}), "c", _wider(cohort_real), 5)
    child_twin = inside_text.write_column(inside_text.zone_of({"c": child_entry, "e": encounter_entry}), "c",
                                          _wider(child_persons), 5)
    assert cohort_twin is not None and child_twin is not None
    # the premise: the cohort's twin drew its persons in the child's real encounter numbers
    assert _held(encounters, cohort_twin)
    zone = _links_zone(cohort_real)
    columns = {"person_key": cohort_twin, "flag": ["Y" if at % 3 else "N" for at in range(len(cohort_twin))]}
    here = inside_text.key_filter_of(inside_text.zone_of({"c": child_entry}), "c")
    there = inside_text.key_filter_of(inside_text.zone_of({"c": cohort_entry}), "c")
    child_zone = inside_text.zone_of({"c": child_entry, "e": encounter_entry})
    cohort_zone = inside_text.zone_of({"c": cohort_entry})
    linked = inside_links.link(zone, child_twin, columns, 0, 9, "orders-profile.json", 9, here, there,
                               inside_text.zone_filters(child_zone), inside_text.zone_filters(cohort_zone))
    assert linked.refused == ""
    assert not _held(encounters, linked.cells)
    assert not _held(cohort_real + child_persons, linked.cells)


# -- item 4: a window narrower than four weeks leaves the months --------------------------------------------


def _one_day() -> "dict[str, list[str]]":
    start = datetime.datetime(2023, 5, 17)
    cells: "list[str]" = []
    for at in range(2000):
        cells += [(start + datetime.timedelta(seconds=at)).isoformat()] * 11
    return {"seen_at": cells}


def test_a_window_of_one_day_leaves_the_day_of_the_month_made_up() -> None:
    columns = _one_day()
    zone = inside_dates.build_zone(columns)
    day = parsing.days_from_civil(2023, 5, 17)
    written = inside_dates.write_dates(zone, len(columns["seen_at"]), seed=3,
                                       windows={"seen_at": (day, day)})["seen_at"]
    days = {cell[:10] for cell in written if cell}
    assert len(days) >= 4, days
    real = set(columns["seen_at"])
    assert sum(1 for cell in written if cell in real) * 2 < len(written)


def test_a_window_of_four_weeks_or_more_still_narrows_the_room() -> None:
    rooms = inside_dates._rooms
    columns = {"seen_on": [f"2023-{month:02d}-{day:02d}" for month in range(1, 13) for day in range(1, 29)] * 60}
    zone = inside_dates.build_zone(columns)
    entries = zone["columns"]
    assert isinstance(entries, dict)
    first = parsing.days_from_civil(2023, 1, 1)
    last = parsing.days_from_civil(2023, 12, 31)
    narrowed = rooms(entries, ["seen_on"], {"seen_on": (first + 10, last - 20)})["seen_on"]
    assert narrowed == (first + 10, last - 20)
    # ...twenty-eight days left (from day 10 to day 37) narrow it; twenty-seven or fewer leave the months
    four_weeks = rooms(entries, ["seen_on"], {"seen_on": (first + 10, first + 37)})["seen_on"]
    assert four_weeks == (first + 10, first + 37)
    short = rooms(entries, ["seen_on"], {"seen_on": (first + 10, first + 36)})["seen_on"]
    assert short == (first, last)
    tight = rooms(entries, ["seen_on"], {"seen_on": (first + 10, first + 20)})["seen_on"]
    assert tight == (first, last)


# -- item 6: a count whose chance of nought underflows ------------------------------------------------------


def test_a_count_of_mean_a_thousand_is_drawn_about_its_mean() -> None:
    low = R._count_drawn(1000.0, 0.0, 0.0, 0.01)
    middle = R._count_drawn(1000.0, 0.0, 0.0, 0.5)
    high = R._count_drawn(1000.0, 0.0, 0.0, 0.99)
    assert 915 <= low <= 935 and 995 <= middle <= 1005 and 1065 <= high <= 1085, (low, middle, high)
    assert 900 <= R._count_drawn(1000.0, 50.0, 1.0, 0.5) <= 1100
    # ...and a count whose chance of nought a double holds draws as it always did
    assert R._count_drawn(2.5, 0.0, 0.0, 0.5) == 2.0


def test_no_count_model_is_kept_where_a_row_s_chance_of_nought_underflows() -> None:
    assert R._far_count([2.0, 1000.0], 0.0)
    assert not R._far_count([2.0, 400.0], 0.0)
    # ...a negative binomial's chance of nought, (shape / (shape + mean)) ** shape: about 1e-136 at a shape of 30 and
    # a mean of a million (held), about 1e-1057 at a shape of 300 (not)
    assert not R._far_count([2.0, 1e6], 30.0)
    assert R._far_count([2.0, 1e6], 300.0)
    assert not R._far_count([], 0.0)


# -- the in-file mutants -----------------------------------------------------------------------------------


def test_mutant_the_noughts_kept_reads_no_number_past_forty_characters(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(inside_text, "_noughts_dropped", lambda text: text)
    assert "201" not in inside_text.key_readings("201." + "0" * 37)


def test_mutant_any_window_narrows_writes_the_real_day(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(inside_dates, "WINDOW_LEAST_DAYS", 1)
    columns = _one_day()
    zone = inside_dates.build_zone(columns)
    day = parsing.days_from_civil(2023, 5, 17)
    written = inside_dates.write_dates(zone, len(columns["seen_at"]), seed=3,
                                       windows={"seen_at": (day, day)})["seen_at"]
    assert {cell[:10] for cell in written if cell} == {"2023-05-17"}
