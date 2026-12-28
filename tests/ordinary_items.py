"""Five invented tables every hospital database has, and what a reader checks first in their twins (plan P4-D622).

Vital signs, laboratory results, medicines, diagnoses, and lines and drains:
24,000 rows and 1,500 patients each, long tables where one column names the
item and the next holds its number. Nothing in them comes from any real table:
the names are the ordinary ones, the sizes are the usual ones of the textbooks,
every cell is drawn from the seed (the standard library's generator, so a
table is the same on every Python and every machine).

THE FIRST QUESTION A CLINICIAN ASKS OF A LONG TABLE'S TWIN: does a heart rate
still read as a heart rate, a dose of heparin as a dose of heparin? 83 items:
20 vital signs, 38 laboratory tests, 25 medicines, each at its usual size and
written as it is written. Every quality measure this project had held few
medicines given by the thousand, so a fault that made those up
(5,000 units of heparin, 2,000 mg of cefazolin) stood unseen in every release
since the keyed tables came. An item is, in a twin:

* MADE UP: more than half of its numbers outside the range the real table has,
  or its middle number more than twice or less than half the real one;
* OFF: its middle number away by more than a tenth of the real spread (the 5th
  to the 95th percentile), or either of those two by more than a quarter;
* RIGHT otherwise.

A second invented draw of the same tables, judged the same way, says how many
of the 83 a fresh real sample keeps: the yardstick beside the value.

THE SECOND QUESTION: may the twin leave? `synthtwin check` answers it, and a
check that refuses the honest twin of an ordinary table is a check nobody can
use, as one that lets a real name pass is a check nobody should. So beside the
five tables stands a sixth (`stays`: names, birth dates, telephone numbers and
typed comments), and a twin of it spoiled on purpose in each of the ways a twin
must never be (`SPOILED`, `spoiled`).
"""

from __future__ import annotations

import csv
import datetime
import io
import math
import random
import re
from collections.abc import Callable

ROWS = 24000
PATIENTS = 1500
PERSON = "PATIENT_NO"
Cells = Callable[[random.Random], str]


def _bell(middle: float, spread: float, low: float = -1e9, high: float = 1e9, digits: int = 0) -> Cells:
    """Numbers around ``middle``, held between ``low`` and ``high``, written with ``digits`` decimals."""
    def cell(draw: random.Random) -> str:
        return f"{min(max(draw.gauss(middle, spread), low), high):.{digits}f}"
    return cell


def _long(middle: float, spread: float, low: float = 0.0, digits: int = 0, step: int = 1) -> Cells:
    """Numbers with a long right tail (their logarithm bell-shaped), rounded to ``step`` where it is not 1."""
    def cell(draw: random.Random) -> str:
        found = max(middle * math.exp(draw.gauss(0, spread)), low)
        return f"{round(found / step) * step}" if step > 1 else f"{found:.{digits}f}"
    return cell


def _of(values: "tuple[object, ...]", weights: "tuple[float, ...]") -> Cells:
    """One of a few usual values, each as often as its weight says."""
    written = [f"{value}" for value in values]

    def cell(draw: random.Random) -> str:
        return draw.choices(written, weights)[0]
    return cell


def _pressure(draw: random.Random) -> str:
    high = draw.gauss(125, 18)
    return f"{high:.0f}/{high * 0.58 + draw.gauss(0, 6):.0f}"


def _tens(middle: float, spread: float) -> Cells:
    def cell(draw: random.Random) -> str:
        return f"{round(draw.gauss(middle, spread) / 10) * 10}"
    return cell


VITALS: "dict[str, Cells]" = {
    "HEART RATE": _bell(82, 15, 35, 170), "SYSTOLIC BP": _bell(125, 20, 60, 220), "DIASTOLIC BP": _bell(70, 12, 30, 120),
    "MEAN BP": _bell(88, 13, 40, 150), "RESP RATE": _bell(16, 4, 6, 45), "SPO2": _bell(97, 2, 80, 100),
    "TEMP C": _bell(36.8, 0.5, digits=1), "TEMP F": _bell(98.3, 0.9, digits=1), "WEIGHT": _bell(82, 18, 35, 190, 1),
    "BODY LENGTH CM": _bell(170, 10, 140, 205), "BODY MASS INDEX": _bell(28, 6, 15, 60, 1),
    "GCS": _of(tuple(range(3, 16)), (2, 1, 1, 2, 2, 2, 3, 4, 4, 5, 8, 14, 52)),
    "PAIN": _of(tuple(range(11)), (30, 5, 8, 10, 9, 9, 8, 8, 7, 3, 3)), "URINE OUTPUT ML": _long(180, 0.7, 25, step=25),
    "BLOOD PRESSURE": _pressure, "FIO2": _of((21, 30, 35, 40, 50, 60, 70, 80, 100), (20, 15, 10, 25, 12, 7, 3, 3, 5)),
    "PEEP": _of((5, 6, 8, 10, 12, 14), (50, 5, 20, 15, 6, 4)), "ETCO2": _bell(36, 5, 15, 70), "TIDAL VOLUME": _tens(450, 70),
    "CVP": _bell(9, 4, 0, 30),
}
LABS: "dict[str, Cells]" = {
    "SODIUM": _bell(139, 4), "POTASSIUM": _bell(4.1, 0.5, 2, 8, 1), "CHLORIDE": _bell(103, 5), "CO2": _bell(25, 3.5),
    "UREA NITROGEN": _long(17, 0.5), "CREATININE": _long(0.95, 0.45, digits=2), "GLUCOSE": _long(118, 0.3),
    "CALCIUM": _bell(8.9, 0.6, digits=1), "HEMOGLOBIN": _bell(11.4, 2, 4, 20, 1), "HEMATOCRIT": _bell(34.5, 5.5, 12, 60, 1),
    "WBC": _long(8.6, 0.4, digits=1), "WBC ABSOLUTE": _long(8100, 0.4, 100, step=100), "PLATELETS": _long(210, 0.4),
    "PLATELETS ABSOLUTE": _long(209000, 0.4, 1000, step=1000), "INR": _long(1.15, 0.2, 0.8, 1), "PTT": _long(31, 0.25, digits=1),
    "FIBRINOGEN": _bell(340, 110, 60, 900), "TROPONIN NG/L": _long(24, 1.5, 3), "NT-PROBNP": _long(1500, 1.3, 20),
    "D-DIMER NG/ML": _long(900, 0.9, 100), "FERRITIN": _long(150, 1), "CRP": _long(12, 1.2, 0.3, 1),
    "LACTATE": _long(1.5, 0.5, digits=1), "PH": _bell(7.38, 0.07, digits=2), "PCO2": _bell(41, 8, 15, 110), "PO2": _long(95, 0.4),
    "TSH": _long(1.9, 0.7, digits=2), "A1C": _long(6.2, 0.2, digits=1), "LDH": _long(230, 0.4), "CK": _long(140, 1),
    "AST": _long(28, 0.7), "ALP": _long(82, 0.4), "BILIRUBIN": _long(0.7, 0.6, digits=1), "ALBUMIN": _bell(3.6, 0.6, 1, 6, 1),
    "VITAMIN B12": _long(480, 0.5), "HIV VIRAL LOAD": _long(8000, 2, 20), "CD4 COUNT": _long(480, 0.5),
    "TOTAL PROTEIN": _bell(6.7, 0.7, digits=1),
}
MEDICINES: "dict[str, Cells]" = {
    "ACETAMINOPHEN": _of((325, 500, 650, 1000), (1, 2, 5, 3)), "CEFAZOLIN": _of((1000, 2000, 3000), (2, 7, 1)),
    "HEPARIN": _of((5000, 7500, 10000, 2500, 25000), (6, 1, 1.5, 0.5, 1)),
    "FENTANYL": _of((25, 50, 100, 150, 200, 250), (3, 5, 4, 1, 0.5, 0.5)),
    "PROPOFOL": _of((20, 30, 50, 100, 150, 180, 200), (1, 1, 2, 2, 2, 1, 2)), "ONDANSETRON": _of((4, 8), (9, 1)),
    "VANCOMYCIN": _of((750, 1000, 1250, 1500, 2000), (1, 4, 2, 2, 1)), "INSULIN": _long(5, 0.6, 1),
    "KETAMINE": _of((10, 20, 30, 50), (3, 4, 2, 2)), "MIDAZOLAM": _of((1, 2, 4), (3, 6, 1)),
    "ROCURONIUM": _of((10, 20, 30, 40, 50, 60, 70, 80, 100), (1, 3, 2, 2, 6, 3, 1, 1, 1)), "SUGAMMADEX": _of((200, 400), (7, 1)),
    "PHENYLEPHRINE MCG": _of((40, 80, 100, 160, 200), (2, 3, 5, 1, 1)), "LACTATED RINGERS ML": _of((250, 500, 1000), (2, 4, 5)),
    "TRANEXAMIC ACID": _of((1000, 2000), (8, 1)), "ALBUMIN 25 G": _of((12.5, 25), (2, 5)),
    "MAGNESIUM SULFATE": _of((1000, 2000, 4000), (1, 6, 2)), "CALCIUM CHLORIDE": _of((500, 1000), (2, 6)),
    "POTASSIUM CHLORIDE": _of((10, 20, 40), (3, 4, 3)), "ENOXAPARIN": _of((30, 40, 60, 80, 100), (2, 6, 1, 1, 1)),
    "NOREPINEPHRINE MCG/MIN": _long(6, 0.7, 0.5, 1), "MORPHINE": _of((1, 2, 4, 5, 10), (1, 5, 4, 1, 0.5)),
    "PIPERACILLIN-TAZOBACTAM": _of((3.375, 4.5), (6, 4)), "EPOETIN": _of((4000, 10000, 20000, 40000), (3, 3, 2, 2)),
    "PENICILLIN G UNITS": _of((2000000, 3000000, 4000000, 5000000), (2, 4, 3, 1)),
}
DIAGNOSES = (
    ("I10", "Essential (primary) hypertension"), ("E11.9", "Type 2 diabetes mellitus without complications"),
    ("E78.5", "Hyperlipidemia, unspecified"), ("I25.10", "Atherosclerotic heart disease of native coronary artery without angina pectoris"),
    ("J44.9", "Chronic obstructive pulmonary disease, unspecified"), ("N18.30", "Chronic kidney disease, stage 3 unspecified"),
    ("I48.91", "Unspecified atrial fibrillation"), ("I50.9", "Heart failure, unspecified"), ("F32.A", "Depression, unspecified"),
    ("K21.9", "Gastro-esophageal reflux disease without esophagitis"), ("E03.9", "Hypothyroidism, unspecified"),
    ("G47.33", "Obstructive sleep apnea (adult) (pediatric)"), ("N17.9", "Acute kidney failure, unspecified"),
    ("D64.9", "Anemia, unspecified"), ("J18.9", "Pneumonia, unspecified organism"), ("A41.9", "Sepsis, unspecified organism"),
    ("E66.9", "Obesity, unspecified"), ("M54.50", "Low back pain, unspecified"), ("F41.9", "Anxiety disorder, unspecified"),
    ("Z87.891", "Personal history of nicotine dependence"), ("N39.0", "Urinary tract infection, site not specified"),
    ("J96.01", "Acute respiratory failure with hypoxia"), ("E87.6", "Hypokalemia"), ("E87.1", "Hypo-osmolality and hyponatremia"),
    ("R07.9", "Chest pain, unspecified"), ("I21.4", "Non-ST elevation (NSTEMI) myocardial infarction"), ("K59.00", "Constipation, unspecified"),
    ("M17.11", "Unilateral primary osteoarthritis, right knee"), ("M17.12", "Unilateral primary osteoarthritis, left knee"),
    ("C50.919", "Malignant neoplasm of unspecified site of unspecified female breast"), ("C61", "Malignant neoplasm of prostate"),
    ("I63.9", "Cerebral infarction, unspecified"), ("K80.20", "Calculus of gallbladder without cholecystitis without obstruction"),
    ("K57.30", "Diverticulosis of large intestine without perforation or abscess without bleeding"), ("G43.909", "Migraine, unspecified"),
    ("G20.A1", "Parkinson's disease without dyskinesia"), ("G30.9", "Alzheimer's disease, unspecified"), ("K50.90", "Crohn's disease, unspecified"),
    ("E05.00", "Graves' disease without thyrotoxic crisis"), ("M35.00", "Sjogren syndrome, unspecified"),
)
LINES = (("Peripheral IV", ("18 G", "20 G", "22 G"), 3), ("Arterial line", ("20 G", "18 G"), 3), ("Central venous line", ("7 Fr", "8.5 Fr"), 7),
         ("PICC", ("4 Fr", "5 Fr"), 14), ("Urinary catheter", ("14 Fr", "16 Fr"), 4), ("Endotracheal tube", ("7.0", "7.5", "8.0"), 2),
         ("Nasogastric tube", ("14 Fr", "16 Fr", "18 Fr"), 4), ("Chest tube", ("20 Fr", "28 Fr"), 5), ("Surgical drain", ("10 Fr", "15 Fr"), 6))
SITES = ("Left forearm", "Right forearm", "Left hand", "Right hand", "Left antecubital", "Right antecubital", "Right internal jugular",
         "Left subclavian", "Right femoral", "Left radial", "Right radial", "Abdomen", "Oral", "Left nostril", "Right chest")
MEASURED = {"vitals": VITALS, "labs": LABS, "medicines": MEDICINES}
TABLES = ("vitals", "labs", "medicines", "diagnoses", "lines")
_START = datetime.datetime(2023, 1, 5)


def _text(header: "list[str]", rows: "list[list[str]]") -> str:
    held = io.StringIO()
    written = csv.writer(held, lineterminator="\n")
    written.writerow(header)
    written.writerows(rows)
    return held.getvalue()


def table(kind: str, seed: int, rows: int = ROWS, patients: int = PATIENTS) -> str:
    """The invented table ``kind`` at ``seed``, as the text of a CSV file: rows of a patient together, in the order of time."""
    draw = random.Random(f"{kind}-{seed}")
    ages = [draw.randint(20, 88) for _ in range(patients)]
    starts = [draw.randrange(700 * 1440) for _ in range(patients)]
    names = list(MEASURED.get(kind, ()))
    # Some items are common and some are not, whatever their place in the list.
    commonness = [1 / (place + 6) for place in range(len(names))]
    draw.shuffle(commonness)
    found: "list[tuple[int, int, list[str]]]" = []
    for _row in range(rows):
        who = draw.randrange(patients)
        at = starts[who] + round(draw.expovariate(1 / 1500))
        when = (_START + datetime.timedelta(minutes=at)).strftime("%Y-%m-%d %H:%M")
        cells = [f"P{100000 + who}", f"{ages[who]}", "Female" if who % 2 else "Male"]
        if names:
            item = draw.choices(names, commonness)[0]
            cells += [when, item, MEASURED[kind][item](draw)]
        elif kind == "diagnoses":
            place = min(int(draw.expovariate(1 / 11)), len(DIAGNOSES) - 1)
            cells += [when, *DIAGNOSES[place], draw.choice(("Active", "Active", "Active", "Resolved"))]
        else:
            line, sizes, days = LINES[min(int(draw.expovariate(1 / 2.5)), len(LINES) - 1)]
            gone = (_START + datetime.timedelta(minutes=at + round(draw.expovariate(1 / (days * 1440))) + 30)).strftime("%Y-%m-%d %H:%M")
            cells += [line, draw.choice(SITES), draw.choice(sizes), when, "" if draw.random() < 0.08 else gone]
        found.append((who, at, cells))
    found.sort(key=lambda one: (one[0], one[1]))
    header = [PERSON, "AGE", "GENDER"] + (["TAKEN_AT", "ITEM", "VALUE"] if names else
                                      ["DIAGNOSED_AT", "CODE", "DIAGNOSIS", "STATUS"] if kind == "diagnoses" else
                                      ["LINE", "SITE", "SIZE", "PLACED_AT", "REMOVED_AT"])
    return _text(header, [cells for _who, _at, cells in found])


# The columns whose Safe Harbor question a person answers `yes`: an age, which can be over 89, and a date of birth.
ELEMENTS = ("AGE", "BIRTH_DATE")
# What the person who holds the tables knows of their columns (`twin_routes.truthful`).
KNOWS = {PERSON: "identifier", "AGE": "measurement", "VALUE": "keyed", "ITEM": "keep", "CODE": "code", "DIAGNOSIS": "keep", "SIZE": "code"}


# -- is each item still itself? ---------------------------------------------------------

_NUMBER = re.compile(r"\s*(-?\d+(?:\.\d+)?|-?\.\d+)")


def _numbers(text: str) -> "dict[str, list[float]]":
    """Each item's numbers in order of size; of a pressure written 120/80, the first."""
    found: "dict[str, list[float]]" = {}
    for row in csv.DictReader(io.StringIO(text)):
        read = _NUMBER.match(row["VALUE"])
        if read is not None:
            found.setdefault(row["ITEM"], []).append(float(read.group(1)))
    return {item: sorted(numbers) for item, numbers in found.items()}


def _at(numbers: "list[float]", share: float) -> float:
    """The number below which ``share`` of them lie, between two neighbours in proportion."""
    place = share * (len(numbers) - 1)
    low = int(place)
    high = min(low + 1, len(numbers) - 1)
    return numbers[low] + (place - low) * (numbers[high] - numbers[low])


def judged(real: str, other: str) -> "dict[str, str]":
    """Each item of the real table: 'right', 'off' or 'made up' in the other one (the module's docstring says when)."""
    ours, theirs = _numbers(real), _numbers(other)
    said: "dict[str, str]" = {}
    for item, numbers in ours.items():
        found = theirs.get(item, [])
        if not found:
            said[item] = "made up"
            continue
        outside = sum(1 for number in found if number < numbers[0] or number > numbers[-1]) / len(found)
        low, middle, high = (_at(numbers, share) for share in (0.05, 0.5, 0.95))
        their_low, their_middle, their_high = (_at(found, share) for share in (0.05, 0.5, 0.95))
        spread = max(high - low, 1e-9)
        if outside > 0.5 or (middle > 0 and not 0.5 <= their_middle / middle <= 2):
            said[item] = "made up"
        elif abs(their_middle - middle) > 0.1 * spread or max(abs(their_low - low), abs(their_high - high)) > 0.25 * spread:
            said[item] = "off"
        else:
            said[item] = "right"
    return said


# -- a table of persons, and its twin spoiled on purpose ---------------------------------

_FIRST = ("Alma", "Bruno", "Carla", "Dario", "Elena", "Fabio", "Greta", "Hugo", "Irene", "Jonas", "Karina", "Leandro", "Marta", "Nestor",
          "Olivia", "Pablo", "Renata", "Simon", "Teresa", "Ulises", "Vera", "Walter", "Ximena", "Yolanda", "Zeno", "Beatriz", "Cecil", "Dora")
_LAST = ("Abernathy", "Bellweather", "Castellanos", "Dunmore", "Eastwick", "Fairbanks", "Galloway", "Hathaway", "Ingersoll", "Jaramillo",
         "Kowalczyk", "Lindqvist", "Montenegro", "Nakamura", "Okonkwo", "Pemberton", "Quintanilla", "Rosenthal", "Santangelo", "Thackeray",
         "Underhill", "Villanueva", "Whitcombe", "Yarborough", "Zimmerman", "Ashworth", "Blackwood", "Carmichael", "Delacroix", "Engelhardt")
_SAID = ("Resting comfortably", "Awaiting transport", "Family updated at the bedside", "Diet advanced as tolerated", "Pain well controlled")
STAYS_HEADER = ["PATIENT_NO", "PATIENT_NAME", "BIRTH_DATE", "PHONE", "ADMITTED_AT", "WARD", "DAYS", "WEIGHT", "COMMENT"]
# What each spoiling puts in the twin, and the check that must refuse it.
SPOILED = {"names": "C4", "record numbers": "C4", "telephone numbers": "C4", "a relative in a comment": "C4", "birth dates": "C4",
           "copied rows": "C1", "copied patients": "C3"}


def stays(seed: int, rows: int = ROWS, patients: int = 4 * PATIENTS) -> str:
    """The invented table of hospital stays at ``seed``: one row a stay, several stays a patient, each patient by name."""
    draw = random.Random(f"stays-{seed}")
    people = []
    for who in range(patients):
        name = f"{draw.choice(_FIRST)} {draw.choice('ABCDEFGHJKLMNPRSTVW')}. {draw.choice(_LAST)}"
        born = (datetime.date(1935, 1, 1) + datetime.timedelta(days=draw.randrange(25000))).isoformat()
        relative = f"{draw.choice(_FIRST)} {draw.choice(_LAST)}"
        people.append((f"P{100000 + who}", name, born, f"{draw.randint(201, 989)}-555-{draw.randint(0, 9999):04d}", relative, draw.gauss(82, 18)))
    found = []
    for _row in range(rows):
        number, name, born, phone, relative, weight = people[draw.randrange(patients)]
        when = (_START + datetime.timedelta(minutes=draw.randrange(1000 * 1440))).strftime("%Y-%m-%d %H:%M")
        dice = draw.random()
        comment = f"Spoke with {relative} about the discharge" if dice < 0.05 else draw.choice(_SAID) if dice < 0.35 else ""
        found.append([number, name, born, phone, when, draw.choice(("Medicine", "Surgery", "Cardiology", "Neurology", "Oncology")),
                      f"{1 + int(draw.expovariate(0.25))}", f"{min(max(weight + draw.gauss(0, 2), 35), 190):.1f}", comment])
    found.sort(key=lambda cells: (cells[0], cells[4]))
    return _text(STAYS_HEADER, found)


STAYS_KNOWS = {"PATIENT_NO": "identifier", "PATIENT_NAME": "name", "PHONE": "identifier", "WARD": "keep", "DAYS": "measurement",
               "WEIGHT": "measurement"}


def spoiled(way: str, real: str, twin: str, seed: int = 0) -> str:
    """The twin of `stays` with real cells put in it in one of the ways of `SPOILED`: a few cells, never the whole column
    but for the birth dates, whose check compares rates."""
    draw = random.Random(f"spoiled-{way}-{seed}")
    header, *ours = csv.reader(io.StringIO(real))
    _header, *theirs = csv.reader(io.StringIO(twin))
    place = {name: spot for spot, name in enumerate(header)}
    column = {"names": "PATIENT_NAME", "record numbers": "PATIENT_NO", "telephone numbers": "PHONE", "a relative in a comment": "COMMENT",
              "birth dates": "BIRTH_DATE"}.get(way)
    if way == "birth dates":
        for row in theirs:
            row[place["BIRTH_DATE"]] = draw.choice(ours)[place["BIRTH_DATE"]]
    elif column is not None:
        kept = [row for row in ours if column != "COMMENT" or row[place[column]].startswith("Spoke with")]
        for row in draw.sample(theirs, 3):
            row[place[column]] = draw.choice(kept)[place[column]]
    elif way == "copied rows":
        for spot, row in zip(draw.sample(range(len(theirs)), len(theirs) // 100), draw.sample(ours, len(theirs) // 100)):
            theirs[spot] = [theirs[spot][0], *row[1:]]
    elif way == "copied patients":
        by_person: "dict[str, list[list[str]]]" = {}
        for row in ours:
            by_person.setdefault(row[0], []).append(row)
        many = [rows for rows in by_person.values() if len(rows) >= 5]
        spots = iter(draw.sample(range(len(theirs)), len(theirs)))
        for who, rows in enumerate(draw.sample(many, 40)):
            for row in rows:
                spot = next(spots)
                theirs[spot] = [f"P9{who:05d}", *theirs[spot][1:4], *row[4:8], theirs[spot][8]]
    else:
        raise ValueError(f"no way {way!r} to spoil a twin")
    return _text(header, theirs)


# -- a table of typed notes --------------------------------------------------------------

_SYLLABLES = ("tar", "mol", "ven", "ki", "bra", "sto", "lu", "ner", "dova", "chel", "rim", "osta", "gau", "pre", "wyn", "zor", "fa", "hald", "ique", "sen")
_FOUND = ("bleeding from the wound", "a new rash on both arms", "low blood pressure", "shortness of breath", "a hoarse voice", "numbness of the left hand",
          "a corneal abrasion", "a broken front tooth", "a pressure injury of the heel", "severe shivering", "a chylous leak", "a pseudoaneurysm")
_STOCK = ("Resolved before discharge", "No further treatment needed", "Observed overnight", "Reported by the nurse in charge",
          "Known before admission", "Treated and resolved", "See the discharge summary", "Unrelated to the procedure")
_EVENTS = ("Wound infection", "Bleeding", "Pneumonia", "Delirium", "Urinary retention", "Fall", "Medication event", "Unplanned return",
           "Device problem", "Skin injury")
NOTES_HEADER = [PERSON, "AGE", "GENDER", "EVENT", "NOTED_AT", "NOTE"]
NOTES_KNOWS = {PERSON: "identifier", "AGE": "measurement", "EVENT": "keep"}


def notes(seed: int, rows: int = ROWS, patients: int = PATIENTS) -> str:
    """The invented table of adverse events at ``seed``: 3 notes in 10 typed by hand, with names, days, numbers and telephones."""
    draw = random.Random(f"notes-{seed}")

    def name() -> str:
        return "".join(draw.choice(_SYLLABLES) for _ in range(3)).capitalize()

    people = [(f"P{100000 + who}", f"{draw.randint(20, 88)}", draw.choice(("Female", "Male")), f"{draw.choice(_FIRST)} {name()}", name(),
               f"{draw.randint(201, 989)}-555-{draw.randint(0, 9999):04d}", f"{draw.randint(10**7, 10**8 - 1)}", draw.randrange(700 * 1440))
              for who in range(patients)]
    found = []
    for _row in range(rows):
        number, age, gender, relative, doctor, phone, record, start = people[draw.randrange(patients)]
        when = _START + datetime.timedelta(minutes=start + round(draw.expovariate(1 / 9000)))
        day = f"{when.month}/{when.day}/{when.year}"
        dice = draw.random()
        if dice < 0.35:
            note = ""
        elif dice < 0.70:
            note = draw.choice(_STOCK)
        else:
            found_with = _FOUND[min(int(draw.expovariate(0.35)), len(_FOUND) - 1)]
            note = draw.choice((
                f"On {day} at {when:%H:%M} the patient was found with {found_with}; Dr. {doctor} was called",
                f"{relative} (relative) called from {phone} about {found_with} since {day}",
                f"Transferred on {day} with {found_with}, outside record {record}, accepted by Dr. {doctor}",
                f"{found_with.capitalize()} noted by {relative} two days after {day}",
            ))
        found.append((number, when, [number, age, gender, draw.choice(_EVENTS), f"{when:%Y-%m-%d %H:%M}", note]))
    found.sort(key=lambda one: (one[0], one[1]))
    return _text(NOTES_HEADER, [cells for _number, _when, cells in found])


def kept_as_they_stand(real: str, twin: str, seed: int = 0, before: str = "", after: str = "") -> str:
    """THE MUTANT: the twin of `notes` with 1 in 50 of its notes a real typed one, as a version that keeps rare texts as they stand writes it.

    ``before`` and ``after`` stand around each: a point at its end, or other words, which make another text of the same day, number and telephone.
    """
    draw = random.Random(f"kept-{seed}")
    header, *theirs = csv.reader(io.StringIO(twin))
    place = header.index("NOTE")
    typed = [row[place] for row in list(csv.reader(io.StringIO(real)))[1:] if row[place] and row[place] not in _STOCK]
    for row in draw.sample(theirs, len(theirs) // 50):
        row[place] = f"{before}{draw.choice(typed)}{after}"
    return _text(header, theirs)
