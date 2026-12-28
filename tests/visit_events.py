"""An invented table of the events of emergency visits, and what never happens in it (plan P4-D624).

1,600 patients, about 2,300 visits and 28,000 rows, one row an event with the
minute it happened and the minute it was written down. Nothing in it comes
from any real table: every cell is drawn from the seed by the standard
library's generator, so a table is the same on every platform.

WHAT NEVER HAPPENS IS AS MUCH OF A TABLE AS WHAT DOES, and no comparison of
values shows it: a patient is not seen before arriving, does not arrive
twice in one visit, is not sent home and admitted, and nothing is written
down before it happened. A flow study counts exactly these (arrival to
doctor, doctor to decision), and code that finds a discharge before an
arrival stops or answers nonsense. `never` counts, in a table of the same
columns:

* `order`: of the visits holding both events of a pair that has one order
  (`ORDER`), those in which the second comes first;
* `twice`: of the visits holding an event that happens once a visit (`ONCE`),
  those holding it twice or more;
* `together`: the visits holding both of two events that never meet (`APART`),
  over the number chance alone would give.

AND HOW IT IS WRITTEN: `forms_apart`, the share of a column's cells written in
other shapes than the real table's (each figure a 9, each word an a, a minute
or a second of nought told apart), the worst column; and `written_before`, the
rows in 10,000 written down before they happened.
"""

from __future__ import annotations

import csv
import datetime
import io
import itertools
import math
import random
import re

import numpy as np
import pandas as pd

PATIENTS = 1600
PERSON, VISIT, EVENT, AT, WRITTEN = "PATIENT_NO", "VISIT_NO", "EVENT", "EVENT_TIME", "FILED_TIME"
HEADER = [PERSON, VISIT, "AGE", "GENDER", "ACUITY", EVENT, AT, WRITTEN, "PLACE", "RESULT_HOURS"]

# The road every visit takes, each step once, with the hours to it from the step before (middle, spread of the logarithm).
STEPS = (("ARRIVAL", 0.0, 0.0), ("TRIAGE", 0.15, 0.6), ("ROOMED", 0.6, 0.8), ("SEEN BY PHYSICIAN", 0.4, 0.7), ("DECISION", 2.2, 0.5))
LEAVES = ("DISCHARGE", "ADMISSION", "TRANSFER")
MAY_REPEAT = (("VITAL SIGNS", 3.2, "TRIAGE"), ("BLOOD DRAW", 1.1, "SEEN BY PHYSICIAN"), ("MEDICINE GIVEN", 1.8, "SEEN BY PHYSICIAN"),
              ("IMAGING", 0.7, "SEEN BY PHYSICIAN"))
ONCE = tuple(step for step, _middle, _spread in STEPS) + LEAVES + ("CAST APPLIED", "INTUBATION")
ORDER = tuple(itertools.combinations([step for step, _middle, _spread in STEPS], 2)) + tuple(
    (step, leave) for leave in LEAVES for step, _middle, _spread in STEPS)
APART = tuple(itertools.combinations(LEAVES, 2)) + (("CAST APPLIED", "INTUBATION"),)
PLACES = ("WAITING ROOM", "BAY 1", "BAY 2", "BAY 3", "RESUSCITATION")


def _stamp(when: datetime.datetime) -> str:
    return when.strftime("%m/%d/%Y %H:%M")


def make(seed: int, patients: int = PATIENTS) -> str:
    """The table at ``seed`` as the text of a CSV file, each visit's events in the order they happened."""
    draw = random.Random(f"visits-{seed}")
    held = io.StringIO()
    written = csv.writer(held, lineterminator="\n")
    written.writerow(HEADER)
    visits = 0
    for who in range(patients):
        age, gender = min(max(round(draw.gauss(52, 21)), 1), 89), draw.choice(("Female", "Male"))
        for _visit in range(draw.choices((1, 2, 3, 4), (70, 19, 8, 3))[0]):
            visits += 1
            acuity = draw.choices((1, 2, 3, 4, 5), (3, 17, 46, 27, 7))[0]
            start = datetime.datetime(2023, 1, 1) + datetime.timedelta(minutes=draw.randrange(365 * 24 * 60))
            slow = math.exp(draw.gauss(0, 0.3)) * (0.5 + 0.17 * acuity)
            at: "dict[str, float]" = {}
            hour = 0.0
            for step, middle, spread in STEPS:
                hour += max(middle * slow * math.exp(draw.gauss(0, spread)), 1 / 60) if middle else 0.0
                at[step] = hour
            events = [(hour, step) for step, hour in at.items()]
            leave = draw.choices(LEAVES, (max(4 * acuity - 3, 1), 30 / acuity, 2))[0]
            gone = hour + 0.3 + 1.5 * draw.random() + (3 * draw.random() if leave == "ADMISSION" else 0)
            events.append((gone, leave))
            for event, often, since in MAY_REPEAT:
                for _turn in range(sum(draw.random() < often * (1.5 - 0.15 * acuity) / 6 for _chance in range(6))):
                    events.append((at[since] + 1 / 60 + draw.random() * (gone - at[since] - 1 / 30), event))
            special = draw.random()
            if special < 0.09 and acuity >= 3:
                events.append((at["SEEN BY PHYSICIAN"] + 0.7 * (gone - at["SEEN BY PHYSICIAN"]), "CAST APPLIED"))
            elif acuity <= 2 and special < 0.45:
                events.append((at["SEEN BY PHYSICIAN"] + 0.1 * (gone - at["SEEN BY PHYSICIAN"]), "INTUBATION"))
            place = "RESUSCITATION" if acuity == 1 else draw.choice(PLACES[1:4])
            for hour, event in sorted(events):
                when = start + datetime.timedelta(minutes=round(hour * 60))
                filed = when + datetime.timedelta(minutes=0 if draw.random() < 0.4 else 1 + int(draw.expovariate(1 / 9)))
                result = f"{draw.lognormvariate(0.1, 0.5):.2f}" if event in ("BLOOD DRAW", "IMAGING") else ""
                written.writerow([f"P{200000 + who}", f"V{700000 + visits}", f"{age}", gender, f"{acuity}", event, _stamp(when), _stamp(filed),
                                  PLACES[0] if event in ("ARRIVAL", "TRIAGE") else place, result])
    return held.getvalue()


# What the person who holds the table knows of its columns (`twin_routes.truthful`).
KNOWS = {PERSON: "identifier", VISIT: "record", "AGE": "measurement", "ACUITY": "code", EVENT: "keep", "RESULT_HOURS": "measurement"}


def read(text: str) -> pd.DataFrame:
    return pd.read_csv(io.StringIO(text), dtype=str, keep_default_na=False)


def _moments(cells: pd.Series) -> pd.Series:
    """The minutes of a column of stamps, counted from 1900; nan where a cell holds none."""
    known = pd.Series(cells[cells != ""].unique(), dtype=object)
    moments = (pd.to_datetime(known, errors="coerce", format="mixed") - pd.Timestamp("1900-01-01")) / pd.Timedelta(minutes=1)
    return cells.map(dict(zip(known, moments))).astype(float)


def never(table: pd.DataFrame) -> "dict[str, float]":
    """The three shares of what never happens in the real table (the module's own words say which)."""
    d = table[(table[VISIT] != "") & (table[EVENT] != "")]
    moments = _moments(d[AT])
    visits = d[VISIT].nunique()
    held = pd.DataFrame({"visit": d[VISIT], "event": d[EVENT], "at": moments}).groupby(["event", "visit"]).at.agg(["size", "min"])
    of = {event: held.loc[event] for event in held.index.get_level_values(0).unique()}
    broken = both = twice = holders = 0
    for one, other in ORDER:
        if one in of and other in of:
            away = (of[other]["min"] - of[one]["min"]).dropna()
            broken, both = broken + int((away < 0).sum()), both + len(away)
    for event in ONCE:
        if event in of:
            twice, holders = twice + int((of[event]["size"] > 1).sum()), holders + len(of[event])
    met = expected = 0.0
    for one, other in APART:
        if one in of and other in of:
            met += len(of[one].index.intersection(of[other].index))
            expected += len(of[one]) * len(of[other]) / visits
    return {"order": broken / both if both else 0.0, "twice": twice / holders if holders else 0.0,
            "together": met / expected if expected else 0.0}


def written_before(table: pd.DataFrame) -> float:
    """The rows in 10,000 written down before they happened."""
    away = (_moments(table[WRITTEN]) - _moments(table[AT])).dropna()
    return 10000 * float((away < 0).mean()) if len(away) else 0.0


def _shape(cell: str) -> str:
    """How a cell is written: each figure a 9, each run of letters an a; seconds or minutes of nought told apart."""
    told = re.sub(r"(?<=\d):00$", ":<nought>", cell)
    return re.sub(r"\d", "9", re.sub(r"[A-Za-z]+(?![^<]*>)", "a", told))


def _shapes(cells: pd.Series) -> "dict[str, float]":
    counts = cells.value_counts(normalize=True)
    found: "dict[str, float]" = {}
    for cell, share in counts.items():
        shape = _shape(str(cell))
        found[shape] = found.get(shape, 0.0) + float(share)
    return found


FIGURES = (PERSON, VISIT, "AGE", AT, WRITTEN, "RESULT_HOURS")


def forms_apart(real: pd.DataFrame, other: pd.DataFrame) -> "dict[str, float]":
    """For each column holding figures, the share of the cells written in other shapes than the real table's."""
    found = {}
    for column in FIGURES:
        one, two = _shapes(real[column]), _shapes(other[column])
        found[column] = 0.5 * sum(abs(one.get(shape, 0.0) - two.get(shape, 0.0)) for shape in {*one, *two})
    return found


def shuffled(table: pd.DataFrame, seed: int) -> pd.DataFrame:
    """The table with every column shuffled on its own: the same values, no relation between them."""
    draw = random.Random(f"visits shuffled-{seed}")
    columns: "dict[str, list[str]]" = {}
    for column in table.columns:
        cells = list(table[column])
        draw.shuffle(cells)
        columns[column] = cells
    return pd.DataFrame(columns)


def spoiled_stamps(table: pd.DataFrame) -> pd.DataFrame:
    """The table with seconds written after every filed stamp: the same moments, written another way."""
    return table.assign(**{WRITTEN: np.where(table[WRITTEN] != "", table[WRITTEN] + ":00", "")})
