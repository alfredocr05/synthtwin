"""Skip logic and bounds between two numbers: a generated sweep of invented layouts (lane GATE-1).

A form asks a follow-up item only after a gate answer: packs a day only
after "smokes: yes", the year of quitting only after "former", the
details of a pain only where its score is above nought. The follow-up is
EMPTY on every row whose gate does not ask it and FILLED on every row
whose gate does. A second family of rules ties two numbers of one row by
an order: no one has smoked for longer than their age less twelve years,
no diagnosis is older than the patient, no stay in intensive care is
longer than the stay, no more tests are positive than were done.

`LAYOUTS` covers the ways such a table is written, each a
`health_zoo.Table` that `health_zoo.run_table` drives end to end as the
zoo drives its catalogue:

* the gate: a two-level label (`Yes`/`No`), a three-level label asked at
  one level and at two, the codes a form exports in place of its words
  (`1`/`2`/`3` and `0`/`1`), a score asked above a cut (many values, and
  a four-valued item), and a gate left unanswered on some rows;
* the follow-up: a number of many values, of four, three and two values
  (`0.5`/`1`/`1.5`/`2` packs, `5`/`10`/`20` cigarettes), a number with
  one decimal, a label, a yes/no label, free text and a date; written
  AFTER its gate and BEFORE it; one follow-up gating another in turn;
* the bounds: an order with an offset that many rows sit on (years
  smoked against age less twelve, the smaller column written first and
  written last), an order no row sits on (the lower pressure under the
  upper), an order equal on many rows (a diagnosis's age against the age,
  positive tests against tests done, days in intensive care against the
  stay, with one decimal);
* `compact_form`: the classes in one small form for the gate file (few
  values before and after a yes/no gate, a four-valued gate asking a
  number of many values, years smoked under the age less twelve).

`RULES` reads each layout's rules on a whole file, each returning (rows
breaking it, rows it reads); every rule holds on every row of the real
table, so a twin's break share is the twin's. `STATISTICS` reads what a
study computes from them: the share empty within each gate level and the
mean of a number within each gate level. `measure` reads one real file
and its twin.

THE LAYOUTS ARE NOT IN THE CATALOGUE (`health_zoo.catalogue()`): below
the owner's table floor the twin is the description's alone, which
carries no rule between columns, so they are read at the floor (20,000
rows) by `tests/test_skip_logic.py` and by whoever drives them.
"""

from __future__ import annotations

import dataclasses
import datetime
import math
import pathlib
import random
from typing import Callable

from health_zoo import Table, _csv_reader, csv_bytes

SEED = 20261202
REMARKS = ("advised", "leaflet", "given", "plan", "to", "stop", "next", "visit", "patch", "offered", "declined",
           "gum", "trial", "review", "in", "four", "weeks", "support", "line", "number", "discussed", "goal", "set")
KINDS = ("cigarettes", "cigarettes", "cigarettes", "cigars", "pipe", "vaping", "vaping")


def _write(header: "list[str]", rows: "list[list[str]]") -> bytes:
    return csv_bytes(header, rows)


def _remark(draw: random.Random) -> str:
    return " ".join(draw.choice(REMARKS) for _word in range(draw.randint(3, 7)))


def _day(draw: random.Random, first: datetime.date, span: int) -> str:
    return (first + datetime.timedelta(days=draw.randrange(span))).isoformat()


@dataclasses.dataclass(frozen=True)
class Gated:
    """A follow-up column asked only where its gate column holds one of `levels` (or a number at or past `cut`)."""

    column: str
    gate: str
    levels: "tuple[str, ...]" = ()
    cut: "float | None" = None

    def asks(self, cell: str) -> bool:
        if self.cut is not None:
            value = _number(cell)
            return value is not None and value >= self.cut
        return cell in self.levels


@dataclasses.dataclass(frozen=True)
class Bound:
    """Two numbers of a row, `lower` never above `upper` plus `offset` where both hold a number."""

    lower: str
    upper: str
    offset: float = 0.0


@dataclasses.dataclass(frozen=True)
class Layout:
    """One invented table of the sweep: its maker, its gated columns, its bounds, the means a study reads within a gate."""

    name: str
    build: "Callable[[int, int], tuple[list[str], list[list[str]]]]"
    gated: "tuple[Gated, ...]"
    bounds: "tuple[Bound, ...]"
    means: "tuple[tuple[str, str], ...]"
    knows: "dict[str, str]"


def _number(cell: str) -> "float | None":
    try:
        value = float(cell)
    except ValueError:
        return None
    return value if math.isfinite(value) else None


# -- the makers ------------------------------------------------------------------------------------


def yes_no_gate(n: int, seed: int) -> "tuple[list[str], list[list[str]]]":
    """A two-level gate and every kind of follow-up after it, one before it, and one follow-up gating another."""
    draw = random.Random(seed)
    header = ["form_ref", "stop_class", "age", "smokes", "years_smoked", "packs_a_day", "per_pack", "kind",
              "tried_to_stop", "times_tried", "carbon_monoxide", "advice_note", "quit_day"]
    rows = []
    for place in range(n):
        age = int(draw.uniform(18, 86))
        smokes = draw.random() < 0.22
        row = [f"F{900000 + place}", "", str(age), "Yes" if smokes else "No"] + [""] * 9
        if smokes:
            row[1] = str(draw.choice((1, 1, 2, 3)))
            row[4] = str(max(1, min(age - 12, int(draw.gauss(18, 10)))))
            row[5] = f"{draw.choice((0.5, 1, 1, 1.5, 2)):g}"
            row[6] = str(draw.choice((10, 20, 20)))
            row[7] = draw.choice(KINDS)
            tried = draw.random() < 0.45
            row[8] = "Yes" if tried else "No"
            row[9] = str(max(1, int(draw.expovariate(0.4)))) if tried else ""
            row[10] = f"{max(2.0, draw.gauss(18, 7)):.1f}"
            row[11] = _remark(draw)
            row[12] = _day(draw, datetime.date(2022, 1, 3), 700)
        rows.append(row)
    return header, rows


def three_level_gate(n: int, seed: int) -> "tuple[list[str], list[list[str]]]":
    """A three-level gate asked at one level and at two, with a follow-up written before it."""
    draw = random.Random(seed)
    header = ["form_ref", "per_day", "status", "years_smoked", "stop_year", "product", "advised", "age"]
    rows = []
    for place in range(n):
        age = int(draw.uniform(18, 86))
        status = draw.choices(("Never", "Former", "Current"), (55, 25, 20))[0]
        row = [f"G{700000 + place}", "", status, "", "", "", "", str(age)]
        if status != "Never":
            row[3] = str(max(1, min(age - 12, int(draw.gauss(20, 11)))))
        if status == "Current":
            row[1] = str(max(1, min(60, int(draw.lognormvariate(2.4, 0.6)))))
            row[5] = draw.choice(KINDS)
            row[6] = draw.choice(("Yes", "Yes", "No"))
        if status == "Former":
            row[4] = str(draw.randint(1975, 2023))
        rows.append(row)
    return header, rows


def coded_answers(n: int, seed: int) -> "tuple[list[str], list[list[str]]]":
    """Answers exported as their codes, each asking its follow-ups: `1`/`2`/`3` for current, former and never, and a `0`/`1` box."""
    draw = random.Random(seed)
    header = ["form_ref", "status_code", "per_day", "years", "tobacco_code", "any_alcohol", "drinks_a_week",
              "binge", "which_drink", "age"]
    rows = []
    for place in range(n):
        code = draw.choices((1, 2, 3), (20, 25, 55))[0]
        alcohol = draw.random() < 0.35
        row = [f"H{600000 + place}", str(code), "", "", "", "1" if alcohol else "0", "", "", "",
               str(int(draw.uniform(18, 86)))]
        if code == 1:
            row[2] = str(draw.choice((5, 10, 10, 20)))
            row[4] = str(draw.choice((1, 1, 2, 3, 4)))
        if code in (1, 2):
            row[3] = str(max(1, int(draw.gauss(19, 10))))
        if alcohol:
            row[6] = str(max(1, min(40, int(draw.lognormvariate(1.8, 0.7)))))
            row[7] = draw.choice(("0", "0", "1"))
            row[8] = draw.choice(("wine", "beer", "beer", "spirits"))
        rows.append(row)
    return header, rows


def score_cuts(n: int, seed: int) -> "tuple[list[str], list[list[str]]]":
    """Items asked above a cut of a score: a total of many values (at 10) and a four-valued item (at 1)."""
    draw = random.Random(seed)
    header = ["form_ref", "mood_total", "harm_item", "referral_note", "pain_item", "pain_site", "pain_minutes", "age"]
    rows = []
    for place in range(n):
        total = max(0, min(27, int(draw.gammavariate(1.6, 4.0))))
        pain = draw.choices((0, 1, 2, 3), (50, 22, 17, 11))[0]
        row = [f"K{500000 + place}", str(total), "", "", str(pain), "", "", str(int(draw.uniform(18, 86)))]
        if total >= 10:
            row[2] = str(draw.choices((0, 1, 2, 3), (55, 25, 13, 7))[0])
            row[3] = _remark(draw)
        if pain >= 1:
            row[5] = draw.choice(("back", "knee", "head", "hip", "neck"))
            row[6] = str(max(5, int(draw.lognormvariate(3.4, 0.8))))
        rows.append(row)
    return header, rows


def unanswered_gate(n: int, seed: int) -> "tuple[list[str], list[list[str]]]":
    """A gate some rows leave unanswered: its follow-ups empty there as after a no."""
    draw = random.Random(seed)
    header = ["form_ref", "smokes", "packs_a_day", "years_smoked", "age"]
    rows = []
    for place in range(n):
        age = int(draw.uniform(18, 86))
        answer = draw.choices(("Yes", "No", ""), (20, 72, 8))[0]
        row = [f"J{400000 + place}", answer, "", "", str(age)]
        if answer == "Yes":
            row[2] = f"{draw.choice((0.5, 1, 1, 1.5, 2)):g}"
            row[3] = str(max(1, min(age - 12, int(draw.gauss(18, 10)))))
        rows.append(row)
    return header, rows


def paired_bounds(n: int, seed: int) -> "tuple[list[str], list[list[str]]]":
    """Two numbers of a row in order: with an offset many rows sit on, with none sitting on it, equal on many rows."""
    draw = random.Random(seed)
    header = ["stay_ref", "years_smoked", "age", "age_at_diagnosis", "upper_pressure", "lower_pressure",
              "tests_done", "tests_positive", "care_unit_days", "stay_days"]
    rows = []
    for place in range(n):
        age = int(draw.uniform(18, 86))
        years = str(max(1, min(age - 12, int(draw.gauss(18, 10))))) if draw.random() < 0.3 else ""
        diagnosed = age - min(age - 1, int(draw.expovariate(0.12))) if draw.random() < 0.6 else 0
        upper = max(85, int(draw.gauss(132, 18)))
        lower = min(upper - 12, max(40, int(0.55 * upper + draw.gauss(8, 7))))
        done = max(1, int(draw.lognormvariate(1.2, 0.7)))
        positive = min(done, int(draw.expovariate(0.6))) if draw.random() < 0.5 else 0
        stay = round(max(0.5, draw.lognormvariate(1.3, 0.7)), 1)
        unit = (stay if draw.random() < 0.12 else round(stay * draw.random(), 1)) if draw.random() < 0.35 else None
        rows.append([f"S{8000000 + place}", years, str(age), str(diagnosed) if diagnosed else "", str(upper),
                     str(lower), str(done), str(positive), "" if unit is None else f"{unit:.1f}", f"{stay:.1f}"])
    return header, rows


def compact_form(n: int, seed: int) -> "tuple[list[str], list[list[str]]]":
    """The sweep's classes in one small form, for the gate file: few values before and after a yes/no gate, a gate
    of four values asking a number of many, and years smoked under the age less twelve."""
    draw = random.Random(seed)
    header = ["form_ref", "stop_class", "age", "smokes", "years_smoked", "packs_a_day", "pain_item", "pain_minutes"]
    rows = []
    for place in range(n):
        age = int(draw.uniform(18, 86))
        smokes = draw.random() < 0.22
        pain = draw.choices((0, 1, 2, 3), (50, 22, 17, 11))[0]
        row = [f"C{300000 + place}", "", str(age), "Yes" if smokes else "No", "", "", str(pain), ""]
        if smokes:
            row[1] = str(draw.choice((1, 1, 2, 3)))
            row[4] = str(max(1, min(age - 12, int(draw.gauss(18, 10)))))
            row[5] = f"{draw.choice((0.5, 1, 1, 1.5, 2)):g}"
        if pain >= 1:
            row[7] = str(max(5, int(draw.lognormvariate(3.4 + 0.2 * pain, 0.8))))
        rows.append(row)
    return header, rows


SMOKES = ("smokes", ("Yes",))
LAYOUTS: "tuple[Layout, ...]" = (
    Layout("yes_no_gate", yes_no_gate,
           (Gated("stop_class", *SMOKES), Gated("years_smoked", *SMOKES), Gated("packs_a_day", *SMOKES),
            Gated("per_pack", *SMOKES), Gated("kind", *SMOKES), Gated("tried_to_stop", *SMOKES),
            Gated("times_tried", "tried_to_stop", ("Yes",)), Gated("carbon_monoxide", *SMOKES),
            Gated("advice_note", *SMOKES), Gated("quit_day", *SMOKES)),
           (Bound("years_smoked", "age", -12.0),),
           (("age", "smokes"), ("packs_a_day", "kind"), ("years_smoked", "tried_to_stop")),
           {"form_ref": "identifier"}),
    Layout("three_level_gate", three_level_gate,
           (Gated("per_day", "status", ("Current",)), Gated("years_smoked", "status", ("Former", "Current")),
            Gated("stop_year", "status", ("Former",)), Gated("product", "status", ("Current",)),
            Gated("advised", "status", ("Current",))),
           (Bound("years_smoked", "age", -12.0),),
           (("age", "status"), ("years_smoked", "status")),
           {"form_ref": "identifier", "stop_year": "measurement"}),
    Layout("coded_answers", coded_answers,
           (Gated("per_day", "status_code", ("1",)), Gated("years", "status_code", ("1", "2")),
            Gated("tobacco_code", "status_code", ("1",)), Gated("drinks_a_week", "any_alcohol", ("1",)),
            Gated("binge", "any_alcohol", ("1",)), Gated("which_drink", "any_alcohol", ("1",))),
           (),
           (("age", "status_code"), ("years", "status_code"), ("age", "any_alcohol")),
           {"form_ref": "identifier"}),
    Layout("score_cuts", score_cuts,
           (Gated("harm_item", "mood_total", cut=10.0), Gated("referral_note", "mood_total", cut=10.0),
            Gated("pain_site", "pain_item", cut=1.0), Gated("pain_minutes", "pain_item", cut=1.0)),
           (),
           (("pain_minutes", "pain_item"), ("age", "pain_item")),
           {"form_ref": "identifier"}),
    Layout("unanswered_gate", unanswered_gate,
           (Gated("packs_a_day", *SMOKES), Gated("years_smoked", *SMOKES)),
           (Bound("years_smoked", "age", -12.0),),
           (("age", "smokes"),),
           {"form_ref": "identifier"}),
    Layout("paired_bounds", paired_bounds,
           (),
           (Bound("years_smoked", "age", -12.0), Bound("age_at_diagnosis", "age"),
            Bound("lower_pressure", "upper_pressure"), Bound("tests_positive", "tests_done"),
            Bound("care_unit_days", "stay_days")),
           (),
           {"stay_ref": "identifier"}),
    Layout("compact_form", compact_form,
           (Gated("stop_class", *SMOKES), Gated("years_smoked", *SMOKES), Gated("packs_a_day", *SMOKES),
            Gated("pain_minutes", "pain_item", cut=1.0)),
           (Bound("years_smoked", "age", -12.0),),
           (("age", "smokes"), ("pain_minutes", "pain_item")),
           {"form_ref": "identifier"}),
)


def layout_named(name: str) -> Layout:
    for layout in LAYOUTS:
        if layout.name == name:
            return layout
    raise KeyError(name)


def table_of(layout: Layout) -> Table:
    """The layout as a `health_zoo.Table`, which `health_zoo.run_table` drives end to end."""
    header, _rows = layout.build(12, 1)
    return Table(layout.name, ".csv", layout.build, _write, {layout.name: tuple(header)}, layout.knows, _csv_reader(), ())


TABLES: "tuple[Table, ...]" = tuple(table_of(layout) for layout in LAYOUTS)


# -- the rules and the statistics: each reads the whole file as text ------------------------------------------
# (`pandas.read_csv(dtype=str, keep_default_na=False)`) and is linear in the rows.


def filled_where_not_asked(frame: object, gated: Gated) -> "tuple[int, int]":
    """Rows the gate does not ask that hold a follow-up anyway, of the rows it does not ask."""
    pairs = [(gate, cell) for gate, cell in zip(frame[gated.gate], frame[gated.column])]  # type: ignore[index]
    unasked = [cell for gate, cell in pairs if not gated.asks(gate)]
    return sum(bool(cell.strip()) for cell in unasked), len(unasked)


def empty_where_asked(frame: object, gated: Gated) -> "tuple[int, int]":
    """Rows the gate asks whose follow-up is empty, of the rows it asks."""
    pairs = [(gate, cell) for gate, cell in zip(frame[gated.gate], frame[gated.column])]  # type: ignore[index]
    asked = [cell for gate, cell in pairs if gated.asks(gate)]
    return sum(not cell.strip() for cell in asked), len(asked)


def bound_broken(frame: object, bound: Bound) -> "tuple[int, int]":
    """Rows where both numbers stand and the lower is above the upper plus the offset, of those rows."""
    broken = read = 0
    for low, high in zip(frame[bound.lower], frame[bound.upper]):  # type: ignore[index]
        a, b = _number(low), _number(high)
        if a is not None and b is not None:
            read += 1
            broken += a > b + bound.offset
    return broken, read


def empty_share_by_level(frame: object, gated: Gated) -> "dict[str, float]":
    """The share of the follow-up's cells empty within each gate level (each spelling of the gate a level)."""
    counts: "dict[str, list[int]]" = {}
    for gate, cell in zip(frame[gated.gate], frame[gated.column]):  # type: ignore[index]
        level = gate if gated.cut is None else ("asked" if gated.asks(gate) else "not asked")
        held = counts.setdefault(level, [0, 0])
        held[0] += not cell.strip()
        held[1] += 1
    return {level: held[0] / held[1] for level, held in sorted(counts.items())}


def mean_by_level(frame: object, value: str, gate: str) -> "dict[str, tuple[float, int]]":
    """The mean of a number column within each level of a gate column (rows holding a number), with its rows."""
    sums: "dict[str, list[float]]" = {}
    for level, cell in zip(frame[gate], frame[value]):  # type: ignore[index]
        number = _number(cell)
        if number is not None:
            held = sums.setdefault(level, [0.0, 0.0])
            held[0] += number
            held[1] += 1
    return {level: (held[0] / held[1], int(held[1])) for level, held in sorted(sums.items())}


def spread(frame: object, value: str) -> float:
    """The standard deviation of a number column over its rows holding a number."""
    numbers = [number for number in (_number(cell) for cell in frame[value]) if number is not None]  # type: ignore[index]
    if len(numbers) < 2:
        return 0.0
    mean = math.fsum(numbers) / len(numbers)
    return math.sqrt(math.fsum((x - mean) ** 2 for x in numbers) / (len(numbers) - 1))


def _read(path: pathlib.Path) -> object:
    import pandas

    return pandas.read_csv(path, dtype=str, keep_default_na=False)


def measure(name: str, real: pathlib.Path, twin: pathlib.Path) -> "dict[str, object]":
    """Every rule's break share and every statistic on the real file and its twin.

    `rules`: for each gated column the share filled where its gate does
    not ask it and the share empty where it does, for each bound the share
    broken (real 0 on every rule). `empty_by_level`: each gated column's
    empty share within each gate level. `means`: each mean a study reads
    within a gate level, with the real column's standard deviation, so a
    difference reads in spreads.
    """
    layout = layout_named(name)
    frames = {"real": _read(real), "twin": _read(twin)}
    rules: "dict[str, dict[str, float | None]]" = {}
    levels: "dict[str, dict[str, dict[str, float]]]" = {}
    for gated in layout.gated:
        for label, reader in (("filled where not asked", filled_where_not_asked), ("empty where asked", empty_where_asked)):
            key = f"{gated.column} {label}"
            rules[key] = {}
            for side, frame in frames.items():
                broken, read = reader(frame, gated)
                rules[key][side] = broken / read if read else None
        levels[gated.column] = {side: empty_share_by_level(frame, gated) for side, frame in frames.items()}
    for bound in layout.bounds:
        key = f"{bound.lower} at most {bound.upper}" + (f" {bound.offset:+g}" if bound.offset else "")
        rules[key] = {}
        for side, frame in frames.items():
            broken, read = bound_broken(frame, bound)
            rules[key][side] = broken / read if read else None
    means: "dict[str, dict[str, object]]" = {}
    for value, gate in layout.means:
        means[f"{value} by {gate}"] = {
            "real": mean_by_level(frames["real"], value, gate), "twin": mean_by_level(frames["twin"], value, gate),
            "real_sd": spread(frames["real"], value),
        }
    return {"rules": rules, "empty_by_level": levels, "means": means}


def worst(result: "dict[str, object]") -> "tuple[float, float]":
    """The largest twin break share of any rule, and the largest gap of a within-level mean in real spreads."""
    rules = result["rules"]
    largest = 0.0
    for shares in rules.values():  # type: ignore[attr-defined]
        twin = shares.get("twin")
        if twin is not None:
            largest = max(largest, twin)
    gap = 0.0
    for entry in result["means"].values():  # type: ignore[attr-defined]
        real, twin, sd = entry["real"], entry["twin"], entry["real_sd"]
        for level, (mean, _rows) in real.items():
            if level in twin and sd > 0:
                gap = max(gap, abs(twin[level][0] - mean) / sd)
    return largest, gap
