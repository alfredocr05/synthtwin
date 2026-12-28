"""Record numbers written in their real layout, with numbers no real key holds (lane CAT-C).

The description keeps its twin's record numbers off the real by a place no
real key holds a character at, or, where the real keys fill a layout's
room, by writing them wider than the longest real one, so code checking a
key's layout failed on every row of the twin: sequential `M60000` to
`M79999` came out `M` and seven figures, nine-figure numbers with their
noughts as thirteen figures, `A` and seven figures as `Z9` and six, and
`1234567^^^HOSP^MR` as filler. The inside record (never leaving the
computer; Safe Harbor binds the twin alone) now keeps a filter of each
record-number column's real keys and each template's characters place by
place over every row, and the twin writes each key in its real layout --
its letters, width, marks, the noughts it opens with, the characters every
real key holds at a place, a check figure -- with a number no real key
holds, read as written, without its case, marks or leading noughts
(`parsing.merged_key`), or as a number (`1.71457E+09`).

Each case builds a made-up column, reads it into the zone as the describe
step does (`inside_text.entry_of`), and writes it again from a stand-in for
the description's twin written wider (`inside_text.write_column`). Each
guard has a mutant that turns its case red: the filter not read, a key
read as written alone, the layout widened everywhere, and the link reading
widths alone.
"""

from __future__ import annotations

import random
import re

import pytest

from synthtwin import cli, inside_links, inside_text, parsing

ROWS = 6000
FLOOR = 11


def _wider(cells: "list[str]") -> "list[str]":
    """A stand-in for the description's twin of a record-number column written wider: one value a real value, two
    figures longer than the longest, the rows sharing one as the real's do (no two of them one merged key)."""
    names: "dict[str, str]" = {}
    width = max(len(cell) for cell in cells) + 2
    out: "list[str]" = []
    for cell in cells:
        if cell not in names:
            names[cell] = f"{9 * 10 ** (width - 1) + len(names)}"
        out += [names[cell]]
    return out


def _zone(real: "list[str]", people: "list[int] | None" = None) -> "dict[str, object]":
    entry = inside_text.entry_of(real, inside_text.MODE_IDENTIFIER, [], people or list(range(len(real))), FLOOR)
    assert entry is not None and "filter" in entry
    return inside_text.zone_of({"c": entry})


def _written(real: "list[str]", people: "list[int] | None" = None, seed: int = 5) -> "list[str]":
    written = inside_text.write_column(_zone(real, people), "c", _wider(real), seed)
    assert written is not None
    return written


def _real_keys(real: "list[str]") -> "set[str]":
    found: "set[str]" = set()
    for cell in real:
        found |= set(inside_text.key_readings(cell))
    return found


def _no_twin_key_is_real(real: "list[str]", twin: "list[str]") -> None:
    held = _real_keys(real)
    assert not [cell for cell in twin if set(inside_text.key_readings(cell)) & held]
    assert not set(twin) & set(real)


def _sequential() -> "list[str]":
    return [f"M{60000 + row}" for row in range(ROWS)]


def _padded(seed: int = 1) -> "list[str]":
    draw = random.Random(seed)
    return [f"{draw.randint(1, 999999):09d}" for _row in range(ROWS)]


def _opening(seed: int = 2) -> "list[str]":
    draw = random.Random(seed)
    return [f"1{draw.randint(0, 4999):05d}" for _row in range(ROWS)]


# -- the real layout --------------------------------------------------------------------------------------


def test_sequential_keys_filling_their_room_are_written_at_the_real_width_and_none_is_real() -> None:
    real = _sequential()
    twin = _written(real)
    assert all(re.fullmatch(r"M\d{5}", cell) for cell in twin)
    assert len(set(twin)) == len(set(real))
    _no_twin_key_is_real(real, twin)


def test_record_numbers_keep_the_noughts_they_open_with() -> None:
    real = _padded()
    twin = _written(real)
    assert all(re.fullmatch(r"000\d{6}", cell) for cell in twin)
    assert len(set(twin)) == len(set(real))
    _no_twin_key_is_real(real, twin)


def test_a_figure_every_real_key_opens_with_stays() -> None:
    real = _opening()
    people = [int(cell) % 997 for cell in real]
    twin = _written(real, people)
    assert all(re.fullmatch(r"1\d{5}", cell) for cell in twin)
    # ...rows sharing a key share one key, and no two keys become one.
    pairs = {(old, new) for old, new in zip(_wider(real), twin)}
    assert len({old for old, _new in pairs}) == len(pairs) == len({new for _old, new in pairs})
    _no_twin_key_is_real(real, twin)


def test_a_letter_inside_a_run_of_hexadecimal_and_kept_words_and_marks_stand() -> None:
    draw = random.Random(3)
    real = [f"A{draw.randint(1000000, 1199999)}" for _row in range(ROWS)]
    twin = _written(real)
    assert all(re.fullmatch(r"A\d{7}", cell) for cell in twin)
    _no_twin_key_is_real(real, twin)
    listed = [f"{3000000 + draw.randint(0, 4999)}^^^HOSP^MR" for _row in range(ROWS)]
    twin = _written(listed)
    assert all(re.fullmatch(r"\d{7}\^\^\^HOSP\^MR", cell) for cell in twin)
    _no_twin_key_is_real(listed, twin)


def test_a_check_figure_is_computed_on_a_key_in_its_layout() -> None:
    def luhn(figures: str) -> str:
        total = 0
        for place, figure in enumerate(reversed(figures)):
            value = int(figure) * (2 if place % 2 == 0 else 1)
            total += value - 9 if value > 9 else value
        return figures + f"{(10 - total % 10) % 10}"

    real = [luhn(f"{300000000 + row * 7:09d}") for row in range(ROWS)]
    twin = _written(real)
    assert all(len(cell) == 10 and cell.startswith("3000") and luhn(cell[:-1]) == cell for cell in twin)
    _no_twin_key_is_real(real, twin)


def test_no_twin_key_is_a_real_one_written_another_way() -> None:
    # Three-figure keys fill 100 to 999, and keys of six figures open with three noughts: every six-figure key whose
    # last three figures are 100 to 999 IS a real key read as a number (`000201` is `201`), so none is written.
    draw = random.Random(4)
    real = [f"{key}" for key in range(100, 1000)] * 3 + [f"000{draw.randint(100, 999)}" for _row in range(2000)]
    twin = _written(real)
    assert all(re.fullmatch(r"\d{6}", cell) for cell in twin)
    _no_twin_key_is_real(real, twin)
    # ...and a key read as a number written with an exponent is one key with its figures.
    assert inside_text.key_readings("1.71457E+09") == ["171457e9", "1714570000"]
    assert inside_text.key_readings("000201") == ["201"]


def test_the_filter_never_misses_a_real_key_and_its_size_is_bounded() -> None:
    real = _padded(9)
    entry = inside_text.entry_of(real, inside_text.MODE_IDENTIFIER, [], list(range(ROWS)), FLOOR)
    assert entry is not None
    held = entry["filter"]  # type: ignore[index]
    assert all(inside_text.may_be_real(held, cell) for cell in real)  # type: ignore[arg-type]
    assert all(inside_text.may_be_real(held, cell.lstrip("0")) for cell in real)  # type: ignore[arg-type]
    draw = random.Random(10)
    alarms = sum(1 for _ in range(20000) if inside_text.may_be_real(held, f"{draw.randint(10 ** 11, 10 ** 12)}"))  # type: ignore[arg-type]
    assert alarms < 40
    assert int(held["bits"]) <= inside_text.KEY_FILTER_MOST  # type: ignore[index]


def test_an_older_record_without_the_filter_writes_as_before() -> None:
    real = _sequential()
    entry = inside_text.entry_of(real, inside_text.MODE_IDENTIFIER, [], list(range(ROWS)), FLOOR)
    assert entry is not None
    entry.pop("filter")
    for key in entry["templates"]:  # type: ignore[attr-defined]
        entry["templates"][key].pop("spread")  # type: ignore[index]
    assert inside_text.write_column(inside_text.zone_of({"c": entry}), "c", _wider(real), 5) is None


def test_a_value_written_wider_goes_back_only_where_its_layout_s_rows_stay_under_the_real_ones() -> None:
    # The description's twin wrote 5,700 keys in the real layout (a nine opening them, as its exclusion does) and 300
    # wider: the 300 go back into the layout, which the real fills on every row.
    real = _opening()
    described = [f"9{cell[1:]}" for cell in real[:5700]] + [f"{90000000 + row}" for row in range(300)]
    twin = inside_text.write_column(_zone(real), "c", described, 5)
    assert twin is not None and all(re.fullmatch(r"1\d{5}", cell) for cell in twin)
    _no_twin_key_is_real(real, twin)
    # A table whose six-figure keys stand on 5,700 rows beside 300 rows of a member `-1` the description publishes no
    # layout of: its twin writes the six figures on 5,950 rows and that member wider on 50; the 50 go to the member's
    # own layout, a made-up member (`-5`), never into the six figures, which hold no more rows than before.
    members = real[:5700] + ["-1"] * 300
    described = [f"9{cell[1:]}" for cell in real[:5950]] + ["9999999"] * 50
    twin = inside_text.write_column(_zone(members), "c", described, 5)
    assert twin is not None and "-1" not in twin
    assert sum(1 for cell in twin if re.fullmatch(r"-\d", cell)) == 50
    assert sum(1 for cell in twin if re.fullmatch(r"1\d{5}", cell)) == 5950
    # ...and where that member is one person's (no template of its own, every template worn), the same.
    people = list(range(5700)) + [5700] * 300
    twin = inside_text.write_column(_zone(members, people), "c", described, 5)
    assert twin is not None and twin.count("9999999") == 50


def test_mutant_values_written_wider_always_go_back_raise_a_layout_past_the_real(
        monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(inside_text, "_worn_room", lambda writer, keys, worn, counts: [10 ** 9 for _key in keys])
    real = _opening()
    members = real[:5700] + ["-1"] * 300
    described = [f"9{cell[1:]}" for cell in real[:5950]] + ["9999999"] * 50
    twin = inside_text.write_column(_zone(members), "c", described, 5)
    assert twin is not None and twin.count("9999999") < 50


# -- a keyed value column's key blocks held as record numbers ---------------------------------------------


def _charted(seed: int = 11) -> "tuple[list[str], list[str]]":
    """A long flowsheet: a pressure `120/80` under `BP`, whole numbers under the other keys."""
    draw = random.Random(seed)
    keys: "list[str]" = []
    values: "list[str]" = []
    for _row in range(ROWS):
        key = draw.choice(("BP", "Pulse", "Resp"))
        keys += [key]
        values += [f"{draw.randint(95, 165)}/{draw.randint(55, 100)}" if key == "BP" else f"{draw.randint(10, 120)}"]
    return keys, values


def _keyed_twin(keys: "list[str]", values: "list[str]") -> "tuple[list[str], list[str] | None]":
    entry = inside_text.keyed_entry(values, keys, {"bp"}, [], None, FLOOR)
    assert entry is not None and set(entry["levels"]) == {"bp"}  # type: ignore[arg-type]
    entry["key"] = "flo_row"
    # The description's twin as it writes a block it holds as record numbers: a filler a row, the other rows numbers.
    described = [f"!  {90000000 + at}" if key == "BP" else value for at, (key, value) in enumerate(zip(keys, values))]
    return described, inside_text.write_keyed(inside_text.zone_of({"flo_value": entry}), "flo_value", described, keys, 5)


def test_a_key_block_held_as_record_numbers_is_written_in_its_real_layout_and_the_other_keys_stand() -> None:
    keys, values = _charted()
    described, twin = _keyed_twin(keys, values)
    assert twin is not None
    real_pressures = {value for key, value in zip(keys, values) if key == "BP"}
    for key, old, new in zip(keys, described, twin):
        if key == "BP":
            assert re.fullmatch(r"\d{2,3}/\d{2,3}", new) and new not in real_pressures
        else:
            assert new == old
    assert len({new for key, new in zip(keys, twin) if key == "BP"}) == len({old for key, old in zip(keys, described)
                                                                             if key == "BP"})


def test_mutant_held_key_blocks_not_written_keep_their_filler(monkeypatch: pytest.MonkeyPatch) -> None:
    keys, values = _charted()
    entry = inside_text.keyed_entry(values, keys, {"bp"}, [], None, FLOOR)
    assert entry is not None
    entry["key"] = "flo_row"
    described = [f"!  {90000000 + at}" if key == "BP" else value for at, (key, value) in enumerate(zip(keys, values))]
    monkeypatch.setattr(inside_text, "_level_rows", lambda key_cells, levels: {})
    twin = inside_text.write_keyed(inside_text.zone_of({"flo_value": entry}), "flo_value", described, keys, 5)
    assert twin is None


# -- the link reads the filters --------------------------------------------------------------------------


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


def test_a_twin_keyed_in_its_real_layout_links_where_the_filters_clear_its_keys() -> None:
    draw = random.Random(7)
    cohort_real = [f"P{key}" for key in draw.sample(range(1000000, 10000000), 3000)]
    child_real = [key for key in cohort_real[:2000] for _ in range(2)]
    zone = _links_zone(cohort_real)
    cohort_twin = _written(cohort_real)
    person = {key: at for at, key in enumerate(cohort_real)}
    child_twin = _written(child_real, [person[key] for key in child_real])
    here = inside_text.key_filter_of(_zone(child_real, [person[key] for key in child_real]), "c")
    there = inside_text.key_filter_of(_zone(cohort_real), "c")
    columns = {"person_key": cohort_twin, "flag": ["Y" if at % 3 else "N" for at in range(len(cohort_twin))]}
    # Read by widths alone (a record holding no filter), no key of the cohort's twin clears this table's bound.
    alone = inside_links.link(zone, child_twin, columns, 0, 9, "orders-profile.json", 9)
    assert alone.refused == inside_links.REFUSED_NOT_WIDER
    linked = inside_links.link(zone, child_twin, columns, 0, 9, "orders-profile.json", 9, here, there)
    assert linked.refused == "" and linked.found > 0
    assert all(re.fullmatch(r"P\d{7}", cell) for cell in linked.cells)
    _no_twin_key_is_real(cohort_real + child_real, linked.cells)


# -- the mutants -----------------------------------------------------------------------------------------


def test_mutant_the_filter_not_read_writes_real_keys(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(inside_text, "may_be_real", lambda written, text: False)
    real = _sequential()
    twin = _written(real)
    assert set(twin) & set(real)


def test_mutant_a_key_read_as_written_alone_lets_a_real_key_written_another_way_in(
        monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(inside_text, "key_readings", lambda text: [text])
    draw = random.Random(4)
    real = [f"{key}" for key in range(100, 1000)] * 3 + [f"000{draw.randint(100, 999)}" for _row in range(2000)]
    twin = _written(real)
    held = {parsing.merged_key(cell) for cell in real}
    assert [cell for cell in twin if parsing.merged_key(cell) in held]


def test_mutant_every_place_widened_loses_the_layout(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(inside_text, "LAYOUT_ROOM", 10 ** 30)
    twin = _written(_padded())
    assert not all(re.fullmatch(r"000\d{6}", cell) for cell in twin)
    twin = _written(_opening(), [at % 997 for at in range(ROWS)])
    assert not all(re.fullmatch(r"1\d{5}", cell) for cell in twin)


def test_mutant_the_link_reading_widths_alone_refuses_a_twin_in_its_real_layout(
        monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(inside_links, "_clears", lambda key, bound, real: bound > 0 and len(parsing.merged_key(key)) >= bound)
    draw = random.Random(7)
    cohort_real = [f"P{key}" for key in draw.sample(range(1000000, 10000000), 3000)]
    child_real = [key for key in cohort_real[:2000] for _ in range(2)]
    zone = _links_zone(cohort_real)
    cohort_twin = _written(cohort_real)
    person = {key: at for at, key in enumerate(cohort_real)}
    child_twin = _written(child_real, [person[key] for key in child_real])
    here = inside_text.key_filter_of(_zone(child_real, [person[key] for key in child_real]), "c")
    columns = {"person_key": cohort_twin, "flag": ["Y" if at % 3 else "N" for at in range(len(cohort_twin))]}
    linked = inside_links.link(zone, child_twin, columns, 0, 9, "orders-profile.json", 9, here, None)
    assert linked.refused or not linked.found


def test_the_record_reads_which_key_blocks_the_description_holds_as_record_numbers() -> None:
    from synthtwin import cli

    held = {"role": "identifier", "structural_role": "identifier"}
    document = {"columns": [
        {"name": "flo_row", "role": "categorical"},
        {"name": "flo_value", "role": "empty", "by_key": {"key": "flo_row", "key_blocks": [
            {"key": "bp", "block": held},
            {"key": "pulse", "block": {"role": "count"}},
            {"key": "age", "block": dict(held, top_coded=90, top_coded_year=1936)},
        ]}},
    ]}
    assert cli._key_blocks_held_as_record_numbers(document) == {"flo_value": ("flo_row", {"bp"})}
    # ...and a held block of numbers (a test's results held for want of an answer) keeps its rows as the other zones
    # drew them: written anew they would part from the numeric copy of the result beside them.
    draw = random.Random(17)
    keys = ["BP", "CRP"] * 300
    values = [f"{draw.randint(90, 180)}/{draw.randint(50, 110)}" if key == "BP" else f"{draw.randint(1, 999) / 10}"
              for key in keys]
    assert cli._levels_allowed(None, values, keys, {"bp", "crp"}) == {"bp"}


# -- no name kept as written ------------------------------------------------------------------------------


def _signed(seed: int = 12) -> "list[str]":
    draw = random.Random(seed)
    readers = ("Alan Brooks", "Maria Chen", "Samuel Ortiz", "Helen Novak")
    return [f"EXAM: XR CHEST {draw.randint(1, 3)} VIEWS\nIMPRESSION: Normal study.\nSigned by: Dr. {draw.choice(readers)}"
            for _row in range(ROWS)]


def test_a_column_of_words_held_as_record_numbers_keeps_the_rules_it_had() -> None:
    real = _signed()
    entry = inside_text.entry_of(real, inside_text.MODE_IDENTIFIER, [], list(range(ROWS)), FLOOR)
    assert entry is not None and "filter" not in entry


def _named_keys(seed: int = 13) -> "list[str]":
    draw = random.Random(seed)
    return [f"{draw.choice(('Brooks', 'Chen', 'Ortiz', 'Novak'))}-{draw.randint(0, 99999):05d}" for _row in range(ROWS)]


def test_a_template_keeping_a_name_as_written_is_never_drawn_in_by_its_layout() -> None:
    # ...the column is left as the description's twin wrote it, off the real by its own construction.
    real = _named_keys()
    twin = inside_text.write_column(_zone(real), "c", _wider(real), 5)
    assert twin is None


def test_mutant_a_name_kept_as_written_reaches_the_twin(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(inside_text, "_laid_literals", lambda key: True)
    twin = _written(_named_keys())
    assert [cell for cell in twin if re.search(r"Brooks|Chen|Ortiz|Novak", cell)]


def test_a_street_s_words_and_a_capitalised_word_are_no_record_number_s_letters() -> None:
    key = inside_text._run_key(inside_text.run_tokens("12 OAK ST", "plain"), {"OAK", "ST"})[0]
    assert not inside_text._laid_literals(key)
    key = inside_text._run_key(inside_text.run_tokens("12 Oak", "plain"), {"Oak"})[0]
    assert not inside_text._laid_literals(key)
    for kept, cell in (({"HOSP", "MR"}, "3003211^^^HOSP^MR"), ({"DEV"}, "DEV-0211"), ({"E"}, "1.71457E+09"),
                       ({"rec"}, "rec-0007"), ({"M"}, "M60000")):
        assert inside_text._laid_literals(inside_text._run_key(inside_text.run_tokens(cell, "plain"), kept)[0]), cell


# -- a Safe Harbor element the description holds as record numbers keeps off its layout ------------------


def test_a_date_a_place_or_a_telephone_number_held_as_record_numbers_is_not_written_by_its_layout() -> None:
    from synthtwin import cli

    draw = random.Random(14)
    births = [f"{draw.randint(1925, 1960)}-{draw.randint(1, 12):02d}-{draw.randint(1, 28):02d}" for _row in range(400)]
    assert not cli._layout_allowed("dob_iso", {"role": "identifier"}, births)
    assert not cli._layout_allowed("dob", {"role": "identifier", "made_up_years": [[2028, 2107]]}, _sequential())
    # ...a column the description holds as dates is kept off its layout by its block alone, whatever its name says
    # (release 38's landing: `dob` is also a dated name, so the block's own reading had no case of its own).
    assert cli._layout_allowed("visit_ref", {"role": "identifier"}, _sequential())
    assert not cli._layout_allowed("visit_ref", {"role": "identifier", "made_up_years": [[2028, 2107]]}, _sequential())
    assert not cli._layout_allowed("visit_ref", {"role": "identifier", "time_grain": "month"}, _sequential())
    assert not cli._layout_allowed("zip5", {"role": "identifier"}, [f"{draw.randint(10000, 99999)}" for _ in range(400)])
    assert not cli._layout_allowed("home_town", {"role": "identifier"}, ["Alderford", "Brookmere"] * 200)
    phones = [f"({draw.randint(200, 999)}) {draw.randint(200, 999)}-{draw.randint(0, 9999):04d}" for _row in range(400)]
    assert not cli._layout_allowed("contact", {"role": "identifier"}, phones)
    socials = [f"{draw.randint(100, 899)}-{draw.randint(10, 99)}-{draw.randint(1000, 9999)}" for _row in range(400)]
    assert not cli._layout_allowed("member_ref", {"role": "identifier"}, socials)
    # ...an Excel day count (44927 is 1 January 2023): drawn in its layout it would be a made-up date in the real years.
    serials = [f"{draw.randint(44927, 45657)}" for _row in range(400)]
    assert not cli._layout_allowed("case_date_serial", {"role": "identifier"}, serials)
    assert not cli._layout_allowed("admit_ts", {"role": "identifier"}, [f"{1700000000 + row}" for row in range(400)])
    assert cli._layout_allowed("case_ref", {"role": "identifier"}, serials)
    for name, cells in (("isolate_id", _sequential()), ("record_no", _padded()), ("durable_key", _opening())):
        assert cli._layout_allowed(name, {"role": "identifier"}, cells), name


def test_a_birth_date_column_held_as_record_numbers_keeps_no_filter_and_its_rows_stay() -> None:
    draw = random.Random(15)
    births = [f"{draw.randint(1925, 1960)}-{draw.randint(1, 12):02d}-{draw.randint(1, 28):02d}" for _row in range(ROWS)]
    entry = inside_text.entry_of(births, inside_text.MODE_IDENTIFIER, [], list(range(ROWS)), FLOOR, None, False)
    assert entry is not None and "filter" not in entry and "guard" in entry
    assert not inside_text.laid_out(inside_text.zone_of({"c": entry}), "c")
    # ...the description's twin's made-up years stand: nothing is written in the real years.
    described = [f"{2028 + at % 80}-{1 + at % 12:02d}-{1 + at % 28:02d}" for at in range(ROWS)]
    twin = inside_text.write_column(inside_text.zone_of({"c": entry}), "c", described, 5)
    assert twin is None or not [cell for cell in twin if cell[:2] == "19"]


def test_mutant_the_safe_harbor_guard_off_writes_birth_years_past_89(monkeypatch: pytest.MonkeyPatch) -> None:
    draw = random.Random(15)
    births = [f"{draw.randint(1925, 1960)}-{draw.randint(1, 12):02d}-{draw.randint(1, 28):02d}" for _row in range(ROWS)]
    entry = inside_text.entry_of(births, inside_text.MODE_IDENTIFIER, [], list(range(ROWS)), FLOOR, None, True)
    assert entry is not None
    described = [f"{2028 + at % 80}-{1 + at % 12:02d}-{1 + at % 28:02d}" for at in range(ROWS)]
    twin = inside_text.write_column(inside_text.zone_of({"c": entry}), "c", described, 5)
    assert twin is not None and [cell for cell in twin if "1925" <= cell[:4] <= "1934"]


def test_a_member_that_is_its_census_alone_is_written_off_its_real_spellings() -> None:
    # A key column's -1 and -2 members, 300 rows of many people: the description's twin writes them as numbers no real
    # cell can be (`440662e4`, read by an analyst's reader as a fraction); here they keep their layout, a minus and one
    # figure, and are no real member.
    real = _opening()
    members = real[:5700] + ["-1"] * 150 + ["-2"] * 150
    described = [f"9{cell[1:]}" for cell in real[:5700]] + ["440662e4"] * 150 + ["738886e6"] * 150
    twin = inside_text.write_column(_zone(members), "c", described, 5)
    assert twin is not None
    assert all(re.fullmatch(r"1\d{5}", cell) for cell in twin[:5700])
    rest = set(twin[5700:])
    assert len(rest) == 2 and all(re.fullmatch(r"-\d", cell) for cell in rest) and not rest & {"-1", "-2"}


def test_mutant_a_census_alone_drawn_from_its_census_keeps_the_fraction(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(inside_text, "_dealt_census", lambda slots, place: "census" in slots[place])
    real = _opening()
    members = real[:5700] + ["-1"] * 150 + ["-2"] * 150
    described = [f"9{cell[1:]}" for cell in real[:5700]] + ["440662e4"] * 150 + ["738886e6"] * 150
    twin = inside_text.write_column(_zone(members), "c", described, 5)
    assert twin is not None and "440662e4" in twin


# -- words the description holds as record numbers, written as a person's details at their real lengths -------


def _held_report_twin() -> "tuple[list[str], list[str]]":
    real = _signed()
    entry = inside_text.entry_of(real, inside_text.MODE_DETAIL, [], list(range(ROWS)), FLOOR, None, True, True)
    assert entry is not None and "real_lengths" in entry
    # The description's twin of a column it holds as record numbers: filler of one length, a value a real value.
    names: "dict[str, str]" = {}
    described = []
    for cell in real:
        if cell not in names:
            names[cell] = "!" + " " * 300 + "".join("abcdefghijklmnopqrstuvwxyz"[(len(names) // 26 ** k) % 26] for k in range(4))
        described += [names[cell]]
    twin = inside_text.write_column(inside_text.zone_of({"report": entry}), "report", described, 5)
    assert twin is not None
    return real, twin


def test_a_report_held_as_record_numbers_keeps_its_lines_and_real_lengths_and_no_real_word_but_its_layout_s() -> None:
    real, twin = _held_report_twin()
    assert inside_text.wordy(real)
    assert all("\n" in cell for cell in twin)
    lengths = sorted(len(cell) for cell in twin)
    real_lengths = sorted(len(cell) for cell in real)
    assert abs(lengths[len(lengths) // 2] - real_lengths[len(real_lengths) // 2]) <= 3
    assert not set(twin) & set(real)
    assert not [cell for cell in twin if re.search(r"Brooks|Chen|Ortiz|Novak|Alan|Maria|Samuel|Helen", cell)]
    real_words = {word for cell in real for word in re.findall(r"[A-Za-z]+", cell)}
    twin_words = {word for cell in twin for word in re.findall(r"[A-Za-z]+", cell)}
    # ...its headings are its layout (lane CAT-D, `_heading_at`): `EXAM:` and `IMPRESSION:` open their lines as written.
    headings = {"EXAM", "IMPRESSION"}
    assert twin_words & real_words <= {word for word in real_words
                                       if word.lower() in inside_text.DETAIL_VOCABULARY} | headings
    assert all(cell.startswith("EXAM: ") and "\nIMPRESSION: " in cell for cell in twin)
    assert len(set(twin)) == len(set(real))


def test_mutant_no_heading_read_makes_up_the_report_s_headings(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(inside_text, "_heading_at", lambda tokens, at: False)
    with pytest.raises(AssertionError):
        test_a_report_held_as_record_numbers_keeps_its_lines_and_real_lengths_and_no_real_word_but_its_layout_s()


def test_a_heading_is_capitals_opening_a_line_before_a_colon() -> None:
    tokens = inside_text.dated(inside_text.word_tokens("EXAM: CT\nSeen: no\nNOTE BROOKS: x\nIMPRESSION:"))
    assert [tokens[at][1] for at in range(len(tokens)) if inside_text._heading_at(tokens, at)] == ["EXAM", "IMPRESSION"]


def test_mutant_a_held_report_s_real_lengths_not_read_keeps_the_filler(monkeypatch: pytest.MonkeyPatch) -> None:
    real = _signed()
    entry = inside_text.entry_of(real, inside_text.MODE_DETAIL, [], list(range(ROWS)), FLOOR, None, True, True)
    assert entry is not None
    entry.pop("real_lengths")
    described = ["!" + " " * 300 + f"{at:x}" for at in range(len(real))]
    twin = inside_text.write_column(inside_text.zone_of({"report": entry}), "report", described, 5)
    assert twin is None or not all("\n" in cell for cell in twin)


def test_the_record_writes_a_column_of_words_held_as_record_numbers_as_a_person_s_details() -> None:
    from synthtwin import cli

    assert cli._held_as_words(inside_text.MODE_IDENTIFIER, _signed())
    assert not cli._held_as_words(inside_text.MODE_IDENTIFIER, _sequential())
    assert not cli._held_as_words(inside_text.MODE_FREE, _signed())


def test_a_member_s_layout_takes_no_more_rows_than_its_real_ones() -> None:
    # Six-figure keys on 5,700 rows and two members on 300; the description's twin writes 5,400 six-figure rows
    # in the layout and three values elsewhere (the two members and a crowded six-figure key, 300 rows): the members'
    # layout takes its 300 real rows, the third value goes back to the six figures, so each layout holds the real count.
    # (The zoo's numbers: the crowded key, of figures alone, goes back to the figures; each member, written by the
    # description's twin as no figures alone, to the members' layout -- a value's own class first.)
    real = _opening()
    members = real[:5421] + ["-1"] * 290 + ["-2"] * 289
    described = ([f"9{cell[1:]}" for cell in real[:5098]] + ["9999990"] * 323 + ["440662e4"] * 290
                 + ["738886e6"] * 289)
    twin = inside_text.write_column(_zone(members), "c", described, 5)
    assert twin is not None
    assert sum(1 for cell in twin if re.fullmatch(r"1\d{5}", cell)) == 5421
    assert sum(1 for cell in twin if re.fullmatch(r"-\d", cell)) == 579
    _no_twin_key_is_real(members, twin)


def test_a_token_is_no_word_and_a_chart_link_keeps_the_rules_it_had() -> None:
    import base64

    draw = random.Random(16)
    tokens = [base64.b64encode(bytes(draw.getrandbits(8) for _ in range(24))).decode("ascii") for _ in range(400)]
    assert not inside_text.wordy(tokens)
    assert inside_text.wordy(_signed())
    links = [f"https://records.example.org/chart/P{4000000 + row:07d}/{draw.randint(100000, 999999)}" for row in range(ROWS)]
    entry = inside_text.entry_of(links, inside_text.MODE_IDENTIFIER, [], list(range(ROWS)), FLOOR)
    assert entry is not None and "filter" in entry
    zone = inside_text.zone_of({"c": entry})
    assert not inside_text.laid_out(zone, "c")
    assert inside_text.laid_out(_zone(_sequential()), "c")


# -- off the real keys of EVERY record-number column of the table ------------------------------------------


def _kept_off(real: "list[str]") -> "dict[str, object]":
    """A column of record numbers the description holds but the zone keeps off its real layout (a Safe Harbor element,
    `cli._layout_allowed`): its entry holds the filter of its real keys as a guard alone."""
    entry = inside_text.entry_of(real, inside_text.MODE_IDENTIFIER, [], list(range(len(real))), FLOOR, None, False)
    assert entry is not None and "filter" not in entry and "guard" in entry
    return entry


def _held_by(real: "list[str]", twin: "list[str]") -> "list[str]":
    held = _real_keys(real)
    return [cell for cell in twin if set(inside_text.key_readings(cell)) & held]


def test_a_key_written_in_its_layout_is_no_real_key_of_a_column_kept_off_its_layout() -> None:
    # Four-figure keys 1000-1299 beside a column kept off its layout whose real keys are 1300-1999: every free key
    # opening with the real `1` is the other column's, so the twin's keys open with another figure.
    real = [f"{1000 + row % 300}" for row in range(ROWS)]
    other = [f"{1300 + row % 700}" for row in range(ROWS)]
    entry = inside_text.entry_of(real, inside_text.MODE_IDENTIFIER, [], list(range(ROWS)), FLOOR)
    assert entry is not None
    zone = inside_text.zone_of({"c": entry, "d": _kept_off(other)})
    twin = inside_text.write_column(zone, "c", _wider(real), 5)
    assert twin is not None and len(set(twin)) == len(set(real))
    _no_twin_key_is_real(real, twin)
    assert not _held_by(other, twin)


def test_a_value_left_as_written_is_written_anew_where_it_may_be_a_real_key_of_another_column() -> None:
    # Two layouts both worn by the description's twin with 50 rows of room each, and a value it wrote wider on 100
    # rows (`45931`): no layout has room, so it would stay as written -- but it is a real key of the column beside.
    real = [f"{1000 + row % 2850}" for row in range(5700)] + [f"A{100 + row % 150}" for row in range(300)]
    described = ([f"{6000 + row % 2825}" for row in range(5650)] + [f"A{500 + row % 125}" for row in range(250)]
                 + ["45931"] * 100)
    other = [f"{45000 + row % 1000}" for row in range(ROWS)]
    entry = inside_text.entry_of(real, inside_text.MODE_IDENTIFIER, [], list(range(ROWS)), FLOOR)
    assert entry is not None
    twin = inside_text.write_column(inside_text.zone_of({"c": entry, "d": _kept_off(other)}), "c", described, 5)
    assert twin is not None and "45931" not in twin
    assert not _held_by(other, twin)
    _no_twin_key_is_real(real, twin)


def test_a_column_already_in_its_layout_is_read_against_the_filters_past_its_first_rows() -> None:
    # The description's twin writes every key in the real layout, off the column's own real keys; its rows past the
    # first 2,000 hold 7500-7999, the column beside's real keys: the column is written anew, not left as it is.
    real = [f"{1000 + row % 3000}" for row in range(ROWS)]
    described = [f"{5000 + row % 3000}" for row in range(ROWS)]
    other = [f"{7500 + row % 500}" for row in range(ROWS)]
    entry = inside_text.entry_of(real, inside_text.MODE_IDENTIFIER, [], list(range(ROWS)), FLOOR)
    assert entry is not None
    alone = inside_text.write_column(inside_text.zone_of({"c": entry}), "c", described, 5)
    assert alone is None  # ...by itself the column already stands in its layout, off its own real keys
    twin = inside_text.write_column(inside_text.zone_of({"c": entry, "d": _kept_off(other)}), "c", described, 5)
    assert twin is not None and not _held_by(other, twin)
    _no_twin_key_is_real(real, twin)


def test_a_value_no_template_has_a_fresh_key_for_is_drawn_again_where_it_may_be_a_real_key_of_another_column() -> None:
    # Every key of one and two figures is real, so no template has a fresh key; the description's twin wrote its
    # values wider (`9000`-`9098`), and the column beside holds `9000`-`9099` as its real keys.
    real = [f"{1 + row % 99}" for row in range(ROWS)]
    other = [f"{9000 + row % 100}" for row in range(ROWS)]
    entry = inside_text.entry_of(real, inside_text.MODE_IDENTIFIER, [], list(range(ROWS)), FLOOR)
    assert entry is not None
    described = _wider(real)
    assert set(described) <= set(other)
    twin = inside_text.write_column(inside_text.zone_of({"c": entry, "d": _kept_off(other)}), "c", described, 5)
    assert twin is not None and not _held_by(other, twin)
    assert len(set(twin)) == len(set(real))
    _no_twin_key_is_real(real, twin)


def test_e_mail_addresses_held_as_identifiers_stay_e_mail_addresses() -> None:
    """A column of e-mail addresses answered as the person's own (this version asks) is written as addresses, none of them
    real and no name in one a real one (plan P4-D762). Red where it is written as a record number: the zone then leaves the
    description's own signs."""
    draw = random.Random(762)
    first, last = ["priya", "mateo", "fatima", "arjun", "clara", "diego"], ["boateng", "clarke", "petrova", "duarte", "chen"]
    real = [f"{draw.choice(first)}.{draw.choice(last)}{draw.randint(1, 999)}@example.org" for _row in range(3_000)]
    persons = list(range(len(real)))
    assert cli._held_as_words(inside_text.MODE_IDENTIFIER, real)
    assert not cli._held_as_words(inside_text.MODE_FREE, real)
    assert not cli._held_as_words(inside_text.MODE_IDENTIFIER, [f"MR{row:07d}" for row in persons])
    assert not cli._held_as_words(inside_text.MODE_IDENTIFIER, [f"MR{row:07d}" for row in persons] + real)
    entry = inside_text.entry_of(real, inside_text.MODE_DETAIL, [], persons, 11, held_words=True)
    assert entry is not None
    names = {value: f"!{place:x}" + "~" * 22 for place, value in enumerate(dict.fromkeys(real))}
    twin = inside_text.write_column(inside_text.zone_of({"email": entry}), "email", [names[value] for value in real], 3)
    assert twin is not None
    assert all(cli._an_email_address(cell) for cell in twin)
    assert not {cell.split("@")[0] for cell in twin} & {cell.split("@")[0] for cell in real}
    assert not [cell for cell in twin if set(re.split(r"[^a-z]+", cell.split("@")[0])) & set(first + last)]
    assert len(set(twin)) == len(set(real))
