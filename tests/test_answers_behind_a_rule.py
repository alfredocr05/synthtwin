"""Answers asked only of some people keep their links to everything else (version 0.1.1, plan P4-D751).

THE CLASS. How a child is fed is asked up to its thirteenth month, a method of birth control of women up to fifty: the
empty cell is the commonest level of the label and the age alone tells it. Each level was fitted against that one, on
every row, so every fit ran off along the rule and nothing was left of how the answers stand to one another: of the
twelve links of three such questions of an invented table version 0.1.0 kept four.

Every table here is drawn by the standard library's `random` from a seed, at run time; nothing is committed.
"""

from __future__ import annotations

import math
import random
import typing

import pytest

from synthtwin import inside_relations as R, twinstore

import test_inside_rates as rates

KINDS = {"asked": R.LABEL, "age": R.NUMBER, "smoker": R.LABEL, "method": R.LABEL}


def _table(rows: int, seed: int, rule: bool = True) -> "dict[str, list[str]]":
    """Each person's age, whether they smoke and the method they use: pill falls and coil rises with the age. Under the
    ``rule`` it is asked of those of the group `asked` up to the age of fifty; else of everyone."""
    draw = random.Random(f"behind-{seed}")
    out: "dict[str, list[str]]" = {name: [] for name in KINDS}
    for _row in range(rows):
        asked = draw.random() < 0.6
        age = int(min(89, max(18, draw.gauss(45, 15))))
        smoker = draw.random() < 0.3
        odds = [math.exp(1.2 - 0.09 * (age - 35)), math.exp(0.05 * (age - 35)), math.exp(0.4 + 0.9 * smoker)]
        method = draw.choices(["Pill", "Coil", "Neither"], odds)[0]
        out["asked"] += ["Yes" if asked else "No"]
        out["age"] += [f"{age}"]
        out["smoker"] += ["Yes" if smoker else "No"]
        out["method"] += [method if not rule or (asked and age <= 50) else ""]
    return out


def _zone(columns: "dict[str, list[str]]") -> "dict[str, object]":
    encoded, sample = rates._encoded(columns, KINDS)
    return R.fit_zone(encoded, len(sample), len(sample))


def _twin(columns: "dict[str, list[str]]", seed: int = 0) -> "dict[str, list[str]]":
    shuffle = random.Random(f"behind-twin-{seed}")
    held = {}
    for name, cells in columns.items():
        mixed = list(cells)
        shuffle.shuffle(mixed)
        held[name] = twinstore.held_column(mixed)
    drawn = R.draw_columns(_zone(columns), rates._profile(columns), held, seed)  # type: ignore[arg-type]
    return {name: twinstore.column_cells(column) for name, column in drawn.items()}


def _ages_of(columns: "dict[str, list[str]]", method: str) -> float:
    """The mean age of the people who gave one answer."""
    ages = [float(age) for age, cell in zip(columns["age"], columns["method"]) if cell == method and age]
    return sum(ages) / len(ages)


def _smokers_of(columns: "dict[str, list[str]]", method: str) -> float:
    listed = [cell for cell, own in zip(columns["smoker"], columns["method"]) if own == method]
    return listed.count("Yes") / len(listed)


def _kept_rule(columns: "dict[str, list[str]]") -> float:
    """The share of rows blank exactly where nobody was asked."""
    return sum((cell == "") == (asked == "No" or float(age) > 50) for cell, asked, age in
               zip(columns["method"], columns["asked"], columns["age"])) / len(columns["age"])


def test_the_answers_asked_only_of_some_keep_their_links(monkeypatch: "pytest.MonkeyPatch") -> None:
    """The ages of the people of each answer and how many of them smoke, and the rule itself.

    MUTANT: `FIRST_DECIDED` nought, as version 0.1.0 fits every label: the ages of pill and coil stand together.
    """
    real = _table(6000, 1)
    apart = _ages_of(real, "Coil") - _ages_of(real, "Pill")
    assert apart > 8
    twin = _twin(real)
    assert abs(_ages_of(twin, "Coil") - _ages_of(twin, "Pill") - apart) < 0.25 * apart
    assert abs(_smokers_of(twin, "Neither") - _smokers_of(twin, "Pill")
               - _smokers_of(real, "Neither") + _smokers_of(real, "Pill")) < 0.08
    assert _kept_rule(twin) > 0.98
    monkeypatch.setattr(R, "FIRST_DECIDED", 0.0)
    before = _twin(real)
    assert _ages_of(before, "Coil") - _ages_of(before, "Pill") < 0.5 * apart


def test_a_label_that_no_rule_decides_is_fitted_as_before(monkeypatch: "pytest.MonkeyPatch") -> None:
    real = _table(3000, 2, rule=False)
    now = _zone(real)
    monkeypatch.setattr(R, "FIRST_DECIDED", 0.0)
    assert _zone(real) == now


def test_the_others_are_told_once(monkeypatch: "pytest.MonkeyPatch") -> None:
    """A column that decides another whole (a code and its name) decides each level in turn: without the bound the fit
    called itself level after level."""
    draw = random.Random("once")
    codes = [f"{draw.choice('AAAABBBCCD')}" for _row in range(3000)]
    real = {"asked": [f"{code}1" for code in codes], "age": [f"{draw.randint(20, 80)}" for _row in codes],
            "smoker": [draw.choice(["Yes", "No"]) for _row in codes], "method": ["" if code == "A" else f"{code} by name" for code in codes]}
    calls: "list[bool]" = []
    inner = R._rest_told

    def told(*given: typing.Any) -> "dict[str, object]":
        calls.append(given[-1])
        return inner(*given)

    monkeypatch.setattr(R, "_rest_told", told)
    _zone(real)
    assert calls.count(True) and calls.count(True) <= calls.count(False)
    twin = _twin(real)
    assert sum((name or "A")[:1] == code[:1] for name, code in zip(twin["method"], twin["asked"])) > 0.97 * len(codes)


def test_the_offset_of_a_fit_is_no_term_of_it() -> None:
    """Odds of which a part is known: the fit tells the rest."""
    draw = random.Random("offset")
    known = [draw.gauss(0, 1.5) for _row in range(6000)]
    beside = [draw.gauss(0, 1) for _row in known]
    response = [1.0 if draw.random() < 1 / (1 + math.exp(-(one + 0.4 - 0.7 * other))) else 0.0 for one, other in zip(known, beside)]
    columns = [[1.0 for _row in known], beside]
    told = R.logistic(columns, response, known).beta
    assert abs(told[0] - 0.4) < 0.1 and abs(told[1] + 0.7) < 0.1
    assert R.logistic(columns, response, [0.0 for _row in known]).beta == R.logistic(columns, response).beta


def test_the_others_are_fitted_apart_only_where_that_tells_the_rows_better(monkeypatch: "pytest.MonkeyPatch") -> None:
    """Two near copies of one another (a device's group and the row it was charted on) decide each other's commonest
    level too, and the fit among the others can run off: the fits against the first level stand there.

    MUTANT: the fit among the others taken wherever the first level is decided: the runaway fit is the model.
    """
    real = _table(3000, 4)
    inner = R._together
    seen: "list[int]" = []

    def ran_off(model: "dict[str, object]", frames: "dict[str, R.Frame]", rows: int, levels: int,
                codes: "list[int] | None" = None) -> "list[float]":
        if codes is None:
            return inner(model, frames, rows, levels)
        seen.append(rows)
        return [-50.0 if len(seen) % 2 else -1.0 for _row in range(rows)]

    behind = _zone(real)
    monkeypatch.setattr(R, "_together", ran_off)
    kept = _zone(real)
    monkeypatch.setattr(R, "_together", inner)
    monkeypatch.setattr(R, "FIRST_DECIDED", 0.0)
    assert kept == _zone(real) != behind


def test_only_an_empty_commonest_level_is_a_question_not_asked(monkeypatch: "pytest.MonkeyPatch") -> None:
    """The same table with a word in the empty cell's place is fitted as version 0.1.0 fits it.

    MUTANT: the emptiness of the commonest level not read: a device's group beside the row it was charted on is taken
    for a rule, and the ties of a public table's lines within an operation fall.
    """
    real = _table(3000, 5)
    worded = dict(real, method=[cell or "Peripheral" for cell in real["method"]])
    blank, now = _zone(real), _zone(worded)
    monkeypatch.setattr(R, "FIRST_DECIDED", 0.0)
    assert _zone(worded) == now
    assert _zone(real) != blank


def test_the_chance_of_each_rows_own_level() -> None:
    """`_together` given the rows' levels: the logarithm of each one's chance."""
    model: "dict[str, object]" = {"terms": [["one"]], "coefficients": [None, [math.log(2.0)], [math.log(5.0)]]}
    told = R._together(model, {}, 3, 3, [0, 1, 2])
    assert all(abs(one - math.log(share)) < 1e-12 for one, share in zip(told, (1 / 8, 2 / 8, 5 / 8)))
    target = R.Target(R.LABEL, [], [0, 1, 2], [2, 2, 2], 3)
    worse: "dict[str, object]" = {"terms": [["one"]], "coefficients": [None, [math.log(5.0)], [math.log(2.0)]]}
    assert R._tells_better(target, model, worse, {}, 3) and not R._tells_better(target, worse, model, {}, 3)
    assert not R._tells_better(target, model, model, {}, 3)
