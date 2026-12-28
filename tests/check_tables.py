"""Invented tables for the five checks, with the person's answers bound to them (lane CHECK, plans P4-D680 to P4-D688).

Four kinds of health table, each drawn from its seed here: medicines given,
vital signs written one a row, the diagnoses of a stay (a code and its name)
and laboratory results beside their catalogue entry; and one row a person,
operations. A second draw from another seed is a PERFECT TWIN: the same
population, other people. `published` draws a table of codes from the real
table's own list, as a twin made from a description does: every code beside
its own name, no code the list has not.

`answered` writes the questions file `synthtwin twin` leaves in its folder:
the answers, and the sentence binding them to one file's size and
fingerprint. The people's names are common given names of the product's own
list beside invented family names; no name of a thing here holds one
(`test_check_passes_good_twins` asks that). Every table is below the floor
and read with the checks' internal switch off.
"""

from __future__ import annotations

import csv
import json
import pathlib
import random
import typing

from synthtwin import cli, given_names, reading, twin_checks

Rows = typing.List[typing.List[str]]

_FAMILY_HEADS = ("Bran", "Dun", "Oak", "Vel", "Torv", "Wend", "Lind", "Mor", "Quil", "Harg")
_FAMILY_TAILS = ("mark", "row", "hart", "din", "sen", "by", "wick", "low", "gate", "stead")
FAMILY = [head + tail for head in _FAMILY_HEADS for tail in _FAMILY_TAILS]
GIVEN = [name.capitalize() for name in sorted(given_names.GIVEN_NAMES)[5::37]]

_FIRST = ("Lactated", "Sodium", "Potassium", "Calcium", "Magnesium", "Folic", "Acetic", "Ferrous", "Zinc", "Lithium",
          "Ascorbic", "Boric", "Barium", "Aluminium", "Ammonium")
_SECOND = ("Ringers", "Chloride", "Gluconate", "Acid", "Sulfate", "Phosphate", "Acetate", "Citrate", "Carbonate",
           "Lactate", "Oxide", "Nitrate")
MEDICINES = [f"{first} {second}" for second in _SECOND for first in _FIRST]
ROUTES = ["Intravenous Push", "Intravenous Drip", "Oral Tablet", "Nasal Spray", "Skin Patch", "Eye Drops",
          "Ear Drops", "Under Tongue", "Feeding Tube", "Inhaled Mist", "Central Line", "oral"]
SIGNS = ["Heart Rate", "Blood Pressure", "Body Temperature", "Oxygen Saturation", "Breathing Rate", "Pain Score"]
_SIGN_LEVELS = (78, 121, 37, 96, 17, 3)
_PLACES = ("Radial", "Femoral", "Lumbar", "Cardiac", "Renal", "Hepatic", "Gastric", "Tibial", "Carotid", "Orbital",
           "Pelvic", "Thoracic", "Nasal", "Aortic", "Biliary", "Splenic", "Spinal", "Dental", "Ulnar", "Facial")
_FAULTS = ("Fracture", "Stenosis", "Abscess", "Neoplasm", "Infection", "Rupture", "Occlusion", "Hernia", "Ulcer",
           "Fistula", "Atrophy", "Necrosis", "Oedema", "Embolism", "Calculus", "Dysplasia", "Haematoma", "Fibrosis",
           "Agenesis", "Contusion")
# ...2,400 codes, each with its own name: one name in six two capitalised words alone, the others with their type.
DIAGNOSES = [(f"{101 + at // 3}.{at % 3 + 3 * (at % 2)}", f"{_PLACES[at % 20]} {_FAULTS[(at // 20 + at) % 20]}"
              + (f", type {at // 400}" if at >= 400 else "")) for at in range(2400)]
OPERATIONS = [f"{place} {what}" for what in ("Repair", "Resection", "Bypass", "Drainage", "Biopsy", "Graft", "Closure")
              for place in _PLACES]

MEDICINES_HEAD = ["patient_no", "medicine_id", "medicine", "route", "amount", "given_at"]
SIGNS_HEAD = ["patient_no", "sign", "reading", "taken_at"]
DIAGNOSES_HEAD = ["patient_no", "stay_id", "dx_code", "dx_name"]
LABS_HEAD = ["patient_no", "test_code", "test_name", "unit", "normal_range", "flag", "result", "taken_at"]
OPERATIONS_HEAD = ["patient_no", "operation", "age", "gender", "ward", "minutes", "operated_on"]
NAMED_HEAD = OPERATIONS_HEAD + ["patient_name", "chart_no", "clinic", "remark"]
DEATH_HEAD = ["patient_no", "pulse", "seen_at", "died_on"]
LINES_HEAD = ["patient_no", "line", "depth", "seen_at"]
LINES = ["Central line", "Arterial line", "Chest drain", "Urine catheter", "Feeding tube", "Wound drain"]
FACTS_HEAD = ["age", "gender", "ward", "insurer", "language"]
TAILS_HEAD = ["age", "gender", "ward", "insurer"]
FEEDING_HEAD = ["age_months", "feeding", "gender"]
TWO_LISTS_HEAD = ["patient_no", "stay_no", "medicine", "diagnosis", "pulse", "breaths", "line"]

ANSWERS = {
    "medicines": {"medicine_id": "code", "medicine": "no", "route": "no", "amount": "measurement"},
    "signs": {"reading": "keyed"},
    "diagnoses": {"stay_id": "identifier", "dx_code": "code", "dx_name": "no"},
    "labs": {"test_code": "code", "test_name": "no"},
    "operations": {"operation": "no"},
    "lines": {"line": "no"},
    "two_lists": {"stay_no": "identifier", "medicine": "code", "diagnosis": "code"},
}
NAMED_ANSWERS = {**ANSWERS["operations"], "chart_no": "identifier", "clinic": "no", "remark": "no"}


def tailed(count: int, power: float = 0.9) -> "list[float]":
    """Weights of a list a few of whose entries are common and most rare."""
    return [1.0 / (at + 1) ** power for at in range(count)]


def stamp(rng: random.Random, seconds: bool = False) -> str:
    """A day of three invented years at a minute (or a second) of the day."""
    day = rng.randrange(3 * 336)
    clock = rng.randrange(86400)
    said = f"{2031 + day // 336}-{day % 336 // 28 + 1:02d}-{day % 28 + 1:02d} {clock // 3600:02d}:{clock // 60 % 60:02d}"
    return said + (f":{clock % 60:02d}" if seconds else "")


def day(rng: random.Random, days: int) -> str:
    """One of so many days, 28 to a month and 336 to a year."""
    at = rng.randrange(days)
    return f"{2031 + at // 336}-{at % 336 // 28 + 1:02d}-{at % 28 + 1:02d}"


def person_name(rng: random.Random, listed: float = 1.0) -> "tuple[str, str]":
    """A given name and a family name; one not on the product's list in ``1 - listed`` of the draws."""
    given = rng.choice(GIVEN) if rng.random() < listed else rng.choice(FAMILY)
    return given, rng.choice(FAMILY)


def medicines(seed: int, prefix: str, people: int = 420) -> Rows:
    rng = random.Random(seed)
    weights = tailed(len(MEDICINES))
    routes = tailed(len(ROUTES), 0.6)
    rows: Rows = []
    for person in range(people):
        for _ in range(rng.randint(5, 9)):
            at = rng.choices(range(len(MEDICINES)), weights)[0]
            rows += [[f"{prefix}{person:05d}", f"{2003 + 37 * at}", MEDICINES[at], rng.choices(ROUTES, routes)[0],
                      f"{rng.lognormvariate(1.5, 0.6):.1f}", stamp(rng)]]
    return rows


def makers(seed: int, prefix: str) -> Rows:
    """Medicines whose number has three names, two of them with a fraction in it, and whose every name has its one number."""
    rng = random.Random(seed + 70)
    forms = ("{}", "{} 5%-1/2 strength", "1/2-inch {}")
    return [row[:2] + [forms[rng.choices(range(3), (6, 3, 1))[0]].format(row[2])] + row[3:] for row in medicines(seed, prefix)]


def without_lone_names(twin: Rows, real: Rows) -> Rows:
    """A twin of `makers` without the names that one real patient alone holds, as a twin leaves them out that holds a lone patient's texts back."""
    people: "dict[str, set[str]]" = {}
    for row in real:
        people.setdefault(row[2], set()).add(row[0])
    return [row for row in twin if row[2] not in people or len(people[row[2]]) > 1]


def signs(seed: int, prefix: str, people: int = 420) -> Rows:
    rng = random.Random(seed)
    rows: Rows = []
    for person in range(people):
        for _ in range(rng.randint(5, 9)):
            at = rng.randrange(len(SIGNS))
            rows += [[f"{prefix}{person:05d}", SIGNS[at], f"{_SIGN_LEVELS[at] * rng.gauss(1, 0.12):.1f}", stamp(rng)]]
    return rows


def diagnoses(seed: int, prefix: str, people: int = 600, stay_prefix: str = "7") -> Rows:
    """One to three stays a patient, two to nine different diagnoses a stay: a code and its name."""
    rng = random.Random(seed)
    weights = tailed(len(DIAGNOSES), 0.7)
    rows: Rows = []
    stay = 0
    for person in range(people):
        for _ in range(rng.randint(1, 3)):
            stay += 1
            for at in sorted(set(rng.choices(range(len(DIAGNOSES)), weights, k=rng.randint(2, 9)))):
                rows += [[f"{prefix}{person:05d}", f"{stay_prefix}{stay * 7:05d}", *DIAGNOSES[at]]]
    return rows


def two_lists(seed: int, prefix: str, people: int = 420) -> Rows:
    """A stay's rows, each a medicine of 250, a diagnosis of 80, a pulse and a breathing rate, drawn apart, and which row of the stay it is: four columns that hold a patient's history, of which the medicines have the most different values."""
    rng = random.Random(seed)
    first, second = tailed(250, 0.6), tailed(80, 0.6)
    rows: Rows = []
    stay = 0
    for person in range(people):
        for _ in range(rng.randint(1, 2)):
            stay += 1
            for at in range(rng.randint(8, 14)):
                rows += [[f"{prefix}{person:05d}", f"{prefix}{stay * 7:05d}", f"{rng.choices(range(250), first)[0] + 4011}",
                          f"d-{rng.choices(range(80), second)[0] + 11}", f"{rng.gauss(80, 14):.0f}", f"{rng.gauss(16, 4):.1f}",
                          str(at + 1)]]
    return rows


def usual_sets(seed: int, prefix: str, people: int = 900) -> Rows:
    """One stay a patient. Three patients in ten come for one of twenty operations and hold its eight usual diagnoses, each left out one time in four, half of them one more of their own; the others hold two to twelve of their own."""
    rng = random.Random(seed)
    weights = tailed(len(DIAGNOSES), 0.7)
    usual = [random.Random(900 + at).sample(range(len(DIAGNOSES)), 8) for at in range(20)]
    rows: Rows = []
    for person in range(people):
        if rng.random() < 0.3:
            held = {at for at in rng.choice(usual) if rng.random() >= 0.25}
            held |= set(rng.choices(range(len(DIAGNOSES)), weights, k=rng.randint(0, 1)))
        else:
            held = set(rng.choices(range(len(DIAGNOSES)), weights, k=rng.randint(2, 12)))
        rows += [[f"{prefix}{person:05d}", f"{prefix}{person * 7:05d}", *DIAGNOSES[at]] for at in sorted(held)]
    return rows


def published(real: Rows, seed: int, prefix: str, stay_prefix: str = "8") -> Rows:
    """A twin of the diagnoses made from the real table's own list of codes: every row's code and its name drawn from it, at the real shares, under made-up patients and stays."""
    rng = random.Random(seed)
    pairs = [row[2:] for row in real]
    return [[f"{prefix}{row[0][1:]}", f"{stay_prefix}{row[1][1:]}", *rng.choice(pairs)] for row in real]


def labs(seed: int, prefix: str, people: int = 420, as_a_twin: bool = False) -> Rows:
    """Laboratory rows: thirty tests, each with its code, name, unit and normal range. A flag goes with its test but for one row in 150; ``as_a_twin`` draws the flag beside every test alike, as a twin that keeps each column and not the pair does."""
    rng = random.Random(seed)
    flags = ("", "H", "L", "HH", "A", "AA")
    rows: Rows = []
    for person in range(people):
        for _ in range(rng.randint(5, 9)):
            at = rng.choices(range(30), tailed(30, 0.5))[0]
            own = flags[4:] if at % 5 == 4 else flags[:4]
            mixed = as_a_twin or rng.random() < 1 / 150
            flag = rng.choices(flags, (70, 10, 10, 3, 5, 2))[0] if mixed else rng.choice(own)
            rows += [[f"{prefix}{person:05d}", f"{4100 + 13 * at}", f"{_PLACES[at % 20]} {_SECOND[at % 12]}",
                      ("mg/dl", "mmol/l", "u/l", "g/l")[at % 4], f"{at + 1}.0-{at + 9}.5", flag,
                      f"{(at + 5) * rng.gauss(1, 0.2):.1f}", stamp(rng)]]
    return rows


def operations(seed: int, prefix: str, people: int = 2600) -> Rows:
    """One operation a patient: its name, the patient's age, gender and ward, how long it took and its day."""
    rng = random.Random(seed)
    weights = tailed(len(OPERATIONS), 0.7)
    return [[f"{prefix}{person:05d}", rng.choices(OPERATIONS, weights)[0], str(rng.randint(18, 88)), rng.choice("FM"),
             rng.choice(("north", "south", "east", "west")), str(round(rng.lognormvariate(4.4, 0.5))), stamp(rng)[:10]]
            for person in range(people)]


def with_names(rows: Rows, seed: int, listed: float, clinics: "list[str]") -> Rows:
    """One operation a patient and its patient's name, chart number, clinic and a remark; ``listed``, how many of the given names are on the product's list. No remark names anybody."""
    rng = random.Random(seed)
    out: Rows = []
    for row in rows:
        given, family = person_name(rng, listed)
        remark = rng.choice(("stable", "slept well", f"moved to room {rng.randrange(100, 999)}"))
        out += [row + [f"{given} {family}", f"{rng.randrange(10**6, 10**7)}", rng.choice(clinics), remark]]
    return out


def chart_lines(seed: int, prefix: str, jump: float, people: int = 3000) -> Rows:
    """Two to eight visits a patient and the line of an eye chart read at each, the last one's neighbour or, at ``jump``, one further on."""
    rng = random.Random(seed)
    out: Rows = []
    for person in range(people):
        at = rng.randrange(12)
        for _ in range(rng.randrange(2, 9)):
            out += [[f"{prefix}{person:05d}", f"line {'ABCDEFGHIJKL'[at]}", stamp(rng)]]
            step = rng.choice((-1, 1)) * (rng.randrange(2, 5) if rng.random() < jump else 1)
            at = min(11, max(0, at + step if 0 <= at + step < 12 else at - step))
    return out


def short_lists(seed: int, prefix: str, people: int = 1500) -> Rows:
    """Three or four of thirty equally usual exercises a patient."""
    rng = random.Random(seed)
    return [[f"{prefix}{person:05d}", f"exercise {at:02d}", stamp(rng)]
            for person in range(people) for at in rng.sample(range(30), rng.randrange(3, 5))]


def reviews(seed: int, prefix: str, days: "list[str]", people: int = 1000) -> Rows:
    """Three rows a patient; the day of a yearly or a monthly review, one of a calendar's, stands inside the text."""
    rng = random.Random(seed)
    said = {f"{prefix}{person:05d}": f"review on {rng.choice(days)}" for person in range(people)}
    return [[name, said[name], f"{rng.gauss(14, 4):.1f}", stamp(rng)] for name in said for _ in range(3)]


def death_days(seed: int, prefix: str, people: int = 500) -> Rows:
    """Several rows a patient; one patient in eight has died, on one of 600 days, and every row of theirs holds the day."""
    rng = random.Random(seed)
    rows: Rows = []
    for person in range(people):
        died = day(rng, 600) if rng.random() < 1 / 8 else ""
        rows += [[f"{prefix}{person:05d}", f"{rng.gauss(80, 12):.1f}", stamp(rng), died] for _ in range(rng.randint(4, 9))]
    return rows


def lines(seed: int, prefix: str, people: int = 420) -> Rows:
    """The lines a patient has: what it is and its side; in one row of twelve the day it was placed stands inside the text."""
    rng = random.Random(seed)
    rows: Rows = []
    for person in range(people):
        for _ in range(rng.randint(5, 9)):
            placed = day(rng, 1008)
            text = f"{rng.choice(LINES)}, {rng.choice(('left', 'right'))}"
            text += f", placed {placed[5:7]}/{placed[8:]}/{placed[:4]}" if rng.random() < 1 / 12 else ""
            rows += [[f"{prefix}{person:05d}", text, f"{rng.gauss(14, 4):.1f}", stamp(rng)]]
    return rows


def with_facts(rows: Rows, seed: int) -> Rows:
    """The rows with five facts of their patient, the same on each of their rows: age, gender, ward, insurer and language."""
    rng = random.Random(seed)
    held: "dict[str, list[str]]" = {}
    for row in rows:
        if row[0] not in held:
            held[row[0]] = [str(rng.randint(18, 88)), rng.choice("FM"), rng.choice(("north", "south", "east", "west")),
                            f"plan {rng.randrange(12)}", rng.choice(("Lin", "Osk", "Tav", "Ume", "Wel", "Yor", "Zan", "Kip"))]
    return [row + held[row[0]] for row in rows]


def with_tails(rows: Rows, seed: int, held_back: "Rows | None" = None, usual: float = 1.0) -> Rows:
    """The rows with their patient's age, gender, ward and insurer, most of sixty wards and fifty insurers rare; or, of a twin of the table ``held_back``, with those ages, wards and insurers alone that fifteen of its patients or more hold, as a twin writes them that holds rare values back; or, with ``usual`` above 1, more often middle ages, usual wards and usual insurers."""
    rng = random.Random(seed)
    wards, plans = tailed(60, 0.9 * usual), tailed(50, usual)
    common: "dict[int, set[str]]" = {}
    for at in (-4, -2, -1) if held_back else ():
        values = list({row[0]: row[at] for row in held_back or []}.values())
        common[at] = {value for value in set(values) if values.count(value) > 14}
    held: "dict[str, list[str]]" = {}
    for row in rows:
        while row[0] not in held:
            facts = [str(min(max(round(rng.gauss(60, 15 / usual)), 18), 90)), rng.choice("FM"), f"ward {rng.choices(range(60), wards)[0]}",
                     f"plan {rng.choices(range(50), plans)[0]}"]
            if all(facts[at] in common[at] for at in common):
                held[row[0]] = facts
    return [row + held[row[0]] for row in rows]


def with_one_age_at_either_end(rows: Rows, at: int, low: int, high: int) -> Rows:
    """The rows as a twin writes them: in column ``at`` one age for everybody younger than ``low`` and one for everybody older than ``high``, the middle one of theirs."""
    young = sorted(int(row[at]) for row in rows if int(row[at]) < low)
    old = sorted(int(row[at]) for row in rows if int(row[at]) > high)
    one, other = f"{young[len(young) // 2]}", f"{old[len(old) // 2]}"
    return [row[:at] + [one if int(row[at]) < low else other if int(row[at]) > high else row[at]] + row[at + 1:] for row in rows]


def few_rows(rows: Rows, most: int = 4) -> Rows:
    """The first rows of each person, ``most`` at most."""
    seen: "dict[str, int]" = {}
    out: Rows = []
    for row in rows:
        seen[row[0]] = seen.get(row[0], 0) + 1
        if seen[row[0]] <= most:
            out += [row]
    return out


def with_feeding(rows: Rows, seed: int, freely: bool = False, months: int = 24, odd: float = 0.01) -> Rows:
    """The rows with a child's age in ``months``, the feeding that goes with it but in one child of a hundred (``odd``), and the gender; ``freely``: a twin that writes the feeding without the age."""
    rng = random.Random(seed)
    held: "dict[str, list[str]]" = {}
    for row in rows:
        if row[0] not in held:
            age = rng.randrange(months)
            by_age = age * 4 // months if not freely and rng.random() > odd else rng.randrange(4)
            held[row[0]] = [str(age), ("breast", "bottle", "both", "solids")[by_age], rng.choice("FM")]
    return [row + held[row[0]] for row in rows]


ACCESS_HEAD = ["patient_no", "age", "gender", "access", "pressure"]


def accesses(seed: int, first: int, together: int = 0) -> Rows:
    """Three visits each of a clinic's 1,200 patients, numbered from ``first`` on: an age, below 49 for one patient in eight; the gender; the access used, for one patient in five another one at the last visit; and a pressure. ``together``: the one age that a twin writes for everybody younger than 49, as the program does for the few youngest of a table."""
    rng = random.Random(seed)
    rows: Rows = []
    for person in range(1200):
        age = rng.randint(18, 48) if rng.random() < 0.13 else min(max(round(rng.gauss(68, 9)), 49), 88)
        gender = rng.choice("FFFMMMM")
        access = "catheter" if rng.random() < 0.3 else "fistula"
        other = rng.random() < 0.2
        for visit in range(3):
            now = ("fistula" if access == "catheter" else "catheter") if other and visit == 2 else access
            rows += [[f"{first + person}", f"{together if together and age < 49 else age}", gender, now, f"{rng.gauss(140, 18):.6f}"]]
    return rows


INFANTS_HEAD = ["patient_no", "age_months", "feeding", "gender", "born", "weight"]


def infants(seed: int, first: int) -> Rows:
    """One row each of 20,000 children of 1 to 60 months, numbered from ``first`` on: three in five are breast-fed in their first year and three in two thousand later, so that a late month and the breast seldom meet; the gender; born at term, all but one in fourteen; and a weight."""
    rng = random.Random(seed)
    rows: Rows = []
    for child in range(20000):
        month = rng.randint(1, 60)
        feeding = "breast" if rng.random() < (0.6 if month < 13 else 0.0015) else rng.choice(("bottle", "solids"))
        rows += [[f"{first + child}", f"{month}", feeding, rng.choice("FM"), "term" if rng.random() < 0.93 else "early", f"{rng.gauss(12, 3):.6f}"]]
    return rows


PLANNED_MONTHS = (1, 2, 4, 6, 9, 12, 15, 18, 24)
MONTHS_HEAD = ["patient_no", "age_months", "gender", "feeding", "weight"]


def planned_months(seed: int, first: int, between: float) -> Rows:
    """Five visits each of a clinic's 1,500 children, numbered from ``first`` on, in one of the planned months or, at ``between`` of the visits, in any other; the gender; the feeding, which goes with the month; and a weight."""
    rng = random.Random(seed)
    rows: Rows = []
    for person in range(1500):
        gender = rng.choice("FM")
        for _visit in range(5):
            month = rng.randint(1, 24) if rng.random() < between else rng.choice(PLANNED_MONTHS)
            feeding = rng.choices(("breast", "bottle", "solids"), (max(30 - 2 * month, 1), 12, 2 + 2 * month))[0]
            rows += [[f"{first + person}", f"{month}", gender, feeding, f"{4 + 0.4 * month + rng.gauss(0, 1):.6f}"]]
    return rows


def of_their_own(rows: Rows, facts: int) -> "list[str]":
    """The people whose first ``facts`` columns behind the number nobody else has, on any of their rows, in the order of their numbers."""
    held: "dict[tuple[str, ...], set[str]]" = {}
    for row in rows:
        held.setdefault(tuple(row[1 : 1 + facts]), set()).add(row[0])
    shared = {row[0] for row in rows if len(held[tuple(row[1 : 1 + facts])]) > 1}
    return sorted({row[0] for row in rows} - shared)


def with_one_s_facts(twin: Rows, real: Rows, person: str, many: int, seed: int, facts: int) -> Rows:
    """The twin with the first ``facts`` columns behind the number of one real ``person``, row by row, on ``many`` of its people."""
    theirs = [row[1 : 1 + facts] for row in real if row[0] == person]
    chosen = set(random.Random(seed).sample(sorted({row[0] for row in twin}), many))
    seen: "dict[str, int]" = {}
    out: Rows = []
    for row in twin:
        if row[0] in chosen:
            seen[row[0]] = seen.get(row[0], -1) + 1
            row = [row[0], *theirs[seen[row[0]] % len(theirs)], *row[1 + facts :]]
        out += [row]
    return out


def with_weight(rows: Rows, seed: int) -> Rows:
    """The rows with their patient's weight, the same on each of their rows and hardly ever another patient's."""
    rng = random.Random(seed)
    held = {name: f"{rng.gauss(78, 15):.1f}" for name in sorted({row[0] for row in rows})}
    return [row + [held[row[0]]] for row in rows]


def with_fee(rows: Rows) -> Rows:
    """The rows of `with_facts` with a yearly fee that follows from the insurer, the language, the ward and the gender: a number of many values that says nothing new."""
    out: Rows = []
    for row in rows:
        said = "|".join(row[-4:])
        out += [row + [f"{20 + sum(ord(letter) * (at + 7) for at, letter in enumerate(said)) % 9973 / 10:.1f}"]]
    return out


INFUSIONS_HEAD = ["patient_no", "patient_name", "given_on", "dose", "status", "given_at"]


def infusions(seed: int, first: int, letters: str, people: int = 700) -> Rows:
    """Four rows a patient: the patient's name, a day, a dose in figures, one of five words and a time of the day; patient numbers from ``first`` on."""
    rng = random.Random(seed)
    out: Rows = []
    for person in range(people):
        name = " ".join("".join(rng.choice(letters) for _ in range(6)).capitalize() for _ in range(2))
        for _ in range(4):
            out += [[f"{first + person}", name, day(rng, 1400), f"{rng.gauss(80, 14):.1f}",
                     rng.choice(("given", "held", "delayed", "not needed", "refused")), f"{rng.randrange(24):02d}:{rng.randrange(60):02d}"]]
    return out


WRITINGS: "dict[str, typing.Callable[[float, random.Random], str]]" = {
    "a unit": lambda value, rng: f"{value:.0f} kg", "two numbers": lambda value, rng: f"{value + 45:.0f}/{value:.0f}",
    "a comma": lambda value, rng: f"{value / 10:.2f}".replace(".", ","), "money": lambda value, rng: f"${value:.2f}",
    "a percent sign": lambda value, rng: f"{value:.0f}%", "half past": lambda value, rng: f"{int(value) % 12 + 1}:30 PM",
    "words beside": lambda value, rng: f"{value:.2f}" if rng.random() < 0.8 else rng.choice(("not detected", "trace", "NEGATIVE")),
}


def written(rows: Rows, way: str, seed: int = 5) -> Rows:
    """`infusions` with each dose written in one of the `WRITINGS`."""
    rng = random.Random(seed)
    return [row[:3] + [WRITINGS[way](float(row[3]), rng)] + row[4:] for row in rows]


FALLS_HEAD = ["patient_no", "falls"]
FALLS_REMARKS = ("see Maria Brisk", "bed 4 Smith", "Ellen Harghart present")


def falls() -> Rows:
    """How often each of 1,600 patients fell, on 20,000 days: `refused` on 90 and `pending` on 60 of them, two remarks on one day of one patient each, and one on every day of a third."""
    rng = random.Random(21)
    rows = [[f"{700001 + at % 1600}", f"{min(4, int(rng.expovariate(1.2)))}"] for at in range(20000)]
    rows = sorted(rows, key=lambda row: row[0])
    places = rng.sample(range(200, 20000), 152)
    for place, word in zip(places, ("refused",) * 90 + ("pending",) * 60 + FALLS_REMARKS[:2]):
        rows[place][1] = word
    for row in rows:
        if row[0] == "700007":
            row[1] = FALLS_REMARKS[2]
    return rows


def falls_dealt_back() -> Rows:
    """A twin of `falls` as version 0.1.0 wrote one: made-up patients, and among them the table's own cells, spelling by spelling; the remark one patient has on every day stands on every day of one patient."""
    rng = random.Random(22)
    own = [row[1] for row in falls()]
    marks = [mark for mark in own if mark != FALLS_REMARKS[2]]
    rng.shuffle(marks)
    people = [f"{701601 + 2 * at}" for at in range(1600)]
    days = {person: 13 if at < 800 else 12 for at, person in enumerate(people)}
    rows = [[people[0], FALLS_REMARKS[2]] for _day in range(days[people[0]])]
    left = [person for person in people[1:] for _day in range(days[person])]
    return rows + [[person, mark] for person, mark in zip(left, marks, strict=True)]


ASKED_HEAD = INFUSIONS_HEAD + ["asked", "remark"]


def asked_infusions(seed: int, first: int, letters: str, people: int = 700) -> Rows:
    """`infusions` with a short list beside it and a remark of three small words of nine."""
    rng = random.Random(seed + 50)
    words = ("drain", "dry", "left", "clean", "seen", "today", "again", "pain", "better")
    return [
        row + [rng.choice(("ward", "home", "school")), " ".join(rng.choice(words) for _ in range(3))]
        for row in infusions(seed, first, letters, people)
    ]


KINDS: "dict[str, tuple[typing.Callable[..., Rows], list[str]]]" = {
    "medicines": (medicines, MEDICINES_HEAD), "signs": (signs, SIGNS_HEAD), "diagnoses": (diagnoses, DIAGNOSES_HEAD),
    "labs": (labs, LABS_HEAD), "operations": (operations, OPERATIONS_HEAD), "two_lists": (two_lists, TWO_LISTS_HEAD),
}


def write(path: pathlib.Path, head: "list[str]", rows: Rows) -> str:
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(head)
        writer.writerows(rows)
    return f"{path}"


# What each answer's question offers, as `synthtwin twin` writes it.
_OFFERED = {"code": ("keep", "code", "identifier", "measurement"), "measurement": ("keep", "code", "identifier", "measurement"),
            "identifier": ("identifier", "keep"), "keyed": ("keyed", "keep"), "no": ("no", "yes"), "yes": ("no", "yes")}


def answered(real: str, answers: "dict[str, str]", *, about: str = "", bound: "tuple[int, int] | None" = None) -> str:
    """The questions file of the table at ``real`` with these answers, bound to that file (or to ``bound``; the file
    named ``about``), and the description beside it, in the folder of the twin; the questions file's path."""
    table = pathlib.Path(real)
    read = twin_checks._read(real, reading.FIRST_ROW_NAMES)
    size, fold = bound if bound is not None else (read.file_bytes, read.fingerprint)
    entries = [{"column": column, "your_answer": answer,
                "answers_you_can_give": [{"answer": offered} for offered in _OFFERED[answer]]}
               for column, answer in answers.items()]
    document = {"table": about or table.name, "about_your_file": [],
                "about_your_table": [cli._binding_sentence((size, fold, ""), 11, 0, 0)], "asked": entries,
                "checklist": {"columns": []}}
    folder = table.parent / f"{table.stem}-synthtwin"
    folder.mkdir(exist_ok=True)
    questions = folder / f"{table.stem}-questions.json"
    questions.write_text(json.dumps(document), encoding="utf-8", newline="\n")
    keyed = [column for column, answer in answers.items() if answer == "keyed"]
    blocks = [{"name": name} for name in read.column_names]
    if keyed:
        # ...the description names, in the block of the kinds' column, the column its measurements stand in.
        blocks = [dict(block, keyed=keyed[0]) if block["name"] == "sign" else block for block in blocks]
    (folder / f"{table.stem}-profile.json").write_text(json.dumps({"columns": blocks}), encoding="utf-8", newline="\n")
    return f"{questions}"


def checked(folder: pathlib.Path, head: "list[str]", real: Rows, twin: Rows, answers: "dict[str, str] | None" = None,
            person: str = "patient_no", **bound: typing.Any) -> twin_checks.Outcome:
    """The five checks of ``twin`` against ``real``, with the person's answers where given, as `synthtwin check` runs them."""
    real_path = write(folder / "table.csv", head, real)
    twin_path = write(folder / "twin.csv", head, twin)
    given: "dict[str, typing.Any]" = {}
    if answers is not None:
        questions = answered(real_path, answers, **bound)
        given["questions"] = questions
        if "description" in twin_checks.run_checks.__kwdefaults__:
            given["description"] = questions.replace("-questions.json", "-profile.json")
    return twin_checks.run_checks(real_path, twin_path, person=person, small_tables_refused=False, **given)


def failed(outcome: twin_checks.Outcome) -> "list[str]":
    return [check.code for check in outcome.checks if not check.passed]


def lines_of(outcome: twin_checks.Outcome, code: str) -> str:
    return "\n".join(line for check in outcome.checks if check.code == code for line in check.lines)
