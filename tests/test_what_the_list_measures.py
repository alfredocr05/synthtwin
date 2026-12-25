"""The measures the quality list gained at version 0.1.1 see what they are named for (plans P4-D622 to P4-D625).

Each of them reads a twin on an invented table of 20,000 rows or more, which
the suite does not make; here each is held, in a few seconds, to the two
things a measure must do: read nothing wrong on a FRESH table drawn by the
same maker from another seed, the best any twin can do, and see the fault it
is there for on a table that has it. And the list's own rule for a minimum
(`kpi_rules.minimums_behind`): none stands behind the value recorded beside
it by more than the spread written there.
"""

from __future__ import annotations

import copy
import csv
import importlib
import io
import pathlib
import random
import re

import pandas as pd
import pytest

import hospital_orders as orders
import kpi_rules
import ordinary_items as items
import rare_texts
import twin_routes
import visit_events as visits

LEDGER = kpi_rules.load_ledger()


# -- a minimum stands at what was measured (plan P4-D624) ------------------------------------


def _behind(change: "dict[str, object]") -> "list[str]":
    entry: "dict[str, object]" = {
        "rule_kind": "at_most", "key_kinds": {"right": "at_least", "growth": "ratio_below", "leaks": "exact", "speed": "seconds_below"},
        "expected": {"faults": 3, "right": 70, "growth": 2.1, "leaks": 0, "speed": 60},
        "value_at": {"date": "2026-12-24", "value": {"faults": 3, "right": 70, "growth": 2.0, "leaks": 0, "speed": 9.0}},
        "spread": {"growth": 0.1},
    }
    entry.update(change)
    return kpi_rules.minimums_behind(entry)


@pytest.mark.parametrize("change, said", [
    ({}, ""),
    ({"spread": {}}, "2.1 of growth"),
    ({"expected": {"faults": 5, "right": 70}, "spread": {}}, "5 of faults"),
    ({"expected": {"faults": 3, "right": 60}, "spread": {}}, "60 of right"),
    ({"expected": {"faults": 5, "right": 60}, "spread": {"faults": 2, "right": 10}}, ""),
    ({"expected": {"faults": 5, "right": 60}, "spread": {"faults": 2, "right": 9}}, "60 of right"),
    ({"expected": {"faults": 5}, "spread": {"faults": "clock"}}, ""),
    ({"expected": 5, "value_at": {"date": "2026-12-24", "value": 3}, "spread": {}}, "5 of its value"),
    # a red key keeps its limit, and no spread is asked of it
    ({"expected": {"faults": 1}, "spread": {}}, ""),
    # no value of version 0.1.0 yet: said once, and only of a value older than it
    ({"expected": {"faults": 5}, "spread": "not measured"}, "raise its minimums"),
    ({"expected": {"faults": 5}, "spread": "not measured", "value_at": {"date": "2026-12-15", "value": {"faults": 3}}}, ""),
    # a spread that says nothing
    ({"spread": {"growth": 0}}, "nor, for each key"),
    ({"spread": {"growth": True}}, "nor, for each key"),
    ({"spread": {"growth": "a little"}}, "nor, for each key"),
    ({"spread": {"growth": 0.1, "gone": 1}}, "nor, for each key"),
    ({"spread": "some"}, "nor, for each key"),
])
def test_a_minimum_left_behind_its_value_is_named(change: "dict[str, object]", said: str) -> None:
    """Every way a bound may stand to its value: at it, behind it, behind it within a stated spread, red, or not yet measured.

    Red on: the comparison turned round for `at_least`; the spread not
    subtracted; `not measured` let stand beside a new value.
    """
    behind = _behind(change)
    assert (len(behind) == 1 and said in behind[0]) if said else behind == [], behind


def test_the_ledger_names_a_minimum_lowered_by_more_than_its_spread() -> None:
    """On the ledger itself: a minimum put back where an older version stood is a fault of the list, entry by entry.

    Red on: the call of `minimums_behind` taken out of
    `kpi_rules.integrity_problems`. MEASURED before the minimums were raised:
    79 entries, 271 keys.
    """
    put_back = {"K-S4-20": ("widest_spread_off_per_thousand", 20.0), "K-S3-65": ("tables", 107), "K-HZ-14": ("items_failing", 2)}
    ledger = copy.deepcopy(LEDGER)
    for entry in ledger["entries"]:
        if entry["id"] in put_back:
            key, older = put_back[entry["id"]]
            assert entry["expected"][key] != older, entry["id"]
            entry["expected"][key] = older
    found = kpi_rules.integrity_problems(ledger)
    assert len(found) == len(put_back) and all("stands behind" in problem for problem in found), found
    for entry_id, (key, _older) in put_back.items():
        assert any(problem.startswith(entry_id) and f" of {key} " in problem for problem in found), (entry_id, found)


# -- the answers a measuring program hands back (plan P4-D623) ------------------------------

# Files recorded as they were typed, and a program that only reads the word.
_TYPED_AS_RECORDED = {"tests/stage5_battery.py", "tools/measurements/kpi_types_and_flags.py", "tests/kpi_rules.py"}


def test_every_program_that_hands_answers_back_may_replace_its_own_description() -> None:
    """No measuring program or shared helper answers a questions file without the option an answered round needs.

    Version 0.1.0's check reads this computer's record of earlier
    descriptions and refuses the second round without it; 27 of the 102
    items of K-HZ-25 failed for that alone. Red on: `answers_back` put back
    to the two older words in any of them.
    """
    root = kpi_rules.REPO_ROOT
    files = [p for p in sorted((root / "tests").glob("*.py")) if not p.name.startswith("test_")] + sorted(kpi_rules.MEASUREMENTS.glob("*.py"))
    without = []
    for path in files:
        text, name = path.read_text(encoding="utf-8"), path.relative_to(root).as_posix()
        answers = '"--answers"' in text or "answers_back(" in text
        if answers and name not in _TYPED_AS_RECORDED and not re.search(r"answers_back\(|--replace-description|replace_description=True", text):
            without.append(name)
    assert without == []
    assert kpi_rules.answers_back("q.json") == ["--answers", "q.json", "--replace-description"]


def test_a_count_of_days_is_answered_for_as_the_person_who_holds_it(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """K-S3-60's program hands `no` back where a run asks whether day counts are ZIP codes, and so measures them as the dates they are.

    Red on: the answer not handed back. 29 of its 42 declared columns were
    then twinned as held numbers, and the list asked nothing of them.
    """
    monkeypatch.syspath_prepend(str(kpi_rules.MEASUREMENTS))
    driver = importlib.import_module("kpi_counted_dates")
    cells = driver.battery.cells(driver.battery.BY_NAME["xl_date"], 300, 0)[0]
    came = driver._quiet_trip(tmp_path / "days", cells, "excel-1900")
    assert [came.get(step) for step in ("profile", "generate", "twin", "source")] == [0, 0, 0, 0]
    assert isinstance(came["facts"], driver.contract.DatetimeFacts) and came["facts"].count_form is not None


def test_the_description_alone_is_a_road_taken_on_purpose(monkeypatch: pytest.MonkeyPatch) -> None:
    """The two programs that judge the twin of the description alone say so in their code, and the switch is the product's own.

    Red on: the call dropped from `kpi_stage5.py`, whose files are compared
    byte for byte with a recording made on a computer that kept no record.
    """
    from synthtwin import cli

    monkeypatch.setattr(cli, "_INSIDE_RECORD_SHIPPED", True)
    kpi_rules.the_description_alone()
    assert cli._INSIDE_RECORD_SHIPPED is False
    for driver in ("kpi_stage5.py", "kpi_reliability_battery.py"):
        assert "kpi_rules.the_description_alone()" in (kpi_rules.MEASUREMENTS / driver).read_text(encoding="utf-8"), driver


# -- each item keeps its own numbers, and a spoiled twin is refused (plan P4-D622) ----------


def _rewritten(text: str, change: "dict[str, str]") -> str:
    """The table with the numbers of some items replaced: each item of ``change`` takes the numbers of the one named beside it."""
    header, *rows = csv.reader(io.StringIO(text))
    item, value = header.index("ITEM"), header.index("VALUE")
    pool: "dict[str, list[str]]" = {}
    for row in rows:
        pool.setdefault(row[item], []).append(row[value])
    draw = random.Random("rewritten")
    for row in rows:
        if row[item] in change:
            row[value] = draw.choice(pool[change[row[item]]])
    held = io.StringIO()
    csv.writer(held, lineterminator="\n").writerows([header, *rows])
    return held.getvalue()


def test_an_item_that_takes_another_item_s_numbers_is_called_made_up() -> None:
    """83 items: a fresh table is right on nearly all, and an item written with the numbers of another is not.

    Red on: the share outside the real ends not asked (an acidity written with the numbers of a protein lies outside them, its
    middle within a tenth); the middle not asked (a troponin written with the numbers of an enzyme lies inside them, its middle
    ten times the real one); the shift not asked (a haematocrit written with the numbers of a gas: inside, a fifth too high).
    """
    said: "dict[str, str]" = {}
    for kind in items.MEASURED:
        said.update(items.judged(items.table(kind, 1), items.table(kind, 2)))
    assert len(said) == 83
    assert sum(1 for word in said.values() if word == "right") >= 78, said
    assert "made up" not in said.values(), said
    taken = {"PH": "TOTAL PROTEIN", "TROPONIN NG/L": "LDH", "HEMATOCRIT": "PCO2"}
    found = items.judged(items.table("labs", 1), _rewritten(items.table("labs", 2), taken))
    assert {item: found[item] for item in taken} == {"PH": "made up", "TROPONIN NG/L": "made up", "HEMATOCRIT": "off"}


def test_a_column_whose_item_names_the_measurement_is_said_to_be_keyed() -> None:
    """The person who holds a long table says of its values what each question lets them say; left blank, the question is one nobody answered.

    Red on: `keyed` said nowhere but where that word stands (the other two
    questions of the same column left blank).
    """
    for knows, person, column in ((items.KNOWS, items.PERSON, "VALUE"), (orders.KNOWS, orders.PERSON, "DOSE")):
        said = [twin_routes.truthful(column, choices, person, ("AGE",), knows)
                for choices in (["keyed", "keep"], ["no", "yes", "not sure"], ["keep", "measurement", "code", "identifier"])]
        assert said == ["keyed", "no", "measurement"], column


def test_a_name_and_a_date_of_birth_are_said_to_be_what_they_are() -> None:
    """The person who holds the table of stays says of the name that it identifies the person, beside their number, and of the date of birth that it is one.

    Red on: the person question answered `keep` for every column but the
    number (the name said to repeat for another reason); the date of birth
    said to name no date.
    """
    people = ["keep", "identifier", "record", "not sure"]
    said = {column: twin_routes.truthful(column, choices, items.PERSON, items.ELEMENTS, items.STAYS_KNOWS, choices is people)
            for column, choices in (("PATIENT_NO", people), ("PATIENT_NAME", people), ("PHONE", people), ("BIRTH_DATE", ["no", "yes", "not sure"]))}
    assert said == {"PATIENT_NO": "identifier", "PATIENT_NAME": "identifier", "PHONE": "keep", "BIRTH_DATE": "yes"}


def test_each_spoiled_twin_holds_what_its_name_says() -> None:
    """The seven spoiled twins K-RU-14 hands to `synthtwin check`: each holds real cells where its name says, in the same table.

    Red on: a way of `SPOILED` that puts nothing in.
    """
    real, twin = items.stays(1, rows=3000, patients=600), items.stays(2, rows=3000, patients=600)
    header, *ours = csv.reader(io.StringIO(real))
    before = {tuple(row) for row in csv.reader(io.StringIO(twin))}
    for way in items.SPOILED:
        _header, *theirs = csv.reader(io.StringIO(items.spoiled(way, real, twin)))
        assert _header == header and len(theirs) == 3000, way
        put_in = [row for row in theirs if tuple(row) not in before]
        assert len(put_in) >= 3, way
        held = {cell for row in ours for cell in row}
        assert all(any(cell in held for cell in row[1:] + row[:1]) for row in put_in), way
    with pytest.raises(ValueError, match="no way"):
        items.spoiled("kindly", real, twin)


# -- what few patients' texts a twin may never write (plan P4-D625) --------------------------


def _notes(rows: "list[tuple[str, str, str, str]]") -> str:
    return "PATIENT_NO,SEEN_ON,MEDICINE,NOTE\n" + "".join(",".join(row) + "\n" for row in rows)


REAL_NOTES = _notes([(f"P{who:03d}", "2024-03-05", "ASPIRIN", "Resolved on 1/9/2024 at 10:00") for who in range(20)] + [
    ("P900", "2024-03-05", "RARELY GIVEN", "Seen by Dr. Hathaway on 3/5/2024 at 09:10"),
    ("P901", "2024-03-06", "RARELY GIVEN", "Call the brother at 319-555-0142"),
    ("P902", "2024-03-07", "RARELY GIVEN", "Outside record 88412207 sent"),
])


@pytest.mark.parametrize("cells, found", [
    # a stock text many patients hold, its day and all, and a rare NAME: neither points at a person
    (("P1", "2024-08-01", "RARELY GIVEN", "Resolved on 1/9/2024 at 10:00"), {}),
    (("P1", "2024-08-01", "ASPIRIN", "Seen by Dr. Hathaway on 3/5/2024 at 09:10"), {"days": 1, "words": 1}),
    # the same text where the row's own day is that day: the day is the row's, the name still a person's
    (("P1", "2024-03-05", "ASPIRIN", "Seen by Dr. Hathaway on 3/5/2024 at 09:10"), {"words": 1}),
    (("P1", "2024-08-01", "ASPIRIN", "call the BROTHER at  319-555-0142"), {"contacts": 1, "words": 1}),
    (("P1", "2024-08-01", "ASPIRIN", "Outside record 88412207 sent"), {"numbers": 1, "words": 1}),
    # made up around a real name: the text is new, the name is not
    (("P1", "2024-08-01", "ASPIRIN", "Resolved by Hathaway on 7/7/2024 at 10:00"), {"words": 1}),
    (("P1", "2024-08-01", "ASPIRIN", ""), {}),
])
def test_each_thing_that_points_at_a_person_is_counted(cells: "tuple[str, str, str, str]", found: "dict[str, int]") -> None:
    """One twin row at a time against 23 invented real rows: a day, a long number, a contact form, a word of few patients.

    Red on: `elsewhere` not asked; spaces and capitals not ignored; the
    words read in the columns of names as well (the rare medicine).
    """
    real = rare_texts.Real(REAL_NOTES, "PATIENT_NO")
    assert real.typed == ["NOTE"]
    assert rare_texts.counted(real, _notes([cells])) == {**dict.fromkeys(rare_texts.WAYS, 0), **found}


def test_rare_texts_kept_as_they_stand_are_caught() -> None:
    """THE MUTANT of K-RU-04: a twin that keeps 1 in 50 of its notes as few patients' real ones stand writes days, numbers, contacts and names.

    A version of the reading that kept rare names as they stand was found to
    copy typed notes word for word on two of eight public tables. Red on:
    any of the four ways not counted.
    """
    real = items.notes(1)
    held = rare_texts.Real(real, items.PERSON)
    fresh = rare_texts.counted(held, items.notes(2))
    assert (fresh["days"], fresh["numbers"], fresh["contacts"]) == (0, 0, 0), fresh
    kept = rare_texts.counted(held, items.kept_as_they_stand(real, items.notes(2)))
    assert min(kept["days"], kept["numbers"], kept["contacts"], kept["words"] - fresh["words"]) >= 50, (kept, fresh)


# -- what a study of medicine orders asks (plan P4-D624) ------------------------------------


def test_the_79_answers_hold_on_a_fresh_table_and_fall_on_a_shuffled_one() -> None:
    """Three fresh tables answer all 79 within reach of the truth; the same rows with each column shuffled lose the dose and most else.

    The truth and the spread of each answer are those of 40 tables of other
    seeds, written in the module; here six more tables say the same truth.
    Red on: one number of `STANDARD` moved by three of its spreads; the shuffle
    leaving a dose beside its medicine and the patient's age and weight.
    """
    tables = {seed: orders.read(orders.make(seed)) for seed in (1, 2, 3)}
    right = orders.within_reach([orders.answers(table) for table in tables.values()])
    assert sum(of for _held, of in right.values()) == 79 and right["dose"] == [17, 17], right
    assert sum(held for held, _of in right.values()) >= 78, right
    mixed = orders.within_reach([orders.answers(orders.shuffled(table, 0)) for table in tables.values()])
    assert mixed["dose"][0] <= 6 and sum(held for held, _of in mixed.values()) <= 25, mixed
    again = orders.standard(tables=6, first_seed=2000)
    assert sorted(again) == sorted(orders.STANDARD)
    apart = {name: abs(again[name][0] - truth) / spread for name, (truth, spread) in orders.STANDARD.items()}
    assert max(apart.values()) < 1.8, max(apart, key=lambda name: apart[name])


def test_blanks_facts_and_likeness_are_whole_on_a_fresh_table_and_lost_on_a_shuffled_one() -> None:
    """The five readings beside the 79: each at its best on a fresh table, each far from it once the columns are shuffled.

    Red on: the shuffle leaving a length beside its medicine.
    """
    real, fresh = orders.read(orders.make(1)), orders.read(orders.make(2))
    mixed = orders.shuffled(real, 0)
    explained, other_way = orders.blank_as_the_medicine_says(fresh)
    assert (explained, other_way) == (1.0, 0.0)
    assert orders.blank_as_the_medicine_says(mixed)[0] < 0.1
    assert min(orders.one_value(fresh).values()) == 1.0
    # a death is rare, so most shuffled stays hold one answer still: "No"
    assert max(share for fact, share in orders.one_value(mixed).items() if fact != "DIED") < 0.1
    for reading, near, far in ((orders.beside_the_facts, 0.06, 0.09), (orders.likeness, 0.05, 0.15)):
        assert orders.apart(reading(real), reading(fresh)) < near, reading
        assert orders.apart(reading(real), reading(mixed)) > far, reading
    assert abs(orders.level_at_the_next_stay(real) - orders.level_at_the_next_stay(fresh)) < 0.05
    assert abs(orders.level_at_the_next_stay(mixed)) < 0.1 < orders.level_at_the_next_stay(real)


def test_a_stay_is_counted_once_and_no_stay_is_not_a_stay() -> None:
    """Two short stays whose rows differ by two and a long one whose rows are all alike; and clinic rows, each of its own unit.

    Counting pairs of rows lets a few long stays decide, and 0.1.0's own twins
    read as good as the real table that way. Red on: a stay counted as often as
    it has rows; the rows without a stay read as one stay.
    """
    given = pd.Series([0.0, 2.0, 8.0, 10.0] + [5.0] * 6)
    stays = pd.Series(["short", "short", "other", "other"] + ["long"] * 6)
    # inside each stay 2, 2 and 0, so 4/3 a stay, of 68/9 over all rows
    assert orders._inside(given, stays) == pytest.approx(1 - (4 / 3) / (68 / 9))
    table = orders.read(orders.make(1))
    clinic = table.index[table[orders.STAY] == ""]
    assert len(clinic) > 100
    table.loc[clinic, "UNIT"] = [f"Clinic {place}" for place in range(len(clinic))]
    assert orders.one_value(table)["UNIT"] == 1.0


# -- what never happens in an emergency visit (plan P4-D624) --------------------------------


def test_what_never_happens_is_seen_when_it_happens() -> None:
    """Out of order, twice, together, written down before it happened, and in another form: nought on a fresh table, each seen when it is there.

    Red on: `never` reading the pairs of events of all visits together; the
    second of a stamp not told apart from its minute.
    """
    real, fresh = visits.read(visits.make(1, patients=600)), visits.read(visits.make(2, patients=600))
    assert set(visits.never(fresh).values()) == {0.0} and visits.written_before(fresh) == 0
    assert max(visits.forms_apart(real, fresh).values()) < 0.05
    mixed = visits.shuffled(real, 0)
    seen = visits.never(mixed)
    assert seen["order"] > 0.3 and seen["twice"] > 0.2 and seen["together"] > 0.5, seen
    assert visits.written_before(mixed) > 3000
    assert max(visits.forms_apart(real, visits.spoiled_stamps(fresh)).values()) > 0.9
