"""AN AGE THAT FEW PEOPLE HAVE, INSIDE THE RANGE, IS WRITTEN AS THE NEAREST AGE THAT MANY HAVE (plan P4-D779; version 0.1.1).

THE DEFECT, in version 0.1.0 as well. In a table of several rows a patient, an age of one to ten patients that the
description would otherwise publish was taken into the band of the nearer end of the ages, and every age between with it. One
age of ten patients at 45 wrote one single age for everybody younger. Of 1,000 to 1,900 patients of every age some age always
has so few: in 29 of 50 invented tables of that size more than three in ten made-up patients had one and the same age, and in
two the mean age was 5 and 9 years off.

THE RULE. The ends are for the ends. In place of bands that had to reach an age inside the range, each end is the least or the
greatest age itself where eleven people have it, else a band written at its mean age; and an age between them that one to ten
people have is written as the nearest age that eleven or more have, in the description and in the twin; of two as near, the lower
for an even age and the higher for an odd one, so that the mean stays. Only where that moves the ages less than the wide bands
would. Every other column keeps its description byte for byte: where the first bands are enough, and where the ages are banded
with their neighbours (contract NF141), each such band standing for eleven people or more.

THE YOUNGEST AND THE OLDEST. A description lists the ages of its youngest and its oldest patients where they have few: "the
youngest 26 are 27 and 32". The private record deals an age by its rows, so the made-up patients of an age can be more or fewer
than the real ones, and the youngest 26 were all 27; `validate` said that the twin misses its description. The fewest patients
take the age beside theirs, on all their rows.

Every table is invented here at run time; nothing is committed.
"""

from __future__ import annotations

import collections
import json
import pathlib
import random
import statistics
import typing

import pytest

import reliability_battery as battery
import test_ages_widened_and_units as widened
import test_every_number_of_a_patient as numbered
import test_few_rows_a_patient as few
from synthtwin import canonical, chain, errors, generation, profile, reading, summary, taxonomy, validation
from synthtwin.contract import load_profile_text

FLOOR = 11
BOTH = numbered.BOTH
# How many patients of a table have each age: fourteen to sixteen, and few of these.
INSIDE, AT_THE_ENDS = {45: 10, 63: 8, 64: 5, 71: 3}, {18: 6, 19: 3, 88: 4, 89: 9}


def _ages(rare: "dict[int, int]", least: int = 18, most: int = 89) -> "list[int]":
    """One age a patient, more than a thousand of them, in an order of its own."""
    ages = [age for age in range(least, most + 1) for _who in range(rare.get(age, 14 + age % 3))]
    random.Random(4).shuffle(ages)
    return ages


def _uneven() -> "list[int]":
    """One age a patient, a thousand of 1 to 89 years drawn by chance: some four in ten of the ages have ten patients or fewer."""
    draw = random.Random(23)
    return [draw.randrange(1, 90) if who % 4 else draw.randrange(18, 60) for who in range(1000)]


def _spread(oldest: int) -> "list[int]":
    """One age a patient, a thousand of 1 year to ``oldest`` drawn by chance, all alike: so many ages of few patients that no end
    can take them, and the program bands the ages with their neighbours."""
    draw = random.Random(1)
    return [draw.randrange(1, oldest + 1) for _who in range(1000)]


def _table(ages: "list[int]", way: str, rows: int = 20) -> numbered.Columns:
    """``rows`` rows a patient. way `one`: one number each. `two`: both numbers change on every other row, in turn, so that
    only the rows of both make them one patient, and ten patients look like a hundred under either number. `lone`: the last
    patients' rows have no number, and nobody can tell whose they are."""
    columns: numbered.Columns = {name: [] for name in ((*BOTH, "age") if way == "two" else ("patient_id", "age"))}
    for who, age in enumerate(ages):
        for row in range(rows):
            first, second = f"P{100000 + 100 * who + row // 2}", f"E{100000 + 100 * who + (row + 1) // 2}"
            if way != "two":
                first = "" if way == "lone" and who >= len(ages) - 30 else f"P{100000 + who}"
            for name, cell in zip(columns, (first, second, f"{age}") if way == "two" else (first, f"{age}")):
                columns[name] += [cell]
    return columns


def _shown(block: "dict[str, typing.Any]") -> "set[int]":
    """Every age a column's block says: the points along its range, the most frequent, the ends, their means, the common ones."""
    points = [value for key in ("percentiles", "percentiles_between") for value in (block.get(key) or {}).values()]
    points += [one for key in ("top_coded_ends", "top_coded_band_values", "top_coded_common") for one in block.get(key) or []]
    points += [entry["value"] for entry in block.get("values") or []]
    points += [block[key] for key in ("mode", "boundary") if isinstance(block.get(key), (int, float))]
    return {int(one) for one in points if isinstance(one, (int, float)) and one == int(one)}


# -- the rule by itself -----------------------------------------------------------------------------------------------


def test_the_nearest_of_the_ages_many_people_have() -> None:
    draw = random.Random(1)
    for _case in range(300):
        common = tuple(sorted(draw.sample(range(91), draw.randrange(1, 40))))
        for age in range(91):
            least = min(abs(one - age) for one in common)
            near = [one for one in common if abs(one - age) == least]
            assert taxonomy.the_nearest_common_age(age, common) == (near[0] if age % 2 == 0 else near[-1]), (age, common)


def test_every_age_kept_is_held_by_eleven_people_under_every_number() -> None:
    """Against a count of its own: ages beside two person columns, the second with nine numbers for all the people of every fifth
    age (88, and not 90). An age is kept where eleven have it under both; the least and the greatest stand by themselves where
    eleven have them, and lie in a band of eleven or more people else; and nobody younger is written as 90."""
    draw = random.Random(2)
    drawn = collections.Counter()
    for case in range(400):
        people, least, span = draw.choice((150, 400, 1000)), draw.randrange(0, 40), draw.choice((8, 20, 45, 72))
        bend = draw.choice((0.5, 1.0, 2.0))
        ages = [min(90, least + int(span * draw.random() ** bend)) for _who in range(people)]
        cells = [f"{age}" for age in ages for _row in range(3)]
        whose = [[f"P{who}" for who in range(people) for _row in range(3)],
                 [f"E{ages[who]}-{who % 9 if ages[who] % 5 == 3 else who}" for who in range(people) for _row in range(3)]]
        held = [collections.defaultdict(set), collections.defaultdict(set)]  # type: ignore[var-annotated]
        for place, cell in enumerate(cells):
            for column in (0, 1):
                held[column][int(cell)].add(whose[column][place])

        def many(age: int) -> bool:
            return all(len(one[age]) >= FLOOR for one in held)

        found = taxonomy.ages_the_floor_holds(cells, False, frozenset(), FLOOR, 90, whose)
        order = sorted(set(ages))
        if found is None:
            ends = taxonomy.ends_pooled_in_people(cells, False, frozenset(), FLOOR, 90, whose) or (0, 0)
            low, high = order[0] if many(order[0]) else ends[0], order[-1] if many(order[-1]) else ends[1]
            inside = [age for age in order if low < age < high]
            assert ends == (0, 0) or all(many(age) for age in inside) or not any(many(age) for age in inside), (case, order)
            drawn["none"] += 1
            continue
        low, high, common = found
        drawn["both ends held" if many(low) and many(high) and (low, high) == (order[0], order[-1]) else "a band at an end"] += 1
        assert list(common) == sorted(set(common)) and all(low <= age <= high and age < 90 and many(age) for age in common)
        assert all(age in common for age in order if low < age < high and many(age))
        assert any(not many(age) for age in order if low < age < high)
        for end, least_or_most, beyond in ((low, order[0], [age for age in order if age <= low]),
                                           (high, order[-1], [age for age in order if age >= high])):
            if many(least_or_most):
                assert end == least_or_most and (end in common or end == 90)
            else:
                assert all(len(set().union(*(one[age] for age in beyond))) >= FLOOR for one in held)
        drawn["many of 90 or older"] += high == 90 and many(90)
    assert min(drawn.values()) >= 30 and len(drawn) == 4, drawn


def test_ages_in_any_unit_and_columns_that_have_none() -> None:
    ages = _ages(INSIDE)
    cells, people = [f"{age}" for age in ages], [f"P{who}" for who in range(len(ages))]
    for mark in (90, 1080, 4695, 32871):
        found = taxonomy.ages_the_floor_holds(cells, False, frozenset(), FLOOR, mark, [people])
        assert found == (18, 89, tuple(age for age in range(18, 90) if age not in INSIDE)), "years, months, weeks, days"
    assert taxonomy.ages_the_floor_holds([*cells, "45.5"], False, frozenset(), FLOOR, 90, [[*people, "P0"]]) is None
    assert taxonomy.ages_the_floor_holds(cells, False, frozenset(), FLOOR, 90, []) is None
    assert taxonomy.ages_the_floor_holds(cells, False, frozenset(), 0, 90, [people]) is None
    assert taxonomy.ages_the_floor_holds(["7"] * 40, False, frozenset(), FLOOR, 90, [people[:40]]) is None
    for oldest in ("80", "90"):
        assert taxonomy.ages_the_floor_holds(["20"] * 40 + ["50"] * 5 + [oldest] * 90, False, frozenset(), FLOOR, 90,
                                             [people[:135]]) is None, "no age between the two is many people's"


def test_how_far_the_ages_move_is_added_up_over_all_rows() -> None:
    before = [(45.0, 45), (45.0, 45), (3.5, -1), None, (90.0, 90)]
    assert profile._ages_moved(before, [(44.0, 44), (47.0, 47), (9.0, 9), (9.0, 9), (82.0, 82)]) == 1 + 2 + 8
    assert profile._ages_moved(before, before) == 0


FORMS = ["Age 45", "45 years", "045", "+45", "540 months", "(45) yrs", "n/a", "unknown", "45", "-45", "300", "45.0", "46", "47"]
FORMS_WRITTEN = ["Age 44", "44 years", "044", "+44", "528 months", "(44) yrs", "n/a", "unknown", "44", "-45", "300", "45.0",
                 "47", "47"]


def test_a_cell_keeps_the_form_it_is_written_in() -> None:
    absent = frozenset(["n/a"])
    written = taxonomy.cells_within_the_ends([*FORMS, "16", "85"], False, absent, 20, 80, values=(17, 84), common=(44, 47, 60))
    assert written == [*FORMS_WRITTEN, "17", "84"]
    assert taxonomy.cells_within_the_ends([*FORMS, "16"], False, absent, 20, 80) == [*FORMS, "20"], "without the key, as before"
    assert taxonomy.ages_the_description_holds([*FORMS, "60"], absent, (20, 80), (17, 84), (44, 47, 60)) == [*FORMS_WRITTEN, "60"]


def _by_the_method(ages: "set[int]", known: "set[int]") -> "dict[int, int]":
    """The words of the method (G7.14) written a second time, one age after another."""
    standing = sorted(age for age in known if age < 90)
    written: "dict[int, int]" = {}
    last = -1
    for age in sorted(ages - known):
        below = max([one for one in standing if one in ages and one < age] + [last])
        above = min([one for one in standing if one in ages and one > age] + [91])
        free = [one for one in standing if one not in ages and below < one < above]
        if free:
            last = min(free, key=lambda one: (abs(one - age), one))
            written[age] = last
        else:
            written[age] = min(standing, key=lambda one: (abs(one - age), one if age % 2 == 0 else -one))
    return written


def test_the_twin_writes_only_ages_the_description_holds() -> None:
    """MUTANT: the generator without the step: an age drawn between two published points is written though few people have it."""
    draw = random.Random(3)
    kept_as_many = 0
    for case in range(300):
        common = tuple(sorted(draw.sample(range(20, 80), draw.randrange(3, 50))))
        ends = (draw.randrange(5, common[0] + 1), draw.randrange(common[-1], 91))
        values = None if case % 3 == 0 else (max(0, ends[0] - draw.randrange(4)), min(90, ends[1] + draw.randrange(4)))
        ages = [draw.randrange(ends[0], ends[1] + 1) for _cell in range(draw.choice((5, 40, 400)))] + [90] * (case % 2)
        known = {*common, *(values or ends)}
        written = [int(cell) for cell in taxonomy.ages_the_description_holds(
            [f"{age}" for age in ages], frozenset(), ends, values, common)]
        moved = _by_the_method(set(ages), known)
        assert written == [moved.get(age, age) for age in ages], case
        assert all(age in known for age in written)
        assert all(new < 90 for old, new in zip(ages, written) if old < 90), "nobody younger is written as 90"
        kept_as_many += len(set(written)) == len(set(ages))
    assert kept_as_many > 60
    assert taxonomy.ages_the_description_holds(["91", "35"], frozenset(), (90, 90), None, (90,)) == ["91", "35"]


# -- the description --------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("way", ["one", "two", "lone"])
@pytest.mark.parametrize("where", ["inside", "at the ends", "both"])
def test_no_age_of_one_to_ten_patients_is_described(where: str, way: str) -> None:
    """A thousand patients of twenty rows. Whether the few people's ages lie inside the range, at its ends or both, and however
    the patients are numbered, the description names none of them, keeps every age that eleven or more patients have, and the
    ages it describes have the mean and the spread of the table's. MUTANT: version 0.1.0, one band from 18 to 45."""
    rare = {**(INSIDE if where != "at the ends" else {}), **(AT_THE_ENDS if where != "inside" else {})}
    ages = _ages(rare)
    columns = _table(ages, way)
    block = numbered._block(numbered._described(columns), "age")
    ends, common = block["top_coded_ends"], block.get("top_coded_common", [])
    means = block.get("top_coded_band_values", ends)
    # ...the ends as they were: 20 or younger, 88 or older, thirteen patients or more each, written at the mean age of its rows
    assert (ends, means) == (([18, 89], [18, 89]) if where == "inside" else ([20, 88], [19, 89])), (where, way)
    assert not (_shown(block) - set(ends) - set(means)) & set(rare), (where, way)
    kept = [age for age in range(ends[0], ends[1] + 1) if age not in rare]
    if where == "at the ends":
        assert not common, "every age between the ends is that of eleven or more"
    else:
        assert [age for age in kept if ends[0] < age < ends[1]] == [age for age in common if ends[0] < age < ends[1]]
    real = [int(cell) for cell in columns["age"]]
    said = [int(cell) for cell in taxonomy.cells_within_the_ends(
        columns["age"], False, frozenset(), ends[0], ends[1], values=tuple(means), **({"common": tuple(common)} if common else {}))]
    assert abs(statistics.fmean(real) - statistics.fmean(said)) < 0.2
    assert abs(statistics.pstdev(real) / statistics.pstdev(said) - 1) < 0.02
    assert abs(block["mean"] - statistics.fmean(said)) < 0.1


def test_an_end_takes_its_next_age_where_a_group_beside_it_is_few_peoples() -> None:
    """A thousand patients of 1 to 89 years. Thirteen are 89 and could stand by themselves, but the description's last group of
    ages would hold the four patients of 88 and some rows of a few of 89, and no group is published that few people hold. The end
    takes in the ages from 87 and every other one stands. MUTANT: the ends drawn once, and everybody up to 43 is 24 years old and
    everybody from 50 on 68, as before."""
    columns = _table(_uneven(), "one")
    block = numbered._block(numbered._described(columns), "age")
    ends, means, common = block["top_coded_ends"], block["top_coded_band_values"], block["top_coded_common"]
    assert ends == [1, 87] and len(common) == 50, (ends, means)
    said = [float(cell) for cell in taxonomy.cells_within_the_ends(
        columns["age"], False, frozenset(), ends[0], ends[1], values=tuple(means), common=tuple(common))]
    assert min(widened._groups_people(block, said, columns["patient_id"])) >= FLOOR  # type: ignore[arg-type]


def _asked(columns: numbered.Columns) -> "tuple[str, dict[str, str]]":
    """The description's text, and the columns whose ages the person is asked about."""
    persons, asked = ["patient_id"] + (["empi"] if "empi" in columns else []), {}  # type: ignore[var-annotated]
    document = profile.build_document(
        numbered.pl._pool_table(columns), taxonomy.Settings(small_cell_floor=FLOOR, person_columns=tuple(sorted(persons))), persons,
        subjects=persons, top_code=True, harbor_year=taxonomy.SAFE_HARBOR_REFERENCE_YEAR, ages_established=asked)
    return canonical.serialize(document), asked


def test_every_other_column_is_described_and_asked_as_before(monkeypatch: pytest.MonkeyPatch) -> None:
    """Byte for byte: ages that fourteen or more patients have each; few people's ages at the ends alone; few people's ages inside
    that the description, its first bands made, would not name (5 and 40 years); and so many ages of few people that they are
    banded with their neighbours, up to 89 years, past 89, and in months. MUTANT: the nearest age in place of those bands, which
    wrote 83 of a thousand patients as 40 years old where the bands wrote 30 at most, and asked one question more."""
    in_months = {"patient_id": [f"P{who}" for who in range(1000) for _row in range(20)],
                 "age_in_months": [f"{who % 40 * 12 + who // 40}" for who in range(1000) for _row in range(20)]}
    tables = {"every age many people's": _table(_ages({}), "two"), "few at the ends": _table(_ages(AT_THE_ENDS), "one"),
              "few inside that nothing names": _table(_ages({0: 6, 1: 3, 5: 9, 40: 9, 88: 4, 89: 9}, 0), "one"),
              "bands of neighbours": _table(_spread(89), "one"), "bands of neighbours, some past 89": _table(_spread(101), "one"),
              "months": in_months}
    said = {name: _asked(columns) for name, columns in tables.items()}
    monkeypatch.setattr(taxonomy, "ages_the_floor_holds", lambda *given, **named: None)
    for name, columns in tables.items():
        assert _asked(columns) == said[name], name
        assert "top_coded_common" not in said[name][0], name
    banded = numbered._block(json.loads(said["bands of neighbours"][0]), "age")
    assert banded["detection_evidence"] == taxonomy.rendered(taxonomy.EVIDENCE_BANDED_IN_PEOPLE, ())
    assert not said["bands of neighbours"][1], "nobody is asked about ages under 90 so banded"


def test_the_wide_bands_stand_where_the_nearest_ages_would_move_more(monkeypatch: pytest.MonkeyPatch) -> None:
    """MUTANTS: the two not compared; the bands compared as if they were written at their edges. Were 21 the only age between
    the ends that eleven people have, nearly everybody would be 21 years old. Were it 53, the ages would move less than with the
    bands at their edges, and more than with the bands at their mean ages, where they are written. The bands stand both times."""
    columns = _table(_ages(INSIDE), "one")
    monkeypatch.setattr(taxonomy, "ages_the_floor_holds", lambda *given, **named: None)
    before = _asked(columns)
    assert "top_coded_ends" in before[0] and "top_coded_band_values" in before[0]
    for kept in ((18, 21, 89), (18, 53, 89)):
        monkeypatch.setattr(taxonomy, "ages_the_floor_holds", lambda *given, _kept=kept, **named: (18, 89, _kept))
        assert _asked(columns) == before, kept


def test_nobody_past_89_is_named_where_ages_are_banded_with_their_neighbours() -> None:
    """A thousand patients of 1 to 101 years: no number of the ages' description and no age of two twins is past 90, which is
    written for everybody of 90 years or more, and no band is named by one."""
    document = numbered._described(_table(_spread(101), "one"))
    block = numbered._block(document, "age")
    assert block["detection_evidence"] == taxonomy.rendered(taxonomy.EVIDENCE_BANDED_IN_PEOPLE, ())
    assert block["top_coded"] == 90 and max(_shown(block)) <= 90 and block["mean"] < 90
    described = load_profile_text(canonical.serialize(document), "ages")
    for seed in range(2):
        twin = generation.generate(described, seed)
        assert max(float(cell) for cell in generation.twin_column(twin, twin.names.index("age"))) <= 90


# -- who reads it -----------------------------------------------------------------------------------------------------


def test_every_reader_reads_the_table_as_it_was_described() -> None:
    """The chain, which recounts the table for the relations, and the validator read an age of few people as the description wrote
    it. MUTANT: either reads the ends alone, and finds ages that the description does not hold."""
    columns = _table(_ages(INSIDE), "one")
    document = numbered._described(columns)
    block = numbered._block(document, "age")
    common = set(block["top_coded_common"])
    table = numbered.pl._pool_table(columns)
    declared = {"code": False, "measurement": False, "decimal_comma": False}
    seen = chain.described_cells(table, 1, block, taxonomy.Settings(small_cell_floor=FLOOR), declared, "", False, 0)
    assert seen is not None and {int(cell) for cell in seen} == common
    for real, one in zip(reading.column_values(table, 1), seen):
        assert int(one) == taxonomy.the_nearest_common_age(int(real), tuple(sorted(common)))
    ends = validation._top_ends_here(load_profile_text(canonical.serialize(document), "ages"), table)
    assert list(validation._top_coded_table(table, {"age": 90}, {}, [], (), (), None, ends).columns[1]) == list(seen)


def test_the_loader_takes_the_ages_only_between_the_ends_and_rising() -> None:
    document = numbered._described(_table(_ages({**INSIDE, **AT_THE_ENDS}), "one"))
    text = canonical.serialize(document)
    at = next(place for place, block in enumerate(document["columns"]) if block["name"] == "age")
    low, high = document["columns"][at]["top_coded_ends"]
    common = document["columns"][at]["top_coded_common"]
    loaded = next(one for one in load_profile_text(text, "ages").columns if one.name == "age")
    assert loaded.top_coded_common == tuple(common)
    for wrong in ([], [low - 1, 40], [40, high + 1], [40, 40], [50, 40], ["40"], [40.5], [True], 40, None):
        changed = json.loads(text)
        changed["columns"][at]["top_coded_common"] = wrong
        with pytest.raises(errors.ProfileError, match="top_coded_common"):
            load_profile_text(canonical.serialize(changed), "ages")
    changed = json.loads(text)
    for key in ("top_coded_ends", "top_coded_band_values"):
        changed["columns"][at].pop(key, None)
    with pytest.raises(errors.ProfileError, match="top_coded_common"):
        load_profile_text(canonical.serialize(changed), "ages")


def test_the_page_says_that_an_age_of_few_people_is_read_as_the_nearest() -> None:
    document = numbered._described(_table(_ages(INSIDE), "one"))
    said = " ".join(summary.render(document, "").split())
    assert ("ages few people have: between 18 and 89, an age of fewer people than the smallest group size is read as the nearest "
            "age of that many or more (kept as they are: 68), here and in the twin") in said


def test_the_twin_of_the_description_alone_writes_only_its_ages() -> None:
    """Three twins drawn from the description, without the private record. MUTANT: the generator without the step: a point drawn
    between two that the description publishes is written, 42 years for one, which nine real patients are."""
    document = numbered._described(_table(_uneven(), "one"))
    block = numbered._block(document, "age")
    described = load_profile_text(canonical.serialize(document), "ages")
    for seed in range(3):
        twin = generation.generate(described, seed)
        ages = {int(cell) for cell in generation.twin_column(twin, twin.names.index("age"))}
        assert ages <= {*block["top_coded_common"], *block["top_coded_band_values"]} and len(ages) >= 48


# -- the youngest and the oldest a description lists --------------------------------------------------------------------


def _listed(cells: "list[str]", people: "list[str]", number: int, oldest: bool = False) -> "list[int]":
    """What the ages of the ``number`` youngest (oldest) patients are, or nothing where one patient alone has one of them."""
    ages = {who: int(cell) for who, cell in zip(people, cells)}
    held = collections.Counter(ages.values())
    named = sorted(set(sorted(ages.values(), reverse=oldest)[:number]))
    return named if all(held[age] >= 2 for age in named) else []


def _rows(patients: "dict[int, list[int]]", seed: int = 8) -> "tuple[list[str], list[str]]":
    """The rows of a twin whose patients of each age have so many rows, in an order of their own: the ages, and whose they are."""
    rows = [(f"{age}", f"P{age}-{who}") for age in patients for who, many in enumerate(patients[age]) for _row in range(many)]
    random.Random(seed).shuffle(rows)
    return [age for age, _who in rows], [who for _age, who in rows]


def test_the_fewest_patients_take_the_age_beside_theirs() -> None:
    """The youngest 26 are 27 and 32, and thirty made-up patients are 27: five of them are 32 from now on, those of the fewest
    rows, on every row. MUTANTS: the patients of the most rows; a patient's first row alone; every age by rows."""
    patients = {27: [9] * 24 + [1, 2, 1, 3, 1, 1], 32: [8] * 7, **{age: [7] * 13 for age in range(34, 80)}}
    cells, people = _rows(patients)
    assert _listed(cells, people, 26) == [27]
    written = taxonomy.listed_ages_on_their_people(cells, people, frozenset(), (26, (27, 32)), (0, ()))
    assert _listed(written, people, 26) == [27, 32]
    moved = {who for who, old, new in zip(people, cells, written) if old != new}
    assert moved == {"P27-24", "P27-25", "P27-26", "P27-28", "P27-29"}, "one and two rows, not the patient of three"
    assert all(new == ("32" if who in moved else old) for who, old, new in zip(people, cells, written))


def test_the_ages_listed_keep_their_form_and_a_list_that_holds_moves_nobody() -> None:
    """Ages in months, with a unit, with words, with noughts in front; a patient of two ages, one of none and rows of nobody
    stay as they are; a list no move can make true leaves every cell."""
    for form, mark in (("{} months", 1080), ("Age {}", 90), ("{:03d}", 90), ("{}", 1080)):
        cells, people = _rows({12: [3] * 30, 24: [5] * 4, 36: [5] * 40, 60: [5] * 40})
        cells = [form.format(int(cell)) for cell in cells]
        written = taxonomy.listed_ages_on_their_people(cells, people, frozenset(), (20, (12, 24)), (0, ()), mark)
        changed = {(old, new) for old, new in zip(cells, written) if old != new}
        assert changed == {(form.format(12), form.format(24))}, form
        assert len({who for who, old, new in zip(people, cells, written) if old != new}) == 11, form
        assert taxonomy.listed_ages_on_their_people(written, people, frozenset(), (20, (12, 24)), (0, ()), mark) == written
    cells, people = _rows({27: [1] * 30, 32: [2] * 20, 50: [2] * 60})
    cells += ["27", "40", "", "27", "27"]
    people += ["P two", "P two", "P none", "", " "]
    written = taxonomy.listed_ages_on_their_people(cells, people, frozenset({""}), (26, (27, 32)), (0, ()))
    assert written[-5:] == cells[-5:] and sum(old != new for old, new in zip(cells, written)) == 6
    # ...two hundred patients of 27 and 32 years cannot be made out of a hundred and ten.
    assert taxonomy.listed_ages_on_their_people(cells, people, frozenset({""}), (200, (27, 32)), (0, ())) == cells


def test_every_list_a_description_makes_is_made_true_again() -> None:
    """Two hundred invented clinics: the ages of the real patients, what the description lists of them at either end, and a twin
    whose patients of each age are more or fewer by a half. Every list is true of the twin after the step; no age is lost; no more
    patients move than the two lists speak of; whoever moves goes to an age that is listed."""
    asked = 0
    for seed in range(200):
        draw = random.Random(seed)
        every = sorted(draw.sample(range(1, 91), draw.randrange(12, 70)))
        real = {age: draw.randrange(11, 40) for age in every}
        total = sum(real.values())
        number = max(FLOOR, total // 100, draw.randrange(11, 60))
        ordered = [age for age in every for _who in range(real[age])]
        low, high = sorted(set(ordered[:number])), sorted(set(ordered[-number:]), reverse=True)
        if len(low) > 6 or len(high) > 6 or low[-1] >= high[-1]:
            continue
        twin = {age: [draw.randrange(1, 12) for _who in range(max(1, round(real[age] * draw.uniform(0.5, 1.5))))] for age in every}
        cells, people = _rows(twin, seed)
        written = taxonomy.listed_ages_on_their_people(cells, people, frozenset(), (number, tuple(low)), (number, tuple(high)))
        assert _listed(written, people, number) == low and _listed(written, people, number, True) == sorted(high), seed
        moved = {who: int(new) for who, old, new in zip(people, cells, written) if old != new}
        assert set(moved.values()) <= {*low, *high} and len(moved) <= 2 * number, seed
        assert {int(cell) for cell in written} >= {int(cell) for cell in cells}, seed
        assert all(len({cell for who, cell in zip(people, written) if who == one}) == 1 for one in list(moved)[:3]), seed
        asked += bool(moved)
    assert asked > 60, asked


# -- the whole way, through the commands ------------------------------------------------------------------------------


@pytest.mark.parametrize("where, numbers", [("inside", ("patient_id",)), ("inside", BOTH), ("both", BOTH)])
def test_the_twin_keeps_the_ages_of_the_table(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, where: str,
                                              numbers: "tuple[str, ...]") -> None:
    """Six hundred patients of five rows. MUTANT: version 0.1.0, whose twin gives one single age to everybody younger than the
    age of nine patients at 45."""
    rare = {45: 9, 58: 4, **({19: 5, 88: 6} if where == "both" else {})}
    usual = (22, 27, 33, 38, 41, 47, 52, 56, 61, 66, 74, 81)
    ages = [age for age in rare for _who in range(rare[age])]
    ages += [usual[who % len(usual)] for who in range(600 - len(ages))]
    random.Random(6).shuffle(ages)
    product, columns, block = numbered._aged(tmp_path, monkeypatch, ages, numbers)
    twin = [int(cell) for cell in few._read(product.twins[0])["age"]]
    real = [int(cell) for cell in columns["age"]]
    assert max(collections.Counter(twin).values()) < 0.2 * len(twin), "no age takes the others"
    assert abs(statistics.fmean(twin) - statistics.fmean(real)) < 1.0
    assert abs(statistics.pstdev(twin) / statistics.pstdev(real) - 1) < 0.06
    assert set(usual[1:-1]) <= set(twin) <= {*usual, *(block.get("top_coded_band_values") or [])}, "and no age of few patients"
    assert set(block["top_coded_common"]) >= set(usual[1:-1])
    folder = tmp_path / "ages"
    with battery.installed(folder):
        for number, held in enumerate((folder / "out" / "ages-twin.csv", folder / "table" / "ages.csv")):
            (folder / f"held{number}").mkdir()
            code, said = battery.command(["validate", f"{folder / 'out' / 'ages-profile.json'}", "--twin", f"{held}",
                                          "--out-dir", f"{folder / f'held{number}'}"], False)
            assert code == 0, said
        code, said = battery.command(["check", f"{folder / 'table' / 'ages.csv'}", "--out-dir", f"{folder / 'out'}"], False)
    assert code == 0, said


def test_the_youngest_and_the_oldest_the_description_lists_are_the_twins(tmp_path: pathlib.Path,
                                                                         monkeypatch: pytest.MonkeyPatch) -> None:
    """The fourteen youngest and the fourteen oldest of 1,500 patients come nine times each, everybody else twice: the description
    says that the youngest fifteen and the oldest fifteen have two ages each, and so have the twin's. RED where an age is dealt by
    its rows alone: far more made-up patients are 18, and `validate` says that the twin misses the list."""
    usual = (24, 27, 33, 38, 41, 47, 52, 56, 61, 66, 74, 81)
    ages = [18] * 14 + [88] * 14 + [45] * 9 + [58] * 4 + [usual[who % len(usual)] for who in range(1459)]
    random.Random(6).shuffle(ages)
    visits = {**{age: 2 for age in (*usual, 45, 58)}, 18: 9, 88: 9}
    product, columns, block = numbered._aged(tmp_path, monkeypatch, ages, ("patient_id",), (), visits)
    assert block["top_coded_common"], "the rule of an age few people have stands here"
    low, high = block["tails"]["low"], block["tails"]["high"]
    assert (low["values"], high["values"]) == ([18.0, 24.0], [81.0, 88.0])
    twin = few._read(product.twins[0])
    assert _listed(twin["age"], twin["patient_id"], low["rows"]) == [18, 24]
    assert _listed(twin["age"], twin["patient_id"], high["rows"], True) == [81, 88]
    folder = tmp_path / "ages"
    with battery.installed(folder):
        code, said = battery.command(["validate", f"{folder / 'out' / 'ages-profile.json'}", "--replace"], False)
        assert code == 0, said
        code, said = battery.command(["check", f"{folder / 'table' / 'ages.csv'}", "--out-dir", f"{folder / 'out'}"], False)
    assert code == 0, said
