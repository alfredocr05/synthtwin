"""The yes/no columns of one visit go together in the twin as in the real table (lane YESNO, plans P4-D730 and D731).

THE DEFECTS (release 0.1.0, tables of visits invented here). Where the rows of
a patient hold no label of three values or more, each yes/no column was dealt
along the patient by a model of its own that read the row's numbers and no
other yes/no: a cough that went with a fever by 1.50 in the log of the odds
went with it by .65 in the twin, an antibiotic given for a cough by .14 in
place of .96, and a resistant germ stood where no culture had been taken. And
a patient's own answer came back at the next visit less than half as often as
it should, wherever a number of the row carried the patient too.

Every case checks VALUES: an association on the log odds scale, a pair of
answers counted. The tables are drawn here from their seeds at run time.
"""

from __future__ import annotations

import math
import random
import typing

import pytest

from synthtwin import inside_trajectories

PATIENTS = 2600
Table = typing.Dict[str, typing.List[str]]


def _chance(score: float) -> float:
    return 1.0 / (1.0 + math.exp(-score))


def _visits() -> Table:
    """One to nine visits a patient: a fever that comes back in the same patient, a cough that goes with it, an
    antibiotic given for either, a number the fever raises; a culture, a germ's resistance read only where one was
    taken, its twin word `sensitive or not taken`, and a flag that hardly varies."""
    draw = random.Random(730)
    out: Table = {name: [] for name in ("pid", "visit", "fever", "cough", "antibiotic", "crp", "culture", "resistant", "not_resistant")}
    for patient in range(PATIENTS):
        own = draw.gauss(0, 1)
        for visit in range(min(9, 1 + int(draw.expovariate(1 / 3.0)))):
            fever = draw.random() < _chance(-1.0 + 1.1 * own)
            cough = draw.random() < _chance(-1.1 + 1.5 * fever)
            antibiotic = draw.random() < _chance(-2.0 + 1.5 * fever + 1.0 * cough)
            culture = draw.random() < _chance(-0.6 + 0.8 * fever)
            resistant = culture and draw.random() < 0.35
            line = [f"P{patient}", f"{visit + 1}", "yes" if fever else "no", "Y" if cough else "N",
                    "given" if antibiotic else "not given", f"{math.exp(draw.gauss(2.0 + 1.0 * fever, 0.7)):.1f}",
                    "1" if culture else "0", "yes" if resistant else "no", "no" if resistant else "yes"]
            for name, cell in zip(out, line):
                out[name] += [cell]
    return out


YES = {"fever": "yes", "cough": "Y", "antibiotic": "given", "culture": "1", "resistant": "yes", "not_resistant": "yes"}


def _says(table: Table, name: str) -> "list[bool]":
    return [cell == YES[name] for cell in table[name]]


def _log_odds(first: "list[bool]", second: "list[bool]") -> float:
    cells = [[0.5, 0.5], [0.5, 0.5]]
    for a, b in zip(first, second):
        cells[a][b] += 1
    return math.log(cells[1][1] * cells[0][0] / (cells[1][0] * cells[0][1]))


def _next_visit(table: Table, name: str) -> float:
    """How the answer goes with the same patient's answer at the next visit, on the log odds scale."""
    said = _says(table, name)
    pairs = [(said[row], said[row + 1]) for row in range(len(said) - 1) if table["pid"][row] == table["pid"][row + 1]]
    return _log_odds([a for a, _b in pairs], [b for _a, b in pairs])


def _loosened(real: Table, seed: int) -> Table:
    """The table with each yes/no column's cells dealt at random over its rows: every association lost, as where the
    courses are written last."""
    draw = random.Random(seed)
    out: Table = {}
    for name in real:
        out[name] = list(real[name])
        if name in YES:
            draw.shuffle(out[name])
    return out


@pytest.fixture(scope="module")
def visits() -> Table:
    return _visits()


@pytest.fixture(scope="module")
def zone(visits: Table) -> "dict[str, typing.Any]":
    made = inside_trajectories.zone_from_columns({name: list(visits[name]) for name in visits}, "pid")
    assert made is not None and made["keyed"] is False
    return made


@pytest.fixture(scope="module")
def twin(visits: Table, zone: "dict[str, typing.Any]") -> Table:
    out = inside_trajectories.applied(zone, list(visits), _loosened(visits, 1), 0, timing=False, dates_kept=True)
    assert set(out.columns) == set(visits)
    return out.columns


@pytest.mark.parametrize(("first", "second"), [("fever", "cough"), ("fever", "antibiotic"), ("cough", "antibiotic"),
                                               ("fever", "culture")])
def test_two_answers_of_one_visit_go_together(visits: Table, twin: Table, first: str, second: str) -> None:
    # Break: `COMPANIONS_MOST` at 0 (no model reads another yes/no): .60, .57, .11 and .24 in place of 1.4, 1.8, 1.4, .8.
    real = _log_odds(_says(visits, first), _says(visits, second))
    written = _log_odds(_says(twin, first), _says(twin, second))
    assert real > 0.6
    assert abs(written - real) < 0.25, (real, written)


def test_answers_no_visit_holds_together_never_meet(visits: Table, twin: Table) -> None:
    # Break: release 0.1.0's `inside_trajectories`: hundreds of resistant germs with no culture, and the column that
    # says it the other way round agreeing by chance. (With `NEVER_EXPECTED` past any count the model alone still keeps
    # them apart on this table; the rule makes it certain, and the next test but two holds the rule.)
    taken, resistant = _says(twin, "culture"), _says(twin, "resistant")
    assert sum(resistant) == sum(_says(visits, "resistant")) > 1000
    assert not [row for row in range(len(taken)) if resistant[row] and not taken[row]]
    # ...and a column that says the same thing the other way round still does on every row.
    assert [not said for said in _says(twin, "not_resistant")] == resistant


def test_an_answer_comes_back_at_the_next_visit(visits: Table, twin: Table) -> None:
    # Break: the share read from what the model leaves on each row (`_binary_entry`), as 0.1.0 read it: under .5.
    real = _next_visit(visits, "fever")
    assert real > 0.7
    assert abs(_next_visit(twin, "fever") - real) < 0.22, (real, _next_visit(twin, "fever"))


def test_every_column_keeps_its_cells(visits: Table, twin: Table) -> None:
    for name in visits:
        assert sorted(twin[name]) == sorted(visits[name]), name


def test_the_record_names_what_each_model_reads(zone: "dict[str, typing.Any]") -> None:
    entries = {entry["column"]: entry for entry in zone["binaries"]}
    assert "companions" not in entries["fever"] and "never" not in entries["fever"]
    assert [name for name, _share in entries["cough"]["companions"]] == ["fever"]
    assert ["culture", 2, 1] in entries["resistant"]["never"]
    assert sorted(rule for rule in entries["not_resistant"]["never"] if rule[0] == "resistant") == [
        ["resistant", 1, 1], ["resistant", 2, 2]]
    for entry in zone["binaries"]:
        assert len(entry["terms"]) == len(entry["coefficients"])
        assert len(entry["companions"] if "companions" in entry else []) <= inside_trajectories.COMPANIONS_MOST
    assert inside_trajectories.checked_zone(zone) is not None


def test_a_record_without_companions_reads_as_before(visits: Table, zone: "dict[str, typing.Any]") -> None:
    """A record written by 0.1.0 names no companion and no pair: its yes/no columns are dealt by the terms it holds."""
    old = dict(zone)
    old["binaries"] = []
    for entry in zone["binaries"]:
        kept = [at for at in range(len(entry["terms"])) if entry["terms"][at][:4] != "yes:" and entry["terms"][at][:6] != "often:"]
        old["binaries"] += [{**{key: entry[key] for key in entry if key not in ("companions", "never")},
                             "terms": [entry["terms"][at] for at in kept],
                             "coefficients": [entry["coefficients"][at] for at in kept]}]
    out = inside_trajectories.applied(old, list(visits), _loosened(visits, 1), 0, timing=False, dates_kept=True)
    assert sorted(out.columns["cough"]) == sorted(visits["cough"])
    # ...the first yes/no column reads no other, so it comes out the same cell for cell.
    new = inside_trajectories.applied(zone, list(visits), _loosened(visits, 1), 0, timing=False, dates_kept=True)
    assert out.columns["fever"] == new.columns["fever"]
    assert out.columns["cough"] != new.columns["cough"]


def test_a_column_dealt_later_says_nothing(visits: Table, zone: "dict[str, typing.Any]") -> None:
    """A model that reads a column still to be dealt, or one the twin lacks, is read without it; nothing fails."""
    entry = next(one for one in zone["binaries"] if one["column"] == "cough")
    work = {name: list(visits[name]) for name in visits}
    companions, never = inside_trajectories._companions_read(entry, zone, work, {"fever"})
    assert not never and [set(marks) for marks, _share in companions] == [{0}]
    del work["fever"]
    companions, _never = inside_trajectories._companions_read(entry, zone, work, ())
    assert [set(marks) for marks, _share in companions] == [{0}]


def _forbidden(table: Table) -> int:
    """The rows whose germ is resistant though no culture was taken."""
    return sum(1 for a, b in zip(_says(table, "culture"), _says(table, "resistant")) if b and not a)


def test_a_pair_never_held_is_not_written_whichever_column_is_dealt_first(visits: Table, zone: "dict[str, typing.Any]") -> None:
    """The later column's model names the pairs; dealt before the earlier one it had nothing to keep to, and the earlier
    one was dealt without a word of it: 2,208 rows held a resistant germ and no culture (the outside review of version
    0.1.1). Break: `_companions_read` without the other columns' pairs."""
    turned = dict(zone)
    turned["binaries"] = sorted(zone["binaries"], key=lambda entry: entry["column"] != "resistant")
    assert turned["binaries"][0]["column"] == "resistant"
    out = inside_trajectories.applied(turned, list(visits), _loosened(visits, 3), 0, timing=False, dates_kept=True)
    assert _forbidden(out.columns) == 0 and _forbidden(_loosened(visits, 3)) > 500
    assert sorted(out.columns["culture"]) == sorted(visits["culture"])


def _scored() -> Table:
    """1,000 patients of twenty rows: a score of the pain read only where there is some, an alarm that rings by the
    score, and a visit's number."""
    draw = random.Random(732)
    out: Table = {name: [] for name in ("pid", "visit", "alarm", "pain", "score")}
    for patient in range(1000):
        own = draw.gauss(0, 1)
        for visit in range(20):
            pain = draw.random() < _chance(-0.2 + 0.8 * own)
            score = 50 + 6 * own + draw.gauss(0, 8)
            alarm = draw.random() < _chance(-1.5 + (0.22 * (score - 50) + 1.0 if pain else -0.5))
            for name, cell in zip(out, (f"P{patient}", f"{visit + 1}", "rings" if alarm else "silent",
                                        "Y" if pain else "N", f"{score:.1f}" if pain else "")):
                out[name] += [cell]
    return out


def _apart(table: Table) -> float:
    """How far the score stands higher where the alarm rings than where it does not."""
    means = []
    for said in ("rings", "silent"):
        held = [float(cell) for cell, alarm in zip(table["score"], table["alarm"]) if cell and alarm == said]
        means += [sum(held) / len(held)]
    return means[0] - means[1]


@pytest.mark.parametrize("order", [("alarm", "pain"), ("pain", "alarm")])
def test_a_number_that_waits_for_its_yes_is_dealt_before_it_is_read(order: "tuple[str, str]") -> None:
    """The score goes with the pain (plan P4-D671), so it waits for it; the alarm's model reads the score. Dealt again
    after the alarm, the score had stood 0.2 higher where it rang, for 9.9 (the outside review of version 0.1.1).
    Break: the waiting numbers dealt after every yes/no, or the alarm left before the pain."""
    real = _scored()
    zone = inside_trajectories.zone_from_columns({name: list(real[name]) for name in real}, "pid")
    assert zone is not None
    entries = {entry["column"]: entry for entry in zone["binaries"]}
    assert "row:score" in entries["alarm"]["terms"]
    zone["binaries"] = [entries[name] for name in order]
    draw = random.Random(5)
    loose = {name: list(real[name]) for name in real}
    draw.shuffle(loose["alarm"])
    rows = list(range(len(real["pid"])))
    draw.shuffle(rows)
    for name in ("pain", "score"):
        loose[name] = [real[name][row] for row in rows]
    beside = inside_trajectories.Beside({"pain": ("score",)}, {"pain": ()})
    out = inside_trajectories.applied(zone, list(real), loose, 0, timing=False, dates_kept=True, beside=beside).columns
    assert all(bool(score) == (pain == "Y") for score, pain in zip(out["score"], out["pain"]))
    assert sorted(out["score"]) == sorted(real["score"]) and sorted(out["alarm"]) == sorted(real["alarm"])
    assert _apart(real) > 7 and abs(_apart(loose)) < 1
    assert _apart(out) > 0.75 * _apart(real), (_apart(out), _apart(real))


def test_the_yes_no_columns_keep_the_order_of_their_models_unless_one_must_wait() -> None:
    def entry(column: str, *read: str) -> "dict[str, object]":
        return {"column": column, "terms": ["one", *[f"row:{name}" for name in read]]}

    def ordered(entries: "list[dict[str, object]]", moves: "dict[str, tuple[str, ...]]") -> "list[object]":
        return [one["column"] for one in inside_trajectories._in_their_order(entries, moves)]

    fits = [entry("culture"), entry("alarm", "score"), entry("resistant"), entry("pain", "crp")]
    assert ordered(fits, {}) == ["culture", "alarm", "resistant", "pain"]
    # ...a number that goes with the resistance alone moves nothing: it had stood before its culture.
    assert ordered(fits, {"resistant": ("grade",)}) == ["culture", "alarm", "resistant", "pain"]
    assert ordered(fits, {"pain": ("score",)}) == ["culture", "resistant", "pain", "alarm"]
    # ...a yes/no whose own cells go with another's stands after it; a round of them starts with its first.
    assert ordered(fits, {"pain": ("culture",)}) == ["alarm", "resistant", "pain", "culture"]
    assert ordered(fits, {"pain": ("score",), "alarm": ("crp",)}) == ["culture", "resistant", "alarm", "pain"]
    assert ordered(fits, {"gone": ("score", "culture")}) == ["culture", "alarm", "resistant", "pain"]
