"""Release 39's outside review (one pass, gpt-6-astra): the items fixed in its one fix round, each case red on its mutant.

1. A merged identity written anew (`inside_text._variant_of`) never reads as a real key of any record-number column:
   `11.2E+01` is `112` read as a number.
2. One capital word most reports open a line with, before a colon, is no heading kept as written: it may be the name
   of the clinician who signs them (`HEADINGS_LEAST`).
3. Every magnitude entry the zone makes is one its writer writes (more than six figures, a minus-signed exponent).
4. An empty column holds no spelling in the start-of-run check's glance (it had read as a spelling a row).
5. A number too small for a double is never written as one too large for it.
6. Two negative magnitudes stay two values.
7. A placeholder member is never dealt to a value the twin writes several ways (it would split that person).
8. A magnitude never equals a real one written another way (`1001e307` and `1.001E+310`).
9. The five checks' C4 counts apart only a twin cell written exactly as a placeholder (tests/test_twin_checks.py).
10. The health data zoo counts a placeholder's people by their merged keys (its harness, tests/health_zoo.py).
11. An event's time carries only its label's products of two main terms.
14. A placeholder's spellings are grouped without copying (no quadratic growth).
"""

from __future__ import annotations

import pathlib
import random
import types

import pytest

from synthtwin import inside_relations, inside_text, parsing, reading

ROWS = 20_000
FLOOR = 11


# -- item 1 ------------------------------------------------------------------------------------------------------


def _readings(cells: "list[str]") -> "set[str]":
    found: "set[str]" = set()
    for cell in cells:
        found |= set(inside_text.key_readings(cell))
    return found


def test_a_merged_identity_written_anew_never_reads_as_a_real_key_of_a_column_beside() -> None:
    persons = [row % 1000 for row in range(ROWS)]
    real = ["1.12E+05" if row % 2 == 0 else "12.2E+05" for row in range(ROWS)]
    entry = inside_text.entry_of(real, inside_text.MODE_IDENTIFIER, [], persons, FLOOR)
    assert entry is not None
    beside = ["111000" if row % 2 == 0 else "112" for row in range(ROWS)]
    guard = inside_text.entry_of(beside, inside_text.MODE_IDENTIFIER, [], list(range(ROWS)), FLOOR, None, False)
    assert guard is not None
    described = ["1.11E+05" if row % 2 == 0 else "11.1E+05" for row in range(ROWS)]
    held = _readings(real) | _readings(beside)
    for seed in range(12):
        twin = inside_text.write_column(inside_text.zone_of({"c": entry, "d": guard}), "c", described, seed)
        if twin is None:
            continue
        assert not [cell for cell in twin if set(inside_text.key_readings(cell)) & held], seed
        # ...and the two spellings stay one person
        assert len({parsing.merged_key(cell) for cell in twin}) == 1


# -- item 2 ------------------------------------------------------------------------------------------------------


def _reports(first: str, seed: int = 12) -> "list[str]":
    draw = random.Random(seed)
    return [f"{first}: XR CHEST {draw.randint(1, 3)} VIEWS\nNormal study {draw.randint(1, 40)}." for _row in range(ROWS)]


def _report_twin(real: "list[str]") -> "list[str]":
    entry = inside_text.entry_of(real, inside_text.MODE_DETAIL, [], [row % 1000 for row in range(ROWS)], FLOOR, None,
                                 True, True)
    assert entry is not None
    names: "dict[str, str]" = {}
    described = []
    for cell in real:
        if cell not in names:
            names[cell] = "!" + " " * 60 + "".join("abcdefghijklmnopqrstuvwxyz"[(len(names) // 26 ** k) % 26]
                                                   for k in range(4))
        described += [names[cell]]
    twin = inside_text.write_column(inside_text.zone_of({"report": entry}), "report", described, 5)
    assert twin is not None
    return twin


def test_one_capital_word_most_reports_open_with_is_not_kept_as_a_heading() -> None:
    twin = _report_twin(_reports("MORGAN"))
    assert not [cell for cell in twin if "MORGAN" in cell]


def test_two_headings_most_reports_open_lines_with_are_still_their_layout() -> None:
    draw = random.Random(4)
    real = [f"EXAM: XR CHEST {draw.randint(1, 3)} VIEWS\nIMPRESSION: Normal study {draw.randint(1, 40)}."
            for _row in range(ROWS)]
    twin = _report_twin(real)
    assert all(cell.startswith("EXAM: ") and "\nIMPRESSION: " in cell for cell in twin)


# -- items 3, 5, 6, 8 --------------------------------------------------------------------------------------------


def _described_magnitudes(real: "list[str]") -> "list[str]":
    names: "dict[str, str]" = {}
    out: "list[str]" = []
    for cell in real:
        if cell not in names:
            value = float(cell)
            sign = "-" if cell.startswith("-") else ""
            names[cell] = (f"{len(names):010d}" if value - value == 0.0 and value != 0.0
                           else f"{sign}{len(names) + 1:06d}e400")
        out += [names[cell]]
    return out


@pytest.mark.parametrize("before", [1, 2])
@pytest.mark.parametrize("after", [0, 3, 5, 6])
@pytest.mark.parametrize("sign", ["", "+", "-"])
def test_every_magnitude_entry_the_zone_makes_is_one_its_writer_writes(before: int, after: int, sign: str) -> None:
    draw = random.Random(before * 100 + after * 10 + len(sign))
    real = []
    for _row in range(2000):
        mantissa = f"{draw.randint(10 ** (before - 1), 10 ** before - 1)}" + (
            "." + f"{draw.randrange(10 ** after):0{after}d}" if after else "")
        exponent = draw.randint(300, 340) if sign != "-" else draw.randint(5, 40)
        real += [f"{mantissa}E{sign}{exponent}"]
    entry = inside_text.entry_of(real, inside_text.MODE_MAGNITUDE, [], None, FLOOR)
    if entry is None:
        return
    # never refused as damaged
    inside_text.write_column(inside_text.zone_of({"m": entry}), "m", _described_magnitudes(real), 3)


def test_a_column_holding_numbers_too_small_for_a_double_is_left_as_the_description_wrote_it() -> None:
    real = ["1.000E+400" if row % 2 == 0 else "1.002E+400" for row in range(15000)]
    real += ["1.000E-400" if row % 2 == 0 else "1.002E-400" for row in range(5000)]
    assert inside_text.entry_of(real, inside_text.MODE_MAGNITUDE, [], None, FLOOR) is None


def test_a_value_too_small_for_a_double_keeps_its_spelling() -> None:
    draw = random.Random(31)
    real = [f"{draw.uniform(1.0, 9.999):.3f}E+{draw.randint(310, 330)}" for _row in range(ROWS)]
    entry = inside_text.entry_of(real, inside_text.MODE_MAGNITUDE, [], None, FLOOR)
    assert entry is not None
    described = [f"{row % 50 + 1:06d}e400" if row % 4 else "0.2e-400" for row in range(ROWS)]
    twin = inside_text.write_column(inside_text.zone_of({"m": entry}), "m", described, 2)
    assert twin is not None
    assert [twin[row] for row in range(ROWS) if described[row] == "0.2e-400"] == ["0.2e-400"] * (ROWS // 4)


def test_two_negative_magnitudes_stay_two_values() -> None:
    real = ["-1.000E+310" if row % 2 == 0 else "-1.002E+310" for row in range(ROWS)]
    entry = inside_text.entry_of(real, inside_text.MODE_MAGNITUDE, [], None, FLOOR)
    assert entry is not None
    described = ["-000001e400" if row % 2 == 0 else "-000002e400" for row in range(ROWS)]
    written = 0
    for seed in range(40, 60):
        twin = inside_text.write_column(inside_text.zone_of({"m": entry}), "m", described, seed)
        assert twin is None or len(set(twin)) == 2, seed
        written += 0 if twin is None else 1
    assert written > 0


def test_a_magnitude_never_equals_a_real_one_written_another_way() -> None:
    real = ["1.000E+310" if row % 2 == 0 else "1.002E+310" for row in range(ROWS - 2)] + ["1001e307"] * 2
    entry = inside_text.entry_of(real, inside_text.MODE_MAGNITUDE, [], None, FLOOR)
    assert entry is not None
    described = ["000001e400" if row % 2 == 0 else "000002e400" for row in range(ROWS - 2)] + ["000003e400"] * 2
    for seed in range(2, 8):
        twin = inside_text.write_column(inside_text.zone_of({"m": entry}), "m", described, seed)
        assert twin is None or "1.001E+310" not in twin


# -- item 4 ------------------------------------------------------------------------------------------------------


def test_an_empty_column_holds_no_spelling(tmp_path) -> None:  # type: ignore[no-untyped-def]
    assert reading._spellings_estimated({}, 200, 200_000) == 0.0
    rows = "".join(f"{'blue' if k % 2 else 'red'},,\n" for k in range(400))
    table = tmp_path / "empty.csv"
    table.write_text("a,b,c\n" + rows, encoding="utf-8", newline="\n")
    seen = reading.glance(str(table))
    assert seen is not None
    assert [spellings for spellings, _width in seen.column_cells][1:] == [0.0, 0.0]


# -- item 7 ------------------------------------------------------------------------------------------------------


def test_a_member_is_never_dealt_to_a_value_the_twin_writes_several_ways() -> None:
    draw = random.Random(3)
    real = ["-1" if draw.random() < 0.02 else f"{100000 + draw.randrange(1500)}" for _row in range(6000)]
    entry = inside_text.entry_of(real, inside_text.MODE_IDENTIFIER, [], None, FLOOR)
    assert entry is not None and isinstance(entry["members"], dict)
    rows = int(f"{entry['members']['-1']}")
    # `900001` on exactly the member's rows and `0900001` (the same person) on eight more
    twin = [f"{500000 + row % 1500}" for row in range(6000 - rows - 8)] + ["900001"] * rows + ["0900001"] * 8
    zone = inside_text.zone_of({"c": entry})
    inside_text._entries(zone)["c"]["templates"] = {}
    dealt = inside_text.members_dealt(zone, "c", twin)
    assert dealt is not None and dealt.count("-1") > 0
    assert len({parsing.merged_key(cell) for cell in dealt}) == len({parsing.merged_key(cell) for cell in twin})
    assert dealt.count("900001") == rows and dealt.count("0900001") == 8


# -- item 10 -----------------------------------------------------------------------------------------------------


def test_the_zoo_counts_a_placeholder_s_people_by_their_merged_keys() -> None:
    import health_zoo as zoo

    # one person written eleven ways holds `-7` on eleven rows: one person, so `-7` is no placeholder
    persons = ["0" * k + "700001" for k in range(11)]
    assert zoo.placeholders(["-7"] * 11, persons) == frozenset()
    assert zoo.placeholders(["-7"] * 11, [f"{700001 + k}" for k in range(11)]) == frozenset({"-7"})


# -- item 11 -----------------------------------------------------------------------------------------------------


def test_an_event_s_time_takes_no_product_of_an_empty_state(monkeypatch: pytest.MonkeyPatch) -> None:
    made = inside_relations.Block((["prod", ["z", "x"], ["z", "y"]],), "x\x00y", "interaction")
    monkeypatch.setattr(inside_relations, "_interactions", lambda first, second, frames: made)
    main_of: "dict[str, inside_relations.Block | None]" = {
        "x": inside_relations.Block((["z", "x"],), "x", "main"), "y": inside_relations.Block((["z", "y"],), "y", "main")}
    frames = {"x": types.SimpleNamespace(kind=inside_relations.NUMBER),
              "y": types.SimpleNamespace(kind=inside_relations.NUMBER)}
    empty: "dict[str, object]" = {"terms": [["prod", ["state", "x", inside_relations.EMPTY], ["z", "y"]]]}
    assert inside_relations._label_products(empty, "label", main_of, frames) == ()  # type: ignore[arg-type]
    both: "dict[str, object]" = {"terms": [["prod", ["z", "x"], ["z", "y"]]]}
    assert inside_relations._label_products(both, "label", main_of, frames) == (made,)  # type: ignore[arg-type]


# -- item 14 -----------------------------------------------------------------------------------------------------


def test_a_placeholder_s_spellings_are_grouped_in_place() -> None:
    text = pathlib.Path(inside_text.__file__).read_text(encoding="utf-8")
    start = text.index("def members_dealt(")
    body = text[start:text.index("\ndef ", start + 1)]
    assert "merged_of[merged] += [text]" in body
    assert "else []) + [text]" not in body


# -- the 2,000,000-row proof of release 38: a layout the description counts in its commonest -----------------------


def test_a_value_written_wider_never_goes_into_a_layout_the_description_counted_in_another() -> None:
    """The proof's record numbers `C` and six, seven or eight figures: at 2,000,000 rows the six-figure layout is too
    small to name, so the description counts its rows in the commonest layout and validate counts them there too
    (rule A1). Its twin wrote the values of a crowded layout wider, and the zone put some of them into the six-figure
    template: 34,654 rows (1.7 per cent) too many in the commonest layout, validate MISSED. The same at 200,000 rows
    with a figure fewer: the twin now holds the description's own census (`inside_text._counted_elsewhere`)."""
    import collections

    rows = 200_000
    real = [f"C{10000 + 13 * row}" for row in range(rows)]
    entry = inside_text.entry_of(real, inside_text.MODE_IDENTIFIER, [], [row // 5 for row in range(rows)], FLOOR)
    assert entry is not None
    # the description's twin: the commonest published layout counting the five-figure rows (130,770), and the
    # six-figure layout's values written wider (nine figures), none a real key
    described = [f"C{3000000 + k}" for k in range(130_770)] + [f"C{900000000 + k}" for k in range(69_230)]
    twin = inside_text.write_column(inside_text.zone_of({"code": entry}), "code", described, 1)
    assert twin is not None
    convention = parsing.layout_convention(real[:5000])
    census = collections.Counter(parsing.layout_form(cell, convention) for cell in twin)
    assert census["@%%%%%%%"] == 130_770 and census["@%%%%%%"] == 69_230 and census["@%%%%%"] == 0
    assert not set(twin) & set(real)


def test_a_layout_counted_elsewhere_is_read_to_the_sampling_s_stride() -> None:
    """At 2,000,000 rows the templates' rows are read on 20,000 rows at an even stride of 100: the proof's six-figure
    template read 69,300 rows where its rows counted in the commonest layout came to 69,292 there. Within the stride
    times the templates it is the layout counted elsewhere; read on every row, only its exact rows are."""
    sampled = types.SimpleNamespace(entry={"read": 20_000, "values": 2_000_000})
    assert inside_text._counted_elsewhere(sampled, ["a", "b", "c"], {1, 2}, [69_300, 34_646, -69_292]) == {0}  # type: ignore[arg-type]
    whole = types.SimpleNamespace(entry={"read": 20_000, "values": 20_000})
    assert inside_text._counted_elsewhere(whole, ["a", "b", "c"], {1, 2}, [69_300, 34_646, -69_292]) == set()  # type: ignore[arg-type]
    assert inside_text._counted_elsewhere(whole, ["a", "b", "c"], {1, 2}, [6_924, 0, -6_924]) == {0}  # type: ignore[arg-type]
    # nothing where no worn template holds more twin rows than real ones
    assert inside_text._counted_elsewhere(sampled, ["a", "b", "c"], {1, 2}, [69_300, 34_646, 0]) == set()  # type: ignore[arg-type]


def test_the_verdict_never_says_between_columns_misses_are_among_a_count_that_leaves_them_out() -> None:
    """The 2,000,000-row proof of release 38: a twin drawn from the inside record counts its verdict from the single-
    column checks alone, so its report said "1 CHECKABLE OBLIGATION(S) WERE MISSED" and then "Of them, 31 are
    between-columns line(s)". The sentence now says how many were missed between columns and where, and no more."""
    from synthtwin import quality, validation

    census = validation.Census(held=2000, within_bound=0, authorized_deviation=0, withheld=5, missed=1, not_checkable=0)
    chain = validation.ChainLines(legends=(), totals=(), families=(), pairs=(), held=0, missed=31, withheld=15,
                                  not_checkable=0)
    text = "\n".join(quality._summary_lines(census, chain))
    assert "1 CHECKABLE OBLIGATION(S) WERE MISSED." in text
    assert "Between columns, 31 line(s) were MISSED, named in the section" in text
    assert "Of them" not in text


# -- the five checks' date line on a wearable series (lane STATS-G's spans by start, release 39's landing) -----------


def test_a_timeline_written_to_the_second_is_never_scaled_onto_its_start_s_span(monkeypatch: pytest.MonkeyPatch) -> None:
    """The health data zoo's wearable series (a stamp every seven seconds over a day and a half, a device's few rows
    spread over it): lane STATS-G's scaling kept each moment's minute and second of the hour, and its twin's stamps
    stood on real stamps of one to ten devices far past chance (the five checks' date line 6,415 per 10,000 against
    a fresh half's 5,906, allowed 6,204; release 38 5,604). A timeline whose gaps are written to the second is fitted
    as before (`inside_dates._to_the_second`); one written to the minute is scaled as lane STATS-G built it."""
    import health_zoo as zoo
    from synthtwin import inside_dates

    minute = 60 * inside_dates.TICKS
    assert inside_dates._to_the_second([0, 7 * inside_dates.TICKS, 3 * minute])
    assert not inside_dates._to_the_second([0, minute, 45 * minute, 24 * 60 * minute])
    header, rows = zoo.wearables(20_000, 7)
    person, stamp = header[0], header[1]  # the series' device and its stamp, as the zoo names them
    kept = {person: [row[0] for row in rows], stamp: [row[1] for row in rows]}
    zone = inside_dates.build_zone(kept, person)
    called: "list[int]" = []
    real_scaled = inside_dates._scaled_onto

    def counted(moments, target):  # type: ignore[no-untyped-def]
        called.append(1)
        return real_scaled(moments, target)

    monkeypatch.setattr(inside_dates, "_scaled_onto", counted)
    written = inside_dates.write_dates(zone, len(kept[person]), people=kept[person], given={}, seed=0)
    assert written[stamp] and not called
