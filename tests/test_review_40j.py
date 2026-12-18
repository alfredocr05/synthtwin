"""Release 40j's outside review (one pass on the merged head of lanes MULTIROW-1 and ZIPAGE-1): its six items.

THE REVIEW (gpt-6-astra, ultra; REJECT, six items), each built here as its verdict builds it, on a table of 1,000
people of 20 rows each described under the command's rules (`top_code`, the person column named, the question
collectors given), or on the function it names:

1. A column of ages under a name the age reach reads as a count (`num_adm`, read so since release 40f) was held whole
   by the count in people; banded, it published every age eleven people hold, past 89 too (2,653 twin cells past 89
   at seed 0). `profile._ages_past_89_to_band` keeps such a column out of the bands where it carries no top code --
   since the owner's ruling of 2026-12-14, which reads such a name with its values, where its age question is
   answered `no`; unanswered, its ages are top-coded at 90 and its bands publish none past 90.
2. A column the five signs read as ZIP codes, its ZIP question answered `no`, was held whole by the count in people;
   banded, its common real codes were published (12,666 twin cells of real codes). `profile._zip_codes_to_band` keeps a
   column named for a place, or read as ZIP codes by its values, out of the bands whatever was answered.
3. A band was written as a declared spelling of nothing its column never held (`150.0`), so 240 measurements became
   missing cells and the real table missed its own description. `taxonomy.reads_as_no_value` is asked of every cell a
   band writes, bare or between its own text.
4. `taxonomy.ages_by_their_values` dropped the numbers past 125 before its test of the tail, so a visit count of 20
   to 100 with a twentieth of its rows at 150 read as ages and was capped at 90. Numbers past the ceiling count against
   the tail now, a placeholder (`999`) set aside as the age reach sets one aside.
5. A band of four spellings near 10**29 searched one integer at a time through trillions of candidates one float
   blocks. The search stops after the band's own values, its spellings of nothing and `_BAND_SEARCH_SPARE` more.
6. An open last band took the bands before it one copy at a time, quadratic in the different values. It takes them
   in one merge.

And the landing's own finding, read by its first whole suite: the validator banded again, in its own people, a twin
written from the description's own banded cells, so a band value two of its rows put on one person was held by ten
and joined to its neighbour, and the twin missed its own description (`tests/test_held_dates_calendar_zoo.py`'s table
of day numbers). `validation.banded_here` bands only a file holding more different values than the description
publishes, as the table it was written from always does.

Each case is red on its mutant, named in its docstring (the merged head's own code, `583c8172`, reads every one of
them red). Every table is invented here, at run time; nothing is committed. COUNTS ONLY.
"""

from __future__ import annotations

import contextlib
import io
import pathlib
import time

import pytest

import test_levels_few_people_hold as pl
import test_multirow_bands as mb
from synthtwin import cli, contract, profile, taxonomy, validation

_BANDED = taxonomy.rendered(taxonomy.EVIDENCE_BANDED_IN_PEOPLE, ())
_PEOPLE = 1000
_ROWS_EACH = 20


def _described(
    columns: "dict[str, list[str]]", settings: "taxonomy.Settings | None" = None, **more: object
) -> "dict[str, object]":
    """The table described under the command's rules with `patient_key` named the person and the collectors given."""
    return profile.build_document(  # type: ignore[no-any-return]
        pl._pool_table(columns),
        settings if settings is not None else taxonomy.Settings(person_columns=("patient_key",)),
        ["patient_key"],
        subjects=["patient_key"],
        top_code=True,
        five_figures=[],
        ages_held=[],
        harbor_reasons={},
        **more,  # type: ignore[arg-type]
    )


def _a_value_a_person(value_of: "dict[int, str]", default: "str | None" = None) -> "dict[str, list[str]]":
    """1,000 people of 20 rows, each person's one value on all of its rows."""
    person: "list[str]" = []
    cells: "list[str]" = []
    for who in range(_PEOPLE):
        value = value_of[who] if who in value_of else default
        assert value is not None
        for _row in range(_ROWS_EACH):
            person += [f"{100000 + who}"]
            cells += [value]
    return {"patient_key": person, "v": cells}


def _published(block: "dict[str, object]") -> "list[float]":
    return sorted(profile._published_in(block, True).numbers)


def test_item_1_ages_under_a_count_name_are_never_banded_past_89() -> None:
    """`num_adm`: five people `10.5`, the others `20 + p % 81` (ages 20 to 100, twelve people a value). Answered `no`
    to its age question it carries no top code, is not banded and publishes no number past 89; the bands' own test for
    such a column reads it. Unanswered, since the owner's ruling of 2026-12-14 reads `num_` with its values, its ages
    are top-coded at 90 (release 40j read it as a count and held it whole), and its bands publish no number past 90,
    90 itself meaning 90 or older.

    MUTANTS: `_ages_past_89_to_band` read as False: answered `no`, the column is banded with no top code, 13 numbers
    from 90 to 100 published, each age eleven people hold as it is; `num_` read by its name alone (release 40j): no top
    code unanswered."""
    columns = _a_value_a_person({who: "10.5" if who < 5 else f"{20 + who % 81}" for who in range(_PEOPLE)})
    columns = {"patient_key": columns["patient_key"], "num_adm": columns["v"]}
    block = pl._block_of(_described(columns, safe_harbor_no=["num_adm"]), "num_adm")
    assert block.get("detection_evidence") != _BANDED, block.get("detection_evidence")
    assert [number for number in _published(block) if number > 89] == []
    assert profile._ages_past_89_to_band("num_adm", columns["num_adm"], False, frozenset())
    unanswered = pl._block_of(_described(columns), "num_adm")
    assert unanswered.get("top_coded") == taxonomy.TOP_CODE, unanswered.get("top_coded")
    assert [number for number in _published(unanswered) if 90 < number <= taxonomy.TOP_CODE_REACH_CEILING] == []
    # ...the other direction: statures of 140 to 200 centimetres hold numbers past 89 that are no ages, and a people's
    # weights of 20 to 100 kilograms, whose numbers alone read as ages, keep their bands under a name that says weight
    # (the landing's own measure: VitalDB's weights lost them while the rule read the numbers alone).
    statures = [f"{140 + who % 61}" for who in range(2000)]
    assert not profile._ages_past_89_to_band("num_cm", statures, False, frozenset())
    assert not profile._ages_past_89_to_band("weight", columns["num_adm"], False, frozenset())
    weights = _a_value_a_person({who: f"{20 + who % 81}" for who in range(_PEOPLE)})
    weights = {"patient_key": weights["patient_key"], "weight": weights["v"]}
    weights["weight"][0:20] = ["10.5"] * 20
    assert pl._block_of(_described(weights), "weight")["detection_evidence"] == _BANDED


def test_item_2_zip_codes_answered_no_are_never_banded() -> None:
    """A neutral `value` of 200 ZIP codes (areas 900, 902, 903 and 904, odd endings 01 to 99), the first 200 people one
    code each, the other 800 the first 50 codes in turn; the ZIP question answered `no`. No real code is published and
    the column is not banded; a column named for a place is not banded either.

    MUTANT: `_zip_codes_to_band` read as False: the column is banded and publishes its 50 common real codes, `90001`
    its smallest value and its first percentile."""
    codes = [f"{head}{end:02d}" for head in ("900", "902", "903", "904") for end in range(1, 100, 2)]
    columns = _a_value_a_person({who: codes[who] if who < 200 else codes[(who - 200) % 50] for who in range(_PEOPLE)})
    columns = {"patient_key": columns["patient_key"], "value": columns["v"]}
    block = pl._block_of(_described(columns, safe_harbor_no=["value"]), "value")
    assert block.get("detection_evidence") != _BANDED, block.get("detection_evidence")
    real = {float(code) for code in codes}
    assert [number for number in _published(block) if number in real] == []
    assert profile._zip_codes_to_band("value", columns["value"])
    assert profile._zip_codes_to_band("home_zipcode", ["1", "2"])
    # ...the other direction: five-figure charges in whole dollars, their name saying an amount, are banded as before.
    assert not profile._zip_codes_to_band("charge_usd", columns["value"])


@pytest.mark.parametrize("unit", ["", " mg"])
def test_item_3_a_band_is_never_written_as_a_declared_spelling_of_nothing(unit: str) -> None:
    """Six people `149.0`, six `151.0`, the others `160.0` to `230.0` (a unit after each where `unit`); `150.0` (with its
    unit) declared missing, though no cell holds it. The band of 149 and 151 is written elsewhere: no cell is lost to
    missing and the column keeps its 20,000 present cells.

    MUTANT: the band's check of `taxonomy.reads_as_no_value` dropped (`nothing` never handed on): the band writes
    `150.0`, 240 cells read as missing and the description says 19,760 present."""
    columns = _a_value_a_person({who: ("149.0" if who < 6 else "151.0" if who < 12 else f"{160 + who % 71}.0") + unit
                                 for who in range(_PEOPLE)})
    columns = {"patient_key": columns["patient_key"], "dose": columns["v"]}
    settings = taxonomy.Settings(person_columns=("patient_key",), declared_missing_values=("150.0" + unit,))
    more: "dict[str, object]" = {"forced_measurements": ["dose"]} if unit else {}
    block = pl._block_of(_described(columns, settings, **more), "dose")
    assert block["detection_evidence"] == _BANDED, block.get("detection_evidence")
    assert (block["n_present"], block["n_missing"]) == (_PEOPLE * _ROWS_EACH, 0), (block["n_present"], block["n_missing"])
    assert taxonomy.reads_as_no_value("150.0" + unit, settings) and taxonomy.reads_as_no_value("150" + unit, settings) == (
        not unit
    )


def test_item_4_numbers_past_the_ceiling_count_against_the_tail() -> None:
    """`n_visits` of 20 to 100 with 1,000 of its 20,000 rows at 150, or with a tail of 126 to 225: no people's ages.
    Ages 18 to 97 beside `999` on a twentieth of the rows: ages still, the placeholder set aside.

    MUTANT: the numbers past 125 dropped before the tail is counted (the merged head's reading): both visit counts
    read as ages, and the description caps them at 90."""
    visits = [f"{20 + row % 81}" for row in range(19000)]
    assert not taxonomy.ages_by_their_values(visits + ["150"] * 1000, False, frozenset())
    assert not taxonomy.ages_by_their_values(visits + [f"{126 + row % 100}" for row in range(1000)], False, frozenset())
    ages = [f"{18 + row % 80}" for row in range(19000)]
    assert taxonomy.ages_by_their_values(ages + ["999"] * 1000, False, frozenset())
    assert taxonomy.ages_by_their_values(ages + ["9998"] * 15, False, frozenset())


def test_item_5_the_bands_search_is_bounded_whatever_the_numbers_magnitude(monkeypatch: pytest.MonkeyPatch) -> None:
    """`amount`, declared a measurement: six people 10**29, six 10**29 + 10**16, one 10**29 + 5 * 10**15 written with
    `e0`, the rest 10**29 + 2 * 10**16. The description is written after fewer than a thousand formatting calls.

    MUTANT: the search's count of tries dropped: it walks one integer at a time through the candidates one float
    blocks, past 20,000 formatting calls (about 7.18 trillion in all)."""
    big = 10**29
    columns = _a_value_a_person({
        who: f"{big}" if who < 6 else f"{big + 10**16}" if who < 12 else f"{big + 5 * 10**15}e0" if who == 12
        else f"{big + 2 * 10**16}"
        for who in range(_PEOPLE)
    })
    columns = {"patient_key": columns["patient_key"], "amount": columns["v"]}
    calls = [0]
    written = profile._written_scaled

    def counted(scaled: int, places: int, decimals: int, comma: bool) -> str:
        calls[0] = calls[0] + 1
        if calls[0] > 20000:
            raise AssertionError("the band's search wrote more than 20,000 values")
        return written(scaled, places, decimals, comma)

    monkeypatch.setattr(profile, "_written_scaled", counted)
    block = pl._block_of(_described(columns, forced_measurements=["amount"]), "amount")
    assert calls[0] < 1000, calls[0]
    assert block["name"] == "amount"


def test_item_6_an_open_last_band_takes_the_bands_before_it_in_linear_time() -> None:
    """999 people of five rows at 0, and one person of 60,000 different numbers and eleven rows at 600,000: the last
    value opens a band that takes every one before it. Done in under 5 seconds of this process's time (0.25 measured;
    the copying join, 19.9).

    MUTANT: the band before copied into the open one at each step (the merged head's join): about 20 seconds here,
    four times as long at every doubling."""
    person: "list[str]" = []
    cells: "list[str]" = []
    for who in range(999):
        person += [f"p{who}"] * 5
        cells += ["0"] * 5
    singles = 60000
    person += ["last"] * (singles + 11)
    cells += [f"{number + 1}" for number in range(singles)] + [f"{10 * singles}"] * 11
    start = time.process_time()
    banded = profile._values_banded_in_people(cells, frozenset(), False, [person], None, 11)
    spent = time.process_time() - start
    assert banded is not None and len(set(banded)) == 1, None if banded is None else len(set(banded))
    assert spent < 5.0, spent


def test_the_landings_finding_a_file_of_no_finer_values_is_read_as_written(tmp_path: pathlib.Path) -> None:
    """`synthtwin profile --person patient_key` bands the statures. The real table holds more different statures than
    the description publishes and is banded again by the validator; the same table with the statures as the
    description was written from them (the bands drawn, each value on the rows it was), however its rows fall on its
    people, is read as written.

    MUTANT: `banded_here` bands every file carrying the column (the merged head's): the second file is banded again
    in its own people."""
    table = tmp_path / "labs.csv"
    columns = mb._statures(people=400, rows_each=4)
    mb._write(table, columns)
    screen = io.StringIO()
    asked = cli._there_is_somebody_to_ask
    cli._there_is_somebody_to_ask = lambda: False
    try:
        with contextlib.redirect_stdout(screen), contextlib.redirect_stderr(screen):
            code = cli.main(["profile", f"{table}", "--person", "patient_key", "--out-dir", f"{tmp_path}", "--replace"])
    finally:
        cli._there_is_somebody_to_ask = asked
    assert code == 0, screen.getvalue()[-800:]
    described = contract.load_profile(f"{tmp_path / 'labs-profile.json'}")
    assert [column.detection_evidence for column in described.columns if column.name == "stature_cm"] == [_BANDED]
    assert validation.banded_here(described, pl._pool_table(columns)) == frozenset({"stature_cm"})
    banded = profile._values_banded_in_people(
        columns["stature_cm"], frozenset(), False, [columns["patient_key"]], None, 11
    )
    assert banded is not None
    # ...every row of a band's value given to the people of the rows before it, so some value falls on fewer than
    # eleven people of this file: banded again, it would join its neighbour.
    order = sorted(range(len(banded)), key=lambda row: (float(banded[row]), row))
    people = [columns["patient_key"][order[at // 5 * 4]] for at in range(len(order))]
    written = {"patient_key": [people[order.index(row)] for row in range(len(banded))], "stature_cm": banded}
    again = profile._values_banded_in_people(banded, frozenset(), False, [written["patient_key"]], None, 11)
    assert again is not None and again != banded
    assert validation.banded_here(described, pl._pool_table(written)) == frozenset()
