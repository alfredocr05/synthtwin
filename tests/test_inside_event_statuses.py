"""Gate file of lane STATS-F: a status of three or four levels written beside its time is the time's event label.

THE CLASS. A follow-up with competing events writes the days to whichever came first and, beside them, which it
was: a readmission, a death, or the end of follow-up. Only a two-level label was read as an event's label, so the
battery's methods table's days to the exit were fitted on normal scores and the status after them, and the twin
carried each cause's effects short: the cause-specific Cox model's age term of the readmission 0.265 to 0.278 against
a real 0.289 (an error of 0.006) and the Fine-Gray model's 0.218 to 0.233 against 0.245, on three draws of the zone
alone at 100,000 rows. Such a status is now the time's event label (`inside_relations.EVENT_STATUSES`): the time is
read on its hazard's scale, the status fitted before it, and the time fitted apart on each event level's rows and on
the rows of the level followed longest (`_strata`, `_censoring_level`).

WHAT IT HOLDS (each clause red on its mutant, lane STATS-F's report):

* The status is paired with its days, fitted before them, and the days hold one model a cause beside the censored
  rows' (mutants: the statuses off; the level followed longest not read).
* The twin drawn from the zone alone keeps both causes' cause-specific Cox age terms within 0.02 of the real table's
  on average over four draws, where the days fitted before their status read the readmission's 0.028 short and the
  death's 0.048 high (mutant: the statuses off).
* A label of three or four levels that names no end of follow-up or event is no status: the methods table's grade of
  the first pressure (none, mild, moderate, severe), written just after the cuff pressure and holding lower pressures on
  its lower grades, was read as the pressure's status at seeds 2 and 3, and the twin's two pressures lost their
  agreement (the spread of their differences 7.13 and 7.17 against a real 6.23; mutant: the words not read).
* Each cause's days take the parents of the status's own model (the treatment, which moves the readmission's chance,
  moves its timing too; mutant: the status's parents not taken).

Every table here is drawn by the standard library's `random` from a seed, at run time; nothing is committed.
"""

from __future__ import annotations

import math
import random

import pytest

import reliability_tables as T
from synthtwin import inside_relations as R, twinstore
from test_inside_event_times import _profile

CAUSES = ("readmitted", "died")


def _follow_up(rows: int, seed: int) -> "dict[str, list[str]]":
    draw = random.Random(seed)
    out: "dict[str, list[str]]" = {"age": [], "treated": [], "exit_days": [], "exit_reason": []}
    for _row in range(rows):
        age = int(min(90, max(18, draw.gauss(62, 12))))
        treated = draw.random() < 0.4
        back = 700.0 * (-math.log(max(1e-12, draw.random())) / math.exp(0.03 * (age - 62) - 0.5 * treated)) ** (1 / 1.1)
        death = 2500.0 * (-math.log(max(1e-12, draw.random())) / math.exp(0.06 * (age - 62))) ** (1 / 1.3)
        end = draw.uniform(90, 1095)
        first = min(back, death, end)
        out["age"] += [str(age)]
        out["treated"] += ["Y" if treated else "N"]
        out["exit_days"] += [str(max(1, int(first)))]
        out["exit_reason"] += ["readmitted" if first == back else ("died" if first == death else "censored")]
    return out


def _encoded(columns: "dict[str, list[str]]") -> "tuple[list[R.Encoded], list[int]]":
    sample = R.sample_rows(len(columns["age"]))
    encoded = []
    for place, name in enumerate(columns):
        kind = R.LABEL if name in ("treated", "exit_reason") else R.NUMBER
        spellings = tuple(sorted(set(columns[name]))) if kind == R.LABEL else ()
        found = R.encode(R.ColumnSpec(name, place, kind, 90 if name == "age" else 0, spellings, ""), columns[name],
                         sample, None)
        assert found is not None
        encoded.append(found)
    return encoded, sample


def _age_terms(columns: "dict[str, list[str]]") -> "list[float]":
    """Each cause's cause-specific Cox model on age and the treatment: its age term (a decade)."""
    numpy = pytest.importorskip("numpy")
    pandas = pytest.importorskip("pandas")
    smf = pytest.importorskip("statsmodels.formula.api")
    data = pandas.DataFrame({"t": [float(cell) for cell in columns["exit_days"]],
                             "a": [(float(cell) - 62) / 10 for cell in columns["age"]],
                             "x": [1 if cell == "Y" else 0 for cell in columns["treated"]]})
    out: "list[float]" = []
    for cause in CAUSES:
        status = numpy.array([1 if cell == cause else 0 for cell in columns["exit_reason"]])
        out += [float(smf.phreg("t ~ a + x", data=data, status=status, ties="breslow").fit().params[0])]
    return out


def test_a_status_beside_its_days_is_their_event_label_and_each_cause_is_fitted_apart() -> None:
    columns = _follow_up(20_000, 3)
    encoded, sample = _encoded(columns)
    assert R.event_pairs(encoded) == {"exit_days": "exit_reason"}
    zone = R.fit_zone(encoded, len(sample), len(sample))
    entries = {entry["name"]: entry for entry in zone["columns"]}  # type: ignore[union-attr,index]
    order = [entry["name"] for entry in zone["columns"]]  # type: ignore[union-attr,index]
    assert order.index("exit_reason") == order.index("exit_days") - 1, order
    statuses = entries["exit_days"]["value_events"]
    levels = entries["exit_reason"]["levels"]
    assert statuses["column"] == "exit_reason"
    assert sorted(levels[model["code"]] for model in statuses["models"]) == sorted(CAUSES)


def test_the_twin_keeps_each_cause_s_age_term() -> None:
    columns = _follow_up(20_000, 3)
    encoded, sample = _encoded(columns)
    zone = R.fit_zone(encoded, len(sample), len(sample))
    real = _age_terms(columns)
    found: "list[list[float]]" = []
    for seed in range(4):
        shuffle = random.Random(f"strict-{seed}")
        held = {}
        for name, cells in columns.items():
            mixed = list(cells)
            shuffle.shuffle(mixed)
            held[name] = twinstore.held_column(mixed)
        drawn = R.draw_columns(zone, _profile(columns), held, seed)  # type: ignore[arg-type]
        found += [_age_terms({name: twinstore.column_cells(column) for name, column in drawn.items()})]
    for place in range(len(CAUSES)):
        mean = math.fsum([terms[place] for terms in found]) / len(found)
        assert abs(mean - real[place]) <= 0.02, (CAUSES[place], found, real)


def _methods(seed: int) -> "tuple[list[R.Encoded], list[int]]":
    """The battery's methods table at 20,000 rows, its columns encoded as the battery's truthful answers read them."""
    text = T.text("T9", 20_000, seed)
    lines = text.splitlines()
    header = lines[0].split(",")
    columns = {name: [line.split(",")[at] for line in lines[1:]] for at, name in enumerate(header)}
    sample = R.sample_rows(len(lines) - 1)
    encoded = []
    for place, name in enumerate(header):
        known = T.KNOWS["T9"].get(name, "")
        if known == "identifier":
            continue
        filled = [cell for cell in columns[name] if cell.strip()]
        numeric = sum(1 for cell in filled if R.number_of(cell) is not None)
        kind = R.NUMBER if filled and numeric >= 0.9 * len(filled) and len(set(filled)) > 2 else R.LABEL
        if known == "code":
            kind = R.LABEL
        spellings = tuple(sorted(set(columns[name]))) if kind == R.LABEL else ()
        found = R.encode(R.ColumnSpec(name, place, kind, 90 if name == "age" else 0, spellings, ""), columns[name],
                         sample, None)
        if found is not None:
            encoded.append(found)
    return encoded, sample


def test_a_grade_beside_a_pressure_is_no_status() -> None:
    encoded, _sample = _methods(2)
    pairs = R.event_pairs(R.exposures_first(encoded))
    # the premise: the grade holds lower cuff pressures on its lower levels, past the event z
    grade = next(column for column in encoded if column.entry["name"] == "grade_first")
    cuff = next(column for column in encoded if column.entry["name"] == "cuff_sbp")
    timed = R._timed(cuff)
    assert timed is not None
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(R, "_STATUS_WORDS", tuple(f"{level}".lower() for level in grade.entry["levels"]))
        assert R.statuses_shorten(grade, timed)
    assert "cuff_sbp" not in pairs and pairs.get("exit_days") == "exit_reason", pairs


def test_each_cause_s_days_take_the_parents_of_the_status() -> None:
    """What moves a cause's chance moves its timing too: the methods table's treatment lowers the readmission's hazard
    and is given more to the older, so the status's model takes it, and every kind of rows' days take it beside the
    parents of the days' own fit on every row, where it stays under the gate (lane STATS-F: without it the treated
    patients' readmissions came early in the twin, their log days 0.04 to 0.11 short against the real ones;
    mutant: the status's parents not taken)."""
    encoded, sample = _methods(2)
    zone = R.fit_zone(encoded, len(sample), len(sample))
    entries = {entry["name"]: entry for entry in zone["columns"]}  # type: ignore[union-attr,index]
    treated = ["level", "treated", 1]
    assert treated in entries["exit_reason"]["value"]["terms"]
    for model in [entries["exit_days"]["value"]] + [one["model"] for one in entries["exit_days"]["value_events"]["models"]]:
        assert treated in model["terms"], model["terms"]
