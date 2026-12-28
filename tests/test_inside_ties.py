"""The dates zone's ties and the relations zone's identities (lane STATS-B): a chained gap placed by the other columns of its row, the columns it places dealt again on it, and a record-number column equal to another on the rows of some levels.

THE GAPS THEY CLOSE (the reliability battery, K-RU-01, on the batch 4z
head): an operation's minutes on the cases table followed its service
alone, so a regression of the duration on the case's class and urgency, a
recovery time's rank correlation with the duration and a logistic of a
critical-care stay on the hours all read nothing (0 of 9 runs each); and
the accounts table's subscriber, the patient exactly where the
relationship is `Self`, was never the twin's patient (0 of 9).

AND THE IDENTITY SHIPPED (lane SAME, plan decisions P4-D664 and P4-D665): release 0.1.0 kept the rule in its record and
held it back from the twin, whose subscriber column lost its count of different values with it (15,348 for 13,850 on
the accounts table of 20,000 rows). The rows outside the rule now share what its rows leave: as many different numbers,
as many cells of each form; and a number that may be another person's real one is copied nowhere.

Machine-free: invented tables of a few thousand rows, drawn here from a
seed, read by the zones' own functions.
"""

import dataclasses
import datetime
import math
import random
import types

import pytest

from synthtwin import cli, generation, inside_dates, inside_relations, inside_text, parsing, twinstore

EPOCH = datetime.datetime(2022, 3, 1, 7, 30)
SERVICES = ("GEN", "ORTHO", "CARD")


def _cases(rows: int, seed: int) -> "dict[str, list[str]]":
    """Cases: a service and an urgency set an operation's minutes; a critical-care stay follows the minutes."""
    draw = random.Random(f"ties-{seed}")
    out: "dict[str, list[str]]" = {"service": [], "emergency": [], "incision": [], "close": [], "critical": []}
    for _row in range(rows):
        service = draw.choice(SERVICES)
        emergency = draw.random() < 0.2
        start = EPOCH + datetime.timedelta(days=draw.randrange(300), minutes=15 * draw.randrange(30))
        minutes = math.exp(draw.gauss({"GEN": 4.2, "ORTHO": 4.5, "CARD": 5.1}[service] + 0.5 * emergency, 0.4))
        close = start + datetime.timedelta(minutes=max(5, int(round(minutes))))
        critical = draw.random() < 1.0 / (1.0 + math.exp(-(-4.0 + 0.6 * minutes / 60.0)))
        out["service"] += [service]
        out["emergency"] += ["Y" if emergency else "N"]
        out["incision"] += [start.strftime("%Y-%m-%d %H:%M")]
        out["close"] += [close.strftime("%Y-%m-%d %H:%M")]
        out["critical"] += ["Y" if critical else "N"]
    return out


def _levels(cells: "list[str]") -> "list[str]":
    counts: "dict[str, int]" = {}
    for cell in cells:
        counts[cell] = counts.get(cell, 0) + 1
    return [cell for _count, cell in sorted((-count, cell) for cell, count in counts.items())]


def _zone_and_sources(table: "dict[str, list[str]]") -> "tuple[dict[str, object], inside_dates.Census, list[inside_dates.TieSource]]":
    rows = len(table["service"])
    gathered = inside_dates.census("", {}, (), False)
    for name in ("service", "emergency", "incision", "close", "critical"):
        inside_dates.take_column(gathered, name, table[name])
    zone = inside_dates.zone_of(gathered)
    at = inside_dates.tie_rows(rows)
    sources = [inside_dates.TieSource(name, "label", [table[name][row] for row in at], [], _levels(table[name]), place)
               for name, place in (("service", 0), ("emergency", 1), ("critical", 4))]
    return zone, gathered, sources


def _minutes(cells: "dict[str, list[str]]", row: int) -> float:
    first = datetime.datetime.strptime(cells["incision"][row], "%Y-%m-%d %H:%M")
    second = datetime.datetime.strptime(cells["close"][row], "%Y-%m-%d %H:%M")
    return (second - first).total_seconds() / 60.0


def _twin(table: "dict[str, list[str]]", seed: int) -> "dict[str, list[str]]":
    """A twin as the zones before the ties leave it: each service's minutes and the critical-care cells shuffled
    apart from the urgency and the minutes."""
    draw = random.Random(f"twin-{seed}")
    rows = len(table["service"])
    out = {name: list(cells) for name, cells in table.items()}
    for service in SERVICES:
        mine = [row for row in range(rows) if table["service"][row] == service]
        minutes = [_minutes(table, row) for row in mine]
        draw.shuffle(minutes)
        for row, value in zip(mine, minutes):
            start = datetime.datetime.strptime(table["incision"][row], "%Y-%m-%d %H:%M")
            out["close"][row] = (start + datetime.timedelta(minutes=value)).strftime("%Y-%m-%d %H:%M")
    draw.shuffle(out["critical"])
    return out


def _mean(values: "list[float]") -> float:
    return sum(values) / len(values)


def test_a_gap_is_tied_to_its_row_and_dealt_again_within_its_cells() -> None:
    """The chain incision -> close is tied to the urgency; on a twin whose minutes ignore it, the ties deal each
    service's own minutes again so the urgent cases' minutes are longer, every gap stays one of its service's own and
    every close stays after its incision (mutants: no term enters; the twin's gaps not dealt; the cell ignored)."""
    table = _cases(4000, 1)
    zone, gathered, sources = _zone_and_sources(table)
    chain = zone["columns"]["close"]["chain"]  # type: ignore[index]
    assert chain["reference"] == "incision"
    assert inside_dates.tie_chains(zone, gathered, inside_dates.tie_rows(4000), sources) >= 1
    tie = chain["tie"]
    assert ["emergency", "level", "Y"] in tie["terms"] or ["emergency", "level", "N"] in tie["terms"]
    assert inside_dates.tied(zone)
    assert set(inside_dates.tie_columns(zone)) >= {"emergency", "critical"}
    # ...and the dates the ties read are the chain's two columns alone (a twin's other date columns are never read).
    assert inside_dates.tie_dates(zone) == ["incision", "close"]
    twin = _twin(table, 2)
    rows = len(table["service"])
    urgent = [row for row in range(rows) if twin["emergency"][row] == "Y"]
    routine = [row for row in range(rows) if twin["emergency"][row] == "N"]
    before = _mean([_minutes(twin, row) for row in urgent]) / _mean([_minutes(twin, row) for row in routine])
    moved = inside_dates.tied_again(zone, {name: list(cells) for name, cells in twin.items()}, rows, 7)
    assert "close" in moved and "incision" not in moved
    after_cells = dict(twin)
    after_cells["close"] = moved["close"]
    after = _mean([_minutes(after_cells, row) for row in urgent]) / _mean([_minutes(after_cells, row) for row in routine])
    real = _mean([_minutes(table, row) for row in urgent]) / _mean([_minutes(table, row) for row in routine])
    assert before < 1.1 < real
    assert abs(after - real) < 0.5 * (real - 1.0), (before, after, real)
    for service in SERVICES:
        mine = [row for row in range(rows) if twin["service"][row] == service]
        assert sorted(_minutes(twin, row) for row in mine) == sorted(_minutes(after_cells, row) for row in mine)
    assert all(_minutes(after_cells, row) >= 0 for row in range(rows))
    again = inside_dates.tied_again(zone, {name: list(cells) for name, cells in twin.items()}, rows, 7)
    assert again == moved


def test_the_columns_a_gap_places_are_dealt_again_on_the_twin_s_gaps() -> None:
    """A two-level column after the chain that the gap places (a critical-care stay on the minutes) is a dependent of
    the tie: dealt again among its rows, its counts kept, it follows the twin's minutes again; a column another zone
    writes (`exclude`) is left as it stands (mutants: no dependent fitted; the dependent not dealt)."""
    table = _cases(4000, 3)
    zone, gathered, sources = _zone_and_sources(table)
    inside_dates.tie_chains(zone, gathered, inside_dates.tie_rows(4000), sources)
    dependents = zone["columns"]["close"]["chain"]["tie"]["dependents"]  # type: ignore[index]
    assert [entry["column"] for entry in dependents] == ["critical"]
    twin = _twin(table, 4)
    rows = len(table["service"])
    moved = inside_dates.tied_again(zone, {name: list(cells) for name, cells in twin.items()}, rows, 5)
    assert sorted(moved["critical"]) == sorted(twin["critical"])
    after = dict(twin)
    after["close"], after["critical"] = moved["close"], moved["critical"]

    def gap_by_stay(cells: "dict[str, list[str]]") -> float:
        stay = [_minutes(cells, row) for row in range(rows) if cells["critical"][row] == "Y"]
        rest = [_minutes(cells, row) for row in range(rows) if cells["critical"][row] == "N"]
        return _mean(stay) / _mean(rest)

    assert gap_by_stay(twin) < 1.1 < gap_by_stay(table)
    assert gap_by_stay(after) > 1.0 + 0.5 * (gap_by_stay(table) - 1.0), (gap_by_stay(after), gap_by_stay(table))
    kept = inside_dates.tied_again(zone, {name: list(cells) for name, cells in twin.items()}, rows, 5,
                                   exclude={"critical"})
    assert "critical" not in kept and "close" in kept


def test_a_gap_no_column_places_keeps_no_tie() -> None:
    """A chain whose gap no other column of its row moves holds no tie, and the twin's dates are not written again
    (mutant: the gate not read)."""
    table = _cases(3000, 5)
    draw = random.Random(11)
    draw.shuffle(table["emergency"])
    draw.shuffle(table["critical"])
    zone, gathered, sources = _zone_and_sources(table)
    inside_dates.tie_chains(zone, gathered, inside_dates.tie_rows(3000), sources)
    assert not inside_dates.tied(zone)
    assert inside_dates.tied_again(zone, {name: list(cells) for name, cells in table.items()}, 3000, 1) == {}


def _accounts(rows: int, seed: int) -> "dict[str, list[str]]":
    draw = random.Random(f"accounts-{seed}")
    out: "dict[str, list[str]]" = {"patient": [], "subscriber": [], "relationship": [], "staff": []}
    for _row in range(rows):
        patient = f"P{draw.randrange(1000000, 1900000)}"
        relation = draw.choices(("Self", "Spouse", "Child"), (0.6, 0.25, 0.15))[0]
        out["patient"] += [patient]
        out["relationship"] += [relation]
        out["subscriber"] += [patient if relation == "Self" else f"Q{draw.randrange(1000000, 1900000)}"]
        out["staff"] += [f"E{draw.randrange(10000, 10040)}"]
    return out


def test_a_record_number_equal_to_another_on_some_levels_is_held_in_the_twin() -> None:
    """The subscriber is the patient exactly where the relationship is `Self`: the identity is found by that label
    and no other, and the twin's subscriber is written as the twin's own (made-up) patient on those rows and on no
    other (mutants: the label's levels not read; the rule not held)."""
    table = _accounts(3000, 1)
    rules = inside_relations.identities_of({"patient": table["patient"], "subscriber": table["subscriber"],
                                            "staff": table["staff"]}, {"relationship": table["relationship"]})
    assert rules == [{"column": "subscriber", "equals": "patient", "by": "relationship", "levels": ["Self"]}]
    twin = {"patient": [f"X{row:07d}" for row in range(3000)], "subscriber": [f"Y{row:07d}" for row in range(3000)],
            "relationship": list(table["relationship"])}
    written = inside_relations.identities_held(rules, twin)
    assert list(written) == ["subscriber"]
    for row in range(3000):
        own = twin["relationship"][row] == "Self"
        assert (written["subscriber"][row] == twin["patient"][row]) is own
    assert all(cell[:1] in ("X", "Y") for cell in written["subscriber"])


def _made_up(cells: "list[str]", letter: str, draw: random.Random) -> "list[str]":
    """A column as the description's twin writes it: as many different made-up numbers of the same length, each on as
    many rows, on rows of their own."""
    width = len(cells[0]) - len(letter)
    figures = draw.sample(range(10 ** (width - 1), 10 ** width), len(set(cells)))
    name = {cell: f"{letter}{figures[at]}" for at, cell in enumerate(sorted(set(cells)))}
    out = [name[cell] for cell in cells]
    draw.shuffle(out)
    return out


def _families(rows: int, seed: int) -> "tuple[dict[str, list[str]], dict[str, list[str]]]":
    """Accounts of 4,000 patients and a twin of them as drawn: the subscriber is the patient on the `Self` rows; on the
    others, three times in ten another patient of the table, else a person outside it."""
    draw = random.Random(f"families-{seed}")
    patients = [f"P{number}" for number in draw.sample(range(1000000, 9999999), 4000)]
    people = [f"P{number}" for number in draw.sample(range(1000000, 9999999), 1500)]
    real: "dict[str, list[str]]" = {"patient": [], "subscriber": [], "relationship": []}
    for _row in range(rows):
        patient = draw.choice(patients)
        relation = draw.choices(("Self", "Spouse", "Child"), (0.6, 0.25, 0.15))[0]
        other = draw.choice(patients if draw.random() < 0.3 else people)
        while other == patient:
            other = draw.choice(people)
        real["patient"] += [patient]
        real["relationship"] += [relation]
        real["subscriber"] += [patient if relation == "Self" else other]
    twin = {"patient": _made_up(real["patient"], "X", draw), "subscriber": _made_up(real["subscriber"], "Y", draw),
            "relationship": draw.sample(real["relationship"], rows)}
    return real, twin


def _share_on(cells: "list[str]", others: "list[str]") -> float:
    """Of the rows where a column does not equal another, the share whose number stands on a row where it does."""
    under = {cell for cell, other in zip(cells, others) if cell == other}
    outside = [cell for cell, other in zip(cells, others) if cell != other]
    return sum(1 for cell in outside if cell in under) / len(outside)


def test_the_rows_outside_an_identity_share_the_numbers_its_rows_leave() -> None:
    """With the rule held, the column holds as many different numbers as it did (the count the description publishes),
    on the outside rows a number of the rule's rows as often as in the real table, and no outside row meets the rule by
    accident; no number is made (mutants: every number of the outside rows left to stand, `asked` as many as they
    hold; the share `among` not read)."""
    real, twin = _families(8000, 1)
    rules = inside_relations.identities_of({"patient": real["patient"], "subscriber": real["subscriber"]},
                                           {"relationship": real["relationship"]}, ("patient",))
    assert [rule["levels"] for rule in rules] == [["Self"]]
    written = inside_relations.identities_held(rules, twin)["subscriber"]
    for row in range(8000):
        assert (written[row] == twin["patient"][row]) is (twin["relationship"][row] == "Self"), row
    assert len(set(written)) == len(set(twin["subscriber"])) == len(set(real["subscriber"]))
    assert abs(_share_on(written, twin["patient"]) - _share_on(real["subscriber"], real["patient"])) < 0.03
    assert set(written) <= set(twin["patient"]) | set(twin["subscriber"])


def _held_twin(columns: "dict[str, list[str]]") -> "generation.Twin":
    return generation.Twin(names=tuple(columns), write_header=True, n_rows=len(next(iter(columns.values()))), columns=(),
                           rows=(), outcomes=(), deviations=(), approximations=(), remarks=(), words_drawn=0, seed=0,
                           held_columns=tuple(twinstore.held_column(cells) for cells in columns.values()))


def _record_of(rules: "list[dict[str, object]]", real: "list[str]") -> "dict[str, object]":
    """A record holding some identities and the filter of the subscriber's real values few people hold."""
    entry = inside_text.rare_values_entry(real, [], None, 11)
    return {"zones": {inside_relations.IDENTITIES: {"version": 1, "rules": rules},
                      inside_text.RARE_ZONE: inside_text.rare_zone_of({"subscriber": entry})}}


def _finished(twin: "generation.Twin", record: "dict[str, object]", cleared: bool = True) -> "list[list[str]]":
    """The twin's columns with the record's identities held, the numbers they copy cleared first as `cli._twin_drawn`
    clears them."""
    if cleared:
        twin = cli._identities_cleared(twin, record)
    twin = cli._identities_held(twin, types.SimpleNamespace(columns=()), record)
    assert twin.held_columns is not None
    return [twinstore.column_cells(column) for column in twin.held_columns]


def test_an_identity_keeps_the_forms_and_the_count_of_its_column() -> None:
    """A subscriber of another insurer is written `Q-12345`: the outside rows take the cells of that form the rule's
    rows give up, so each form stands on as many rows as before. The twin's `Self` rows bring 13 patients fewer than
    the real ones, and the other insurer's numbers are all in use: rows sharing one take a made-up one, no real number.
    And a patient whose made-up number is longer than any the column writes is not copied: the column stands as drawn
    (mutants: the forms given up not dealt; the count not made up; the longer number written)."""
    real, twin = _families(6000, 2)
    draw = random.Random(8)
    column = [cell if relation == "Self" else f"Q-{cell[2:]}"
              for cell, relation in zip(real["subscriber"], real["relationship"])]
    rules = inside_relations.identities_of({"patient": real["patient"], "subscriber": column},
                                           {"relationship": real["relationship"]}, ("patient",))
    drawn = _made_up([cell for cell in column if cell[0] == "P"], "Y", draw) + _made_up(
        [cell for cell in column if cell[0] == "Q"], "R-", draw)
    draw.shuffle(drawn)
    twin["subscriber"] = drawn
    patient, written, _relation = _finished(_held_twin(twin), _record_of(rules, column))
    for row in range(6000):
        assert written[row][:2] == "R-" if twin["relationship"][row] != "Self" else written[row] == patient[row], row
    assert len(set(written)) == len(set(drawn)) == len(set(column))
    made = set(written) - set(patient) - set(drawn)
    assert made and not made & set(column) and {len(cell) for cell in made} == {len(column[0])}
    longer = dict(twin, patient=[f"{cell}00" for cell in twin["patient"]])
    assert inside_relations.identities_held(rules, longer) == {}


def test_two_columns_of_few_numbers_meet_on_the_rule_s_rows_alone() -> None:
    """The clinician who closes a case is the one who opened it where nobody took it over: 60 clinicians on both
    columns. On the rows of a take-over the twin's two are two people, as in the real table, though both columns hold
    the same 60 (mutant: the accidents left, one row in thirty)."""
    draw = random.Random(4)
    staff = [f"C{number}" for number in draw.sample(range(1000, 9999), 60)]
    real: "dict[str, list[str]]" = {"opened": [], "closed": [], "taken_over": []}
    for _row in range(6000):
        opened = draw.choices(staff, [1.0 / (3 + at) for at in range(60)])[0]
        over = draw.random() < 0.2
        real["opened"] += [opened]
        real["taken_over"] += ["Yes" if over else "No"]
        real["closed"] += [draw.choice([each for each in staff if each != opened]) if over else opened]
    rules = inside_relations.identities_of({"opened": real["opened"], "closed": real["closed"]},
                                           {"taken_over": real["taken_over"]})
    twin = {"opened": _made_up(real["opened"], "X", draw), "closed": _made_up(real["closed"], "Y", draw),
            "taken_over": draw.sample(real["taken_over"], 6000)}
    written = inside_relations.identities_held(rules, twin)["closed"]
    for row in range(6000):
        assert (written[row] == twin["opened"][row]) is (twin["taken_over"][row] == "No"), row
    assert set(written) == set(twin["opened"])


@pytest.mark.parametrize("weights, over, apart", [((), 0.0, 1000), ((37.0, 3.0), 0.05, 100),
                                                  ((0.6, *[0.4 / 89] * 89), 0.1, 0), ((0.9, *[0.1 / 89] * 89), 0.3, 0),
                                                  ((0.8, 0.1, 0.1), 0.5, 0)])
def test_no_row_outside_a_rule_meets_it_however_few_the_numbers_are(weights: "tuple[float, ...]", over: float,
                                                                    apart: int) -> None:
    """Who opened and who closed 20,000 cases, one clinician far ahead of the others. The table of the outside review of
    version 0.1.1 (item 2): two clinicians, 18,500 cases of the first and 1,500 of the second in both columns, 500
    handed over each way. Then two of whom one opens 37 in 40; one of 90 who opens six, and nine, in ten; three, half
    the cases handed over. On every row of a hand-over the twin's two are two people, on every other row one, as in the
    real table. And each clinician closes as many cases as the column gave that place, but in the first table: the twin
    does not know that the second hands over more, so the second must close what the first opened, under 1,000 cases
    (in the second table a few, by chance).

    MUTANTS: a row that meets the rule offered 64 others and left so (version 0.1.1 before this mend: 858 of 1,000);
    the rows that face a number not counted before it is given (`inside_relations._kept_apart`); the rows given to the
    commonest number for the commonest, not to the room each has (`_room_dealt`; 6 of 10: 634 cases move)."""
    draw = random.Random(f"few-{over}")
    staff = [f"C{4000 + at}" for at in range(len(weights))]
    real: "dict[str, list[str]]" = {"opened": draw.choices(staff, weights, k=20000) if weights else [], "closed": [],
                                    "over": []}
    for opened in real["opened"]:
        handed = draw.random() < over
        closed = opened
        while handed and closed == opened:
            closed = draw.choices(staff, weights)[0]
        real["closed"] += [closed]
        real["over"] += ["Yes" if handed else "No"]
    for opened, closed, cases in (("C1", "C1", 18000), ("C2", "C2", 1000), ("C1", "C2", 500), ("C2", "C1", 500)):
        for name, cell in (("opened", opened), ("closed", closed), ("over", "No" if opened == closed else "Yes")):
            real[name] += [cell] * cases if not weights else []
    rules = inside_relations.identities_of({"opened": real["opened"], "closed": real["closed"]}, {"over": real["over"]})
    twin = {"opened": _made_up(real["opened"], "X", draw), "closed": _made_up(real["closed"], "Y", draw),
            "over": draw.sample(real["over"], 20000)}
    written = inside_relations.identities_held(rules, twin)["closed"]
    assert all((written[row] == twin["opened"][row]) is (twin["over"][row] == "No") for row in range(20000))
    assert inside_relations.identity_broken(rules[0], dict(twin, closed=written)) == 0
    held = [sorted((cells.count(each) for each in set(cells)), reverse=True) for cells in (twin["closed"], written)]
    assert len(held[0]) == len(held[1])
    assert sum(abs(x - y) for x, y in zip(*held)) // 2 <= apart, held


def test_a_rule_that_cannot_be_held_is_given_up_and_said() -> None:
    """A column whose twin holds one number alone cannot differ from another on any row that number faces: it stands as
    it was drawn, and the twin says on how many rows the rule does not hold, in the column's own block of the report;
    said once, however often the rules are held; nothing is said where the rule holds.

    MUTANT: nothing said (version 0.1.1 before this mend)."""
    rows = 400
    rule: "dict[str, object]" = {"column": "closed", "equals": "opened", "by": "over", "levels": ["No"], "among": 1.0}
    record = {"zones": {inside_relations.IDENTITIES: {"version": 1, "rules": [rule]}}}
    over = ["Yes" if row % 4 == 0 else "No" for row in range(rows)]
    for closed, broken in ((["C7"] * rows, 100), (["C7", "C8"] * (rows // 2), 0)):
        twin = _held_twin({"opened": ["C7"] * rows, "closed": closed, "over": over})
        twin = dataclasses.replace(twin, outcomes=tuple(generation.ColumnOutcome(
            name, at, "identifier", "", "", "", rows, 0, 1, 1, 0, 0, (), ()) for at, name in enumerate(twin.names)))
        for _again in range(2):
            twin = cli._identities_held(twin, types.SimpleNamespace(columns=()), record)
        assert twin.held_columns is not None
        written = twinstore.column_cells(twin.held_columns[1])
        for remarks in (twin.remarks, twin.outcomes[1].remarks):
            assert [each.held for each in remarks] == (
                [f"{broken} of 400 rows, read beside the column 'opened'"] if broken else [])
        assert twin.outcomes[0].remarks == twin.outcomes[2].remarks == ()
        assert (written == closed) if broken else all((cell == "C7") is (level == "No")
                                                      for cell, level in zip(written, over))


def test_a_number_that_may_be_another_person_s_real_one_is_copied_nowhere() -> None:
    """HIPAA first. The twin's patient P5550123 is made up, and a real subscriber of the table, on one row, holds that
    number. It is written again on all the patient's rows before it is copied, so the rule holds and the real number
    stands nowhere; and where nothing cleared it, the rule's step itself does not write it (mutants: the numbers not
    cleared, the rows of P5550123 lose the rule; the step's own refusal left out, the real number is written)."""
    rows = 400
    patients = [f"P{5550000 + row // 2}" for row in range(rows)]
    real = [f"P{7000000 + row}" for row in range(rows - 1)] + ["P5550123"]
    record = _record_of([{"column": "subscriber", "equals": "patient", "by": "relationship", "levels": ["Self"]}], real)
    twin = _held_twin({"patient": patients, "subscriber": [f"P{8000000 + row}" for row in range(rows)],
                       "relationship": ["Self" if row % 3 else "Child" for row in range(rows)]})
    patient, subscriber, relation = _finished(twin, record)
    assert "P5550123" not in patient + subscriber
    assert [row for row in range(rows) if patient[row] != patients[row]] == [246, 247] and patient[246] == patient[247]
    assert len(set(patient)) == len(set(patients)) and len(patient[246]) == 8
    assert all((subscriber[row] == patient[row]) is (relation[row] == "Self") for row in range(rows))
    _patient, uncleared, _relation = _finished(twin, record, cleared=False)
    assert "P5550123" not in uncleared
    assert [row for row in range(rows) if relation[row] == "Self" and uncleared[row] != patients[row]] == [
        row for row in (246, 247) if relation[row] == "Self"]


def _people(cells: "list[str]") -> "set[str]":
    return {parsing.merged_key(cell) for cell in cells}


def test_a_number_made_up_is_no_other_patient_written_without_its_noughts() -> None:
    """`001233` and `1233` are one patient wherever a column is read as numbers, and wherever the program counts
    people: the number that takes the place of `001234` is neither, nor `001232` beside `0001232`. And a patient the twin
    writes two ways, `0055001` and `55001`, stays one: such a number is not written again, and the subscriber's column
    does not take it (mutants: the numbers in use held as spelled alone, 1,999 patients for 2,000; one of two spellings
    written again, 2,001)."""
    patients = [f"{700000 + 3 * row}" for row in range(1996)] + ["001234", "1233", "0001232", "0055001"]
    rows = 20_000
    column = [patients[row % 2000] for row in range(rows)]
    for row in range(1999, rows, 4000):
        column[row] = "55001"
    kinds = ["Self" if row < 16_000 else "Child" for row in range(rows)]
    for held_real in ("001234", "0055001"):
        record = _record_of([{"column": "subscriber", "equals": "patient", "by": "relationship", "levels": ["Self"]}],
                            [f"{9000000 + row}" for row in range(rows - 1)] + [held_real])
        others = [cell.replace(cell.lstrip("0")[0], "8", 1) for cell in column]
        twin = _held_twin({"patient": column, "subscriber": others, "relationship": kinds})
        patient, subscriber, _relation = _finished(twin, record)
        assert len(_people(patient)) == 2000 and len(set(patient)) == 2001
        assert ("001234" in patient) is (held_real != "001234") and held_real not in subscriber
        wrong = [row for row in range(rows) if kinds[row] == "Self" and subscriber[row] != patient[row]]
        assert {column[row] for row in wrong} == ({held_real} if held_real == "0055001" else set())


def test_a_number_made_for_a_lost_one_is_nobody_s_and_costs_one_look() -> None:
    """The rule's rows bring 200 patients, the outside rows share two numbers, and the column held up to 1,000 more: each
    is made up, a person of its own however the others are written, and 1,000 cost four times what 250 cost (mutants:
    the numbers in use held as spelled alone, `004999` made beside `0004999`; a number made not held as in use, `004988`
    and then `0004988`; every walk begun at its start again)."""
    rows = 20_000
    record = _record_of([], ["9000001"])
    asked: "list[int]" = []
    for lost in (250, 500, 1000):
        theirs = [f"{4801 + 2 * (row // 2 % 200):07d}" for row in range(rows)]
        written = [theirs[row] if row % 2 else ("005000", "0004990")[row // 2 % 2] for row in range(rows)]
        before = [f"{600000 + row % (202 + lost)}" for row in range(rows)]
        calls = [0]
        folded = parsing.folded

        def counted(text: str) -> str:
            calls[0] += 1
            return folded(text)

        with pytest.MonkeyPatch.context() as patched:
            patched.setattr(parsing, "folded", counted)
            cli._count_made_up(record, "subscriber", before, written, theirs)
        assert len(set(written)) == len(set(before)) == len(_people(written)) == 202 + lost
        asked += [calls[0]]
    assert asked[2] <= 4 * asked[0], asked


def test_an_identity_never_writes_the_column_the_rows_are_read_by() -> None:
    """A stay's number, by which the twin's rows are held together, is not written from a second number of the same
    stay (mutant: the rule taken as it stands)."""
    rule = {"column": "stay", "equals": "account", "by": "", "levels": []}
    twin = types.SimpleNamespace(names=("account", "stay"), held_columns=((), ()))
    zones = {inside_relations.IDENTITIES: {"version": 1, "rules": [rule]}}
    assert cli._identity_rules(twin, {"zones": zones}) == [rule]
    for relations in ({"person": "stay"}, {"person": "account", "outer": {"column": "stay", "census": {"counts": [[1, 9]]}},
                                           "columns": []}):
        assert cli._identity_rules(twin, {"zones": dict(zones, relations=relations)}) == []


def test_no_identity_where_two_numbers_meet_by_chance_only() -> None:
    """Two record-number columns that meet on a few rows no label parts are not an identity (mutant: any meeting
    taken)."""
    draw = random.Random(3)
    first = [f"P{draw.randrange(100000, 100030)}" for _row in range(3000)]
    second = [f"P{draw.randrange(100000, 100030)}" for _row in range(3000)]
    assert sum(1 for a, b in zip(first, second) if a == b) >= inside_relations.IDENTITY_LEAST_ROWS
    labels = {"relationship": [draw.choice(("Self", "Spouse")) for _row in range(3000)]}
    assert inside_relations.identities_of({"a": first, "b": second}, labels) == []


def test_a_random_effect_s_shape_is_read_at_its_own_shares() -> None:
    """The trajectories zone's random level and slope are drawn from a shape held at the shares (k + 1/2) / 101; read
    there, with the tails past its ends, a standard normal shape draws a variance of one (read as an even grid from 0
    to 1, as before lane STATS-B, it drew 0.93: every patient's level about 4 per cent short in spread, the clinic
    visits' intraclass correlation 0.745 against the real 0.758) (mutant: the even-grid reading)."""
    from synthtwin import chain_walk, inside_trajectories

    shape = [chain_walk.normal_score((k + 0.5) / inside_trajectories.SHAPE_GRID)
             for k in range(inside_trajectories.SHAPE_GRID)]
    draw = random.Random(17)
    values = [inside_trajectories._shaped(shape, draw.gauss(0.0, 1.0)) for _k in range(60000)]
    mean = _mean(values)
    variance = _mean([(value - mean) ** 2 for value in values])
    assert abs(mean) < 0.02 and 0.98 < variance < 1.03, (mean, variance)
    assert inside_trajectories._shaped(shape, 0.0) == shape[50]
    assert inside_trajectories._shaped(shape, -4.0) < shape[0] < shape[1]
    assert inside_trajectories._shaped(shape, 4.0) > shape[-1]


def test_the_accounts_twin_holds_its_identity_only_where_the_switch_is_on(tmp_path, monkeypatch) -> None:  # type: ignore[no-untyped-def]
    """Through the commands on the battery's accounts table (the floors lowered in place for a quick run): the record
    holds the subscriber's identity with the patient on the `Self` rows whatever the switch; drawn with the switch on,
    as shipped, every `Self` row's subscriber is its twin patient, no other row's is, the column holds as many different
    numbers as the description publishes and the tool's own check misses nothing; off, none is (mutants: the switch not
    read; the rule held before the rare values are written again; `inside_relations._identity_written` leaving the
    outside rows as drawn)."""
    import csv
    import io
    import json
    import pathlib

    import reliability_battery as B
    import reliability_tables as T
    from synthtwin import inside, installation, parsing

    shipped = cli._IDENTITIES_SHIPPED
    monkeypatch.setattr(parsing, "TABLE_ROW_FLOOR", 2000)
    monkeypatch.setattr(parsing, "TABLE_PEOPLE_FLOOR", 100)
    for switched in (False, True):
        folder = pathlib.Path(tmp_path, f"on-{switched}")
        places = inside.Places(pathlib.Path(folder, "installation", "synthtwin", "inside"), (), (),
                               installation.system_name(), ())
        monkeypatch.setattr(inside, "default_places", lambda: places)
        monkeypatch.setattr(cli, "_IDENTITIES_SHIPPED", switched)
        product = B.make_twins(folder, "T7", T.text("T7", 3000, 1), (0,), True)
        assert not product.errors, product.errors
        records = sorted(places.private.glob(f"*{inside.SUFFIX}"))
        assert len(records) == 1
        rules = inside.load_record(records[0])["zones"][inside_relations.IDENTITIES]["rules"]
        assert rules == [{"by": "relationship", "column": "subscriber_id", "equals": "patient_id", "levels": ["Self"]}]
        rows = list(csv.DictReader(io.StringIO(product.twins[0])))
        own = [row["subscriber_id"] == row["patient_id"] for row in rows if row["relationship"] == "Self"]
        other = [row["subscriber_id"] == row["patient_id"] for row in rows if row["relationship"] != "Self"]
        assert own and other and not any(other)
        assert all(own) if switched else not any(own)
        described = json.loads(pathlib.Path(folder, "out", "accounts-profile.json").read_text(encoding="utf-8"))
        published = {column["name"]: column for column in described["columns"]}["subscriber_id"]["n_distinct"]
        assert len({row["subscriber_id"] for row in rows}) == published
        code, said = B.command(["validate", f"{pathlib.Path(folder, 'out', 'accounts-profile.json')}"], True)
        assert code == 0, said
    assert shipped


def _confounded(rows: int, seed: int) -> "dict[str, list[str]]":
    """A treatment given to the older, which lowers the outcome's odds as age raises them: its patients' odds stand
    near the others', so against the intercept alone the treatment reads as nothing."""
    draw = random.Random(f"confounded-{seed}")
    out: "dict[str, list[str]]" = {"age": [], "treated": [], "outcome": []}
    for _row in range(rows):
        age = draw.gauss(60.0, 12.0)
        treated = draw.random() < 1.0 / (1.0 + math.exp(-0.12 * (age - 60.0)))
        eta = -1.0 + 0.06 * (age - 60.0) - 0.7 * treated
        outcome = draw.random() < 1.0 / (1.0 + math.exp(-eta))
        out["age"] += [f"{age:.1f}"]
        out["treated"] += ["Y" if treated else "N"]
        out["outcome"] += ["Y" if outcome else "N"]
    return out


def test_a_parent_the_others_mask_enters_the_fit() -> None:
    """The outcome's fit holds the treatment, whose relation only shows given the age (lane STATS-B: the screen against
    the intercept alone left it out); a column of no relation still enters no fit (mutant: no conditional pass)."""
    table = _confounded(6000, 1)
    exposed = [row for row in range(6000) if table["treated"][row] == "Y"]
    share_exposed = sum(1 for row in exposed if table["outcome"][row] == "Y") / len(exposed)
    share_others = sum(1 for row in range(6000) if table["treated"][row] == "N" and table["outcome"][row] == "Y") / (
        6000 - len(exposed))
    assert abs(share_exposed - share_others) < 0.02, (share_exposed, share_others)
    draw = random.Random(5)
    table["noise"] = [draw.choice(("A", "B")) for _row in range(6000)]
    rows = inside_relations.sample_rows(6000)
    specs = [inside_relations.ColumnSpec("age", 0, inside_relations.NUMBER, 0, (), ""),
             inside_relations.ColumnSpec("treated", 1, inside_relations.LABEL, 0, ("Y", "N"), ""),
             inside_relations.ColumnSpec("noise", 2, inside_relations.LABEL, 0, ("A", "B"), ""),
             inside_relations.ColumnSpec("outcome", 3, inside_relations.LABEL, 0, ("Y", "N"), "")]
    encoded = [inside_relations.encode(spec, table[spec.name], rows) for spec in specs]
    assert all(each is not None for each in encoded)
    zone = inside_relations.fit_zone([each for each in encoded if each is not None], len(rows), 6000)
    outcome = [entry for entry in zone["columns"] if entry["name"] == "outcome"][0]  # type: ignore[union-attr, index]
    parents = {term[1] for term in outcome["value"]["terms"] if isinstance(term, list) and len(term) > 1}
    assert "treated" in parents and "age" in parents, outcome["value"]["terms"]
    assert "noise" not in parents


def test_a_dependent_s_logistic_halves_a_step_that_overshoots_a_rare_level() -> None:
    """Lane STATS-D: the logistic fit of a label the gap places reaches the maximum of its likelihood where a rare level
    holds many events. Rows in three groups only -- 46 rows of a rare level, 22 of them events; a fifth of the rest at
    17 per cent; the others at 4 per cent -- so the maximum is each group's own log odds, which the fit gives back to
    1e-6; the first full step from the intercept overshot the rare level, and without halving the fit swung between
    -5e8 and 4e8 and kept its last unsettled step (mutant: no step halved)."""
    rows = 8000
    rare = [1.0 if row % 174 == 0 else 0.0 for row in range(rows)]
    middle = [1.0 if row % 5 == 1 and row % 174 != 0 else 0.0 for row in range(rows)]
    outcome: "list[float]" = []
    seen = [0, 0, 0]
    for row in range(rows):
        group = 0 if rare[row] else (1 if middle[row] else 2)
        share = (22, 46) if group == 0 else ((17, 100) if group == 1 else (4, 100))
        outcome += [1.0 if seen[group] % share[1] < share[0] else 0.0]
        seen[group] += 1

    def log_odds(group: int) -> float:
        members = [y for y, r, m in zip(outcome, rare, middle) if (0 if r else (1 if m else 2)) == group]
        share = sum(members) / len(members)
        return math.log(share / (1.0 - share))

    beta = inside_dates._logistic_fit([[1.0] * rows, rare, middle], outcome)
    assert beta is not None
    expected = [log_odds(2), log_odds(0) - log_odds(2), log_odds(1) - log_odds(2)]
    assert all(abs(found - want) < 1e-6 for found, want in zip(beta, expected)), (beta, expected)
