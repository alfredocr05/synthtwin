"""Links between a patient's visits that the twin lost without a word (plan decisions P4-D925 and P4-D926).

TWO NUMBERS OF DIFFERENT DAYS (P4-D925). An ejection fraction stands on the days of an echo, a BNP on those of a blood
sample. Their ties on a row and inside a patient cannot be read where hardly a row holds both, the record writes nought
for each, and the draw took that nought for "not linked": on an invented clinic of 20,000 days the patients' averages
went together by -.84, in the twin by -.07 (0.1.0: -.78). Such a tie is now taken as not known, and the averages go
together as the patients' levels do.

LINKS THAT HIDE EACH OTHER (P4-D926). The terms of a number's course and of a yes/no's model that were under the gate
were set aside all at once. Two terms that say nearly the same are each under it while the other is there: the time and
its square in one arm of a trial, a visit's body mass index and the patient's usual one. A treatment that changed the
pressure over the visits plainly (z 5) left no trace in the twin, in 0.1.0 as well, and knee pain lost its link with the
body mass index. The weakest term now goes first and the others are weighed again without it.

Every table is invented and drawn here from a seed; nothing is committed.
"""

import datetime
import math
import random

import pytest

from synthtwin import inside_trajectories as I

FIRST_DAY = datetime.date(2018, 1, 1)


def _mean(values: "list[float]") -> float:
    return math.fsum(values) / len(values)


def _tie(first: "list[float]", second: "list[float]") -> float:
    a, b = _mean(first), _mean(second)
    over = math.fsum([(x - a) * (y - b) for x, y in zip(first, second, strict=True)])
    return over / math.sqrt(math.fsum([(x - a) ** 2 for x in first]) * math.fsum([(y - b) ** 2 for y in second]))


def _rows_of(table: "dict[str, list[str]]") -> "dict[str, list[int]]":
    """Each patient's rows, by date."""
    out: "dict[str, list[int]]" = {}
    for row, person in enumerate(table["person"]):
        out.setdefault(person, []).append(row)
    return {person: sorted(rows, key=lambda row: table["seen_on"][row]) for person, rows in out.items()}


def _twins(table: "dict[str, list[str]]", moving: "tuple[str, ...]", count: int = 3) -> "tuple[dict[str, object], list[dict[str, list[str]]]]":
    """The record of the table's visits, and twins dealt by it from the table's own cells in no order."""
    zone = I.zone_from_columns({name: list(cells) for name, cells in table.items()}, "person", ())
    assert zone is not None
    draw = random.Random(9)
    out = []
    for seed in range(1, count + 1):
        cells = {name: list(column) for name, column in table.items()}
        for name in moving:
            held = [cell for cell in cells[name] if cell]
            draw.shuffle(held)
            left = iter(held)
            cells[name] = [next(left) if cell else "" for cell in cells[name]]
        out += [I.applied(zone, list(cells), cells, seed).columns]
    return zone, out


# -- two numbers of different days (P4-D925) ---------------------------------------------------------------------------


def _heart_clinic(share: float, seed: int, people: int = 1100) -> "dict[str, list[str]]":
    """Days of an echo, of a blood sample and of the office; on ``share`` of all days echo and blood sample fall together."""
    draw = random.Random(f"heart-{seed}")
    out: "dict[str, list[str]]" = {name: [] for name in ("person", "clinic", "seen_on", "ejection", "bnp", "pressure")}
    for person in range(people):
        sick, clinic = draw.gauss(0.0, 1.0), draw.choice(("north", "south"))
        pumping, hormone, usual = 48.0 - 9.5 * sick + 2.5 * draw.gauss(0.0, 1.0), 5.6 + 0.85 * sick + 0.25 * draw.gauss(0.0, 1.0), 128.0 - 5.0 * sick + 9.0 * draw.gauss(0.0, 1.0)
        kinds = ["echo", "blood"] + [draw.choice(["echo", "blood", "office"]) for _more in range(draw.randint(3, 7))]
        draw.shuffle(kinds)
        day = FIRST_DAY + datetime.timedelta(days=draw.randrange(700))
        for kind in kinds:
            both = draw.random() < share
            one, other = draw.gauss(0.0, 1.0), draw.gauss(0.0, 1.0)
            ejection = min(78, max(8, round(pumping + 4.0 * one)))
            bnp = max(5, round(math.exp(hormone + 0.45 * (-0.6 * one + 0.8 * other))))
            for name, cell in (("person", f"H{1000 + person}"), ("clinic", clinic), ("seen_on", day.isoformat()),
                               ("ejection", str(ejection) if kind == "echo" or both else ""),
                               ("bnp", str(bnp) if kind == "blood" or both else ""),
                               ("pressure", str(round(usual + 9.0 * draw.gauss(0.0, 1.0))) if kind == "office" else "")):
                out[name] += [cell]
            day += datetime.timedelta(days=draw.randrange(10, 80))
    return out


def _averages_tie(table: "dict[str, list[str]]", first: str, second: str) -> float:
    pairs = []
    for rows in _rows_of(table).values():
        a = [float(table[first][row]) for row in rows if table[first][row]]
        b = [float(table[second][row]) for row in rows if table[second][row]]
        if a and b:
            pairs += [(_mean(a), _mean([math.log(value) for value in b]) if second == "bnp" else _mean(b))]
    return _tie([a for a, _b in pairs], [b for _a, b in pairs])


@pytest.mark.parametrize("share", [0.0, 0.015])
def test_numbers_of_different_days_go_together_as_the_patients_do(share: float) -> None:
    """The patients' averages of an ejection fraction and a BNP, and of either with the pressure, where the two are never, or hardly ever, measured on one day."""
    table = _heart_clinic(share, 1)
    together = sum(1 for a, b in zip(table["ejection"], table["bnp"], strict=True) if a and b)
    assert together == 0 if share == 0.0 else 50 <= together <= 200
    zone, twins = _twins(table, ("ejection", "bnp", "pressure"))
    names = [entry["column"] for entry in zone["numbers"]]
    a, b = names.index("ejection"), names.index("bnp")
    assert zone["inside_corr"][a][b] == 0.0, "the case is one whose tie inside a patient is not known"
    real = _averages_tie(table, "ejection", "bnp")
    assert real < -0.75
    assert abs(_mean([_averages_tie(twin, "ejection", "bnp") for twin in twins]) - real) < 0.04
    beside = _averages_tie(table, "ejection", "pressure")
    assert beside > 0.25
    assert abs(_mean([_averages_tie(twin, "ejection", "pressure") for twin in twins]) - beside) < 0.12


def test_a_row_that_holds_both_keeps_its_own_tie() -> None:
    """On the few days that hold both numbers they go together as in the table: what the averages do not hold stands inside the patient."""
    table = _heart_clinic(0.015, 1)
    _zone, twins = _twins(table, ("ejection", "bnp", "pressure"))

    def on_a_day(one: "dict[str, list[str]]") -> float:
        pairs = [(float(a), math.log(float(b))) for a, b in zip(one["ejection"], one["bnp"], strict=True) if a and b]
        return _tie([a for a, _b in pairs], [b for _a, b in pairs])

    assert abs(_mean([on_a_day(twin) for twin in twins]) - on_a_day(table)) < 0.12


# -- links that hide each other (P4-D926) ------------------------------------------------------------------------------


def _trial(effect: float, seed: int, people: int = 1200) -> "dict[str, list[str]]":
    """A trial of five to nine visits a month apart: in the treated arm the pressure falls ``effect`` a visit more."""
    draw = random.Random(f"trial-{seed}")
    out: "dict[str, list[str]]" = {name: [] for name in ("person", "clinic", "arm", "seen_on", "pressure")}
    for person in range(people):
        arm, clinic, usual = draw.choice(("placebo", "drug")), draw.choice(("north", "south")), 142.0 + 11.0 * draw.gauss(0.0, 1.0)
        day = FIRST_DAY + datetime.timedelta(days=draw.randrange(600))
        for visit in range(draw.randint(5, 9)):
            value = usual - 0.3 * visit - (effect * visit if arm == "drug" else 0.0) + 10.0 * draw.gauss(0.0, 1.0)
            for name, cell in (("person", f"T{1000 + person}"), ("clinic", clinic), ("arm", arm), ("seen_on", day.isoformat()), ("pressure", str(round(value)))):
                out[name] += [cell]
            day += datetime.timedelta(days=draw.randrange(28, 34))
    return out


def _change_by_arm(table: "dict[str, list[str]]") -> float:
    """How much more the pressure changes a visit in the treated arm: each patient's own line, the arms' averages apart."""
    slopes: "dict[str, list[float]]" = {"placebo": [], "drug": []}
    for rows in _rows_of(table).values():
        centre = (len(rows) - 1) / 2.0
        square = math.fsum([(place - centre) ** 2 for place in range(len(rows))])
        slopes[table["arm"][rows[0]]] += [math.fsum([(place - centre) * float(table["pressure"][row]) for place, row in enumerate(rows)]) / square]
    return _mean(slopes["drug"]) - _mean(slopes["placebo"])


def _said_of_the_arm(zone: "dict[str, object]") -> "list[str]":
    entry = zone["numbers"][0]
    return [term for term, value in zip(entry["terms"], entry["coefficients"], strict=True) if "arm" in term and value != 0.0]


@pytest.mark.parametrize("seed", [1, 2])
def test_a_treatments_change_over_the_visits_comes_through(seed: int) -> None:
    table = _trial(0.6, seed)
    real = _change_by_arm(table)
    assert real < -0.4
    zone, twins = _twins(table, ("pressure",))
    assert _said_of_the_arm(zone), "the record says nothing of the treatment's effect"
    assert abs(_mean([_change_by_arm(twin) for twin in twins]) - real) < 0.3


def test_an_arm_that_changes_nothing_is_given_no_change() -> None:
    """A trial without an effect, and without one by chance in its own patients."""
    table = _trial(0.0, 11)
    assert abs(_change_by_arm(table)) < 0.05
    zone, twins = _twins(table, ("pressure",))
    assert _said_of_the_arm(zone) == []
    assert abs(_mean([_change_by_arm(twin) for twin in twins])) < 0.2


def _knees(seed: int, people: int = 1300) -> "dict[str, list[str]]":
    """Visits with a weight, a stature, a body mass index that hardly moves inside a patient, and knee pain that goes with it."""
    draw = random.Random(f"knees-{seed}")
    out: "dict[str, list[str]]" = {name: [] for name in ("person", "clinic", "seen_on", "weight", "stature", "mass_index", "knee_pain")}
    for person in range(people):
        clinic, own, tall = draw.choice(("north", "south")), 28.5 + 5.2 * draw.gauss(0.0, 1.0), draw.gauss(170.0, 9.0)
        pain, day = 0.6 * draw.gauss(0.0, 1.0), FIRST_DAY + datetime.timedelta(days=draw.randrange(600))
        for _visit in range(draw.randint(4, 9)):
            index, stature = max(16.0, own + 0.55 * draw.gauss(0.0, 1.0)), tall + 0.3 * draw.gauss(0.0, 1.0)
            hurts = draw.random() < 1.0 / (1.0 + math.exp(1.1 - 0.3 * (index - 28.5) / 5.2 - pain))
            for name, cell in (("person", f"K{1000 + person}"), ("clinic", clinic), ("seen_on", day.isoformat()), ("weight", f"{index * (stature / 100.0) ** 2:.1f}"),
                               ("stature", f"{stature:.1f}"), ("mass_index", f"{index:.1f}"), ("knee_pain", "yes" if hurts else "no")):
                out[name] += [cell]
            day += datetime.timedelta(days=draw.randrange(20, 120))
    return out


@pytest.mark.parametrize("beside", [(), ("weight", "stature")])
def test_a_yes_no_keeps_its_link_with_a_number_that_hardly_moves(beside: "tuple[str, ...]") -> None:
    """Knee pain and the body mass index of the visit, alone and beside the weight and the stature it is made of."""
    whole = _knees(1)
    table = {name: whole[name] for name in whole if name not in ("weight", "stature") or name in beside}

    def heavier(one: "dict[str, list[str]]") -> float:
        """How much higher the index stands on visits with pain."""
        by = {answer: [float(value) for value, said in zip(one["mass_index"], one["knee_pain"], strict=True) if said == answer] for answer in ("yes", "no")}
        return _mean(by["yes"]) - _mean(by["no"])

    zone, twins = _twins(table, ("knee_pain",))
    entry = [one for one in zone["binaries"] if one["column"] == "knee_pain"][0]
    said = [term for term, value in zip(entry["terms"], entry["coefficients"], strict=True) if term.startswith(("row:", "usual:")) and value != 0.0]
    assert said, "the record says nothing of the link"
    real = heavier(table)
    assert real > 0.8
    assert abs(_mean([heavier(twin) for twin in twins]) - real) < 0.45 * real


def test_the_weakest_term_goes_first_and_the_others_are_weighed_again() -> None:
    """Two columns that say nearly the same and an effect of one of them: in the fit of both each is under the gate, and one of the two stays; a column of no effect goes."""
    draw = random.Random(5)
    design: "list[list[float]]" = []
    response: "list[float]" = []
    for _row in range(600):
        value = draw.gauss(0.0, 1.0)
        design += [[1.0, draw.gauss(0.0, 1.0), value, value + 0.03 * draw.gauss(0.0, 1.0), draw.gauss(0.0, 1.0)]]
        response += [0.25 * value + draw.gauss(0.0, 1.0)]
    names = ["intercept", "t", "one", "nearly the same", "nothing"]
    fitted = I.least_squares(design, response, list(range(600)))
    assert fitted is not None
    strength = [abs(value / error) for value, error in zip(fitted.beta, fitted.errors, strict=True)]
    assert max(strength[2], strength[3]) < I.GATE_Z, "the case is one of two terms that hide each other"
    kept = I._kept_terms(names, fitted)
    assert kept[:2] == [0, 1] and len(kept) == 3 and kept[2] in (2, 3)
    # What the table says of the terms that stay is what a fit without the others gives.
    again = I.least_squares([[row[a] for a in kept] for row in design], response, list(range(600)))
    assert again is not None and abs(again.beta[2] / again.errors[2]) > 4.0


def test_the_terms_kept_are_those_that_a_fit_after_every_step_keeps() -> None:
    """What the others say without the term set aside is worked out from the first fit, the table not read again: over 40 invented tables whose columns go together in threes and in a sum, the same terms stay as where the table is fitted anew after every step. Two of the 40 differ, by a term that lies at the gate itself."""
    names = ["intercept", "t"] + [f"column {place}" for place in range(6)]
    same = 0
    for seed in range(1, 41):
        draw = random.Random(f"steps-{seed}")
        design: "list[list[float]]" = []
        response: "list[float]" = []
        for _row in range(240):
            shared = [draw.gauss(0.0, 1.0) for _three in range(3)]
            own = [shared[place % 3] + 0.2 * draw.gauss(0.0, 1.0) for place in range(5)]
            own += [own[0] + own[1] + 0.2 * draw.gauss(0.0, 1.0)]
            design += [[1.0, draw.gauss(0.0, 1.0)] + own]
            response += [0.14 * (own[0] + own[1]) + 0.12 * shared[2] + draw.gauss(0.0, 1.0)]
        people = [row // 3 for row in range(len(design))]
        first = I.least_squares(design, response, people)
        assert first is not None
        anew = list(range(len(names)))
        while True:
            fitted = I.least_squares([[row[a] for a in anew] for row in design], response, people)
            assert fitted is not None
            strength = {a: abs(fitted.beta[place] / fitted.errors[place]) for place, a in enumerate(anew) if a > 1}
            weakest = min(strength, key=lambda a: strength[a], default=0)
            if weakest == 0 or strength[weakest] >= I.GATE_Z:
                break
            anew.remove(weakest)
        same += I._kept_terms(names, first) == anew
    assert same >= 36
