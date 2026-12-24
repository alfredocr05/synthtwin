"""An invented table of hospital orders whose truth is known, and 79 questions a clinician asks of it (plan P4-D624).

2,000 patients, about 2,900 stays and 40,000 rows, one row a dose: 20
medicines, facts of the patient (their age, gender and weight) and of the stay (unit,
severity, days, death) written beside every row. Nothing in it comes from any
real table; every cell is drawn from the seed by the standard library's
generator, so a table is the same on every platform.

WHAT IT HOLDS AT ONCE, and no public table of the project does: a dose that
follows weight or age in some medicines and in others not; the patient's own
dose level; a unit of dose that is a habit of the stay; medicines that go
together; the same medicine again at the next stay; an order of events and
intervals; severity that moves what is given, how, when and for how long; rows
of a clinic, without a stay; a length written only for what is run over time.

THE 79 QUESTIONS (`answers`), in eight families: `dose` (does the dose of
fentanyl follow the weight?), `how` (by vein, refused, how long), `which`
(who is given what), `together`, `stay` (how much a stay holds), `alike` (how
alike the rows of one patient or one stay are), `time`, `next` (the same again
at the next stay). THE TRUTH of each is its mean over fresh tables of the same
generator with its spread between them (`STANDARD`, 40 tables of seeds 1000 to
1039). A twin is a draw from a draw, so its answer is WITHIN REACH where it
lies no more than 3 times 1.41 spreads from the truth (`distances`, `REACH`):
a second real table is within reach for about 99 of 100.

AND FIVE THINGS THE ROWS OF ONE PATIENT AND ONE STAY SHARE, which no answer
above asks for by name: whether a cell is blank or filled as its medicine
demands (`blank_as_the_medicine_says`), whether a fact of the patient or of
the stay is one value on all their rows (`one_value`), each medicine's rows
beside the facts (`beside_the_facts`), how alike the rows of a stay, a patient
and a medicine are, each group counted ONCE (`likeness`: counting pairs of
rows lets a few long stays decide), and the patient's own level at the next
stay (`level_at_the_next_stay`).
"""

from __future__ import annotations

import csv
import io
import math
import random
import typing

import numpy as np
import pandas as pd

PATIENTS = 2000
PERSON, STAY, ITEM = "PATIENT_NO", "STAY_NO", "MEDICINE"
HEADER = [PERSON, STAY, "AGE", "GENDER", "WEIGHT", "UNIT", "SEVERITY", "NIGHTS", "DIED", ITEM, "DOSE", "DOSE_UNIT", "ROUTE", "STATUS",
          "START_HOUR", "MINUTES"]
PERSON_FACTS = ("AGE", "GENDER", "WEIGHT")
STAY_FACTS = ("UNIT", "SEVERITY", "NIGHTS", "DIED")


class Medicine(typing.NamedTuple):
    """How often a medicine is given and to whom (three hidden traits of a stay, age, gender), how much, how and for how long."""

    name: str
    base: float
    surgery: float
    infection: float
    heart: float
    age: float
    woman: float
    more: float
    dose: float
    spread: float
    by_weight: float
    by_age: float
    unit: str
    route: str
    every: float
    lasts: "float | None"


MEDICINES = (
    Medicine("ACETAMINOPHEN", 0.9, 0.1, 0.2, 0, 0, 0.1, 1.3, 650, 0.20, 0, 0, "mg", "either", 6, None),
    Medicine("ONDANSETRON", 0.2, 0, 0.1, 0, -0.4, 0.7, 0.8, 4, 0.10, 0, 0, "mg", "either", 8, None),
    Medicine("FENTANYL", -0.4, 1.2, 0, 0, -0.1, 0, 1.2, 75, 0.30, 0.8, -0.10, "mcg", "IV", 2, None),
    Medicine("MORPHINE", -0.6, 0.3, 0.1, 0, -0.1, 0, 1.0, 4, 0.30, 0.5, -0.15, "mg", "either", 4, None),
    Medicine("PROPOFOL", -1.0, 1.5, 0, 0.1, 0, 0, 1.1, 140, 0.25, 0.9, -0.20, "mg", "IV", 3, 180),
    Medicine("MIDAZOLAM", -1.2, 1.1, 0, 0, -0.3, 0, 0.5, 2, 0.30, 0.3, -0.25, "mg", "IV", 4, None),
    Medicine("NOREPINEPHRINE", -1.8, 1.0, 0.6, 0.3, 0.1, 0, 0.8, 8, 0.45, 0, 0, "mcg/min", "IV", 5, 600),
    Medicine("VANCOMYCIN", -1.1, 0.2, 1.4, 0, 0, 0, 0.9, 1250, 0.15, 0.9, 0, "habit", "IV", 12, 90),
    Medicine("PIPERACILLIN", -1.2, 0.1, 1.5, 0, 0, 0, 1.1, 4.5, 0.05, 0, 0, "g", "IV", 6, 240),
    Medicine("CEFAZOLIN", -0.7, 0, -0.2, 0.3, 0, 0, 0.6, 2000, 0.20, 0.4, 0, "habit", "IV", 8, 30),
    Medicine("CEFTRIAXONE", -1.3, 0, 0.9, 0, 0.1, 0, 0.5, 1, 0.25, 0, 0, "g", "IV", 24, 30),
    Medicine("FUROSEMIDE", -1.2, 0.2, 0, 1.2, 0.4, 0, 0.9, 40, 0.40, 0, 0, "mg", "either", 12, None),
    Medicine("METOPROLOL", -1.1, 0, 0, 1.3, 0.3, 0, 1.0, 25, 0.35, 0, 0, "mg", "either", 12, None),
    Medicine("ASPIRIN", -1.0, 0, 0, 1.2, 0.5, -0.2, 0.6, 81, 0.10, 0, 0, "mg", "PO", 24, None),
    Medicine("HEPARIN", -0.2, 0.2, 0.1, 0.4, 0.2, 0, 1.2, 5000, 0.10, 0, 0, "units", "SC", 8, None),
    Medicine("INSULIN", -0.8, 0.3, 0.2, 0.3, 0.2, 0, 1.3, 6, 0.45, 0.6, 0, "units", "SC", 6, None),
    Medicine("POTASSIUM", -0.7, 0.4, 0.1, 0.5, 0, 0.2, 0.8, 20, 0.30, 0, 0, "mEq", "either", 12, 120),
    Medicine("PANTOPRAZOLE", -0.5, 0.3, 0.1, 0.1, 0.3, 0, 0.8, 40, 0.05, 0, 0, "mg", "either", 24, None),
    Medicine("SENNA", -1.0, 0, 0, 0, 0.5, 0.2, 0.8, 8.6, 0.20, 0, 0, "mg", "PO", 24, None),
    Medicine("PREDNISONE", -1.1, 0.1, 0, -0.1, -0.1, 0.3, 0.3, 8, 0.30, 0, 0, "mg", "IV", 24, None),
)
_PLACE = {medicine.name: place for place, medicine in enumerate(MEDICINES)}
EITHER = [medicine.name for medicine in MEDICINES if medicine.route == "either"]
HABIT = [medicine.name for medicine in MEDICINES if medicine.unit == "habit"]
_CLINIC = ("ACETAMINOPHEN", "ASPIRIN", "METOPROLOL", "SENNA")


def _chance(x: float) -> float:
    return 1 / (1 + math.exp(-x))


def _poisson(draw: random.Random, mean: float) -> int:
    count, left = 0, math.exp(-mean)
    product = draw.random()
    while product > left:
        count += 1
        product *= draw.random()
    return count


def _written(dose: float) -> str:
    """A dose as it is written: whole from 100 on, one decimal from 10 on, two under it."""
    return f"{dose:.0f}" if dose >= 100 else f"{dose:.1f}" if dose >= 10 else f"{dose:.2f}"


def make(seed: int, patients: int = PATIENTS) -> str:
    """The table at ``seed`` as the text of a CSV file: a patient's stays in order, each stay's rows in the order of time."""
    draw = random.Random(f"orders-{seed}")
    bell = draw.gauss
    held_text = io.StringIO()
    written = csv.writer(held_text, lineterminator="\n")
    written.writerow(HEADER)
    stays = 0
    for who in range(patients):
        age, woman = min(max(round(bell(60, 16)), 18), 88), draw.random() < 0.48
        weight = round(min(max(84 - 13 * woman + bell(0, 14), 40), 170), 1)
        own, refuses, again = bell(0, 0.15), bell(0, 0.9), [bell(0, 1.4) for _ in MEDICINES]
        old = (age - 60) / 16
        patient = [f"P{100000 + who}", "", f"{age}", "Female" if woman else "Male", f"{weight}"]
        for _stay in range(draw.choices((1, 2, 3, 4), (68, 20, 8, 4))[0]):
            stays += 1
            severity = min(max(round(45 + 5 * old + bell(0, 15)), 5), 95)
            ill, dice = (severity - 45) / 16, draw.random()
            unit = "Medical" if dice <= 0.45 - 0.03 * old else "Surgical" if dice <= 0.78 - 0.08 * old else "Cardiac"
            days = max(1, math.ceil(math.exp(bell(1.1 + 0.28 * ill, 0.6))))
            died = draw.random() < _chance(-3.1 + 0.95 * ill + 0.4 * old)
            traits = (0.6 * ill + bell(0, 0.9), bell(0, 1.1), 1.3 * (unit == "Cardiac") - 0.4 + bell(0, 0.7))
            by_vein, grams = bell(0, 1.1), draw.random() < 0.35
            counts: "dict[str, int]" = {}
            first: "dict[str, float]" = {}
            for medicine, taste in zip(MEDICINES, again):
                likely = (medicine.base + traits[0] * medicine.surgery + traits[1] * medicine.infection + traits[2] * medicine.heart
                          + old * medicine.age + woman * medicine.woman + taste)
                if draw.random() < _chance(likely):
                    counts[medicine.name] = 1 + _poisson(draw, medicine.more * math.sqrt(min(days, 9)) / 1.5)
                    # Hours from admission to the first dose: earlier in the sicker.
                    first[medicine.name] = math.exp(bell(math.log(3) - 0.35 * ill, 0.8))
            opioid = min((first[name] for name in ("FENTANYL", "MORPHINE") if name in first), default=None)
            if opioid is not None and "ONDANSETRON" in first and draw.random() < 0.8:
                first["ONDANSETRON"] = opioid + math.exp(bell(math.log(0.6), 0.5))
            if "MIDAZOLAM" in first and "PROPOFOL" in first and draw.random() < 0.8:
                first["MIDAZOLAM"] = max(first["PROPOFOL"] - math.exp(bell(math.log(0.2), 0.4)), 0)
            rows: "list[tuple[float, list[str]]]" = []
            for name, count in counts.items():
                medicine, level = MEDICINES[_PLACE[name]], bell(0, 0.2)
                for turn in range(count):
                    hour = first[name] + turn * medicine.every * math.exp(bell(0, 0.08))
                    if hour > days * 24:
                        continue
                    dose = medicine.dose * math.exp(medicine.by_weight * math.log(weight / 78) + medicine.by_age * (age - 60) / 10 + own + level
                                                    + bell(0, medicine.spread))
                    measure = medicine.unit
                    if measure == "habit":
                        measure = "g" if grams != (draw.random() < 0.06) else "mg"
                        dose = dose / 1000 if measure == "g" else dose
                    route = medicine.route
                    if route == "either":
                        route = "IV" if draw.random() < _chance(-0.2 + 0.9 * ill + by_vein) else "PO"
                    status = ("Refused" if draw.random() < _chance(-2.9 + refuses - 0.5 * ill + 0.8 * (age < 45)) else
                              "Held" if draw.random() < 0.04 else "Given")
                    minutes = "" if medicine.lasts is None else f"{medicine.lasts * math.exp(bell(0.35 * died, 0.4)):.0f}"
                    rows.append((hour, [unit, f"{severity}", f"{days}", "Yes" if died else "No", name, _written(dose), measure, route, status,
                                        f"{hour:.2f}", minutes]))
            patient[1] = f"S{500000 + stays}"
            written.writerows([*patient, *cells] for _hour, cells in sorted(rows, key=lambda row: row[0]))
        if draw.random() < 0.06:
            patient[1] = ""
            for _visit in range(draw.randint(1, 3)):
                medicine = MEDICINES[_PLACE[draw.choice(_CLINIC)]]
                dose = medicine.dose * math.exp(own + bell(0, 0.1))
                written.writerow([*patient, "Clinic", "", "", "", medicine.name, _written(dose), "mg", "PO", "Given", "", ""])
    return held_text.getvalue()


# What the person who holds the table knows of its columns (`twin_routes.truthful`).
KNOWS = {PERSON: "identifier", STAY: "record", "AGE": "measurement", "WEIGHT": "measurement", "SEVERITY": "measurement",
         "NIGHTS": "measurement", ITEM: "keep", "DOSE": "measurement", "START_HOUR": "measurement", "MINUTES": "measurement"}


# -- the 79 questions ----------------------------------------------------------------------


def read(text: str) -> pd.DataFrame:
    return pd.read_csv(io.StringIO(text), dtype=str, keep_default_na=False)


def _slope(x: "pd.Series | np.ndarray", y: "pd.Series | np.ndarray") -> float:
    """The slope of a straight line of y on x."""
    a, b = np.asarray(x, float), np.asarray(y, float)
    both = np.isfinite(a) & np.isfinite(b)
    a, b = a[both], b[both]
    if len(a) < 30 or a.std() < 1e-9:
        return math.nan
    a = a - a.mean()
    return float(a @ (b - b.mean()) / (a @ a))


def _odds(one: "pd.Series | np.ndarray", other: "pd.Series | np.ndarray") -> float:
    """The log odds ratio of two yes/no columns, half a count added to each cell."""
    a, b = np.asarray(one, bool), np.asarray(other, bool)
    yes, no = (a & b).sum() + 0.5, (~a & ~b).sum() + 0.5
    return float(np.log(yes * no / (((a & ~b).sum() + 0.5) * ((~a & b).sum() + 0.5))))


def _alike(group: pd.Series, value: pd.Series) -> float:
    """How alike two rows of one group are, as a share of the variance."""
    both = pd.DataFrame({"g": group, "y": np.asarray(value, float)}).dropna()
    away = both.y - both.y.mean()
    sums = away.groupby(both.g).agg(["sum", "size"])
    pairs = (sums["size"] * (sums["size"] - 1)).sum()
    squares = (away**2).groupby(both.g).sum()
    return float((sums["sum"] ** 2 - squares).sum() / pairs / away.var()) if pairs else math.nan


def _beside_its_medicine(rows: pd.DataFrame, values: pd.Series) -> pd.Series:
    return values - values.groupby(rows[ITEM]).transform("mean")


def answers(table: pd.DataFrame) -> "dict[str, float]":
    """The answer to every question, by its name (`FAMILY: what`); nan where the table cannot answer it."""
    d = table.copy()
    for column in ("AGE", "WEIGHT", "SEVERITY", "NIGHTS", "DOSE", "START_HOUR", "MINUTES"):
        d[column] = pd.to_numeric(d[column], errors="coerce")
    d["log_dose"] = np.log(np.maximum(np.where(d[ITEM].isin(HABIT) & (d.DOSE_UNIT == "g"), d.DOSE * 1000, d.DOSE), 1e-3))
    d["heavy"], d["old"], d["ill"] = np.log(np.maximum(d.WEIGHT, 1) / 78), (d.AGE - 60) / 10, (d.SEVERITY - 45) / 16
    of = dict(tuple(d.groupby(ITEM)))
    none = d.iloc[:0]
    said: "dict[str, float]" = {}
    for name in ("FENTANYL", "MORPHINE", "PROPOFOL", "VANCOMYCIN", "CEFAZOLIN", "INSULIN", "HEPARIN", "PIPERACILLIN", "FUROSEMIDE", "METOPROLOL",
                 "ACETAMINOPHEN"):
        said[f"dose: {name} by weight"] = _slope(of.get(name, none).heavy, of.get(name, none).log_dose)
    for name in ("PROPOFOL", "MIDAZOLAM", "MORPHINE", "FENTANYL", "HEPARIN", "FUROSEMIDE"):
        said[f"dose: {name} by age"] = _slope(of.get(name, none).old, of.get(name, none).log_dose)
    s = d[d[STAY] != ""]
    either = s[s[ITEM].isin(EITHER)]
    by_vein = _beside_its_medicine(either, either.ROUTE.eq("IV").astype(float))
    said["how: by vein by severity"] = _slope(either.ill, by_vein)
    for name in ("ACETAMINOPHEN", "FUROSEMIDE", "POTASSIUM"):
        said[f"how: {name} by vein by severity"] = _slope(of.get(name, none).ill, of.get(name, none).ROUTE.eq("IV"))
    said["how: refused by severity"] = _slope(s.ill, s.STATUS.eq("Refused"))
    said["how: refused under 45 years"] = _slope(s.AGE < 45, s.STATUS.eq("Refused"))
    for name in ("NOREPINEPHRINE", "VANCOMYCIN"):
        said[f"how: {name} minutes by death"] = _slope(of.get(name, none).DIED.eq("Yes"), np.log(np.maximum(of.get(name, none).MINUTES, 1)))
    # Each stay once.
    f = s.groupby(STAY).agg(person=(PERSON, "first"), ill=("ill", "first"), old=("old", "first"), days=("NIGHTS", "first"), unit=("UNIT", "first"),
                            died=("DIED", "first"), gender=("GENDER", "first"), rows=(ITEM, "size"), kinds=(ITEM, "nunique"),
                            first=("START_HOUR", "min"), last=("START_HOUR", "max"))
    names = [medicine.name for medicine in MEDICINES]
    held = pd.crosstab(s[STAY], s[ITEM]).reindex(index=f.index, columns=names, fill_value=0) > 0
    for name, by in (("PROPOFOL", "severity"), ("NOREPINEPHRINE", "severity"), ("FENTANYL", "severity"), ("HEPARIN", "severity"), ("ASPIRIN", "age"),
                     ("SENNA", "age"), ("FUROSEMIDE", "age"), ("CEFTRIAXONE", "severity")):
        said[f"which: {name} by {by}"] = _slope(f.ill if by == "severity" else f.old, held[name])
    for name in ("METOPROLOL", "ASPIRIN", "CEFTRIAXONE"):
        said[f"which: {name} in the cardiac unit"] = _odds(f.unit == "Cardiac", held[name])
    said["which: ONDANSETRON in women"] = _odds(f.gender == "Female", held["ONDANSETRON"])
    for one, other in (("PROPOFOL", "FENTANYL"), ("PROPOFOL", "MIDAZOLAM"), ("PROPOFOL", "NOREPINEPHRINE"), ("VANCOMYCIN", "PIPERACILLIN"),
                       ("METOPROLOL", "ASPIRIN"), ("FUROSEMIDE", "POTASSIUM"), ("FUROSEMIDE", "METOPROLOL"), ("CEFTRIAXONE", "ASPIRIN"),
                       ("PREDNISONE", "HEPARIN"), ("CEFAZOLIN", "VANCOMYCIN")):
        said[f"together: {one} and {other}"] = _odds(held[one], held[other])
    said["stay: rows by severity"] = _slope(f.ill, np.log(f.rows))
    said["stay: rows by days of stay"] = _slope(np.log(f.days), np.log(f.rows))
    said["stay: medicines a stay"] = float(f.kinds.mean())
    said["stay: rows a stay, 90 in 100"] = float(f.rows.quantile(0.9))
    said["stay: death by medicines given"] = _slope(f.kinds, f.died.eq("Yes"))
    said["stay: death by severity"] = _slope(f.ill, f.died.eq("Yes"))
    said["stay: hours covered by severity"] = _slope(f.ill, np.log1p(f["last"] - f["first"]))
    said["stay: last row over days of stay"] = float((f["last"] / (24 * f.days)).median())
    d["beside"] = _beside_its_medicine(d, d.log_dose)
    in_a_stay = d[d[STAY] != ""]
    said["alike: dose, one patient"] = _alike(d[PERSON], d.beside)
    said["alike: dose, one medicine in one stay"] = _alike(in_a_stay[STAY] + in_a_stay[ITEM], in_a_stay.beside)
    said["alike: refused, one patient"] = _alike(d[PERSON], d.STATUS.eq("Refused"))
    habit = s[s[ITEM].isin(HABIT)]
    said["alike: unit of dose, one stay"] = _alike(habit[STAY], habit.DOSE_UNIT.eq("g"))
    said["alike: by vein, one stay"] = _alike(either[STAY], by_vein)
    start = s.pivot_table(index=STAY, columns=ITEM, values="START_HOUR", aggfunc="min").reindex(index=f.index, columns=names)
    after = (start["ONDANSETRON"] - start[["FENTANYL", "MORPHINE"]].min(axis=1)).dropna()
    said["time: hours from opioid to antiemetic"] = float(after[after > 0].median())
    said["time: antiemetic after the opioid"] = float((after > 0).mean()) if len(after) else math.nan
    before = (start["PROPOFOL"] - start["MIDAZOLAM"]).dropna()
    said["time: midazolam before propofol"] = float((before > 0).mean()) if len(before) else math.nan
    for name in ("PIPERACILLIN", "VANCOMYCIN", "FENTANYL", "HEPARIN"):
        said[f"time: first {name} by severity"] = _slope(f.ill, np.log(np.maximum(start[name], 0.02)))
    apart = s.sort_values("START_HOUR", kind="stable").groupby([STAY, ITEM]).START_HOUR.diff()
    for name in ("PIPERACILLIN", "FENTANYL", "ASPIRIN", "VANCOMYCIN"):
        between = apart[s[ITEM] == name].dropna()
        said[f"time: hours between two {name}"] = float(between.median()) if len(between) > 20 else math.nan
    said["time: start by severity, all rows"] = _slope(s.ill, np.log(np.maximum(s.START_HOUR, 0.02)))
    # The patient's next stay, in the order the stays stand in the file.
    order = f.assign(at=pd.Series(np.arange(len(s)), index=s[STAY].to_numpy()).groupby(level=0).min()).sort_values("at")
    turn = order.groupby("person").cumcount().to_numpy()
    here, there = (pd.Series(order.index[turn == place], index=order.person[turn == place].to_numpy()) for place in (0, 1))
    both = here.index.intersection(there.index)
    for name in ("ACETAMINOPHEN", "HEPARIN", "FENTANYL", "INSULIN", "PANTOPRAZOLE"):
        said[f"next: {name} again"] = _odds(held[name].loc[here[both]].to_numpy(), held[name].loc[there[both]].to_numpy()) if len(both) > 50 else math.nan
    said["next: severity again"] = (float(pd.Series(f.ill.loc[here[both]].to_numpy()).corr(pd.Series(f.ill.loc[there[both]].to_numpy())))
                                    if len(both) > 50 else math.nan)
    said["next: stays a patient"] = float(f.groupby("person").size().mean())
    return said


def standard(tables: int = 40, first_seed: int = 1000) -> "dict[str, tuple[float, float]]":
    """The truth of every question: its mean and its spread over fresh tables (what `STANDARD` holds; two minutes)."""
    found = [answers(read(make(first_seed + place))) for place in range(tables)]
    return {name: (float(np.nanmean([one[name] for one in found])), float(np.nanstd([one[name] for one in found], ddof=1))) for name in found[0]}


# The truth: `standard()` as it stood on 2026-12-24, rounded to four figures (a test computes six tables again).
STANDARD: "dict[str, tuple[float, float]]" = {
    "dose: FENTANYL by weight": (0.8038, 0.05773),
    "dose: MORPHINE by weight": (0.4953, 0.05079),
    "dose: PROPOFOL by weight": (0.8928, 0.08732),
    "dose: VANCOMYCIN by weight": (0.8907, 0.04517),
    "dose: CEFAZOLIN by weight": (0.3974, 0.05062),
    "dose: INSULIN by weight": (0.6052, 0.05649),
    "dose: HEPARIN by weight": (-0.006104, 0.04076),
    "dose: PIPERACILLIN by weight": (0.008386, 0.04595),
    "dose: FUROSEMIDE by weight": (0.02026, 0.06161),
    "dose: METOPROLOL by weight": (-0.001415, 0.05175),
    "dose: ACETAMINOPHEN by weight": (-0.01173, 0.03185),
    "dose: PROPOFOL by age": (-0.2004, 0.008648),
    "dose: MIDAZOLAM by age": (-0.2494, 0.01011),
    "dose: MORPHINE by age": (-0.1516, 0.006829),
    "dose: FENTANYL by age": (-0.1019, 0.007133),
    "dose: HEPARIN by age": (-0.0004536, 0.004742),
    "dose: FUROSEMIDE by age": (-0.0006872, 0.00794),
    "how: by vein by severity": (0.1623, 0.005069),
    "how: ACETAMINOPHEN by vein by severity": (0.1624, 0.008044),
    "how: FUROSEMIDE by vein by severity": (0.1657, 0.009226),
    "how: POTASSIUM by vein by severity": (0.1623, 0.007762),
    "how: refused by severity": (-0.03914, 0.002913),
    "how: refused under 45 years": (0.09282, 0.01003),
    "how: NOREPINEPHRINE minutes by death": (0.3452, 0.03684),
    "how: VANCOMYCIN minutes by death": (0.3444, 0.04187),
    "which: PROPOFOL by severity": (0.1251, 0.007694),
    "which: NOREPINEPHRINE by severity": (0.0778, 0.008796),
    "which: FENTANYL by severity": (0.1028, 0.008124),
    "which: HEPARIN by severity": (0.03558, 0.01031),
    "which: ASPIRIN by age": (0.05436, 0.005368),
    "which: SENNA by age": (0.04901, 0.006301),
    "which: FUROSEMIDE by age": (0.04897, 0.00611),
    "which: CEFTRIAXONE by severity": (0.003131, 0.008332),
    "which: METOPROLOL in the cardiac unit": (1.216, 0.08257),
    "which: ASPIRIN in the cardiac unit": (1.2, 0.07471),
    "which: CEFTRIAXONE in the cardiac unit": (0.06078, 0.0988),
    "which: ONDANSETRON in women": (0.5049, 0.08444),
    "together: PROPOFOL and FENTANYL": (0.8042, 0.0945),
    "together: PROPOFOL and MIDAZOLAM": (0.7246, 0.08589),
    "together: PROPOFOL and NOREPINEPHRINE": (0.7115, 0.08599),
    "together: VANCOMYCIN and PIPERACILLIN": (0.9226, 0.0848),
    "together: METOPROLOL and ASPIRIN": (0.6607, 0.07386),
    "together: FUROSEMIDE and POTASSIUM": (0.2927, 0.06714),
    "together: FUROSEMIDE and METOPROLOL": (0.6388, 0.08135),
    "together: CEFTRIAXONE and ASPIRIN": (0.03914, 0.09011),
    "together: PREDNISONE and HEPARIN": (-0.02076, 0.07374),
    "together: CEFAZOLIN and VANCOMYCIN": (-0.1406, 0.07884),
    "stay: rows by severity": (0.1753, 0.008773),
    "stay: rows by days of stay": (0.3477, 0.01544),
    "stay: medicines a stay": (7.543, 0.05237),
    "stay: rows a stay, 90 in 100": (25.91, 0.3028),
    "stay: death by medicines given": (0.007385, 0.001967),
    "stay: death by severity": (0.06067, 0.005879),
    "stay: hours covered by severity": (0.096, 0.01058),
    "stay: last row over days of stay": (0.4026, 0.005218),
    "alike: dose, one patient": (0.1999, 0.01208),
    "alike: dose, one medicine in one stay": (0.558, 0.01147),
    "alike: refused, one patient": (0.08248, 0.009287),
    "alike: unit of dose, one stay": (0.7621, 0.01877),
    "alike: by vein, one stay": (0.2718, 0.009978),
    "time: hours from opioid to antiemetic": (0.6284, 0.01434),
    "time: antiemetic after the opioid": (0.9108, 0.009018),
    "time: midazolam before propofol": (0.9013, 0.01448),
    "time: first PIPERACILLIN by severity": (-0.3473, 0.02423),
    "time: first VANCOMYCIN by severity": (-0.343, 0.0255),
    "time: first FENTANYL by severity": (-0.341, 0.02418),
    "time: first HEPARIN by severity": (-0.3424, 0.02692),
    "time: hours between two PIPERACILLIN": (6.001, 0.01873),
    "time: hours between two FENTANYL": (2.0, 0.005991),
    "time: hours between two ASPIRIN": (23.96, 0.09446),
    "time: hours between two VANCOMYCIN": (11.99, 0.04081),
    "time: start by severity, all rows": (-0.1473, 0.006599),
    "next: ACETAMINOPHEN again": (1.129, 0.1748),
    "next: HEPARIN again": (1.052, 0.1471),
    "next: FENTANYL again": (0.828, 0.1616),
    "next: INSULIN again": (1.105, 0.1392),
    "next: PANTOPRAZOLE again": (1.107, 0.1723),
    "next: severity again": (0.09789, 0.04221),
    "next: stays a patient": (1.48, 0.01661),
}
REACH = 3 * 1.41


def distances(said: "dict[str, float]") -> "dict[str, float]":
    """How many spreads each answer lies from the truth; infinite where the table cannot answer."""
    return {name: abs(said[name] - truth) / spread if np.isfinite(said.get(name, math.nan)) else math.inf
            for name, (truth, spread) in STANDARD.items()}


def within_reach(tables: "list[dict[str, float]]") -> "dict[str, list[int]]":
    """By family, the questions whose middle distance over these tables' answers is within `REACH`, and all of them."""
    found: "dict[str, list[int]]" = {}
    each = [distances(said) for said in tables]
    for name in STANDARD:
        family = found.setdefault(name.split(":")[0], [0, 0])
        family[0] += float(np.median([one[name] for one in each])) <= REACH
        family[1] += 1
    return found


# -- what the rows of one patient and one stay share ----------------------------------------


def blank_as_the_medicine_says(table: pd.DataFrame, column: str = "MINUTES") -> "tuple[float, float]":
    """The share of "blank or filled" that the medicine accounts for, and the rows in 1,000 that stand the other way.

    In the real table a length is written for what is run over time and for
    nothing else, so the medicine accounts for all of it. The rows the other way:
    filled for a medicine never run over time, blank for one that is.
    """
    filled = (table[column] != "").astype(float)
    whole = float(filled.var(ddof=0))
    runs = table[ITEM].isin([medicine.name for medicine in MEDICINES if medicine.lasts is not None])
    explained = float(filled.groupby(table[ITEM]).transform("mean").var(ddof=0)) / whole if whole else 0.0
    return explained, 1000 * float(((filled > 0) != runs).mean())


def one_value(table: pd.DataFrame) -> "dict[str, float]":
    """For each fact of the patient, the share of the patients of two rows or more in whom it is one value; the stay's facts likewise."""
    found: "dict[str, float]" = {}
    in_a_stay = table[table[STAY] != ""]
    for rows, key, facts in ((in_a_stay, PERSON, PERSON_FACTS), (in_a_stay, STAY, STAY_FACTS)):
        for fact in facts:
            values = rows.groupby(key)[fact].agg(["size", "nunique"])
            values = values[values["size"] > 1]
            found[fact] = float((values["nunique"] == 1).mean()) if len(values) else 0.0
    return found


def _content(table: pd.DataFrame) -> pd.DataFrame:
    """What is given in a row, as numbers beside the mean of its medicine: dose, by vein, refused, in grams, how long."""
    d = pd.DataFrame({"item": table[ITEM], "person": table[PERSON], "stay": table[STAY]})
    dose = pd.to_numeric(table.DOSE, errors="coerce")
    dose = dose.where(~(table[ITEM].isin(HABIT) & (table.DOSE_UNIT == "g")), dose * 1000)
    d["dose"] = np.log(np.maximum(dose, 1e-3))
    d["by vein"] = table.ROUTE.eq("IV").astype(float).where(table[ITEM].isin(EITHER))
    d["refused"] = table.STATUS.eq("Refused").astype(float)
    d["in grams"] = table.DOSE_UNIT.eq("g").astype(float).where(table[ITEM].isin(HABIT))
    d["how long"] = np.log(np.maximum(pd.to_numeric(table.MINUTES, errors="coerce"), 1))
    for column in CONTENT:
        d[column] = d[column] - d.groupby("item")[column].transform("mean")
    return d


CONTENT = ("dose", "by vein", "refused", "in grams", "how long")


def beside_the_facts(table: pd.DataFrame) -> "dict[str, float]":
    """Each medicine's dose, way and refusals beside the patient's age and weight and the stay's severity, as correlations of ranks."""
    d = _content(table)
    for fact in ("AGE", "WEIGHT", "SEVERITY"):
        d[fact] = pd.to_numeric(table[fact], errors="coerce")
    found: "dict[str, float]" = {}
    for medicine in MEDICINES:
        rows = d[d["item"] == medicine.name]
        asked = [("dose", fact) for fact in ("AGE", "WEIGHT", "SEVERITY")] + [("refused", "AGE"), ("refused", "SEVERITY")]
        for what, fact in asked + ([("by vein", "SEVERITY")] if medicine.route == "either" else []):
            both = rows[[what, fact]].dropna().rank()
            still = len(both) < 30 or both[what].std() == 0 or both[fact].std() == 0
            found[f"{medicine.name}: {what} by {fact}"] = 0.0 if still else float(both[what].corr(both[fact]))
    return found


def _inside(value: pd.Series, group: pd.Series) -> float:
    """How alike two rows of one group are, every group counted once: 1 less the mean variance inside a group over the whole variance."""
    here = value.notna()
    spreads = value[here].groupby(group[here]).var()
    whole = float(value.var())
    return 1 - float(spreads.mean()) / whole if spreads.notna().any() and whole > 0 else 0.0


def _across(value: pd.Series, person: pd.Series, stay: pd.Series) -> float:
    """How alike two rows of one patient from two DIFFERENT stays are, every patient counted once."""
    here = value.notna()
    away = value[here] - value[here].mean()
    means = away.groupby([person[here], stay[here]]).mean()
    sums, squares, stays = means.groupby(level=0).sum(), (means**2).groupby(level=0).sum(), means.groupby(level=0).size()
    more = stays >= 2
    pairs = (sums[more] ** 2 - squares[more]) / (stays[more] * (stays[more] - 1))
    return float(pairs.mean() / away.var()) if more.any() and away.var() > 0 else 0.0


def likeness(table: pd.DataFrame) -> "dict[str, float]":
    """How alike the rows of one stay, one patient, one medicine in a stay and two stays of a patient are, in each thing given."""
    d = _content(table[table[STAY] != ""])
    found: "dict[str, float]" = {}
    for what in CONTENT:
        found[f"{what}: one stay"] = _inside(d[what], d["stay"])
        found[f"{what}: one patient"] = _inside(d[what], d["person"])
        found[f"{what}: one medicine in a stay"] = _inside(d[what], d["stay"] + "|" + d["item"])
        found[f"{what}: two stays of a patient"] = _across(d[what], d["person"], d["stay"])
    return found


def level_at_the_next_stay(table: pd.DataFrame) -> float:
    """The first dose of a medicine at one stay beside the first at the patient's next: correlation of ranks, medicines weighted by pairs."""
    d = _content(table)
    d["hour"], d["row"] = pd.to_numeric(table.START_HOUR, errors="coerce"), np.arange(len(table))
    d = d[(d["stay"] != "") & d["dose"].notna()]
    d["turn"] = d.groupby("stay")["row"].transform("min")
    first = d.sort_values(["turn", "hour"], kind="stable").groupby(["item", "person", "stay"], sort=False).agg(
        dose=("dose", "first"), turn=("turn", "first")).reset_index().sort_values(["item", "person", "turn"], kind="stable")
    first["next"] = first.groupby(["item", "person"])["dose"].shift(-1)
    pairs = first.dropna(subset=["next"])
    held = [(len(one), float(one["dose"].rank().corr(one["next"].rank()))) for _item, one in pairs.groupby("item") if len(one) >= 30]
    held = [(count, found) for count, found in held if np.isfinite(found)]
    return sum(count * found for count, found in held) / sum(count for count, _found in held) if held else 0.0


def apart(one: "dict[str, float]", other: "dict[str, float]") -> float:
    """The mean distance between two tables' measures of the same names."""
    return float(np.mean([abs(one[name] - other[name]) for name in one]))


def shuffled(table: pd.DataFrame, seed: int) -> pd.DataFrame:
    """The table with every column shuffled on its own: the same values, no relation between them."""
    draw = random.Random(f"orders shuffled-{seed}")
    columns: "dict[str, list[str]]" = {}
    for column in table.columns:
        cells = list(table[column])
        draw.shuffle(cells)
        columns[column] = cells
    return pd.DataFrame(columns)
