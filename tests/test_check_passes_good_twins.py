"""The final check lets a good twin pass (lane CHECK, plans P4-D680 to P4-D688).

THE FINDING. `synthtwin check` refused 0.1.0's own twins of 8 of 16 public
and invented tables, and no twin among them showed a real number, name or
date beyond chance: medicines, routes, signs and diagnoses were read as
names of persons by their form, two capitalised words, whatever the person
had answered; a medicine's catalogue number as a record number; one column
alone was measured for nearness; the entry of a laboratory's catalogue was
read as a rare combination of a person's; a row that is only a code and its
name was read as a copied row; and dates few people hold were judged by one
split of the real table, which by luck may meet nobody. A gate that cries
wolf is ignored.

Every table is invented (`check_tables`), every twin here a perfect one: a
second draw of the same population, or codes drawn from the real table's own
list. What must still be refused stands in
`test_check_still_refuses_leaks`. Each case names the line of
`synthtwin.twin_checks` that turns it red when put back.
"""

from __future__ import annotations

import pathlib
import random

import check_tables as made
import pytest

from synthtwin import inside_text, taxonomy, twin_checks


@pytest.fixture(autouse=True)
def few_rows_sought(monkeypatch: pytest.MonkeyPatch) -> None:
    """C2 seeks 400 rows' nearest records, not 20,000: these cases are of the other checks."""
    monkeypatch.setattr(twin_checks, "QUERY_ROWS", 400)


def test_the_names_of_things_here_hold_no_given_name() -> None:
    """The premise: every list of things below looks like names by its form, and none holds a common given name; every list of persons does."""
    diagnoses = [name for _code, name in made.DIAGNOSES]
    for listed in (made.MEDICINES, made.ROUTES, made.SIGNS, diagnoses, made.OPERATIONS):
        # ...half of a list or more looks like names; of the diagnoses, 400 of 2,400, one name in six.
        assert sum(taxonomy.a_persons_name(name) for name in listed) * (7 if listed is diagnoses else 2) > len(listed)
        assert not [name for name in listed if taxonomy.reads_as_a_given_name(name)]
    assert not [name for name in made.FAMILY if taxonomy.reads_as_a_given_name(name)]
    assert all(taxonomy.reads_as_a_given_name(f"{name} {made.FAMILY[0]}") for name in made.GIVEN)


def test_medicines_and_routes_answered_no_are_names_of_things(tmp_path: pathlib.Path) -> None:
    """Medicines, routes and a medicine's catalogue number: 0.1.0 counted nearly every cell of the three as a copy.

    Red on 0.1.0: C4 fails (`medicine` by `_held_elements`, `route` by `_kind_of`, `medicine_id` by its name).
    """
    real, twin = made.medicines(1, "P"), made.medicines(2, "T")
    outcome = made.checked(tmp_path, made.MEDICINES_HEAD, real, twin, made.ANSWERS["medicines"])
    assert made.failed(outcome) == [], made.lines_of(outcome, "C4")


def test_signs_beside_a_keyed_measurement_are_names_of_things(tmp_path: pathlib.Path) -> None:
    """The person answered that each reading is a measurement of the sign its row names: the signs are released one step away, through the description. Red on 0.1.0: C4 counts every sign."""
    real, twin = made.signs(1, "P"), made.signs(2, "T")
    outcome = made.checked(tmp_path, made.SIGNS_HEAD, real, twin, made.ANSWERS["signs"])
    assert made.failed(outcome) == [], made.lines_of(outcome, "C4")


def test_a_code_and_its_name_is_an_entry_of_a_list(tmp_path: pathlib.Path) -> None:
    """A twin made from the real table's own list of codes, each beside its own name: C1 says it measures nothing there. Red on 0.1.0: C1 fails, for a second sample brings codes the first has not and this twin never does."""
    real = made.diagnoses(1, "P")
    outcome = made.checked(tmp_path, made.DIAGNOSES_HEAD, real, made.published(real, 5, "T"), made.ANSWERS["diagnoses"])
    assert "C1" not in made.failed(outcome), made.lines_of(outcome, "C1")
    assert outcome.checks[0].measured is False
    assert "a row of this table is an entry of a list" in made.lines_of(outcome, "C1")
    assert made.failed(outcome) == []


def test_one_column_alone_is_not_measured_for_nearness(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The code is the only column of numbers, dates or labels: one column is not a row. Red on 0.1.0: C2 reads the code as a number and fails, for every twin code is a real one."""
    monkeypatch.setattr(twin_checks, "QUERY_ROWS", 20000)
    real = made.diagnoses(1, "P")
    outcome = made.checked(tmp_path, made.DIAGNOSES_HEAD, real, made.published(real, 5, "T"), made.ANSWERS["diagnoses"])
    assert outcome.checks[1].passed, made.lines_of(outcome, "C2")
    assert outcome.checks[1].measured is False


def test_the_entry_of_a_catalogue_is_no_rare_combination(tmp_path: pathlib.Path) -> None:
    """A test's code, name, unit, range and flag say nothing of the person. Red on 0.1.0: C5 fails, for a twin that draws the flag beside every test alike holds the pairs one real row holds many times."""
    real, twin = made.labs(1, "P"), made.labs(2, "T", as_a_twin=True)
    outcome = made.checked(tmp_path, made.LABS_HEAD, real, twin, made.ANSWERS["labs"])
    assert made.failed(outcome) == [], made.lines_of(outcome, "C5")


def test_a_name_of_a_list_may_hold_a_fraction(tmp_path: pathlib.Path) -> None:
    """`Tibial Rupture, 2/3 of its depth` reads as a month and a day; it is the name its code has on every row, of two patients or more. So does `Nasal Ulcer in sep 3 parts`, which its code writes with the left side or the right. Red on 0.1.0: C4 counts both. Red here with `_own_values` returning nothing, with whole names compared instead of `_figured_words`, and with a name asked for words that other names hold too."""
    real = made.diagnoses(1, "P")
    held = [row[2] for row in real]
    for at, code in enumerate(sorted(set(held))):
        rows = [row for row in real if row[2] == code]
        if len({row[0] for row in rows}) == 2 and len(rows) == 2:
            rows[0][3], rows[1][3] = f"{rows[0][3]} in sep 3 parts; left", f"{rows[1][3].upper()} IN SEP 3 PARTS; RIGHT"
        elif len({row[0] for row in rows}) > 1 and at % 5 == 0:
            for row in rows:
                row[3] = f"{row[3]}, {1 + at % 3}/{4 + at % 7} of its depth"
    outcome = made.checked(tmp_path, made.DIAGNOSES_HEAD, real, made.published(real, 5, "T"), made.ANSWERS["diagnoses"])
    assert made.failed(outcome) == [], made.lines_of(outcome, "C4")


def test_one_code_of_several_names_with_a_fraction(tmp_path: pathlib.Path) -> None:
    """A maker's list: each medicine's number has three names, so none is its number's own, but each name has its one number, and `Sodium Chloride 5%-1/2 strength` or `1/2-inch Barium Oxide` is a fraction and no day. The twin leaves out the names one real patient alone holds. Red on 0.1.0: C4 counts them. Red here with a hyphen read as a date's mark whatever stands beyond it."""
    real = made.makers(1, "P")
    twin = made.without_lone_names(made.makers(2, "T"), real)
    outcome = made.checked(tmp_path, made.MEDICINES_HEAD, real, twin, made.ANSWERS["medicines"])
    assert made.failed(outcome) == [], made.lines_of(outcome, "C4")


def test_made_up_dates_inside_texts_meet_real_ones_by_chance(tmp_path: pathlib.Path) -> None:
    """`Chest drain, left, placed 03/14/2031`: a second sample holds a few of the real texts by chance, about as many as with its dates moved by some weeks. Red on 0.1.0: C4 allows none."""
    real, twin = made.lines(1, "P"), made.lines(2, "T")
    outcome = made.checked(tmp_path, made.LINES_HEAD, real, twin, made.ANSWERS["lines"])
    met = [line for line in made.lines_of(outcome, "C4").splitlines() if "twin texts with a date, in words many people share" in line]
    assert len(met) == 1 and not met[0].startswith("Text column line: 0 "), met
    assert made.failed(outcome) == [], made.lines_of(outcome, "C4")


@pytest.mark.parametrize("days", [
    [f"{year}-01-07" for year in range(1920, 2020)], [f"{2031 + at // 12}-{at % 12 + 1:02d}-01" for at in range(110)],
], ids=["every 7 January", "the first of a month"])
def test_the_dates_of_one_calendar_are_met_by_chance(tmp_path: pathlib.Path, days: "list[str]") -> None:
    """`review on 1957-01-07`, a hundred such days, ten patients each: a second sample holds them all, and with its dates moved by weeks none. Moved by months or years it does. Red with the weeks alone, and on 0.1.0."""
    head = ["patient_no", "line", "value", "taken_at"]
    outcome = made.checked(tmp_path, head, made.reviews(1, "P", days), made.reviews(2, "T", days), made.ANSWERS["lines"])
    assert made.failed(outcome) == [], made.lines_of(outcome, "C4")


def test_a_twin_may_fall_on_lists_few_real_people_hold(tmp_path: pathlib.Path) -> None:
    """The lines of an eye chart a patient has read: a real one's are neighbours, the twin's jump, so more of them are lists a few real people hold, and as many are shared among themselves. Red where the real table's own sharing alone is the yardstick."""
    head = ["patient_no", "chart_line", "seen_at"]
    outcome = made.checked(tmp_path, head, made.chart_lines(1, "P", 0.05), made.chart_lines(2, "T", 0.5), {})
    assert made.failed(outcome) == [], made.lines_of(outcome, "C3")
    assert "On whole lists of chart_line: " in made.lines_of(outcome, "C3")


def test_what_a_twin_makes_up_may_be_another_column_s_by_chance(tmp_path: pathlib.Path) -> None:
    """Patients numbered 100000 on, their stays from 103000 on, and short names of patients and of carers. A twin's new patient numbers run on into the stays' own, and one new carer has a patient's name by chance."""
    head = ["patient_no", "stay_no", "patient_name", "carer_name", "pulse"]
    answers = {"patient_no": "identifier", "stay_no": "identifier", "patient_name": "identifier", "carer_name": "identifier"}
    rng = random.Random(3)
    letters = "aeiouklmnst"
    short = [f"Maria {one.upper()}{two}" for one in letters for two in letters]
    patients, carers = short[::2], short[1::2]
    real = [[f"{100000 + person}", f"{103000 + 2 * person + stay}", patients[person % len(patients)], carers[person % len(carers)], str(rng.randrange(50, 99))]
            for person in range(3000) for stay in range(2)]
    twin = [[f"{103500 + person}", f"{200000 + 2 * person + stay}", f"Maria {rng.choice('bcdfg').upper()}{rng.choice('bcdfg')}{person % 9}x",
             patients[4] if person == 40 else f"Maria {rng.choice(letters).upper()}{rng.choice('bcdfgz')}", str(rng.randrange(50, 99))]
            for person in range(3000) for stay in range(2)]
    outcome = made.checked(tmp_path, head, real, twin, answers)
    assert made.failed(outcome) == [], made.lines_of(outcome, "C4")
    assert "Identifier column patient_no: 3000 different whole numbers of the twin stand in an identifier column" in made.lines_of(outcome, "C4")
    assert "Identifier column carer_name: 2 twin cells hold a person's whole name" in made.lines_of(outcome, "C4")


def test_a_name_both_columns_write_is_nobody_s_moved_one(tmp_path: pathlib.Path) -> None:
    """A clinic named after a person who is a patient too, and record numbers so close together that an order's number often is one: neither is a name or a number moved from its column. Red with what the real column itself holds not left out (`_leave_common_out`), and with no number allowed by chance."""
    clinics = ["north clinic", "south clinic", "Anna Berg"]
    real, twin = (made.with_names(made.operations(seed, prefix), seed, 0.5, clinics) for seed, prefix in ((1, "P"), (2, "T")))
    rng = random.Random(4)
    for odd, (rows, first) in enumerate(((real, 1200000), (twin, 5200000))):
        numbers = rng.sample(range(first, first + 26000), len(rows))
        for row, number in zip(rows, numbers):
            row[8] = str(number)
            # ...the two tables' orders differ, one even and one odd: C4 lets no number of a real remark into the twin's.
            row[10] = f"order {2 * rng.randrange(600000, 613000) + odd}" if rng.random() < 0.1 else row[10]
    for at, row in enumerate(twin):
        row[7] = f"Vor{at} Tam"
    real[5][7] = "Anna Berg"
    outcome = made.checked(tmp_path, made.NAMED_HEAD, real, twin, made.NAMED_ANSWERS)
    assert "different whole numbers of the twin stand in an identifier column" in made.lines_of(outcome, "C4")
    assert made.failed(outcome) == [], made.lines_of(outcome, "C4")


def test_dates_of_few_people_are_not_judged_by_one_split(tmp_path: pathlib.Path) -> None:
    """Sixty patients died, their day on each of their rows. At the checks' own split no patient of one half died on a day of the other, and that nought was every twin's yardstick: 0.1.0 refuses twenty perfect twins of twenty. Read nine times, the fresh halves' own dates moved by weeks, at most one."""
    real = made.death_days(2, "P")
    refused = 0
    for seed in range(100, 120):
        outcome = made.checked(tmp_path, made.DEATH_HEAD, real, made.death_days(seed, "T"))
        assert "Date column died_on: A fresh half of the real table against the other: 0.00 per 10,000" in made.lines_of(outcome, "C4")
        refused += 1 if "C4" in made.failed(outcome) else 0
    assert refused <= 1


@pytest.mark.parametrize("more, twins", [("weight", 20), ("fee", 8)])
def test_a_person_s_whole_facts_meet_nobody_s_by_chance(tmp_path: pathlib.Path, more: str, twins: int) -> None:
    """Five facts of each patient and a sixth, a number of many values: a weight, which tells people apart, or a fee that follows from the others and meets another's whenever they do. Of so many second samples C5 refuses at most one. Red here on the fee with its pairs of people alike in every fact left out."""
    def table(seed: int, prefix: str) -> made.Rows:
        rows = made.with_facts(made.signs(seed, prefix), seed + 500)
        return made.with_weight(rows, seed + 900) if more == "weight" else made.with_fee(rows)

    real = table(1, "P")
    refused = 0
    for seed in range(100, 100 + twins):
        outcome = made.checked(tmp_path, made.SIGNS_HEAD + made.FACTS_HEAD + [more], real, table(seed, "T"), made.ANSWERS["signs"])
        assert "1 column(s) of numbers of many values" in made.lines_of(outcome, "C5")
        refused += 1 if "C5" in made.failed(outcome) else 0
    assert refused <= 1


def test_a_twin_that_mixes_the_facts_more_freely_copies_nobody(tmp_path: pathlib.Path) -> None:
    """Children of 0 to 23 months whose feeding goes with the age, but in one of a hundred. A twin that writes the feeding without the age gives a child of eight months the breast 60 times over, where one real child had it: C5 meets such children seventy times as often as in a fresh half, and nobody is copied (plan P4-D749). Three such twins pass. Red without the second look (`_mixed_freely`)."""
    head = made.SIGNS_HEAD + made.FEEDING_HEAD
    real = made.with_feeding(made.few_rows(made.signs(1, "P", 3000)), 41)
    for seed in (50, 51, 52):
        twin = made.with_feeding(made.few_rows(made.signs(seed, "T", 3000)), seed + 300, freely=True)
        outcome = made.checked(tmp_path, head, real, twin, made.ANSWERS["signs"])
        assert made.failed(outcome) == [], made.lines_of(outcome, "C5")
        assert "Read once more, for a twin that mixes its people's facts more freely" in made.lines_of(outcome, "C5")


def test_a_twin_that_writes_the_ages_of_a_few_people_together_copies_nobody(tmp_path: pathlib.Path) -> None:
    """Few people of an eye clinic are younger than 40, and the twin writes 37 for all of them, as the program does: `37, F, dry eye, no drops`, a few real people's as written, stands on some fifty of its own. Fifty real people are meant, and it passes. Red with the real ages read as they stand."""
    troubles = ["Dry eye"] * 9 + ["Cataract"] * 7 + ["Glaucoma"] * 9 + ["Macular degeneration"] * 6 + ["Diabetic retinopathy"] * 4

    def people(seed: int, first: int, together: bool) -> made.Rows:
        rng = random.Random(seed)
        rows: made.Rows = []
        for person in range(3400):
            age = min(max(round(rng.gauss(60, 12)), 19), 88)
            trouble = rng.choice(troubles) if age > 45 or rng.random() < 0.25 else "Dry eye"
            drops = rng.choice(("None", "None", "Latanoprost", "Timolol")) if trouble == "Glaucoma" else "None"
            rows += [[f"{first + person}", f"{37 if together and age < 40 else age}", rng.choice("FM"), trouble, drops, f"{rng.gauss(15, 3):.6f}"]]
        return rows

    head = ["patient_no", "age", "gender", "trouble", "drops", "pressure"]
    real = people(1, 100000, False)
    for seed in (2, 3):
        outcome = made.checked(tmp_path, head, real, people(seed, 900000, True))
        assert made.failed(outcome) == [], made.lines_of(outcome, "C5")


@pytest.mark.parametrize("together", [42, 20])
@pytest.mark.parametrize("facts", ["age", "age gender", "age access", "age gender access"])
def test_the_youngest_patients_written_as_one_age_are_copies_of_nobody(tmp_path: pathlib.Path, facts: str, together: int) -> None:
    """One patient in eight of a clinic is younger than 49 and the twin writes one age for all of them, as the program does: `42, F, fistula`, which one real patient holds as written, stands on some forty of its people, as many as are meant. Two such twins pass, with the age alone and with either or both of the other facts beside it. Red with the age alone where the real ages are read as they stand, and with 20 written where they are read as the nearest one the twin writes, 49 for everybody of 35 to 48."""
    kept = [0, *(made.ACCESS_HEAD.index(name) for name in facts.split()), 4]
    real = [[row[at] for at in kept] for row in made.accesses(1, 100000)]
    for seed in (2, 3):
        twin = [[row[at] for at in kept] for row in made.accesses(seed, 900000, together)]
        outcome = made.checked(tmp_path, [made.ACCESS_HEAD[at] for at in kept], real, twin, {"patient_no": "identifier"})
        assert made.failed(outcome) == [], made.lines_of(outcome, "C5")


def test_the_second_look_settles_what_the_first_says_of_an_age_at_its_place(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A good twin of the clinic, and the first look made to say that a combination with the ages at their place stands on too many of its people, as it says of 13 of 175 good twins of nineteen invented tables. The second look asks that with its own bounds, and the twin passes. Red with the first answer kept beside it (`_check_combinations`)."""
    monkeypatch.setattr(twin_checks, "_crowded_at_their_place", lambda *_sides: (1, 99))
    real, twin = made.accesses(1, 100000), made.accesses(101, 900000, together=42)
    assert made.failed(made.checked(tmp_path, made.ACCESS_HEAD, real, twin, {"patient_no": "identifier"})) == []


def test_an_age_is_read_at_its_place_among_people_not_among_rows() -> None:
    """Two patients of 20 and 21 with five visits each and eight older ones with one, in a table; the twin writes 20 for its two youngest, who have one visit like everybody. The second youngest is read as the twin's second youngest: 20. Red with rows counted for people (`_people_in_order`), by which a patient of 21 is read as one of 63."""
    ages = [20] * 5 + [21] * 5 + list(range(60, 68))
    real_units, twin_units = [0] * 5 + [1] * 5 + list(range(2, 10)), list(range(10))
    twin_ages = [20, 20, *range(60, 68)]
    read, known = twin_checks._as_the_twin_writes(
        ([ages], [{age: float(age) for age in ages}]), ([twin_ages], [{age: float(age) for age in twin_ages}]), (real_units, twin_units)
    )
    assert read == [[20] * 10 + list(range(60, 68))] and known


def test_a_part_of_the_twin_s_people_spreads_less_than_a_count_of_its_own() -> None:
    """A hundred people in the table and in the twin, two facts each. Twenty of the 41 real people with the first fact hold a second beside it, and forty of the twin's have the first: at most 33 of these hold both by chance, not the 39 of a count of its own. One real person holds the first fact and a third, which ten have and five of the twin's: allowed is what chance gives where one is expected, 6, though the twin writes the third fact half as often. Red with no share taken (`_most_uncopied`), and with one taken of a combination of ten real people or fewer as well (`_made_uncopied`)."""
    facts = {1: (11, 23), 2: (11, 21), 3: (12, 21), 4: (12, 23), 5: (11, 22)}
    held = {1: 1, 2: 20, 3: 50, 4: 9, 5: 20}
    counted = (held, [[facts[digest][at] for digest in held] for at in (0, 1)], [{11: 40, 12: 60}, {21: 75, 22: 20, 23: 5}])
    apart = {digest: 0.0 for digest in held}
    theirs = [*held, *[1] * 95]
    made_so = twin_checks._made_uncopied([digest for digest in held for _person in range(held[digest])], theirs, counted, apart, 0.0)
    allowed = {digest: twin_checks._most_uncopied(made_so[digest], twin_checks.MIXED_ONE_TAIL) for digest in held}
    assert allowed[2] == 33 and twin_checks._chance_count_at_most(20.0, twin_checks.MIXED_ONE_TAIL) == 39
    assert allowed[1] == twin_checks._chance_count_at_most(1.0, twin_checks.MIXED_ONE_TAIL) == 6


def _told(real: "dict[tuple[int, ...], int]", twin: "dict[tuple[int, ...], int]", one: "tuple[int, ...]") -> float:
    """On how many of the twin's people ``one`` combination would stand as far as those tell who hold every fact of it but one (`_all_but_one`), in two tables given as how many people hold which facts, one row each."""
    def table(people: "dict[tuple[int, ...], int]") -> "tuple[tuple[list[int], list[list[int]]], tuple[list[int], list[int]]]":
        rows = [facts for facts in people for _person in range(people[facts])]
        digests = [hash(facts) for facts in rows]
        return (digests, [[hash((at, facts[at])) for facts in rows] for at in range(len(one))]), (list(range(len(rows))), digests)

    (rows, mine), (written, theirs) = table(real), table(twin)
    return twin_checks._all_but_one(written, theirs, rows, mine, {hash(one): real[one]}, frozenset([hash(one)]))[hash(one)]


def test_those_beside_a_combination_tell_as_far_as_the_real_table_joins_its_facts() -> None:
    """Three facts of a child: the month, the feeding, the gender. (1) A twin that writes a month between the planned ones ten times as often tells of 28 beside one real child's combination; (2) no more where ten real children hold it, more than its facts tell there. (3) Where the month and the feeding seldom meet, and nobody of the other gender has both, 84 and 196 are told of and two are read; (4) so with those two facts alone. (5) A combination that one child holds by luck, and of which each of its facts tells seven or more, is read as one of seven. (6) But where any two of three facts meet often and the three never, sixty-seven told of leave no one child by chance, and two are read. Each line red with its own condition of `_all_but_one` left out."""
    planned = {(1, 1, 0): 400, (1, 1, 1): 400, (1, 2, 0): 200, (1, 2, 1): 200}
    between = {**planned, (9, 1, 0): 3, (9, 1, 1): 1, (9, 2, 0): 1, (9, 2, 1): 2}
    more = {**planned, (9, 1, 0): 28, (9, 1, 1): 30, (9, 2, 0): 14, (9, 2, 1): 15}
    assert 27 < _told(between, more, (9, 1, 1)) < 29
    assert 27 < _told({**between, (9, 1, 1): 10}, more, (9, 1, 1)) < 29
    apart = {(30, 1, 0): 70, (30, 1, 1): 70, (3, 1, 0): 500, (3, 1, 1): 500, (3, 3, 0): 1500, (3, 3, 1): 1500, (30, 3, 1): 1}
    assert _told(apart, {**apart, (30, 3, 1): 60}, (30, 3, 1)) < 2.5
    two = {(30, 1): 140, (3, 1): 1000, (3, 3): 3000, (30, 3): 1}
    assert _told(two, {**two, (30, 3): 60}, (30, 3)) < 2.5
    luck = {(1, 1, 0): 400, (1, 1, 1): 400, (1, 2, 0): 400, (1, 2, 1): 400, (9, 1, 0): 7, (9, 1, 1): 1, (9, 2, 0): 8, (9, 2, 1): 9}
    assert 30 < _told(luck, {**luck, (9, 1, 0): 36, (9, 1, 1): 34, (9, 2, 0): 37, (9, 2, 1): 35}, (9, 1, 1)) < 34
    never = {(0, 0, 0): 200, (0, 0, 1): 200, (0, 1, 0): 200, (1, 0, 0): 200, (0, 1, 1): 100, (1, 0, 1): 100, (1, 1, 0): 100, (1, 1, 1): 1}
    assert _told(never, {**never, (1, 1, 1): 60}, (1, 1, 1)) < 2.5


@pytest.mark.parametrize("between", [(0.03, 0.1), (0.01, 0.05)])
def test_a_fact_the_twin_writes_more_often_copies_nobody(tmp_path: pathlib.Path, between: "tuple[float, float]") -> None:
    """Children seen in planned months, now and then in another. A twin that writes the months between three times as often gives `14, M, solids`, one real child's, to fifteen and to eighteen of its own, and as many girls of 14 months stand beside them. Two such twins pass, and two that write them five times as often. Red without the people who hold every fact of a combination but one (`_all_but_one`)."""
    real = made.planned_months(1, 100000, between[0])
    for seed in (2, 3):
        outcome = made.checked(tmp_path, made.MONTHS_HEAD, real, made.planned_months(seed, 900000, between[1]), {"patient_no": "identifier"})
        assert made.failed(outcome) == [], made.lines_of(outcome, "C5")


def test_a_twin_with_more_usual_facts_copies_nobody(tmp_path: pathlib.Path) -> None:
    """Two rows a patient beside the age, the gender, the ward and the insurer; the twin has more middle ages, usual wards and usual insurers than the table, so that its patients stand more often where one real patient does. It passes, and is refused where one patient in twelve holds a real one's facts. Red with every real patient counted once (`_weighed`)."""
    head = made.SIGNS_HEAD + made.TAILS_HEAD
    real = made.with_tails(made.few_rows(made.signs(1, "P", 3000), 2), 41)
    twin = made.with_tails(made.few_rows(made.signs(50, "T", 3000), 2), 350, usual=1.2)
    outcome = made.checked(tmp_path, head, real, twin, made.ANSWERS["signs"])
    assert made.failed(outcome) == [], made.lines_of(outcome, "C5")
    facts = {row[0]: row[4:] for row in real}
    names = sorted(facts)
    copied = [row[:4] + (facts[names[int(row[0][1:])]] if int(row[0][1:]) % 12 == 5 else row[4:]) for row in twin]
    outcome = made.checked(tmp_path, head, real, copied, made.ANSWERS["signs"])
    assert made.failed(outcome) == ["C5"], made.lines_of(outcome, "C5")


def test_the_weighing_of_the_real_people_never_narrows_what_is_allowed() -> None:
    """Two hundred pairs of real people hold a combination a pair, six hundred more have one of three. Where the twin writes the pairs' facts twice as often as the table, a fresh half meets one person's more often by that; where it writes them half as often, no less often than unweighed. Red with a weighing that narrows as well (`_met_as_weighed`)."""
    people = (list(range(1000)), [person // 2 for person in range(400)] + [1000 + person % 3 for person in range(600)])
    pairs = {digest: 1.0 for digest in range(200)}
    others = {digest: 1.0 for digest in (1000, 1001, 1002)}
    assert twin_checks._met_as_weighed(people, {**{digest: 2.0 for digest in pairs}, **others}, 1, frozenset()) > 1.2
    assert twin_checks._met_as_weighed(people, {**{digest: 0.5 for digest in pairs}, **others}, 1, frozenset()) == 1.0


def test_a_twin_without_the_rare_levels_meets_real_people_more_often(tmp_path: pathlib.Path) -> None:
    """A twin that holds back the ages, wards and insurers few patients have: its patients are more alike than the real ones and stand where a real one stands more often, by chance alone. Of four such twins C5 refuses at most one. Red with the fresh halves read on all the real patients, those among them whose age, ward or insurer the twin writes nowhere."""
    head = made.SIGNS_HEAD + made.TAILS_HEAD
    real = made.with_tails(made.signs(1, "P", 1000), 41)
    refused = 0
    for seed in range(50, 54):
        outcome = made.checked(tmp_path, head, real, made.with_tails(made.signs(seed, "T", 1000), seed + 300, real), made.ANSWERS["signs"])
        refused += 1 if "C5" in made.failed(outcome) else 0
    assert refused <= 1


def test_the_usual_diagnoses_of_an_operation_are_nobody_s_own(tmp_path: pathlib.Path) -> None:
    """Patients who come for one operation share its usual diagnoses, and now and then two of them the very same six. Of twenty second samples each check refuses at most one. 0.1.0 read a code written in figures as a patient's reading, and its C3 refuses nineteen. Whole lists read against one split of this real table in halves, in which no two people of different halves share one, C3 refuses nineteen all the same."""
    real = made.usual_sets(28, "P")
    refused: "dict[str, int]" = {}
    for seed in range(5000, 5020):
        outcome = made.checked(tmp_path, made.DIAGNOSES_HEAD, real, made.usual_sets(seed, "T"), made.ANSWERS["diagnoses"])
        assert "0 of the twin's patients hold a real one's" not in made.lines_of(outcome, "C3")
        for code in made.failed(outcome):
            refused[code] = refused.get(code, 0) + 1
    assert all(refused[code] <= 1 for code in refused), refused


@pytest.mark.parametrize(
    ("late", "in_order"), [(0.0, True), (0.4, True), (0.0, False)],
    ids=["from the first hour", "four in ten from a later one", "rows in no order"],
)
def test_the_hours_of_a_stay_are_nobody_s_own_list(tmp_path: pathlib.Path, late: float, in_order: bool) -> None:
    """Every row holds the hour of the stay, 1, 2, 3 and on, or 3, 4, 5: two people of one first hour and as many rows hold one list. A twin whose longest stay is as long as the longest real one, which no other real stay comes near, passes. Red with a counter's lists read as the others are (`_lists_of_one`), be it one that begins at one or not."""
    def hours(seed: int, prefix: str, longest: int) -> made.Rows:
        rng = random.Random(seed)
        lengths = [min(round(rng.lognormvariate(2.3, 0.6)), 60) for _ in range(330)] + [longest]
        first = [rng.randrange(2, 7) if rng.random() < late else 1 for _ in lengths[1:]] + [3 if late else 1]
        stays = [list(range(length)) if in_order else rng.sample(range(length), length) for length in lengths]
        return [[f"{prefix}{person:05d}", str(first[person] + hour), f"{rng.gauss(80, 14):.1f}", made.stamp(rng)]
                for person, stay in enumerate(stays) for hour in stay]

    real, twin = hours(1, "P", 90), hours(2, "T", 90)
    outcome = made.checked(tmp_path, ["patient_no", "hour", "pulse", "taken_at"], real, twin)
    assert "On whole lists of hour:" in made.lines_of(outcome, "C3")
    assert made.failed(outcome) == [], made.lines_of(outcome, "C3")


WORDS_AMONG_NUMBERS = (
    "not detected", "> 10,000,000 IU/mL", "1200000 copies/mL", "2500000IU/mL", "2400000 units", "pending", "hemolyzed", "{0} mg/dL", "4.{0}x10^9/L",
    "1/2 tab", "{0}/80", "See Comment", "called to RN 8:{0}", "1:{0}0", "90 years or older", "call 319-555-0199 for this result",
    "100.12{0} kg", "week {0}", "1,2{0} units", "{0} visits",
)
WORDS_AMONG_DATES = ("unknown", "UNK-03-20{0}", "{0}-Mar-2022", "10:{0} PM", "Still In Hospital")
RESULTS = (">100", "<0.5", ">10000000", "> 10,000,000", "1 200 000", "2+", "5%", "--", "5-10", "2/3", "<10000", "$1,250,000.00", "12500*", "~5",
           "40 %", "1.250.000,50", "10-12.5")


def test_the_words_many_write_among_numbers_dates_or_times_stay(tmp_path: pathlib.Path) -> None:
    """Texts that twelve patients write alike, each number in them their own (`80 mg/dL`, `4.12x10^9/L`), in the real table and the same in the twin; among the days a day or an hour in another format; a number with marks and no letter, which two hold; and one patient's `hemolyzed, call 319-555-0199` beside the twelve who hold that telephone in other words. Every one passes: such words are nobody's. Red with any of them counted for the few who hold the very text."""
    real, twin = made.infusions(1, 100000, "bcdaeiou"), made.infusions(2, 900000, "fghkaeio")
    for rows, shift in ((real, 0), (twin, 1000)):
        for column, words in ((3, WORDS_AMONG_NUMBERS), (2, WORDS_AMONG_DATES), (5, ("noon", "{0} minutes past ten"))):
            for place, word in enumerate(words):
                for at in range(12):
                    rows[shift + 4 * (12 * place + at)][column] = word.format(11 + at)
        for place, result in enumerate(RESULTS):
            rows[shift + 1200 + 8 * place][3] = rows[shift + 1204 + 8 * place][3] = result
    real[2000][3] = "hemolyzed, call 319-555-0199"
    outcome = made.checked(tmp_path, made.INFUSIONS_HEAD, real, twin)
    assert made.failed(outcome) == [], made.lines_of(outcome, "C4")
    assert outcome.noted == () and "among its" not in made.lines_of(outcome, "C4")


def test_a_text_is_read_as_the_describing_step_reads_it() -> None:
    """Whether the numbers of a text point to one person is read twice, by the step that writes the twin and by its last check, each in its own code: on 18,000 texts, brackets, stops and nonbreaking spaces around many, they answer alike, among numbers and among dates and times. And both read the same days and hours as the column's own, in the format it is written in too, a day among hours as none. Were the check the stricter one, it would refuse twins of this version; were it the milder one, a mistake of the writer would pass."""
    words = ("", "pt", "chart", "room", "ref", "O2", "approx", "abc", "\u53e3", "seen by")
    numbers = (
        "4", "12", "95", "204", "1204", "90210", "1234567", "12.5", "100.1234", "1,234", "3/14", "3/14/2022", "3/2021", "5/10", "555-0142", "319-555-0142",
        "192.0.2.12", "14.03.2022", "123 45 6789", "+13195550142", "41.66, -91.53", "<10000", "1.250.000,50", "10:30", "1:1000", "1250000", "(+13195550142)",
        "319\u00a0555\u00a00142", "[3195550142]", "3195550142.0",
    )
    texts = [
        (f"{word}{joined}{number}" if word else number) + behind
        for word in words for joined in (" ", "", ": ", " #", "-", ". ") for number in numbers
        for behind in ("", " ml", " years", " (record)", ".", "*", ";", "?", " %.", "]")
    ]
    assert len(texts) == 18000 and sum(twin_checks._points_at_one(text) for text in texts) > 6000
    for timed in (False, True):
        assert [text for text in texts if twin_checks._points_at_one(text, timed) != inside_text._tells_by_its_numbers(text, timed)] == []
    for own in ("", "day-first-date", "layout {DD}-{MON}-{YY}", "layout {DD}-{MON}-{YYYY}"):
        for written in (
            "1934-03-17", "3/8/35", "18/03/1935", "Mar 20 1937", "20-Mar-1937", "March 20, 1937", "1937.03.20", "20.03.1937", "19370320", "1937-03", "Mar 1937", "1937",
            "1937-03-20 10:35", "1937-03-20T10:35:00Z", "03/20/1937 10:35 PM", "10:35", "10:35 PM", "10:35:20", "7:05 am", "7 pm", "0712", "25:10", "10:90 PM", "3/14",
            "Mar 14", "(10:35)", "1934-03-17.", "noon", "25-MAR-21", "25-MAR-2021", "25MAR2021", "Thu, 25 Mar 2021", "1937-Q1", "03/2019", "UN-MAR-2019",
        ):
            day = twin_checks._a_moment(written, twin_checks.AMONG_DATES) or twin_checks._date_among(written, own) is not None
            assert day == inside_text._reads_as_a_time(written, False, own), (own, written)
            assert twin_checks._a_moment(written, twin_checks.AMONG_TIMES) == inside_text._reads_as_a_time(written, True, own), written


def test_a_rare_text_of_common_words_stays_where_many_type_texts(tmp_path: pathlib.Path) -> None:
    """Amounts among which one cell in sixty is a text: `refused` and `pt asleep` of twenty patients each, and `pt refused` of two, in both tables. It passes: every word of it is one many write there, and it says nothing of anybody. Where hardly anybody types a text among the amounts, the two patients' words are theirs. Red with the words of a rare text not looked at, or looked at in every column."""
    real, twin = made.infusions(1, 100000, "bcdaeiou"), made.infusions(2, 900000, "fghkaeio")
    for rows in (real, twin):
        rows[2000][3] = rows[2004][3] = "pt refused"
    assert made.failed(made.checked(tmp_path, made.INFUSIONS_HEAD, real, twin)) == ["C4"]
    for rows in (real, twin):
        for at in range(20):
            rows[4 * at][3], rows[1000 + 4 * at][3] = "refused", "pt asleep"
    assert made.failed(made.checked(tmp_path, made.INFUSIONS_HEAD, real, twin)) == []


def test_an_amount_of_seven_figures_in_the_column_s_own_form_stays(tmp_path: pathlib.Path) -> None:
    """Amounts written `850000 vg`, one patient's `1650000 vg` in both tables: so the column writes its values, and a long one is no record number. Red with the column's own form judged as a text."""
    real, twin = made.infusions(1, 100000, "bcdaeiou"), made.infusions(2, 900000, "fghkaeio")
    for rows, seed in ((real, 5), (twin, 6)):
        rng = random.Random(seed)
        for row in rows:
            row[3] = f"{50000 * rng.randrange(4, 26)} vg"
        rows[17][3] = "1650000 vg"
    outcome = made.checked(tmp_path, made.INFUSIONS_HEAD, real, twin)
    assert made.failed(outcome) == [], made.lines_of(outcome, "C4")


def test_rare_ordinary_labels_of_a_short_list_stay(tmp_path: pathlib.Path) -> None:
    """A short list nobody answered about, with four labels of two patients each in both tables: the one group of the oldest that Safe Harbor allows, a long result beside its unit, a mark of an unknown day and an ordinary word. None says anything of a person. Red with any of the three readers of such labels off."""
    real, twin = made.infusions(1, 100000, "bcdaeiou"), made.infusions(2, 900000, "fghkaeio")
    for rows in (real, twin):
        for place, label in enumerate(("90 years or older", "1200000 IU/mL", "UNK-03-2022", "hemolyzed")):
            rows[40 + 8 * place][4] = rows[44 + 8 * place][4] = label
    outcome = made.checked(tmp_path, made.INFUSIONS_HEAD, real, twin)
    assert made.failed(outcome) == [], made.lines_of(outcome, "C4")


def test_a_rare_code_of_eight_figures_is_no_note(tmp_path: pathlib.Path) -> None:
    """A column answered `code` whose codes have eight figures, some a letter behind them, a dozen of them held by three patients each, in the real table and in the twin: a rare code is no identifier (the owner's ruling of 2026-12-18). Passes; a real telephone typed among them does not, nor a name inside a sentence. Red with a code in figures, or one with a letter, read as a text among numbers."""
    real, twin = made.infusions(1, 100000, "bcdaeiou"), made.infusions(2, 900000, "fghkaeio")
    head = made.INFUSIONS_HEAD[:4] + ["product_code"] + made.INFUSIONS_HEAD[5:]
    for rows in (real, twin):
        for at in range(len(rows)):
            rows[at][4] = f"{40152700 + (at // 12 if at < 144 else 20 + at % 40)}" + "A" * (at < 36)
    outcome = made.checked(tmp_path, head, real, twin, {"product_code": "code"})
    assert made.failed(outcome) == [], made.lines_of(outcome, "C4")
    for typed in ("319-555-0142", "ask Maria Brisk (daughter)"):
        real[200][4] = twin[200][4] = typed
        # ...the third check says so as well: that patient's other three codes came with it (plan P4-D776).
        assert "C4" in made.failed(made.checked(tmp_path, head, real, twin, {"product_code": "code"})), typed


SHARED_BY_MANY = ("results@lab.site.org", "https://www.site.org/leaflet", "123-45-6789")


def test_an_address_or_a_number_many_patients_share_stays(tmp_path: pathlib.Path) -> None:
    """A laboratory's mailbox, a hospital's page and a form's number written as a social security number, each held by twenty patients of the real table and of the twin, among the amounts, in two short lists and in the remarks; the first two also in words of each patient's own. And an `@` that is no address (`5mg@8.30`), which two patients hold. And a mailbox twenty patients have in one column, in the remark of one patient alone. Every one passes: a mailbox many share is nobody's. Red with an address sought whoever holds it, with each column counted by itself, and with an `@` alone read as one."""
    real, twin = made.asked_infusions(1, 100000, "bcdaeiou"), made.asked_infusions(2, 900000, "fghkaeio")
    for rows, shift, words in ((real, 0, "bdfg"), (twin, 1000, "hjkl")):
        for place, said in enumerate(SHARED_BY_MANY):
            for person in range(20):
                row = shift + 4 * (person + 20 * place)
                for column in (3, 4, 6, 7):
                    rows[row][column] = f"see {said} first"
                if place < 2:
                    rows[row + 1][7] = f"{words[person % 4]}{words[person // 4 % 4]}{person}a asked {said} today"
        for person in range(20):
            rows[shift + 500 + 4 * person][6] = "desk@ward.site.org"
        rows[shift + 400][7] = rows[shift + 404][7] = "5mg@8.30"
        rows[shift + 408][7] = "wrote to desk@ward.site.org"
    outcome = made.checked(tmp_path, made.ASKED_HEAD, real, twin, {"asked": "no"})
    assert made.failed(outcome) == [], made.lines_of(outcome, "C4")


def test_a_rare_code_written_as_a_web_address_stays(tmp_path: pathlib.Path) -> None:
    """A catalogue may write its codes as web addresses: one that two patients of the real table and two of the twin have, in a column answered `code`, passes, as any rare code does. Red with web addresses sought among codes."""
    real, twin = made.asked_infusions(1, 100000, "bcdaeiou"), made.asked_infusions(2, 900000, "fghkaeio")
    for rows, shift in ((real, 0), (twin, 1000)):
        rows[shift][6] = rows[shift + 4][6] = "https://codes.site.org/4711-5"
    outcome = made.checked(tmp_path, made.ASKED_HEAD, real, twin, {"asked": "code"})
    assert made.failed(outcome) == [], made.lines_of(outcome, "C4")


@pytest.mark.parametrize("kind", ["medicines", "signs", "labs", "operations", "two_lists"])
def test_of_twenty_perfect_twins_at_most_one_is_refused_by_a_check(tmp_path: pathlib.Path, kind: str) -> None:
    """Twenty second samples of four kinds of table, with the person's answers: each check refuses at most one."""
    make, head = made.KINDS[kind]
    people = 1500 if kind == "operations" else 200
    real = make(1, "P", people)
    refused = {"C1": 0, "C2": 0, "C3": 0, "C4": 0, "C5": 0}
    for seed in range(200, 220):
        for code in made.failed(made.checked(tmp_path, head, real, make(seed, "T", people), made.ANSWERS[kind])):
            refused[code] += 1
    assert max(refused.values()) <= 1, refused
