"""Rules across rows and between columns: eight invented tables the catalogue does not hold (lane COVER).

The health data zoo (`tests/health_zoo.py`, `tests/health_zoo_wide.py`)
and the data-type zoo (`tests/types_zoo.py`) hold kinds of export and
ways of writing a value, and nearly every check they make reads one
column. A research table also holds RULES that no single column shows:

1. `grouped_lines` -- the lines of a visit under a person: lines numbered
   1..k within the visit, exactly one line marked primary, no code twice
   on one visit;
2. `gated_answers` -- a form's follow-up items, filled after a yes and
   empty after a no, and a count of years no larger than the age allows;
3. `case_clocks` -- a procedure's clocks in order, a stored length equal
   to its own two clocks, a stored late start equal to its own two
   clocks, and a monitored series' summary (first and last inside lowest
   and highest; minutes under a threshold only where the lowest is under
   it);
4. `stay_pointers` -- each stay naming the same person's previous stay;
5. `mixed_date_spellings` -- one date column written four ways;
6. `nested_sites` -- each clinician working at one site;
7. `minute_series` -- one reading a minute per case, in file order, each
   reading close to the one before it;
8. `ordered_slots` -- code slots filled left to right, no code twice.

Every table is a `health_zoo.Table`, written from this module's own
makers and a seed, generic names, no value from any table: so
`health_zoo.run_table` runs it end to end as the zoo runs its catalogue.
`RULES` names each table's rules, each read by a function of the whole
file returning (rows breaking it, rows it reads); every rule holds on
every row of the real table, so a twin's break share is the twin's.
`measure` reads one real file and its twin.

THE TABLES ARE NOT IN THE CATALOGUE (`health_zoo.catalogue()`) and the
suite runs none of their twins: below the owner's table floor the twin is
the description's alone, which carries no rule between columns, so a
smoke-size twin measures nothing these rules ask. Their twins are read at
the floor (20,000 rows) by whoever drives them (lane COVER measured
them so on release 39). THIS MODULE MEASURES; IT FIXES NOTHING.
"""

from __future__ import annotations

import datetime
import math
import pathlib
import random
from typing import Callable

from health_zoo import Table, _csv_reader, csv_bytes

SEED = 20261201
# The rows a minute series holds a case, and the threshold its summaries count under.
MINUTES_A_CASE = 20
LOW = 65
LOW_SATURATION = 90


def _write(header: "list[str]", rows: "list[list[str]]") -> bytes:
    return csv_bytes(header, rows)


def _zipf_pick(draw: random.Random, values: "tuple[str, ...]", power: float = 1.0) -> str:
    weights = [1.0 / (place + 1) ** power for place in range(len(values))]
    return draw.choices(values, weights)[0]


CODES = (
    "I10", "E11.9", "E78.5", "N18.3", "J44.9", "F32.9", "I25.10", "K21.9", "E66.9", "I48.91",
    "D64.9", "E87.1", "N17.9", "J18.9", "M54.5", "G47.33", "E03.9", "I50.9", "I50.23", "Z79.4",
)


def grouped_lines(n: int, seed: int) -> "tuple[list[str], list[list[str]]]":
    """Visits under persons, each visit's lines numbered 1..k, the first line its one primary, no code twice."""
    draw = random.Random(seed)
    header = ["person_ref", "visit_ref", "line_no", "code", "primary_flag"]
    rows: "list[list[str]]" = []
    person = visit = 0
    while len(rows) < n:
        person += 1
        for _ in range(draw.choice((1, 1, 2, 3))):
            visit += 1
            count = draw.choice((1, 2, 2, 3, 3, 4, 5, 6))
            chosen = draw.sample(CODES, count)
            for line in range(1, count + 1):
                rows.append([f"P{500000 + person}", f"V{900000 + visit}", str(line), chosen[line - 1],
                             "Y" if line == 1 else "N"])
    return header, rows[:n]


def gated_answers(n: int, seed: int) -> "tuple[list[str], list[list[str]]]":
    """A form: two follow-up items asked only after a yes; years counted from age 12 at the most."""
    draw = random.Random(seed)
    header = ["form_ref", "smokes", "packs_a_day", "years_smoked", "age"]
    rows = []
    for place in range(n):
        age = int(draw.uniform(18, 85))
        smokes = draw.random() < 0.22
        packs = f"{draw.choice((0.5, 1, 1, 1.5, 2)):g}" if smokes else ""
        years = str(max(1, min(age - 12, int(draw.gauss(18, 10))))) if smokes else ""
        rows.append([f"F{900000 + place}", "Yes" if smokes else "No", packs, years, str(age)])
    return header, rows


def case_clocks(n: int, seed: int) -> "tuple[list[str], list[list[str]]]":
    """A procedure a row: five clocks in order, two stored minute columns, a monitored series' summary."""
    draw = random.Random(seed)
    header = ["case_ref", "planned_start", "in_room", "anaesthesia_start", "incision", "closure", "out_room",
              "late_start_min", "case_min", "map_first", "map_last", "map_lowest", "map_highest", "minutes_under_65"]
    rows = []
    for place in range(n):
        day = datetime.datetime(2023, 1, 2) + datetime.timedelta(days=draw.randrange(700))
        planned = day.replace(hour=draw.choice((7, 7, 7, 8, 9, 10, 12, 13)), minute=draw.choice((0, 0, 30, 15, 45)))
        in_room = planned + datetime.timedelta(minutes=max(-20, int(draw.gauss(12, 15))))
        start = in_room + datetime.timedelta(minutes=max(1, int(draw.gauss(9, 4))))
        incision = start + datetime.timedelta(minutes=max(5, int(draw.gauss(28, 10))))
        closure = incision + datetime.timedelta(minutes=max(10, int(draw.lognormvariate(4.4, 0.6))))
        out_room = closure + datetime.timedelta(minutes=max(3, int(draw.gauss(14, 6))))
        minutes = int((out_room - in_room).total_seconds() // 60)
        series = [draw.gauss(82, 9)]
        for _ in range(minutes - 1):
            series.append(0.85 * series[-1] + 0.15 * 82 + draw.gauss(0, 4))
        readings = [int(round(value)) for value in series]
        stamp = lambda moment: moment.strftime("%Y-%m-%d %H:%M")  # noqa: E731
        rows.append([
            f"C{500000 + place}", stamp(planned), stamp(in_room), stamp(start), stamp(incision), stamp(closure),
            stamp(out_room), str(int((in_room - planned).total_seconds() // 60)), str(minutes),
            str(readings[0]), str(readings[-1]), str(min(readings)), str(max(readings)),
            str(sum(value < LOW for value in readings)),
        ])
    return header, rows


def stay_pointers(n: int, seed: int) -> "tuple[list[str], list[list[str]]]":
    """Stays under persons, each naming the same person's previous stay (empty on the first)."""
    draw = random.Random(seed)
    header = ["person_ref", "stay_ref", "previous_stay_ref", "stay_days", "back_in_30_days"]
    rows: "list[list[str]]" = []
    person = stay = 0
    while len(rows) < n:
        person += 1
        previous = ""
        for _ in range(draw.choice((1, 1, 2, 2, 3, 4))):
            stay += 1
            current = f"S{7000000 + stay}"
            rows.append([f"Q{400000 + person}", current, previous, str(max(1, int(draw.lognormvariate(1.2, 0.7)))),
                         draw.choice(("Y", "N", "N", "N"))])
            previous = current
    return header, rows[:n]


SPELLINGS = (
    ("month/day/year", "%-m/%-d/%Y", r"\d{1,2}/\d{1,2}/\d{4}"),
    ("year-month-day", "%Y-%m-%d", r"\d{4}-\d{2}-\d{2}"),
    ("day-mon-yy", "%d-%b-%y", r"\d{2}-[A-Z][a-z]{2}-\d{2}"),
    ("month year", "%B %Y", r"[A-Z][a-z]+ \d{4}"),
)


MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December")


def _spelled(day: datetime.date, form: str) -> str:
    """A date in one of `SPELLINGS`, written by hand so neither the platform nor its locale chooses the figures or names."""
    if form == "%-m/%-d/%Y":
        return f"{day.month}/{day.day}/{day.year}"
    if form == "%Y-%m-%d":
        return day.isoformat()
    if form == "%d-%b-%y":
        return f"{day.day:02d}-{MONTHS[day.month - 1][:3]}-{day.year % 100:02d}"
    return f"{MONTHS[day.month - 1]} {day.year}"


def mixed_date_spellings(n: int, seed: int) -> "tuple[list[str], list[list[str]]]":
    """One date column written four ways, as a sheet kept by hand or two merged sources write it."""
    draw = random.Random(seed)
    header = ["person_ref", "seen_on", "result"]
    rows = []
    for place in range(n):
        day = datetime.date(2021, 1, 1) + datetime.timedelta(days=draw.randrange(900))
        form = draw.choices([spelling[1] for spelling in SPELLINGS], (50, 25, 15, 10))[0]
        rows.append([f"H{300000 + place // 3}", _spelled(day, form), f"{draw.gauss(12.5, 1.6):.1f}"])
    return header, rows


def nested_sites(n: int, seed: int) -> "tuple[list[str], list[list[str]]]":
    """Cases under 36 clinicians, each clinician working at one of six sites."""
    draw = random.Random(seed)
    site_effect = [draw.gauss(0, 15) for _ in range(6)]
    clinician_effect = [draw.gauss(0, 12) for _ in range(36)]
    header = ["case_ref", "site", "clinician", "age", "urgent", "minutes"]
    rows = []
    for place in range(n):
        clinician = place % 36 if place < 36 * 11 else draw.randrange(36)
        site = clinician % 6
        age = int(min(89, max(18, draw.gauss(60, 14))))
        urgent = draw.random() < 0.2
        minutes = max(20, int(round(110 + site_effect[site] + clinician_effect[clinician] + 0.4 * (age - 60)
                                    + 25 * urgent + draw.gauss(0, 20))))
        rows.append([f"N{700000 + place}", f"SITE{site + 1}", f"K{clinician + 1:02d}", str(age), "Y" if urgent else "N",
                     str(minutes)])
    draw.shuffle(rows)
    return header, rows


def minute_series(n: int, seed: int) -> "tuple[list[str], list[list[str]]]":
    """A reading a minute for each case, in file order, each close to the one before, with short dips."""
    draw = random.Random(seed)
    header = ["case_ref", "minute_stamp", "saturation", "pressure"]
    rows: "list[list[str]]" = []
    case = 0
    while len(rows) < n:
        case += 1
        start = datetime.datetime(2024, 1, 1, 7, 0) + datetime.timedelta(days=draw.randrange(300),
                                                                         minutes=draw.randrange(600))
        level, dip, pressure = 97.5, 0, draw.gauss(80, 8)
        for minute in range(MINUTES_A_CASE):
            if dip == 0 and draw.random() < 0.04:
                dip = draw.randint(2, 6)
            target = 86.0 if dip > 0 else 97.5
            dip = max(0, dip - 1)
            level = 0.6 * level + 0.4 * target + draw.gauss(0, 0.8)
            pressure = 0.8 * pressure + 0.2 * 80 + draw.gauss(0, 3)
            rows.append([f"M{60000 + case}", (start + datetime.timedelta(minutes=minute)).strftime("%Y-%m-%d %H:%M"),
                         str(int(round(min(100.0, level)))), str(int(round(pressure)))])
    return header, rows[:n]


SLOT_CODES = CODES + ("E87.6", "R65.20", "A41.9", "N39.0", "I63.9", "C34.90", "Z95.1", "E55.9", "F17.210", "Z87.891")
SLOTS = 5


def ordered_slots(n: int, seed: int) -> "tuple[list[str], list[list[str]]]":
    """A stay a row with five code slots filled left to right, no code twice, and an outcome."""
    draw = random.Random(seed)
    header = ["stay_ref", "age", "died"] + [f"code_{slot}" for slot in range(1, SLOTS + 1)]
    rows = []
    for place in range(n):
        failing = draw.random() < 0.18
        codes: "list[str]" = [draw.choice(("I50.9", "I50.23"))] if failing else []
        while len(codes) < SLOTS:
            code = _zipf_pick(draw, SLOT_CODES, 0.8)
            if code not in codes and not code.startswith("I50"):
                codes.append(code)
        draw.shuffle(codes)
        kept = 1
        while kept < SLOTS and draw.random() < 0.8:
            kept += 1
        filled = codes[:kept]
        if failing and not any(code.startswith("I50") for code in filled):
            filled[-1] = draw.choice(("I50.9", "I50.23"))
        died = draw.random() < (0.12 if failing else 0.04) + 0.01 * kept
        rows.append([f"A{400000 + place}", str(int(draw.gauss(66, 13))), "Y" if died else "N"]
                    + filled + [""] * (SLOTS - kept))
    return header, rows


def _table(name: str, build: "Callable[[int, int], tuple[list[str], list[list[str]]]]", knows: "dict[str, str]",
           person: str = "") -> Table:
    header, _rows = build(12, 1)
    return Table(name, ".csv", build, _write, {name: tuple(header)}, knows, _csv_reader(), (), person=person)


TABLES: "tuple[Table, ...]" = (
    _table("grouped_lines", grouped_lines, {"person_ref": "identifier", "visit_ref": "identifier", "code": "code"},
           "person_ref"),
    _table("gated_answers", gated_answers, {"form_ref": "identifier"}),
    _table("case_clocks", case_clocks, {"case_ref": "identifier"}),
    _table("stay_pointers", stay_pointers,
           {"person_ref": "identifier", "stay_ref": "identifier", "previous_stay_ref": "identifier"}, "person_ref"),
    _table("mixed_date_spellings", mixed_date_spellings, {"person_ref": "identifier", "seen_on": "dates"},
           "person_ref"),
    _table("nested_sites", nested_sites, {"case_ref": "identifier", "site": "code", "clinician": "code"}),
    _table("minute_series", minute_series, {"case_ref": "identifier"}, "case_ref"),
    _table("ordered_slots", ordered_slots,
           {"stay_ref": "identifier", **{f"code_{slot}": "code" for slot in range(1, SLOTS + 1)}}),
)


def table_named(name: str) -> Table:
    for table in TABLES:
        if table.name == name:
            return table
    raise KeyError(name)


# -- the rules: each reads the whole file as text (`pandas.read_csv(dtype=str, keep_default_na=False)`) ----------
# and returns (rows breaking the rule, rows it reads); every count is linear in the rows.

def _number(cell: str) -> "float | None":
    try:
        value = float(cell)
    except ValueError:
        return None
    return value if math.isfinite(value) else None


def _groups(frame: object, key: str) -> "dict[str, list[int]]":
    groups: "dict[str, list[int]]" = {}
    for place, value in enumerate(frame[key]):  # type: ignore[index]
        groups.setdefault(value, []).append(place)
    return groups


def one_primary_a_visit(frame: object) -> "tuple[int, int]":
    flags = list(frame["primary_flag"])  # type: ignore[index]
    groups = _groups(frame, "visit_ref")
    return sum(sum(flags[place] == "Y" for place in rows) != 1 for rows in groups.values()), len(groups)


def lines_one_to_k(frame: object) -> "tuple[int, int]":
    lines = list(frame["line_no"])  # type: ignore[index]
    groups = _groups(frame, "visit_ref")
    broken = 0
    for rows in groups.values():
        numbers = sorted(int(lines[place]) if lines[place].isdigit() else -1 for place in rows)
        broken += numbers != list(range(1, len(rows) + 1))
    return broken, len(groups)


def no_code_twice_a_visit(frame: object) -> "tuple[int, int]":
    codes = list(frame["code"])  # type: ignore[index]
    groups = _groups(frame, "visit_ref")
    return sum(len({codes[place] for place in rows}) != len(rows) for rows in groups.values()), len(groups)


def answer_after_no(frame: object) -> "tuple[int, int]":
    rows = list(zip(frame["smokes"], frame["packs_a_day"], frame["years_smoked"]))  # type: ignore[index]
    asked = [row for row in rows if row[0] == "No"]
    return sum(bool(packs.strip() or years.strip()) for _, packs, years in asked), len(asked)


def blank_after_yes(frame: object) -> "tuple[int, int]":
    rows = list(zip(frame["smokes"], frame["packs_a_day"]))  # type: ignore[index]
    asked = [row for row in rows if row[0] == "Yes"]
    return sum(not packs.strip() for _, packs in asked), len(asked)


def years_within_age(frame: object) -> "tuple[int, int]":
    broken = read = 0
    for years, age in zip(frame["years_smoked"], frame["age"]):  # type: ignore[index]
        y, a = _number(years), _number(age)
        if y is not None and a is not None:
            read += 1
            broken += y > a - 12
    return broken, read


def _moment(cell: str) -> "datetime.datetime | None":
    try:
        return datetime.datetime.strptime(cell, "%Y-%m-%d %H:%M")
    except ValueError:
        return None


CLOCKS = ("in_room", "anaesthesia_start", "incision", "closure", "out_room")


def clocks_in_order(frame: object) -> "tuple[int, int]":
    broken = 0
    columns = [list(frame[clock]) for clock in CLOCKS]  # type: ignore[index]
    for row in zip(*columns):
        moments = [_moment(cell) for cell in row]
        broken += any(a is None or b is None or b < a for a, b in zip(moments, moments[1:]))
    return broken, len(columns[0])


def _minutes_between(first: str, second: str) -> "float | None":
    a, b = _moment(first), _moment(second)
    return None if a is None or b is None else (b - a).total_seconds() / 60


def stored_length_equals_clocks(frame: object) -> "tuple[int, int]":
    broken = read = 0
    for stored, start, end in zip(frame["case_min"], frame["in_room"], frame["out_room"]):  # type: ignore[index]
        value, between = _number(stored), _minutes_between(start, end)
        if value is not None and between is not None:
            read += 1
            broken += abs(value - between) > 1
    return broken, read


def stored_late_start_equals_clocks(frame: object) -> "tuple[int, int]":
    broken = read = 0
    for stored, planned, start in zip(frame["late_start_min"], frame["planned_start"], frame["in_room"]):  # type: ignore[index]
        value, between = _number(stored), _minutes_between(planned, start)
        if value is not None and between is not None:
            read += 1
            broken += abs(value - between) > 1
    return broken, read


def first_and_last_inside_range(frame: object) -> "tuple[int, int]":
    broken = read = 0
    for row in zip(frame["map_first"], frame["map_last"], frame["map_lowest"], frame["map_highest"]):  # type: ignore[index]
        first, last, lowest, highest = (_number(cell) for cell in row)
        if None not in (first, last, lowest, highest):
            read += 1
            broken += not (lowest <= first <= highest and lowest <= last <= highest)  # type: ignore[operator]
    return broken, read


def minutes_under_agree_with_lowest(frame: object) -> "tuple[int, int]":
    broken = read = 0
    for under, lowest in zip(frame["minutes_under_65"], frame["map_lowest"]):  # type: ignore[index]
        u, low = _number(under), _number(lowest)
        if u is not None and low is not None:
            read += 1
            broken += (u > 0) != (low < LOW)
    return broken, read


def pointer_found(frame: object) -> "tuple[int, int]":
    stays = set(frame["stay_ref"])  # type: ignore[index]
    pointers = [cell for cell in frame["previous_stay_ref"] if cell.strip()]  # type: ignore[index]
    return sum(cell not in stays for cell in pointers), len(pointers)


def pointer_same_person(frame: object) -> "tuple[int, int]":
    owner = dict(zip(frame["stay_ref"], frame["person_ref"]))  # type: ignore[index]
    pairs = [(cell, person) for cell, person in zip(frame["previous_stay_ref"], frame["person_ref"])  # type: ignore[index]
             if cell.strip()]
    return sum(owner.get(cell) != person for cell, person in pairs), len(pairs)


def date_in_a_known_spelling(frame: object) -> "tuple[int, int]":
    import re

    patterns = [re.compile(pattern) for _name, _form, pattern in SPELLINGS]
    cells = [cell for cell in frame["seen_on"] if cell.strip()]  # type: ignore[index]
    return sum(not any(pattern.fullmatch(cell) for pattern in patterns) for cell in cells), len(cells)


def one_site_a_clinician(frame: object) -> "tuple[int, int]":
    sites: "dict[str, set[str]]" = {}
    for clinician, site in zip(frame["clinician"], frame["site"]):  # type: ignore[index]
        sites.setdefault(clinician, set()).add(site)
    return sum(len(held) != 1 for held in sites.values()), len(sites)


def one_minute_steps(frame: object) -> "tuple[int, int]":
    broken = read = 0
    previous: "dict[str, datetime.datetime | None]" = {}
    for case, stamp in zip(frame["case_ref"], frame["minute_stamp"]):  # type: ignore[index]
        moment = _moment(stamp)
        if case in previous:
            read += 1
            last = previous[case]
            broken += moment is None or last is None or (moment - last) != datetime.timedelta(minutes=1)
        previous[case] = moment
    return broken, read


def slots_left_to_right(frame: object) -> "tuple[int, int]":
    columns = [list(frame[f"code_{slot}"]) for slot in range(1, SLOTS + 1)]  # type: ignore[index]
    broken = 0
    for row in zip(*columns):
        filled = [bool(cell.strip()) for cell in row]
        broken += any(later and not earlier for earlier, later in zip(filled, filled[1:]))
    return broken, len(columns[0])


def no_code_twice_a_row(frame: object) -> "tuple[int, int]":
    columns = [list(frame[f"code_{slot}"]) for slot in range(1, SLOTS + 1)]  # type: ignore[index]
    broken = 0
    for row in zip(*columns):
        codes = [cell for cell in row if cell.strip()]
        broken += len(set(codes)) != len(codes)
    return broken, len(columns[0])


RULES: "dict[str, tuple[tuple[str, Callable[[object], tuple[int, int]]], ...]]" = {
    "grouped_lines": (("one primary line a visit", one_primary_a_visit), ("lines numbered 1..k", lines_one_to_k),
                      ("no code twice on a visit", no_code_twice_a_visit)),
    "gated_answers": (("follow-up empty after no", answer_after_no),
                      ("follow-up filled after yes", blank_after_yes),
                      ("years smoked within the age", years_within_age)),
    "case_clocks": (("clocks in order", clocks_in_order), ("stored length equals its clocks", stored_length_equals_clocks),
                    ("stored late start equals its clocks", stored_late_start_equals_clocks),
                    ("first and last inside lowest and highest", first_and_last_inside_range),
                    ("minutes under the threshold agree with the lowest", minutes_under_agree_with_lowest)),
    "stay_pointers": (("previous stay found in the table", pointer_found),
                      ("previous stay is the same person's", pointer_same_person)),
    "mixed_date_spellings": (("every date in one of its spellings", date_in_a_known_spelling),),
    "nested_sites": (("one site a clinician", one_site_a_clinician),),
    "minute_series": (("one minute between readings in file order", one_minute_steps),),
    "ordered_slots": (("slots filled left to right", slots_left_to_right), ("no code twice in a row", no_code_twice_a_row)),
}


def lag_one_correlation(frame: object, key: str = "case_ref", value: str = "saturation") -> "float | None":
    """The correlation of each reading with the one before it in the same case, values centred on their case's mean."""
    by_case: "dict[str, list[float]]" = {}
    for case, cell in zip(frame[key], frame[value]):  # type: ignore[index]
        number = _number(cell)
        if number is not None:
            by_case.setdefault(case, []).append(number)
    sxy = sxx = syy = 0.0
    for values in by_case.values():
        if len(values) < 2:
            continue
        mean = math.fsum(values) / len(values)
        for before, after in zip(values, values[1:]):
            sxy += (before - mean) * (after - mean)
            sxx += (before - mean) ** 2
            syy += (after - mean) ** 2
    return sxy / math.sqrt(sxx * syy) if sxx > 0 and syy > 0 else None


def _read(path: pathlib.Path) -> object:
    import pandas

    return pandas.read_csv(path, dtype=str, keep_default_na=False)


def measure(name: str, real: pathlib.Path, twin: pathlib.Path) -> "dict[str, dict[str, float | None]]":
    """Each rule's break share on the real file and on its twin (and the series' lag-one correlation)."""
    frames = {"real": _read(real), "twin": _read(twin)}
    out: "dict[str, dict[str, float | None]]" = {}
    for rule, reader in RULES[name]:
        out[rule] = {}
        for side, frame in frames.items():
            broken, read = reader(frame)
            out[rule][side] = broken / read if read else None
    if name == "minute_series":
        out["lag-one correlation"] = {side: lag_one_correlation(frame) for side, frame in frames.items()}
    return out
